# M20 Livebook and Elixir

Livebook is a notebook of Elixir code that runs in a web browser. ROSLIN carries Elixir as the application `!Elixir`, Livebook as a service that runs in a cell as a user of its own and can be reached from this machine only, and `!Livebook`, a desktop program that starts the service and opens it in `!Browser` without the login token ever being on a command line. The service manager that runs Livebook is specified in [services, the firewall and the BEAM runtimes](../key/K21-services.md).

## 1. Purpose

This document specifies `!Elixir`, the Livebook service and `!Livebook`. It covers these sources:

| Source | What it holds |
|---|---|
| `apps/elixir/elixir.c`, `apps/elixir/elixir.mk`, `apps/elixir/!Boot,feb`, `apps/elixir/!Run,feb` | `!Elixir`: one C program called as `elixir`, `iex`, `mix` and `elixirc` |
| `tools/build-elixir.sh` | Elixir 1.20.5, built once on the Mac over the OTP 29 bootstrap |
| `apps/livebook/livebook-server.c` | The service's program, in `!Elixir`'s `bin`, which sets the environment and runs `elixir` on the release |
| `apps/livebook/roslin_livebook/` | A small application in the release that reports the login token and readiness to the manager |
| `apps/livebook/roslin.exs` | Configuration added to the release |
| `apps/livebook/service/!Service`, `apps/livebook/service/!Help` | The service description |
| `apps/livebook/livebook.cpp`, `apps/livebook/Boot,feb`, `apps/livebook/Run,feb`, `apps/livebook/!Sprites,ff9` | `!Livebook` |
| `tools/build-livebook.sh`, `apps/livebook/livebook.mk` | The release's build |

## 2. Context

```mermaid
flowchart LR
    App["!Livebook"]
    Mgr["roslin-services"]
    Cell["Cell of the user livebook"]
    Server["livebook-server"]
    Node["Livebook's BEAM node"]
    NB["A notebook's BEAM node, by elixir"]
    Browser["!Browser"]
    App -- "start, list, login Livebook" --> Mgr
    Mgr -- "starts in" --> Cell
    Cell --> Server
    Server -- "exec elixir" --> Node
    Node -- "elixir, one a notebook" --> NB
    App -- "Message_URL to its task alone" --> Browser
    Browser -- "http 127.0.0.1:8091" --> Node
```

These terms are used throughout the document:

| Term | Meaning |
|---|---|
| Release | An Elixir release of Livebook 0.19.10 with `include_erts: false`, run by !Erlang's `erl`. Its BEAM files serve both processors. |
| Token | Livebook's login secret, random at each start. |
| Notebook node | A BEAM started by Livebook for one notebook, in the same cell as Livebook. |
| LiveMD | ROSLIN's file type &A6A for `.livemd` notebooks. |

## 3. Behaviour

### 3.1 !Elixir

`elixir.c` does what Elixir's shell scripts do, since ROSLIN has no shell:

| Called as | It does |
|---|---|
| `elixir` | Reads the options the script reads itself (`--erl`, `--name`, `--sname`, `--cookie`, `--hidden`, `--boot`, `--boot-var`, `--erl-config`, `--vm-args`, `-pa`, `-pz`, `--no-halt`) and runs !Erlang's `erl` with Elixir's `lib/*/ebin` on the path, `-elixir_root`, `-noshell`, `-s elixir start_cli` and `-extra` with the rest |
| `iex` | The same, with IEx's shell |
| `mix` | `elixir -S mix ...` |
| `elixirc` | `elixir +elixirc ...` |

It always adds `-start_epmd false`. Given `--cookie`, it writes the cookie to `.erlang.cookie`, mode 0400, in a home folder of its own, runs the BEAM as a child with `HOME` there, and removes the folder when the BEAM ends, so that the cookie is never on the BEAM's command line. `elixir.c` is specified further in [erl, erl-shipment and elixir](../key/K21-services.md#814-erl-erl-shipment-and-elixir).

`!Elixir`'s `!Boot` sets `Elixir$Dir`, the commands `*Elixir`, `*IEx`, `*Mix` and `*Elixirc`, and the run action of the Elixir type, &A68 (`.ex`, `.exs`), which runs the file in a task window. `!Elixir`'s `bin` also holds `livebook-server` for its processor.

### 3.2 The service

The description is `System.Services.!Livebook.!Service`:

| Line | Meaning |
|---|---|
| `run livebook-server release` | The program and the release's folder |
| `start asked` | Off until `!Livebook` or `!Services` starts it |
| `listen tcp 8091 machine own`, `listen tcp 8092 machine own` | Livebook binds both ports itself on loopback; the manager checks at `READY` that each is listened on by the service's user, on loopback alone |
| `ready notify` | Running only once the service says `READY` |
| `memory 2048M`, `files 4096` | The address-space and file limits of each process |
| `writes Home.Notebooks` | The one folder of Home the cell sees, read-write |

`livebook-server` sets the environment and execs `!Elixir`'s `elixir` on the release's boot script, with its `sys.config` and `vm.args`, `--cookie` with a random cookie, and `--erl "-mode interactive"`:

| Variable | Value |
|---|---|
| `LIVEBOOK_IP` | `127.0.0.1` |
| `LIVEBOOK_PORT`, `LIVEBOOK_IFRAME_PORT` | 8091, 8092 |
| `LIVEBOOK_HOME` | `$SERVICE_HOME/Notebooks` |
| `LIVEBOOK_DATA_PATH` | `$HOME/livebook`, in the service's state folder |
| `MIX_HOME`, `HEX_HOME`, `MIX_INSTALL_DIR` | Under `$HOME` |
| `RELEASE_TMP` | `$HOME/tmp`, where the release's run-time `sys.config` is written |
| `PATH` | `!Elixir`'s `bin` first |
| `ERL_AFLAGS` | `-kernel inet_dist_use_interface {127,0,0,1}`, inherited by every notebook node |
| `ELIXIR_ERL_OPTIONS`, `ERL_FLAGS`, `ERL_ZFLAGS`, `LIVEBOOK_COOKIE`, `LIVEBOOK_PASSWORD` | Removed |

`roslin_livebook` starts after Livebook in the release. When Livebook's endpoint serves, it writes `LOGIN=TOKEN` and then `READY` on `SERVICE_NOTIFY`. It turns off Livebook's check for new versions through its stored setting. `roslin.exs` stops `os_mon`'s disc supervisor, which would run `df` through a shell. Livebook's own code is not changed.

Every BEAM's distribution listens on loopback alone, and no epmd runs. The description has no `distribution` line, and `*ServiceShell Livebook` is refused.

### 3.3 !Livebook

`!Livebook` is an application in `Apps`, with an icon on the icon bar. Everything it asks goes to the manager's control socket, `$ROSLIN_SERVICES_SOCK` or `/run/roslin/services/sock`.

1. It asks `list`. If Livebook is not installed, a window says "The Livebook service is not installed".
2. If the service is stopped, it sends `start Livebook`. If it has failed, it shows its error window and does not start it.
3. It waits until `list` says running, every quarter second for up to 60 s.
4. It asks `login Livebook` for the token. The manager answers only root and the desktop's user.
5. It starts `!Browser` if no `!Browser` task is running, waiting up to 10 s for it, and sends a recorded Message_URL (&4AF80) with `http://127.0.0.1:8091/?token=TOKEN` to that task alone. Livebook keeps a session and sends the browser on to the same page without the token.

Run again while running, it opens a new browser window from step 4. A second copy hands its file to the first by Message_URL and ends.

| Menu item | What it does |
|---|---|
| Info | The program's, Livebook's and Elixir's versions |
| Open Livebook | A browser window on the home page |
| New notebook | The browser on `/new` |
| Notebooks | Opens `Home.Notebooks` in the Filer |
| Service | The state, Log... (the last lines of the log), Clear package cache, Stop, Start |
| Choices... | "Stop Livebook when I quit", on by default, kept in `Home.Choices.Livebook` |
| Quit | Ends `!Livebook`, and stops the service when Choices says so |

A LiveMD file run is opened in Livebook. One in `Home.Notebooks` is opened where it is. One anywhere else is copied there first, as its name or `NAME-2` when that is taken, and the copy is opened. `!Livebook`'s `!Boot` sets the run action of &A6A.

When the service fails or stops while `!Livebook` runs, a window says so, with the last lines of its log, Start again and Close.

## 4. Requirements

- **M20-R01** The Livebook service shall be reachable only on 127.0.0.1.
- **M20-R02** The Livebook service shall run as a user of its own and shall see no part of Home but `Home.Notebooks`.
- **M20-R03** The login token shall pass from the service to `!Livebook` only through the manager's control socket, and from `!Livebook` to `!Browser` only in a Message_URL sent to `!Browser`'s task alone.
- **M20-R04** No program of this component shall put the token or an Erlang cookie on a BEAM's command line.
- **M20-R05** Every BEAM node of the service shall listen for distribution on loopback alone, and none shall start an epmd.
- **M20-R06** `!Livebook` shall not start a service that the manager reports as failed.

## 5. Interfaces

### 5.1 Provided

| Interface | What it is |
|---|---|
| `*Elixir`, `*IEx`, `*Mix`, `*Elixirc` | Elixir's commands |
| &A68 Elixir | `.ex` and `.exs`, run by `!Elixir` and edited in `!Code` |
| &A6A LiveMD | `.livemd`, opened by `!Livebook` |
| The service `Livebook` | Its ports 8091 and 8092 on loopback |

### 5.2 Used

| From | What |
|---|---|
| [Services, the firewall and the BEAM runtimes](../key/K21-services.md) | The manager, cells, `listen ... own`, `ready notify`, `LOGIN=` and `login`, `writes`, `!Erlang` |
| [Web and documents](M11-web-documents.md) | `!Browser`, which takes Message_URL |
| [Declaritive](../key/K13-declaritive.md) | `!Livebook`'s windows |
| [The OS layer](../key/K04-libriscos-os.md) | The file types &A68 and &A6A |

## 6. Configuration and files

| Place | What it holds |
|---|---|
| `Apps.!Elixir` | `bin/elixir`, `iex`, `mix`, `elixirc` and `livebook-server` for the processor, and Elixir's `lib` |
| `System.Services.!Livebook` | `!Service`, `!Help` and the release |
| `Home.Notebooks` | The user's notebooks |
| The service's state folder | Livebook's settings, secrets, autosaves and package caches |
| `Home.Choices.Livebook` | `!Livebook`'s choice |

## 7. Errors and limits

| Limit | Value |
|---|---|
| Wait for `READY` | 60 s in `!Livebook` |
| Wait for `!Browser`'s task | 10 s |
| Memory | 2048 MB of address space for each process |

- `Mix.install` works for packages of Elixir and Erlang code. A package with a NIF, or one built with a Makefile, fails, since ROSLIN loads no shared library into the BEAM and a service has no C compiler.
- Anyone who can open Livebook's page can run code as the service's user. Programs on this machine are refused without the token.

## 8. Verification

| Suite | What it checks |
|---|---|
| `elixir-port` | `!Elixir`: `elixir -e` and `--version`, a `.exs` file, `elixirc`, `mix new`, `compile` and `test`, a node given `--cookie` whose BEAM's command line does not hold it, nothing on port 4369, IEx in a task window |
| `svc-livebook` | The service under a manager of the test's own: off until asked, `READY` in time, every socket of its user on loopback, a missing or wrong token refused, the token from `login` giving a session, a notebook in a second BEAM, `Home.Documents` and the manager's socket not seen from it, no token in its log |
| `livebook-desktop` | `!Livebook` driven by clicks with a stand-in browser task: the service started and the address sent to that task alone, New notebook, a LiveMD file from `Home.Inbox` handed by a second copy, copied and opened, the same name again as `NAME-2`, the service stopped behind its back and Start again, Quit stopping the service |

## 9. Known limitations

- The address-space limit applies to each process alone, so many notebooks together can use more than 2048 MB.
- The cookie that Livebook passes to `elixir` is on `elixir`'s command line for the moment before it execs.

## 10. Related documents

- [Services, the firewall and the BEAM runtimes](../key/K21-services.md)
- [Web and documents](M11-web-documents.md)
- [Development tools](M09-dev-tools.md), which edits and builds Elixir
- [The high-level design](../01-high-level-design.md)

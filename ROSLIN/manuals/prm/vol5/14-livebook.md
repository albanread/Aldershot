# Livebook and Elixir

## Introduction and Overview

Livebook is a notebook of Elixir code that runs in a web browser. ROSLIN carries:

- Elixir 1.20.5, as the application `!Elixir`, over `!Erlang`'s OTP;
- Livebook 0.19.10, as a service that runs in a cell as its own user and can be reached from this machine only;
- `!Livebook`, a desktop program that starts the service and opens it in `!Browser`, without the login token ever appearing on a command line.

The service manager that runs Livebook, and the rules of services, cells and the firewall, are described elsewhere in this manual. This chapter describes what a programmer meets: the Elixir commands, the service's description and environment, and `!Livebook`'s protocol with the manager and the browser.

## Technical details

### !Elixir

Elixir's own commands are shell scripts, and ROSLIN has no shell, so `!Elixir`'s `bin` contains one C program, `elixir.c`, which is called by four names:

| Called as | It does |
|---|---|
| `elixir` | Reads the options the script reads itself (`--erl`, `--name`, `--sname`, `--cookie`, `--hidden`, `--boot`, `--boot-var`, `--erl-config`, `--vm-args`, `-pa`, `-pz`, `--no-halt`) and runs `!Erlang`'s `erl` with Elixir's `lib/*/ebin` on the path, `-elixir_root`, `-noshell`, `-s elixir start_cli` and `-extra` with the rest |
| `iex` | The same, with IEx's shell |
| `mix` | `elixir -S mix ...` |
| `elixirc` | `elixir +elixirc ...` |

It always adds `-start_epmd false`, so no epmd runs. When given `--cookie`, it writes the cookie to `.erlang.cookie`, mode 0400, in its own home folder, runs the BEAM as a child with `HOME` there, and removes the folder when the BEAM ends, so that the cookie is never on the BEAM's command line.

`!Elixir`'s `!Boot` sets `Elixir$Dir`, the commands `*Elixir`, `*IEx`, `*Mix` and `*Elixirc`, and the run action of the Elixir type, &A68 (`.ex`, `.exs`), which runs the file in a task window. `!Code` edits and builds Elixir projects (see the chapter *Development tools*).

`Mix.install` works for packages of Elixir and Erlang code. A package with a NIF, or one built with a Makefile, fails, since ROSLIN loads no shared library into the BEAM and a service has no C compiler.

### The Livebook service

The description is `System.Services.!Livebook.!Service`:

| Line | Meaning |
|---|---|
| `run livebook-server release` | The program and the release's folder |
| `start asked` | Off until `!Livebook` or `!Services` starts it |
| `listen tcp 8091 machine own`, `listen tcp 8092 machine own` | Livebook binds both ports itself on loopback; the manager checks at `READY` that each is listened on by the service's user, on loopback alone |
| `ready notify` | Running only once the service says `READY` |
| `memory 2048M`, `files 4096` | The address-space and file limits of each process |
| `writes Home.Notebooks` | The only folder of Home the cell sees, for reading and writing |

`livebook-server`, in `!Elixir`'s `bin`, sets the environment and execs `elixir` on the release's boot script, with a random cookie and `--erl "-mode interactive"`:

| Variable | Value |
|---|---|
| `LIVEBOOK_IP` | `127.0.0.1` |
| `LIVEBOOK_PORT`, `LIVEBOOK_IFRAME_PORT` | 8091, 8092 |
| `LIVEBOOK_HOME` | `$SERVICE_HOME/Notebooks` |
| `LIVEBOOK_DATA_PATH` | `$HOME/livebook`, in the service's state folder |
| `MIX_HOME`, `HEX_HOME`, `MIX_INSTALL_DIR` | Under `$HOME` |
| `RELEASE_TMP` | `$HOME/tmp` |
| `PATH` | `!Elixir`'s `bin` first |
| `ERL_AFLAGS` | `-kernel inet_dist_use_interface {127,0,0,1}`, inherited by every notebook node |
| `ELIXIR_ERL_OPTIONS`, `ERL_FLAGS`, `ERL_ZFLAGS`, `LIVEBOOK_COOKIE`, `LIVEBOOK_PASSWORD` | Removed |

A small application in the release, `roslin_livebook`, starts after Livebook. When Livebook's endpoint is serving, it writes `LOGIN=TOKEN` and then `READY` on the service's `SERVICE_NOTIFY` descriptor. It turns off Livebook's check for new versions. Livebook's own code is not changed.

Each notebook runs in its own BEAM node, started by Livebook in the same cell. Every node's distribution listens only on loopback. The description has no `distribution` line, and `*ServiceShell Livebook` is refused.

Anyone who can open Livebook's page can run code as the service's user. Programs on this machine are refused without the token.

### !Livebook

`!Livebook` is an application in `Apps`, with an icon on the icon bar. All its requests are sent to the manager's control socket, `$ROSLIN_SERVICES_SOCK` or `/run/roslin/services/sock`.

1. It asks `list`. If Livebook is not installed, a window says "The Livebook service is not installed".
2. If the service is stopped, it sends `start Livebook`. If the service has failed, it shows its error window and does not start it.
3. It waits until `list` reports running, asking every quarter of a second for up to 60 s.
4. It asks `login Livebook` for the token. The manager answers only root and the desktop's user.
5. It starts `!Browser` if no `!Browser` task is running, waiting up to 10 s for it, and sends a recorded Message_URL (&4AF80) with `http://127.0.0.1:8091/?token=TOKEN` to that task alone. Livebook keeps a session and redirects the browser to the same page without the token.

```mermaid
sequenceDiagram
    participant A as Livebook app
    participant M as Service manager
    participant L as Livebook service
    participant B as Browser
    A->>M: list
    A->>M: start Livebook
    M->>L: start in its cell
    L->>M: LOGIN=TOKEN, then READY
    A->>M: login Livebook
    M-->>A: the token
    A->>B: Message_URL with the token
    B->>L: http 127.0.0.1:8091
```

*Opening Livebook from the desktop*

If `!Livebook` is run again while it is running, it opens a new browser window, starting from step 4. A second copy passes its file to the first by Message_URL and ends.

| Menu item | What it does |
|---|---|
| Info | The program's, Livebook's and Elixir's versions |
| Open Livebook | A browser window on the home page |
| New notebook | The browser on `/new` |
| Notebooks | Opens `Home.Notebooks` in the Filer |
| Service | The state, Log... (the last lines of the log), Clear package cache, Stop, Start |
| Choices... | "Stop Livebook when I quit", on by default, kept in `Home.Choices.Livebook` |
| Quit | Ends `!Livebook`, and stops the service if that choice is on |

A LiveMD file (&A6A, `.livemd`) that is run is opened in Livebook. A file in `Home.Notebooks` is opened in place. A file anywhere else is first copied there, under its own name or as `NAME-2` when that name is taken, and the copy is opened. `!Livebook`'s `!Boot` sets the run action of &A6A.

When the service fails or stops while `!Livebook` is running, a window reports this, with the last lines of its log, Start again and Close.

## The commands

### `*Elixir`

**Syntax**

```
*Elixir [options] [file [args]]
*IEx [options]
*Mix [task [args]]
*Elixirc [options] files
```

**Use**

Elixir's commands, run through `elixir.c`. `*Elixir` runs a script or expression, `*IEx` starts Elixir's interactive shell, `*Mix` runs a Mix task, and `*Elixirc` compiles files. They are set by `!Elixir`'s `!Boot`.

**Example**

```
*Mix new hello
*Elixir -e "IO.puts(1 + 2)"
```

## Variables

### `ROSLIN_SERVICES_SOCK`

**Value**

The path of the service manager's control socket.

**Use**

`!Livebook` communicates with the manager there. Without it, `/run/roslin/services/sock` is used.

### `LIVEBOOK_HOME`

**Value**

`$SERVICE_HOME/Notebooks`, which the desktop shows as `Home.Notebooks`.

**Use**

Where Livebook keeps and finds the notebooks. It is the only folder of Home that the service's cell can write to.

## Application notes

### Files and places

| Place | What it holds |
|---|---|
| `Apps.!Elixir` | `bin/elixir`, `iex`, `mix`, `elixirc` and `livebook-server` for the processor, and Elixir's `lib` |
| `System.Services.!Livebook` | `!Service`, `!Help` and the release |
| `Home.Notebooks` | The notebooks |
| The service's state folder | Livebook's settings, secrets, autosaves and package caches |
| `Home.Choices.Livebook` | `!Livebook`'s choice |

### Limits

| Limit | Value |
|---|---|
| Wait for `READY` | 60 s in `!Livebook` |
| Wait for `!Browser`'s task | 10 s |
| Memory | 2048 MB of address space for each process |

The address-space limit applies to each process alone, so many notebooks together can use more than 2048 MB.

See also: M20 of ROSLINSPEC; `docs/LIVEBOOK.md`; the chapter *Web and documents*.

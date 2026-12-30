# Livebook

Livebook is a notebook application written in Elixir. A notebook is a document of text and code cells, edited and run in a web browser, with the code's results shown beside it. On ROSLIN it runs as a service, `System.Services.!Livebook`, on `!Elixir` and `!Erlang`, and the desktop application `!Livebook` starts it and opens it in `!Browser`. This chapter describes how to use it, how it is arranged, and what a notebook can and cannot do.

## Using it

Double-click `!Livebook`. It:

1. puts its icon on the icon bar;
2. starts the Livebook service, if it is stopped;
3. waits until the service reports that it is ready, for up to 60 seconds, while its icon shows that it is starting;
4. asks the service manager for the service's token, the password that opens Livebook;
5. opens `!Browser` on Livebook's home page, handing it the address with the token in a message to `!Browser`'s task alone, never on a command line.

Livebook takes the token, keeps it in the browser's session, and shows the home page. Notebooks are files of type &A6A, `LiveMD`, named `NAME.livemd`, kept in `Home.Notebooks`.

### The icon bar menu

| Item | Does |
|---|---|
| Info | Shows information about the program |
| Open Livebook | Opens a browser window on Livebook's home page |
| New notebook | Opens a browser window on a new notebook |
| Notebooks | Opens `Home.Notebooks` in the Filer |
| Service | The service's state, its log, Clear package cache, Stop Livebook, Start Livebook |
| Choices... | Whether quitting `!Livebook` stops the service, which it does by default |
| Quit | Ends `!Livebook` |

### Opening a notebook file

Double-clicking a `.livemd` file runs `!Livebook` with it. A file in `Home.Notebooks` is opened in place. A file anywhere else, such as one in `Home.Inbox`, cannot be seen by the service, so `!Livebook` copies it into `Home.Notebooks`, as `NAME-2.livemd` if the name is taken, and opens the copy. The original is not changed.

A `.livemd` file is Markdown, so Edit and StrongED can open one dropped on them.

### When it cannot start

If the service fails, or is not ready in 60 seconds, `!Livebook` shows a window with the reason, the last lines of the service's log, and Start again and Open !Services. If there is no Livebook service, or no service manager, it reports this.

## How it is arranged

```mermaid
flowchart LR
    L["!Livebook"] -->|"start, login"| M["Service manager"]
    M -->|"starts, in a cell"| S["livebook-server"]
    S --> R["Livebook's release on the emulator"]
    R -->|"one node a notebook"| N["Notebook runtimes"]
    L -->|"the address, to its task alone"| B["!Browser"]
    B -->|"127.0.0.1:8091"| R
```

The service's description is:

```
run        livebook-server release
start      asked
listen     tcp 8091 machine own
listen     tcp 8092 machine own
ready      notify
memory     2048M
files      4096
writes     Home.Notebooks
```

- **It runs as a user of its own**, in its cell, and sees `Home.Notebooks`, read-write, and nothing else of Home. Files it creates there belong to you.
- **It is reached from this machine only.** Livebook binds ports 8091, for its pages, and 8092, for the frames its output uses, on 127.0.0.1 itself. The manager checks at `READY` that they are its own and on loopback alone.
- **It starts only when asked**, by `!Livebook` or `!Services`, and is started again if it fails.
- **`livebook-server`**, in `!Elixir`'s `bin`, does what a release's start script does, without a shell. It sets the release's variables, Livebook's ports and folders, and runs `!Elixir`'s `elixir` on the release's boot script. Livebook keeps its own settings and autosaves in the service's state folder.
- **`RoslinLivebook`**, a small Elixir application in the release, tells the manager the token with a `LOGIN=` line, and then `READY`, on the descriptor in `SERVICE_NOTIFY`. The manager keeps the token in memory, and gives it only to the desktop's user, by `login Livebook` on its socket. It is never written to a file or a log.
- **Each notebook runs in a node of its own**, a separate emulator started by `elixir`, on loopback, with a cookie that `elixir` keeps in a file instead of on a command line. Nothing listens on Erlang's port mapper's port.

## Packages in notebooks

A notebook can fetch packages from Hex with `Mix.install/1` in its first cell:

```elixir
Mix.install([
  {:kino, "~> 0.14"},
  {:req, "~> 0.5"}
])
```

On ROSLIN:

- **It needs the network**: `hex.pm`, `repo.hex.pm` and `builds.hex.pm` over HTTPS. The firewall does not filter outbound connections.
- **The packages are kept in the service's state folder**, outside Home. *Clear package cache* in `!Livebook`'s Service menu removes them.
- **Packages written in Elixir and Erlang work**: Kino and its widgets, VegaLite, Req, NimbleCSV and most others.
- **Packages with native code do not**: Explorer, Nx's EXLA and Torchx, the database drivers with C in them, and anything built with `rustler` or `elixir_make`. They fail when they are compiled or at their first call. `!Erlang`'s emulator is one static program that loads no shared library, and a service has no C compiler.

## What a notebook can reach

A notebook is code, and runs as the Livebook service's user, in the service's cell:

- `Home.Notebooks`, read and write;
- the service's state folder and its own temporary files;
- the system, read-only, and the network, outbound;
- not the rest of Home, the keyring, the service manager's socket, or other services.

Therefore a notebook found on the network and opened in Livebook cannot read your documents. A file that it should work on is copied into `Home.Notebooks` first.

## Livebook's version

The release is Livebook 0.19.10, with ROSLIN's `RoslinLivebook` added and Livebook's own check for new versions turned off. New versions come with ROSLIN's updates.

## See also

- [Writing a service](04-writing-a-service.md)
- [Ports, the firewall and the desktop](06-ports-firewall-desktop.md)

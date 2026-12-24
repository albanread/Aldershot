# Erlang on ROSLIN

An Erlang program on ROSLIN is a Linux program, `beam.smp`, started by `!Erlang`'s `erl`. It sees the Linux side of ROSLIN: Linux paths, environment variables, file descriptors, sockets and signals. This chapter summarises what an Erlang program can reach, and what it cannot, and points to the chapters that give the details.

## What a program can reach

| Part of the system | How | See |
|---|---|---|
| Files and directories | `file`, `filelib`, `filename`, with Linux paths | [File names and file types](02-file-names-and-types.md) |
| A file's RISC OS type | The `,xxx` suffix or extension in its name | [File names and file types](02-file-names-and-types.md#file-types) |
| A file's RISC OS access | The `riscos_file` module, ROSLIN's own NIF | [File names and file types](02-file-names-and-types.md#the-riscos_file-module) |
| Environment and system variables | `os:getenv/1` for the Linux environment | [The environment and processes](03-environment-and-processes.md) |
| Other programs | `open_port({spawn_executable, Path}, ...)` | [The environment and processes](03-environment-and-processes.md#running-other-programs) |
| The terminal | `io` in a task window | [Task windows](../guide/04-task-windows.md) |
| The network | `gen_tcp`, `gen_udp`, `ssl`, `httpc` | [Networking](../library/10-networking.md) |
| Running in the background | The service manager | [Writing a service](04-writing-a-service.md) |
| Other Erlang nodes | Distribution, on loopback for a service | [Distribution and \*ServiceShell](05-distribution-and-service-shell.md) |

## What it cannot reach

- **The desktop.** Erlang has no binding to the Wimp. It cannot open windows, menus or dialogue boxes, and `wx` is not built. A program with a user interface on ROSLIN can serve a web page that `!Browser` opens, as Livebook does, or be written in a language that has a desktop binding, with the Erlang part as a service that it communicates with.
- **SWIs and RISC OS system variables.** There is no binding to RISC OS's system calls. System variables that matter to Linux programs, such as a program's directory, reach it only as Linux environment variables when the program that starts it sets them.
- **A command shell.** ROSLIN has no `/bin/sh`, so `os:cmd/1` and `open_port({spawn, Command}, ...)`, which run their command through it, fail.
- **Shared libraries.** NIFs and drivers must be linked into the emulator. A package that includes its own NIF cannot be used.
- **The game pane and GraphTask.** No binding exists.

## The processors

`!Erlang` is built for `aarch64` and `x86_64`, and each machine has the build for its processor. The emulator's just-in-time compiler is enabled for both. Compiled modules, the BEAM files, are the same on both, so a `.beam` file compiled on one machine runs on the other, and on any other OTP 29 system. Gleam and Elixir also compile to BEAM files.

## How a program is started

| Started by | Standard input and output | Current directory | Environment |
|---|---|---|---|
| `*Erl` in a task window | The window's terminal | The command line's | The task window's |
| `!Erlang`'s `!Run` | The window's terminal | Unspecified | The task window's |
| `*Erl` outside a task window | None | Unspecified | The desktop's |
| The service manager | Its log, a pipe | The service's directory | The manager's, described in [Writing a service](04-writing-a-service.md#its-environment) |
| `!Code`'s Run, for Gleam and Elixir | `!Code`'s Output pane | The project's | `!Code`'s |

## Where to put things

| What | Where |
|---|---|
| Your own modules and programs | A folder of Home, such as `Home.projects.erlang.NAME` (`/home/projects/erlang/NAME`) |
| Modules every program should find | A folder named in `ERL_LIBS`, laid out as applications, or added to the code path in `~/.erlang` |
| A service | `Home.Services.!NAME` (`/home/Services/!NAME`) |
| A service's data | Its state folder, which the manager provides |

Do not add files inside `!Erlang`, because a new ROSLIN build replaces it.

## See also

- [Differences from standard Erlang](../appendix/02-differences.md)

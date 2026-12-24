# Elixir on ROSLIN

An Elixir program on ROSLIN runs on `!Erlang`'s emulator, the Linux program `beam.smp`, started by `!Elixir`'s start program. It sees the Linux side of ROSLIN: Linux paths, the environment, sockets and signals. This chapter summarises what an Elixir program can reach, and what it cannot.

## What a program can reach

| Part of the system | How | See |
|---|---|---|
| Files and directories | `File`, `Path`, with Linux paths | [Files and file types](02-files-and-file-types.md) |
| A file's RISC OS type | The `,xxx` suffix or extension of its name | [Files and file types](02-files-and-file-types.md#file-types) |
| A file's RISC OS access | `!Erlang`'s `riscos_file` NIF, with a small module | [Files and file types](02-files-and-file-types.md#file-access) |
| The environment | `System.get_env/1` | [The environment and processes](03-environment-and-processes.md) |
| Other programs | `System.cmd/3`, `Port.open/2`, with no shell | [The environment and processes](03-environment-and-processes.md#running-other-programs) |
| The terminal | `IO`, in a task window | [Task windows](../guide/04-task-windows.md) |
| The network | `:gen_tcp`, `:ssl`, `:httpc`, or packages such as `Req` | [Ports, the firewall and the desktop](06-ports-firewall-desktop.md) |
| Erlang's libraries | Any OTP module, called by its atom | [Other modules](../library/10-other-modules.md#erlangs-modules) |
| Running in the background | The service manager | [Writing a service](04-writing-a-service.md) |
| Notebooks | The Livebook service | [Livebook](05-livebook.md) |

## What it cannot reach

- **The desktop.** There is no Elixir or Erlang binding to the Wimp, so a program has no windows, menus or icons. A program with a user interface serves a web page that `!Browser` opens, as Livebook does.
- **RISC OS SWIs and system variables.** No binding exists. A system variable can be passed to a program only on its command line, where it is expanded before the program runs.
- **A command shell.** ROSLIN has no `/bin/sh`, so `System.shell/1`, `:os.cmd/1`, `mix cmd` and a release's start scripts do not work.
- **Native code.** A package with a NIF, in C or Rust, cannot be built or loaded.

## The processors

`!Elixir`'s BEAM files are the same for `aarch64` and `x86_64`, but its start program and `livebook-server` are built for each. A project compiled on one machine runs on another with the same versions of `!Elixir` and `!Erlang`.

## How a program is started

| Started by | Output | Current directory |
|---|---|---|
| `*Elixir`, `*IEx`, `*Mix` in a task window | The window | The command line's |
| A double-click on an Elixir file | Its own task window | Unspecified; use `__DIR__` |
| `!Code`'s Build and Run | The Output tab | The project's |
| The service manager | The service's log | The service's directory |
| Livebook | The notebook | The notebook's runtime's |

`__DIR__` in a script is the directory of the script's file, which is the way to find files that belong with it:

```elixir
data = Path.join(__DIR__, "words.txt") |> File.read!()
```

## Where to put things

| What | Where |
|---|---|
| Projects | `Home.projects.elixir.NAME` (`/home/projects/elixir/NAME`), as `!Code` and `*Project` create them |
| Scripts | Anywhere in Home, as `NAME.exs` |
| Notebooks | `Home.Notebooks`, which the Livebook service can see |
| Mix's and Hex's caches | `~/.mix` and `~/.hex` in your home directory |
| A service | `Home.Services.!NAME` |

## See also

- [Differences from standard Elixir](../appendix/02-differences.md)

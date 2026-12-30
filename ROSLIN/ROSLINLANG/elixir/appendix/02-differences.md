# Differences from standard Elixir

`!Elixir` contains the Elixir project's own compiled release of 1.20.5 for OTP 29, unchanged, on `!Erlang`'s OTP 29.1.2. The language and its libraries behave as on any other system. This appendix lists where Elixir on ROSLIN differs from a typical installation on Linux.

## How it is built

| Property | This build |
|---|---|
| Version | Elixir 1.20.5, compiled with OTP 29 |
| Applications | `elixir`, `eex`, `ex_unit`, `iex`, `logger`, `mix` |
| BEAM files | The project's own, with their documentation, the same for both processors |
| Start programs | One ROSLIN C program, as `elixir`, `iex`, `mix` and `elixirc` |
| Erlang | `!Erlang`, which must be beside `!Elixir`, in `ROSLIN_APPS` or in `/roslin/Apps` |

## The start programs

| On Linux | On ROSLIN |
|---|---|
| `elixir`, `iex`, `mix` and `elixirc` are shell scripts | They are one C program that reads the same options |
| `--cookie C` becomes `-setcookie C` on the emulator's command line | The cookie is kept in a file in its own folder, which is removed at the end |
| Distribution starts `epmd` when a node is named | `-start_epmd false` is always given |
| `--pipe-to` runs the node in the background with `run_erl` | Refused; use a service |
| `ELIXIR_CLI_DRY_RUN` prints the command | The same |

## No command shell

ROSLIN has no `/bin/sh`. Therefore:

- `System.shell/1` and `:os.cmd/1` do not work, but `System.cmd/3` does.
- `Port.open({:spawn, command}, ...)` does not work, but `{:spawn_executable, path}` does.
- `mix cmd` runs a program, but its option `--shell` does not work.
- A release's start scripts, from `mix release`, cannot be run.
- A file's `#!` line is not obeyed. Run scripts with `*Elixir`.

## Packages

- Hex must be installed with `mix local.hex`, and packages fetched with `mix deps.get`, over the network.
- Packages with native code, NIFs in C or Rust, cannot be loaded.

## Files and the desktop

- Elixir files, `.ex` and `.exs`, have ROSLIN's own RISC OS type &A68, and double-clicking one runs it in a task window.
- Notebooks, `.livemd`, have the type &A6A, and double-clicking one opens it in Livebook.
- `riscos_file`, in `!Erlang`'s emulator, reads and sets a file's RISC OS access byte.
- There is no binding to the desktop.

## The terminal

IEx runs in a task window in its simple mode, in which Backspace, Ctrl-W and Ctrl-U work but history, completion and moving within a line do not. Escape shows the emulator's break menu.

## Livebook

Livebook runs as a service on `!Elixir`. It can be reached from this machine only and sees only `Home.Notebooks`. `!Livebook` passes its token to `!Browser`, and the token never appears on a command line.

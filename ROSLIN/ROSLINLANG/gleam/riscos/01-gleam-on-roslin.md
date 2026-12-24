# Gleam on ROSLIN

A Gleam program on ROSLIN is compiled by `!Gleam` and runs on `!Erlang`'s emulator, as the Linux program `beam.smp`. It sees what an Erlang program sees: Linux paths, the environment, sockets and signals. Gleam's own standard library reaches little of the system directly, and the rest is reached by calling Erlang. This chapter summarises what a Gleam program can reach, and how.

## What a program can reach

| Part of the system | How | See |
|---|---|---|
| Standard output and error | `gleam/io` | [Other modules](../library/09-other-modules.md#gleamio) |
| Files and directories | Erlang's `file`, through externals, or a package such as `simplifile` | [Files and the Erlang side](02-files-and-the-erlang-side.md) |
| A file's RISC OS type | The `,xxx` suffix or extension in its name | [Files and the Erlang side](02-files-and-the-erlang-side.md#file-names-and-types) |
| A file's RISC OS access | The `riscos_file` NIF, through externals | [Files and the Erlang side](02-files-and-the-erlang-side.md#the-riscos_file-module) |
| Environment variables | Erlang's `os:getenv/1`, through an Erlang module of your own | [Files and the Erlang side](02-files-and-the-erlang-side.md#the-environment) |
| Processes and messages | `gleam_erlang`, `gleam_otp` | [gleam_erlang](../library/10-gleam-erlang.md) |
| The network | Erlang's `gen_tcp`, `gen_udp`, `ssl` and `httpc`, through externals, or packages | [Writing a service](03-writing-a-service.md) |
| Running in the background | The service manager | [Writing a service](03-writing-a-service.md) |

## What it cannot reach

- **The desktop.** There is no Gleam or Erlang binding to the Wimp, so there are no windows, menus or icons. A Gleam program with a user interface serves a page to `!Browser`, or uses the terminal.
- **RISC OS SWIs and system variables.** No binding exists. A system variable reaches a program only as a command-line argument, expanded by the command line that starts it.
- **A command shell.** ROSLIN has no `/bin/sh`, so Erlang's `os:cmd/1` does not work, and nor do packages that run commands through it. Programs are run with Erlang's `open_port({spawn_executable, Path}, ...)`.
- **Native code in packages.** A package with a NIF, in C or Rust, cannot be loaded.
- **JavaScript.** ROSLIN has no run-time for the compiler's JavaScript target.

## The processors

The Gleam compiler is built for `aarch64` and `x86_64`. The BEAM files it produces are the same on both. An erlang-shipment built on one machine therefore runs on any other with `!Erlang`, and ROSLIN's own services are built once, on the build machine, for both.

## How a program is started

| Started by | Output | Current directory |
|---|---|---|
| `*Gleam run` in a task window | The window | The project's, selected with `*Dir` |
| `!Code`'s Run | `!Code`'s Output tab | The project's |
| `erl-shipment` in a task window | The window | The command line's |
| The service manager | The service's log | The service's directory |

In each case the program's `main` runs after the package's OTP application, and those it needs, have started. When `main` returns, the emulator ends.

## Where to put things

| What | Where |
|---|---|
| Your projects | `Home.projects.gleam.NAME` (`/home/projects/gleam/NAME`), as `!Code` and `*Project` create them |
| A service | `Home.Services.!NAME` (`/home/Services/!NAME`), as `!Code`'s *Install as a service* creates it |
| A service's data | Its state folder, named by `SERVICE_STATE` |
| Packages fetched from Hex | Gleam's cache in `HOME`, and each project's `build/packages` |

## See also

- [Differences from standard Gleam](../appendix/02-differences.md)

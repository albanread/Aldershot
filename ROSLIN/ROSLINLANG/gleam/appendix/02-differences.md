# Differences from standard Gleam

`!Gleam` contains the Gleam compiler 1.19.2, built from the project's release with its own locked dependencies. The language and the build tool behave as in any other build of Gleam 1.19. This appendix lists where Gleam on ROSLIN differs from a typical installation on Linux, and what that means for programs.

## How it is built

| Property | This build |
|---|---|
| Version | Gleam 1.19.2 |
| Processors | `aarch64` and `x86_64` |
| Linking | One static program, `bin/gleam-compiler`, for musl |
| Start program | `bin/gleam`, which puts `!Erlang`'s `bin` first on `PATH` |
| Erlang | `!Erlang`'s OTP 29.1.2, which must be in the same folder as `!Gleam`, or in `/roslin/Apps` |
| Targets used | Erlang only; ROSLIN has no JavaScript run-time |
| Standard library | Not shipped; fetched from Hex by each project that names it |

## Running programs

| On Linux | On ROSLIN |
|---|---|
| `gleam export erlang-shipment` writes `entrypoint.sh`, run with `entrypoint.sh run` | The script needs a shell; `!Erlang`'s `erl-shipment DIR` runs the shipment instead |
| Erlang is found on the system's `PATH` | `bin/gleam` finds `!Erlang` and puts it on `PATH` |
| A program can run commands with Erlang's `os:cmd/1` | ROSLIN has no `/bin/sh`; use `open_port({spawn_executable, Path}, ...)` |
| Services are run by an init system | The service manager runs a shipment from a `!Service` description |

## Packages

- Packages are fetched from Hex when a project that names them is built, which needs the network. The projects that `!Code` and `*Project` create name no packages, and build anywhere.
- A package with native code, a NIF in C or Rust, cannot be loaded.
- A package built with `rebar3` cannot be built, because `!Erlang` has no `rebar3`. Packages written in Gleam, or in Erlang that the build tool compiles itself, can be built.

## Files and names

- Gleam source files have the RISC OS type &A69, `Gleam`, which ROSLIN defines, taken from the extension `.gleam`. They must not have a `,a69` suffix.
- Double-clicking a Gleam file opens it in `!Code`.
- Files are accessed through Erlang, because `gleam_stdlib` provides no file access. ROSLIN adds the `riscos_file` NIF for a file's RISC OS access byte.

## The terminal

In a task window, Escape shows the emulator's break menu while a program is running. The compiler's reports appear in colour, except in an editor's task window.

## Distribution

A Gleam program has no Erlang distribution unless its service description asks for it on loopback. No node is reachable from another machine.

## The versions this manual follows

ROSLIN's own services lock `gleam_stdlib` 1.1.0, `gleam_erlang` 1.3.0 and `gleam_otp` 1.3.0, and the library chapters describe those. A project that adds the packages with `gleam add` receives the newest 1.x versions, which may contain more.

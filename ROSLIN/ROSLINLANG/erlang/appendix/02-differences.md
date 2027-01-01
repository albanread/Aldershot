# Differences from standard Erlang

`!Erlang` contains Erlang/OTP 29.1.2, built from the unchanged release with one small change to `os_mon`. The language, the emulator and the libraries behave as in any other build of OTP 29 for Linux. This appendix lists where `!Erlang` differs from a typical Linux installation, and what that means for programs.

## How it is built

| Property | This build |
|---|---|
| Version | OTP 29.1.2; ERTS 17.1.1; STDLIB 8.1.1 |
| Processors | `aarch64` and `x86_64`, 64-bit |
| C library | musl, linked statically |
| Compiler | Clang, through zig 0.15 |
| Linking | Static programs; no shared libraries |
| Emulator | `beam.smp`, with the just-in-time compiler |
| NIFs and drivers | Linked into the emulator: `crypto`'s, `asn1`'s, ROSLIN's `riscos_file`, and OTP's static drivers |
| TLS and hashes | OpenSSL, linked in |
| Termcap | None; the shell runs in its simple mode |
| Documentation chunks | Not built; `h/1` finds no documentation for OTP's modules |
| Source | Each application's `src` is included |

## The start programs

| On Linux | On ROSLIN |
|---|---|
| `erl` is a shell script | `erl` is a C program that does what the script does |
| `erl` finds OTP from the script's installed paths | `erl` finds OTP from its own location, so `!Erlang` can be moved |
| No address-space adjustment | Under an address-space limit, `erl` adds `+MMscs` and `+MIscs` to fit |
| `start`, `start_erl`, `run_erl`, `to_erl` run embedded systems | They need a shell, and do not work |
| Gleam's `entrypoint.sh run` starts a shipment | `erl-shipment DIR` does the same |
| No such program | `erl-service-shell`, as `*ServiceShell`, opens a shell in a service |

## Left out

- `wx`, `observer`, `debugger`, `et`: no wxWidgets.
- `jinterface`: no Java.
- The ODBC port program: `odbc`'s modules are present but cannot connect.
- `rebar3` and `erlang.mk`, which are not part of OTP.

## No command shell

ROSLIN has no `/bin/sh`. Therefore:

- `os:cmd/1` does not work.
- `open_port({spawn, Command}, ...)` does not work. `open_port({spawn_executable, Path}, [{args, Args}])` does.
- Escripts and other files that start with `#!` are not run by the kernel. Run them with `*Escript`.

`os_mon` is changed to start its helpers with `spawn_executable`, so that it works.

## No shared libraries

The emulator is one static program that loads no shared library. A NIF or driver that is not linked into the emulator cannot be used, so a package from Hex that includes C, C++ or Rust code fails when it first calls its native part.

## Distribution

- Nothing starts `epmd`, and no firewall rule lets another machine reach a node.
- A service's node, with `distribution loopback`, is on 127.0.0.1 only, without `epmd`, with a cookie that the manager creates.
- `!Elixir`'s programs always add `-start_epmd false`.

## The terminal

The shell runs in a task window in its simple mode, because the emulator has no termcap. Backspace, Ctrl-W and Ctrl-U work, but history, cursor movement within a line, completion and the Ctrl-G user switch command do not. Escape shows the break menu.

## Files and names

- Paths are Linux paths. `,xxx` suffixes and extensions determine RISC OS file types.
- `.erl` and `.hrl` files are Text to the Filer, and a double-click opens them in the text editor. `.beam` files are Data, and no double-click action is set for them.
- `riscos_file`, ROSLIN's own NIF, reads and sets the RISC OS access byte. Its Erlang module is included in each program that uses it.

## Services

ROSLIN's service manager runs background programs. It passes sockets using systemd's variable names, `LISTEN_FDS` and `LISTEN_PID`, but its readiness descriptor is `SERVICE_NOTIFY`, a pipe, not systemd's `NOTIFY_SOCKET`. A library that uses systemd's notification protocol cannot reach it. See [Writing a service](../riscos/04-writing-a-service.md).

## Where packages come from

Erlang packages from Hex are fetched by `rebar3`, `mix` or `gleam`. `!Erlang` has no `rebar3`. `!Elixir`'s `mix` and `!Gleam`'s `gleam` fetch packages for their own projects, which can include Erlang packages, when the network is reachable. A pure Erlang package's source can also be copied into a project and compiled with `erlc`.

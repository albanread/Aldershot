# What the BEAM is

The **BEAM** is the virtual machine that runs Erlang programs, and the programs of the other languages compiled for it. ROSLIN recommends it for services: programs that run in the background for weeks, answer other machines, and must carry on when part of them fails. This part of the book describes the ideas the BEAM is built on, what they cost, and how ROSLIN uses them. This chapter introduces the machine, the libraries that come with it, the three languages ROSLIN provides for it, and the applications that contain them.

## The virtual machine

An Erlang program is compiled to **BEAM files**, `NAME.beam`, one for each module. A BEAM file contains the module's functions as instructions for the virtual machine, a table of the atoms and literals it uses, and the names of the functions it exports. It contains no machine code, so the same file runs on every processor.

The program that runs BEAM files is the **emulator**. On Linux it is `beam.smp`, started by `erl`. Together with the BEAM files it needs, it forms a running system, called a **node**. The emulator:

- loads modules, and can load a new version of a module while the old one is in use;
- runs the program as many small **processes**, each with its own memory, which share nothing and communicate only by sending messages;
- divides the processors' time between the processes itself, on a few of its own Linux threads;
- reclaims memory for each process separately;
- carries signals between processes when one fails, so that others can act on the failure;
- communicates with the operating system through **ports**, for files, sockets and other programs, and through **NIFs**, functions written in C and linked into the emulator.

The emulator of OTP 29 has a just-in-time compiler, **BeamAsm**, for `x86_64` and `aarch64`. It translates each module into machine code when the module is loaded, so instructions are not interpreted one at a time as the program runs. A BEAM file is still the same on both processors, because the translation is done on the machine that loads it.

A BEAM process is not a Linux process. To Linux, a whole node is one program, `beam.smp`, with a small helper, `erl_child_setup`, which starts other programs for it. Everything this part of the book calls a process is a process inside the emulator, unless stated otherwise.

## OTP

**OTP** is the set of libraries and conventions that come with the emulator. The name stood for the Open Telecom Platform, but it is now only the name of the distribution, Erlang/OTP. It is organised as **applications**, each of which is a directory of modules with its own description. These matter most to a service:

| Application | Provides |
|---|---|
| `erts` | The run-time system: the emulator and its programs |
| `kernel` | Code loading, files, sockets, distribution, the logger |
| `stdlib` | Data structures, strings, the shell, and the behaviours `gen_server`, `gen_statem`, `gen_event` and `supervisor` |
| `sasl` | Release handling and its reports |
| `crypto`, `public_key`, `ssl`, `ssh` | Cryptography and secure connections |
| `inets` | An HTTP client and server |
| `mnesia` | A database, in memory or on disc |
| `runtime_tools` | Tracing and inspection of a running node |

OTP is also a way of arranging a program. A **behaviour** is an OTP module that handles the general part of a common kind of process, such as a server or a supervisor, and calls functions written by the programmer for the particular part. Programs built from behaviours are built from parts that every BEAM programmer recognises, and that OTP's tools know how to inspect, stop and restart. [OTP behaviours](06-otp-behaviours.md) describes them.

## The languages

Several languages compile to BEAM files. A module written in one can call a module written in another directly, because at run time they are all BEAM modules. ROSLIN provides three.

| Language | Version | Typing | Compiler | Written as |
|---|---|---|---|---|
| Gleam | 1.19 | Static, checked by the compiler | A program written in Rust, which translates Gleam into Erlang source for Erlang's compiler to compile | `NAME.gleam` |
| Elixir | 1.20.5 | Dynamic, with a type checker in the compiler that warns | Elixir's own, running on the emulator | `NAME.ex`, `NAME.exs` |
| Erlang | OTP 29.1.2 | Dynamic | `erlc`, running on the emulator | `NAME.erl` |

Each language names its modules in its own way. Erlang's module `lists` is the atom `lists`. Elixir's module `Notes.Store` is the atom `'Elixir.Notes.Store'`. Gleam's module `backup/copier`, in the package `backup`, is the atom `backup@copier`. These are the names to use when one language calls another, or when a shell lists the processes of a program written in another.

ROSLIN recommends Gleam first for services, and Elixir second. Erlang is the base for both, and the language of OTP's own documentation and source. [The three languages compared](10-the-three-languages-compared.md) gives the reasons.

## How ROSLIN carries it

| Application | Contains | Needs |
|---|---|---|
| `!Erlang` | Erlang/OTP 29.1.2, with the run-time system ERTS 17.1.1 | Nothing else |
| `!Elixir` | Elixir 1.20.5, compiled for OTP 29, and `livebook-server` | `!Erlang` |
| `!Gleam` | The Gleam 1.19 compiler | `!Erlang` |

`!Erlang` is built from OTP's source as static Linux programs, for `aarch64` and `x86_64`, and each machine carries the build for its processor. A ROSLIN program cannot load a shared library, so every NIF and driver that OTP would load at run time, such as `crypto`'s, is linked into the emulator, `beam.smp`, which is therefore one static program. ROSLIN's own NIF, `riscos_file`, which reads and sets a file's RISC OS access byte, is linked in with them. The just-in-time compiler is enabled for both processors.

Some of OTP is omitted: `wx` and the graphical tools built on it, `observer`, `debugger` and `et`; `jinterface`, which needs Java; and the ODBC driver. The rest is present, including `mnesia`, `ssl`, `ssh` and `inets`. [The !Erlang application](../../erlang/guide/01-the-application.md#what-is-included) lists what is included.

OTP's `erl` and Elixir's `elixir` are shell scripts on other systems, but ROSLIN has no `/bin/sh`. On ROSLIN each is therefore a small C program that does the same work. The same `erl` program, under other names, runs a Gleam program exported for deployment (`erl-shipment`) and opens a shell inside a running service (`erl-service-shell`, the command `*ServiceShell`).

The emulator's compiled modules, the BEAM files, are the same for both processors. A Gleam service is compiled once and runs on every ROSLIN machine.

## What a ROSLIN program on the BEAM cannot do

These limits apply to every BEAM language on ROSLIN. The language manuals give the details.

- **Run a command line.** ROSLIN has no `/bin/sh`, so Erlang's `os:cmd/1`, `open_port({spawn, Command}, ...)` and Elixir's `System.shell/1`, which hand a command line to the shell, fail. A program is run directly with `open_port({spawn_executable, Path}, ...)`, or Elixir's `System.cmd/3`. See [The environment and processes](../../erlang/riscos/03-environment-and-processes.md#running-other-programs).
- **Load native code.** A package that includes its own NIF, in C or Rust, cannot be loaded.
- **Use the desktop.** There is no binding to the Wimp. A program with a user interface serves a page to `!Browser`, as Livebook does.
- **Reach another machine's node.** Distribution, the BEAM's way of joining nodes, is disabled unless a service asks for it, and is then available only on the loopback address. See [Hot code and distribution](08-hot-code-and-distribution.md).

Two differences concern files. Erlang has no RISC OS file type of its own: its source files, `NAME.erl`, are Text, and its compiled modules, `NAME.beam`, are Data. Elixir's files have the type &A68 and Gleam's &A69, both of which are ROSLIN's own. In addition, `!Gleam` does not contain Gleam's standard library, so a Gleam project that uses `gleam_stdlib` fetches it from Hex, the package repository of the BEAM languages, when it is first built.

## The rest of this part

| Chapter | Describes |
|---|---|
| [Processes](02-processes.md) | What a BEAM process is, how it is scheduled, and its memory |
| [Messages](03-messages.md) | How processes communicate, and what that costs |
| [Failure and links](04-failure-and-links.md) | How one process learns that another has failed |
| [Supervisors](05-supervisors.md) | Processes that start others again, and how they fit inside the service manager |
| [OTP behaviours](06-otp-behaviours.md) | Servers, state machines, applications, and how ROSLIN starts them |
| [State and storage](07-state-and-storage.md) | Where a service keeps what it knows |
| [Hot code and distribution](08-hot-code-and-distribution.md) | Changing code in a running node, and joining nodes |
| [Observing a running service](09-observing-a-running-service.md) | Looking inside a live service |
| [The three languages compared](10-the-three-languages-compared.md) | Gleam, Elixir and Erlang, with the same service in each |

## See also

- [Erlang on ROSLIN](../../erlang/riscos/01-erlang-on-roslin.md)
- [Elixir on ROSLIN](../../elixir/riscos/01-elixir-on-roslin.md)
- [Gleam on ROSLIN](../../gleam/riscos/01-gleam-on-roslin.md)

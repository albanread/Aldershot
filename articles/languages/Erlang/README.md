# Erlang

*24 December 2026*

## Introduction

Erlang is the language under ROSLIN's services. ROSLIN carries Erlang/OTP
whole, as the application !Erlang, and Elixir and Gleam run on the same
emulator.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it;
- what it is good for, and what we use it for;
- a small program;
- the screenshots.

---

## 1 The language

Erlang was designed at Ericsson's Computer Science Laboratory in Sweden,
from 1986, by Joe Armstrong, Robert Virding and Mike Williams, to program
telephone exchanges. An exchange must run for years, handle many calls at
once and keep working when one part fails, and the language was shaped
around those needs.

- A program is made of many small processes. They share no memory and
  talk only by sending messages.
- A process that fails ends alone. Another process, its supervisor, is
  told, and can start it again.
- Data does not change once made, and functions choose what to do by
  pattern matching on their arguments.
- Code can be replaced in a running system.

The first implementation was an interpreter written in Prolog. It was
followed by a virtual machine, and the one in use today is the BEAM.
Ericsson released Erlang as open source in 1998, with its library, the
Open Telecom Platform (OTP). OTP holds what most servers need:
supervisors, generic servers, state machines, a database (Mnesia),
networking and logging.

Erlang's model of processes and supervisors has been taken up well beyond
telephony. Elixir and Gleam are later languages for the same virtual
machine, and the actor libraries of several other languages follow its
pattern.

---

## 2 Erlang in ROSLIN

| | |
| --- | --- |
| Application | !Erlang |
| Version | Erlang/OTP 29.1.2 |
| Commands | `*Erl`, `*Erlc`, `*Escript`, `*ServiceShell` |
| File type | none: `.erl` files show as Data |
| Runs as | the BEAM, with its just-in-time compiler, on `aarch64` and `x86_64` |
| Licence | OTP: Apache License 2.0. ROSLIN's own parts: MIT OR Apache-2.0 |

We build OTP from its own sources as static Linux programs for both of
ROSLIN's processors, with the JIT on. A static program cannot load a
shared library, so the native parts OTP usually loads, such as `crypto`'s
and `asn1`'s, are linked into the emulator. A few applications are left
out: wx, ODBC, Java, observer, the graphical debugger and et.

What is ours is small:

- **`erl`.** OTP's `erl` is a shell script, and ROSLIN has no command
  shell of that kind, so !Erlang's `erl` is a small C program that does
  the same work. The same program runs Gleam's compiled programs and
  `*ServiceShell`, which opens an Erlang shell inside a running service.
- **`riscos_file`.** A module of our own, with a native part, reads and
  sets a file's RISC OS access byte, which ROSLIN keeps in an extended
  attribute.
- **One change to OTP.** `os_mon` starts a program through a command
  shell; we changed it to start the program directly.

Double-clicking !Erlang opens the shell in a task window. Programs print
to the task window. Erlang has no binding to the Wimp: an Erlang program
on ROSLIN is a command or a service.

ROSLIN's service manager runs Erlang programs as services. Each is off
until the user starts it, and Erlang's distribution, by which Erlang
systems talk to each other, is on only for a service that asks for it,
and then only on the machine's own loopback address.

!Code has an Erlang project, built with `erlc` and a Makefile. The manual,
[*Erlang on ROSLIN*](../../../ROSLIN/ROSLINLANG/erlang/README.md),
describes using Erlang, the language and the library, and has a part on
RISC OS and ROSLIN that covers file names, processes, writing a service,
the service shell, ports and the firewall.

---

## 3 What it is good for

Erlang is at its best in programs that run for a long time and talk to
many others at once:

- servers and network services, chat and messaging systems;
- systems that must keep running when part of them fails;
- programs with many independent activities, each simply a process.

It is a poor choice for heavy arithmetic, and it has no desktop windows on
ROSLIN.

We use the BEAM for ROSLIN's services. The services themselves are
written in Gleam and Elixir, with small Erlang modules where they need
something Erlang has and Gleam does not.

---

## 4 An example

This is `hello.erl`, from the manual:

```erlang
-module(hello).
-export([start/0]).

start() ->
    io:format("Hello from Erlang/OTP ~s~n", [erlang:system_info(otp_release)]),
    [io:format("~p squared is ~p~n", [N, N * N]) || N <- lists:seq(1, 5)],
    ok.
```

In a task window, in the directory that holds it:

```
*Erlc hello.erl
*Erl -noshell -s hello start -s init stop
```

`*Erlc` makes `hello.beam`, and `*Erl` runs `hello:start()`.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!Erlang's shell: a process is made, sent a message, and answers](erlang-shell.png)

*!Erlang's shell: a process is made, sent a message, and answers.*

![The program above, compiled and run](erlang-hello.png)

*The program above, compiled and run.*

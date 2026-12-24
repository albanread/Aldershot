# Elixir

*24 December 2026*

## Introduction

Elixir is a language for the Erlang virtual machine, with a syntax of its
own, macros and a build tool. ROSLIN carries it as !Elixir, on !Erlang's
emulator, and runs Livebook, Elixir's notebook, as a service.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it, and !Livebook;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Elixir was created by José Valim at Plataformatec in Brazil, and first
released in 2012. It compiles to the same byte code as Erlang and runs on
the same virtual machine, the BEAM, so it has Erlang's processes,
messages and supervisors, and can call any Erlang library directly.

What it adds is mostly for the programmer:

- a syntax that many find easier to read than Erlang's;
- macros, which let a library add constructs to the language;
- protocols, for code that works on many kinds of data;
- Mix, which makes, builds and tests projects, and Hex, the package
  manager shared with Erlang and Gleam;
- IEx, an interactive shell with help built in.

The Phoenix web framework made Elixir widely known. Livebook, a notebook
for Elixir in the manner of Jupyter, was started in 2021 by Valim and his
colleagues at Dashbit.

---

## 2 Elixir in ROSLIN

| | |
| --- | --- |
| Applications | !Elixir, !Livebook |
| Version | Elixir 1.20.5 on Erlang/OTP 29; Livebook 0.19.10 |
| Commands | `*Elixir`, `*IEx`, `*Mix`, `*Elixirc` |
| File types | &A68 `Elixir` (`.ex`, `.exs`); &A6A `LiveMD` (`.livemd`) |
| Runs as | byte code on !Erlang's BEAM, with its JIT, on `aarch64` and `x86_64` |
| Licence | Elixir and Livebook: Apache License 2.0. ROSLIN's own parts: MIT OR Apache-2.0 |

Elixir is upstream's own release for OTP 29, unchanged. Its byte code is
the same on both processors, so only the programs that start it are built
for each. Upstream starts Elixir with shell scripts; ROSLIN has no such
shell, so `elixir`, `iex`, `mix` and `elixirc` are one small C program of
ours.

- Double-clicking !Elixir opens IEx in a task window.
- Double-clicking an Elixir file runs it in a task window.
- !Code knows Elixir: colouring, Build (`mix compile`), Run, and errors
  taken from the output and marked at their lines. It has an Elixir
  project template.
- Elixir has no binding to the Wimp. A program is a command or a service.

### !Livebook

Livebook runs as one of ROSLIN's services, on the machine's own loopback
address, and is shown in !Browser. !Livebook is the desktop side, written
in C++: an icon on the icon bar, which starts the service, hands the
login to !Browser and opens `.livemd` files by a double-click. Inside
the service, a small Elixir application of ours tells the service manager
when Livebook is ready. Livebook itself is unchanged, and the notebooks
are kept in Home's Notebooks.

The manual, [*Elixir on
ROSLIN*](../../../ROSLIN/ROSLINLANG/elixir/README.md), has a part on RISC
OS and ROSLIN: files and file types, processes, writing a service,
Livebook, ports and the firewall.

---

## 3 What it is good for

Elixir is good for the same programs as Erlang, and is the more common
choice for new ones:

- web applications and APIs, with Phoenix;
- services that run for a long time and handle many connections;
- data pipelines and background jobs;
- exploring data and writing notes with live code, in Livebook.

In ROSLIN, Livebook is the main use: a notebook that runs on the machine
itself, with no account and nothing sent elsewhere.

---

## 4 An example

This is `hello.exs`, from the manual. Double-clicking it runs it in a
task window:

```elixir
name = IO.gets("What is your name? ") |> String.trim()
IO.puts("Hello, #{name}! This is Elixir #{System.version()} on OTP #{System.otp_release()}.")

for n <- 1..5 do
  IO.puts("#{n} squared is #{n * n}")
end
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![IEx in a task window; the last three lines start a process and receive its answer](elixir-iex.png)

*IEx in a task window; the last three lines start a process and receive its
answer.*

![The program above](elixir-hello.png)

*The program above.*

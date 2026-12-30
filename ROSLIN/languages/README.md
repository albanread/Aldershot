# The Languages of ROSLIN

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

*30 December 2026*

**This is not RISC OS.** ROSLIN is a desktop inspired by RISC OS,
running on a Linux kernel. The languages below are ROSLIN's,
as ROSLIN rr38 builds and runs them.

## Introduction

ROSLIN ships twenty-one programming languages, counting C and C++ as one
and Tcl with Tk. Some are upstream's, built for ROSLIN's two processors,
`aarch64` and `x86_64`, with a RISC OS library of ours beside them. Some
are our own implementations: BBC BASIC's compiler, FasterBASIC, BCPL,
Modula-2, Pascal, Oberon, Beef, Forth, Logo, Dylan, Lua and the Smalltalk
virtual machine.

Each article below is a short portrait of one language: where it came
from, how ROSLIN runs it, what it is good for, a small program, and
pictures of it at work, which were taken in ROSLIN rr4.

Each language has a manual, which ROSLIN itself shows in !Books. They are
published beside these articles, in
[ROSLINLANG](../ROSLINLANG/README.md), and each article links to
its own. Pascal, Oberon and Beef have a manual but no article yet, and the
table links to it.

---

| Language | Application | How ROSLIN runs it | Whose |
| --- | --- | --- | --- |
| [BBC BASIC](BBCBASIC/README.md) | !BASIC, !WimpBASIC, `*RosBas` | interpreted by RISC OS 5's BASIC translated into C, or compiled by ROSBAS | RISC OS Open's interpreter; our compiler |
| [FasterBASIC](FasterBASIC/README.md) | !FasterBASIC | compiled by LLVM in memory, then run | ours |
| [BCPL](BCPL/README.md) | !BCPL | compiled by LLVM in memory, then run | ours (MacBCPL) |
| [Modula-2](Modula-2/README.md) | !Modula2, !ModulaIDE | compiled by LLVM in memory, or built as a program | ours (MacModula2) |
| [Pascal](../ROSLINLANG/pascal/README.md) (manual) | !Pascal | compiled to machine code in memory, or built as a program | ours; it follows HighSpeed Pascal, which is close to Turbo Pascal 5 |
| [Oberon](../ROSLINLANG/oberon/README.md) (manual) | !Oberon, !OberonIDE | Component Pascal, compiled to machine code, or built as a program | ours |
| [Beef](../ROSLINLANG/beef/README.md) (manual) | !Beef, !BeefIDE | compiled by LLVM in memory, or built as a program; early, and not yet the whole language | our compiler (NewBF); the language and parts of the library, BeefyTech |
| [Forth](Forth/README.md) | !Forth | each definition compiled to machine code as it is read | ours (F66) |
| [Logo](Logo/README.md) | !Logo, !LogoIDE | compiled as it runs, by a quick compiler and then LLVM | ours (ROSLIN Logo) |
| [Dylan](Dylan/README.md) | !Dylan, !DylanIDE | compiled by LLVM in memory, or built as a program | ours (NewOpenDylan) |
| [Common Lisp](Lisp/README.md) | !Lisp, !Lem, !LispIDE | SBCL, compiled to machine code | SBCL and Lem; our desktop and packages |
| [Scheme](Scheme/README.md) | !Scheme | Chez Scheme, compiled to machine code | Chez Scheme; our editor and REPL |
| [Smalltalk](Smalltalk/README.md) | !Smalltalk | MACVM: interpreted, the busiest methods compiled | ours (MACVM) |
| [Python](Python/README.md) | !Python3, !IDLE, !Turtle | CPython 3.14, interpreted | CPython; our launcher and our window and game pane modules |
| [Lua](Lua/README.md) | !LuaJIT | NewLua, compiled as it runs | ours (NewLua), for LuaJIT's dialect; RiscLua's library and ours |
| [Tcl and Tk](Tcl/README.md) | !Tcl, !Wish | Tcl 9.1, interpreted | Tcl and Tk; our RISC OS packages and Tk port |
| [Mojo](Mojo/README.md) | the SDK, `*Mojo` | compiled ahead of time | our fork of Modular's compiler; our `riscos` package |
| [C and C++](C/README.md) | the SDK, `*CC`, !CppIDE | clang 22, compiled ahead of time | LLVM; our libraries |
| [Erlang](Erlang/README.md) | !Erlang | the BEAM, with its JIT | Erlang/OTP |
| [Elixir](Elixir/README.md) | !Elixir, !Livebook | on the BEAM | Elixir and Livebook |
| [Gleam](Gleam/README.md) | !Gleam | compiled to Erlang, on the BEAM | Gleam; our services |

[Benchmarks: the Machines and the Languages](../../BOX/articles/16-Benchmarks.md) times
most of these languages on the same three programs, in BOX.

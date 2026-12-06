# The Languages of ROSLIN

*6 December 2026*

**This is not RISC OS.** ROSLIN is a RISC OS desktop and application
environment running on a Linux kernel. The languages below are ROSLIN's,
as ROSLIN builds and runs them.

## Introduction

ROSLIN ships eighteen programming languages, counting C and C++ as one
and Tcl with Tk. Some are upstream's, built for ROSLIN's two processors,
`aarch64` and `x86_64`, with a RISC OS library of ours beside them. Some
are our own implementations: BBC BASIC's compiler, FasterBASIC, BCPL,
Modula-2, Forth, Logo, Dylan and the Smalltalk virtual machine.

Each article below is a short portrait of one language: where it came
from, how ROSLIN runs it, what it is good for, a small program, and
pictures of it at work. The pictures are to come, from ROSLIN rr4.

Each language has a reference manual in ROSLIN itself, in !Manuals and
!ViewHelp, except Logo and Dylan, whose manuals are still to be written.

---

| Language | Application | How ROSLIN runs it | Whose |
| --- | --- | --- | --- |
| [BBC BASIC](BBCBASIC/README.md) | !BASIC, `*RosBas` | interpreted by RISC OS 5's BASIC translated into C, or compiled by ROSBAS | RISC OS Open's interpreter; our compiler |
| [FasterBASIC](FasterBASIC/README.md) | !FasterBASIC | compiled by LLVM in memory, then run | ours |
| [BCPL](BCPL/README.md) | !BCPL | compiled by LLVM in memory, then run | ours (MacBCPL) |
| [Modula-2](Modula-2/README.md) | !Modula2 | compiled by LLVM in memory, or built as a program | ours (MacModula2) |
| [Forth](Forth/README.md) | !F66 | each definition compiled to machine code as it is read | ours (F66) |
| [Logo](Logo/README.md) | !Logo | compiled by LLVM as it runs | ours (ROSLIN Logo), new in rr3 |
| [Dylan](Dylan/README.md) | !Dylan | compiled by LLVM in memory, or built as a program | ours (NewOpenDylan), new in rr3 |
| [Common Lisp](Lisp/README.md) | !Lisp, !Lem | SBCL, compiled to machine code | SBCL and Lem; our desktop and packages |
| [Scheme](Scheme/README.md) | !Scheme | Chez Scheme, compiled to machine code | Chez Scheme; our editor and REPL |
| [Smalltalk](Smalltalk/README.md) | !Smalltalk | MACVM: interpreted, the busiest methods compiled | ours (MACVM) |
| [Python](Python/README.md) | !Python3, !IDLE, !Turtle | CPython 3.14, interpreted | CPython; our launcher and game pane module |
| [Lua](Lua/README.md) | !LuaJIT | LuaJIT 2.1, JIT on Arm | LuaJIT and RiscLua; our libraries |
| [Tcl and Tk](Tcl/README.md) | !Tcl, !Wish | Tcl 9.1, interpreted | Tcl and Tk; our RISC OS packages and Tk port |
| [Mojo](Mojo/README.md) | the SDK, `*Mojo` | compiled ahead of time | our fork of Modular's compiler; our `riscos` package |
| [C and C++](C/README.md) | the SDK, `*CC` | clang 22, compiled ahead of time | LLVM; our libraries |
| [Erlang](Erlang/README.md) | !Erlang | the BEAM, with its JIT | Erlang/OTP |
| [Elixir](Elixir/README.md) | !Elixir, !Livebook | on the BEAM | Elixir and Livebook |
| [Gleam](Gleam/README.md) | !Gleam | compiled to Erlang, on the BEAM | Gleam; our services |

[Benchmarks: the Machines and the Languages](../16-Benchmarks.md) times
most of these languages on the same three programs, in BOX.

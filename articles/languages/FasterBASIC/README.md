# FasterBASIC

*24 December 2026*

## Introduction

FasterBASIC is a structured, compiled BASIC in the tradition of
Microsoft's QuickBASIC, with types, classes and collections. It is our
own, written in Zig, and compiled to machine code by LLVM. It is the
application !FasterBASIC.

This article covers:

- the language and where it came from;
- how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

BASIC was designed in 1964 at Dartmouth College by John Kemeny and Thomas
Kurtz. By the late 1980s the BASICs of personal computers had lost their
line numbers and gained structure: Microsoft's QuickBASIC (1985) gave
BASIC named subroutines and functions, block `IF` and `SELECT CASE`,
types of the programmer's own, and an editor in which a program was
written and run in one place.

FasterBASIC follows that line. It is a BASIC for programs of some size:

- `SUB` and `FUNCTION`, with typed parameters and local variables;
- integers, floating-point numbers and strings, arrays, and user-defined
  types;
- classes with methods and inheritance, abstract classes, and members that
  are `PRIVATE` or `READONLY`;
- lists and hash maps built into the language;
- `THROW` and `ASSERT` for errors, and `WORKER` for work on other cores;
- `DATA` and `READ`, and the familiar statements of BASIC.

Line numbers are not needed, but an older program that has them, with its
`GOTO` and `GOSUB`, compiles too. The language also has `TRY` and `CATCH`,
which ROSLIN's build does not compile yet.

---

## 2 FasterBASIC in ROSLIN

| | |
| --- | --- |
| Application | !FasterBASIC |
| Command | `*FasterBASIC [-c] FILE` |
| File type | &A75 `FBasic` |
| Runs as | compiled by LLVM to machine code in memory, then run, on `aarch64` and `x86_64` |
| Licence | FasterBASIC: MIT OR Apache-2.0. Zig: MIT. LLVM: Apache-2.0 with the LLVM exception |

FasterBASIC is ours. Its compiler and run-time library are written in
Zig, in a fork of the Zig compiler that adds BASIC as a language of its
own, and its code is generated through LLVM. On ROSLIN the compiler
makes machine code in memory and runs it at once in the same process;
nothing is written to disc, unless the IDE is asked to build a program
file. An earlier FasterBASIC generated code through
QBE, for Apple silicon alone; the LLVM edition replaced it, to cover both
processors.

FasterBASIC, BCPL and Modula-2 are built round the same small host program
on ROSLIN, and with the same LLVM.

### The desktop

- Double-clicking !FasterBASIC opens its IDE, in the style of QuickBASIC
  and Turbo Pascal: F5 runs the program, F9 checks it, and F8 goes to each
  error.
- `SCREEN`, `PSET`, `LINE`, `RECT`, `CIRCLE`, `DRAWTEXT` and `VSYNC` draw
  in !GraphTask, by VDU codes, or on the game pane. There are sprites and a
  palette too.
- `SYS` calls a SWI, and `PEEK`, `POKE` and `BLOCK` reach memory, so a
  program can open Declaritive windows.
- !Code knows FasterBASIC: colouring, F1 on a keyword, Build and Run.
- The examples include `Bounce`, `Counter`, `Shapes` and `Sieve`.

The manual,
[*FasterBASIC*](../../../ROSLIN/ROSLINLANG/fasterbasic/README.md), covers
the IDE, the language and library, and a part on RISC OS and ROSLIN: SYS
and memory, files, graphics, Declaritive and the environment.

---

## 3 What it is good for

- Programs that outgrow BBC BASIC but should stay in BASIC.
- Games and animations, drawn in !GraphTask or on the game pane.
- Numerical work: being compiled, it is many times faster than an
  interpreted BASIC.
- Teaching structured programming, with types and classes, in a
  language that reads easily.

---

## 4 An example

From `Bounce`, in !FasterBASIC's Examples: a ball that bounces in a
window of its own.

```basic
SCREEN 640, 480
x = 320 : y = 240 : dx = 5 : dy = 3
FOR frame = 1 TO 1800
    GCLS 0
    RECT 0, 0, 640, 480, &H3060C0, 0
    CIRCLEF x, y, 20, &HFFC020
    DRAWTEXT 10, 10, "Bounce", &HFFFFFF
    VSYNC
    x = x + dx : y = y + dy
    IF x < 20 OR x > 620 THEN dx = -dx
    IF y < 20 OR y > 460 THEN dy = -dy
NEXT frame
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!FasterBASIC's IDE: the Sieve example run with F5, its output below](fasterbasic-ide.png)

*!FasterBASIC's IDE: the `Sieve` example run with F5, its output below.*

![Bounce running in !GraphTask](fasterbasic-bounce.png)

*`Bounce` running in !GraphTask.*

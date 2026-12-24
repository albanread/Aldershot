# BCPL

*24 December 2026*

## Introduction

BCPL is the small systems language from which B, and then C, were made.
ROSLIN's BCPL is MacBCPL, our own compiler for a modern dialect, written
in Rust over LLVM. It is the application !BCPL.

This article covers:

- the language and where it came from;
- how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

BCPL, the Basic Combined Programming Language, was designed by Martin
Richards at the University of Cambridge in 1966 and 1967, as a simpler
language for writing compilers than CPL, from which it came.

- It has one type, the word. A word is a number, an address, a character
  or a truth value according to what is done with it.
- Blocks are written in section brackets, `$(` and `$)`.
- Its compiler made an intermediate code, OCODE, and later INTCODE and
  Cintcode, which made BCPL easy to carry to a new machine.

Ken Thompson made B from BCPL at Bell Labs, and Dennis Ritchie made C from
B. BCPL itself was used for operating systems: TRIPOS, at Cambridge, from
which the Commodore Amiga's AmigaDOS was made, and the Xerox Alto's first
software. Acornsoft sold a BCPL for the BBC Microcomputer.

---

## 2 BCPL in ROSLIN

| | |
| --- | --- |
| Application | !BCPL |
| Command | `*BCPL [-c] FILE` |
| File type | &A76 `BCPL` |
| Runs as | compiled by LLVM to machine code in memory, then run from `START`, on `aarch64` and `x86_64` |
| Licence | MacBCPL: MIT OR Apache-2.0. LLVM: Apache-2.0 with the LLVM exception |

MacBCPL is ours. It descends from our NewBCPL, which recreated the modern
dialect of an earlier compiler, NBCPL. The dialect keeps BCPL's word and
its syntax, and adds:

- IEEE floating-point numbers;
- classes, with inheritance, abstract classes, and managed classes, whose
  objects are given back at the end of their block;
- lists, and packed pairs, quads and octs;
- `FOREACH`.

The compiler is written in Rust and generates code through LLVM. On ROSLIN
it compiles a program in memory and runs it at once; nothing is written to
disc, unless the IDE is asked to build a program file. Memory is managed by
hand and by scope; there is no collector. The library is `libhdr`, with
modules for maths, geometry, RISC OS and Declaritive.

### The desktop

- Double-clicking !BCPL opens the IDE that !BCPL shares with Modula-2 and
  FasterBASIC: F5 runs, F9 compiles, and an error puts the caret at its line.
- `SYS` and `XSYS` call SWIs with 64-bit registers, and the `riscos`
  module wraps the common ones. RISC OS's streams are BCPL's streams.
- `declaritive.bcl` opens Declaritive windows, and the `gamepane_`
  routines draw on the game pane; VDU output draws in !GraphTask.
- !Code knows BCPL: colouring, F1 on a library name, Build and Run.
- The examples include `Hello`, `Lines`, `Mandelbrot` and `Primes`.

The manual, [*BCPL*](../../../ROSLIN/ROSLINLANG/bcpl/README.md), covers the
application, the language and library, and a part on RISC OS and ROSLIN:
SWI calls, files, Declaritive, the game pane, graphics and sound.

---

## 3 What it is good for

- Seeing where C came from, in a language small enough to learn in an
  afternoon.
- Systems programs and tools that work in words and addresses.
- Compilers and interpreters, its first purpose.
- Small programs with SWIs and windows, and graphics on the game pane.

---

## 4 An example

The manual's first program:

```bcpl
// Squares: a first BCPL program
LET START() BE $(
    WRITES("Hello from BCPL*N")
    FOR i = 1 TO 5 DO
        WRITEF("%d squared is %d*N", i, i * i)
$)
```

`*N` is BCPL's newline in a string.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!BCPL's IDE: the Primes example, which asks for a limit in the output pane](bcpl-ide.png)

*!BCPL's IDE: the `Primes` example, which asks for a limit in the output
pane.*

![The program above, run by *BCPL in a task window](bcpl-run.png)

*The program above, run by `*BCPL` in a task window.*

![The Lines example on the game pane](bcpl-lines.png)

*The `Lines` example on the game pane.*

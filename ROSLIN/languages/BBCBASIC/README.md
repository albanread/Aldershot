# BBC BASIC

*30 December 2026*

## Introduction

BBC BASIC is RISC OS's own language, and the one most RISC OS users wrote
first. ROSLIN has it twice: !BASIC, RISC OS 5's interpreter translated
into C, and `*RosBas`, our compiler, which turns a BASIC program into a
program of its own. The same source gives the same answers either way.
!WimpBASIC adds a dialect with words for the desktop.

This article covers:

- the language and where it came from;
- the interpreter and the compiler in ROSLIN;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

BASIC was designed in 1964 at Dartmouth College by John Kemeny and Thomas
Kurtz, so that students who were not scientists could use a computer.

BBC BASIC was written at Acorn Computers in 1981, by Sophie Wilson, for
the BBC Microcomputer and the BBC's Computer Literacy Project. It kept
BASIC's line numbers and simple statements, and added what the BASICs of
the time lacked:

- named procedures and functions, `DEF PROC` and `DEF FN`, with `LOCAL`
  variables and recursion;
- `REPEAT` and `UNTIL`, and long variable names;
- graphics and sound statements, and direct use of the operating system
  through `*` commands and `VDU`;
- an assembler inside the interpreter, so a program could hold machine
  code among its BASIC.

BASIC V came with Acorn's Archimedes in 1987, for the ARM, and added
`WHILE`, `CASE`, multi-line `IF`, whole-array operations and `SYS`,
which calls the operating system's SWIs. It is the BASIC of RISC OS
today. A generation of British programmers learnt on BBC BASIC, and it is
still in use, in RISC OS and in versions for other systems.

---

## 2 BBC BASIC in ROSLIN

| | |
| --- | --- |
| Applications | !BASIC, !WimpBASIC |
| Commands | `*BASIC` (the interpreter), `*RosBas` (the compiler), `*RosBasRun` |
| File types | &FFB `BASIC` (tokenised), &FD1 `BASICTxt` (text) |
| Runs as | interpreted, by RISC OS 5's BASIC translated into C; or compiled by `*RosBas` to a program of its own |
| Licence | the interpreter: RISC OS Open's Apache License 2.0, with some parts under BSD licences; ROSBAS: MIT OR Apache-2.0 |

### The interpreter

!BASIC is RISC OS 5's BBC BASIC with floating point in hardware, BASICVFP
1.87, which announces itself as BBC BASIC VI. It is translated from its
ARM code into C by hand, the third of our tiers of translation ([Tiers of
Translation](../../../BOX/articles/1-Tiers.md)). It runs natively on `aarch64` and
`x86_64`, with RISC OS's VDU, sprite, font and sound code translated
beside it. Its output is compared byte for byte with RISC OS 5.30's. It
keeps real numbers in 64 bits.

The translated code is RISC OS Open's, and stays under their licence. We
claim nothing in it.

The inline assembler is there too, and assembles ARM, A64 and x86-64
code. On ROSLIN, `CALL` and `USR` run code assembled for the machine's own
processor.

### The compiler

ROSBAS is our compiler for BBC BASIC V, written in Rust. It reads a
program, as text or tokenised, and writes it as C, which the SDK's clang
compiles and links with ROSBAS's run-time library. The result is a static
Linux program. It keeps the meaning of BBC BASIC exactly, quirks
included, so a program gives the same answers compiled as interpreted.
`CALL` and `USR` are not available in a compiled program. ROSBAS's source is
[published here](../../../BOX/src/ROSBAS/README.md).

### The desktop

- Double-clicking !BASIC gives BASIC's `>` prompt in its own window, where
  graphics are drawn. `*BASIC -quit FILE` runs a program without that
  window, in a task window for example.
- !BASIC has an editor of its own. Double-clicking a program with Shift
  held down opens it there: F5 runs it beside BASIC's screen, an error puts
  the caret at its line, and a debugger has breakpoints, stepping and the
  values of variables.
- !WimpBASIC is for desktop programs, in a dialect of BBC BASIC with words
  for windows, buttons, menus, files and drawings, so a program needs no
  `SYS` and no poll loop. ROSBAS compiles it; the interpreter does not have
  these words.
- `SYS` calls any SWI, through ROSLIN's library, so a BASIC program can be
  a Wimp task, and can open Declaritive windows.
- A program can print, by `printer:` and the PDriver SWIs, as on RISC OS. The
  page is printed as a picture.
- A library, `GamePane`, draws on the game pane.
- !Code saves BASIC files tokenised, byte for byte as BASIC does; its
  Build is `*RosBas`, and Run gives the program to BASIC.
- The examples in Home's Samples include `Hello`, `Tree`, `Stars`, `Life`
  and `Mandel`.

The manual, [*BBC BASIC on
ROSLIN*](../../ROSLINLANG/bbcbasic/README.md), covers the
application, compiling with ROSBAS, the language and its assembler, and a
part on RISC OS and ROSLIN: star commands, SWIs, files, Wimp programs,
Declaritive, sound and VDU.

---

## 3 What it is good for

- Learning to program, with graphics and sound a line away.
- Quick experiments, and small tools for RISC OS.
- Running the BASIC programs of forty years of Acorn and RISC OS.
- Desktop programs, by `SYS` and the Wimp, by Declaritive, or in
  !WimpBASIC.
- Programs that must be fast: written and tried in the interpreter, then
  compiled by ROSBAS.

---

## 4 An example

`Tree`, from the examples, draws a fractal tree: each branch ends in two
smaller ones.

```basic
   60 MODE 28 : OFF
   70 REPEAT
   80   CLG
   90   GCOL 60, 45, 25 : RECTANGLE FILL 0, 0, 1280, 40
  100   PROCbranch(640, 40, 210, PI / 2, 10)
  110   COLOUR 255, 255, 255
  120   PRINT TAB(0, 0); "TREE   SPACE: another   Q: quit";
  130   k% = GET
  140 UNTIL k% = 81 OR k% = 113
  150 ON : CLS
  160 END
  190 DEF PROCbranch(x, y, len, a, depth%)
  200 LOCAL x2, y2, t%, spread
  210 x2 = x + len * COS(a) : y2 = y + len * SIN(a)
  220 IF depth% > 2 THEN
  230   GCOL 100 + depth% * 8, 65 + depth% * 5, 30
  240 ELSE
  250   GCOL 40 + RND(80), 140 + RND(100), 40 + RND(40)
  260 ENDIF
  280 FOR t% = -(depth% DIV 2) TO depth% DIV 2
  290   LINE x + t%, y, x2 + t%, y2
  300 NEXT
  310 IF depth% = 0 THEN ENDPROC
  320 spread = 0.3 + RND(1) * 0.3
  330 PROCbranch(x2, y2, len * (0.66 + RND(1) * 0.1), a + spread, depth% - 1)
  340 PROCbranch(x2, y2, len * (0.66 + RND(1) * 0.1), a - spread, depth% - 1)
  350 ENDPROC
```

`LOCAL` gives each call of `PROCbranch` its own variables, so the
branches do not tread on each other.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!BASIC's window: a short program typed at the > prompt, listed and run, and a target drawn by a FOR loop of filled circles](basic-prompt.png)

*!BASIC's window: a short program typed at the `>` prompt, listed and run,
and a target drawn by a `FOR` loop of filled circles.*

![Tree, the program above](basic-tree.png)

*`Tree`, the program above.*

![Primes, from the examples, compiled by *RosBas in a task window and then run as a program of its own](basic-rosbas.png)

*`Primes`, from the examples, compiled by `*RosBas` in a task window and
then run as a program of its own.*

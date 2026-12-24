# Modula-2

*24 December 2026*

## Introduction

Modula-2 is Niklaus Wirth's language of modules, the successor to Pascal.
ROSLIN's Modula-2 is MacModula2, our own compiler, written in Rust over
LLVM. It runs a program at once, and also builds programs and Wimp
applications of their own. It is the application !Modula2, and !ModulaIDE
is an environment for desktop programs.

This article covers:

- the language and where it came from;
- how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Modula-2 was designed by Niklaus Wirth at ETH Zürich between 1977 and
1980, after a year at Xerox PARC, as the language for the Lilith
workstation. The Lilith's operating system and its applications were
written in it.

- A program is made of modules. A definition module says what a module
  offers, and its implementation module how; a module imports only what
  it names.
- It keeps Pascal's types and control structures, with a cleaner syntax:
  every structure ends with `END`.
- It reaches the machine through the `SYSTEM` module, and has coroutines
  for concurrent programs.

Wirth described the language in *Programming in Modula-2* (PIM), which
went to four editions. ISO standardised it in 1996 (ISO/IEC 10514), with a
full standard library, and later added generics and object-oriented
parts. Its ideas of separate modules and interfaces passed into Oberon,
Ada, Modula-3 and, through them, Java and Go.

---

## 2 Modula-2 in ROSLIN

| | |
| --- | --- |
| Applications | !Modula2, !ModulaIDE |
| Command | `*Modula2 [-c] FILE`; `-build` (a program); `-app` (an application) |
| File types | &A7B `Modula2` (programs and implementation modules), &A7C `M2Def` (definition modules) |
| Runs as | compiled by LLVM to machine code in memory and run; or built ahead of time to a static program |
| Licence | MacModula2: MIT OR Apache-2.0. LLVM: Apache-2.0 with the LLVM exception |

MacModula2 is ours. It implements the fourth edition of Wirth's report
together with the ISO standard, from the specifications, with exceptions,
and classes as ISO/IEC 10514-3 describes them: inheritance, abstract
classes, and what a class reveals. Its standard library is written from the
ISO interface definitions. It is 64-bit throughout: `INTEGER` and
`CARDINAL` are 64 bits, and `CHAR` is 16. Memory is managed by the program,
as Wirth intended, except for the objects of `TRACED` classes, which a
collector takes when nothing refers to them.

The compiler is written in Rust and generates code through LLVM.

- **Run** (F5) compiles the program in memory and runs it at once.
- **`-build`** compiles it ahead of time and links a static Linux program
  with the SDK, file type &FE6.
- **`-app`** makes a RISC OS application, with a `!RunImage` for each
  processor, to run on the desktop, in a task window, in !GraphTask or
  on the game pane.

### The desktop

- Double-clicking !Modula2 opens the IDE it shares with BCPL, with a
  re-indenter for Modula-2.
- !ModulaIDE is for programs with windows: a window drawn as in !Glazier,
  mistakes marked as you type, completion, the tree of classes, a debugger
  and five samples.
- The `SWI` module calls any SWI. An object-oriented Wimp library writes
  desktop applications, and the `Declaritive` module opens Declaritive
  windows. `GamePane` draws on the game pane.
- !Code knows Modula-2: colouring, mistakes marked as you type, F1 from the
  definition modules, layout, Build, Run and a debugger.
- The examples include `Controls`, `Notes`, `Orbit`, `Planner`, `Shapes` and
  `Tally`, with their own modules.

The manual, [*Modula-2*](../../../ROSLIN/ROSLINLANG/modula2/README.md),
covers the application, run targets and applications, the Wimp library, the
language and library, and a part on RISC OS and ROSLIN: SWIs, files,
Declaritive, the game pane and VDU.

---

## 3 What it is good for

- Programs of many modules, where interfaces matter: the compiler checks
  each import against its definition.
- Desktop applications, built as applications of their own.
- Systems programming, with the machine reached openly through `SYSTEM`.
- Teaching program structure, as Wirth meant it to.

---

## 4 An example

`Shapes`, from !Modula2's Examples, uses a module of its own,
`Geometry`:

```modula2
MODULE Shapes;
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteInt;
IMPORT Geometry;
FROM Geometry IMPORT Point, Make;

VAR a, b, c: Point;

PROCEDURE Show (name: ARRAY OF CHAR; p: Point);
BEGIN
  WriteString(name); WriteString(" = ("); WriteInt(p.x, 0); WriteString(", ");
  WriteInt(p.y, 0); WriteString(")"); WriteLn
END Show;

BEGIN
  a := Make(0, 0); b := Make(4, 0); c := Make(4, 3);
  Show("a", a); Show("b", b); Show("c", c)
END Shapes.
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!Modula2's IDE: Shapes, run with F5](modula2-ide.png)

*!Modula2's IDE: `Shapes`, run with F5.*

![Planner, a room planner written with the Wimp library, run from the IDE](modula2-window.png)

*`Planner`, a room planner written with the Wimp library, run from the IDE.*

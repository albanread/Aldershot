# Dylan

*24 December 2026*

## Introduction

Dylan is an object-oriented language with the dynamism of Lisp and a
syntax like Pascal's, designed to be compiled to fast code. ROSLIN's
Dylan is NewOpenDylan, our own compiler, written in Rust with an LLVM
back end. It is the application !Dylan, and !DylanIDE is an environment
for larger programs, itself written in Dylan.

This article covers:

- the language and where it came from;
- NewOpenDylan, and how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Dylan was designed at Apple's Cambridge research laboratory in
Massachusetts in the early 1990s, in a group led by Ike Nassi, for
Apple's Newton and for application programming generally. Its name is
short for "dynamic language". It took its object system from Common
Lisp's CLOS and its idea of a small, clean core from Scheme.

- Everything is an object, and every object has a class.
- Classes have multiple inheritance, and methods belong to *generic
  functions*, chosen by the classes of all their arguments.
- It has closures, conditions that can be recovered from, and macros
  that work on the syntax.
- Types may be declared or left out; a compiler uses them to make fast
  code.

The first Dylan had Lisp's prefix syntax. The infix syntax of today
replaced it, and the Dylan Reference Manual (DRM) followed in 1996. Apple
dropped the language, but two implementations went on: Harlequin's
DylanWorks, later Functional Developer and, from 2004, Open Dylan; and
Carnegie Mellon's Gwydion Dylan. Open Dylan is maintained today by the
Dylan Hackers.

---

## 2 Dylan in ROSLIN

| | |
| --- | --- |
| Applications | !Dylan, !DylanIDE |
| Command | `*Dylan FILE` (run), `-c` (compile only), `-e` (evaluate), `-build` (a program of its own); `*Dylan` alone, a line at a time |
| File type | &A88 `Dylan` (`.dylan`) |
| Runs as | compiled by LLVM to machine code in memory and run at once, or ahead of time to a static Linux program |
| Licence | MIT OR Apache-2.0; the `*Dylan` launcher and its FFI, MIT |

NewOpenDylan is ours. Its compiler is written fresh against the DRM, with
Open Dylan as a reference. The front end is written in Rust, and lowers a
program to the Dylan Flow Model, an intermediate form, which the back end
turns into LLVM's. Memory is managed by MMTk, the open-source collector that
several of our languages share.

The compiler is tested against the DRM's examples, Open Dylan's test
corpus and its library suites. On ROSLIN, !Dylan's own tests pass on both
Arm and Intel.

### The desktop

Double-clicking !Dylan opens its IDE: one window with the program, its
output below and a status line. F5 runs the program, F9 compiles it, and
an error puts the caret at its line and column. Double-clicking a Dylan
program runs it in a task window. `*Dylan -build` makes a static program
of its own, file type &FE6, linked with ROSLIN's SDK.

- !DylanIDE shows a program as its classes and functions, with a listener
  and an inspector, and changes them while the program runs.
- `define c-function` calls C, and through it ROSLIN's library.
- The `riscos` library gives SWIs, C memory and the basics of the Wimp;
  the `declaritive` library opens Declaritive windows, and `gamepane` draws
  on the game pane.
- !Code knows Dylan: colouring, errors marked as you type, F1, going to a
  definition, indenting and Build, with a Dylan project template.
- The examples are `Hello`, `Fib`, `Shapes`, `Conditions` and `Window`,
  and there are more in Home's Samples.

The manual, [*Dylan*](../../../ROSLIN/ROSLINLANG/dylan/README.md), covers
both applications, the language, its libraries, and a part on RISC OS and
ROSLIN: windows, SWIs and C, files, JSON and the game pane.

---

## 3 What it is good for

Dylan suits the larger program that would like Lisp's flexibility and C's
speed:

- applications with a rich model of objects, where generic functions
  keep the code for each case in one place;
- programs that start dynamic and are made fast by adding types later;
- compilers, tools and languages, helped by its macros.

On ROSLIN, a Dylan program can be tried at once with F5 and then built as
a program of its own.

---

## 4 An example

`Fib`, from !Dylan's Examples:

```dylan
Module: fib

define function fib (n :: <integer>) => (f :: <integer>)
  if (n < 2) n else fib(n - 1) + fib(n - 2) end
end function;

define function main () => ()
  for (i from 0 to 15)
    format-out("%d ", fib(i));
  end;
  format-out("\n");
end function main;
```

`*Dylan Fib` compiles it and runs `main`, which prints the first sixteen
Fibonacci numbers.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!Dylan's IDE: the Shapes example, run with F5](dylan-ide.png)

*!Dylan's IDE: the `Shapes` example, run with F5.*

![The Window example: a Declaritive window opened from Dylan, its output in the IDE](dylan-window.png)

*The `Window` example: a Declaritive window opened from Dylan, its output in
the IDE.*

![The program above in !Code](dylan-code.png)

*The program above in !Code.*

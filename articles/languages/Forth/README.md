# Forth

*24 December 2026*

## Introduction

Forth is a small, extensible language built on a stack, in which a
program is written by defining new words. ROSLIN's Forth is F66, an
optimising Forth that compiles each definition to machine code as it is
read. It is the application !Forth, which was called !F66 in earlier
releases.

This article covers:

- the language and where it came from;
- F66, and how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Forth was created by Charles H. Moore, who developed it through the 1960s
and used it around 1970 to control radio telescopes at the US National
Radio Astronomy Observatory. He and Elizabeth Rather founded FORTH, Inc.
in 1973 to sell it.

A Forth program works on a stack of numbers. `2 3 + .` puts 2 and 3 on
the stack, adds them and prints 5. A *word* is Forth's name for a
procedure, and the programmer adds words to the dictionary with `:`,
until the program is a language of its own for its problem. The whole
system is small enough for one person to understand, and was often the
first language on a new processor.

- The Forth Interest Group's fig-Forth (1978) put free implementations on
  most microcomputers of the time.
- Acornsoft sold a Forth for the BBC Microcomputer.
- Forth was standardised by ANSI in 1994, and again as Forth 2012.
- It has been used in spacecraft, in instruments and in the Open Firmware
  that started Sun and Apple computers. PostScript is a stack language in
  the same family.

---

## 2 Forth in ROSLIN

| | |
| --- | --- |
| Application | !Forth |
| Command | `*Forth` (a prompt), `*Forth FILE`, `*Forth -e "words"`; `*F66` is the same command |
| File type | &A74 `Forth` |
| Runs as | each definition compiled to machine code as it is read, on `aarch64` and `x86_64` |
| Licence | MIT OR Apache-2.0 (F66, JASM and ROSLIN's shell); the `*Forth` launcher, MIT |

F66 is our own Forth, from the same work as ROSLIN. It is a
subroutine-threaded Forth with 64-bit cells. There is no inner
interpreter and no byte code: a colon definition is compiled to native
code as soon as its `;` is read.

The compiler is an optimiser. A definition is first captured as a list of
tokens, which passes of pattern matching rewrite until nothing more
changes; then it is assembled, by JASM's encoders, without LLVM. Small
words are inlined, the top of the stack is kept in registers, and
constant arithmetic is done at compile time.

It follows the Forth 2012 standard, and is one Forth, the same on both
processors. It replaced two earlier ones of ours, WF66 for x86-64 and MF66
for AArch64. It adds strings and vectors that a collector looks after, and
objects. Its SWI calls go through ROSLIN's library, `libriscos`.

### The Forth shell

Double-clicking !Forth opens the Forth shell: one window with the output,
an entry line of several lines with history and Tab completion, the list of
words, and the stack on a status line. `see` shows a word and `edit` opens
it in the program pane, the shell's editor, where F5 runs the file. A
program can be run in the shell, in a task window, in !GraphTask or in
!GamePane. `*Forth` in a task window gives the plain prompt.

F66 calls SWIs and opens Declaritive windows, and a library, `GamePane`,
draws on the game pane. The manual,
[*Forth*](../../../ROSLIN/ROSLINLANG/forth/README.md), covers the shell,
the language and its library, and a part on RISC OS and ROSLIN: SWIs,
files, Declaritive windows, services, graphics and the game pane.

---

## 3 What it is good for

Forth is at its best close to the machine:

- trying things out interactively, a word at a time;
- controlling hardware, instruments and small embedded systems;
- writing a small language for a problem, on top of Forth itself;
- learning how a language and its compiler work, since the whole of
  Forth can be read.

On ROSLIN it is a console for experiments, with the stack and the words in
view, and a language for small programs that call SWIs and draw.

---

## 4 An example

From the manual. `square` is a new word, and `squares` uses it:

```forth
: square ( n -- n*n ) dup * ;
: squares ( n -- ) 1+ 1 do i square . loop cr ;
10 squares
```

This prints `1 4 9 16 25 36 49 64 81 100`. The comments in brackets are
stack pictures: what a word takes, and what it leaves.

!Forth's examples include `Spiral`, which draws a spiral with `OS_Plot`, and
`Pane`, which uses the game pane.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac,
when the application was still called !F66.

![The Forth shell: the two words above defined and run, see showing one of them, the list of words on the right and the stack below](forth-shell.png)

*The Forth shell: the two words above defined and run, `see` showing one of
them, the list of words on the right and the stack below.*

![The Spiral example, drawn with OS_Plot in !GraphTask](forth-spiral.png)

*The `Spiral` example, drawn with `OS_Plot` in !GraphTask.*

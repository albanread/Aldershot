# Common Lisp

*24 December 2026*

## Introduction

Lisp is the second oldest programming language still in use, and Common
Lisp is its standard form. ROSLIN's Common Lisp is SBCL, with Lem, an
editor written in Lisp, as its desktop. It is the application !Lisp, and
Lem is also the application !Lem. !LispIDE is a listener and inspector
with windows of its own.

This article covers:

- the language and where it came from;
- how ROSLIN runs it, and what we added;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Lisp was designed by John McCarthy at MIT in 1958, for work in artificial
intelligence. It brought many things into programming for the first
time:

- programs written as lists, the same data a program works on, so a
  program can make and change programs;
- garbage collection;
- the conditional expression, and recursion as an ordinary way to work;
- an interactive loop that reads an expression, evaluates it and prints
  the result: the REPL.

Lisp grew many dialects. In the 1970s and 1980s, Lisp machines from MIT,
Symbolics, LMI and Xerox ran it from the hardware up. Common Lisp
gathered the main dialects into one language: Guy Steele's *Common Lisp:
the Language* appeared in 1984, and ANSI's standard in 1994. It has a
rich object system (CLOS), conditions and restarts, macros, and a large
built-in library.

SBCL, Steel Bank Common Lisp, began in 1999 as a fork of CMU Common Lisp
from Carnegie Mellon, and is now a widely used free Common Lisp. It
compiles every function to machine code.

---

## 2 Lisp in ROSLIN

| | |
| --- | --- |
| Applications | !Lisp, !Lem, !LispIDE |
| Commands | `*Lisp` (a prompt, `--load`, `--eval`, `--check`), `*LispApp`, `*Lem` |
| File type | &D22 `LispText` (`.lisp`, `.lsp`) |
| Runs as | SBCL 2.6.4, compiled to machine code, on `aarch64` and `x86_64` |
| Licence | SBCL: public domain, with parts under BSD-style licences. Lem: MIT. ROSLIN's own parts: MIT OR Apache-2.0 |

SBCL is upstream's, as Debian builds it, unchanged. Lem is pinned at a
recent development commit; its own files are unchanged, and the few fixes
it needs on ROSLIN are made by our extension, loaded beside it.

### !Lisp

!Lisp is two processes. The window, a Wimp task of ours written in C++,
shows Lem's editor above and a REPL below. Lem runs in one SBCL, and the
user's Lisp in a second, reached through Lem's connection to it, so the
editor keeps going whatever the program does. Ctrl-Return evaluates the
form at the caret; structural keys move and select by forms. A file can
be run in the REPL, in a task window, in !GraphTask or on the game pane.

We added packages of our own. The main ones are:

- **`riscos`**: `swi`, which calls any SWI with ten registers, and
  blocks of memory, `vdu`, `cli` and file types;
- **`declaritive`**: Declaritive windows, whose poll loop runs in a thread
  of its own beside the REPL;
- **`gamepane`**: rectangles, lines, text, tiles and input on the game
  pane;
- **`desktop`**, loaded by `(require "desktop")`: applications, windows and
  their parts as CLOS objects, whose events are methods.

A Lisp program can be made into an application. `*LispApp` runs one; an
application is its source with, if it wants one, a saved image made by a
fresh SBCL with `save-lisp-and-die`, so it starts at once. The samples
include `!Calc`, `!ToDo`, `!Life`, `!Words`, `!Reversi` and `!Plot`.

### !LispIDE and !Code

!LispIDE is a Listener in which a printed result is still linked to its
object, which can be inspected or used again. Its Samples window opens the sample
programs.

!Code knows Lisp: colouring, indenting, Build (`--check`, with each note at
its line) and Run.

The manual, [*Common Lisp on
ROSLIN*](../../../ROSLIN/ROSLINLANG/lisp/README.md), covers !Lisp, the
REPL, the packages, files and path names, and Lisp applications. For the
language itself it refers to SBCL's manual and the Common Lisp HyperSpec.

---

## 3 What it is good for

- Exploratory programming: the program is changed while it runs, a
  function at a time, from the editor.
- Programs that write programs, by macros.
- Symbolic work: compilers, theorem provers, planners, rules.
- Large programs that must keep changing, helped by CLOS.

On ROSLIN, !Lisp is a workbench: an editor with a live Lisp underneath,
and Lisp programs with windows and drawing.

---

## 4 An example

`draw.lisp`, from the manual's examples, draws on the game pane:

```lisp
(gamepane:attach)
(gamepane:colour 1 (gamepane:rgb 255 0 0))
(gamepane:colour 2 (gamepane:rgb 0 255 0))
(gamepane:begin)
(gamepane:clear 0)
(gamepane:rect 100 100 200 100 1)
(gamepane:rect 400 100 120 120 2)
(gamepane:line 320 220 600 340 2)
(gamepane:text 100 250 "drawn" (gamepane:rgb 255 255 255) 2)
(gamepane:present)
(dotimes (i 360) (gamepane:wait))
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!Lisp: a file evaluated in the editor, and its functions called from the REPL below](lisp-ide.png)

*!Lisp: a file evaluated in the editor, and its functions called from the
REPL below.*

![draw.lisp, the program above, on the game pane](lisp-gamepane.png)

*`draw.lisp`, the program above, on the game pane.*

![!Life, one of the sample applications written in Lisp](lisp-app.png)

*`!Life`, one of the sample applications written in Lisp.*

![The same file in !Lem](lisp-lem.png)

*The same file in !Lem.*

# Logo

*6 December 2026*

## Introduction

Logo is the language of the turtle: a pen that moves and turns at the
programmer's command. ROSLIN Logo is our own, written in Rust and
compiled to machine code with LLVM. It follows Berkeley Logo, with the
turtles of Acornsoft's Logo for the BBC Microcomputer. It is the
application !Logo, new in ROSLIN rr3, and !Code knows it from rr4.

This article covers:

- the language and where it came from;
- ROSLIN Logo, and how it runs;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Logo was designed in 1967 at Bolt, Beranek and Newman, in Cambridge,
Massachusetts, by Wally Feurzeig, Seymour Papert and Cynthia Solomon. It
is a dialect of Lisp, made for children to learn by programming. Papert
took it to the MIT Artificial Intelligence Laboratory, where the turtle
appeared: first a robot that crawled on the floor with a pen, then a
triangle on a screen.

- Words and lists are Logo's data, as in Lisp, and procedures are made
  with `TO` and `END`.
- The turtle draws by `FORWARD`, `RIGHT` and the rest, so geometry is
  learnt by moving.
- Papert's book *Mindstorms* (1980) set out the ideas behind it.

In the 1980s Logo was in many British schools. Acornsoft's Logo for the
BBC Microcomputer had several turtles at once, and Logotron sold Logo for
Acorn's later machines. Berkeley Logo (UCBLogo), by Brian Harvey and his
students at the University of California, Berkeley, is the reference
dialect today, described in Harvey's *Computer Science Logo Style*.
Logo's turtle lives on in Python's `turtle` module, and its ideas in
Scratch and NetLogo.

---

## 2 Logo in ROSLIN

| | |
| --- | --- |
| Application | !Logo |
| Command | `*Logo` (the listener), `*Logo FILE` |
| File type | &A72 `Logo` (also `.lg` and `.logo`) |
| Runs as | every procedure and typed line compiled to machine code by LLVM before it runs, on `aarch64` and `x86_64` |
| Licence | MIT OR Apache-2.0 |

ROSLIN Logo is written by us, in Rust, as six crates: the language, the
compiler, the terminal, the engine, the drawing and the renderer. It has
no interpreter. Each procedure, each line typed at the listener and each
list given to `RUN` is compiled by LLVM's just-in-time compiler to
machine code before it first runs. A procedure that runs often is
compiled again on a background thread, optimised with what was learnt
about its values. Memory is managed by NewGC, the tree's own generational
collector.

The dialect is Berkeley Logo 6.2, tested against it, with RISC OS's
additions:

- Acornsoft's turtles: several at once, with `HATCH`, `TELL` and `STAMP`;
- `SOUND`;
- `SYS`, which calls a SWI, `OSCLI`, and `GETVAR` and `SETVAR` for system
  variables.

### The desktop

!Logo is one of ROSLIN's application engines: a process for each
document, which draws its own page, the turtle's picture above and the
listener below. It has a full-screen editor, menus for the screen, the
editor and the workspace, and saves the picture as a Draw file, a sprite
or text. A program can also be run in !GraphTask, by VDU codes, or on the
game pane.

!Code (from rr4) knows Logo: colouring, F1 on a primitive, a check of
brackets and `TO` and `END` before a run, and errors taken to their
lines. !Code's Logo project runs in !GraphTask. !Logo's Samples has
nineteen programs.

There is no ROSLINLANG manual for Logo yet; the language is described in
the source's documents.

---

## 3 What it is good for

- Learning to program, and teaching it, with a picture for every step.
- Geometry and patterns: spirals, rosettes, fractal trees and snowflakes.
- Words and lists: Logo is a Lisp, and good for small programs about
  language.
- Recursion, which the turtle makes visible.

ROSLIN Logo is also quick. Compiled by LLVM, it runs ordinary programs
many times faster than Berkeley Logo's interpreter, so a large drawing
appears at once.

---

## 4 An example

`Rosette`, from !Logo's Samples, a little shortened:

```logo
to circle :step
repeat 36 [forward :step right 10]
end

to rosette :circles :step
repeat :circles [
  setpencolor 1 + remainder repcount 14
  circle :step
  right 360 / :circles
]
end

clearscreen hideturtle
setpensize 2
rosette 24 15
```

It draws 24 circles of 36 steps, each turned from the last and each in
the next colour.

---

## 5 Screenshots

The pictures are of ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![Rosette from !Logo's Samples, the turtle's picture above and the listener below](logo-rosette.png)

*`Rosette` from !Logo's Samples, the turtle's picture above and the listener
below.*

![Four turtles: three made with HATCH, then all four told to draw at once with TELL](logo-turtles.png)

*Four turtles: three made with `HATCH`, then all four told to draw at once
with `TELL`.*

![A procedure defined at the listener, and MAP with a template](logo-listener.png)

*A procedure defined at the listener, and `MAP` with a template.*

![The program above in !Code](logo-code.png)

*The program above in !Code.*

![The same program run in !GraphTask](logo-graphtask.png)

*The same program run in !GraphTask.*

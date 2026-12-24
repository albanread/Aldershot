# Tcl and Tk

*24 December 2026*

## Introduction

Tcl is a scripting language in which everything is a string and every
statement a command. Tk is its toolkit for windows. ROSLIN carries both,
as !Tcl and !Wish, and Tcl is ROSLIN's command language: the shell, and
the language of !Workflows.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it, and our port of Tk;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Tcl, the Tool Command Language, was created by John Ousterhout at the
University of California, Berkeley, in 1988. He wanted one small
language that any program could embed for its commands, in place of each
program's own.

- A program is a list of commands, each a list of words. `set x 3` is a
  command; so are `if`, `while` and `proc`.
- Every value can be read as a string, so commands pass data freely.
- Square brackets substitute the result of one command into another.
- The interpreter is a C library, easily embedded and extended with new
  commands.

Ousterhout added Tk in 1991: a toolkit that made windows, buttons and
canvases from a few lines of Tcl. It was the easiest way to put a
graphical interface on a Unix program for many years, and Python's
tkinter, Perl/Tk and Ruby's Tk are bindings to it. Expect, for automating
interactive programs, is built on Tcl. Tcl 9.0, released in 2024, brought
64-bit sizes and full Unicode.

---

## 2 Tcl in ROSLIN

| | |
| --- | --- |
| Applications | !Tcl, !Wish |
| Commands | `*Tcl`, `*Tclsh`, `*Wish`, `*Workflow` |
| File types | &A6D `Tcl`, &A6B `TkScript`, &A6C `Workflow` |
| Runs as | Tcl 9.1.0 and Tk 9.1.0, interpreted from byte code, on `aarch64` and `x86_64` |
| Licence | Tcl and Tk: their BSD-style licence. ROSLIN's own parts: MIT OR Apache-2.0 |

Tcl and Tk are upstream's, built unchanged as static programs. What is
ours:

- **The `riscos` package**: SWIs, `*` commands, system variables, files
  and blocks of memory.
- **The event loop.** Tcl's notifier waits inside `Wimp_Poll`, so a Tcl
  program is a Wimp task and its timers and files keep working.
- **Packages** for Declaritive windows, for driving other programs'
  windows (`wimp`), for the shell (`roshell`) and for the game pane.
- **A port of Tk.** Tk on ROSLIN has a platform layer of its own, written
  for the Wimp and drawn with Skia, with no X11 or Wayland. Its windows
  take the desktop's theme, its menus come up on the Menu button, and
  its themed widgets have a `roslin` theme. The same Tk serves Python's
  tkinter, Lua's `tk` and Mojo's.

We chose Tcl as ROSLIN's shell language, the one language for scripting
the system; Obey files remain for !Boot and !Run. !Workflows, which
records and replays work on the desktop, uses Tcl too.

!Code checks a Tcl file's brackets and braces before it runs. A TkScript
file runs in Wish with no task window.

The manual, [*Tcl*](../../../ROSLIN/ROSLINLANG/tcl/README.md), covers the
application, the language, its library, a part on RISC OS and ROSLIN (the
shell, SWIs, windows, the `wimp` package, workflows, the game pane and
services) and a part on Tk.

---

## 3 What it is good for

- Automation: scripts that run commands, and drive other programs and
  their windows.
- Small desktop programs with Tk, in a few lines.
- Glue between programs, and test harnesses.
- A command language inside a larger program.

---

## 4 An example

From the manual: a Declaritive window with a button.

```tcl
package require declaritive
set w [declaritive::window {
    type window title Hello
    children {
        {type text id msg text "Press the button"}
        {type button id greet text Greet}
    }
}]
declaritive::bind $w greet {declaritive::set %W msg text "Hello there"}
```

A SWI is one line: `set regs [riscos::swi OS_ReadMonotonicTime]`.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![Tcl's prompt in a task window, with a SWI called](tcl-prompt.png)

*Tcl's prompt in a task window, with a SWI called.*

![The program above, after its button was pressed](tcl-window.png)

*The program above, after its button was pressed.*

![Tk's widget demonstration, in the desktop's style](tcl-widgets.png)

*Tk's widget demonstration, in the desktop's style.*

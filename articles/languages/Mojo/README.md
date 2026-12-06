# Mojo

*6 December 2026*

## Introduction

Mojo is a new language with the look of Python and the speed of a
compiled systems language. ROSLIN carries our fork of Modular's Mojo
compiler in its SDK, with a `riscos` package that reaches SWIs, the Wimp,
Declaritive, Tk and the game pane. BOX's applications were written in it.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Mojo was created at Modular, a company founded by Chris Lattner and Tim
Davis, and announced in 2023. Lattner had earlier begun LLVM and Swift,
and Mojo is built on MLIR, the compiler framework that grew out of that
work. It was made for programming the processors and accelerators of
machine learning, without leaving a Python-like language.

- Its syntax is Python's, and it can import and call Python modules.
- It is compiled ahead of time to machine code, with static types, structs
  and generics.
- Memory is managed by ownership and lifetimes, checked by the compiler,
  in the manner of Rust; there is no garbage collector.
- SIMD types and parallel loops are part of the language.

Mojo is young and still changing. Modular has opened its standard library
and, in stages, its compiler.

---

## 2 Mojo in ROSLIN

| | |
| --- | --- |
| Where | the SDK, System:sdk; !MojoTk is an example of it with Tk |
| Command | `*Mojo SOURCE [-o PROGRAM]` |
| File type | &A6E `Mojo` (`.mojo`) |
| Runs as | compiled ahead of time to machine code, on `aarch64` and `x86_64` |
| Licence | Mojo (our fork) and its language server: Apache-2.0 with the LLVM exception; the builds link the GCC runtime libraries, under GPL-3.0 with the GCC Runtime Library Exception. ROSLIN's bindings: MIT OR Apache-2.0 |

ROSLIN's Mojo is our fork of Modular's open-source Mojo compiler, version
1.1.0.dev0: upstream at a fixed commit, with our patch, and with the parts
we do not use removed. It adds `let`, which Modular's Mojo does not have,
and builds static programs for ROSLIN.

What is ours is the RISC OS side:

- **The `riscos` package**: `swi` for any SWI, with modules for many of
  them made from RISC OS's definitions; files, the system, VDU, sprites
  and fonts; and `wimp`, for desktop programs written directly on the
  Wimp's calls.
- **`riscos.declaritive`**: Declaritive windows.
- **`tk`**: Tk's windows, on ROSLIN's port of Tk.
- **`riscos.gamepane`**: drawing on the game pane.
- **Workers**, which run Mojo code on the other cores.
- **Python**: a Mojo program can import Python modules from !Python3.

!Code is Mojo's editor: `mojo-lsp-server`, built from the fork, marks
errors as you type and offers completions, F1 and renaming, and lldb
debugs a Mojo program line by line. Ctrl-F5 builds and runs it.

The examples in Home's Samples include `Hello`, `Mandel`, `Primes`,
`Window` and `Workers`, with game pane and !GraphTask programs.

The manual, *Mojo*, covers the command, !Code, the kinds of program, the
language and library, and fourteen chapters on RISC OS and ROSLIN.

---

## 3 What it is good for

- Programs that must be fast, written in a language that reads like
  Python.
- Numerical and parallel work, with SIMD and workers.
- Desktop programs, on the Wimp directly, with Declaritive or with Tk.

In BOX, Mojo was the language of the applications' desktop side, the
Wimp task above each document engine
([Apps for BOX](../../10-Apps.md)). In ROSLIN those parts have been
translated to C++, and Mojo remains for anyone's own programs.

---

## 4 An example

`Window`, from Home's Samples: a Wimp task, written on the Wimp's own
calls, with one window.

```mojo
from riscos import wimp

def main():
    var task = wimp.initialise("Mojo window")
    var win = wimp.simple_window("Hello from Mojo", "Close this window to end the task.")
    wimp.open_window(wimp.open_block_for(win))
    var block = wimp.PollBlock()
    var running = True
    while running:
        var event = wimp.poll(1, block)     # 1: no null events
        if event == wimp.OPEN_WINDOW_REQUEST:
            wimp.open_window_from_poll(block)
        elif event == wimp.CLOSE_WINDOW_REQUEST:
            running = False
    wimp.close_down(task)
```

`*Mojo Window.mojo` compiles it to a program, which opens the window.

---

## 5 Screenshots

*To come, from ROSLIN rr4.* The shots this article needs:

- `mojo-code.png`: a Mojo file in !Code, with an error marked by the
  language server;
- `mojo-window.png`: the `Window` example running;
- `mojo-mandel.png`: `Mandel`, drawn with workers;
- `mojo-tk.png`: !MojoTk.

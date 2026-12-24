# C and C++

*24 December 2026*

## Introduction

C and C++ are the languages most of ROSLIN itself is written in. ROSLIN
carries clang, from LLVM, with its own libraries, in an SDK on the machine
itself, so programs in both languages are written, built and debugged
there.

This article covers:

- the languages and where they came from;
- the SDK, and how ROSLIN builds programs;
- what they are good for;
- a small program;
- the screenshots.

---

## 1 The languages

C was created by Dennis Ritchie at Bell Labs between 1969 and 1973, from
Ken Thompson's B, itself made from Martin Richards's BCPL, to write the
Unix operating system. Kernighan and Ritchie's *The C Programming
Language* (1978) described it, and ANSI standardised it in 1989.

- It is small, close to the machine, and portable: a C compiler exists for
  almost every processor.
- Memory is the programmer's to manage, through pointers.
- It is the language of operating systems, Unix, Linux, and RISC OS's
  later parts among them, and of most language interpreters.

C++ was created by Bjarne Stroustrup at Bell Labs from 1979, first as "C
with Classes". It adds classes, templates, exceptions and a large
standard library, while keeping C's control of the machine. It has been
an ISO standard since 1998, revised every three years since C++11.

Clang began at Apple in 2007 as a C, C++ and Objective-C compiler for
LLVM, the compiler framework that Chris Lattner had started at the
University of Illinois.

---

## 2 C and C++ in ROSLIN

| | |
| --- | --- |
| Where | the SDK, System:sdk |
| Commands | `*CC`, `*C++`, `*Make`, `*Project`, `*Git` |
| File types | sources are Text |
| Runs as | compiled by clang 22.1.2, to static programs by default, for `aarch64` and `x86_64`, with musl and libc++ |
| Licence | LLVM, clang and libc++: Apache-2.0 with the LLVM exception. musl: MIT. ROSLIN's libraries: MIT OR Apache-2.0 |

The SDK holds clang and lld, musl 1.2.6 as the C library, libc++, make,
CMake, ninja, bash and git, with Boost and OpenSSL. C is compiled as
`gnu17` and C++ as `c++23` unless a program asks otherwise. Programs are
linked statically, unless one asks for shared libraries.

What is ours is ROSLIN's side:

- **`libroslin`**: ROSLIN's library, `libriscos`, with the window
  manager's client, Declaritive and the desktop's look;
- **the RISC OS headers**: `kernel.h` and `swis.h` for `_swix`, so RISC
  OS C programs build, and RISC_OSLib;
- **`declaritive.h`**: Declaritive windows from C, and `decl_app.hpp`, a
  library over it for C++;
- **Tk**, on ROSLIN's port, for C programs with Tk windows;
- **the game pane's** canvas, for drawing, and OpenGL ES 3.0 for pictures
  in 3D.

A C program can be a Wimp task written on SWIs, a Declaritive program, a
Tk program, a !GraphTask program that draws with VDU codes, or a game
pane program.

### !Code

!Code is the editor for C and C++. `clangd` marks errors as you type, and
offers completion, F1 on a name, going to a definition, finding its uses,
renaming and formatting. Ctrl-Shift-B builds the file in front, or the
project's Makefile; Ctrl-F5 builds and runs it, and an error puts the
caret at its line. The debugger is lldb.

!CppIDE is a second place to work, for desktop programs in C++: a window is
drawn with the mouse, and the program is written behind it.

The SDK's examples include `hello.c`, `window.c` and `window.cpp`,
`gamepane.c`, `tkhello.c` and `vdu.c`.

The manual, [*C and C++*](../../../ROSLIN/ROSLINLANG/c/README.md), covers
the SDK, building, make and CMake, !Code, debugging, a desktop application
step by step, the languages and their libraries, and twelve chapters on
RISC OS and ROSLIN.

---

## 3 What they are good for

- Anything that must be fast, or close to the machine.
- Operating systems, libraries, interpreters and compilers.
- Carrying existing RISC OS C programs to ROSLIN: `_swix` and RISC_OSLib
  are there.
- Desktop applications, in C on the Wimp or Declaritive, or in C++.

ROSLIN's window manager, its library `libriscos` and its applications'
desktop side are written in C and C++. C is also the language of the RISC
OS programs we have carried across, such as NetSurf, PipeDream and
Fireworkz.

---

## 4 An example

`window.c`, from the SDK's examples: a window with a button that counts.

```c
#include "declaritive.h"

static dk_window win;
static int count;

static void greet(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    dk_setf(win, "msg", "text", "Hello, pressed %d times", ++count);
}

int main(void)
{
    dk_init("Window");
    win = dk_window_spec(
        "{'type':'window','id':'window','title':'Window','body':{'type':'stack','children':["
        "{'type':'text','id':'msg','text':'Press the button'},"
        "{'type':'button','id':'greet','text':'Greet','event':'greet','default':true}]}}");
    dk_on("greet", greet, NULL);
    return dk_run();
}
```

Opened in !Code, Ctrl-F5 builds it and opens its window.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![window.c in !Code, built and run with Ctrl-F5; its window is in front](c-code.png)

*`window.c` in !Code, built and run with Ctrl-F5; its window is in front.*

![gamepane.c, from the SDK's examples, compiled with *CC and run on the game pane](c-gamepane.png)

*`gamepane.c`, from the SDK's examples, compiled with `*CC` and run on the
game pane.*

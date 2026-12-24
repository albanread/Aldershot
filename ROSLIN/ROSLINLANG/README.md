# ROSLIN's books

These are the books that ship with ROSLIN rr31. On ROSLIN they open in !Books, or in a web browser. Here they are the same text, in Markdown. Each book has a contents list on its first page.

## 1. Using ROSLIN, and programming it

| Book | What it covers |
|---|---|
| [ROSLIN Applications](rosapps/README.md) | A guide to each application, with pictures: its first five minutes, the common tasks, its menus and its files |
| [The Task window](taskwindow/README.md) | Commands typed in a window that keeps the output of each one |
| [Programming for ROSLIN](programming/README.md) | The kinds of program, the places that they run in, and which languages suit each |
| [Declaritive and !Glazier](declaritive/README.md) | Windows described, or drawn with the mouse, for a program in any language |

The system's own calls are in the [Programmer's Reference Manual](../manuals/prm/README.md).

## 2. The languages

| Book | What it covers |
|---|---|
| [BBC BASIC](bbcbasic/README.md) | RISC OS's own BASIC, with `SYS` and the inline assembler |
| [The BASIC editor](basiceditor/README.md) | !BASIC's window: writing, running and stopping a program |
| [FasterBASIC](fasterbasic/README.md) | A compiled BASIC with classes, lists and workers |
| [Python 3](python3/README.md) | The language, its library, Tk and the desktop |
| [Lua](luajit/README.md) | Lua, with libraries for SWIs, windows and games |
| [Tcl](tcl/README.md) | Tcl and Tk, and Tcl as ROSLIN's command shell |
| [Mojo](mojo/README.md) | A compiled language with a syntax like Python's |
| [C and C++](c/README.md) | The compilers, make, the libraries and the desktop |
| [BCPL](bcpl/README.md) | BCPL with floating point, lists, vectors and classes |
| [Modula-2](modula2/README.md) | ISO Modula-2 with its classes, and !ModulaIDE |
| [Pascal](pascal/README.md) | Pascal compiled to machine code, with sixteen-colour graphics |
| [Oberon](oberon/README.md) | Modules, extensible records and desktop applications |
| [Beef](beef/README.md) | A compiled language like C#, with memory managed by hand |
| [Forth](forth/README.md) | An optimising native-code Forth |
| [Common Lisp](lisp/README.md) | SBCL, with windows made from objects, and !LispIDE |
| [Logo](logo/README.md) | A turtle, words and lists, and !LogoIDE |
| [Scheme](scheme/README.md) | Chez Scheme and its library |
| [Smalltalk](smalltalk/README.md) | The Workspace, the Browser and the Inspector |
| [Dylan](dylan/README.md) | Objects, generic functions and macros, and !DylanIDE |
| [Erlang](erlang/README.md) | The language, OTP and services |
| [Elixir](elixir/README.md) | The language, `mix` and !Livebook |
| [Gleam](gleam/README.md) | Static types on the Erlang virtual machine |

[The language articles](../../articles/languages/README.md) are shorter. Each introduces one language and shows it on the desktop.

## 3. What is not here

- The book about installing ROSLIN on an Intel Mac. No installer for those Macs has been published.
- The guides to running Ovation Pro and Impression Style. Neither program is part of ROSLIN or distributed with it. How to
  install your own copy of Ovation Pro is described [in the guide to the M4 MacBook Air](../install/m4-macbook-air/ovation-pro.md).
- The API reference, which ROSLIN's build makes as web pages from the manual and the headers.
- The book of licences on a ROSLIN machine. Those of BOX's components are in [LICENSES](../../LICENSES/README.md).

A path such as `Documents.Samples` or `Apps` in a book is a folder on a ROSLIN machine. A path such as `docs/VIEW3D.md` or `tests/` is a file of ROSLIN's own source, which is not published here.

## Licence

The books are ours, under MIT OR Apache-2.0 (SPDX `MIT OR Apache-2.0`). A book that describes other people's work, or uses it, says so on its own pages.

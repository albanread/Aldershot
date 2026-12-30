# Introduction to applications and languages

## Introduction

This volume describes how applications and programs are made for ROSLIN, a desktop inspired by RISC OS and made of ordinary Linux programs. The earlier volumes describe the system's interfaces: the window server and its protocol, the libriscos calls, the SWIs and their registers, Declaritive and the other services. This volume describes the ways of building on them: the application kinds, the languages, the tools, and the programs that run code written for RISC OS itself.

Every program on ROSLIN is a Linux process. A desktop program is one Wimp task in one process, which talks to wimpd through libriscos. Programs do not share memory with one another except where a call provides for it, such as the page buffer between a ROSAPPS shell and its engine.

```mermaid
flowchart TD
    Native[C, Declaritive, ROSAPPS]
    Langs[BASIC and other languages]
    Arm[ARM code]
    Run[runarm32 or runarm26]
    Lib[libriscos]
    Wimpd[wimpd]
    Native --> Lib
    Langs -->|SWIs| Lib
    Arm --> Run
    Run --> Lib
    Lib --> Wimpd
```

*The ways a program reaches the desktop*

## Overview

### The ways an application is made

| Way | What the programmer writes | Chapter |
|---|---|---|
| C or C++ with libriscos | A Linux program that calls the typed calls of `riscos_wimp.h` and the other `riscos_*.h` headers, or the SWIs through `swis.h` and `kernel.h` | Earlier volumes; *Development tools* |
| Declaritive | A window described in JSON, from C, BBC BASIC, Tcl, Lua, Python, Mojo or another language. Declaritive lays it out and turns Wimp events into named events | Earlier volumes; *BBC BASIC*; *Languages*; *Tcl and Tk* |
| ROSAPPS | An engine: a Linux program that owns a document, draws its page into shared memory and speaks lines of text to the shared shell, which owns every window | *ROSAPPS applications*; *ROSAPPS engines* |
| RISC_OSLib | A RISC OS C program, built unchanged or nearly so as a 32-bit-clean process | *RISC_OSLib and RISC OS C programs*; *RISC OS applications* |
| BBC BASIC | RISC OS 5's BBC BASIC V, interpreted, with `SYS` reaching the Wimp, or compiled by ROSBAS | *BBC BASIC* |
| Other languages | Lua, Tcl, Python 3, Forth, FasterBASIC, BCPL, Modula-2, Lisp, Scheme, Smalltalk, Logo, Pascal, Oberon, Dylan, Beef, Mojo, Erlang, Elixir and Gleam | *Languages*; *Tcl and Tk*; *Livebook and Elixir* |
| Tk | A Tk program from Tcl, Python, Lua, Mojo or C, whose windows, menus and dialogues are the desktop's | *Tcl and Tk* |
| ARM code | A program that exists only as ARM machine code, run unchanged by `runarm32` or `runarm26` | *Running ARM32 code*; *Running ARM26 code* |

### Choosing a way

- A small desktop tool with a few controls: Declaritive, from whichever language suits.
- A document application, with a page, a toolbar, a properties pane, saving, printing and OLE: a ROSAPPS engine, for which the shell provides every desktop protocol.
- A program that already exists for RISC OS in C: RISC_OSLib's build.
- A program that exists only as ARM code: `runarm32` or `runarm26`.
- A program for a task window, `!GraphTask` or `!GamePane`: any language.
- A long-running program with no window: a service, in Gleam, Elixir or another language.

### Where a program runs

Besides its own windows, a program can run in these places:

| Place | What it provides |
|---|---|
| A task window | A text terminal, with the `*` prompt's line editor |
| `!GraphTask` | A window that draws the VDU codes the program writes |
| `!GamePane` | An indexed-colour display with sprites, tiles and sound |
| The service manager | A cell, its own user, ports and a log |

### The applications of this volume

| Application | What it is | Chapter |
|---|---|---|
| `!Scribe`, `!Trace`, `!Palette`, `!Canvas`, `!Folio`, `!Ledger`, `!Present`, `!Draft`, `!Workflows`, `!FloorPlan`, `!Publish`, `!Studio`, `!Movies`, `!DataExplorer`, `!Metropole`, `!Tower` | ROSAPPS applications | *ROSAPPS engines* |
| `!Code` | The programmer's editor and IDE, a ROSAPPS application | *Development tools* |
| `!BASIC` | BBC BASIC, a ROSAPPS application | *BBC BASIC* |
| `!Tcl`, `!Wish`, `!LuaJIT`, `!Python3`, `!Forth`, `!FasterBASIC`, `!BCPL`, `!Modula2`, `!Lisp`, `!Scheme`, `!Smalltalk`, `!Logo`, `!Pascal`, `!Oberon`, `!Dylan`, `!Beef`, `!Erlang`, `!Elixir`, `!Gleam` | Languages | *Languages*; *Tcl and Tk*; *Livebook and Elixir* |
| `!CppIDE`, `!BeefIDE`, `!ModulaIDE`, `!LogoIDE`, `!LispIDE`, `!DylanIDE`, `!WimpBASIC`, `!Glazier` | IDEs and a window designer, for desktop applications | The languages' manuals in `ROSLINLANG/` |
| `!NetSurf`, `!Browser`, `!PDF` | Web and document viewers | *Web and documents* |
| `!Edit`, `!Draw`, `!Paint`, `!StrongED`, `!PipeDream`, `!ChangeFSI` | RISC OS applications | *RISC OS applications* |
| `!Livebook` | Elixir notebooks in the browser | *Livebook and Elixir* |

### Conventions

- Numbers written with `&` are hexadecimal, as RISC OS writes them; numbers from C are written with `0x`.
- A file's RISC OS type is carried in its Linux name as a `,xxx` suffix, as HostFS does. For example, a JPEG is `Photo,c85`.
- RISC OS names such as `HostFS::Home.$.Work` and Linux paths such as `/home/Work` name the same files. Each chapter states which form a call takes.
- Commands are shown with their `*`. In a task window, the `*` can be omitted.
- Where a part of ROSLIN is known to differ from RISC OS 5.30, the chapter says so.

### Other sources

The design of each part is in ROSLINSPEC: K09 (RISC_OSLib), K13 (Declaritive), K14 (ROSAPPS), K15 (BBC BASIC), M08 (languages), M09 (development tools), M10 (RISC OS applications), M11 (web and documents), M14 (runarm32), M18 (Tk), M19 (runarm26) and M20 (Livebook). Each language has its own reference manual in `ROSLINLANG/`, which also holds *Programming for ROSLIN*, a guide to the kinds of program in every language.

See also: The other volumes of this manual for the calls that these chapters build on.

# Languages

## Introduction and Overview

ROSLIN includes a set of programming languages as desktop applications. Each language is a 64-bit Linux program, built for `aarch64` and `x86_64`, inside a RISC OS application directory. Most are static programs linked against musl. Python 3 is linked dynamically with musl, so that it can load extension modules, and Lisp runs on Debian's SBCL. ROSLIN's code joins each language to the rest of the system: the SWIs, the files, the Wimp, Declaritive windows and the two graphics panes.

This chapter covers the interpreted languages Lua, Tcl, Python 3, Forth, Lisp, Scheme and Smalltalk, and the compiled languages FasterBASIC, BCPL and Modula-2, which share a host layer in `apps/langs`. Logo, Pascal, Oberon, Dylan and Beef are listed here, and their own manuals describe them. BBC BASIC is described in the chapter *BBC BASIC*, and Tcl's shell and Tk in the chapter *Tcl and Tk*. Mojo, C and C++ are described with their tools in the chapter *Development tools*. The BEAM languages, Erlang, Elixir and Gleam, run as services and in Livebook (see the chapter *Livebook and Elixir*).

Each language has its own reference manual in `ROSLINLANG/`, which also holds *Programming for ROSLIN*, a guide to the kinds of program in every language.

## Technical details

### The applications

| Application | Program | Language source | Command | File type |
|---|---|---|---|---|
| `!LuaJIT` | `luajit` | NewLua, our own compiler for LuaJIT's Lua | `*LuaJIT` | &18C Lua |
| `!Tcl` | `bin/tclsh`, `bin/wish` | Tcl 9.1.0, Tk 9.1.0 | `*Tclsh`, `*Tcl`, `*Workflow`, `*Wish` | &A6D Tcl, &A6C Workflow, &A6B TkScript |
| `!Python3` | `bin/python3` | CPython 3.14.8 | `*Python3` | &A73 Python |
| `!Forth` | `bin/f66`, `bin/forthshell` | F66 (`src/F66`) | `*Forth` | &A74 Forth |
| `!FasterBASIC` | `bin/fasterbasic` | zfb2026 | `*FasterBASIC` | &A75 FBasic |
| `!BCPL` | `bin/bcpl` | MacBCPL | `*BCPL` | &A76 BCPL |
| `!Modula2` | `bin/modula2` | MacModula2 | `*Modula2` | &A7B Modula2, &A7C M2Def |
| `!Lisp` | `!RunImage`, `Engine-<arch>` | SBCL, Debian's, with the Lem editor (`lem.core` and `sbcl.core`) | `*Lisp` | &D22 LispText (or a name ending `.lisp` or `.lsp`) |
| `!Scheme` | `!RunImage`, `Engine-<arch>` | Scheme-BOX (Chez Scheme) | `*Scheme` | &ED1 EdSProg |
| `!Smalltalk` | `!RunImage`, `bin/stpane`, `.engine/Engine-<arch>` | MACVM-BOX | `*Smalltalk` | &A71 Smalltlk |
| `!Logo` | `!RunImage`, `Engine-<arch>` | Our own, after UCBLogo | `*Logo` | &A72 Logo |
| `!Pascal` | `bin/pascal` | Our own, after HighSpeed Pascal (`src/hspascal`) | `*Pascal` | &A89 Pascal |
| `!Oberon` | `bin/oberon` | Component Pascal, begun from NewCP (`src/oberon`) | `*Oberon` | &A8A Oberon |
| `!Dylan` | `bin/dylan` | NewOpenDylan (`src/NewOpenDylan`) | `*Dylan` | &A88 Dylan |
| `!Beef` | `bin/beef` | NewBF (`src/NewBF`) | `*Beef` | &A8D Beef |

A runnable bundle (see *Bundles*) is type &FE6.

### How a language reaches the system

| Way | Languages |
|---|---|
| SWIs through libriscos's register layer, with 64-bit registers | Lua, Tcl, Lisp (its `riscos` package), and the compiled languages through their host hooks |
| `*` commands, system variables, file names and types from the OS layer | All |
| Declaritive windows, described as JSON | Lua (`lib/declaritive.lua`), Tcl, Python, Forth, Lisp, Scheme, Smalltalk, Logo and Beef; BCPL, Modula-2, Dylan and Oberon through library modules; FasterBASIC with `SYS` |
| BOX's engines in a separate process, over the ROSAPPS line protocol | Scheme, Smalltalk |
| Tk | Tcl's `wish`, Python's `tkinter`, Lua's `tk` module |

The SWIs are 64-bit. Each register is 64 bits wide, so a heap pointer can be an argument. Only the SWIs that libriscos answers are available, and any other gives error &1E6.

### Start-up

Each application's `!Boot`:

1. sets `<App>$Dir` to the application's directory, for example `LuaJIT$Dir`;
2. loads the sprites with `IconSprites`;
3. sets `Alias$<Cmd>`, which defines the `*` command (`*Tcl` and `*Workflow` are in libriscos's own command table, so `!Tcl` sets only `Alias$Tclsh`);
4. sets `Alias$@RunType_XXX` for a type with a run action, and for the compiled languages also sets `Alias$@EditType_XXX`, which opens their IDE;
5. sets `File$Type_XXX` where libriscos does not already name the type.

Double-clicking the application obeys its `!Run`. For most languages it opens a task window with a prompt, using `TaskWindow "<command>" -name <Name> -quit`. `!Forth` starts `bin/forthshell`, a windowed Forth shell. `!FasterBASIC`, `!BCPL`, `!Modula2`, `!Pascal`, `!Oberon` and `!Dylan` start the IDE, `bin/ide -lang <lang>`. `!ModulaIDE`, `!BeefIDE`, `!LogoIDE`, `!LispIDE` and `!DylanIDE` are separate applications, for making desktop programs in those languages. `!Lisp`, `!Scheme`, `!Smalltalk` and `!Logo` start their front ends as Wimp tasks.

A double-click on a source file runs it. For Python, Tcl, Forth, FasterBASIC, BCPL, Modula-2, Pascal, Oberon, Dylan and Beef it opens a task window named after the language. For Lua it runs `luajit` with the file, without its own task window.

### Run targets

The *run target* is where a program shows its output:

| Target | Where |
|---|---|
| `command` | A plain program, usually in a task window |
| `graphtask` | VDU codes to `!GraphTask` |
| `gamepane` | The game pane's canvas, or its escape stream |
| `wimp` | The program's own windows |

`ROSLIN_TARGET`, or a bundle's trailer, sets it. When a source file is dropped on `!GamePane` or `!GraphTask`, the pane uses the runner table of `apps/langs/runner.h` to choose the program that runs it, and starts it with `ROSLIN_TARGET` set to `gamepane` or `graphtask`, and `ROSLIN_GAMEPANE` naming the canvas file for the game pane.

```mermaid
flowchart TD
    Src[Source file]
    TW[Task window]
    GT[GraphTask]
    GP[GamePane]
    Lang[Language program]
    Reg[libriscos]
    Src --> TW
    Src --> GT
    Src --> GP
    TW --> Lang
    GT -->|runner table| Lang
    GP -->|runner table| Lang
    Lang -->|SWIs| Reg
```

*How a source file reaches its language*

| Type | Application | Program |
|---|---|---|
| &A75 | `!FasterBASIC` | `bin/fasterbasic` |
| &A76 | `!BCPL` | `bin/bcpl` |
| &A7B | `!Modula2` | `bin/modula2` |
| &A73 | `!Python3` | `bin/python3` |
| &A6D | `!Tcl` | `bin/tclsh` |
| &18C | `!LuaJIT` | `luajit` |
| &A74 | `!Forth` | `bin/f66` |
| &D22 | `!Lisp` | `Engine-<arch>` |
| &ED1 | `!Scheme` | `Engine-<arch>` |
| &A71 | `!Smalltalk` | `bin/stpane` |
| &FFB, &FD1 | `!BASIC` | `Engine-<arch>` |
| &A72 | `!Logo` | `Engine-<arch>` |
| &A89 | `!Pascal` | `bin/pascal` |
| &A88 | `!Dylan` | `bin/dylan` |

The file type comes from the `,xxx` suffix. When there is none, or it is `,fff`, the name's ending decides: `.lisp` or `.lsp` gives &D22 (LispText), `.ss` or `.scm` gives &ED1, `.mst` or `.st` gives &A71, `.lg` or `.logo` gives &A72, and `.lua`, `.py` and `.tcl` give the types of Lua, Python and Tcl. `ROSLIN_RUNNER_<TYPE>` in the environment overrides the program. Otherwise it is `<App>/<prog>` in the directory two levels above the pane's own program, and must be executable. For Tcl the runner also sets `TCLLIBPATH` to `<app>/lib <app>/lib/tcl9.1`.

### Drawing in the panes

| Language | How it draws |
|---|---|
| Lua (`gamepane.lua`) | GamePane SWIs, one SWI to each method |
| BCPL (`gamepane.bcl`), Modula-2 (`GamePane.def`, `GamePane.mod`) | GamePane SWIs &C0281 to &C0296 |
| Python (`gamepane.py`), Tcl (`gamepane` 1.1) | The GP escape stream for `gamepane`, VDU codes for `graphtask` |
| Lisp (`gamepane.lisp`) | libriscos's GamePane calls |
| Scheme (`gamepane.ss`) | The GP escape stream for both targets; `!GraphTask` draws the stream as VDU codes |
| Smalltalk | The GP escape stream, written by `stpane` |
| FasterBASIC | Its graphics statements, as VDU codes or on the game pane's canvas |

The *GP escape stream* makes GamePane calls by writing to standard output. Each call is:

```
ESC _ GP<Name> <decimal arguments> [text] ESC \
```

The stream libraries write `Attach`, `Present`, `Clear`, `Plot`, `Rect`, `Line`, `Colour` and `Text`. The pane is 640 by 360 pixels with (0, 0) at its top left. Colours are packed as &BBGGRR.

FasterBASIC's VDU screen is 640 by 480 pixels, mapped to 1280 by 960 OS units. Its game pane canvas is 320 by 240 by default and at most 640 by 480. The palette holds the 16 Wimp colours at 0 to 15, a 6 by 6 by 6 colour cube at 16 to 231, and greys of level 8 + 10i at 232 to 255.

### The compiled languages

`fasterbasic`, `bcpl` and `modula2` compile a source and run it in one step. Each language's library calls a table of hooks for its input, output, files and SWIs, which `apps/langs/langhost.c` answers from Linux and libriscos. A fault in the program (SIGSEGV, SIGBUS, SIGILL) is caught on a 64 KB alternate stack and reported.

The language's run call returns a result, which becomes a message and an exit status:

| Result | Message on standard error | Exit status |
|---|---|---|
| -1 | The program did not compile | 1 |
| -2 | Not enough memory (FasterBASIC only) | 1 |
| -3 | The program could not be run or started | 1 |
| -4 | The program stopped with signal N, with the fault address and the PC | 1 |
| -5 | The program stopped with an error (BCPL, Modula-2) | 1 |
| -6 | `Escape` (BCPL, Modula-2) | 1 |
| any other | None | The result ANDed with 255 |

A missing file gives `<Language>: <file> not found` and exit status 1. With no file, the program prints its syntax and exits with status 2.

`f66` loads a file and boots the Forth. At the prompt each line is run guarded. After it, ` compiled` is printed while a definition is open, and ` ok` otherwise. A fault prints `Forth: Forth code stopped with signal N` and the prompt returns.

The host hook interface, `apps/langs/langhost.h`, provides `lh_write()`, `lh_read_line()`, `lh_key()`, `lh_key_ready()`, `lh_find()`, `lh_file_load()`, `lh_file_kind()`, `lh_program_name()`, `lh_swi64()`, `lh_swi_number()`, `lh_mem_ok()`, `lh_app_dir()`, `lh_target()`, `lh_set_target()`, `lh_gfx()`, `lh_gamepane_gfx()`, `lh_bundle()`, `lh_bundle_lib()`, `lh_layout_beside()`, `lh_key_bit()` and `lh_fault_pc()`. `lh_swi64()` takes ten 64-bit registers. `lh_mem_ok()` checks with `mincore()` that an address is mapped before the language touches it.

### Bundles

A *bundle* is one executable file holding a language's static program and a program's source. The IDE's Build for... command writes it. `apps/langs/bundle.h` defines two formats, each appended after the program:

| Format | Layout, in order |
|---|---|
| 1 | source; leaf name, 64 bytes, zero-padded; target, 4 bytes little-endian; source length, 8 bytes little-endian; `ROSLINRUN1` |
| 2 | source; library entries; leaf name, 64 bytes; target, 4 bytes; source length, 8 bytes; the entries' total length, 8 bytes; `ROSLINRUN2` |

A library entry is a path ending in a zero byte, its length as 8 bytes little-endian, and its bytes.

When a bundle starts, the program reads its own trailer, makes a directory `/tmp/roslin-run-XXXXXX` (removed at exit), writes the source there under its leaf name and the library entries into a `lib` beside it, and runs the source. An empty leaf, or one containing `/`, becomes `Program`. An entry whose name contains `..` or starts with `/` is refused, and the source and entries together must be under 1 GB. The trailer's target is used unless `ROSLIN_TARGET` is already set. If any step fails, the program runs as an ordinary program. `f66` does not read bundles.

### Lua

`luajit` puts `<dir>/lib/?.lua;` at the front of `package.path`, and `require "riscos"` loads BOX's RISC OS library. A script name may be a RISC OS name or a Linux name; if no file has the name, `,18c`, `,fff` and `,feb` are tried in turn. With no script it runs a REPL, whose prompt is `> ` (`>> ` on a continuation line), and the values of an expression are printed. A script that fails prints `LuaJIT: <message>` on standard error and exits with status 1.

The `riscos` library provides:

| Name | What it does |
|---|---|
| `riscos.sys(name\|number, ...)` | Calls a SWI with up to 8 arguments, numbers or strings (at most 255 bytes each); returns 8 registers, or `nil` and the error's message |
| `riscos.dim`, `riscos.dir`, `riscos.filetype`, `riscos.version` | Memory blocks, directories, file types, the version |
| `riscos["!"]`, `riscos["?"]`, `riscos["$"]` | Memory access by words, bytes and strings |

An output register is returned whole when it is a pointer, and sign-extended from 32 bits otherwise. An unknown SWI name returns `nil` and `sys: SWI name not known`.

### Lisp, Scheme and Smalltalk

`!Lisp` is the Lem editor with SBCL. Its window is `apps/lem/lem.cpp`, which speaks Lem's own protocol to `Engine-<arch>`. A Lisp program makes SWIs with the package `riscos`, and its windows with `declaritive` or `desktop`, in its own process. The rest of this section is about Scheme and Smalltalk.

Scheme's and Smalltalk's editors and REPLs belong to BOX's engines, which run as separate processes through the engine link (see the chapter *ROSAPPS applications*). The front ends, `apps/sexp/sexp.cpp` for Scheme and `apps/sexp/smalltalk.cpp` for Smalltalk, own the windows. The engine makes and drives the program's own windows with `decl` lines, which the front end turns into Declaritive calls, and events in those windows are returned as:

```
decl-event W KIND NAME ID VALUE NUMBER X Y
```

Lines to the engine are converted from Latin-1 to UTF-8. A line longer than 900 bytes is sent in `+ PIECE` lines. An engine's `ask N swi` is answered `err,0,SWIs from the engine are not on ROSLIN yet`, and `ask N gp` is answered `no game pane: not on ROSLIN yet`. These engines therefore make no SWIs.

Smalltalk keeps the changes made to its world in a layer, an SQLite database `<Choices$Write>.Smalltalk.Changes,ffd`, laid over the world as shipped. A program's first 2000 characters may name its target after `Run in:`.

## The commands

### `*LuaJIT`

**Syntax**

```
*LuaJIT [options] [script [args]]
*LuaJIT -build SCRIPT [-o PROGRAM]
```

**Use**

Runs `<LuaJIT$Dir>.luajit`. With no script it starts the REPL, which `os.exit()` leaves. The options are those of LuaJIT's own command, except `-jv`, `-jdump` and `-bl`, because NewLua has no traces or bytecode to list. ROSLIN adds `-p`, which only checks the script. `-build` makes a program of the script.

### `*Python3`

**Syntax**

```
*Python3 [args]
```

**Use**

Runs `<Python3$Dir>.bin.python3`.

### `*Forth`

**Syntax**

```
*Forth [-i] <file>
*Forth -e "forth"
```

**Use**

Runs `bin/f66` on a file, or with `-e` on the Forth text given. A bad option gives a syntax message and exit status 2.

`*F66` is another name for the command, and `F66$Dir` is set as well as `Forth$Dir`, for programs that use the application's older name.

### `*FasterBASIC`

**Syntax**

```
*FasterBASIC [-c] [-t] [-O0..3] <file> [args]
*BCPL [-c] [-t] [-d] [-O0..3] <file> [args]
*Modula2 [-c] [-t] [-d] [-O0..3] <file> [args]
```

**Use**

Compiles and runs a program. `-d` is for BCPL and Modula-2 only. BCPL and Modula-2 find their library in the bundle, or in `<bin>/../lib`.

### `*Lisp`

**Syntax**

```
*Lisp
*Lisp --load FILE
*Lisp --eval FORM
*Lisp --check FILE
*Lisp --app DIR
*Scheme --load FILE
*Scheme --eval FORM
```

**Use**

Runs the language's engine, `Engine-<arch>`, as a plain command. For Lisp, no argument gives the REPL, `--check` compiles a file without running it, and `--app` runs the application in a directory.

### `*Smalltalk`

**Syntax**

```
*Smalltalk [-in wimp|graphtask|gamepane] [-class C] [-base] [-edit F] [FILE args]
```

**Use**

Runs `<Smalltalk$Dir>.!RunImage`. With no file it starts the IDE. With a file it runs that program, in its own windows or in the pane named. `-base` starts from the world as shipped.

## Variables

### `ROSLIN_TARGET`

**Value**

`command`, `graphtask`, `gamepane` or `wimp`.

**Use**

The run target. `!GamePane`, `!GraphTask` and a bundle set it. Python's `gamepane.attach()` raises `RuntimeError` when it is neither `gamepane` nor `graphtask`.

### `ROSLIN_GAMEPANE`

**Value**

The game pane's canvas file.

**Use**

Set by `!GamePane` for the program it starts.

### `ROSLIN_RUNNER_<TYPE>`

**Value**

A program.

**Use**

The program that runs files of that type when they are dropped on a pane, in place of the runner table's.

Each application's `!Boot` sets `<App>$Dir`: `LuaJIT$Dir`, `Python3$Dir`, `Tcl$Dir`, `Forth$Dir`, `BCPL$Dir`, `Modula2$Dir`, `FasterBASIC$Dir`, `Lisp$Dir`, `Scheme$Dir`, `Smalltalk$Dir`, `Logo$Dir`, `Pascal$Dir`, `Oberon$Dir`, `Dylan$Dir` and `Beef$Dir`. A script's or program's status is in `Sys$ReturnCode`.

## Application notes

### One program in several languages

The same program, which prints a line of text in a task window, is shown here in three of the languages:

```
-- Lua
print("Hello from ROSLIN")

# Python 3
print("Hello from ROSLIN")

# Tcl
puts "Hello from ROSLIN"
```

When saved with the language's file type (&18C, &A73, &A6D) and double-clicked, each runs. The Python and Tcl programs run in a task window named after the language, and the Lua program runs without its own task window.

### Choosing a target

| To write | Use |
|---|---|
| A command for a task window | Any language |
| Drawing with VDU codes | `!GraphTask`, from any language with a VDU or escape stream binding |
| A game with indexed colour, sprites and sound | `!GamePane` |
| A desktop application with windows | Declaritive, from most of the languages (see *How a language reaches the system*); Tk from Tcl, Python or Lua; or C with libriscos |
| A document application | A ROSAPPS engine (see the chapter *ROSAPPS applications*) |

See also: M08 of ROSLINSPEC; the manuals in `ROSLINLANG/`.

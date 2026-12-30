# Development tools

## Introduction and Overview

ROSLIN includes the tools to write, build, run, debug and keep under version control C, C++ and Mojo programs on a ROSLIN machine. The central tool is `!Code`, an editor and IDE built as a ROSAPPS application. Around it are the SDK (the toolchain), the SDK's `make`, `!Git` with its `*Git` command, the Mojo runtime and its SWI back end, `project` for new projects, and a small IDE for FasterBASIC, Modula-2, BCPL, Pascal, Oberon and Dylan.

*Mojo* is a compiled language with a Python-like syntax. ROSLIN uses a fork of its compiler that targets musl Linux.

`!Code`'s `!RunImage` is the shared ROSAPPS shell, which owns the windows, menus and questions. The engine, `Engine-<arch>` built from the Rust crate `roslin-code` in `apps/code/engine`, holds the documents and runs the language servers, the compilers, `make`, `boxgit` and the debugger as its own children. The engine's lines are given in the chapter *ROSAPPS engines*.

```mermaid
flowchart TD
    Shell[Code shell]
    Engine[Code engine]
    LSP[Language servers]
    Tools[Compilers, make, boxgit]
    Dap[lldb-dap]
    TW[Task window]
    Shell -->|lines, page| Engine
    Engine --> LSP
    Engine --> Tools
    Engine --> Dap
    Shell --> TW
```

*!Code's shell, engine and the programs it runs*

## Technical details

### The SDK

The SDK is ROSLIN's toolchain tree, at `$ROSLIN_SDK` or `/roslin/sdk`. A directory is treated as an SDK when it contains `usr/bin/clang`. `tools/build-sdk.sh` builds it. `!Code/SDK` inside the application holds the headers and `mojo_rt.o` for a machine that has no `/roslin/sdk`.

| Part | Where |
|---|---|
| The compilers | `usr/bin/clang`, also `clang++`, `cc`, `c++`, `clang-cpp`, `ld.lld` and `ld` |
| `make` | `usr/bin/make`, also `/roslin/bin/make` |
| `git` | `usr/bin/git`, which is `boxgit` |
| `rosbas` | `usr/bin/rosbas`, the BBC BASIC compiler |
| ROSLIN's headers | `roslin/include`, with `riscosc/kernel.h` and `riscosc/swis.h` |
| ROSLIN's libraries | `roslin/lib`: `lowmem.o`, `librb.a`, `mojo-riscos.rsp`, `rosbas.rsp`, `app-sprites,ff9` |
| RISC_OSLib | `roslin/rlib/include`, and `-lrlib` or `-lrlib_g` |
| The debugger | `lldb-dap` and `lldb-server` |

The compilers are one program, `tools/sdk/llvm-name.c`, hard-linked under each tool name, which runs the multicall `llvm` beside it under that name. It also:

- removes `-throwback` or `-Throwback` and runs the command again under the `throwback` program, so that errors reach an editor by throwback;
- for an extensionless source in a RISC OS layout directory, adds `-x c` (for `c`) or `-x c++` (for `cpp`, `c++`, `cxx` and `cc`) before it and `-x none` after it, and, when an `h` directory lies beside, adds `-I /tmp/boxtools-h/<h path>` with a link `foo.h` to each header `h/foo`;
- maps a RISC OS name such as `c.main` or `o.main` to `c/main` or `o/main` when no file has the dotted name and the directory exists;
- appends `-g -O0` to a compile when `ROSLIN_DEBUG_BUILD` is set, not empty and not `0`.

### Kinds of program

| Kind | Recognised by | Linked with |
|---|---|---|
| A command | Any other C or C++ source | The C library (and `-stdlib=libc++ -lc++abi -lunwind` for C++) |
| A desktop program | Includes `declaritive.h`, `decl.h`, a `riscos_*` header, `swis.h`, `kernel.h` or a RISC_OSLib header | `-L<sdk>/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind` |
| A RISC_OSLib program | Includes a RISC_OSLib header such as `"wimpt.h"`, `"event.h"` or `"win.h"`, when the SDK has RISC_OSLib | `-no-pie <sdk>/roslin/lib/lowmem.o -L<lib> -lrlib`, with the RISC_OSLib compiler flags (see the chapter *RISC_OSLib and RISC OS C programs*) |
| A Mojo program on the riscos package | Imports `riscos` or `demos` | `@<sdk>/roslin/lib/mojo-riscos.rsp` |
| Any other Mojo program | | `mojo_rt.o` |

The C flags are `--target=<arch>-unknown-linux-musl`, `--sysroot=<sdk>`, `-isystem <sdk>/roslin/include` and its `riscosc` directory, and `-Wall`. C adds `-std=gnu17` and C++ adds `-std=c++20`.

### The RISC OS layout

Sources in directories named `c`, `h`, `cpp`, `c++`, `cc` or `cxx`, with leaf names that have no extension, are in the *RISC OS layout*. The RISC OS name `c.main` is the file `c/main` on disc. `!Code`, the compilers and `make` all understand it.

### Building one file

Build and Run (Ctrl-F5) of a single file:

1. A C file without `main(` is refused with `This file has no main(): it is not a program of its own (a project builds it with others)`, and likewise a Mojo file without `def main(`. A document with no file is refused with `Save the file first: Build and Run work from its file`.
2. The program is written beside the source: `hello.c` makes `hello`, and `c.hello` makes `hello` beside the directory `c`. A `,xxx` suffix is dropped, and a program whose name would equal its source's takes the suffix `-prog`. In a directory that `!Code` keeps clean (inside the SDK, or not writable) it is written to `/tmp/roslin-code-<pid>/built/<leaf>`.
3. The program and its object are added to the repository's `.git/info/exclude`.
4. For C and C++ the engine writes `compile_commands.json` for the language server.
5. Each compile or link step runs as a task named `Build`.

A Mojo file is built with `mojo build --emit object --target-triple <triple> src -o prog.o`, then linked by `clang`.

### Building a project

A folder of C and C++ sources without a Makefile is built as one program, `<root>/<folder name>`. The sources are the C and C++ files up to 4 levels deep in either layout, and each is compiled to `<root>/o/<relative path with / as .>.o`, such as `o/c.main.o`.

A project with a Makefile is built by `make -C <root>`. Build passes no arguments, Rebuild `-B`, Run `run` and Clean `clean`. Errors with a relative `file:line:` are made absolute.

When no `.clang-format` lies above a file, the engine writes one with `BasedOnStyle: LLVM`, `IndentWidth: 4`, `BreakBeforeBraces: Linux`, `ColumnLimit: 100` and `AllowShortFunctionsOnASingleLine: None`.

### Where Run runs

| Place | `.box/code-run` | How a program starts |
|---|---|---|
| Task window | `task` | `Run <prog>` in a task window |
| GraphTask | `graphtask` | `Run <GraphTask> <prog>` in a task window |
| Game pane | `gamepane` | `<!GamePane beside !Code>/!RunImage <prog>` |
| Desktop | `desktop` | As a double-click in the Filer starts it |

The place is kept per project in `<root>/.box/code-run`. F7 moves to the next place that the file can run in. A Mojo program run in a task window that draws by VDU receives the note `Run in GraphTask (F7, or the Project menu) gives it a screen`.

### Build for

Build for packages a program that `!Code` builds itself. Shift-F6 builds for the place where Run runs, and Ctrl-F6 builds for the desktop. Except for a command, it creates `<dir>/!Name`, where the name is the leaf's letters, digits and underscores with a capital first letter (or `Program`), holding `!RunImage`, `!Boot,feb`, `!Run,feb` and `!Sprites,ff9`:

| Target | `!Run` |
|---|---|
| Desktop | `Set Name$Dir <Obey$Dir>`, `IconSprites <Name$Dir>.!Sprites`, `Run <Name$Dir>.!RunImage %*0` |
| GraphTask | `IconSprites <Obey$Dir>.!Sprites`, `Run <GraphTask$Dir> <Obey$Dir>/!RunImage %*0` |
| Game pane | `IconSprites <Obey$Dir>.!Sprites`, `Run <GamePane$Dir>.!RunImage <Obey$Dir>/!RunImage %*0` |

`!Boot` contains the same lines without the final `Run`.

### Debugging

F5 starts the debugger. The engine is a client of the Debug Adapter Protocol. For C, C++, Mojo, Modula-2 and Beef it drives `lldb-dap`, which uses `lldb-server`, and for Python and Lua `roslin-dap`, which runs the file with the language's own means of stopping it. A C, C++ or Mojo program is built with `-O0` and linked with a *wait object*, a constructor that holds the program before `main()` until the debugger traces it. A Makefile project is rebuilt with `make -B` under `ROSLIN_DEBUG_BUILD=1`. A desktop program is packaged as an application and started by `Filer_Run`, and the debugger attaches to it.

### Throwback

The engine sends `throwback on`, so the shell relays the DDEUtils throwback messages that other tasks broadcast (ThrowbackStart &42580, ProcessingFile &42581, ErrorsIn &42582, ErrorDetails &42583, ThrowbackEnd &42584, InfoForFile &42585, InfoDetails &42586). A severity of 1 or more is an error, and 0 is a warning. Each becomes a *problem*, which has a path, a line, a column and a message. F8 and Shift-F8 move through the problems.

### Other languages

`!Code` also edits, builds and runs files of the languages below. For Modula-2, Oberon, Dylan, Beef and Gleam the compiler is also a language server, which marks the mistakes in a file as `clangd` does for C. Most commands are `*` commands run in a task window.

| Language | Build | Run |
|---|---|---|
| Lua | `*LuaJIT -p <file>` | `*LuaJIT <file>` |
| BBC BASIC (&FFB) | `*RosBas <file>` | `*BASIC -quit <file>` |
| Modula-2, BCPL, FasterBASIC | `*Modula2 -c <file>` and so on | `*Modula2 <file>` and so on |
| Pascal, Oberon, Dylan, Beef | `*Pascal -c <file>` and so on | `*Pascal <file>` and so on |
| Lisp (&D22) | `*Lisp --check <file>` | `*Lisp --load <file>` |
| Logo | The engine checks the file | `*Logo <file>` |
| Scheme | As Run | `*Scheme --load <Linux path>` |
| Tcl | The engine checks the brackets | `*Tcl <Linux path>` |
| Forth | None | `*Forth <file>` |
| Python | A `compile()` of the file | `*Python3 <file>` |
| Smalltalk | None | `Smalltalk <file>` |
| Obey (&FEB) | None | `*Obey <file>` |
| Gleam (&A69) | `gleam build` | `gleam run` |
| Elixir (&A68) | `mix compile` | `mix run main.exs`, else `mix run` |

A BBC BASIC program is listed to be edited and tokenised again when it is saved.

### Keys and menus

| Key | Code | Action |
|---|---|---|
| F1 | &181 | Hover information, or evaluate while debugging |
| F2 | &182 | Rename |
| F3, Shift-F3 | &183, &193 | Find |
| Ctrl-F3 | &1A3 | Search the project |
| F4, Shift-F4 | &184, &194 | Definition, references |
| Ctrl-F4 | &1A4 | Switch between source and header |
| F5, Shift-F5, Ctrl-F5 | &185, &195, &1A5 | Debug go, debug stop, Run |
| F6, Shift-F6, Ctrl-F6 | &186, &196, &1A6 | Pause, Build for where Run runs, Build for the desktop |
| F7 | &187 | Next run place |
| Ctrl-F7, Ctrl-Shift-F7 | &1A7, &1B7 | Next and previous change |
| F8, Shift-F8, Ctrl-F8 | &188, &198, &1A8 | Next and previous problem, quick fix |
| F9 | &189 | Breakpoint |
| F10, F11, Shift-F11 | &1CA, &1CB, &1DB | Step over, step in, step out |

The application's menus are Code (3), Tabs (4), Project (5), Debug (6) and Git (7).

| Menu | Items |
|---|---|
| Project | 0 New, 1 Open recent, 2 Build, 3 Run, 4 Build -B, 5 Clean, 6 Stop, 7 next problem, 8 previous problem, 9 Flags, 10 build file, 11 run file, 12 Run in Task, 13 Run in GraphTask, 14 Run in GamePane, 15 Run on the desktop, 16 Build for the desktop, 17 Build for where Run runs, 18 New Gleam service, 19 Install as a service, 20 New project..., 21 New from sample..., 22 Deploy to Apps |
| Debug | 0 and 1 go, 2 over, 3 into, 4 out, 5 stop, 6 breakpoint, 7 clear, 8 condition..., 9 watch..., 10 attach... |
| Git | 0 status, 1 diff, 2 log, 3 commit, 4 commit all, 5 pull, 6 push, 7 fetch, 8 new branch, 9 switch, 10 clone, 11 init, 12 next change, 13 previous change, 14 revert change, 15 show changes |

A script can choose these through the automation socket, as `command K menu M I` (see the chapter *Automation*).

## The commands

### `*Make`

**Syntax**

```
make [-f FILE] [-C DIR] [-n] [-k] [-B] [-s] [-j N] [--no-print-directory] [VAR=VAL]... [TARGET]...
```

**Use**

The SDK's `make` reads makefiles written for GNU make and needs no shell or coreutils. It reads the makefile that `-f` names, or else the first of `GNUmakefile`, `Makefile`, `makefile`, `Makefile,fe1` and `makefile,fe1`. It exits with 0, or 2 on failure. The RISC OS error number is &C0128, and 17 for Escape.

A recipe line is run with `/bin/sh -c` when `/bin/sh` exists and the line needs a shell (it contains one of `|&;<>()$`, a quote, backquote or backslash, `*?[]~=#{}!` or a newline, or starts with a shell word such as `cd`, `export`, `if` or `for`). Otherwise the words are run directly. If the program is not on `PATH`, make performs `echo`, `rm`, `mkdir`, `touch` or `cp` itself.

RISC OS names are understood in rules. A word with one dot, no slash and no `%`, whose part before the dot is `c`, `h`, `o`, `s`, `cpp`, `c++`, `cc`, `cxx` or `hpp`, and which names no existing file, is read as `dir/leaf`. A suffix rule as RISC OS's `amu` writes it, such as `.c.o:`, becomes a pattern rule for each layout.

The built-in variables are `CC` (`cc`), `CXX` (`clang++`), `MOJO` (`mojo`), `AR` (`ar`), `RM` (`rm -f`), the empty `CFLAGS`, `CXXFLAGS`, `CPPFLAGS`, `LDFLAGS` and `LDLIBS`, `MAKE`, `SDK` and `TRIPLE` (the compilers' target).

| Target | Prerequisite | Recipe |
|---|---|---|
| `%.o` | `%.c` | `$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@` |
| `%.o` | `%.cpp`, `%.cc` | `$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@` |
| `o/%` | `c/%` | `$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@` |
| `o/%` | `cpp/%`, `c++/%` | `$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@` |

It understands `=`, `:=`, `::=`, `?=` and `+=`, `override`, `export` and `unexport`, the conditionals, `include` and `-include`, `.PHONY` and `.DEFAULT_GOAL`, and the functions `subst`, `patsubst`, `strip`, `findstring`, `filter`, `filter-out`, `sort`, `word`, `words`, `wordlist`, `firstword`, `lastword`, `dir`, `notdir`, `suffix`, `basename`, `addsuffix`, `addprefix`, `join`, `wildcard`, `foreach`, `if`, `or`, `and`, `shell`, `error`, `warning` and `info`.

**Example**

The objects are made from `c/main` and `c/util` by the built-in rule for `o/%`.

```
prog: o/main o/util
	$(CC) $^ -o $@
```

### `*Git`

**Syntax**

```
*Git [-C <directory>] <command> [options]
```

**Use**

Runs `boxgit`, BOX's git client over libgit2. `!Git` sets `Alias$Git` to `Run <Git$Dir>.bin.boxgit %*0`. libriscos also has a `*Git`, which runs `$CODE_GIT`, the SDK's `usr/bin/git`, or the first `boxgit` it finds in `!Git`. `!Git`'s `!Run` opens a task window at the `*` prompt.

### `*Mojo`

**Syntax**

```
*Mojo SRC [-o PROG]
```

**Use**

Builds one Mojo program with the same steps as `!Code`'s Build. It runs `Engine-<arch> --mojo SRC [-o PROG]`, and finds the engine through `$ROSLIN_CODE_ENGINE`, in `<Code$Dir>`, or in `/roslin/Apps/!Code`. Each step runs on the caller's terminal, and the command stops at the first that fails.

| Exit status | Meaning |
|---|---|
| 0 | Every step succeeded |
| The step's status | A step failed |
| 1 | The source could not be read, or a step could not be run |
| 2 | Bad arguments |
| 130 | A step ended on a signal |

### `*Project`

**Syntax**

```
project list [-t]
project new <type> <name> [-t]
project where <type> <name> [-t]
project sample [-t]
project sample <language>/<sample> [<name>] [-t]
```

**Use**

Makes a project from a template in `Home.projects.<language>.<name>`. With `-t` each answer is one line of tab-separated fields: type, language and summary for `list`; path, RISC OS name and the file to open for `new` and `where`. An error is one line on standard error with status 1, and a wrong command gives status 2. `sample` lists the samples, or makes a project from a copy of one.

A name is a letter followed by letters, digits and `_`, at most 32 characters. In every file's name and text, `{{name}}` is replaced by the name, `{{lname}}` by the name in lower case and `{{Name}}` by the name with a capital at each part between underscores. The project is created in a hidden folder and renamed into place, so it exists complete or not at all.

| Type | Folder | Contents |
|---|---|---|
| `c-cli` | `c` | `main.c`, `greet.c`, `greet.h`, a Makefile |
| `c-wimp` | `c` | `main.c` with a Declaritive window, a Makefile, and `!Name` |
| `cpp-cli` | `cpp` | `main.cpp`, `tally.h`, `tally.cpp`, a Makefile |
| `mojo` | `mojo` | `main.mojo`, `greet.mojo`, a Makefile |
| `basic` | `basic` | `main`, BASIC as text |
| `python`, `lua`, `tcl`, `modula2`, `bcpl`, `fasterbasic` | the language | The language's first files |
| `oberon` | `oberon` | `Main` and `Shapes`, a module that it imports |
| `oberon-wimp` | `oberon` | `Name`, an application with documents, on the module `Wimp`. Names of at most 9 characters |
| `gleam`, `gleam-service` | `gleam` | `gleam.toml`, `src/NAME.gleam`, and for a service a `!Service` |
| `elixir` | `elixir` | `mix.exs`, `lib/NAME.ex`, `main.exs`, `test/` |

There are more types: programs for !GraphTask and the game pane (`c-graphtask`, `c-gamepane` and others), `cpp-wimp`, `cpp-glazier`, `cpp-boost-cli`, `cpp-service`, `wimpbasic`, `wimpbasic-draw`, `wimpbasic-text`, `logo-app`, and `lisp`, `scheme`, `smalltalk`, `forth`, `logo`, `erlang`, `beef` and `dylan`. `project list` gives them all.

`!Code`'s New project... (Project menu item 20) does the same from a dialogue.

## Mojo programs and the riscos package

A Mojo program reaches RISC OS through BOX's `riscos` package, with ROSLIN's own `swi` and `declaritive` modules.

`riscos.swi` provides:

- memory: `alloc`, `free`, `addr`, `ptr`, `words`, `peek`, `poke` (32-bit words), `peek_byte`, `poke_byte`, `put_string`, `get_string`, `string_at` and `copy_string`;
- `struct Regs`: R0 to R9, each a 64-bit `Int`, with `unsigned`, `set_string`, `string` and `block`;
- `struct Buffer`: memory of the size asked plus 4 bytes, with `word`, `set_word`, `byte`, `set_byte`, `string` and `set_string`;
- calls: `swi_x` (returns the error block's address, or 0), `swi` (raises `Error(text)`), `swi_fast` (R0 to R4, no results), `number_of`, `name_of`, and `call(number or name, *args)`;
- state: `carry_set()`, `last_error_number()` and `generate_error(message, number)`.

`riscos.declaritive` provides `App(name)` with `window(spec)`, `poll()`, `close_down()` and `running`; `Window` with `set`, `set_number`, `get`, `get_number`, `patch`, `update`, `open` and `close`; `Event` with `kind`, `window`, `name`, `id`, `value` and `number`; and `report(message)`. `App.running` becomes false on a QUIT event, and on the CLOSE of the last open window unless a window's specification names `iconbar`.

| Kind | Value | Kind | Value |
|---|---|---|---|
| NONE | 0 | TICK | 9 |
| CLICK | 1 | KEY | 10 |
| CHANGE | 2 | CANVAS | 11 |
| SUBMIT | 3 | POINTER | 12 |
| MENU | 4 | RESIZE | 13 |
| CLOSE | 5 | SAVE | 14 |
| ICONBAR | 6 | PASTE | 15 |
| QUIT | 7 | DROP | 8 |

A SWI from Mojo has ten 64-bit registers. The X bit is cleared. The runtime answers some SWIs itself (OS_ReadModeVariable, OS_ReadMonotonicTime, OS_ReadMemMapInfo, OS_ReadDynamicArea for area 6, TaskManager_EnumerateTasks and a few others), and passes the rest to libriscos. An unknown SWI gives error &1E6, `SWI &<number> is not known on ROSLIN`. A register from &80000000 to &FFFFFFFF is sign-extended. Until the program calls Wimp_Initialise or opens a redraw it is in *console mode*, and VDU output is sent as bytes to standard output.

## Application notes

### A first desktop program in C

```
*Project new c-wimp hello
```

makes `Home.projects.c.hello` with `main.c`, a Makefile and `!Hello`. Open the folder in `!Code` and press Ctrl-F5 to build and run it. Ctrl-F6 packages it as an application.

### Variables

| Variable | Effect |
|---|---|
| `ROSLIN_SDK` | Names the SDK |
| `CODE_CC`, `CODE_MOJO` | The C and Mojo compilers `!Code` uses |
| `CODE_CLANGD`, `CODE_MOJO_LSP` | The language servers |
| `CODE_GIT`, `CODE_LLDB_DAP`, `CODE_ROSLIN_DAP` | boxgit, `lldb-dap` and `roslin-dap` |
| `CODE_MAKE_LOCAL` | Runs `make` as `!Code`'s own task even without an SDK |
| `ROSLIN_DEBUG_BUILD` | The compilers append `-g -O0` |
| `ROSLIN_CODE_ENGINE`, `Code$Dir` | Where `*Mojo` finds the engine |

See also: M09 of ROSLINSPEC; `docs/CODE.md`; the chapter *Languages*.

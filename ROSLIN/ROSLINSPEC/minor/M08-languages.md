# M08 Language runtimes: Lua, Tcl, Python 3, Forth, Lisp and Scheme

This component is the set of programming languages that ROSLIN carries as desktop applications: `!LuaJIT`, `!Tcl`, `!Python3`, `!Forth` (a Forth with a windowed shell of its own), `!Lisp`, `!Scheme` and `!Smalltalk`. The same build makes the compiled languages `!FasterBASIC`, `!BCPL` and `!Modula2`, which share the host layer in `apps/langs`. Each language is a 64-bit Linux program, static but for `!Python3`'s, inside a RISC OS [application directory](../glossary.md#a). The languages' own sources come from [BOX](../glossary.md#b), a sister project, unchanged, except Lua's: `!LuaJIT` is built on NewLua, ROSLIN's own compiler for LuaJIT's language (section 3.1). ROSLIN's code is the seam between each language and the rest of the system: the SWIs, the files, the Wimp, Declaritive windows and the two graphics panes.

## 1. Purpose

This document specifies how the language runtimes are built, packaged, started and joined to the desktop. It covers these sources:

- `apps/lua/`: `!LuaJIT`'s program, its `riscos` library seam and its game pane module.
- `src/newlua` (beside `src/ROSLIN`): NewLua, the Lua compiler and runtime that the program is built on. Its design is `docs/DESIGN.md` there.
- `apps/tcl/`: ROSLIN's `tclsh`, the `riscos`, `roshell`, `wimp`, `declaritive` and `gamepane` packages, and the Tcl notifier.
- `apps/python3/`: the `!Python3` Obey files and the Python game pane module.
- `apps/forth/`: `forthshell`, the windowed Forth shell.
- `apps/langs/`: the host layer for BOX's compiled languages, the bundle format and the runner table.
- `apps/sexp/`: the front ends for `!Scheme` and `!Smalltalk`, and the Smalltalk pane runner.
- `apps/lisp/`: `!Lisp`'s launcher of SBCL, ROSLIN's Lisp entry and its game pane library.
- `tools/build-newlua.sh`, `tools/build-luajit.sh`, `tools/build-tcl.sh` and `tools/langlibs.sh`: the builds of NewLua, LuaJIT, Tcl and the compiled languages' libraries.

The reader is assumed to know Linux and C well. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

Tk, which `!Tcl`'s `wish`, `!Python3`'s `tkinter` and `!LuaJIT`'s `tk` module carry, is specified in [Tk: the toolkit and its programs](M18-tk.md). The BEAM languages `!Erlang` and `!Gleam` are specified in [services, the firewall and the BEAM runtimes](../key/K21-services.md), and `!Elixir` in [Livebook and Elixir](M20-livebook.md).

`!Dylan`, `!Pascal`, `!Logo` and `!Beef` are languages too. The first three have rows in the runner table of [section 3.10](#310-the-run-targets-and-the-runner-table), and `!Dylan` and `!Beef` share the build rules of `apps/langs/langs.mk`. Their own documents are in `src/NewOpenDylan/docs`, `src/HsPascal/docs`, LOGOIDE.md and NEWBF.md.

The BBC BASIC interpreter is not part of this component. The [BBC BASIC specification](../key/K15-bbc-basic.md) describes it. The IDE that edits FasterBASIC, BCPL and Modula-2 belongs to the [development tools](M09-dev-tools.md). FasterBASIC's compiler, its runtime and its workers are specified in [FasterBASIC](M32-fasterbasic.md), and BCPL's compiler, its type inference and its memory in [BCPL](M33-bcpl.md); this document covers how `!FasterBASIC` and `!BCPL` are built, packaged and hosted.

## 2. Context

Every language is one of the program kinds in [the high-level design](../01-high-level-design.md#12-the-kinds-of-program). Each runs as a separate Linux process ([HLD-R01](../01-high-level-design.md#31-processes-and-sharing)). The program is static, linked against musl, and built for `aarch64` and `x86_64` ([HLD-R27](../01-high-level-design.md#37-build-and-test)).

A language reaches the rest of ROSLIN in one or more of these ways:

- **SWIs.** A SWI (software interrupt) is a RISC OS system call, named by a number. Lua, Tcl and the compiled languages make SWIs through libriscos's register layer, described in [the SWI layer](../key/K05-swi-layer.md). These are 64-bit SWIs: each register is 64 bits wide, so a heap pointer can be an argument.
- **The OS layer.** `*` commands, system variables, file names and file types come from [the OS layer](../key/K04-libriscos-os.md).
- **Declaritive.** Lua (through `lib/declaritive.lua`), Tcl, Lisp, Scheme and Smalltalk describe windows as JSON through [Declaritive](../key/K13-declaritive.md). BCPL and Modula-2 reach Declaritive through library modules in their applications' `lib`.
- **The engine link.** Lisp, Scheme and Smalltalk run BOX's engines in a separate process, reached through the line protocol of [ROSAPPS](../key/K14-rosapps.md).
- **The run targets.** A program can run in a [task window](M05-taskwindow-throwback.md), in [GraphTask](M06-graphtask.md) or in [the game pane](M07-gamepane.md).

```mermaid
flowchart LR
    TW["TaskWindow"] -->|"runs REPL or script"| Lang["Language program"]
    GT["!GraphTask"] -->|"runner.h"| Lang
    GP["!GamePane"] -->|"runner.h"| Lang
    Lang -->|"64-bit SWIs"| Reg["libriscos register layer"]
    Lang -->|"commands, variables, names"| OS["libriscos OS layer"]
    Lang -->|"JSON windows"| Decl["Declaritive"]
    Lang -->|"engine link"| Eng["BOX engine process"]
    Lang -->|"VDU codes or GP stream"| GT
    Lang -->|"canvas or GP stream"| GP
    Reg --> Wimpd["wimpd"]
    OS --> Wimpd
    Decl --> Wimpd
```

### 2.1 The applications

| Application | Program | Language source | Command | File type |
|---|---|---|---|---|
| `!LuaJIT` | `luajit` | NewLua 0.2, for LuaJIT 2.1's language | `*LuaJIT` | &18C Lua |
| `!Tcl` | `bin/tclsh`, `bin/wish` | Tcl 9.1.0, Tk 9.1.0 | `*Tclsh`, `*Tcl`, `*Workflow`, `*Wish` | &A6D Tcl, &A6C Workflow, &A6B TkScript |
| `!Python3` | `bin/python3`, linked again with `_tkinter` | CPython 3.14.8 (cpython-box) | `*Python3` | &A73 Python |
| `!Forth` | `bin/f66`, `bin/forthshell` | F66's library, `libf66.a` (`src/F66`) | `*Forth` | &A74 Forth |
| [`!FasterBASIC`](M32-fasterbasic.md) | `bin/fasterbasic` | zfb2026 | `*FasterBASIC` | &A75 FBasic |
| [`!BCPL`](M33-bcpl.md) | `bin/bcpl` | MacBCPL | `*BCPL` | &A76 BCPL |
| [`!Modula2`](M45-modulaide.md) | `bin/modula2` | MacModula2 | `*Modula2` | &A7B Modula2, &A7C M2Def |
| `!Lisp` | `!RunImage`, `Engine-<arch>` | SBCL, Debian's (with `lem.core` and `sbcl.core`) | `*Lisp` | &D22 LispText (or a name ending `.lisp` or `.lsp`) |
| `!Scheme` | `!RunImage`, `Engine-<arch>` | Scheme-BOX (Chez Scheme) | `*Scheme` | &ED1 EdSProg |
| `!Smalltalk` | `!RunImage`, `bin/stpane`, `.engine/Engine-<arch>` | MACVM-BOX | `*Smalltalk` | &A71 Smalltlk |

A file type is RISC OS's 12-bit number for the kind of a file, carried in a `,xxx` suffix on the Linux name ([HLD-R26](../01-high-level-design.md#36-files)). A runnable bundle (see [section 3.9](#39-bundles)) is type &FE6.

### 2.2 How an application is started

Each application has a [`!Boot`](../glossary.md#b) [Obey file](../glossary.md#o) that the [Filer](../glossary.md#f) runs when it first sees the application. A `!Boot` file does these things:

1. It sets `<App>$Dir` to the application's directory, for example `LuaJIT$Dir`.
2. It loads the application's sprites with `IconSprites`.
3. It sets `Alias$<Cmd>`, which defines the `*` command (see [alias](../glossary.md#a)). `!Tcl`'s `!Boot` sets only `Alias$Tclsh`, because `*Tcl` and `*Workflow` are commands of libriscos's command table.
4. For a file type that has a run action, it sets `Alias$@RunType_XXX` to the command that runs a file of that type. The compiled languages also set `Alias$@EditType_XXX`, which opens the IDE.
5. Where libriscos does not already name the type, it sets `File$Type_XXX` to the type's name.

The names of the types &18C Lua, &A73 Python, &A6D Tcl and &A6C Workflow are in libriscos's own type table in `libriscos/os.cpp`, so `!Python3` and `!Tcl` do not set `File$Type_XXX`. `!LuaJIT` sets `File$Type_18C` as well. The run actions of `!Lisp` and `!Scheme` obey their `!Run`, which opens the IDE with the file. `!Smalltalk`'s run action is `*Smalltalk`.

The `!Run` file is obeyed when the user double-clicks the application. For most languages it opens a task window with a prompt, using `TaskWindow "<command>" -name <Name> -quit`. `!Forth` starts `bin/forthshell` instead. `!FasterBASIC`, `!BCPL` and `!Modula2` start the IDE, `bin/ide -lang <lang>`. `!Lisp`, `!Scheme` and `!Smalltalk` start their front ends as Wimp tasks.

## 3. Behaviour

### 3.1 Lua

`apps/lua/lua.c` is the program `luajit`. It is written to LuaJIT's C API, which NewLua also provides, and the Linux builds link it with NewLua (`out/<cpu>/newlua-luajit`; the Makefile's `LUA_PROG`). `LUA_PROG=roslin-luajit` builds it on LuaJIT 2.1 instead, and the Mac host build always does.

NewLua runs a script from its text at once, as quick code. A function called 300 times, or a loop that has gone round 2,000 times, is compiled by LLVM on another thread while the program goes on. It makes no bytecode and no traces. `jit.on()`, `jit.off()` and `jit.status()` control and report this compiling, and `jit.opt.start` checks its arguments and changes nothing.

`*LuaJIT -build SCRIPT [-o PROGRAM]` runs `!LuaJIT/newlua --roslin`, which compiles the script into a static program of its own and links it with the SDK.

Without `-build`, `main()` does these steps:

1. It makes a Lua state with `luaL_newstate()` and `luaL_openlibs()`, and puts `luaopen_riscos` in `package.preload.riscos`, so that `require "riscos"` loads the RISC OS library.
2. It takes the program's directory from `argv[0]`. When `argv[0]` has no `/`, it reads `LuaJIT$Dir` instead. It puts `<dir>/lib/?.lua;` at the front of `package.path`.
3. It builds the `arg` table as LuaJIT's `luajit` does: `arg[0]` is the script, the script's arguments follow from `arg[1]`, and the program and the options are at the negative indices.
4. It runs the options in order, as LuaJIT's own `luajit.c` does: `-e chunk`, `-l name`, `-j cmd` (`jit.on`, `jit.off`, `jit.flush`, or a `jit.*` module's `start`, such as `jit.p`), `-O[opt]` (`jit.opt.start`) and `-b ...` (`jit.bcsave` with the rest of the line), and `-i`, `-v`, `-E`, `--` and `-`. A bad option prints the usage and exits with status 1. ROSLIN adds `-p`: the script is loaded and not run, a syntax error is printed on `stdout` with its file and line, and the status is 1 (0 for a file that loads, with nothing printed). The `jit.*` modules are `!LuaJIT`'s `lib/jit`, which `tools/build-luajit.sh` copies from LuaJIT's source with the target's `vmdef.lua`. With NewLua the Makefile removes `v.lua`, `dump.lua`, `bc.lua` and `dis_*.lua`, so `-jv`, `-jdump` and `-bl` fail with an error and status 1, and `-b` saves a file that holds the script's text and runs as a script.
5. With no script it runs `repl()` (also after the script with `-i`).
6. With a script it maps the name through `ro_host_path()`, so a RISC OS name or a Linux name is accepted. If no file has that name, it tries the name with `,18c`, `,fff` and `,feb` appended, in that order. It then calls `luaL_loadfile()` and `lua_pcall()` with the script's arguments as `...`. A script `-` is read from standard input.

The REPL reads lines with the task window line editor (`lineedit_read()`) when it runs in a task window, and with `fgets()` otherwise. The prompt is `> `, or `>> ` on a continuation line. Each line is first tried as `return LINE`, and any values are printed with `tostring`, separated by tabs. If that does not compile, the line is loaded as a statement. A syntax error whose message ends in `'<eof>'` means the statement is unfinished, so the line is kept and the next line is added to it. An error is printed and the prompt returns. Escape in the line editor drops the lines kept so far. The REPL prints the banner `LuaJIT 2.1 on ROSLIN.  os.exit() leaves.` when it starts.

When a script fails to load or raises an error, `luajit` prints `LuaJIT: <message>` on `stderr` and exits with status 1. A script that ends normally gives exit status 0.

The `riscos` library is BOX's `modules/luajit/riscos.c`. It calls a small seam, `riscos_sys.h`, which `apps/lua/sys_roslin.c` answers with libriscos. A call of `riscos.sys(name, ...)` goes through these steps:

1. `swi_str2num()` turns a SWI name into a number with `swix_number()`. An unknown name gives -1, and `riscos.sys` then returns `nil` and `sys: SWI name not known`.
2. BOX's `callswi()` refuses a string argument longer than 255 bytes. `swi_args()` copies each string argument into a NUL-terminated buffer from `malloc()` and puts each number in a register, up to 8 arguments.
3. It calls `swix_regs()` with the number, the registers and the register kinds, then frees the copies.
4. On an error it returns the `_kernel_oserror` as an `oserror`, and `riscos.sys` returns `nil` and the error's message. Otherwise each of the first 8 output registers is returned whole when its kind is `'p'` (a pointer), and sign-extended from 32 bits otherwise.

### 3.2 Tcl start-up

`apps/tcl/tclmain.c` is ROSLIN's `tclsh`. Tcl is also ROSLIN's command shell. Its `main()` does these steps:

1. It reads `/proc/self/exe`. Unless `TCL_LIBRARY` is already set, it sets `TCL_LIBRARY` to `<app>/lib/tcl9.1` when `init.tcl` is there.
2. If `argv[1]` is not an option and not an existing path, it maps `argv[1]` from a RISC OS name with `ro_file_path()`.
3. `tclriscos_set_runner()` calls `os_set_program_runner()`, so that a program started by a `*` command runs in the foreground on Tcl's terminal.
4. `tclriscos_set_notifier()` calls `Tcl_SetNotifier()` before any notifier exists (see [section 3.4](#34-the-tcl-notifier-the-one-loop)).
5. It calls `Tcl_FindExecutable()` and `Tcl_Main()` with `app_init()`.
6. `app_init()` calls `Tcl_Init()`, `Riscos_Init()`, `Roshost_Init()` and `Decltcl_Init()`. `Roshost_Init()` registers the ROSApps SWIs once and creates `riscos::ctl`. `app_init()` sets `tcl_platform(roslin)` to 1 and runs `package require roshell`. If that fails, the error names `info library`, `auto_path` and the executable.
7. When `tcl_interactive` is set, it installs a `SIGINT` handler, creates the commands `roshell::escape` and `roshell::readline`, runs `::roshell::main` and then calls `Tcl_Exit(0)`.

### 3.3 The Tcl shell

The `roshell` package, in `apps/tcl/lib/roshell1.0/roshell.tcl`, makes Tcl's prompt a RISC OS command line. A word that Tcl does not know is run as a `*` command.

The rule that separates the two is this: a word spelt exactly as a Tcl command, which is always lower case, is Tcl's. Any other spelling is the `*` command. So `set` is Tcl's command and `Set` is RISC OS's `*Set`.

`roshell::main` sources the first file that exists of `<home>/Startup,a6d`, `<home>/Startup` and `<home>/.tclshrc`. The home directory is `<Choices$Write>.Tcl` as a Linux path, or `~/Choices/Tcl` when `Choices$Write` is not set. The loop then repeats `Step`:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Collecting : line not complete
    Collecting --> Collecting : more lines
    Collecting --> Obeying : info complete
    Idle --> Obeying : complete line or * line
    Idle --> Idle : Escape drops the line
    Obeying --> Idle : result or error printed
    Idle --> [*] : end of input or quit
```

1. `Read` calls `roshell::readline` with the prompt. The prompt is the current directory's RISC OS name followed by `% `. A name longer than 48 characters is shortened to `..` and its tail. A continuation line has the prompt `> `. While the `::roshell::eventloop` array is not empty, `readline` is called with `-events`, so that windows keep working while a line is edited.
2. `readline` returns one of `{line TEXT}`, `{eof {}}`, `{escape {}}` or `{plain {}}`. With `plain`, which means the terminal is not a task window's, the shell prints the prompt and reads with `gets stdin`. `WaitLine` waits on a `stdin` file event with `vwait` while windows are open.
3. On `escape` the shell prints a blank line and drops the line. On `eof` the loop ends.
4. A line that does not start with `*` and is not yet complete by `info complete` is kept, and the next line is added to it.
5. `Obey` adds the line to the history and arms Escape. A line that starts with `*` goes whole to `riscos::shell`, and `quit` there leaves the shell. For any other line whose first word is not a Tcl command but is a `*` command or a runnable file, each `$` that follows a letter, digit or `_` and is not followed by `{` is escaped, so that a name such as `<Obey$Dir>` reaches RISC OS intact. The line is evaluated with `uplevel #0`.
6. Escape is disarmed. An error is printed on `stderr` and a result on `stdout`.

`::unknown` is replaced, and Tcl's own is kept as `::tcl::unknown_tcl`. For an unknown word it does these steps:

1. A leading `*` marks the word as a `*` command. If `auto_load` finds a Tcl command of that name, Tcl's command runs.
2. At the prompt, a word counts as a `*` command when `riscos::iscommand -files` says so: a command, an alias, a file on `Run$Path`, a file by name, or a program on `PATH`, with a retry in lower case. History forms that start with `!` or `^` are left to Tcl. In a script only commands and aliases count.
3. Otherwise `::tcl::unknown_tcl` is called.
4. The line is rebuilt by `roshell::Line`, which double-quotes words that hold spaces or quotes, and passed to `riscos::shell`. An error is raised again with its `errorCode`.

`::exec` is also replaced, and Tcl's own is kept as `::tcl::unix_exec`. A read trace on `::env` falls back to system variables, so `$env(Obey$Dir)` reads the system variable when Linux has no such variable. `auto_noexec` is set to 1.

`riscos::shell LINE` runs a command line through `run_line()`:

1. It flushes output and calls `os_cli()`. If that succeeds, it is done.
2. If the error is exactly `File '<word>' not found`, it looks for the word on `PATH` as typed, then in lower case.
3. If it finds a program, `run_words()` forks and execs it, with `SIGINT` and `SIGQUIT` set to their defaults, and waits. The status, the exit code or 128 plus the signal number, goes through `os_return_code()`, which applies the `Sys$RCLimit` rule.
4. Otherwise it returns the command's own error.

`riscos::star CMD` returns a command's output as a value. It makes a file with `mkstemp()` in `$TMPDIR` (or `/tmp`), unlinks it at once, points descriptor 1 at it, runs `run_line()` and restores descriptor 1. It then reads the file back, removes CR bytes and converts the text to UTF-8.

#### Escape

The task window sends `SIGINT` when the user presses Escape. The handler `on_interrupt()` calls `Tcl_AsyncMark()` only while `roshell::escape` is 1, that is, while a command runs. The asynchronous handler `escape_proc()` then does one of two things:

- With an interpreter in hand, it sets the result `Escape` and `errorCode` to `{RISCOS 0x11 Escape}` and returns `TCL_ERROR`.
- Without one, which is the case inside the event loop, it calls `Tcl_CancelEval()` on the shell's interpreter, so that `vwait` and `update` end.

`roshell::escape 0` calls `Tcl_Canceled()` to clear a cancel that nothing has seen. A cancel that reaches `Obey` as `{TCL CANCEL *}` is reported as `{RISCOS 0x11 Escape}`. Escape ends the running command and leaves the shell running.

### 3.4 The Tcl notifier, the one loop

A notifier is Tcl's wait for events. `apps/tcl/tclnotify.c` replaces Tcl's notifier with one that can wait inside Wimp_Poll, the call by which a Wimp task waits for its next event. This makes Tcl's notifier the only wait in the process. Windows from Declaritive and Tcl's file events and timers are all served by the one loop.

1. The first thread's notifier is the main one. Its alert pipe, made with `pipe2()` and `O_NONBLOCK|O_CLOEXEC`, is registered as a libriscos [poll word](../glossary.md#p) with `wimp_poll_word()`.
2. `create_file_handler()` adds or updates a handler. On the main thread, a handler that waits for reading has its descriptor registered as a poll word of its own.
3. `wait_for_event()` converts Tcl's time-out to milliseconds, capped at 0x7FFFFFFF. A time-out of -1 means wait for ever. On the main thread, when `wimp_users` is above 0 and `wimp_is_task()` is true, it calls `wimp_wait()`. Otherwise it calls `poll_wait()`.
4. `poll_wait()` polls the alert pipe and every handler's descriptor, with 32 `pollfd`s on the stack and `malloc()` beyond that. `POLLHUP` and `POLLERR` count as both readable and writable. Ready handlers are queued as file events.
5. `wimp_wait()` first calls `poll_wait()` with no wait. If any handler waits for writing or for an exception, the wait is capped at 20 ms. It then calls `wimp_poll_idle()` with mask bits 4 and 5 set, which hide pointer leaving and entering events, and with bit 0 set too when there is no time-out, which hides null events. If `wimp_poll_idle()` fails because the process has stopped being a task, it falls back to `poll_wait()`. It turns poll words that are set into queued readable events.
6. `alert_notifier()` writes one byte to the alert pipe. `Tcl_AsyncMark()`, used for Escape, and `Tcl_ThreadAlert()`, used for Declaritive, wake the wait this way.

```mermaid
sequenceDiagram
    participant Tcl as Tcl event loop
    participant N as tclnotify.c
    participant L as libriscos
    participant W as wimpd
    Tcl->>N: wait_for_event(timeout)
    N->>N: poll_wait, no wait
    N->>L: wimp_poll_idle(mask, time)
    L->>W: Wimp_Poll
    W-->>L: event, or a poll word set
    L->>L: post filter: decl_dispatch
    L-->>N: event
    N->>Tcl: queued file or window events
    Tcl->>Tcl: run bound scripts
```

Only the main thread's notifier waits in Wimp_Poll. A thread made by Tcl's thread package gets a notifier of its own, held in a thread-local variable, with its own alert pipe, and waits with `poll()` only. `finalize_notifier()` frees these and never frees the main one.

### 3.5 Declaritive windows from Tcl

The `declaritive` package has a C half, `apps/tcl/decltcl.c`, and a Tcl half, `apps/tcl/lib/declaritive1.1/declaritive.tcl`. A script makes a task and windows like this:

1. `declaritive::task NAME` makes the task. The default name comes from `argv0`: a `,xxx` suffix is removed, `!RunImage` gives the directory's name, and a leading `!` is removed. With no `argv0` the name is `Tcl`.
2. `::declaritive::Task` joins the process's Wimp task with `ds_adopt()` if one exists, and otherwise calls `decl_initialise()`. It registers a pre-filter and a post-filter once, calls `Tcl_SetMainLoop(main_loop)` and `tclriscos_wimp_loop(1)`, which adds 1 to `wimp_users`.
3. The Tcl side sets `::roshell::eventloop(declaritive)`. When the shell is not interactive, it installs a `bgerror` that reports a background error in a Wimp error box.
4. `declaritive::window SPEC` turns a Tcl dict into JSON and calls `Create`. The lists `nodekeys`, `listkeys`, `textkeys` and `itemkeys` decide which keys hold nodes, lists, text and items. The package records which windows keep the task running (every window except a save box), which have an icon bar icon and which are shown. The option `-closed` makes the window without opening it.

The filters connect Declaritive to Tcl without running Tcl code inside Wimp_Poll:

- The post-filter passes every Wimp event to `decl_dispatch()`. An event for the program is queued as a `decl_tcl_event` and `Tcl_ThreadAlert()` is called. A dispatch error is queued with kind -2. The filter claims every event except `DECL_EV_NOTOURS`, null events and poll word events.
- The pre-filter, when `ds_poll_wants()` asks for null events, clears mask bit 0 and sets the idle time from Declaritive's next tick. The tick is in centiseconds and is multiplied by 10 to give milliseconds. A tick more than 20000000 cs away is capped at 200000000 ms.

`event_proc()` calls `::declaritive::Event` at global level with the event's kind, window, name, node id, value, number, x and y. `Event` looks for a binding in the window, then in `*`. For each it tries the event name, the node id, the kind and `*`. It substitutes the `%` codes in the bound script (`%W %w %n %i %v %k %N %x %y %%`) and runs it with `uplevel #0`. Errors go to `Tcl_BackgroundException()`. After the main script ends, `main_loop()` runs `Tcl_DoOneEvent()` while the task exists.

The task ends in one of two ways:

- `declaritive::quit`, or a quit event.
- `Ending`, when a window that keeps the task closes or is deleted, and no such window is shown and none has an icon bar icon.

Each way calls `::declaritive::Closedown`, clears the package's arrays, removes the `eventloop` entry and sets `running` to 0. `declaritive::run` waits with `vwait` until `running` is 0. When the task was adopted, `Closedown` deletes only Declaritive's windows and leaves the task.

The event kinds are listed in this table.

| Kind | Name | Kind | Name |
|---|---|---|---|
| 1 | click | 9 | tick |
| 2 | change | 10 | key |
| 3 | submit | 11 | canvas |
| 4 | menu | 12 | pointer |
| 5 | close | 13 | resize |
| 6 | iconbar | 14 | save |
| 7 | quit | 15 | paste |
| 8 | drop | | |

A drop's value has length `x` when `y` is 1, because the value is the data itself and may hold NUL bytes. A paste's value has length `number`. The value of a save, or of a drop of a file (`y` 0), is converted with `riscos::path` when it is a RISC OS name. An event of kind -2 is a dispatch error, which `Event` raises as a Tcl error with `errorCode {RISCOS 0xNN text}`.

### 3.6 ROSApps SWIs and other shells' documents

`apps/tcl/roshost.cpp` registers the ROSApps SWIs with `swix_register()` inside `tclsh` only. Open, Send, Poll, Close, Info and LinuxPath act on this process's own engine sessions through `riscos_rosapps.h`. Enumerate, Command, Tap and Record act on documents open in other ROSAPPS shells, reached through each shell's automation socket. Last works for either kind.

Enumerate with a context of 0 does these steps:

1. `refresh()` lists the `<pid>.sock` files in `automate_dir()`. For each new one it connects an `AF_UNIX` socket and sets `FD_CLOEXEC`. A socket that refuses the connection (`ECONNREFUSED`) is removed.
2. It sends `list` and reads `doc K WINDOW STATE APP` lines until `end`.
3. The `known` table gives each document, identified by its shell's process id and `K`, a stable index. The document's session number is 0x1000 plus that index.

`conn_say()` sends a line within 2000 ms, with `MSG_NOSIGNAL`. `conn_reply()` waits up to 2000 ms in 50 ms steps. Lines of the form `tap K text` and `rec K text` that arrive meanwhile are put in queues of their own. Command sends `command K LINE` and expects `ok`. Tap and Record send `tap K 1|2` or `record K 1|2`, where 1 starts and 2 stops. With R1 set to 0, they read the next queued line instead. Last sends `last K KIND` and expects `last TEXT`. When the document has gone, the error is 0x1E6, `ROSApps: the document is not open any more`.

### 3.7 The wimp package

The `wimp` package, `apps/tcl/lib/wimp1.0/wimp.tcl`, carries BOX's API for driving the desktop from a script. It works over `riscos::ctl`, which uses wimpd's [control connection](../glossary.md#c). wimpd obeys the control connection only when it was started with `--control` ([HLD-R12](../01-high-level-design.md#32-the-window-server)). Without it every call fails with `errorCode {WIMP nocontrol}`.

`wimp::click W` does these steps:

1. `Handle` resolves `W`. Eight hexadecimal digits, with an optional `&` or `0x`, are a window handle. Any other text names the first window whose title contains it, ignoring case. If none matches, the error code is `{WIMP nowindow}`.
2. With `-front 1`, the default, the window is brought to the front and the script waits 150 ms.
3. `-at {dx dy}` places the click from the top left of the visible area, with y downwards. The default is the centre.
4. The pointer is moved, the button is pressed and released (twice for `-double`), and the script waits 80 ms. Each step is a `riscos::ctl pointer` call with the mask of held buttons: Select 4, Menu 2, Adjust 1.

### 3.8 The compiled languages

`apps/langs/f66.c`, `fasterbasic.c`, `bcpl.c` and `modula2.c` are the main programs of BOX's compiled languages. Each language's library calls a table of hooks for its input, output, files and SWIs, and `apps/langs/langhost.c` answers those hooks from Linux and libriscos. A run of `fasterbasic`, `bcpl` or `modula2` does these steps:

1. It installs a 64 KB alternate signal stack and `SA_SIGINFO` handlers for `SIGSEGV`, `SIGBUS` and `SIGILL`. Each handler records the fault address and the program counter from `lh_fault_pc()`.
2. `lh_bundle()` checks whether the program is a bundle (see [section 3.9](#39-bundles)) and unpacks it if so. The program then replaces its arguments with itself, the unpacked source and its original arguments, at most 65 in all.
3. It parses `-c`, `-t`, `-d` (BCPL and Modula-2 only) and `-O0` to `-O3`. (Modula-2 also has `lsp`, `-build`, `-app` and `-g`: [M45](M45-modulaide.md).) With no file left, it prints its syntax on `stderr` and exits with status 2.
4. FasterBASIC loads the source with `lh_file_load()`. BCPL and Modula-2 take the file's RISC OS name from `lh_program_name()` and set the library to the bundle's library or `<bin>/../lib`. A file that is not there gives `<Language>: <file> not found` and exit status 1.
5. It fills the hook table and runs the program under `sigsetjmp()`. A fault jumps back with result -4, and the language's recover call is made. The language's end-of-run call follows.

The language's run call returns a result, which the program turns into a message and an exit status as this table shows.

| Result | Message on `stderr` | Exit status |
|---|---|---|
| -1 | The program did not compile. | 1 |
| -2 | Not enough memory (FasterBASIC only). | 1 |
| -3 | The program could not be run (FasterBASIC) or started (BCPL, Modula-2). | 1 |
| -4 | The program stopped with signal N at the fault address, with the PC. | 1 |
| -5 | The program stopped with an error (BCPL, Modula-2). | 1 |
| -6 | `Escape` (BCPL, Modula-2). | 1 |
| any other | None. | The result ANDed with 255 |

`f66` parses `-i` and `-e`, loads the file, sets the hooks with `f66_set_hooks()` and boots the Forth through `guarded()`. It catches `SIGSEGV`, `SIGBUS`, `SIGILL` and `SIGFPE` on a 64 KB alternate stack with a plain handler, so it reports the signal only. `guarded()` wraps each evaluation in `sigsetjmp()` and calls `f66_recover()` after a fault, which prints `Forth: Forth code stopped with signal N`. `f66` does not read bundles. At the prompt, each line from `lh_read_line()` is run guarded. A return code of 1 means `bye`. After each line it prints ` compiled` while a definition is open, and ` ok` otherwise.

FasterBASIC's graphics statements are drawn according to the run target. BCPL and Modula-2 draw through their GamePane library modules instead, and Forth has no graphics hook. `apps/langs/lh_gfx.c` writes VDU codes when the target is `graphtask`. VDU codes are the byte stream that RISC OS's text and graphics output takes (see [VDU](../glossary.md#v)). The default screen is 640 x 480 pixels, mapped to 1280 x 960 OS units. `apps/langs/lh_gamepane.c` draws on `!GamePane`'s shared-memory canvas when the target is `gamepane`. Its default size is 320 x 240 and its largest is 640 x 480. Its palette is RISC OS's default one of 256 colours.

### 3.9 Bundles

A bundle is one executable file that holds a language's static program and a program's source. The IDE's Build for... command writes it (see [the development tools](M09-dev-tools.md)). `apps/langs/bundle.h` defines two formats.

| Format | Layout after the program, in order |
|---|---|
| 1 | source; leaf name, 64 bytes, zero-padded; target, 4 bytes little-endian; source length, 8 bytes little-endian; `ROSLINRUN1` |
| 2 | source; library entries; leaf name, 64 bytes; target, 4 bytes; source length, 8 bytes; entries' total length, 8 bytes; `ROSLINRUN2` |

A library entry is a path from the library, ending in a zero byte, then its length as 8 bytes little-endian, then its bytes. When the program starts, `lh_bundle()` does these steps:

1. It reads the end of `/proc/self/exe`. If there is no trailer, it returns.
2. It makes a directory `/tmp/roslin-run-XXXXXX`, which is removed when the program exits.
3. It writes the source there under the leaf name, because a Modula-2 module's name is its file's. An empty leaf, or one that contains `/`, is replaced by `Program`. It writes any library entries into a `lib` beside it. An entry whose name contains `..` or starts with `/` is refused, and every length is checked. The source and the library entries together must be under 1 GiB. If any step fails, the directory is removed and the program runs as an ordinary program.
4. It sets the run target from the trailer, unless `ROSLIN_TARGET` is already set.
5. It returns the source's path, and the caller replaces its arguments as [section 3.8](#38-the-compiled-languages) describes.

### 3.10 The run targets and the runner table

The run target is where a language program shows its output:

- `command`: a plain program, usually in a task window.
- `graphtask`: VDU codes to [GraphTask](M06-graphtask.md).
- `gamepane`: [the game pane](M07-gamepane.md)'s canvas, or its escape stream.
- `wimp`: the program's own windows.

`ROSLIN_TARGET` or a bundle's trailer sets it. When a source file is dropped on `!GamePane` or `!GraphTask`, the pane uses `apps/langs/runner.h` to choose the program that runs it:

1. `runner_type_of()` finds the file type from the `,xxx` suffix. When there is none, or it is `,fff`, the name's ending decides: `.lisp` or `.lsp` gives `RUNNER_LISP` (&D22, LispText), `.ss` or `.scm` gives &ED1, `.mst` or `.st` gives &A71, `.lua` gives &18C, `.py` gives &A73, `.tcl` gives &A6D, and `.lg` or `.logo` gives &A72.
2. `runner_of()` takes `ROSLIN_RUNNER_<TYPE>` from the environment when it is set. Otherwise it uses `<App>/<prog>` in the directory two levels above `/proc/self/exe`, which must be executable. For Tcl it also sets `TCLLIBPATH` to `<app>/lib <app>/lib/tcl9.1`.
3. `runner_args()` builds the arguments. Lisp and Scheme sources get `--load`, and BBC BASIC and Logo sources `-run`. The path comes last.
4. The pane starts the child with `ROSLIN_TARGET` set to `gamepane` or `graphtask`, and with `ROSLIN_GAMEPANE` naming the canvas file for the game pane.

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

Each language has a game pane library, and each library draws in one of these ways:

| Language | How it draws |
|---|---|
| Lua (`gamepane.lua`) | GamePane SWIs, one SWI to each method |
| BCPL (`gamepane.bcl`), Modula-2 (`GamePane.def`, `GamePane.mod`) | GamePane SWIs &C0281 to &C0296 |
| Python (`gamepane.py`), Tcl (`gamepane1.1`) | The GP escape stream for `gamepane`, VDU codes for `graphtask` |
| Lisp (`apps/lisp/lisp/gamepane.lisp`) | libriscos's game pane calls, through a shared object |
| Scheme (`gamepane.ss`) | The GP escape stream for both targets; `!GraphTask` draws the stream as VDU codes |
| Smalltalk | `stpane` draws on the canvas itself in `!GamePane` (`apps/sexp/stcanvas.h`), and writes the GP escape stream in `!GraphTask` |
| FasterBASIC | Graphics statements through `lh_gfx.c` or `lh_gamepane.c` |

The GP escape stream is a way to make GamePane calls by writing to standard output. Each call is `ESC _ GP<Name> <decimal arguments> [text] ESC \`. The stream libraries write `Attach`, `Present`, `Clear`, `Plot`, `Rect`, `Line`, `Colour` and `Text`. In `graphtask` mode the Python and Tcl libraries write VDU 22,28 first, then sequences of VDU 25, 18, 19 and 23,17, with VDU 5 and VDU 4 around text. The pane is 640 x 360 pixels with (0, 0) at its top left. In Python and Tcl a frame lasts 1/60 s (16667 µs), and the schedule is reset when a frame is more than 0.1 s late. The Lisp library waits with libriscos's `gamepane_wait()`, and the Scheme library's `gp-wait` sleeps 16666667 ns.

Lua, Tcl, Python and Lisp also have a module for [game controllers](M34-game-controllers.md) (`gamepad`) and one for scenes in three dimensions (`scene3d`, [the 3D view](M36-3d-view.md)). Lua has `gamekit`, what ROSLIN's games share (`docs/GAMEKIT.md`).

### 3.11 forthshell

`apps/forth/forthshell.c` runs the Forth in a Wimp window of its own, with the Forth in the same process. It is a Wimp task named `Forth`, started by Declaritive (`decl_initialise()`), with the window `Forth shell`, the icon bar icon `!forth` and a bar of four menus, File, Edit, Run and Help, as the six Turbo IDEs' (`docs/IDE-CONSISTENCY.md`, 2.2). MENU anywhere else in the window opens File. The icon bar's menu, `Forth`, holds the four as submenus. The window holds the bar, a program pane while a file is open in it, an output pane, an entry area of several lines and a status line that shows the stack and the base. The words the shell knows are kept in a list, for Tab, `words`, `see` and F1, and are not shown in the window.

1. It calls `decl_initialise()`, which is `Wimp_Initialise` as well, and reads `Forth$Dump`.
2. It measures the font `Corpus.Medium` at 12 point, and uses the system font if that fails.
3. It makes the window, the icon bar icon and the Open box (closed), reads the history and the list of recent files from Choices, starts the Forth with `reset_forth()`, which prints the banner, and includes the file named on the command line, or with `-edit` opens it in the program pane.
4. Return submits the entry when `forth_entry_open()` is `F66_OPEN_NONE`, which means no definition, comment or string is open, or always when Shift or Ctrl is held. Otherwise Return starts a new line indented as the last one was, by 2 spaces by default and at most 32. F5 runs the text of the program pane when a file is open there, and the entry otherwise.
5. `run_lines()` runs the entry line by line, joining lines while a comment or a string is open. Each line is guarded as in `f66`.
6. `bye` starts the Forth again and prints `bye: the Forth is started again`.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running : Return, entry complete
    Running --> ReadingLine : word reads a line
    Running --> WaitingKey : word waits for a key
    ReadingLine --> Running : line or Escape
    WaitingKey --> Running : key or Escape
    Running --> Idle : line ends or Escape
    Running --> Idle : bye#58; Forth started again
    Idle --> [*] : Quit
    Running --> [*] : Quit
```

The Forth runs in the task's only thread, so the hooks poll the Wimp while a word runs. `h_write()` updates the output at most every 5 cs, then calls `poll_once(0)` and `stop_if_asked()`. `h_key()` and `h_read_line()` poll every 100 ms until a key or a line arrives, or Escape or Quit. `h_ms()` sleeps while it still polls. Escape and Quit leave the running word with `siglongjmp()` code 2, and the shell prints `Escape`. The shell takes DataLoad (a file dropped on it) and Message_Quit. A file dropped on the entry area or on the program pane is opened in the pane for editing, whatever the entry holds. A file dropped anywhere else on the window, or on the icon bar icon, is run as `include <file>`. A drop is ignored while Forth code runs.

The program pane is the shell's editor, where a file is opened by `-edit FILE`, `edit FILE`, File's New, Open or Recent, a drop on the entry or the pane, or Ctrl-E (F8) after an error. `edit NAME` puts a word's source there with no file. Its text is a rope (`apps/forth/fedit.c`), with no limit but memory; the entry is limited to 65,536 characters. Open is a box of Declaritive's (`decl_create()`): a name given in it, or a file dropped on it, is opened. Recent is the last eight files, kept in `<Choices$Write>.Forth.Recent`. Examples lists the files of the Examples folder beside the program, read each time the menu opens, by leaf name in alphabetical order and at most 32: one chosen asks about the pane's text if it is not saved, starts the Forth again, and puts the example in the pane with no file. It is not run. Find (Ctrl-F, F3), Replace (F4) and Go to line (Ctrl-G) are prompts in the status line. Cut, Copy and Paste (Ctrl-X, Ctrl-C, Ctrl-V) go by the desktop's clipboard through Declaritive (`DECL_EV_PASTE`). Ctrl-S saves; Save as gives the text a file; New, Open, Recent, Close, Quit and the desktop's shutdown ask the desktop's question (`wimp_ask_unsaved()`) while the pane's text is not saved. Every event goes through `decl_dispatch()` first; a quit comes as `DECL_EV_QUIT`.

While the pane's text is not saved, the shell keeps a copy of it, a running word or not. After a fault the next start offers it back (`docs/UNSAVED.md`).

### 3.12 Lisp and Scheme

`!Lisp`'s window is `!Lem`'s front end, `apps/lem/lem.cpp`, started with `-lang lisp` over SBCL. [The editors](M23-editors.md) and `docs/LISP.md` describe it. The rest of this section is about `!Scheme`, but for the commands at its end.

`apps/sexp/sexp.cpp` is the front end of `!Scheme`, started with `-lang scheme`. The editor and the REPL belong to the Scheme-BOX engine, which runs as a separate process. The front end owns the windows.

1. It calls `decl_initialise()` with the name `Scheme`. When `Scheme$Dump` is set, it appends a record of events to that file.
2. It makes the main window, a closed save box and an Info window with `decl_create()`. The save box offers type &ED1 and the leaf `untitled/scm`.
3. `choices_load()` reads `Choices:Scheme.Choices`, which may hold `theme light` or `theme dark`.
4. `rosapps_open()` starts `<appdir>/Engine`, which it resolves to `Engine-<arch>` for this machine. The front end sends `theme X`, then `open PATH` for each file named on the command line. If the engine does not start, a Wimp error box says so and the window stays open without an engine.
5. The loop calls `wimp_poll()` or `wimp_poll_idle()` with the mask and idle time from the last `decl_dispatch()`, with poll word events always enabled. `engine_lines()` reads the engine's lines through `rosapps_poll()`. Wimp events become engine lines: `key VK MODS`, `char CODE`, `mouse OP X Y 0 MODS`, `menu OPCODE`, `open`, `saveas` and `theme`.
6. Quit calls `rosapps_close()` and `decl_closedown()`.

```mermaid
sequenceDiagram
    participant U as User
    participant F as sexp front end
    participant E as Scheme engine
    U->>F: key, mouse or menu
    F->>E: key, char, mouse or menu line
    E-->>F: decl line: make or change a window
    F->>F: decl_create or decl_set
    U->>F: click in the program's window
    F->>E: decl-event W KIND NAME ID VALUE NUMBER X Y
    E-->>F: status, title or saved
```

Lines to the engine are converted from Latin-1 to UTF-8. A line longer than 900 bytes is sent as `+ PIECE` lines, split so that no UTF-8 character is cut. Pasted text goes to the engine escaped, as `paste+ PIECE` lines and a last `paste. PIECE` line. The engine sends these lines:

- `decl\t...` and `ask\tN\tdecl\t...`, which make and drive the program's own windows. An `ask` is answered with `answer N TEXT`.
- `ask N gp`, which is answered `no game pane: not on ROSLIN yet`.
- `ask N swi`, which is answered `err,0,SWIs from the engine are not on ROSLIN yet`. `ask N both NAME` puts the question about a file that another program has changed too, and is answered with the button chosen. Any other `ask` is answered with empty text.
- `clip+ PIECE` and `clip. PIECE`, which put copied text on the RISC OS clipboard.
- `title`, `saveas`, `path`, `saved`, `saveerror`, `status` and `ended`.
- `unsaved N FRONT NAME`, which says how many buffers are not saved, whether the one in front is one, and the first one's name. A quit, a shutdown or a tab's close then asks the desktop's question.
- `work` and `workgone`, which name the buffers whose copies are kept.

The front end has the engine write a copy of each buffer that is not saved (`keepcopy`), while a program runs too, and offers them back after a fault (`recover`). If only the engine stops, the window offers them at once, and Open starts another engine (`docs/UNSAVED.md`).
Events in the program's own windows go back as `decl-event W KIND NAME ID VALUE NUMBER X Y`. `break` stops a running form.

The Run in choice runs the saved buffer. It opens a task window that runs `Engine-<arch> --load <path>`, named `SchemeRun`, or starts `<appdir>/../!GraphTask/!RunImage <path>` or the same in `!GamePane` with `os_start_task()`. The buffer must be saved first.

As plain commands, `Alias$Lisp` and `Alias$Scheme` run `Engine-<arch>` with `--load FILE` or `--eval FORM`. The build replaces `@ARCH@` in the `!Boot` files with `aarch64` or `x86_64`.

### 3.13 Smalltalk

`apps/sexp/smalltalk.cpp` is `!Smalltalk`'s front end over the MACVM-BOX engine. Its options are `-in wimp|graphtask|gamepane`, `-class C`, `-base` and `-edit F`. With no file it starts the IDE, whose icon bar menu holds Info, Workspace, Browser, Transcript, Your changes, World as shipped, Benchmarks, Restart and Quit. With a file it runs that program.

1. In run mode the task is named after the program: `.mst` and `.st` are removed, `!RunImage` gives the directory's name, and `,xxx` is removed.
2. The target is the `-in` value. Without one, it is the word after `Run in:` in the file's first 2000 characters. For `graphtask` or `gamepane` it hands the file to that pane with `run_in_pane()`, using `<Name>$Dir` if it is set and `../!Name` otherwise, and exits.
3. `start_engine()` calls `rosapps_open()` with `ROSAPPS_SLOTTED`, then sends `session S`, `layer DIR` (with `safe` when `-base` is given or Shift is held) and `start ide` or `start run FILE CLASS ARGS`.
4. The engine sends `ask`/`decl`, `clip`, `paste`, `say`, `saved`, `run WHERE PATH`, `quit`, `restart` and `ended` lines. In the IDE, `ended` restarts the engine, at most 3 times within 6000 cs of the first restart. The text of each Workspace and App editor that is not saved is copied (`keepcopy`), and offered back when the engine is up again or at the next start (`docs/UNSAVED.md`). In run mode, `ended` or `quit` ends the task.
5. Quit and the desktop's shutdown ask about Workspaces and App editors that are not saved. On exit it sends `quit`, closes the session and calls `st_layer_tidy()`.

The layer is the user's changes to the Smalltalk world. It is an SQLite database, `<Choices$Write>.Smalltalk.Changes,ffd`, laid over the world as shipped. World as shipped renames it to `Changes-old,ffd`, removes its `-journal` file and restarts the engine. `apps/sexp/stlayer.h` reads the database without SQLite and removes it when it holds no change: that is, when the tables `items` and `versions` both have root pages that are leaves with no cells. A layer in another format, with a schema larger than one page, with a `-journal` or `-wal` file, or open in another process (found by scanning `/proc/*/fd`) is left alone. The directory is removed if it is then empty.

`apps/sexp/stpane.c` is the Smalltalk runner inside a pane:

1. The application directory is `ROSLIN_SMALLTALK`, or the directory two levels above `/proc/self/exe`. The engine is `<app>/.engine/Engine-<arch>`.
2. The layer is `$ROSLIN_HOME/Choices/Smalltalk`, or `$HOME/.roslin/Choices/Smalltalk`. The pane kind comes from `ROSLIN_TARGET`, or is `none`.
3. It forks. The child sets `PR_SET_PDEATHSIG` to `SIGKILL` and runs the engine with `--dev`, with its standard input and output on pipes.
4. It sends `session 0`, `layer` (with `safe` for `-base`), `pane WHERE` unless the kind is `none`, and `start run FILE CLASS ARGS`, at most 36 fields.
5. It polls the engine's output and its own standard input. Each input byte goes to the engine as `key CODE`. An engine line `gp NAME ...` is drawn on the canvas in `!GamePane`. In `!GraphTask` it is written out as `ESC _ GPNAME ... ESC \`, and a Begin left open is presented at the end. `out TEXT` and `say` lines are printed. An `ask` is answered with `answer N error a program in a pane has no windows`. `quit` or `ended` ends the run. The front end's lines (`hello`, `decl`, `clip`, `paste`, `saved` and `restart`) are ignored, and any other line is printed as it came.
6. At the end it waits up to 1 s, in 100 steps of 10 ms, for the engine to exit, then sends `SIGKILL` and calls `st_layer_tidy()`. If the engine ended without `quit`, it prints `Smalltalk's engine stopped` and exits 1. `SIGTERM`, `SIGINT` and `SIGHUP` kill the engine, tidy the layer and exit with 128 plus the signal number.

### 3.14 The builds

The languages' sources are BOX's, pinned and unchanged. The scripts build them for each target.

- `tools/build-newlua.sh` builds NewLua for one processor, from `src/newlua` with cargo and LLVM 22's static libraries: the compiler `newlua`, which `!LuaJIT` carries, the runtimes that a program links, the `riscos` library and Tk's C half built against NewLua's C API, and its headers.
- `tools/build-luajit.sh` builds LuaJIT, which is needed for the `jit.*` modules, for `!DataExplorer`'s scripts, for the Mac host's `luajit`, for the choice `LUA_PROG=roslin-luajit`, and for the suite `newlua-corpus` to compare with. It fetches LuaJIT c6ffc14 with BOX's `deps/get-luajit.sh`, copies it to a work directory and runs `make libluajit.a BUILDMODE=static` with `-DLUAJIT_NO_UNWIND`. The trace compiler is on for every target, `x86_64` and an Intel Mac host included. It also makes the target's `jit/vmdef.lua` and copies LuaJIT's `jit.*` modules to `OUT/jit`, and it cleans the work directory when the flags differ from its last build's, as LuaJIT's make does not see a change of flags. For Linux targets it uses wrappers for `zig cc` and `zig ar` and a strip that does nothing. It copies `lua.h`, `luaconf.h`, `lauxlib.h`, `lualib.h` and `luajit.h`.
- `tools/build-tcl.sh` needs zig 0.15. It runs Tcl 9.1's `configure` with a fake `uname` that reports Linux 6.12.0, and a compiler wrapper that adds a different `-DCONFTEST_NONCE` to each compile of `conftest.c`, because zig's cache keys a file on its path, size and time. It passes `--disable-shared --disable-load --disable-zipfs` and `ac_cv_header_sys_epoll_h=no`. It checks that `tclsh` is statically linked, installs the library, `tzdata` and `msgs`, and strips the result to `out/<t>/tcl/bin/tclsh9.1`.
- `roslin-tclsh` links `tclmain`, `riscos`, `tclnotify`, `decltcl` and `roshost` with `libtcl9.1.a`, `libtclstub.a` and libriscos. `tools/tcl-stage.py` copies BOX's `rosapps1.0` and `workflow1.0` packages into `!Tcl`, and asserts each path it replaces.
- `!Python3` is made from the pinned cross builds of BOX's `cpython-box` (its `deps/build-cpython.sh`, zig 0.15). `apps/tk/tk.mk` links their objects again: the interpreter as the shared library `libpython3.14.so`, which exports Python's C interface alone, and `bin/python3` over it, with `_tkinter` and `_declaritive` linked in. `bin/python3` is a dynamic program whose loader is musl's, `/roslin/lib/ld-musl-<cpu>.so.1`, so that compiled extension modules and `ctypes` load. `tools/build-pydyn.sh` builds `libffi`, `libz.so.1` and the libraries of `sqlite3`, `bz2`, `lzma`, `compression.zstd` and `curses` for it. `apps/taskwindow/taskwindow.mk` strips the programs, copies the standard library to `lib/python3.14`, puts `_ctypes` and those libraries' modules in its `lib-dynload`, CPython's headers in `include/python3.14`, `pytool` in `lib/tools` under each name it has, and `pip` in its `site-packages`, and adds the modules of `apps/python3`. What `pip` installs goes in Home, never in `!Python3`. `apps/python3/pytool.c` is a static program that runs the interpreter, `pip` or the SDK's `clang` by the name it was started with. The clang names use `cc.cfg` and `c++.cfg`, which make shared objects and dynamic programs, and `sysconfig` names them, so `pip` builds packages from C and C++ source when the SDK is installed.
- `tools/langlibs.sh` reads `tools/langlibs.pin`. Each pinned commit is on its repository's `roslin-64` branch, which carries the 64-bit SWI hook. For each line it makes a copy of the source in `out/langsrc/<repo>`. In the one tree that is a copy of the source's folder. Where each source is a repository it is a detached git worktree, and one with local changes is refused. It runs the repository's `box/build.sh` with the output directory and `LLVM_PREFIX` set (and `M2_ROSLIN=1` for Modula-2), writes a `.commit` file, and skips a library whose pin and, in the one tree, whose files have not changed. The `x86_64` stamp is ordered after the `aarch64` stamp, because both use the same copy. F66's library, `libf66.a`, is not built by this script: `apps/langs/langs.mk` builds it from `src/F66` with that folder's `build.sh`, as it builds Dylan's from `src/NewOpenDylan`. Every symbol in it but those of `f66.h` is local. Forth is one language on both CPUs. Its Forth runs in one block of 32 MB below 2 GB that holds its code, its data space and its stacks, and `allocate` gives blocks of a second area below 2 GB, 256 MB of it, so that every address and execution token a Forth program holds fits a 32-bit register or a field of a Wimp block. `f66` and `forthshell` are ordinary 64-bit programs otherwise: they are not linked with `lowmem.c`.
- `apps/langs/langs.mk`, `apps/forth/forth.mk`, `apps/sexp/sexp.mk` and `apps/taskwindow/taskwindow.mk` hold the Make rules that put each program into its application. `tools/smalltalk-stage.py` adds ROSLIN's parts to a copy of BOX's `!Smalltalk`, with asserted edits. `tools/patch-string.py` changes the Scheme engine's banner from ` on the BOX — ready.` to ` on ROSLIN — ready.`.

The [build specification](../key/K20-build-test.md) describes the Makefile helpers these rules use.

## 4. Requirements

- **M08-R01** Each language program shall be a static musl Linux program built for both `aarch64` and `x86_64`, but for `!Python3`'s, which shall be dynamically linked over musl, so that it loads compiled extension modules.
- **M08-R02** The build shall compile each language's BOX source without editing it, and every staging script shall assert that each replacement it makes took place exactly once.
- **M08-R03** Each language application's `!Boot` file shall set `<App>$Dir`, and shall set the run action of each source file type that the application runs.
- **M08-R04** `luajit` shall accept a script by its RISC OS name or its Linux name, and shall try the suffixes `,18c`, `,fff` and `,feb` when no file has the name given.
- **M08-R05** `luajit` shall print a script's error on `stderr` as `LuaJIT: <message>` and exit with status 1.
- **M08-R29** `luajit` shall take LuaJIT's options `-e`, `-l`, `-j`, `-O`, `-b`, `-i`, `-v`, `-E`, `--` and `-` as LuaJIT's own `luajit` does, except that `-jv`, `-jdump` and `-bl`, which report traces and bytecode, shall fail with an error and status 1 when the program is built on NewLua. It shall also take `-p`, which loads the script without running it and prints a syntax error with its file and line on `stdout`, with status 1.
- **M08-R30** `luajit` on both `aarch64` and `x86_64` shall have its compiler on at the start: `jit.status()` shall be `true`, and a busy function or loop shall be compiled to machine code on both.
- **M08-R06** `riscos.sys` shall return a register whose kind is pointer as a whole 64-bit value, and any other register sign-extended from 32 bits.
- **M08-R07** `tclsh` shall set `TCL_LIBRARY` to its application's `lib/tcl9.1` only when the user has not set `TCL_LIBRARY`.
- **M08-R08** At the Tcl prompt, a word spelt exactly as a Tcl command shall run that Tcl command, and any other word that names a `*` command, alias or runnable file shall run as a `*` command.
- **M08-R09** `riscos::star` shall return the command's output as a value with CR bytes removed, and shall leave no scratch file behind.
- **M08-R10** Escape at the Tcl prompt shall end the running command with `errorCode {RISCOS 0x11 Escape}` and shall leave the shell running.
- **M08-R11** Tcl's notifier shall be the only wait in the `tclsh` process, and while a package takes Wimp events it shall wait inside Wimp_Poll on the main thread.
- **M08-R12** The Wimp poll filters that `tclsh` registers shall only queue Tcl events and alert the notifier, and shall run no Tcl script.
- **M08-R13** A Declaritive task made from Tcl shall end when no window is shown and no window is on the icon bar after a kept window closes.
- **M08-R14** `*Tcl` and `*Workflow` shall turn a script's non-zero return code into a RISC OS error, so that an Obey file that runs the script stops.
- **M08-R15** The `wimp` package and `riscos::ctl` shall fail with `errorCode {WIMP nocontrol}` when wimpd was not started with `--control`.
- **M08-R16** ROSApps_Enumerate shall number a document in another shell 0x1000 plus a stable index, and a call on a document that has gone shall fail with error 0x1E6.
- **M08-R17** A fault inside a FasterBASIC, BCPL or Modula-2 program shall be caught on an alternate stack, reported with its signal, address and program counter, and shall end the program with exit status 1.
- **M08-R18** A bundle shall be unpacked into a fresh directory under `/tmp` that is removed when the program exits, and an entry name containing `..` or starting with `/` shall be refused.
- **M08-R19** A bundle's run target shall apply only when `ROSLIN_TARGET` is not already set.
- **M08-R20** `runner_of()` shall use `ROSLIN_RUNNER_<TYPE>` when that variable is set, and shall otherwise use the program from the runner table in the sibling application directory.
- **M08-R21** The Python, Tcl and Scheme game pane libraries, and Lisp's `gp-open`, shall raise an error when the program is not in a game pane, and the Python and Tcl libraries shall write VDU codes when it is `graphtask`.
- **M08-R22** `forthshell` shall keep the desktop running while Forth code runs, and Escape or Quit shall stop the running word without ending the task.
- **M08-R23** The Scheme front end shall split a line to the engine longer than 900 bytes into `+ PIECE` lines without cutting a UTF-8 character.
- **M08-R24** The Smalltalk IDE shall restart an engine that ends at most 3 times within 6000 cs of the first restart.
- **M08-R25** `st_layer_tidy()` shall remove the Smalltalk layer only when it holds no change, has no journal file and is open in no other process.
- **M08-R26** `stpane`'s engine shall be killed when `stpane` dies, through `PR_SET_PDEATHSIG`.
- **M08-R27** When a BBC BASIC program (&FFB or &FD1) is given to `!GamePane` or `!GraphTask`, the runner shall run it with `!BASIC`'s engine alone (`!BASIC.Engine-<cpu> -run`), found beside the application.
- **M08-R28** `!GamePane` shall hold BOX's BBC BASIC game pane library, tokenised and otherwise unchanged, as `Lib.GamePane`, so that `LIBRARY "<GamePane$Dir>.Lib.GamePane"` loads it.

## 5. Interfaces

### 5.1 Provided

#### Commands and file types

| Command | What it does |
|---|---|
| `*LuaJIT [options] [script [args]]` | Runs `<LuaJIT$Dir>.luajit`. With no script it gives the REPL. The options are LuaJIT's, and `-p` (section 3.1). |
| `*LuaJIT -build script [-o program]` | Compiles the script into a program with `<LuaJIT$Dir>.newlua` and the SDK. |
| `*Tclsh [script [args]]` | Runs `tclsh` directly. |
| `*Tcl [script [args]]` | `cmd_tcl()` in `libriscos/commands.cpp`: runs `Run <Tcl$Dir>.bin.tclsh ...` and checks `Sys$ReturnCode`. |
| `*Workflow run\|test\|record\|describe <file> ...` | Runs `tclsh` with BOX's `workflow1.0/main.tcl`. At least two words are needed. |
| `*Python3 [args]` | Runs `<Python3$Dir>.bin.python3`. |
| `*Forth [-i] <file>` or `*Forth -e "forth"` | Runs `bin/f66`. A bad option gives a syntax message and exit 2. |
| `*F66 ...` | The same command, by the Forth's inside name. The `!Boot` also sets `F66$Dir`. |
| `*LispApp <directory> [args]` | Runs the Lisp application in the directory (`docs/LISP-APPS.md`). |
| `*FasterBASIC`, `*BCPL`, `*Modula2 [-c] [-t] [-d] [-O0..3] <file> [args]` | Compiles and runs a program. `-d` is for BCPL and Modula-2 only. |
| `*Lisp`, `*Scheme` | Runs the engine with `--load FILE` or `--eval FORM`. |
| `*Smalltalk [-in wimp\|graphtask\|gamepane] [-class C] [-base] [-edit F] [FILE args]` | Runs `<Smalltalk$Dir>.!RunImage`: the IDE, or a program. |

A double-click on a source file runs it through `Alias$@RunType_XXX`. For Python, Tcl, Forth, FasterBASIC, BCPL and Modula-2 it opens a task window named after the language. For Lua it runs `luajit` with the file directly, without a task window of its own. FasterBASIC, BCPL and Modula-2 sources also have an edit action that opens the IDE.

#### Lua and other game pane libraries

- `require "riscos"`: `riscos.sys(name|number, ...)`, which takes up to 8 arguments and returns 8 registers, or `nil` and an error; `riscos.dim`; `riscos.dir`; `riscos.filetype`; `riscos.version`; and memory access with `riscos["!"]` (words), `riscos["?"]` (bytes) and `riscos["$"]` (strings).
- `require "gamepane"`: `gp.attach`, the pane methods `begin`, `finish`, `present`, `wait`, `scene`, `clear`, `plot`, `rect`, `line`, `colour`, `line_colour`, `text`, `key`, `getkey` and `pointer`, and `gp.tune`, `gp.music`, `gp.no_music`, `gp.effect` and `gp.rgb`. Colours pack as &BBGGRR.

- `import gamepane` (Python): `gamepane.attach(window=0)` returns a pane object with the methods `begin`, `finish`, `present`, `wait`, `scene`, `clear`, `plot`, `rect`, `line`, `colour`, `line_colour`, `text`, `key`, `getkey` and `pointer`. `gamepane.rgb(r, g, b)` packs a colour as &BBGGRR. `attach()` raises `RuntimeError` when `ROSLIN_TARGET` is neither `gamepane` nor `graphtask`.
- `gamepane.ss`, from `apps/sexp/lib/`, gives Scheme the functions `gp-open`, `gp-close`, `gp-present`, `gp-wait`, `gp-clear`, `gp-pixel`, `gp-rect`, `gp-line`, `gp-colour`, `gp-line-colour`, `gp-scene` and `gp-text`, over the GP escape stream; the build copies it to `Scheme/lib/gamepane.ss` in `!Scheme`. Lisp's library is `apps/lisp/lisp/gamepane.lisp`, for SBCL, which the engine has already (`docs/LISP.md`). Its package `gamepane` has `attach`, `begin`, `present`, `wait`, `clear`, `plot`, `rect`, `line`, `colour`, `text`, the tile calls and the keys and pointer, and it has the `gp-` names above but for `gp-scene`.

#### Tcl packages

| Package | Commands |
|---|---|
| `riscos` 1.0 | `swi`, `swinumber`, `swiname`, `star`, `oscli`, `shell`, `var`, `file`, `block`, `read`, `modules`, `tasks`, `path`, `name`, `gstrans`, `commands`, `iscommand`, `putenv`, `ctl` |
| `roshell` 1.0 | `::unknown`, `::exec`, `star`, `*`, `which`, `roshell::clashes`, `roshell::home`, `apps`, `prompt`, `main`, `Read`, `Obey`, `Step`, `WaitLine`, the `eventloop` array; `roshell::readline` and `roshell::escape` when interactive |
| `wimp` 1.0 | `windows`, `find`, `state`, `click`, `point`, `drag`, `key`, `type`, `menu`, `choose`, `close`, `front`, `picture`, `settle` |
| `declaritive` 1.1 | `task`, `window`, `load`, `json`, `validate`, `bind`, `open`, `front`, `close`, `delete`, `get`, `number`, `set`, `saved`, `update`, `patch`, `box`, `report`, `windows`, `nodes`, `press`, `wait`, `run`, `quit`, `event`, `swi` |
| `gamepane` 1.1 | `attach`, `begin`, `finish`, `present`, `wait`, `scene`, `clear`, `plot`, `rect`, `line`, `colour`, `linecolour`, `text`, `key`, `getkey`, `pointer` and `rgb`, drawing over the GP escape stream or VDU codes. Each call after `attach` takes the pane as its first argument. Version 1.1 is chosen over BOX's 1.0 where both are present. |
| `rosapps` 1.0, `workflow` 1.0 | BOX's packages, staged unchanged apart from asserted paths |

The main `riscos` commands behave as follows:

- `riscos::swi NAME|NUMBER ?ARG...?` takes at most 10 arguments. Each argument is an integer, a block name from `riscos::block new`, or a string passed as a pointer to a NUL-terminated copy. It clears the [X bit](../glossary.md#x) from the number, turns a SWI error into a Tcl error with `errorCode {RISCOS 0xNN text}`, and otherwise returns R0 to R9. A register of kind `'i'` is returned as an unsigned 32-bit value and any other register whole.
- `riscos::swiname` uses OS_SWINumberToString with a 128-byte buffer.
- `riscos::var get|set|unset|exists|names` takes `-string`, `-number`, `-expand` and `-macro`. A macro is stored with a leading byte of 1.
- `riscos::file info|type|settype|list` reports a file's kind, type, load and exec addresses and attributes. `list` hides dot files, applies RISC OS wildcards (`*` and `#`, ignoring case) and sorts ignoring case.
- `riscos::block new|free|address|size|get|set` keeps blocks named `blockN`, from 0 to 64 MB.
- `riscos::read ADDR word|byte|string|bytes ?LEN?` checks with `msync()` that every page is mapped before it reads. A string stops at a control character, and is at most 64 KB by default.
- `riscos::tasks` returns a dict for each task, with `handle`, `name` and `memory`.
- `riscos::ctl windows|menus|pointer X Y BUTTONS|key CODE|modifiers MODS|scroll DX DY|shot FILE|window HANDLE front|close` drives wimpd through `riscos_ctl.h`.

`riscos::file info` makes the load and exec addresses from the type and the date, as RISC OS has them. The date in centiseconds is `(mtime + 2208988800) * 100`. The load address is `0xFFF00000 | type << 8` with the date's top byte. The exec address is the date's low 32 bits. A directory has type FFD.

#### The ROSApps SWIs in tclsh

| Number | Name | Acts on |
|---|---|---|
| &C0200 | ROSApps_Open | This process's engine sessions |
| &C0202 | ROSApps_Send | This process's engine sessions |
| &C0203 | ROSApps_Poll | This process's engine sessions |
| &C0204 | ROSApps_Close | This process's engine sessions |
| &C0205 | ROSApps_Info | This process's engine sessions |
| &C0206 | ROSApps_LinuxPath | This process's engine sessions |
| &C0207 | ROSApps_Enumerate | Documents in other shells |
| &C0208 | ROSApps_Command | Documents in other shells |
| &C0209 | ROSApps_Tap | Documents in other shells |
| &C020A | ROSApps_Record | Documents in other shells |
| &C020B | ROSApps_Last | Either |

&C0201 is not registered.

#### The host hook API for compiled languages

`apps/langs/langhost.h` provides `lh_write()`, `lh_read_line()`, `lh_key()`, `lh_key_ready()`, `lh_find()`, `lh_file_load()`, `lh_file_kind()`, `lh_program_name()`, `lh_swi64()`, `lh_swi_number()`, `lh_mem_ok()`, `lh_layout_beside()`, `lh_key_bit()`, `lh_app_dir()`, `lh_target()`, `lh_set_target()`, `lh_gfx()`, `lh_gamepane_gfx()`, `lh_bundle()`, `lh_bundle_lib()` and `lh_fault_pc()`. The graphics operation numbers `LH_GFX_*` equal FasterBASIC's `FBC_GFX_*`, which a `_Static_assert` checks. `lh_swi64()` takes ten 64-bit registers. `lh_mem_ok()` uses `mincore()` to check an address before the language touches it.

#### Other interfaces

- The bundle formats, in `apps/langs/bundle.h` (see [section 3.9](#39-bundles)).
- The runner table, `runner_of()`, `runner_args()`, `runner_flag()`, `runner_calls()`, `runner_type_of()` and `runner_comma_type()`, in `apps/langs/runner.h`, used by `!GamePane` and `!GraphTask`.
- `forthshell [-edit <file> | <file>]`, a Wimp task on Declaritive: the file opened in the program pane with `-edit`, else included.
- `stpane [-base] [-class NAME] FILE [ARG...]`, the Smalltalk pane runner.

### 5.2 Used

| From | What |
|---|---|
| [The OS layer](../key/K04-libriscos-os.md) | `os_read_var()`, `os_set_var()`, `os_enum_vars()`, `os_gstrans()`, `os_cli()`, `os_cli_at()`, `os_return_code()`, `os_set_program_runner()`, `os_start_task()`; the name and type calls such as `ro_host_path()`, `ro_file_path()`, `ro_file_type()` and `ro_run_path_find()`; the line editor in `riscos_lineedit.h`; the `*` command table and `cmd_tcl()` |
| [The SWI layer](../key/K05-swi-layer.md) | `swix_regs()`, `swix_number()`, `swix_register()`, `swix_name()`, the `'p'` and `'i'` register kinds, the X bit |
| [The Wimp client](../key/K03-libriscos-wimp.md) | `wimp_initialise()`, `wimp_poll()`, `wimp_poll_idle()`, `wimp_poll_word()`, the poll filters, `wimp_is_task()`, window, menu, icon and font calls, `wimp_report_error()`, the mirror's modifier state, `taskmanager_enumerate_tasks()`, `riscos_ctl.h` |
| [wimpd](../key/K01-wimpd.md) | System variables such as `LuaJIT$Dir`; the control connection when started with `--control` |
| [Declaritive](../key/K13-declaritive.md) | `decl_initialise()`, `decl_create()`, `decl_dispatch()`, `decl_set()`, `decl_get()`, `decl_patch()`, `decl_update()`, `decl_press()`, `decl_validate()`, `decl_closedown()`; `ds_adopt()` and `ds_poll_wants()` |
| [ROSAPPS](../key/K14-rosapps.md) | The engine link in `riscos_rosapps.h`, `ROSAPPS_SLOTTED`; `automate_dir()` and the shells' automation line protocol in `riscos_automate.h` |
| [TaskWindow](M05-taskwindow-throwback.md) | `*TaskWindow` with `-name` and `-quit`, which hosts every REPL and plain run |
| [The game pane](M07-gamepane.md) | The GamePane SWIs &C0280 to &C0296, the `gp_canvas` shared memory, the GP escape stream, `ROSLIN_TARGET` and `ROSLIN_GAMEPANE` |
| [GraphTask](M06-graphtask.md) | The VDU engine, which runs dropped sources through `runner.h` |
| [The development tools](M09-dev-tools.md) | The IDE, `apps/ide`, which writes bundles |
| [Build and test](../key/K20-build-test.md) | The Makefile helpers, `tools/appicons.py`, `tools/mklangsprites.py`, `tools/patch-string.py`, the test harness |
| BOX | LuaJIT, Tcl, CPython, zfb2026, MacBCPL, MacModula2, Scheme-BOX and MACVM-BOX sources and builds; BOX's `riscos.c` and `riscos_sys.h` for Lua; the LLVM 22 libraries of the cache NewCL-BOX's build made (for BCPL, Modula-2 and FasterBASIC) |
| Linux | `/proc/self/exe`, `/proc/<pid>/fd`, `fork()`, `exec()`, `waitpid()`, `poll()`, `pipe2()`, `mmap()`, `mincore()`, `msync()`, termios, signals and `sigaltstack()`, `prctl(PR_SET_PDEATHSIG)`, `AF_UNIX` sockets, `mkstemp()` and `mkdtemp()` |
| Toolchain | zig 0.15 (`zig cc` and `zig c++` with `-target <t>-linux-musl`), `llvm-strip` |

## 6. Configuration and files

### 6.1 Application layout

| Application | Contents |
|---|---|
| `!LuaJIT` | `luajit`, `newlua`, and in `lib`: `declaritive.lua`, `gamepane.lua`, `gamepad.lua`, `scene3d.lua`, `gamekit.lua`, `tk.lua` and `jit` |
| `!Python3` | `bin/python3`, `lib/libpython3.14.so`, `lib/libz.so.1`, `lib/libncursesw.so.6`, `lib/tools`, `include/python3.14`, `pip.conf`, `lib/python3.14` with `lib-dynload`, `pip` and ROSLIN's modules |
| `!Tcl` | `bin/tclsh`, `lib/tcl9.1` with `init.tcl` and the packages `gamepane1.1`, `gamepad1.0`, `scene3d1.0`, `roshell1.0`, `wimp1.0`, `declaritive1.1`, `rosapps1.0` and `workflow1.0` |
| `!Forth`, `!FasterBASIC`, `!BCPL`, `!Modula2` | A copy of BOX's application directory with ROSLIN's `!Boot` and `!Run`, and `bin/<prog>`; `bin/ide` in `!FasterBASIC`, `!BCPL` and `!Modula2`; BCPL's `.bcl` files in `lib/`, Modula-2's `.def` files in `lib/boxdef/` and `.mod` files in `lib/boxmod/`; `!Forth` also has `bin/forthshell` |
| `!Lisp` | `!RunImage` (Lem's front end, `-lang lisp`), `Engine-<arch>` (the one launcher), `lem.core`, `lib/sbcl/` (SBCL with its own core), ROSLIN's Lisp entry and its two shared objects, `lisp-face/init.lisp`, `micros/`, `!Sprites` and the toolbar's pictures (`apps/lisp/lisp.mk`) |
| `!Scheme` | `!RunImage`, `Engine-<arch>`, BOX's `!Sprites`, and the Scheme-BOX tree as `Scheme`, with ROSLIN's `lib/gamepane.ss`, the MacScheme `json`, `csv`, `cli` and `user-app-cursor` libraries and DejaVu fonts in `Scheme/fonts` |
| `!Smalltalk` | A copy of MACVM-BOX's build without `!RunImage,ff8`, with ROSLIN's `!Run`, `!Boot` and `Types` sprite, `!RunImage`, `bin/stpane` and `.engine/Engine-<arch>` |

### 6.2 Environment and system variables

| Name | Set by | Meaning |
|---|---|---|
| `<App>$Dir` | Each `!Boot` | The application's directory: `LuaJIT$Dir`, `Python3$Dir`, `Tcl$Dir`, `Forth$Dir`, `BCPL$Dir`, `Modula2$Dir`, `FasterBASIC$Dir`, `Lisp$Dir`, `Scheme$Dir`, `Smalltalk$Dir` |
| `TCL_LIBRARY` | `tclsh`, unless the user set it | Tcl's library directory |
| `TCLLIBPATH` | `runner_of()` for Tcl | The application's package directories |
| `ROSLIN_TARGET` | `!GamePane`, `!GraphTask`, a bundle | The run target |
| `ROSLIN_GAMEPANE` | `!GamePane` | The canvas file |
| `ROSLIN_RUNNER_<TYPE>` | The user or a test | The program that runs files of that type |
| `ROSLIN_SMALLTALK`, `ROSLIN_HOME` | The user or a test | `stpane`'s application and layer root |
| `ROSLIN_RES` | The session | `roshell::apps` gives `$ROSLIN_RES/../Apps` |
| `TMPDIR` | Linux | Where `riscos::star` makes its scratch file |
| `Choices$Write` | The session | Tcl's home, the Scheme choices, the Smalltalk layer |
| `Sys$ReturnCode`, `Sys$RCLimit` | The OS layer | The status of a script or program |
| `Forth$Dump`, `Scheme$Dump`, `Smalltalk$Dump` | Tests | Files where the front ends record their state |

In Tcl, setting `tcl_prompt1` or `tcl_prompt2` turns off the line editor.

### 6.3 Files read and written

- Tcl's start-up file: `<home>/Startup,a6d`, `<home>/Startup` or `<home>/.tclshrc`.
- `Choices:Scheme.Choices`, which holds `theme light` or `theme dark`.
- The Smalltalk layer, `<Choices$Write>.Smalltalk.Changes,ffd`.
- `tools/langlibs.pin`, which pins `fasterbasic`, `modula2` and `bcpl` each to one commit of zfb2026, MacModula2 and MacBCPL.

## 7. Errors and limits

### 7.1 Errors

Tcl's `riscos` commands raise Tcl errors whose `errorCode` is `{RISCOS 0xNN text}`.

| Error | Number and text |
|---|---|
| A command's text ends in `not found` | 0xD6 |
| Any other command failure | 0xFE, or `Bad command` when the text is empty |
| A system variable that is not set | 0x124, `System variable '<name>' not found` |
| `var set` or `var names` fails | 0x1E6 |
| A file that is not there | 0xD6 `Not found`, with the message `"<name>" is not there` |
| `file settype` with a bad type | 0xFE `Bad file type` |
| An unknown SWI name | `errorCode {RISCOS SWI name}`, `no SWI is named "<name>"` |
| Escape | 0x11 `Escape` |
| A ROSApps SWI fails | 0x1E6 `ROSApps_<Op>: ...` |

The `declaritive` package uses the error codes `{DECLARITIVE notask}`, `{DECLARITIVE spec ...}` and `{DECLARITIVE timeout ...}`. The `wimp` package uses `{WIMP nowindow}`, `{WIMP nomenu}`, `{WIMP nomenuitem}`, `{WIMP unsupported}`, `{WIMP nocontrol}`, `{WIMP nodesktop}` and `{WIMP failed ...}`.

`*Tcl` fails with `Tcl: the script failed` when the return code is 1, and `Tcl: the script ended with status N` otherwise. `*Workflow` gives `Workflow: the workflow failed` or `ended with status N`. When `Tcl$Dir` is not set, both fail with `Tcl is not there: the Filer has not seen !Tcl (Tcl$Dir is not set)`.

Other errors are reported as follows:

- Lua: a REPL error is printed and the prompt continues. `gamepane.lua` raises `GamePane_<Name>: message` at the line that called the pane's method.
- A compiled language: a fault outside the language's code is raised again with the default handler.
- Game panes: if `lh_gamepane.c` cannot attach the canvas, it prints `GamePane: this program is not in a game pane: drag it onto !GamePane` once and draws nothing. If the pane goes while the program runs, it prints `The game pane has gone` on `stderr` and exits 1. The Python, Tcl and Scheme libraries, and Lisp's `gp-open`, raise an error whose message contains `this program is not in a game pane`.
- The Lisp, Scheme and Smalltalk front ends report an engine that fails to start in a Wimp error box.
- The build scripts stop with a message for the wrong zig version, a failed `configure` or `make` (with its log), a `tclsh` that is not static, a missing `init.tcl`, a `langlibs` worktree with local changes, and a staging replacement that was not found exactly once.

### 7.2 Limits

| Item | Limit |
|---|---|
| Lua REPL buffer | 65536 bytes; it is emptied on overflow |
| Lua line, script path | 4096 bytes, 1024 bytes |
| `riscos.sys` (Lua) | 8 arguments, 8 results, 255 bytes in a string argument |
| `riscos::swi` (Tcl) | 10 arguments |
| `riscos::block` size, `riscos::read` length | 64 MB |
| `riscos::read` string default | 64 KB |
| `roshell::readline` buffer | 8192 bytes; bytes that are not UTF-8 are read as Latin-1 |
| Words split from a command line | 128 words in 4096 bytes |
| Notifier descriptors on the stack | 32 |
| Notifier wait with a write or exception handler | 20 ms |
| ROSApps socket send and reply | 2000 ms, in 50 ms steps |
| ROSApps_Send line | 65536 bytes |
| `wimp` package pace, `find` time-out, menu wait | 40 ms, 5000 ms in 100 ms steps, 3000 ms in 50 ms steps |
| `declaritive::wait` time-out | 5000 ms, in 50 ms steps |
| forthshell output | 1000 lines of 400 characters |
| forthshell entry, history, words kept | 65,536 characters, 64 lines, 16384 bytes |
| forthshell program pane, recent files, examples listed | no limit of its own; 8 files; 32, each name at most 11 characters in the menu |
| forthshell key ring, stack shown | 32 keys, 16 items |
| forthshell window | 104 columns by 30 lines, within the screen less 160 x 200 |
| Game pane canvas | 320 x 240 by default, 640 x 480 at most, 64-key ring |
| Stream library frame | 1/60 s (16667 µs) |
| Bundle source and library | Under 1 GiB together; leaf 64 bytes; at most 65 arguments |
| Signal alternate stack | 64 KB |
| Scheme engine line | 900 bytes before it is split |
| Smalltalk restarts | 3 within 6000 cs |
| Smalltalk `Run in:` search | The first 2000 characters |
| `stpane` | 64 KB line buffers, 36 start fields, 1 s exit wait |

## 8. Verification

The tests are suites in `tests/suites.tab`, run by the runners that [build and test](../key/K20-build-test.md) describes. They drive the desktop through wimpd's control connection. Each test that needs Linux prints `SKIP` on the Mac.

| Suite | What it shows |
|---|---|
| `rosapps-lua`, `ports-lua` | The Lua game pane module drawn by VDU codes in `!GraphTask` and on `!GamePane`'s canvas, counted by pixels |
| `ports-luaprompt` | The Lua REPL: an expression's value, a continuation prompt, a loop's output, an error, and `os.exit()` closing the window |
| `ports-luajit` | M08-R29, and of M08-R30 only that the compiler is on: `jit.status()` is `true` on the box's CPU, `false` after `-joff` and `true` again after `-jon`. Each option; `-jv`, `-jdump` and `-bl` failing with status 1; `-O` with a good and a bad flag; `*LuaJIT -joff` and `-p` in task windows. It does not show that a busy loop is compiled. With LuaJIT in place of NewLua it asks for the traces as well |
| `newlua-corpus` | Lua scripts built by `!LuaJIT`'s `newlua` in the box, each printing what LuaJIT prints for the same script |
| `ports-python` | A Python one-line program, the `>>> ` prompt, `exit()`, a game pane script in both panes, and `tests/pybuild.py library` |
| `ports-pybuild` | Packages built from C and C++ source, and every example of the Python book's chapter on pip |
| `ports-tcl` | A Tcl script's answer, the `% ` prompt, `exit`, and the `gamepane` package in both panes |
| `tcl-shell` | `*` commands as words, output as a value, errors, clashes, RISC OS names, system variables, SWIs, the `wimp` package, and the prompt's line editor, recall, Escape and Quit |
| `tcl-workflow` | `*Workflow run` and `test`, documents reached through the shells' sockets, and the `wimp` package refused without `--control` |
| `tcl-decl` | A script's window clicked, its menu, typing, closing and the task ending; windows answering while a line is edited; Message_Quit; `!Jotter`'s save by dragging |
| `ports-f66`, `ports-forth` | A Forth file's answer, the `*Forth` prompt, and `forthshell`'s definitions, stack line, two-line definition, words kept and dropped file; the program pane: a file opened with `-edit`, its keys, a click, a drag and the wheel; File's New, Open (the Open box) and Recent; Run's Reset and run; find (Ctrl-F, F3), replace (F4) and go to line (Ctrl-G) as prompts in the status line, the selection with Shift and the arrows, Cut, Copy and Paste by the desktop's clipboard, Select all, and Edit's menu; File's Examples: the sixteen listed by leaf name, one chosen starts the Forth again and is opened in the pane, not run |
| `ports-bcpl`, `ports-modula2`, `ports-fasterbasic`, `fasterbasic-gfx` | Program output, typed input, a Declaritive window from a program, the run targets in both panes, and bundles |
| `lisp-lem`, `ports-scheme` | The IDE drawn (Lisp's on Lem, the user's Lisp a second SBCL), a REPL form that makes a window whose button the language handles, edits, and a save read back |
| `ports-smalltalk`, `ports-smalltalk-world`, `ports-smalltalk-mst` | The IDE's windows; a program run by type, by `-in`, by drop and from a Workspace; a filed-in class kept in the layer; World as shipped |

## 9. Known limitations

- Python's game pane module makes no SWIs. It writes only the GP escape stream or VDU codes, reads only character keys (no arrow keys), and its `pointer()` always returns -1, -1, 0.
- The Python, Tcl and Scheme game pane libraries have no sprites, tiles, scenes or sound. Their scene call and their line colour call (`line_colour` in Python, `linecolour` in Tcl, `gp-line-colour` in Scheme) do nothing. The Lisp library has tiles and line colours, and no sprites, scenes or sound.
- A game pane inside the Scheme IDE's own surface is not supported.
- The `wimp` package cannot see icons: `wimp::icons`, `wimp::icon`, `click -icon` and `click -text` raise `{WIMP unsupported}`. A window's outline is its visible area only, its menu is always 0, and `picture` is a PNG of the whole screen.
- `riscos::swi` reaches only the SWIs that libriscos answers. `riscos::modules` always returns an empty list. `var set -number` stores the decimal digits. The load and exec addresses from `riscos::file info` are made from the type and the date.
- `*Tcl`'s script status is known only where the command line waits for the program, as in a task window or at Tcl's prompt, and not for a program started as a task of its own.
- The Tcl prompt's history is not kept between sessions.
- BOX's editors for FasterBASIC and Modula-2 (`-edit`) are not carried. The IDE in `apps/ide` takes their place.
- The builds of LuaJIT itself, for both processors, use `-DLUAJIT_NO_UNWIND` (LuaJIT's own unwinder).
- The Lisp, Scheme and Smalltalk engines and the compiled languages' libraries are built for Linux only, with no Mac host build.
- Tcl is built without loadable extensions (`--disable-load`) and without zipfs, and its build turns off Tcl's `epoll` notifier (`ac_cv_header_sys_epoll_h=no`), because musl has no `sys/queue.h`. ROSLIN's notifier replaces Tcl's own and waits on descriptors with `poll()` or inside Wimp_Poll.
- The task window's line editor is used only on a task window's terminal. With `tcl_prompt1` or `tcl_prompt2` set, or on a pipe, lines are read with `gets`.
- `!Smalltalk` uses type &A71 and a `Types` sprite of its own, where BOX's build names its type sprite `file_a70`.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), and its [kinds of program](../01-high-level-design.md#12-the-kinds-of-program).
- [The glossary](../glossary.md).
- [libriscos: the OS layer](../key/K04-libriscos-os.md): commands, variables, names and the line editor.
- [The SWI layer](../key/K05-swi-layer.md): 64-bit SWIs and `swix_register()`.
- [libriscos: the Wimp client](../key/K03-libriscos-wimp.md): polling, poll words and filters, the control connection.
- [wimpd](../key/K01-wimpd.md): system variables and `--control`.
- [Declaritive](../key/K13-declaritive.md): declared windows.
- [ROSAPPS](../key/K14-rosapps.md): the engine link and document automation.
- [BBC BASIC](../key/K15-bbc-basic.md): the other language interpreter.
- [Build, packaging and test](../key/K20-build-test.md).
- [TaskWindow and Throwback](M05-taskwindow-throwback.md).
- [GraphTask](M06-graphtask.md).
- [The game pane](M07-gamepane.md).
- [Development tools](M09-dev-tools.md): the IDE and Build for....
- [Shared libraries](M16-shared-libraries.md).
- [Tk: the toolkit and its programs](M18-tk.md).
- [Services, the firewall and the BEAM runtimes](../key/K21-services.md).

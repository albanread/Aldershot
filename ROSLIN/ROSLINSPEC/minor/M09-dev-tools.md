# M09 Development tools: Code, the IDE, Make, Git and Mojo

This component is the set of programmer's tools that ROSLIN carries, so that programs in C, C++, Mojo and ROSLIN's other languages can be written, built, run, debugged and kept under version control on a ROSLIN machine. Its centre is `!Code`, an integrated development environment (IDE) built as a [ROSAPPS](../key/K14-rosapps.md) application. Around it are the SDK's `make`, `!Git` with its `*Git` command, the Mojo runtime and SWI back end, a small IDE for FasterBASIC, Modula-2, BCPL, Dylan, Pascal and Oberon, and the scripts that help assemble the toolchain.

## 1. Purpose

This document specifies how ROSLIN's development tools behave and how they fit together. It covers these sources:

- `apps/code/`: `code.mk` and the Rust crate `roslin-code` in `apps/code/engine`, which is `!Code`'s engine.
- `src/roslin-build/`: the Rust crate `roslin-build`, what `!Code` and `!NZap` know of the compilers (section 3.24).
- `apps/make/make.c`: the SDK's `make`.
- `apps/git/`: `!Git`, which packages BOX's `boxgit` program.
- `apps/mojo/`: the Mojo runtime, the SWI back end for Mojo programs and ROSLIN's `riscos.swi` and `riscos.declaritive` Mojo modules.
- `apps/ide/`: the IDE for FasterBASIC, Modula-2, BCPL, Dylan, Pascal and Oberon.
- `apps/dap/`: `roslin-dap`, the debug adapter for the languages that have no DWARF (Python, Lua and compiled BASIC), as far as `!Code` uses it (docs/DEBUGGERS.md).
- `apps/beefide/`: `!BeefIDE`'s debugger, as far as this document names it (M09-R59; docs/BEEFIDE.md has the rest of `!BeefIDE`).
- `apps/project/`: `project`, the new-project creator, and its templates in `apps/project/templates/`.
- `tools/sdk/`: the SDK's tool wrapper, the `llvm-ar` and `lldb` build scripts, a C++ runtime shim, the scripts that generate `apps/make/make.c`, and the SDK examples.
- `tools/get-mojo-host.sh`: the script that fetches the Mac-hosted Mojo compiler.

The reader is assumed to know Linux, C and the usual development tools. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

Mojo is a compiled language with a Python-like syntax. ROSLIN uses a fork of its compiler that targets musl Linux.

### 1.1 Terms used in this document

| Term | Meaning |
|---|---|
| Engine | The program behind a ROSAPPS shell that owns a document and draws its page (see [engine](../glossary.md#e)). `!Code`'s engine is `Engine-<arch>`, built from the crate `roslin-code`. |
| SDK | ROSLIN's toolchain tree, at `$ROSLIN_SDK` or `/roslin/sdk`. A directory is taken as an SDK when it holds `usr/bin/clang`. `tools/build-sdk.sh` makes it (see [build and test](../key/K20-build-test.md)). |
| `!Code`'s SDK directory | `!Code/SDK` inside the application. It holds the headers and `mojo_rt.o` for a machine that has no `/roslin/sdk`. |
| Kept clean | A directory in which `!Code` writes nothing: any directory inside the SDK, whether or not it can be written, and any directory that cannot be written. |
| Task | The one build, run, Git or debug job that the engine has at a time, numbered N. It is either a [task window](../glossary.md#t) run by the shell or a child process of the engine. |
| Problem | A compiler or throwback error or warning, parsed into a path, a line, a column and a message. F8 and Shift-F8 move through the problems. |
| Output tab | A plain-text tab that holds a task's output. It never asks to be saved. |
| Desktop program | A C or C++ source that includes `declaritive.h`, `decl.h`, a `riscos_*` header, `swis.h`, `kernel.h` or a RISC_OSLib header. It is linked with ROSLIN's libraries. |
| RISC_OSLib program | A C source that includes a [RISC_OSLib](../glossary.md#r) header such as `"wimpt.h"`, `"event.h"` or `"win.h"`, when the SDK has `roslin/rlib/include/wimpt.h`. |
| RISC OS layout | Sources in directories named `c`, `h`, `cpp`, `c++`, `cc` or `cxx`, with leaf names that have no extension. The RISC OS name `c.main` is the file `c/main` on disc. |
| Header shadows | The directory `/tmp/boxtools-h/<h path with / as _>`, which holds a link `foo.h` to `h/foo` for each header, so that `#include "foo.h"` finds a RISC OS layout header. |
| Wait object | A constructor linked into debug builds that holds the program before `main()` until a debugger traces it. |
| Build for | Packaging a built program as a command or as a RISC OS [application directory](../glossary.md#a). |
| boxgit | BOX's git client over libgit2, shipped as `!Git/bin/boxgit` and as the SDK's `usr/bin/git`. |
| riscos package | BOX's Mojo package (`from riscos import ...`), with ROSLIN's own `swi` and `declaritive` modules in place of BOX's. |
| Bundle | The IDE's Build for output: the language's program, the source, the library files and a trailer, of file type &FE6. |

## 2. Context

`!Code` is a ROSAPPS application. Its `!RunImage` is the shared ROSAPPS [shell](../glossary.md#s), `apps/rosapp`, which owns the windows, menus and questions. The shell starts the engine with a socket on descriptor 3 and a page buffer on descriptor 4, as [ROSAPPS](../key/K14-rosapps.md#5-interfaces-provided) describes. The engine holds the documents, runs the language servers, the compilers, `make`, `boxgit` and the debugger as its own children, and draws its page.

The other tools are ordinary static Linux programs. `make`, `boxgit` and the compilers are run from the command line through `*` commands in [libriscos's OS layer](../key/K04-libriscos-os.md), from a task window, or by `!Code`. A Mojo program is an ordinary 64-bit Linux process that reaches the desktop through libriscos.

```mermaid
flowchart LR
    shell["rosapp shell (!Code's !RunImage)"] -->|"fd 3 lines, fd 4 page"| engine["Engine-arch"]
    engine -->|"LSP"| clangd["clangd"]
    engine -->|"LSP"| mojolsp["mojo-lsp-server"]
    engine -->|"DAP"| dap["lldb-dap"]
    engine -->|"DAP"| rdap["roslin-dap"]
    engine -->|"LSP"| others["gleam, newbf, oberon, modula2, Dylan"]
    dap --> server["lldb-server"]
    engine -->|"child"| tools["clang, mojo, make"]
    engine -->|"child"| git["boxgit"]
    engine -->|"task N"| shell
    shell -->|"TaskWindow"| tw["Task window"]
    engine -->|"Run in"| gt["!GraphTask or !GamePane"]
    cli["*CC, *Make, *Git, *Mojo"] --> tools
    cli -->|"--mojo"| engine
    ide["ide (six languages)"] -->|"pty"| comp["language compiler"]
```

The parts and where their work is specified are as follows.

| Part | Program or files | Kind |
|---|---|---|
| `!Code` | `!RunImage` (the shell), `Engine-<arch>`, `clangd-<arch>`, `mojo-lsp-server-<arch>`, `SDK/` | ROSAPPS application |
| `make` | SDK `usr/bin/make`, also `/roslin/bin/make` | Static Linux program |
| `!Git` | `!Git/bin/boxgit`, `!Boot`, `!Run`, `!Sprites` | Application directory around a static program |
| Mojo runtime | `mojo_rt.o`, `glue.a`, the `riscos` package | Objects and Mojo sources linked into each Mojo program |
| `ide` | `<App>/bin/ide` in `!FasterBASIC`, `!Modula2`, `!BCPL`, `!Dylan`, `!Pascal` and `!Oberon` | Libriscos Wimp task with Declaritive dialogue boxes |
| SDK tools | `tools/sdk/llvm-name.c`, `build-llvm-ar.sh`, `build-lldb.sh`, `cxa_thread_atexit.c`, `examples/` | Build inputs for `/roslin/sdk` |
| `get-mojo-host.sh` | `tools/get-mojo-host.sh` | Host script |

Everything here builds for `aarch64` and `x86_64` musl Linux (HLD-R27 in the [high-level design](../01-high-level-design.md#37-build-and-test)). The engine also builds for macOS, for host tests.

## 3. Behaviour

### 3.1 Engine start-up and the main loop

`main()` in `apps/code/engine/src/main.rs` starts the engine as follows.

1. It calls `roslin::command()`. If the first argument is `--mojo`, the engine builds one Mojo program and exits (section 3.13).
2. It calls `roslin::setup()`. When no SDK is found, `setup()` does nothing more. When an SDK is found, it puts `<sdk>/usr/bin` first on `PATH` and goes on with steps 3 and 4.
3. Unless `MODULAR_CACHE_DIR` is set, `setup()` sets it to `$TMPDIR/roslin-mojo-cache`, which every engine shares (section 3.14).
4. Unless `MODULAR_HOME` is set, `setup()` sets it. For `/roslin/sdk` it is `<sdk>/etc/modular`. For any other SDK it is `$TMPDIR/roslin-code-<pid>`, where the engine writes a `modular.cfg`. Its `import_path` names the standard library, `<sdk>/usr/lib/mojo/lib/mojo`, and also `<sdk>/roslin/mojo` when that directory holds `riscos`. The file sets `linker_driver` to the SDK's clang and turns crash reporting and telemetry off.
5. It marks descriptors 3 and 4 close-on-exec, so that no child holds the shell's socket or page.
6. It starts a reader thread that turns each line from the socket into an `Event::Line`. The end of the socket gives `Event::Quit`.
7. It says `hello code 0.1` and `throwback on` to the shell.
8. It enters the main loop.

The main loop waits on one channel of events with a timeout of 100 ms.

- On a timeout it runs `tick()`, tells the shell which palette actions are shaded, flushes its output and writes the state file. `tick()` does the timed work: a reparse 200 ms after a header is saved, a signature-help retrigger, a check of the open files on disc every 1 s, and a retry of completion.
- On an event it handles it (a shell line, a language server message, a language server's end, a debugger message or the debugger's end). It then sends unsent edits to the language servers (`sync_servers()`), tells the shell what changed, tells the palette, flushes and writes the state file.

When the loop ends, the engine removes its own directory `roslin-code-<pid>` with `roslin::tidy_own()`, first, because the shell gives the engine only half a second to end. It then stops the language servers. Each is sent `shutdown` and `exit`, given 50 ms, and killed. Last, it calls `roslin::tidy()`, which removes the shared Mojo cache if this engine was its last holder.

```mermaid
stateDiagram-v2
    [*] --> Setup
    Setup --> MojoCommand : --mojo
    MojoCommand --> [*]
    Setup --> Loop : hello, throwback on
    Loop --> Tick : 100 ms, no event
    Tick --> Loop
    Loop --> Handle : event
    Handle --> Loop : sync, tell, flush, state
    Loop --> Tidy : quit or socket end
    Tidy --> [*]
```

### 3.2 Opening a file or a project

The shell sends `open LPATH|RPATH|TYPE`, where LPATH is the Linux path, RPATH the RISC OS name and TYPE the [file type](../glossary.md#f) in hexadecimal.

1. If LPATH is a directory, or TYPE is &1000 or &2000 (a directory or an application directory), the engine opens a project with `open_project()`.
2. Otherwise it opens the file in a tab, then calls `find_project()`, which looks for the nearest directory with a Makefile or a `gleam.toml`, up to 4 levels up. A file over 4 MB is refused with `That file is too big for !Code: it edits files of up to 4 MB.`
3. `open_project()` with a Makefile opens the first existing file of `main.mojo`, `main.c`, `c/main`, `mojo/main`, `main.cpp`, `main.cc`, `cpp/main`, `c++/main`, `src/main.c` and `src/main.cpp`. If there is none, it opens the file that `project::detect_main()` finds, and failing that the Makefile itself. It then runs the hidden build step `Flags` with `--compile-db`, which writes `compile_commands.json` (section 3.6).
4. `open_project()` without a Makefile opens the detected main file and says `<name> is a <lang> program: Ctrl-Shift-B builds it, Ctrl-F5 runs it`. When it finds no main file, it says `<name> has no Makefile: the Project pane makes a new project in it`.
5. A directory that comes with no RISC OS name is refused with the error `!Code cannot tell where that directory is.`

The Makefile names that the engine looks for are `Makefile`, `Makefile,fe1`, `makefile` and `makefile,fe1`, in that order (`project::makefile_in()`).

When a document opens in a language that has a server (section 3.3), `attach_server()` starts the language's server, once for each language, and sends `didOpen` with the document's version and text (section 3.3). For C and C++, if the project has no compile database, or has one that this engine wrote, the engine also sends `workspace/didChangeConfiguration` with `compilationDatabaseChanges` for the file. The entry holds the compiler flags of section 3.4, the RISC_OSLib flags when they apply, the include directories and the path.

### 3.3 The language server session

`apps/code/engine/src/lsp.rs` is a client of the Language Server Protocol (LSP) 3.17. LSP is the JSON-RPC protocol by which an editor asks a separate server for diagnostics, completion and other language knowledge.

1. `Server::start()` runs the server in a process group of its own, with standard input and output on pipes and standard error discarded. The server ends with the engine, as Linux kills it when its parent dies.
2. A thread reads messages framed by a `Content-Length:` header and sends each to the main loop as `Event::Lsp`. The end of the pipe sends `Event::LspGone`.
3. The engine sends `initialize` with its process id, the client name `ROSLIN Code` at version `0.2`, the root URI and workspace folder (the project's root), and its capabilities. These are position encodings UTF-8 and UTF-16, completion with snippets, hover in Markdown or plain text, signature help, definition, references, rename, formatting, hierarchical document symbols, published diagnostics and semantic tokens. clangd is also told that progress can be shown (`workDoneProgress`).
4. Requests made before the answer to `initialize` are queued. The answer sets whether positions are in UTF-8 (when the server chose `utf-8`), whether changes are incremental (when `textDocumentSync.change` is 2) and the completion trigger characters.
5. After each event, edits go to the server as `didChange`, incremental or full.
6. The engine drops a `publishDiagnostics` message whose version differs from the document's, or that arrives while the document has unsent edits. It asks `textDocument/semanticTokens/full` from a server that offers semantic tokens, one request at a time for each document.
7. The engine decodes the semantic tokens with the server's legend, converting UTF-16 positions to bytes. It lays them over the fast line highlighter, replacing only runs that the highlighter saw as text, a function, a type or a constant. It ignores an answer when the document has unsent edits.
8. When a header (`.h`, `.hpp`, or a file in a directory `h`) is saved, every other open C or C++ document is marked for reparse 200 ms later. The reparse is a full `didChange` with `forceRebuild` and `wantDiagnostics`.

The servers are found in this order.

| Language | Search order |
|---|---|
| C, C++ | `$CODE_CLANGD`, the SDK's `clangd`, `/usr/bin/clangd`, `/usr/local/bin/clangd`, then `clangd-<arch>` beside the engine |
| Mojo | `$CODE_MOJO_LSP`, the SDK's `mojo-lsp-server`, `/usr/lib/mojo/bin/mojo-lsp-server`, `/usr/bin/mojo-lsp-server`, then `mojo-lsp-server-<arch>` beside the engine |
| Gleam | `gleam lsp`, by the `gleam` of `!Gleam` (section 3.22), or `$CODE_GLEAM` |
| Beef | `newbf lsp`, by `!Beef`'s program, or `$CODE_NEWBF` |
| Oberon | `oberon lsp`, by `!Oberon`'s program, or `$CODE_OBERON` |
| Modula-2 | `modula2 lsp`, by `!Modula2`'s program, or `$CODE_MODULA2` |
| Dylan | `!Dylan`'s program with `--lsp`, or `$CODE_DYLAN` |

clangd is run with `--log=error --background-index --background-index-priority=low --use-dirty-headers --header-insertion=iwyu -j=2 --pch-storage=memory --fallback-style=LLVM`. Its `initializationOptions` give `fallbackFlags` equal to the compiler flags for the language.

Semantic token types map to colours as follows. `namespace`, `type`, `class`, `enum`, `interface`, `struct`, `typeParameter` and `concept` are coloured as types. `function` and `method` are coloured as functions. `macro` is coloured as a preprocessor word, and `enumMember` as a constant. Other token types keep the base colour.

### 3.4 Building and running one C, C++ or Mojo file

Build and Run (Ctrl-F5) of a single file go through `build_file()` in `apps/code/engine/src/main.rs` and then `roslin_build()` in `apps/code/engine/src/roslin.rs`. Build is Project item 8, or Ctrl-Shift-B when the front file is not one of the project's. Inside the engine, the key F9 (&189) toggles a breakpoint.

1. A C file without `main(` or `main (` is refused with `This file has no main(): it is not a program of its own (a project builds it with others)`. A Mojo file without `def main(` is refused with the same message naming `def main()`. A C++ file is not checked.
2. The engine saves the document and records it as the last file built. A document with no file is refused with `Save the file first: Build and Run work from its file`.
3. If the file is a C or C++ file in a project with no Makefile and more than one C or C++ source, the engine builds the project instead (section 3.5).
4. The program is named by `build_program_of()`. It goes beside the source: `hello.c` makes `hello`, and `c.hello` makes `hello` beside the directory `c`. A `,xxx` type suffix is dropped. A program whose name equals its source's takes the suffix `-prog`. If the program's directory is kept clean, the program goes in `/tmp/roslin-code-<pid>/built/<leaf>`.
5. The engine adds the program and its object to the repository's exclude file (section 3.11).
6. `build_steps()` makes the list of steps. Each step is one compiler or linker run. A debug build (section 3.9) starts with one more step, which compiles the wait object.
7. For C and C++ the engine writes the compile database. If it changed or was absent, the engine closes and reopens its C documents with the server.
8. For Run, the engine records `Run <prog>` as the command to run after the build.
9. The first step starts as a local task named `Build`. The rest wait in `rl.then`.

The steps are as follows.

| Language | Steps |
|---|---|
| C | `clang` with the C flags (and the RISC_OSLib flags for a RISC_OSLib program), the include directories, `-g -O1` (`-O0` when debugging), `-fno-color-diagnostics`, `-x c` before an extensionless source and `-x none` after it, the wait object when debugging, `-o prog`, and the RISC_OSLib or desktop link options when they apply |
| C++ | As for C, with the SDK's `clang++` (or `clang --driver-mode=g++`), `-stdlib=libc++`, and `-lc++abi -lunwind` or the desktop libraries |
| Mojo | `mojo build --emit object --target-triple <triple>` (with `-O0 --debug-level=full` when debugging, and six `--ignore-deprecated` names for a program that uses the riscos package) `src -o prog.o`, then `clang --target=<triple> --sysroot=<sdk> prog.o` with `mojo_rt.o` or `@<sdk>/roslin/lib/mojo-riscos.rsp`, the wait object when debugging, and `-o prog` |
| Assembler | `clang -g -x assembler-with-cpp`, with `-nostdlib` for a program that has its own `_start:` |

A Mojo program uses the riscos package when it, or a module beside it that it imports, imports `riscos` or `demos` (`mojo_riscos()`). Such a program is linked with the SDK's `roslin/lib/mojo-riscos.rsp`. Any other Mojo program is linked with `mojo_rt.o`, taken from the SDK's `roslin/lib` or else from `!Code/SDK/<arch>`.

The compiler flags come from `c_flags()` in `roslin.rs`.

- Both languages: `--target=<arch>-unknown-linux-musl`, `--sysroot=<sdk>` when there is an SDK, `-resource-dir=<sdk>/usr/lib/clang/22` (or `/usr/lib/clang/22`) when that directory has an `include` directory, `-isystem <sdk>/roslin/include` and its `riscosc` directory (or `!Code/SDK/include` and its `riscosc`), and `-Wall`.
- C: `-std=gnu17`.
- C++: `-nostdinc++ -isystem <sdk>/usr/include/c++/v1` when that directory exists, and `-std=c++23`.
- RISC_OSLib: `-fms-extensions -fno-PIE -funsigned-char -Wno-int-conversion`, the defines `FIELDNUM`, `BIG_WINDOWS`, `SETOPTIONS`, `ALLOW_OLD_PATTERNS`, `SET_MISC_OPTIONS`, `SIGOSERROR=SIGUSR1`, `signal=ro_signal` and `main=ro_main`, the RISC_OSLib include directory, and the forced includes `stddef.h`, `swinames.h` and `rl_names.h`. The link adds `-no-pie <sdk>/roslin/lib/lowmem.o -L<lib> -lrlib`, or `-lrlib_g` when debugging and that library is present.
- Desktop programs link with `-L<sdk>/roslin/lib -lroslin -lskpdf -lskia -lfreetype2 -lpng -lzlib -lskcms -lc++ -lc++abi -lunwind`.

The six Mojo names that are not reported as deprecated are `UnsafePointer`, `Pointer.__getitem__`, `Pointer.__setitem__`, `Pointer.__add__`, `Pointer.bitcast` and `StringLiteral.unsafe_ptr`.

#### Local tasks

`start_local_task()` in `apps/code/engine/src/langs.rs` runs a program as a child of the engine.

1. `begin_task()` refuses a second task while one runs. Otherwise it clears the problems and opens the Output tab, emptied unless the build's output is being kept, with the line `*<command>`.
2. The program starts with standard input from `/dev/null`. If it cannot be started, the Output tab gets `<program> could not be started: <error>` and the task ends.
3. Two threads read its standard output and error. Each line becomes `taskout N|text`, with backslash, newline and tab escaped and carriage returns removed, in the shell's own format.
4. A waiter thread waits for the program and for both readers. When the program ends on a signal, the waiter adds the line `<name>: the engine stopped on signal <N>`. When the program did not succeed, it sends `taskfail N`. It then sends `taskend N`.

Each output line goes to `task_line()`, which applies these checks in order.

1. The language's own error lines (`lang_problem()`).
2. `project::failure()`, which marks the task as failed for a line that starts `Make: `, `CC: `, `Mojo: `, `boxgit: ` or `Git: `, unless the line is informative (it ends `is up to date`, `(ignored)` or `compile_commands.json written`, or starts `Make: warning:`).
3. For a Run, the Tcl and Lua error parser (`script_problem()`).
4. The Scheme and Modula-2 parsers.
5. The make-run path fixer (section 3.6), then `project::problem()`.

`project::problem()` takes lines that start with `/` and have the form `/file:line[:col]: message`. A message that starts `error:` or `fatal error:` is an error, and one that starts `warning:` is a warning. It ignores `note:` lines. Any other message is taken as an error.

#### The end of a build

`task_end()` decides what follows a task.

1. If the build succeeded and steps remain, it starts the next step and keeps the Output tab. A failed build drops the steps that remain.
2. Otherwise it writes the build note: `Build: done; N warnings` for a build that succeeded, `<what>: done` for any other task that succeeded, or `<what>: failed; N errors; M warnings`. When there are problems, ` (F8 goes to each)` follows. The note goes to the Output tab after `-- ` and to the status line.
3. If a package was asked for, it calls `roslin_package()` (section 3.8) or `dap_make_built()` (section 3.9).
4. Otherwise, if a run was asked for, it starts the `Run` task, keeping the build's warnings.

`start_task("Run")` first tries `start_run_in_place()` for GraphTask, GamePane and the desktop (section 3.7). Otherwise it says `task N|Run <prog>` to the shell, which runs the program in a task window and relays its output as `taskout` and `taskend` lines.

```mermaid
sequenceDiagram
    participant U as User
    participant E as Engine
    participant C as clang or mojo
    participant S as Shell
    participant T as Task window
    U->>E: Ctrl-F5
    E->>E: save, build_steps, compile db
    E->>C: step 1 (local task)
    C-->>E: taskout lines, taskend
    E->>C: next step
    C-->>E: taskend
    E->>S: task N|Run prog
    S->>T: TaskWindow
    T-->>S: output
    S-->>E: taskout N|text, taskend N
```

### 3.5 Building a project without a Makefile

`project_steps()` builds a directory of C and C++ sources.

1. If the root is kept clean, `refuse_kept_clean()` shows the Output tab with `Not built: <root>` and the project message of section 7, and puts the short message on the status line.
2. The program is `<root>/<directory name>`, or that name with `-prog` if it is a directory.
3. The sources are the C and C++ files up to 4 levels deep, sorted. Names that start with `.` are skipped, and so is a directory named `o` in either case. The scan stops once it holds more than 2000 files. A project with no sources is refused with `The project has no C or C++ files`. Both layouts count: files ending `.c`, `.cpp`, `.cc`, `.cxx` or `.c++`, and extensionless files in directories `c`, `cpp`, `c++`, `cc` or `cxx`. A `,xxx` suffix is ignored.
4. Each source is compiled with `-c` to `<root>/o/<relative path with / as .>.o`, for example `o/c.main.o` or `o/units.c.o`.
5. The link uses `clang++` with `-stdlib=libc++` if any source is C++. It adds the RISC_OSLib link options if any source is a RISC_OSLib program, and the desktop libraries if any source is a desktop program.
6. The engine saves the project's open files, excludes `o/`, the program, `compile_commands.json` and `.clang-format` from Git, writes the compile database, and runs the steps as for one file.

### 3.6 Building a Makefile project

`build()` goes to `roslin_make()` when an SDK exists or `CODE_MAKE_LOCAL` is set. Otherwise it says `Make -C <ros_root> args` to the shell, to run in a task window.

1. For `Flags`, the engine only writes the compile database, then reopens its C documents if the database changed.
2. If the root is kept clean, the build is refused as in section 3.5.
3. The engine writes the compile database, then runs `make -C <root>` as a local task. Build gives no arguments, Rebuild gives `-B`, Run gives `run` and Clean gives `clean`.
4. While `make` runs, `rl.make_dir` holds the root, so that a relative `file:line:` line is made absolute. A line is changed only when the file exists.

The compile database is `<root>/compile_commands.json`. Each entry is `{directory, file, arguments}`, where `directory` is the file's own directory and the arguments are the C compiler, `--driver-mode=g++` for C++, the C flags, the RISC_OSLib flags when they apply, the include directories, `-c`, `-x c` or `-x c++` for an extensionless source, and the file. The file is pretty-printed and written only when its content changes. No database is written in a kept-clean root.

When no `.clang-format` or `_clang-format` lies in a directory above a file, and the project's root is not kept clean, the engine writes `<root>/.clang-format` with `BasedOnStyle: LLVM`, `IndentWidth: 4`, `BreakBeforeBraces: Linux`, `ColumnLimit: 100` and `AllowShortFunctionsOnASingleLine: None`.

### 3.7 Where Run runs

`apps/code/engine/src/runin.rs` chooses where a program runs. There are four places.

| Place | Value in `.box/code-run` | How a compiled program starts |
|---|---|---|
| Task window | `task` | `task N\|Run <prog>` to the shell, as in section 3.4 |
| [GraphTask](M06-graphtask.md) | `graphtask` | `begin_task()`, then `task N\|Run <GraphTask> <prog>` |
| Game pane | `gamepane` | The engine runs `<!GamePane beside !Code>/!RunImage <prog>` itself |
| Desktop | `desktop` | `begin_task()`, then `task N\|Filer_Run <prog>`, as a double-click on it in the Filer |

The engine finds `!GamePane` only beside `!Code`. When it is missing, the Output tab says `-- There is no !GamePane beside !Code to run it in`.

The place is kept per project in `<root>/.box/code-run`, and otherwise for the session. In a kept-clean project the choice lasts for the session only. The engine excludes `.box/code-run` from Git. F7 moves to the next place, skipping places that the file cannot run in. The GraphTask path is that of `!GraphTask` beside `!Code`, or else `<GraphTask$Dir>`. A program that the engine starts itself (`spawn.rs`) runs in a session of its own, with `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW` removed from its environment and null standard input, output and error. `ROSLIN_DEBUG_SOCK` names the engine's socket, on which `!GraphTask`, `!GamePane` and the program they run say what they do.

`can_run()` refuses Scheme, Smalltalk, Gleam, Elixir, Dylan, Oberon and Beef in GraphTask. The game pane takes only C, C++, Mojo, assembler, BASIC, Lua, Python, Tcl, Lisp and Logo. The desktop refuses Gleam, and a file that is no program. A Makefile's `run` target and an Obey file can run in every place. A refused run falls back to the task window with the note `-- Not run in <place>: <reason>. It runs in the task window.` An interpreted program whose place is GraphTask or the game pane is given to that application as a drop on its icon gives it: the engine starts `!GraphTask`'s or `!GamePane`'s `!RunImage` with the file, and the application runs it with its language. A BASIC program in GraphTask is started with `-cmd BASIC -quit <file>`, and `!BASIC`'s window is its screen. A Logo file on the desktop goes to `!Logo`, whose listener loads it. The Output tab says where the program went, and what the program prints stays in its own window.

A Mojo program run in the task window that draws by VDU gets a note in the Output tab: `Run in GraphTask (F7, or the Project menu) gives it a screen`. A program draws by VDU when it imports the riscos package's `vdu` module but none of `wimp`, `desktop` or `declaritive`.

### 3.8 Build for

Build for packages a program that `!Code` builds itself. It is refused for a file of a Makefile project.

- Shift-F6 builds for the place where Run runs: a command, GraphTask or the game pane.
- Ctrl-F6, or Project item 13, builds for the desktop as an application.
- Deploy to Apps, Project item 19, builds for the desktop and puts the application in Home's `Apps`. An application there that `!Code` did not make is left as it is.

The engine sets `rl.package` and builds as for Run. `task_end()` then calls `roslin_package(target, prog)`.

1. For a command, the engine writes a note only.
2. Otherwise the application's name is the leaf's letters, digits and underscores, with the first letter in upper case, or `Program` if that is empty.
3. The engine makes `<dir>/!Name` holding `!RunImage` (a copy of the program, mode 755), `!Boot,feb`, `!Run,feb` and `!Sprites,ff9`. The sprites are the SDK's `roslin/lib/app-sprites,ff9`, renamed `!name` and `sm!name`.
4. It excludes the application from Git and writes a note in the Output tab.

The `!Run` file differs by target.

| Target | `!Run` contents |
|---|---|
| Desktop | `Set Name$Dir <Obey$Dir>`, `IconSprites <Name$Dir>.!Sprites`, `Run <Name$Dir>.!RunImage %*0` |
| GraphTask | `IconSprites <Obey$Dir>.!Sprites`, `Run <GraphTask$Dir> <Obey$Dir>/!RunImage %*0` |
| Game pane | `IconSprites <Obey$Dir>.!Sprites`, `Run <GamePane$Dir>.!RunImage <Obey$Dir>/!RunImage %*0` |

`!Boot` holds the same lines as `!Run` without the final `Run`. The GraphTask and game pane files set no `Name$Dir`. System variable names ignore case, so an application named `!Gamepane` would otherwise overwrite `GamePane$Dir`. The program is given to `!GraphTask` or `!GamePane` by its Linux path, `<Obey$Dir>/!RunImage`.

### 3.9 Debugging with lldb-dap

`apps/code/engine/src/dap.rs` is a client of the Debug Adapter Protocol (DAP), the JSON protocol by which an editor drives a debugger. The adapter is `lldb-dap`, which uses `lldb-server` to trace the program.

1. F5 runs `debug_go()`. `adapter_for()` gives the debug adapter of the front file or the project: `lldb-dap` (`$CODE_LLDB_DAP` or the SDK's) for C, C++, Mojo, Beef and Modula-2, and `roslin-dap` for Python and Lua (section 3.10). When the adapter exists, the engine calls `dap_go()`. A Beef program is built by `*Beef -build -debug` (M09-R57), and a Modula-2 program by `*Modula2 -build -g -O0`.
2. While the program is stopped, `dap_go()` sends `continue`. While it runs, `dap_go()` says `The program is running`. While another task runs, it says `Something is running: Stop it first`.
3. When the front file is one of a Makefile project's, the engine sets `ROSLIN_DEBUG_BUILD=1` in its own environment, starts `make -C <root> -B`, and removes the variable again. The SDK's compiler then adds `-g -O0`. The program is the one named in `.box/code-debug`, or else the Makefile's default goal, if it is an ELF executable.
4. Otherwise the engine builds with `-O0` and links the wait object. It compiles `dbgwait.c` to `dbgwait-<arch>.o` in its own directory.
5. `dap_built()` chooses how the program starts. A desktop program is packaged as an application and started by `Filer_Run <app>` in a task. A program whose place is GraphTask or the game pane is started by Run. Both use `dap_in_place()`. Any other program uses `dap_launch()`.
6. `dap_in_place()` removes any old `<dir>/waiting` and writes the program's canonical path to `<dir>/wait`, where `<dir>` is `/tmp/roslin-code-<pid>`. It starts `lldb-dap` and sends `initialize` (client id `roslin-code`, client name `!Code`, adapter id `lldb-dap`, lines and columns starting at 1, path format `path`, variable types supported). A thread polls `<dir>/waiting` every 10 ms, up to 6000 times (60 s), and sends the pid it finds, or 0, to the main loop. Then the program is started.
7. The wait object's constructor calls `prctl(PR_SET_PTRACER, -1)` and reads `/proc/self/exe`. It looks for a `wait` file in `$CODE_DEBUG_DIR` when that variable is set, and otherwise in every `/tmp/roslin-code-*` directory. If the file names this program, it unlinks it, writes its pid to `waiting.new` and renames that to `waiting`. It then polls `TracerPid` in `/proc/self/status` every 1 ms, up to 30000 times (30 s).
8. The engine sends `attach` with the pid and the program, or `launch` with the program, no arguments, its directory and `stopOnEntry` false. Both carry an `initCommands` entry that appends `/home/.roslin-debug` to `target.debug-file-search-paths` when that directory holds `.build-id`.
9. On `initialized`, it sends `setBreakpoints` for each file, with conditions, and then `configurationDone`.
10. On `stopped`, it asks `stackTrace` for up to 32 frames, then the scopes and the variables of the first scope of the chosen frame. A struct is shown one level deep, as `{x=3, y=4}`, from up to 12 members. A Mojo vector of one element is shown as that element. Watches are evaluated in the context `watch`. A watch in backquotes is an lldb command, evaluated in the context `repl`. When a watch or an F1 evaluation gives a `__ptr32` `char *` value, a `readMemory` of 128 bytes follows, so that its text can be shown.

Every `lldb-dap` that the engine starts has `LLDB_DEBUGSERVER_PATH` set to the SDK's `lldb-server` when the SDK has one. A pid of 0 ends debugging with `the program did not start (or was not built for debugging)`.

```mermaid
sequenceDiagram
    participant E as Engine
    participant D as lldb-dap
    participant P as Program with wait object
    E->>E: write wait (program path)
    E->>D: initialize
    E->>P: start (Run or Filer_Run)
    P->>P: unlink wait, write waiting (pid)
    P->>P: poll TracerPid
    E->>E: read waiting
    E->>D: attach pid
    D->>P: trace through lldb-server
    D-->>E: initialized
    E->>D: setBreakpoints, configurationDone
    D-->>E: stopped
    E->>D: stackTrace, scopes, variables
```

The debugging keys are F10 (next), F11 (step in), Shift-F11 (step out), F6 (pause) and Shift-F5 (disconnect). Disconnect sends `terminateDebuggee` false for a program chosen with Attach to a program, which then runs on, and true otherwise. F1 evaluates the word under the caret in the context `hover`. The adapter's `output` events of category `stdout` and `stderr` go to the Output tab. An `exited` event adds `-- the program ended, status N`.

Attach to a program lists the processes in `/proc` that have the engine's own user id, other than the engine. It leaves out programs under `/roslin/sdk/`, `/sbin/`, `/usr/` and `$ROSLIN_HOME/bin/`, programs inside a `!Code` directory, deleted programs, `lldb*` programs and `taskwindow`. A `!RunImage` is named by its directory. The question shows at most 8 of them, and the answer may be a name or a pid.

`apps/code/engine/src/debugui.rs` holds the Debug pane, the breakpoint gutter and the keys. When `lldb-dap` exists, it hands C, C++ and Mojo to `dap.rs`. BOX's own debugger path (`debugui.rs` with `dwarf.rs`, for ELF32 programs) is used only when there is no `lldb-dap`.

### 3.10 Script debuggers

`dap.rs` debugs Python and Lua programs too, through `roslin-dap` (`apps/dap`), a debug adapter that needs no DWARF. The engine looks for it as `$CODE_ROSLIN_DAP`, `/roslin/bin/roslin-dap`, in `$ROSLIN_APPS`, beside `!Code` and on `PATH`. It saves the file and sends `launch` with the program, no arguments, its directory and the language `python` or `lua`. With no breakpoint, the program stops at its first line.

`roslin-dap` runs a driver in the program's own process, `drivers/pydbg.py` (Python's `bdb`) or `drivers/LuaDebug.lua` (a line hook, with LuaJIT's compiler turned off), on ARM and Intel alike. The driver and the adapter speak in lines that start `@@dbg`. BASIC compiled with `rosbas compile --debug` is its third runtime, which `!WimpBASIC` uses (M09-R65 to M09-R68). Where there is no `roslin-dap`, F5 runs the program without the debugger and says why.

### 3.11 Git

`apps/code/engine/src/git.rs` gives the Git menu and pane over boxgit.

1. `boxgit_path()` takes `$CODE_GIT`, else the SDK's `usr/bin/git`, else `bin/boxgit` in `!Git` beside `!Code`, else `/usr/bin/boxgit`.
2. The pane's state comes from synchronous runs of `rev-parse --abbrev-ref HEAD`, `status` (for the line starting `Your branch`), `status --porcelain` and `branch`.
3. Every command runs as a local task named `Git`, with null standard input, so it cannot prompt. A command on a repository runs as `boxgit -C <root> ...`, where the repository is the project's, or else the front file's.
4. Commit and Commit all save every document first and ask for the message. Commit runs `commit -m MSG` and Commit all runs `commit -A -m MSG`. New branch runs `switch -c NAME` and Switch runs `switch NAME`.
5. Clone asks for the URL (question `gitclone`), then the folder (question `gitclonedir`). The default folder is `<leaf>` beside the project, or else `$ROSLIN_HOME/Repos/<leaf>`, `$HOME/Repos/<leaf>` or `/tmp/Repos/<leaf>`. The folder must not exist. The clone runs as `boxgit clone URL DIR`. When it succeeds, the engine opens the folder as the project under the RISC OS name `HostFS::Host.$` followed by the path.
6. Make a repository runs `init` in the project's directory, and is refused when the project is already in a repository.

Builds add their products to `<repo>/.git/info/exclude`, under a comment line that starts `# !Code's builds`. A repository whose `.git` is a file, as in a worktree, is left alone.

### 3.12 Throwback

[Throwback](../glossary.md#t) is the DDEUtils protocol by which a compiler sends its errors to an editor. Because the engine says `throwback on`, the shell relays throwback messages that other tasks broadcast.

| Message | Number |
|---|---|
| ThrowbackStart | &42580 |
| ProcessingFile | &42581 |
| ErrorsIn | &42582 |
| ErrorDetails | &42583 |
| ThrowbackEnd | &42584 |
| InfoForFile | &42585 |
| InfoDetails | &42586 |

The shell sends `throwback start`, `throwback processing F`, `throwback file F`, `throwback error LINE SEV TEXT` and `throwback end`, with RISC OS names turned into Linux paths by `ro_host_path()`. ErrorsIn and InfoForFile both become `throwback file F`. InfoDetails is sent as an `error` line with severity -1. The shell ignores its own broadcasts.

`throwback_line()` in the engine handles them.

1. `start` clears the problems, unless a task of the engine's own is running.
2. `file` sets the current file.
3. `error` adds a problem, unless no file has been set, the severity is below 0, or a problem at the same file and line already has that message. A severity of 1 or more is an error, and 0 is a warning.
4. `end`, when the throwback was not the engine's own, sets the note `Throwback: N errors; M warnings`.

[TaskWindow and Throwback](M05-taskwindow-throwback.md) specifies the protocol itself.

### 3.13 The command-line Mojo builder

`Engine-<arch> --mojo SRC [-o PROG]` builds one Mojo program with the same steps as Build (section 3.4). `*Mojo` in `libriscos/boxtools.cpp` runs it. The engine is found by `$ROSLIN_CODE_ENGINE`, or in `<Code$Dir>`, or else in `/roslin/Apps/!Code` or `/roslin/apps/!Code`.

1. The engine reads the arguments. A second source is an error with exit status 2. A missing source prints the usage and gives 2.
2. PROG defaults to `build_program_of(SRC)`.
3. It runs `setup()`, reads the source and makes the steps. Each step runs on the caller's terminal.
4. It stops at the first step whose status is not 0.
5. It removes `PROG.o` and calls `tidy()`.

A program that imports `tk` is built as one on riscos, and the SDK's `mojo-riscos.rsp` links it with Tk's libraries ([Tk](M18-tk.md#39-tk-for-c-python-lua-and-mojo)).

| Exit status | Meaning |
|---|---|
| 0 | Every step succeeded |
| The step's status | A step failed |
| 1 | The source could not be read, the steps could not be made, or a step could not be run |
| 2 | Bad arguments |
| 130 | A step ended on a signal |

### 3.14 The shared Mojo cache

Every engine shares one Mojo cache directory, `$TMPDIR/roslin-mojo-cache`. An engine makes the directory, opens it and takes a shared `flock()` that it holds for its whole life. It retries making, opening and checking the directory's inode up to 20 times, so that a directory removed between the steps is made again. At exit, `tidy()` tries an exclusive, non-blocking lock. Only the last holder gets it, and that engine removes the directory.

### 3.15 The SDK's make

`apps/make/make.c` is a make program that reads makefiles written for GNU make and needs no shell or coreutils.

1. `main()` keeps `argv[0]` as its own path. It finds the SDK: the directory above `/proc/self/exe` when that path ends `/usr/bin/make`, else `$ROSLIN_SDK`, else `/roslin/sdk` if it holds `usr/bin/clang`. It puts `<sdk>/usr/bin` first on `PATH`.
2. `SIGINT` sets a flag. Standard output is line buffered.
3. It reads the options. After the options are read, `-C` changes directory before anything else is done. An unknown option, or `-f`, `-C` or `-j` without a value, is an error.
4. It sets the built-in variables and rules, then the environment's variables (except `MAKE`, `SHELL` and `MAKEFLAGS`), marked as coming from the environment, then the command line's `VAR=VAL` and `VAR:=VAL`.
5. It reads the makefile: the one `-f` names, or else the first of `GNUmakefile`, `Makefile`, `makefile`, `Makefile,fe1` and `makefile,fe1`.
6. It chooses the goals: those on the command line, else `.DEFAULT_GOAL`, else the first target that is not a pattern.
7. It makes each goal with `build()`, then reports the first error or `Make: X is up to date`, and exits with 2 on failure and 0 otherwise.

`build()` keeps a node for each target, in one of four states.

```mermaid
stateDiagram-v2
    [*] --> NotVisited
    NotVisited --> Making : build()
    Making --> Done : up to date or recipe succeeded
    Making --> Failed : no rule or recipe failed
    Making --> Making : cycle or depth over 64#58; dropped
```

1. A cycle, or a depth over 64, prints `X depends on itself (dropped)`.
2. An explicit rule with no recipe takes a fitting pattern rule. The makefile's pattern rules are tried before the built-in ones. A pattern rule fits only when each prerequisite exists, has a rule or is phony.
3. Prerequisites are made first, then order-only prerequisites.
4. A target is stale if it is missing, phony, `-B` was given, or a prerequisite is newer.
5. A stale target's recipe runs. A target that was made is given a time later than its prerequisites. The clock for this starts at 2^62 ns.

`run_recipe()` sets the automatic variables `$@`, `$<`, `$^`, `$+`, `$?` and `$*`, the target's own variables and the exported environment. It makes the target's directory if the target name has a `/`, unless the target is phony or `-n` was given. For each line it expands the text, handles the `@`, `-` and `+` prefixes, prints the line unless quiet, skips it under `-n` unless it has `+`, and runs it with `oscli()`. A failed line prints its error and makes the error `Make: X was not made`. A failed line with `-` prints `Make: <error> (ignored)` and the recipe goes on.

`oscli()` runs a line with `/bin/sh -c` when `/bin/sh` exists and the line needs a shell. A line needs a shell if it has any of the characters `|&;<>()$` and backquote, backslash, double quote, single quote, `*?[]~=#{}!` or a newline, or if its first word is `cd`, `export`, `exit`, `set`, `unset`, `test`, `true`, `false`, `echo`, `.`, `exec`, `if`, `for`, `while`, `case` or `[`. Otherwise `oscli()` runs the words with `execvp()`. If the program is not on `PATH`, make does `echo`, `rm`, `mkdir`, `touch` or `cp` itself.

RISC OS names are understood in rules. A word with one dot, no slash and no `%`, whose part before the dot is one of `c`, `h`, `o`, `s`, `cpp`, `c++`, `cc`, `cxx` or `hpp`, and which names no existing file, is read as `dir/leaf`. So `c.main` means `c/main`. A suffix rule as RISC OS's `amu` writes it, such as `.c.o:`, becomes one pattern rule for the RISC OS layout and one for the Linux layout.

### 3.16 Building Mojo programs into the system

`apps/mojo/mojo.mk` builds the Mojo programs that ROSLIN ships.

1. It stages the riscos package into `out/gen/mojo/riscos`: BOX's `mojo/riscos/*.mojo`, then ROSLIN's `swi.mojo` and `declaritive.mojo` over them. BOX's `demos/*.mojo` go into `out/gen/mojo/demos`.
2. `gen_shims.py` turns BOX's `swis_*_x32.c` files into `out/gen/mojo/swis_roslin.c`, with 64-bit registers and calls through `rmj_gate()`. It accepts only lines of five known kinds, checks each gate's number against the shim's comment, and checks that every SWI that a generated module calls has a shim. `Wimp_Initialise` and `Wimp_CloseDown` are left to the hand-written shims in `mojo_swis.c`.
3. It makes `glue.a` from `mojo_rt.o`, `mojo_os.o`, `mojo_swis.o` and `swis_roslin.o`, and `lowmem.o` with `-fno-PIE`.
4. It compiles each program with `MODULAR_HOME=$(MOJO_HOME) mojo build --emit object --target-triple <t>-unknown-linux-musl`, the six `--ignore-deprecated` names, and `-I out/gen/mojo`.
5. `tools/elf-rename.py` renames `main` to `ro_main`, so that `lowmem.o` can set up a [32-bit-clean process](../glossary.md#t) first.
6. `zig c++ -static -no-pie` links the object with `lowmem.o`, `glue.a`, the DrawFile, RISC OS C and JPEG objects, `lib.a` and the Linux libraries.
7. Each program in `MOJO_PROGS` gets a generated `!Run`, which is `Run <Obey$Dir>.!RunImage`. A program in `MOJO_VDU` runs through `Run <GraphTask$Dir> <Obey$Dir>/!RunImage` instead. A program in `MOJO_APPS` is an application directory whose own files are copied beside the new `!RunImage`.
8. The Mojo compiler is fetched with `tools/get-mojo-host.sh` only when `$(MOJO_HOME)/bin/mojo` is missing.

### 3.17 The SWI back end for Mojo programs

A Mojo program calls RISC OS SWIs through `riscos.swi`. The call reaches `rmj_swi()` in `apps/mojo/mojo_os.c`, with ten 64-bit registers.

1. The X bit (&20000) is cleared from the number.
2. `mojo_os.c` answers the SWIs in its own table (section 5.4).
3. Any other SWI goes to `rmj_lib_swi()` in `apps/mojo/mojo_swis.c`. For a SWI above &05, except &06, &35, &40743 and &40761, it first tries libriscos's `swix_library_call()`.
4. When libriscos has no such SWI, `rmj_lib_swi()` answers from its own table through libriscos's typed calls. The numbers &100 to &1FF are OS_WriteI.
5. An unknown SWI gives error &1E6, `SWI &<number> is not known on ROSLIN`.

After a call through `rmj_lib_swi()`, any register whose value lies from &80000000 to &FFFFFFFF is sign-extended to 64 bits. The C flag that a SWI sets is kept, and `rmj_swi_flags()` returns it as bit 1. Until the program calls Wimp_Initialise or opens a redraw, it is in console mode, and VDU output goes as bytes to standard output.

Some RISC OS blocks hold 32-bit pointers. `mojo_os.c` copies the strings such pointers name, which are the task names of TaskManager_EnumerateTasks, into a low pool of 256 KiB below 2 GB. The pool is mapped with `MAP_FIXED_NOREPLACE`, trying from &7C000000 down to &10000000 in steps of 16 MiB. When it is full it wraps round and reuses the oldest space.

`rmj_gate()` is the entry used by the generated shims. Any error ends the program, as a SWI without the [X bit](../glossary.md#x) does. It flushes standard output, prints `<name>: <msg> (error &N)` to standard error, shows the message with libriscos's `wimp_report_error()` under the title `Error`, then calls `exit(1)`.

### 3.18 The languages' IDE

`apps/ide/ide.cpp` is one IDE for FasterBASIC, Modula-2, BCPL, Dylan, Pascal and Oberon. Each language's application runs it from its `!Run`, for example `Run <Modula2$Dir>.bin.ide -lang modula2 %*0`. The language ids are `fasterbasic` (file type &A75), `modula2` (&A7B), `bcpl` (&A76), `dylan` (&A88), `pascal` (&A89) and `oberon` (&A8A), matched without regard to case. `!ModulaIDE` is another program, [the Modula-2 IDE](M45-modulaide.md).

1. `ide -lang X [FILE]` finds its own directory from `/proc/self/exe`, calls `decl_initialise()` and makes the Declaritive Save as box (with the language's file type) and Open window.
2. It uses the font `Corpus.Medium` at 12 point, or the system font if that is missing. The window is up to 100 columns plus 40 units wide and up to 1100 units high.
3. F5 runs `run()`. The program to run is the saved file, or a scratch copy at `/tmp/ide-XXXXXX/<leaf>` made by `ro_save_path()`. For Modula-2 the leaf is the name after `MODULE`.
4. The IDE opens a pseudo-terminal of 100 by 8 with `forkpty()`. The child removes `ROSLIN_START_TOKEN`, sets `TERM=dumb` and runs `<bindir>/<prog> <path>`. The parent makes the master non-blocking and close-on-exec, and watches it with a [poll word](../glossary.md#p).
5. Output drops carriage returns and other control characters, makes backspace and delete erase, turns tabs into spaces and keeps 500 lines. The first error line (`file:N: error`, or `line N` in a line containing `rror`) moves the caret and sets the status `Error at line N`.
6. On null events the IDE calls `waitpid()`. When the child ends it drains the output and says `Finished` or `Finished, exit code N`. Escape sends `SIGTERM`.
7. F9 checks the program: it is compiled and not run, and the output pane has what the compiler says. F8 and Shift-F8 go through the errors.
8. F7 moves the run place through the output pane, GraphTask, the game pane and a Wimp task. Pascal has only the first two. Run in GraphTask or the game pane starts `<bindir>/../../!App/!RunImage <path>` with Wimp_StartTask.
9. F6 (Build for) writes a bundle for the current run place: `<dir or $HOME/Programs>/<base>-<Target>,fe6`, mode 755 (section 5.7). The targets are `Command`, `GraphTask`, `GamePane` and `Wimp task`, with spaces made underscores in the name. Pascal's and Oberon's compilers make the program themselves, and Oberon has only `Command`.
10. Ctrl-F6 builds a Modula-2 program as an application `!Name`, by the compiler's `-app`, and an Oberon program by its `app`.
11. Oberon has a language server, `oberon lsp` (`lsp.h`): mistakes are marked as they are typed, and F1 asks it.

The IDE accepts its language's file type in a DataLoad and a DataOpen, and also text files (&FFF). Modula-2 also accepts &A7C. A DataLoad of any other type says `Not a <Lang> program`. The IDE leaves a DataOpen unclaimed for a text file, and for any file while its program has unsaved changes, so that the Filer runs the file instead.

Quit, Ctrl-Q, the close icon, Message_PreQuit, New, Open, a recent program, an example and a file dropped on the window all ask the question about work that is not saved (K03, section 8.11) while the program has changes, and go on after Discard or when it is saved.

### 3.19 Other languages in `!Code`

`!Code` also edits, builds and runs files of many other languages. `build_file()` in `apps/code/engine/src/main.rs` and `lang_build_file()` in `apps/code/engine/src/langs.rs` choose what is done, and `plan()` in `src/roslin-build` gives the commands (section 3.24). Each language's F1 help and indenting live in its own file: `basic.rs`, `bcpl.rs`, `beef.rs`, `dylan.rs`, `elixir.rs`, `fbasic.rs`, `forth.rs`, `gleam.rs`, `lisp.rs`, `logo.rs`, `m2.rs`, `oberon.rs`, `python.rs`, `scheme.rs`, `smalltalk.rs` and `tcl.rs`. Most commands are `*` commands run in a task window. The [language runtimes](M08-languages.md) document specifies the commands themselves.

| Language | Build | Run |
|---|---|---|
| Lua | `*LuaJIT -p <file>` | `*LuaJIT <file>` |
| BBC BASIC (&FFB) | `*RosBas <file>`, with `-o <file>_rb` unless the name is `x/bas` or in a `bas` directory | `*BASIC -quit <file>`, or `*Filer_Run` of the application when the file is an application's program |
| Modula-2 | `*Modula2 -c <file>` | `*Modula2 <file>` |
| BCPL | `*BCPL -c <file>` | `*BCPL <file>` |
| FasterBASIC | `*FasterBASIC -c <file>` | `*FasterBASIC <file>` |
| Scheme | As Run, because there is nothing to build | `*Scheme --load <Linux path>` |
| Tcl | The engine checks the brackets itself | `*Tcl <Linux path>` |
| Forth | None. The status line says that Forth has no check of its own | `*Forth <file>` |
| Python | `!Python3`'s `python3 -c` with a `compile()` of the file, which prints `<leaf> compiles`, as a local task | `*Python3 <Linux path>` |
| Lisp | !Lisp's engine (SBCL) with `--check`, as a local task | !Lisp's engine with `--load`, as a local task |
| Smalltalk | None | `*Smalltalk <file>`. `!Smalltalk` runs it, and its Transcript and the Output tab have its output |
| Logo | The engine checks the brackets and procedures itself | `*Logo <file>`, or `*Filer_Run` of the application when the file is an application's program |
| Dylan | `*Dylan -c <Linux path>` | `*Dylan <Linux path>` |
| Oberon | `*Oberon -c <Linux path>` | `*Oberon <Linux path>` |
| Beef | `*Beef -c <Linux path>` of the file's project, or of the file | `*Beef <Linux path>` of the same |
| Pascal | `*Pascal -c <Linux path>` | `*Pascal <Linux path>` |
| Obey (&FEB) | None | `*Obey <file>` |
| Gleam (&A69) | `gleam build` in the project | `gleam run` in the project, in a process group of its own |
| Elixir (&A68) | `mix compile` in the project | `mix run main.exs`, else `mix run` |

Lisp's engine is the Linux program `Engine-<arch>` of `!Lisp` (in `$ROSLIN_APPS`, beside !Code, or in `/roslin/Apps/!Lisp`), or BOX's `.engine/Engine-<arch>` inside `/disc/Apps/!Lisp` or `/host/Apps/!Lisp`. When none exists, the status line says that `!Lisp` is not in Apps.

A file of any other language is refused with the message `Build and Run know C, Mojo, Lua, BBC BASIC, Tcl, Modula-2, BCPL, FasterBASIC, Forth, Python, Lisp, Smalltalk, Scheme, Gleam, Elixir, Logo, Dylan, Oberon, Beef, Pascal, assembler and Obey files: set the Language for this one`.

`lang_problem()` reads errors that are not in the `file:line: error:` form. A FasterBASIC error gives its own line and column. A Python traceback gives one problem for each frame, and the exception line that follows becomes the message of the last one. A BBC BASIC error `TEXT at line N` is placed at the listing line that holds BASIC line number N. A Lisp compiler note without a place is placed at line 1.

### 3.20 Documents, colouring and the view

`apps/code/engine/src/doc.rs` holds one open document: its text in a rope, the caret and selection, the undo list, the colouring, the language server's diagnostics and the edits not yet sent to the server. Every change goes through `edit()` or `edit_many()`, which change all five together.

1. The rope is changed.
2. The change goes on the undo list. A run of typing makes one undo step.
3. The colouring is marked out of date from the changed line onwards.
4. The diagnostics after the change move with the text.
5. The change is queued for the language server.

`apps/code/engine/src/syntax.rs` colours one line at a time. Each line starts in the state that the line before it ended in, such as inside a block comment, inside a string that runs on, or inside a Lua long bracket. The document keeps each line's starting state. After an edit, colouring runs from the edited line only until a line's end state matches the one it had before. The lexers for Mojo, C, C++, BBC BASIC, Lua, Tcl and Makefiles are in `syntax.rs`. The other languages' lexers are in their own files.

`Lang::of_path()` chooses the language of a file. It tries these in order.

1. The `,xxx` file type suffix: &FFB and &FD1 are BBC BASIC, &A6E is Mojo, &A6D and &A6C are Tcl, &18C is Lua, &A7B and &A7C are Modula-2, &A76 is BCPL, &ED1 is Scheme, &A75 is FasterBASIC, &A74 is Forth, &A73 is Python, &A71 is Smalltalk, &A69 is Gleam, &A68 is Elixir, &A72 is Logo, &A88 is Dylan, &A89 is Pascal, &A8A is Oberon, &A8D is Beef and &D22 is Lisp.
2. A Makefile: type &FE1, the name `makefile` or `gnumakefile` in any case, or a name ending `.mk` or `/mk`.
3. The extension, for example `.mojo`, `.c`, `.h`, `.cpp`, `.hpp`, `.bas`, `.lua`, `.tcl`, `.mod`, `.def`, `.bcl`, `.scm`, `.fbas`, `.fth`, `.py`, `.lisp`, `.st`, `.lg`, `.dylan`, `.pas`, `.bf` or `.s`. `.Mod`, with a capital, is Oberon and `.mod` is Modula-2. A `.md` file is plain text.
4. The RISC OS layout directory, for example `c`, `h`, `cpp`, `mojo`, `lua`, `py` or `st`.
5. Otherwise the file is plain text.

`apps/code/engine/src/view.rs` draws the page. Code is set in JetBrains Mono and the interface in Source Sans 3. Both fonts are built into the engine, and each glyph is rasterised once at each size and kept in a cache.

`apps/code/engine/src/devkeys.rs` holds the quick pick (Ctrl-P for files, Ctrl-Shift-O for symbols), back and forward, the line operations and the menu items to shade. Its keys follow Visual Studio Code's Linux keys wherever RISC OS leaves the key free. F12 is RISC OS's command line and Ctrl-[ is Escape, so neither is used.

### 3.21 The SDK's examples and the make porting scripts

`tools/build-sdk.sh` copies `tools/sdk/examples/` into the SDK's `examples/` directory. There is one program of each kind that `!Code` builds.

| Example | Kind |
|---|---|
| `hello.c`, `sum.cpp` | Command-line C and C++ programs |
| `window.c` | A Declaritive desktop program |
| `counter.c` | A RISC_OSLib program, built 32-bit clean |
| `gamepane.c` | A game pane program |
| `vdu.c`, `picture.mojo` | Programs that draw by VDU, run in GraphTask |
| `steps.c` | A program to step through in the debugger |
| `hello.mojo`, `twice.mojo` | Mojo programs |
| `greet/`, `stats/` | Makefile projects in the Linux layout |
| `orbits/` | A Makefile project in the RISC OS layout |
| `planets/`, `tally/` | Projects without a Makefile, in mixed and Linux layouts |

`apps/make/make.c` is generated from BOX's `*Make` source. `tools/sdk/port-make.py` turns BOX's `modules/boxtools/make.c` into a Linux program. `tools/sdk/make-riscos.py` then adds the RISC OS names in rules, `amu`'s suffix rules and the built-in `o/%` rules of section 3.15. Every replacement in both scripts is asserted, so a script run on the wrong input stops with an error.

### 3.22 Gleam and Elixir

`apps/code/engine/src/gleam.rs` and `apps/code/engine/src/elixir.rs` give `!Code` the two languages of the BEAM that ROSLIN's services are written in ([services, the firewall and the BEAM runtimes](../key/K21-services.md)).

- **Gleam.** A Gleam file has the type &A69 by its extension `.gleam` and keeps its Linux name. A directory with `gleam.toml` is a project whose main file is `src/NAME.gleam`. The language server is `gleam lsp`, started in the project. The `gleam` program is `!Gleam`'s `bin/gleam`, found through `$ROSLIN_APPS`, beside `!Code`, in `/roslin/Apps`, in the disc's and the share's `Apps`, or as `$CODE_GLEAM`, with `!Erlang` on `PATH`. A report `error: TITLE` followed by `┌─ PATH:LINE:COL` is a problem. Run is in a process group of its own, so that Stop ends the BEAM too.
- **A Gleam service.** New Gleam service (Project menu item 15) writes `gleam.toml`, `src/NAME.gleam`, `src/NAME_ffi.erl` and a `!Service` into an empty directory. Install as a service (item 16) runs `gleam export erlang-shipment` and makes `Home.Services.!Name` from the `!Service`, the files beside it and the shipment, without the sources or the build, under a name the manager does not read, and then renames it into place. `Home.Services` is the last folder of `$ROSLIN_SERVICES_DIRS`, `/home/Services` by default.
- **Elixir.** `.ex` and `.exs` are Elixir, &A68. A directory with `mix.exs` is a project whose first file is `lib/APP.ex`. Build and Run use `!Elixir`'s `mix` as the engine's child in the project. A report `error:` followed by `└─ PATH:LINE:COL`, and `** (CompileError) PATH:LINE:`, are problems. A double-click on an Elixir file runs it with `!Elixir`.

Both have colouring of their keywords, strings, comments, attributes, type or module names and operators.

### 3.23 New projects

`project` (`apps/project/project.cpp`) makes a project from a template in `Home.projects.<language>.<name>`, the folders made when they are not there. Home is `--home`'s directory, else `$ROSLIN_HOME`, else `$HOME`, else `/home`.

| Command | What it does |
|---|---|
| `project list [-t]` | The types, one line each |
| `project new <type> <name> [-t]` | Makes the project and says where |
| `project where <type> <name> [-t]` | Says where the project would be made, or why it would not |
| `project sample [-t]` | The samples, one line each |
| `project sample <lang/sample> [<name>] [-t]` | Copies a sample into a project of its own and says where |

With `-t` each answer is one line of tab-separated fields: TYPE, LANGUAGE and SUMMARY for `list`, and PATH, RISC OS NAME and the file to open for `new` and `where`. An error is one line on standard error with status 1, and a wrong command gives status 2. `*Project` runs it from a task window or an Obey file.

1. A name is a letter followed by letters, digits and `_`, at most 32 characters or the template's `maxname`. A name that is there already, in any case, is refused.
2. The templates are directories in `--templates`, else `$ROSLIN_TEMPLATES`, else `templates` beside the program, else `../share/templates` beside it (`/roslin/share/templates` on a machine). The samples are found in the same way: `--samples`, `$ROSLIN_SAMPLES`, `samples` beside the program, else `../share/samples`.
3. In every file's name and text, `{{name}}` is the name, `{{lname}}` it in lower case and `{{Name}}` it with a capital at each part between underscores. In a sprite file the sprites `!app` and `sm!app` are renamed `!lname` and `sm!lname`.
4. The project is made in a hidden folder beside its place and renamed into it, so that it is there whole or not at all.

| Type | Folder | What it starts with |
|---|---|---|
| `c-cli` | `c` | `main.c`, `greet.c`, `greet.h`, a Makefile |
| `c-wimp` | `c` | `main.c` with a Declaritive window, a Makefile, and `!Name` with `!Boot`, `!Run` and `!Sprites`. Names of at most 9 characters |
| `cpp-cli` | `cpp` | `main.cpp`, `tally.h`, `tally.cpp`, a Makefile |
| `mojo` | `mojo` | `main.mojo`, `greet.mojo`, a Makefile |
| `basic` | `basic` | `main`, BASIC as text |
| `cpp-wimp` | `cpp` | As `c-wimp`, in C++. Names of at most 9 characters |
| `cpp-glazier` | `cpp` | A desktop application whose window is drawn in `!Glazier`, for `!CppIDE`. Names of at most 9 characters |
| `cpp-boost-cli` | `cpp` | `main.cpp` on Boost: options and files |
| `cpp-service` | `cpp` | A web service on Boost.Asio, a page on port 8086, with its `!Service` |
| `c-graphtask`, `cpp-graphtask`, `mojo-graphtask`, `basic-graphtask` | the language | A program that draws with the VDU, whose place to run is GraphTask |
| `c-gamepane`, `cpp-gamepane`, `mojo-gamepane`, `basic-gamepane` | the language | A program on the game pane's canvas, whose place to run is the game pane |
| `wimpbasic`, `wimpbasic-text`, `wimpbasic-draw` | `wimpbasic` | A desktop application in BASIC, for `!WimpBASIC`: its window drawn, made by the program, or a moving drawing. Names of at most 9 characters |
| `python`, `lua`, `tcl`, `modula2`, `bcpl`, `fasterbasic`, `forth`, `lisp`, `scheme`, `smalltalk`, `dylan`, `beef`, `logo` | the language | The language's first files |
| `logo-app` | `logo` | A desktop application in Logo, for `!LogoIDE`. Names of at most 9 characters |
| `erlang` | `erlang` | A module and a Makefile |
| `oberon` | `oberon` | `Main` and `Shapes`, a module that it imports |
| `oberon-wimp` | `oberon` | `Name`, an application with documents, on the module `Wimp`. Names of at most 9 characters |
| `gleam` | `gleam` | `gleam.toml`, `src/NAME.gleam` |
| `gleam-service` | `gleam` | The Gleam service of section 3.22 |
| `elixir` | `elixir` | A mix project: `mix.exs`, `lib/NAME.ex`, `main.exs`, `test/` |

Each template's `template.conf` has the lines `language`, `summary`, `open` and `run`, and, where they are wanted, `maxname`, `maxwhy` and `names`. Each type has a README among its files.

In `!Code`, New project... (Project menu item 17, and a button at the head of the Project pane) opens one dialogue: Find, the types as tiles, the name (`hello`, or `hello2` and on when that is taken), a line that says what a name may be or, labelled Problem, why this one will not do, the folder it will be made in, Cancel and Create. The dialogue is the shell's (`newproj_spec` in `apps/rosapp`), and what it shows is the engine's (`newproj.rs`). Every change is checked by `project where`, and Create is shaded while the name will not do. An answer that comes after a later key or click changes nothing the user chose, and the dialogue opens when all of it is known. Create runs `project new`. The project made opens with its first file in front. A project named by its Linux path shows its program's leaf in the Project pane.

New from sample... (Project menu item 18, and a button in the Project pane) is the same dialogue with the title New from sample and the samples in place of the types. In both, a tile has a picture, a name, the language's badge and two lines of the summary. A click chooses one and a double-click creates it. Find leaves those whose name, language or summary has every word typed. New project... has a line that says its types are bare starts, with a button to the samples. The pictures are `!Code.Samples`, drawn by `tools/mksampleicons.py`, which stops at a sample or a type that has none. No window is wider than the screen.

### 3.24 The shared build library

`src/roslin-build` is a Rust crate that holds what ROSLIN's editors know of its compilers. `!Code` and `!NZap` are linked with it, so that a compiler is added, or a change in its messages followed, in one place. It uses only Rust's standard library and `libc`. It draws nothing, holds no document and starts nothing by itself.

| Module | What it holds |
|---|---|
| `lang` | `Lang`: each language's name, file type, file names and comment mark |
| `project` | `Project`: a project's files, its makefile or main file; the RISC OS names of its files; the templates' files; `problem()`, which reads the `path:line:col: error:` form |
| `toolchain` | The SDK, its tools and flags; the steps that compile and link a C, C++, assembler or Mojo program, alone or from its folder's sources; the kept-clean rule; the debugger's wait object |
| `languages` | For each other language, where its compiler is and how its reports are read |
| `place` | Where a program runs (task window, GraphTask, GamePane, desktop), what can run where, and `.box/code-run` |
| `plan` | `plan(action, file)`: what is done to check, build or run a file |
| `report` | `Report`: given a run's output a line at a time, the problems in it, with their files, lines and columns |

An action is Check, Build or Run. A plan is a list of acts, done in order until one fails. An act is one of two kinds:

- a `*` command, which the application runs in a task window (`*Modula2`, `*BCPL`, `*BASIC` and the other languages whose compilers are commands of the desktop's), or
- a program with its arguments and directory (clang, Mojo, `make`, Lisp's engine, `gleam`, `mix`), which the application starts itself, its input closed, and whose exit status counts.

A plan says as well what language its report is in, and the program it makes. Where nothing can be done, the answer is a sentence for the user, the same in both editors: that a C file has no `main()`, that Forth has no check of its own, that a compiler is not on the machine.

The application keeps what is its own: when to save, how output is shown, what follows a build (`!Code`'s Build for, packaging and debugger; `!NZap`'s Throwback window). `!Code`'s `compile_commands.json`, which only clangd reads, stays in `!Code`.

Decisions:

- The library is a crate and not a service. A build is started by the program whose files it reads and whose window shows it, and has that program's rights. A service would need both, for no gain.
- It was made by moving `!Code`'s own code out, first with no change to what it does, and then by joining the parts of `!Code`'s `impl Engine` that chose commands and read reports into `plan` and `report`.
- The scripts and applications a plan names are found from the application directory the caller gives, so that `!NZap` finds Lisp's engine or `!Python3` in `Apps` as `!Code` does. No plan needs a file of `!Code`'s own.
- The languages' IDE (`apps/ide`, section 3.18) is C++ and keeps its own table.

## 4. Requirements

- **M09-R01** The engine shall answer the shell's first contact with the lines `hello code 0.1` and `throwback on`.
- **M09-R02** The engine shall mark descriptors 3 and 4 close-on-exec before it starts any child.
- **M09-R03** The engine shall do its timed work when 100 ms pass with no event.
- **M09-R04** The engine shall run at most one task at a time, and shall refuse another with a message that names the running one.
- **M09-R05** The engine shall start each language server at most once for each language.
- **M09-R06** The engine shall queue requests to a language server until the server has answered `initialize`.
- **M09-R07** The engine shall drop published diagnostics whose version differs from the document's.
- **M09-R08** The engine shall ignore a semantic-token answer while the document has edits not yet sent.
- **M09-R09** The engine shall write nothing in a directory that is inside the SDK or cannot be written.
- **M09-R10** The engine shall build a single source in a kept-clean directory into `/tmp/roslin-code-<pid>/built`.
- **M09-R11** The engine shall refuse to build a project whose root is kept clean, and shall show the reason in the Output tab.
- **M09-R12** The engine shall write `compile_commands.json` only when its content changes or it is absent, and `.clang-format` only when no `.clang-format` or `_clang-format` lies above the file.
- **M09-R13** The engine shall list its build products in `.git/info/exclude` and never in a committed file.
- **M09-R14** The engine shall start build, Git and run children with standard input that cannot prompt.
- **M09-R15** The engine shall mark a task as failed when the child's exit status is not 0, whether or not any output line parsed as an error.
- **M09-R16** The engine shall parse compiler lines of the form `path:line[:col]: error|fatal error|warning: message` into problems.
- **M09-R17** The engine shall make relative file names in a `make` run's output absolute, against the directory make ran in, when the file exists.
- **M09-R18** The engine shall take throwback messages from other tasks as problems, skipping entries of negative severity and duplicates.
- **M09-R19** The engine shall keep the chosen run place of a project in `<root>/.box/code-run`.
- **M09-R20** The engine shall run a program that its place cannot run in the task window, with a note.
- **M09-R21** The engine shall refuse Build for on a file of a Makefile project.
- **M09-R22** A debug build shall carry the wait object, which shall hold the program before `main()` until it is traced or 30 s pass.
- **M09-R23** The wait object shall take the wait file only when it names the program's own canonical path, and shall remove it before writing `waiting`.
- **M09-R24** The engine shall stop waiting for a debugged program's pid after 60 s.
- **M09-R25** Attach to a program shall list only processes of the engine's own user id, excluding system paths.
- **M09-R26** The engine shall remove its directory `/tmp/roslin-code-<pid>` when it ends.
- **M09-R27** Only the last engine holding the shared Mojo cache shall remove it.
- **M09-R28** `Engine --mojo` shall exit with 0 on success, the failing step's status on a step failure, 1 on an error, 2 on bad arguments and 130 when a step ends on a signal.
- **M09-R29** The engine shall write `$ROSLIN_HOME/CodeState.json` only when `$ROSLIN_HOME/CodeState` exists as it starts.
- **M09-R30** `make` shall start every error message except the interrupt's `Escape` with `Make: `, and shall exit with 2 on failure and 0 otherwise.
- **M09-R31** `make` shall keep the first error it meets, even under `-k`.
- **M09-R32** `make` shall run recipe lines one at a time, and shall accept and ignore `-j`.
- **M09-R33** `make` shall run `echo`, `rm`, `mkdir`, `touch` and `cp` itself when `PATH` has no program of the name.
- **M09-R34** `make` shall refuse the directives `define`, `undefine` and `vpath` with an error.
- **M09-R35** `make` shall read the RISC OS names of section 3.15 as the files in the matching directories.
- **M09-R36** `make` shall stop at an interrupt even under `-k` or a `-` prefix.
- **M09-R37** `!Git`'s `!Boot` and `!Run` shall set `Alias$Git` so that `*Git` runs `<Git$Dir>.bin.boxgit` with the command's arguments.
- **M09-R38** The Mojo back end shall answer an unknown SWI with error &1E6.
- **M09-R39** The Mojo back end shall keep strings named by 32-bit block pointers in memory below 2 GB.
- **M09-R40** A SWI called through `rmj_gate()` that fails shall report the error and end the program with status 1.
- **M09-R41** `gen_shims.py` shall stop with an error on any line it does not recognise or any SWI that has no shim.
- **M09-R42** `get-mojo-host.sh` shall refuse a Mojo compiler or `std.mojoc` whose SHA-256 sum differs from the pinned one.
- **M09-R43** The IDE shall remove `ROSLIN_START_TOKEN` from the environment of the program it runs.
- **M09-R44** The IDE shall keep at most 500 lines of a run's output.
- **M09-R45** The SDK's compiler wrapper shall add `-g -O0` when `ROSLIN_DEBUG_BUILD` is set, not empty and not `0`.
- **M09-R46** The engine shall refuse Build and Run of a file whose language it cannot build or run, with a message that lists the languages it can.
- **M09-R47** After an edit, the engine shall colour lines again from the edited line until a line ends in the same lexer state as before the edit.
- **M09-R48** The engine shall give each change to a document's text to the rope, the undo list, the colouring, the diagnostics and the language server queue together.
- **M09-R49** `project new` shall make a project whole or not at all.
- **M09-R50** `project` shall refuse a name that is not a letter followed by letters, digits and `_`, that is longer than the template allows, or that names a project already there in any case.
- **M09-R51** `project` shall never write outside `Home.projects.<language>`.
- **M09-R52** The New project dialogue shall show the folder and the problem that `project where` gives for the type and name now chosen.
- **M09-R53** Stop shall end a Gleam or Elixir run's whole process group.
- **M09-R54** Install as a service shall put the service in place only once it is whole.
- **M09-R55** When a rename changes files, the engine shall name each in the Output relative to the project's folder when it is in the project; otherwise by its RISC OS name (a tab's own, or one found from a tab in a folder above the file); a file in Home whose only name is its Linux path (as a dropped file's is) by its name in Home, `Home.projects.x.Main`; any other by its path.
- **M09-R56** When the tab shown changes, or whether it has changes not saved changes, the engine shall send `tabmodified` for that tab, besides `modified` for all the tabs (K14-R27).
- **M09-R57** When F5 is pressed on a Beef file and `lldb-dap` exists, the engine shall build the program with debug information (`*Beef -build -debug`, of the file's project if it is in one) and, when it is built, launch it under `lldb-dap` with the breakpoints set; where `lldb-dap` does not exist, it shall run the program and say why.
- **M09-R58** When `newbf build` is given `-g`, it shall write DWARF for the program's own files (a compile unit, a subprogram for each method and closure, a line for each instruction, and each local and parameter with its type) and make the code at LLVM's lowest optimisation; without `-g`, the object shall be made as before (docs/NEWBF.md "Debug information").
- **M09-R59** When !BeefIDE's Debug (Ctrl-F5) is chosen, it shall build the program as `*Beef -build -debug` and run it under `lldb-dap` through the IDEs' shared client; while the program is stopped, it shall mark and show the line, list the calls and the variables in the foot's Debug tab, and take F10, F11, Shift-F11, F5, Shift-F9 and Shift-F5 as !CppIDE does (docs/BEEFIDE.md stage 5).
- **M09-R60** When `rosbas check` is given a BASIC program, it shall write its errors, warnings, procedures, windows, controls and joined events with their files and lines, shall warn of each PROC and FN that is called and not defined, and shall make no file; when it is given `--text COPY`, it shall read the program from COPY and name it as the file (docs/WIMPBASIC.md 10).
- **M09-R61** When typing in !WimpBASIC stops for half a second, it shall check the program as it is in the editor, and list what is wrong in Problems and under its line.
- **M09-R62** When Run (F5) is chosen in !WimpBASIC, it shall save every file, check the program, build `!RunImage` if a file it is made from is newer, and run the application; if the check finds an error, it shall start nothing.
- **M09-R63** If a program run by !WimpBASIC ends with an error, then it shall show the error in Problems at its file and line, and F8 shall put the caret there.
- **M09-R64** When a drawn window is saved in !WimpBASIC, it shall give the program an empty procedure for each event that has none, and rename in the program each control, event and window that was renamed, as one change that Undo takes back; it shall delete no procedure.
- **M09-R65** When `rosbas compile` or `rbc` is given `--debug`, the program made shall be able to stop before each statement; where `ROSBAS_DEBUG` names no socket and there is no `IMAGE.debug` file, it shall run as a program made without `--debug` does.
- **M09-R66** When `roslin-dap` is asked to launch a program with the language `basic`, it shall stop the program at breakpoints, steps, pauses and errors that nothing catches, and shall give the calls, and each call's variables under their BASIC names, on either processor and without lldb.
- **M09-R67** When Debug (Ctrl-F5) is chosen in !WimpBASIC, it shall save every file, check the program, build it with `--debug` apart from `!RunImage`, and run it under `roslin-dap` through the IDEs' shared client; while the program is stopped, it shall mark and show the line, list the calls and the variables in the foot's Debug tab, and take F10, F11, Shift-F11, F5, Shift-F9 and Shift-F5 (docs/WIMPBASIC.md 10).
- **M09-R68** If a program debugged by !WimpBASIC comes to an error that nothing catches, then it shall stop at that line with its variables shown, and the error shall be a row of Problems.
- **M09-R70** `!Code` and `!NZap` shall take every compiler's command, arguments and form of report from `roslin-build`, and neither shall hold any of its own.
- **M09-R71** `roslin-build` shall start no program and write no file when it makes a plan, except the shadow directory of a RISC OS layout's headers and the makefile-less build's exclusions that `!Code` has always written.
- **M09-R72** When a plan cannot be made, `roslin-build` shall answer with a sentence that says why, for the user to read.
- **M09-R73** `Report` shall give each problem once, in the order of the output, with the line of the output it came from.

## 5. Interfaces

### 5.1 The engine protocol

The engine speaks the ROSAPPS line protocol on descriptor 3, described in [ROSAPPS](../key/K14-rosapps.md#5-interfaces-provided). The lines below are those `!Code`'s engine uses.

From the shell to the engine:

| Line | Meaning |
|---|---|
| `new`, `sample` | Open an empty tab |
| `open LPATH\|RPATH\|TYPE` | Open a file, or a project when it is a directory or TYPE is &1000 or &2000 |
| `save ...`, `export EXT PATH` | Save the front document, or export it |
| `page W H PPMM100 OFFSET` | Map the page buffer of descriptor 4. The zoom is PPMM100 / 100 / 3.54 |
| `view SX SY`, `shown` | The window's scroll offsets. The shell has shown the last page |
| `press X Y MODS`, `drag X Y`, `release`, `dclick X Y`, `menuat X Y` | Pointer input, in view pixels |
| `key CODE MODS` | A key, with RISC OS key codes |
| `action NAME`, `menu I S`, `prop NAME VALUE`, `answer ID TEXT` | A palette action, a menu choice, a property, an answer to a question |
| `paste`, `pastechunk TEXT`, `pasteend`, `clipget` | The clipboard |
| `printpage N DPI PATH` | Print one page |
| `taskout N\|TEXT`, `taskend N`, `taskfail N` | A task's output, its end, and a status that is not 0 |
| `debugreply TEXT` | A reply to BOX's debugger path |
| `throwback start\|processing F\|file F\|error LINE SEV TEXT\|end` | A relayed throwback message |
| `keepcopy PATH`, `recover PATH` | Write the tabs that are not saved to a file, and put them back from it (docs/UNSAVED.md) |
| `snapshot PATH` | Write the current view as a sprite file |
| `quit` | End the engine |

From the engine to the shell:

| Line | Meaning |
|---|---|
| `hello code 0.1`, `throwback on` | Sent at start |
| `doc`, `extent`, `scrollto`, `tab`, `modified`, `saved` | The documents and the view |
| `saveheld` | A save is held until a question about the file's characters is answered |
| `error TEXT`, `note TEXT` | Messages |
| `ask ID\|TITLE\|PROMPT\|DEFAULT` | A question; the answer returns as `answer` |
| `props`, `inspect` | The property and inspector panes |
| `damage X0 Y0 X1 Y1` | A part of the page changed |
| `claim`, `wantpaste`, `clip`, `clipend` | The clipboard |
| `printpage N TOTAL` | A printed page |
| `shaded name=0\|1 ...` | Which palette actions are shaded, sent only when it changes |
| `menustate M.I ...` | The menu items to shade |
| `tick M I 0\|1` | Ticks or clears a menu item, such as the chosen run place |
| `menuhelp M.I\|TEXT` | The help text of a menu item |
| `debug COMMAND` | A command for BOX's debugger path |
| `task N\|COMMAND` | Run a `*` command in a task window |
| `taskstop N`, `taskin N\|TEXT` | Stop a task, or type into it |
| `kept`, `notkept WHY`, `recovered N` | The answers to `keepcopy` and `recover` |

The page on descriptor 4 is a sprite area of 32 bpp RGBA pixels, top row first, at the offset that `page` gives. The engine draws only the part of the document that the window shows.

### 5.2 Keys, menus and palette actions

The main keys are as follows. Key codes are RISC OS's.

| Key | Code | Action |
|---|---|---|
| F1 | &181 | Hover information, or evaluate while debugging |
| F2 | &182 | Rename |
| F3, Shift-F3, Ctrl-F3 | &183, &193, &1A3 | Find, and search the project |
| F4, Shift-F4 | &184, &194 | Definition, references |
| Ctrl-F4 | &1A4 | Switch between source and header |
| F5, Shift-F5, Ctrl-F5 | &185, &195, &1A5 | Debug go, debug stop, Run |
| F6, Shift-F6, Ctrl-F6 | &186, &196, &1A6 | Pause, Build for where Run runs, Build for the desktop |
| F7 | &187 | Next run place |
| Ctrl-F7, Ctrl-Shift-F7 | &1A7, &1B7 | Next and previous change since the last commit |
| F8, Shift-F8, Ctrl-F8 | &188, &198, &1A8 | Next and previous problem, quick fix |
| F9 | &189 | Breakpoint |
| F10, F11, Shift-F11 | &1CA, &1CB, &1DB | Step over, step in, step out |

Other keys follow common editors: Ctrl-Space for completion (Shift for signature help), Ctrl-Shift-B to build, Ctrl-G to go to a line, Ctrl-P for files, Ctrl-Shift-O for symbols, Ctrl-W to close a tab, Ctrl-/ to comment, the Ctrl-K chord (C and U comment, S saves all), Alt-Left and Alt-Right for back and forward, Alt-Up and Alt-Down to move lines, and Ctrl-Shift-F to format. Escape stops a run.

The menus are Code (3), Tabs (4), Project (5), Debug (6) and Git (7).

| Menu | Items |
|---|---|
| Code | BOX's, and 15 Search project, 16 Fold or unfold, 17 Fold all, 18 Unfold all |
| Project | 0 Build, 1 Run, 2 Build -B, 3 Clean, 4 Stop, 5 next problem, 6 previous problem, 7 Flags, 8 build file, 9 run file, 10 Run in Task, 11 Run in GraphTask, 12 Run in GamePane, 13 Build for the desktop, 14 Build for where Run runs, 15 New Gleam service, 16 Install as a service, 17 New project..., 18 New from sample..., 19 Deploy to Apps, 20 Run on the desktop |
| Debug | 0 and 1 go, 2 over, 3 into, 4 out, 5 stop, 6 breakpoint, 7 clear, 8 condition..., 9 watch..., 10 attach... |
| Git | 0 status, 1 diff, 2 log (`-n 30`), 3 commit, 4 commit all, 5 pull, 6 push, 7 fetch, 8 new branch, 9 switch, 10 clone, 11 init, 12 next change, 13 previous change, 14 revert change, 15 show changes |

These are the engine's numbers. The window's Project menu shows New and Open recent first, and the engine turns its places into these numbers. Code items 15 to 18, Project items 13 to 20, Debug items 8 to 10 and Git items 12 to 15 are ROSLIN's own. `tools/rosapp-config.py` adds them through `ROSLIN_MENU_ITEMS`, and puts them in order with `ROSLIN_MENU_AFTER` and `ROSLIN_MENU_FIRST`.

The palette actions `rs_build`, `rs_run`, `rs_stop`, `rs_debug`, `rs_continue`, `rs_stepover`, `rs_stepinto`, `rs_stepout`, `rs_debugstop`, `rs_breakpoint` and `rs_nexterror` map to menu entries. `rs_undo`, `rs_redo`, `rs_cut`, `rs_copy` and `rs_paste` are the editing actions.

### 5.3 Command-line programs

| Program | Usage | Notes |
|---|---|---|
| `make` | `make [-f FILE] [-C DIR] [-n] [-k] [-B] [-s] [-j N] [--no-print-directory] [VAR=VAL]... [TARGET]...` | Exit 0 or 2. RISC OS error number &C0128, and 17 for Escape |
| `Engine-<arch> --mojo` | `--mojo SRC [-o PROG]` | Section 3.13 |
| `*Git` | `*Git [-C <directory>] <command> [options]` | `!Git` sets `Alias$Git` to `Run <Git$Dir>.bin.boxgit %*0`. `libriscos/boxtools.cpp` also has a `*Git`, which runs `$CODE_GIT`, the SDK's `usr/bin/git`, or the first `boxgit` it finds in `!Git` |
| `ide` | `ide -lang fasterbasic\|modula2\|bcpl\|dylan\|pascal\|oberon [FILE]` | `IDE$Dump` names a state file |
| `project`, `*Project` | `project list\|new\|where\|sample ...` | Section 3.23 |
| SDK `clang` and others | As clang | Section 5.6 |

`make`'s built-in variables are `CC` (`cc`), `CXX` (`clang++`), `MOJO` (`mojo`), `AR` (`ar`), `RM` (`rm -f`), the empty `CFLAGS`, `CXXFLAGS`, `CPPFLAGS`, `LDFLAGS` and `LDLIBS`, `MAKE` (this program with the same `-n`, `-k`, `-B` and `-s`), `SDK` (the SDK directory) and `TRIPLE` (the compilers' target, for example `x86_64-unknown-linux-musl`).

Its built-in rules are these.

| Target | Prerequisite | Recipe |
|---|---|---|
| `%.o` | `%.c` | `$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@` |
| `%.o` | `%.cpp` | `$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@` |
| `%.o` | `%.cc` | `$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@` |
| `o/%` | `c/%` | `$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@` |
| `o/%` | `cpp/%` | `$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@` |
| `o/%` | `c++/%` | `$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@` |

It understands `=`, `:=`, `::=`, `?=` and `+=`, `override` and `export`, `unexport`, references in `$()` and `${}`, substitution references, the automatic variables including `$(@D)` and `$(@F)`, the conditionals `ifeq`, `ifneq`, `ifdef`, `ifndef`, `else` and `endif`, `include` and `-include`, `.PHONY` and `.DEFAULT_GOAL`. Its functions are `subst`, `patsubst`, `strip`, `findstring`, `filter`, `filter-out`, `sort`, `word`, `words`, `wordlist`, `firstword`, `lastword`, `dir`, `notdir`, `suffix`, `basename`, `addsuffix`, `addprefix`, `join`, `wildcard`, `foreach`, `if`, `or`, `and`, `shell`, `error`, `warning` and `info`.

### 5.4 The Mojo modules and C interface

`riscos.swi` (`apps/mojo/riscos/swi.mojo`) provides:

- Memory: `alloc`, `free`, `addr`, `ptr`, `words`, `peek`, `poke` (32-bit words), `peek_byte`, `poke_byte`, `put_string`, `get_string` (up to the first byte below 32, at most 4096 bytes by default), `string_at` and `copy_string`.
- `struct Regs`: R0 to R9, each a 64-bit `Int`, with `unsigned`, `set_string` (a copy freed with the `Regs`), `string` and `block`.
- `struct Buffer`: memory of the asked size plus 4 bytes, with `word`, `set_word`, `byte`, `set_byte`, `string` and `set_string`, freed late through a ring of 32.
- Calls: `swi_x` (returns the error block's address, or 0), `swi` (raises `Error(text)`), `swi_fast` (R0 to R4, no results), `number_of`, `name_of`, and `call(number or name, *args)`.
- State: `carry_set()`, `last_error_number()` and `generate_error(message, number)`.

`riscos.declaritive` (`apps/mojo/riscos/declaritive.mojo`) provides `App(name)` with `window(spec)`, `poll()`, `close_down()` and `running`; `Window` with `set`, `set_number`, `get`, `get_number`, `patch`, `update`, `open` and `close`; `Event` with `kind`, `window`, `name`, `id`, `value` and `number`; `report(message)`; and the event kinds below. `App.running` becomes false on a QUIT event, and on the CLOSE of the last open window unless a window spec names `iconbar`. It is a front to [Declaritive](../key/K13-declaritive.md).

| Kind | Value | Kind | Value |
|---|---|---|---|
| NONE | 0 | TICK | 9 |
| CLICK | 1 | KEY | 10 |
| CHANGE | 2 | CANVAS | 11 |
| SUBMIT | 3 | POINTER | 12 |
| MENU | 4 | RESIZE | 13 |
| CLOSE | 5 | SAVE | 14 |
| ICONBAR | 6 | PASTE | 15 |
| QUIT | 7 | | |
| DROP | 8 | | |

The C functions under the Mojo modules are:

- In `mojo_os.c`: `rmj_alloc`, `rmj_free`, `rmj_free_later`, `rmj_swi(number, reg *)`, `rmj_swi5`, `rmj_gate(number, name, reg *)`, `rmj_swi_error`, `rmj_swi_set_error`, `rmj_swi_flags`, and `rmj_decl_initialise`, `closedown`, `create`, `delete`, `open`, `close`, `set`, `get`, `update`, `patch` and `poll`.
- In `mojo_swis.c`: `rmj_lib_swi`, `rmj_lib_name`, `rmj_lib_number`, `os_write0`, `os_writec`, `rostrt_alloc`, and the hand-written Wimp_Initialise and Wimp_CloseDown shims.
- In `mojo_rt.c`: the compiler runtime `KGEN_CompilerRT_*` (`GetOrCreateGlobal`, `SetArgV`, `PrintStackTraceOnFault`, `DestroyGlobals`, `GetStackTrace`, the `AsyncRT_*CPUDevice` calls, `AlignedAlloc`, `AlignedFree` and `fprintf`) over musl.

`rmj_decl_poll()` fills ten output words: the kind, the window, pointers to the name, the id and the value, the number, x, y, the mask and the idle time in ms.

`mojo_os.c` answers these SWIs itself.

| SWI | Number | Answer |
|---|---|---|
| ROSApps_LinuxPath | &C0206 | The Linux path of a RISC OS name |
| Declaritive_Find, Declaritive_Open | &C038E, &C0384 | Declaritive calls |
| OS_ReadModeVariable | &35 | The desktop screen at 32 bpp, eig 1, width/2 by height/2 pixels. An unknown variable sets C |
| OS_SWINumberToString, OS_SWINumberFromString | &38, &39 | Name conversion with the X bit &20000. An unknown number gives `User` |
| OS_ReadMonotonicTime | &42 | Centiseconds, sign-extended |
| OS_ReadMemMapInfo | &51 | R0 the page size, R1 the number of pages of memory |
| OS_ReadDynamicArea | &5C | Area 6 only, from `MemAvailable` in `/proc/meminfo`. Others give &1E6 `Unknown dynamic area` |
| Wimp_ReportError | &400DF | Through libriscos |
| TaskManager_EnumerateTasks | &42681 | 16 bytes a task, at most 64 a call, names copied below 2 GB |

`mojo_swis.c` answers, through libriscos, a set of Wimp SWIs between &400C0 and &400FD (Wimp_AddMessages and Wimp_RemoveMessages do nothing, and a successful Wimp_Initialise ends console mode), the Hourglass SWIs &406C0 to &406C4, OS_WriteC, OS_Write0, OS_NewLine, OS_ReadC, OS_CLI, OS_Byte, OS_Word, OS_GetEnv, OS_Exit, OS_ReadVarVal, OS_SetVarVal, OS_GSTrans, OS_GenerateError, OS_ReadVduVariables, OS_Plot, OS_WriteN, OS_WriteI (&100 to &1FF), ColourTrans &40743 and &40761, OS_File, OS_Args, OS_BGet, OS_BPut, OS_GBPB, OS_Find, OS_FSControl, Font &40081, &40082, &40088, &40089, &40091 and &400A1, MessageTrans &41500, &41501, &41502, &41504, &41506 and &41507, and TaskManager_TaskNameFromHandle &42680.

Some of these behave as follows.

- In console mode, OS_Byte 19 waits 20 ms, except under GraphTask, which waits itself.
- In console mode, OS_Byte 129 with a time polls standard input for one key within that time. A key scan (R2 = 255) goes to libriscos.
- OS_GetEnv builds the command line from `/proc/self/cmdline`.
- OS_Exit uses R2 as the exit status when R1 is `ABEX` (&58454241), and 0 otherwise.

`mojo_rt.c` keeps compiler globals keyed by a 64-bit hash, created and constructed under a mutex. It ignores a global's destructor.

### 5.5 The `!Code` and `!Git` directories

`out/<t>/!Code` holds `!RunImage` (the shell), `Engine-<arch>`, `clangd-<arch>`, `mojo-lsp-server-<arch>`, `SDK/include` (`riscos_*.h`, `decl.h`, `declaritive.h`, `gpcanvas.h`, `gpblock.h`, `riscosc/kernel.h` and `riscosc/swis.h`) and `SDK/<arch>/mojo_rt.o`. An optional file `lsp-log` beside the engine turns on the LSP log.

`out/<t>/!Git` holds `bin/boxgit`, `!Boot,feb`, `!Run,feb` and `!Sprites,ff9`. The sprites are made by `tools/mklangsprites.py` from the Wimp's sprites. `!Boot` sets `Git$Dir`, `Alias$Git` and the icon sprites. `!Run` does the same and then opens `TaskWindow -name Git`, a task window at the `*` prompt.

### 5.6 The SDK tool wrapper

`tools/sdk/llvm-name.c` is one program. `tools/build-sdk.sh` installs it as `usr/bin/clang` and hard-links it under the other SDK tool names: `clang++`, `cc`, `c++`, `clang-cpp`, `ld.lld` and `ld`. The wrapper is needed because BOX's multicall `llvm` runs itself again by its own path, so `llvm` itself cannot be linked under the tool names. The program finds its own path from `/proc/self/exe` and runs the `llvm` beside it under its own leaf name. `c++` runs as `clang++`.

- `-throwback` or `-Throwback` is removed, and the command is run again under the `throwback` program beside it, so that errors go to an editor by throwback.
- For an extensionless source in a RISC OS layout directory, a compiler name adds `-x c` (for `c`) or `-x c++` (for `cpp`, `c++`, `cxx` and `cc`) before the source and `-x none` before the next input file. When an `h` directory lies beside the source's directory, it adds `-I /tmp/boxtools-h/<h path>`, and makes the header shadows there with mode 0777. Each shadow is a symbolic link with a `,xxx` suffix dropped and `.h` added.
- It maps a RISC OS name such as `o.main` or `c.main` to `o/main` or `c/main` when no file has the dotted name and the directory exists.
- When `ROSLIN_DEBUG_BUILD` is set, not empty and not `0`, a compiler name (`clang*`, `cc` or `c++`) appends `-g -O0`, so that the flags win over a Makefile's `-O`.

### 5.7 The bundle format

The IDE's Build for writes a file of type &FE6 with this layout.

| Part | Contents |
|---|---|
| Language program | The compiler or runner, copied from `<bindir>` |
| Source | The program's text |
| Library entries | For each file under `<bindir>/../lib`, sorted: the path, a NUL, a 64-bit little-endian length, then the bytes |
| Trailer | 94 bytes: `char leaf[64]`, `u32` target, `u64` source length, `u64` library length, all little-endian, then the 10 bytes `ROSLINRUN2` |

The trailer size is `BUNDLE_TRAILER2` in `apps/langs/bundle.h`.

### 5.8 What the component uses

| From | What |
|---|---|
| [ROSAPPS](../key/K14-rosapps.md) | The shell as `!Code`'s `!RunImage`: the engine's start with descriptors 3 and 4, keys, menus, questions, `task` in task windows, the throwback relay; the AppConfig from BOX's `!Code/Code.mojo` through `tools/rosapp-config.py`; the `rosapps-engine` and `rosapps-picture` crates |
| [TaskWindow and Throwback](M05-taskwindow-throwback.md) | Task windows for Run and `*Git`; the throwback program and the DDEUtils messages |
| [GraphTask](M06-graphtask.md) | Running a program with its standard output as a VDU stream |
| [The game pane](M07-gamepane.md) | `!GamePane`'s `!RunImage PROG`; `gpcanvas.h` and `gpblock.h` in the SDK |
| [The Wimp client](../key/K03-libriscos-wimp.md) | The typed Wimp calls used by `ide.cpp`, `mojo_os.c` and `mojo_swis.c` |
| [The OS layer](../key/K04-libriscos-os.md) | `os_cli`, `os_read_var`, `ro_host_path`, `ro_host_file`, `ro_save_path`, `ro_leaf_name`, `rosapps_linux_path`; `*CC`, `*C++`, `*Make`, `*Git` and `*Mojo` in `libriscos/boxtools.cpp`; `lowmem.c` |
| [The SWI layer](../key/K05-swi-layer.md) | `swix_builtin`, `swix_library_call`, `swix_fail` and the VDU helpers used by `mojo_swis.c` |
| [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md) | The `wb_*` block readers, `so_byte`, `so_word` |
| [Graphics SWIs](../key/K07-swi-graphics.md) | Fonts, ColourTrans, sprites, DrawFile and JPEG, linked into Mojo programs |
| [System SWIs](../key/K08-swi-system.md) | FileSwitch, MessageTrans, TaskManager and the system variable calls |
| [RISC_OSLib](../key/K09-risc-oslib.md) | The library, headers, `lowmem.o` and `rlib.mk` staged in the SDK |
| [Declaritive](../key/K13-declaritive.md) | The IDE's Open and Save boxes and clipboard; the back end of `riscos.declaritive` |
| [Build and test](../key/K20-build-test.md) | `tools/build-sdk.sh`, the image and update scripts, the gate and `tests/suites.tab`, the icon and sprite tools, `tools/elf-rename.py`, the zig 0.15 cross toolchain |
| [Language runtimes](M08-languages.md) | `*Python3`, `*LuaJIT`, `*Tcl`, `*Scheme`, Lisp, `*Smalltalk`; the compilers behind the IDE and `bundle.h` |
| [BBC BASIC](../key/K15-bbc-basic.md) | `*BASIC -quit` for Run and `*RosBas` for Build of &FFB files |
| BOX | Pinned prebuilt toolchains (clang 22.1.2, clangd, libc++, Mojo, `mojo-lsp-server`, libgit2 1.9.7, OpenSSL, the LLVM sources), `ports/git/boxgit.c`, the `mojo/riscos` package and the `swis_*_x32.c` shims |
| Linux | `fork`, `exec`, pipes, `forkpty`, `flock`, `prctl(PR_SET_PTRACER)`, `/proc/self/exe`, `/proc/self/status`, `/proc/<pid>/exe`, `ptrace` through `lldb-server`, `mmap` with `MAP_FIXED_NOREPLACE`, `/proc/meminfo` |

## 6. Configuration and files

### 6.1 Environment variables

| Variable | Read by | Effect |
|---|---|---|
| `ROSLIN_SDK` | Engine, `make` | Names the SDK. Otherwise `/roslin/sdk` is used if it holds `usr/bin/clang` |
| `ROSLIN_HOME` | Engine | Holds the state file, the default clone folder, and the excluded `bin/` for Attach |
| `MODULAR_HOME`, `MODULAR_CACHE_DIR` | Engine, Mojo | Mojo's configuration and cache. The engine sets them when they are unset |
| `CODE_CC`, `CODE_MOJO` | Engine | The C and Mojo compilers |
| `CODE_CLANGD`, `CODE_MOJO_LSP` | Engine | The language servers |
| `CODE_GLEAM`, `CODE_NEWBF`, `CODE_OBERON`, `CODE_MODULA2`, `CODE_DYLAN`, `CODE_MIX` | Engine | The languages' own programs |
| `CODE_GIT`, `CODE_LLDB_DAP`, `CODE_ROSLIN_DAP` | Engine | boxgit, `lldb-dap` and `roslin-dap` |
| `ROSLIN_DEBUG_SOCK` | `!GraphTask`, `!GamePane` | The engine's socket, set for a program run in them (section 3.7) |
| `CODE_LSP_LOG` | Engine | A file for the LSP log. Each message is cut to 2000 bytes |
| `CODE_MAKE_LOCAL` | Engine | Runs `make` as a local task even without an SDK |
| `CODE_THROWBACK_TRACE` | Engine | Traces throwback to standard error |
| `CODE_DEBUG_DIR` | Wait object | The directory to look in for `wait` |
| `ROSLIN_DEBUG_BUILD` | SDK wrapper | Appends `-g -O0`. The engine sets it around a Makefile debug build |
| `LLDB_DEBUGSERVER_PATH` | `lldb-dap` | Set by the engine to the SDK's `lldb-server` |
| `ROSLIN_CODE_ENGINE`, `Code$Dir` | `*Mojo` | Where the engine is found |
| `IDE$Dump` | IDE | A file for the IDE's state |
| `MOJO_HOME`, `MOJO_BAZEL_BIN`, `MOJO_STD` | `get-mojo-host.sh` | Where the Mac Mojo compiler goes and comes from |
| `MAKETEST_FORK_FAILS` | `tests/maketest.c` | Makes the test's fork fail |

### 6.2 Files

| Path | Written by | Purpose |
|---|---|---|
| `/tmp/roslin-code-<pid>/` | Engine | `built/`, `wait`, `waiting`, `waiting.new`, `dbgwait.c`, `dbgwait-<arch>.o` and the socket `chan.sock` |
| `$TMPDIR/roslin-code-<pid>/modular.cfg` | Engine | Mojo's configuration for an SDK that is not `/roslin/sdk` |
| `$TMPDIR/roslin-mojo-cache` | Mojo, shared by engines | Mojo's build cache (section 3.14) |
| `/tmp/boxtools-h/` | Engine, `*CC`, SDK wrapper | Header shadows, shared |
| `/tmp/ide-XXXXXX/` | IDE | A scratch copy of an unsaved program |
| `<root>/.box/code-run` | Engine | The project's run place |
| `<root>/.box/code-debug` | User | The program to debug in a Makefile project |
| `<root>/o/` | Engine | Objects of a project without a Makefile |
| `<root>/compile_commands.json`, `.clang-format` | Engine | Compile database and format style |
| `<repo>/.git/info/exclude` | Engine | Build products kept out of Git |
| `/home/.roslin-debug` | Installation | Separate debugging data, added to lldb's search paths when it holds `.build-id` |
| `$ROSLIN_HOME/CodeState.json` | Engine | The state file, when `$ROSLIN_HOME/CodeState` exists |
| `!Code/lsp-log` | Engine | The LSP log, when this file exists beside the engine |

### 6.3 The state file

The state file is JSON. After every event and every timeout, the engine makes the state again, and when it differs from what was last written, it writes it to `CodeState.json.new` and renames that into place. Its keys are `tabs`, `active`, `popup`, `servers`, `run_in`, `flash`, `build`, `pid`, `task`, `problems`, `output`, `project`, `debug`, `channel`, `menus`, `asks`, `switches`, `newproj`, `pane`, `search`, `marks`, `recent`, `folds`, `filling` and `git`.

- `active` holds `title`, `path`, `lang`, `modified`, `caret` (`line`, `col`), `text` (only when under 65536 bytes), `diags`, `semantic` (`count` and at most 400 `tokens`) and `server`.
- `output` holds the last 6000 bytes of the Output tab.
- `project` holds `root`, `main`, `lang` and `makefile`.
- `git` holds `root`, `branch` and `changes`.
- `switches` holds the last 16 tab switches.

The IDE's `IDE$Dump` file holds the lines `LANG`, `FILE`, `CARET l c`, `RUNNING`, `ERROR`, `STATUS`, `RUNIN`, `BUILT`, `SEL` (with newlines shown as `|`), `CLIP n` and `PASTED n`, then `TEXT` and the text, then `OUTPUT` and the output lines. It is written to a `.new` file and renamed.

### 6.4 New project templates

The Project pane's older New project row writes a project in place in a directory with no Makefile. The templates of [new projects](#323-new-projects) are separate. `project.rs` writes these files for the older row.

| Kind | Files |
|---|---|
| C | `Makefile,fe1`, `main.c`, `greet.h`, `greet.c` |
| Mojo | `Makefile,fe1`, `main.mojo`, `greet.mojo` |
| Modula-2 | `Makefile,fe1`, `main.mod`, `Greet.def`, `Greet.mod` |

`create()` and `create_m2()` refuse a directory that already has a Makefile, and never write over a file that exists. The program's name is the project's name with only letters, digits and underscores kept, or `Program` if that is empty.

The C Makefile sets `PROG`, `SRCS = $(wildcard *.c)`, `OBJS = $(SRCS:.c=.o)` and `CFLAGS = -O0 -g -Wall`, makes the objects depend on every `*.h`, and has the targets `$(PROG)`, `run` and `clean` and a `.PHONY` line. The Modula-2 Makefile runs `Modula2 -c main/mod` for `all` and `Modula2 main/mod` for `run`. The Mojo Makefile runs `$(MOJO) build --emit object --target-triple $(TRIPLE) main.mojo -o $(PROG).o`, then `$(CC) $(PROG).o $(SDK)/roslin/lib/mojo_rt.o -o $@`.

For a language that runs one file, `create_simple()` writes a project with no Makefile. It refuses a directory that already holds one of the files.

| Language | Files |
|---|---|
| Python | `main.py,a73`, `greet.py`; and, each only if absent, `requirements.txt` and `.venv/pyvenv.cfg`, the project's own environment, which `!Python3`'s `roslinenv` takes up at every run (`docs/PYTHON-ENVIRONMENTS.md`) |
| FasterBASIC | `main.fbas,a75` |
| BCPL | `main.bcl,a76` |
| Forth | `main.fth,a74` |
| Lua | `main.lua,18c` |
| Tcl | `main.tcl,a6d` |
| Lisp | `main.lisp,d22` |
| Logo | `main.lg,a72`, and `.box/code-run` with `graphtask` |
| Dylan | `main.dylan,a88` |
| Beef | `main.bf,a8d` |
| Oberon | `Main,a8a`, `Shapes,a8a` |

### 6.5 Build configuration

| File | Settings |
|---|---|
| `apps/code/code.mk` | `CODE_CLANGD_aarch64`, `CODE_CLANGD_x86_64` and `CODE_MOJO_LSP_DIR` (paths in BOX's caches); `CODE_CARGO=out/cargo-code`; the `rust-lld` linker with `--build-id=sha1`. `make` is built with `zig cc -target <t>-linux-musl -static -std=gnu11 -O2 -Wall` |
| `apps/code/engine/Cargo.toml` | Crate `roslin-code`. Depends on `rosapps-engine` and `rosapps-picture` from BOX by path, `gimli` 0.32, `serde_json`, `libc` and `fontdue` 0.9. Release: `opt-level` 3, `panic = abort`, stripped |
| `apps/mojo/mojo.mk` | `MOJO_HOME`, `MOJO_PKG_BOX`, `MOJO_ROSTRT`, `MOJO_EXAMPLES`, `MOJO_APPS` (SysInfo), `MOJO_PROGS` (Window, MojoProbe, Shapes, Mandel, Viewer, Workers), `MOJO_VDU` (Shapes), `ANTIQ_MOJO` (the source of `!Antiquity`'s `!Chooser` and `!Front` programs) |
| `apps/git/git.mk` | `BOXGIT_SRC=$(SH_PORTS)/git/boxgit.c`, `BOX_CACHES`. Built with `zig cc -target <t>-linux-musl -O2 -g0 -s -static -Wall -Wextra` against `libgit2.a`, `libssl.a`, `libcrypto.a` and `-lpthread` |
| `tools/get-mojo-host.sh` | The default directory `BOX/caches/shared/mojo-fork-macos`, holding `bin/mojo`, `lib/libMSupportGlobals.dylib`, `lib/libAsyncRTRuntimeGlobals.dylib`, `lib/mojo/std.mojoc` and `modular.cfg` |

`get-mojo-host.sh` checks the compiler against the SHA-256 sum `4adeb6b0ddbbe8fe2171f6b537db96b7fc3586c70ae0e836fc41218f81189b86` and `std.mojoc` against `caff9c167f52ba2566090ab635e775bc55d2fda93b4191ede82323e88394cc6b`.

`tools/sdk/build-llvm-ar.sh` builds a static `llvm-ar` 22.1.2 (as `ar` and `ranlib`) from the pinned LLVM. `llvm-ar-nodrivers.cpp` makes its Windows personalities refuse. `get-mojo-host.sh` takes an optional directory argument, which defaults to `$MOJO_HOME` and then to the default directory above. It exits at once when the directory already holds the pinned compiler and `std.mojoc`. Otherwise it copies them from the fork's Bazel output (`MOJO_BAZEL_BIN`) and from `MOJO_STD`, and writes `modular.cfg`.

`tools/sdk/build-lldb.sh` builds static `lldb-dap`, `lldb-server` and `lldb` from LLVM 22.1.2 with asserted patches: a static `liblldb`, Mojo added to the languages of `TypeSystemClang`, and 4-byte pointer members typed `__ptr32`. `tools/sdk/cxa_thread_atexit.c` supplies `__cxa_thread_atexit_impl` for libc++abi on musl.

## 7. Errors and limits

### 7.1 Engine errors

The engine shows most errors as a flash on the status line, or as an `error` or `note` line to the shell.

| Situation | Message |
|---|---|
| The file has no `main()` | `This file has no main(): it is not a program of its own (a project builds it with others)` |
| The file is not saved | `Save the file first: Build and Run work from its file` |
| No project | `There is no project: drop a directory with a Makefile on !Code.` |
| A desktop program with no SDK | `A desktop program is linked with ROSLIN's libraries, which are in the SDK (/roslin/sdk): this machine has none` |
| No `lldb-dap` | `There is no lldb-dap: ROSLIN's SDK has it` |
| No boxgit | `There is no git here: !Git beside !Code, or ROSLIN's SDK, has one` |
| The Makefile's first target is not a program | `The Makefile's first target is not a program: name the program to debug in the project's .box/code-debug` |
| Build for on a Makefile project | `Build for works on a program !Code builds itself: a Makefile project's targets are its Makefile's` |
| A second task | `<what> is still running: Stop (Project menu) ends it` |
| A missing server | `<server> is not in this box`, as the server note |
| A kept-clean project | `This project is in ROSLIN's SDK or in a directory that cannot be written.` followed by `Copy it to your Home (drag its directory to a Filer viewer there) and build the copy.` |
| The same, on the status line | `Not built: copy the project to Home first (see Output)` |

The engine also reports a missing Mojo runtime for the processor and a missing riscos library in the SDK.

A child that cannot be started gives `X could not be started: E` in the Output tab and ends the task. A child that exits with a status that is not 0 sends `taskfail`, so the task fails even when no line parsed as an error. When `lldb-dap` cannot launch or attach, the Output tab says `-- lldb-dap could not launch it: msg` or `-- lldb-dap could not attach it: msg`. A pid wait that times out sends pid 0. A wait object that times out lets the program run on.

### 7.2 make errors

| Message | Cause |
|---|---|
| `Make: no rule to make X[, which Y needs]` | No rule and no file |
| `Make: there is no recipe to make X` | A rule with no recipe and no fitting pattern |
| `Make: X depends on itself (dropped)` | A cycle, or a depth over 64 |
| `Make: the command gave status N` | A recipe line failed. It is printed, and the error is then `Make: X was not made` |
| `Make: the command stopped on signal N` | A recipe line ended on a signal other than `SIGINT` |
| `Escape` | An interrupt, error number 17 |
| `Make: there is no Makefile here (-f names one, -C a directory)` | No makefile |
| `Make: X has no targets` | No goal and no target in the makefile |
| `Make: -x is not an option (-f, -C, -n, -k, -B, -s, -j)` | An unknown option |
| `Make: -f needs a value` | `-f`, `-C` or `-j` with nothing after it |
| `Make: DIR: <reason>` | `-C` names a directory that cannot be entered |

A child that cannot run its program prints `Make: <program>: <reason>` and exits with 127. `make` makes its errors in a ring of 8 blocks with 252 bytes of text, and every error number other than 17 is &C0128. It reports the first error of the run.

### 7.3 Mojo and tool errors

- SWI errors are RISC OS error blocks. An unknown SWI gives &1E6.
- `rmj_gate()` reports the error with Wimp_ReportError and ends the program with `exit(1)`.
- `mojo_rt.c` aborts if it cannot allocate a global.
- `gen_shims.py` stops on an unknown kind of line, a wrong gate number or a missing shim.
- `get-mojo-host.sh` stops when a SHA-256 sum does not match.

### 7.4 IDE errors

| Message | Cause |
|---|---|
| `Cannot make a pseudo-terminal` | `forkpty()` failed |
| `Cannot write the program to run it` | The scratch copy could not be written |
| `Cannot start <App>: ...` | Run in GraphTask or the game pane failed |
| `Not a <Lang> program` | A dropped file of another type |
| `<name>: cannot run <prog> (<err>)` | The child's `exec` failed. The child exits with 127 |

### 7.5 Limits

| Limit | Value |
|---|---|
| Main loop timeout | 100 ms |
| Disc check of open files | Every 1 s |
| Reparse after a header save | 200 ms |
| Debugged pid wait | 10 ms x 6000 (60 s) |
| Wait object | 1 ms x 30000 (30 s) |
| `readMemory` for a `__ptr32` string | 128 bytes |
| Project source scan | 4 levels, 2000 files |
| `find_project()` search | 4 levels |
| State file | Text under 65536 bytes, 400 semantic tokens, last 6000 bytes of output, last 16 switches |
| LSP log message | 2000 bytes |
| Git log | 30 entries |
| Engine rope | Leaves of 256 to 1024 bytes, up to 8 children |
| IDE rope | Leaves of 512 bytes |
| IDE output | 500 lines; pseudo-terminal 100 x 8 |
| IDE bundle trailer | 94 bytes, leaf name 64 bytes |
| `make` depth | 64 |
| `make` expansion depth | 200 |
| Mojo low pool | 256 KiB below 2 GB |
| TaskManager_EnumerateTasks | 64 tasks a call, 16 bytes each |
| `rmj_free_later` ring | 32 entries |

The engine's rope (`apps/code/engine/src/rope.rs`) is a copy-on-write B-tree shared through `Arc`. Each node sums the bytes, characters, newlines and UTF-16 units below it, so that positions in any of these units are found in logarithmic time. The IDE's rope (`declaritive/rope.h`, which Declaritive's `code` control is on too) is a binary tree that counts bytes, characters and newlines, knows how wide its widest line is, and has a part built again when that grows too deep.

### 7.6 Concurrency

The engine's state belongs to one thread. Helper threads only send events on one channel: the socket reader, one reader for each language server, the `lldb-dap` reader, two pipe readers and a waiter for each local task, and the `waiting` poller. Language server answers are matched to requests by id. Each engine has its own `/tmp/roslin-code-<pid>`, so two engines share nothing there. The Mojo cache is shared through `flock()`. The header shadows are shared on purpose with `*CC` and the SDK wrapper. The IDE wakes on its pseudo-terminal through a poll word set from a descriptor callback, and reaps its child with `waitpid(WNOHANG)` on null events.

### 7.7 Security

- `!Code` and `lldb-server` run as the desktop's user.
- A debug build calls `prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)`, so that any debugger of the user may attach to it under Yama scope 1. The system's `ptrace_scope` is not changed.
- Attach to a program lists only the engine's own user's processes.
- Git and build children have null standard input, so they cannot prompt for credentials.
- The engine closes descriptors 3 and 4 in its children.
- The IDE's and the game pane's children do not inherit `ROSLIN_START_TOKEN`.
- The SDK is never written by `!Code`, even when it can be written.
- The wait file names one canonical program path, so no other program takes it.
- `/tmp/boxtools-h` and `/tmp/roslin-code-*` are visible to every user.

## 8. Verification

The suites are named in `tests/suites.tab`, as [build and test](../key/K20-build-test.md#14-verification) describes.

| Suite | Source | What it checks |
|---|---|---|
| `rosapps-code` | `tests/rosappstest_code.inc` (`try_code`), 900 s | With clangd and `mojo-lsp-server` beside the engine: diagnostics, semantic tokens, completion, F4, F1, F2, Shift-F4, Ctrl-Shift-F, Build with the compile database, Ctrl-F5, C++ and Mojo programs, and that menu choices arrive once |
| `rosapps-codesdk` | `tests/rosappstest_code.inc` (`try_codesdk`), 1200 s | With the SDK at `/roslin/sdk`: C, C++ and Mojo builds, a Declaritive window, a static library by `ar` and `ranlib`, a Makefile project, the game pane, GraphTask, both layouts, Git, throwback, Build for, `lldb-dap` with conditions and watches in the task window, GraphTask and desktop programs, and a read-only SDK left unchanged |
| `maketest` | `tests/maketest.c` | `make.c` compiled in with `main` renamed: `export` and `unexport`, nested `ifndef`, the first error kept under `-k`, leaks on the Mac, and a failing fork |
| `ropetest` | `tests/ropetest.cpp` | `declaritive/rope.h` against `std::string` over 20,000 random edits, checked every 500 |
| `ports-git` | `tests/rosappstest_ports2.inc` (`try_git`) | `*Git` init, config, add, status, commit, log, diff, branch, push to a bare repository and clone, in `!Git`'s task window |
| `ports-fasterbasic`, `ports-modula2`, `ports-bcpl` | `tests/rosappstest_langs.inc` (`try_fasterbasic`, `try_modula2`, `try_bcpl`) | The IDE for each language, read through `IDE$Dump`: a program typed and run, input in the pane, an error's line given the caret, a dropped file, find, cut and paste. For FasterBASIC, also the run places and Build for |
| `cli-tools` | `tests/rosappstest_tools.inc` | `*CC`, `*C++`, `*Make` on `Makefile,fe1`, `*Git` and `*clang` from the command line |
| `rosapps-sysinfo`, `rosapps-mojowimp`, `rosapps-mojodraw` | `apps/mojo/mojo.mk` programs | SysInfo, Window, MojoProbe, Shapes in GraphTask, Mandel, Viewer and Workers |
| `rosapps-codebeef` | `tests/rosappstest_codebeef.inc` (`try_codebeef`), 300 s | !Code with newbf lsp on a project of two files: F1, Shift-F4, members after a dot, a mistake marked and mended, Quick fix, F4 to the other file with the title's star following the tab shown, and F2's rename naming both files by their RISC OS names (M09-R55, M09-R56) |
| `beefidetest` | `tests/beefidetest.cpp`, 1200 s | !BeefIDE as a newcomer uses it; in a box, after ^F9's build, Debug (Ctrl-F5): a breakpoint in the margin, the stop at its line with `total`'s value in the Debug tab, F10, F5 to the end, and Shift-F5 (M09-R58, M09-R59) |
| `wimpbasictest`, `wimpbasic-samples` | `tests/wimpbasictest.cpp`, 900 s | !WimpBASIC as a newcomer uses it: a project made, its window drawn, an event and a control renamed and the program following, a mistake marked as it is typed, F5, an error followed to its line, words offered; and the samples and the other kinds of project, run (M09-R61 to M09-R64) |
| `wimpbasic-debug` | `tests/wimpbasictest.cpp`, 900 s | !WimpBASIC's debugger: a breakpoint in a button's procedure, steps into a library's function and out, a caller's variables, a value at the caret, a pause, the next event, an error's line, Shift-F5 (M09-R65 to M09-R68) |
| `wimpbasic-fit` | `tests/wimpbasictest.cpp`, 300 s on the Mac, 600 s in a box | !WimpBASIC's program with both its scroll bars is always wholly in its window, on the screen and under no pane: at six screen sizes, after a change of mode, as it opens, resized and dragged (K13-R76 to R78) |
| `wimpbasic-lower` | `tests/wimpbasictest.cpp`, 600 s in a box | !WimpBASIC's Problems, Output and Debug hidden and shown by the toolbar's button, the menu and Ctrl-F7, as one state: the program takes their room, the status line stays, the choice is kept over a restart, and a check, a run and an error leave them hidden, with a red spot on the button and a note in the status line |
| `wimplangtest` | `tests/wimplangtest.cpp` | What !WimpBASIC knows of the language, with no desktop: the check's answer read, names renamed in strings, procedures added (M09-R60, M09-R64) |
| `ports-fbide`, `ports-bcplide` | `tests/rosappstest.cpp`, 400 s | The IDE used as a person uses it, with FasterBASIC and with BCPL behind it: errors at their places, F8, F9, find and replace, undo |
| `rosapps-codeapi`, `rosapps-codedylan`, `rosapps-codeoberon` | `tests/rosappstest.cpp`, 300 s | !Code's F1 and Ctrl-Space from the API database, and its work with Dylan's and Oberon's language servers |
| `rosapps-codesearch`, `rosapps-codemarks`, `rosapps-codefill`, `rosapps-codefold` | `tests/rosappstest.cpp`, 300 s | !Code's search of a project, its marks for what has changed since the last commit, completion that fills in, and folding |
| `rosapps-codegleam` | `tests/rosappstest_codegleam.inc`, 600 s | A Gleam service from the template: its colours, the server's diagnostic, Build's error and the mended build, Run and Stop, Install, and the manager running what was installed |
| `rosapps-codenew` | `tests/rosappstest_codenew.inc`, 300 s | New project and New from sample, one after the other both ways round: title, list, size, Find, a tile clicked and double-clicked, a project made |
| `rosapps-codeproj` | `tests/rosappstest_codeproj.inc`, 2400 s | `project list` and `project new` at the command line and as `*Project`, refusals, every template made, opened and run by Ctrl-F5, and the New project dialogue |

The engine has Rust unit tests in `roslin.rs` (program names beside sources, removal of the shared cache by the last engine, no build in kept-clean places, both layouts, desktop programs and make lines, token decoding and overlay), `runin.rs` (places and kept-clean rules), `project.rs` (problems, names, RISC OS headers, mains, templates), `dap.rs` (`__ptr32` text from memory, each language's adapter, Beef's among lldb-dap's), `beef.rs` (the program Debug builds) and `langs.rs` (BBC BASIC names).

## 9. Known limitations

- Mojo values are shown as their lowered DWARF structures. A Mojo `String`, for example, appears as its fields.
- A local variable of type `char *__ptr32` is read as 8 bytes, because only struct members are typed `__ptr32` by the patched `lldb`.
- A project without a Makefile is built from its C and C++ files only. An assembler file (`.s`, or in a directory `s`) is built when it is a program of its own.
- The `lldb-dap` Debug pane has no rows for registers.
- A Makefile project gets no wait object. Its program is launched by `lldb-dap` in the task window only.
- A project in a kept-clean place is refused, with no offer to copy it.
- `*Mojo` names its program beside the source, so it fails on an example in a read-only SDK.
- There is no `riscos.gamepane` module for Mojo.
- Run in the game pane starts `!GamePane`'s `!RunImage` directly, not in a task window, so its output is not shown.
- `make` has no `define`, `undefine` or `vpath`. It ignores `-j`, does not chain pattern rules, and its built-in `rm -r` does not remove a directory that holds files whose names start with `.`.
- The IDE's undo keeps whole copies of the text, at most 200, and only Oberon has a language server in it.
- BOX's own debugger path (`debugui.rs` and `dwarf.rs`, for ELF32 programs) is kept only as a fallback for a machine with no `lldb-dap`.
- Git tasks have no standard input, so a remote that needs interactive authentication fails.

## 10. Related documents

- [High-level design](../01-high-level-design.md), in particular [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program) and [the build and the targets](../01-high-level-design.md#13-the-build-and-the-targets).
- [Glossary](../glossary.md).
- [Tk: the toolkit and its programs](M18-tk.md), which the SDK and `*CC` link.
- [Services, the firewall and the BEAM runtimes](../key/K21-services.md), for `!Gleam`, `!Erlang` and the services that Install as a service makes.
- [Livebook and Elixir](M20-livebook.md), for `!Elixir`.
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md), for the shell, the engine protocol and the page.
- [Declaritive: declared windows](../key/K13-declaritive.md).
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md) and [libriscos: the OS layer](../key/K04-libriscos-os.md).
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md).
- [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md), [Graphics SWIs](../key/K07-swi-graphics.md) and [System SWIs](../key/K08-swi-system.md).
- [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md).
- [BBC BASIC](../key/K15-bbc-basic.md).
- [Build, packaging and test system](../key/K20-build-test.md), for `tools/build-sdk.sh` and the gate.
- [TaskWindow and Throwback](M05-taskwindow-throwback.md).
- [GraphTask](M06-graphtask.md).
- [The game pane](M07-gamepane.md).
- [Language runtimes](M08-languages.md).
- [RISC OS's applications](M10-riscos-apps.md), for StrongED, from which `*Mojo` can also be run.

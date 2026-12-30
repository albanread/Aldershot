# M06 GraphTask

GraphTask (`!GraphTask`) is the application that gives a program a RISC OS screen of its own. It runs the program as a Linux child process, treats everything the program writes on its standard output and standard error as a [VDU](../glossary.md#v) stream, and draws that stream with ROSLIN's own VDU drivers in a desktop window. The keys typed in the window become the program's standard input. GraphTask is a [ROSAPPS](../key/K14-rosapps.md) application: its window belongs to the shared [shell](../glossary.md#s), and its work is done by an [engine](../glossary.md#e) called `vduengine`.

## 1. Purpose

This document specifies the GraphTask engine, the application directory that wraps it, the ways it runs a program, the conventions it adds to the VDU stream, and the offline player `vduplay` that its tests use. It covers these sources:

- `apps/graphtask/vduengine.cpp`, the engine.
- `apps/graphtask/vduplay.cpp`, the offline player.
- `apps/graphtask/AppConfig`, `apps/graphtask/Boot,feb` and `apps/graphtask/Run,feb`, the application's files.
- `apps/langs/runner.h`, which finds the language program for a source file.
- The GraphTask-specific parts of `apps/rosapp/rosapp.cpp`, the shell.
- The parts of `libriscos/swix_vdu.cpp`, `libriscos/swix_os.c` and `libriscos/gamepane.c` that change their output when a program runs under GraphTask.

The VDU drivers themselves (`apps/graphtask/vdu.h`, `apps/graphtask/vdu.cpp`, `apps/graphtask/vduplot.cpp` and `apps/graphtask/vdufont.h`) are specified in [the VDU drivers section of the Wimp and VDU specification](../key/K06-swi-wimp-vdu.md#55-the-vdu-drivers). This document describes only how the engine uses them.

The reader is assumed to know Linux and C. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

## 2. Context

On RISC OS a program draws by writing VDU codes: printable characters, and control codes followed by a fixed number of parameter bytes. RISC OS's VDU drivers turn that stream into pixels on the screen. ROSLIN programs normally draw in their own windows. GraphTask exists for programs that expect a whole screen and draw by writing VDU codes, such as BBC-style graphics demonstrations, language programs that use a `riscos.vdu` library, and programs built for a "GraphTask" target.

The shell (`apps/rosapp/rosapp.cpp`, installed as `!GraphTask/!RunImage`) owns the window, the menus and the icon bar icon, as for every [ROSAPPS](../key/K14-rosapps.md) application. It starts the engine and talks to it with the [engine link protocol](../key/K14-rosapps.md#52-the-engine-link-protocol): text lines on descriptor 3, and a shared pixel buffer on descriptor 4. The engine runs at most one child program at a time.

```mermaid
flowchart LR
    user["User"] -->|"drops a file, types keys"| shell["Shell: !RunImage"]
    shell -->|"fd 3: new, open, run, key, held, focus, page, shown, quit"| eng["vduengine"]
    eng -->|"fd 3: hello, focus, keys, doc, title, inspect, damage, error, sound"| shell
    eng -->|"fd 4: page pixels"| shell
    eng -->|"spawns, fd 0: key bytes, file of keys held"| child["Child program"]
    child -->|"fd 1 and fd 2: VDU stream"| eng
    eng --> vdu["VDU drivers: struct Vdu"]
    child --> lib["libriscos, ROSLIN_TARGET=graphtask"]
    eng -->|"finds runner"| runner["runner.h"]
    shell -->|"wimp requests"| wimpd["wimpd"]
    shell -->|"bell WAV"| soundd["soundd"]
```

A child that links [libriscos](../glossary.md#l) sees `ROSLIN_TARGET=graphtask` in its environment. libriscos then writes the program's whole VDU stream, unchanged, to standard output, so that the engine's drivers receive every code. Without that variable, and outside a window's redraw, libriscos sends only printable text to standard output. It turns LF, CR, or the two together in either order, into one newline, and drops every other control code (`out()` in `libriscos/swix_vdu.cpp`).

## 3. Behaviour

### 3.1 Starting the application

`!Run` is an [Obey file](../glossary.md#o) (a file of `*` commands). It does the following:

1. It sets `GraphTask$Dir` to `<Obey$Dir>`, the directory of the application.
2. It loads the application's icons with `IconSprites <GraphTask$Dir>.!Sprites`.
3. It asks for `WimpSlot -min 4000K`.
4. It runs `Run <GraphTask$Dir>.!RunImage %*0`, which passes on every argument it was given.

`!Boot` does the first two steps only, so that the variable and the icons exist as soon as the [Filer](../key/K18-filer.md) has seen the application.

The shell loads `AppConfig` and then looks at its command line. The checks below are made in this order. The first is made before the shell starts as a [Wimp](../glossary.md#w) [task](../glossary.md#t), and the others after it.

1. If the first argument is `-cmd`, the second is `BASIC` or `BASIC64` (in any case), and at least one more argument follows, the shell takes the first later argument that does not start with `-` as the program. If `BASIC$Dir` is set and not empty, the shell turns the program's name into a RISC OS path with `ro_file_path()`, or keeps the name as given when that gives nothing. It runs `WimpTask Run <BASIC$Dir>.!Run PROGRAM` with `os_cli()`, with the path in double quotes when it contains a space, and exits with status 0. BBC BASIC draws with its own VDU drivers in [BBC BASIC](../key/K15-bbc-basic.md)'s own window and writes no VDU stream, so GraphTask would have nothing to draw. If the command fails, the shell prints `rosapp: !BASIC could not be started: ERR` on standard error and carries on with the next step. When no program is named or `BASIC$Dir` is unset, the shell also carries on with the next step, so the command runs in GraphTask.
2. If the first argument is `-cmd` and more arguments follow, the shell opens a new document. It joins the remaining arguments with single spaces into one command, and puts any argument that contains a space and does not start with `"` in double quotes. It reads `TaskWindow$RunImage` for the task window's program, or uses `taskwindow` when the variable is unset or empty. It sends `run SHELL|COMMAND` to the engine.
3. If the first argument is a file whose [file type](../glossary.md#f) the application opens or imports, or is text, the shell opens a new document and sends `open LINUXPATH` to the engine. A shell with tabs appends `|NAME|TYPE`.
4. Otherwise the shell opens a new document with the `start` command of `AppConfig`, which is `new`.

Two kinds of object dropped on GraphTask's icon or window are not given to the engine. A BBC BASIC program (&FFB or &FD1) goes to `!BASIC`, as in case 1. An application whose `!Run` names `GraphTask$Dir` has its `!RunImage` run in the window. Any other application is run as a double-click runs it. A file that GraphTask cannot run is named in an error box.

In cases 2 and 3 the application was started for one program. Because `AppConfig` sets `run_quits 1`, the shell then ends when that program's window is closed.

### 3.2 Engine start-up

1. The engine ignores `SIGPIPE`.
2. It calls `fstat()` on descriptor 4. If the descriptor has a size greater than 0, the engine maps the whole of it with `mmap()`, `PROT_READ | PROT_WRITE`, `MAP_SHARED`. This is the page buffer. If the call to `fstat()` or `mmap()` fails, the engine has no page buffer and draws nothing.
3. It sets the drivers' bell hook. When the stream holds VDU 7 and `ROSLIN_RES` is set and not empty, the engine sends `sound $ROSLIN_RES/Sounds/Beep.wav`.
4. The drivers start in MODE 28: 640 by 480 pixels, 256 colours, with both eigen factors 1. An eigen factor is the shift from pixels to OS units, so one pixel of MODE 28 is two [OS units](../glossary.md#o) each way.
5. The engine sends `hello GraphTask 1 (ROSLIN's VDU drivers)` and then its first `doc` line.
6. It makes the file of the keys held, described in [section 3.11](#311-keys), and sends `focus` and `keys`, which ask the shell for the `focus` and `held` lines. If the file cannot be made, it sends neither.
7. It enters its loop.

### 3.3 The main loop

The engine is single-threaded. Each pass of the loop calls `poll()` with no timeout on descriptor 3 and, while a child runs, on the child's output pipe. The engine therefore sleeps until the shell or the child writes.

1. If the child's output is readable or has hung up, the engine reads up to 16384 bytes from it. The handling of those bytes is described in [section 3.6](#36-child-output-to-the-screen). The engine then calls `draw()`.
2. If descriptor 3 is readable, the engine reads up to 4096 bytes and appends them to its input. It obeys each complete line in turn.
3. If the read from descriptor 3 returns end of file or an error, the engine sends `SIGTERM` to the child's process group, without waiting for it, and exits with status 0.
4. If `poll()` fails with an error other than `EINTR`, the engine does the same.

### 3.4 Opening a file

The command `open PATH` runs or plays the file at the Linux path `PATH`. Anything from the first `|` on is ignored. `open_path()` does the following.

1. It takes the leaf of the path. If the leaf ends in a comma and three characters (the `,xxx` file type suffix), it removes them.
2. If the leaf is `!RunImage` and its directory's name starts with `!` and is longer than one character, the leaf becomes that directory's name without the `!`. A program started from `!Shapes/!RunImage` is therefore titled `Shapes`.
3. It sends `title LEAF`. It then ends a child that is running, and selects MODE 28, so that the new program or file starts on a fresh screen.
4. It finds the file's type with `runner_type_of()`, which is described in [section 3.5](#35-choosing-a-runner).
5. The file is a source when the type is not negative, is not &E1F (a Linux executable), &FE6 (a Unix executable) or &FF8 (a RISC OS absolute), and `runner_of()` finds an executable runner for it.
6. If the file's type is in the table of [section 3.5](#35-choosing-a-runner) and its runner is missing, the engine sends `inspect` and an `error` line that names the language and the application that runs it, and stops.
7. If the file is not a source and does not exist, the engine sends `error PATH cannot be read.` and stops. If it is a compiled (ELF) program for another processor, or one that is not marked as executable, the engine sends an `error` line that says so, and stops.
8. If the file is not a source and is not an executable regular file, the engine plays it. It reads the file in 65536-byte pieces and writes every piece into the drivers, sends `inspect` and draws. If the file cannot be opened, the engine sends `error PATH cannot be read.`.
9. Otherwise the engine builds the child's arguments. An executable is run as itself with no arguments. A source is run with the arguments that `runner_args()` gives for the target `graphtask`.
10. It starts the child, as [section 3.7](#37-starting-a-child) describes. The engine looks for GamePane calls on the child's output only when the file is a source and `runner_calls()` is true for its type.

### 3.5 Choosing a runner

A runner is the language program that runs a source file of a given type. `apps/langs/runner.h` is shared with the [game pane](M07-gamepane.md).

`runner_type_of()` takes the type from the `,xxx` suffix of the leaf, which must be exactly three hexadecimal digits. When there is no such suffix, or the suffix is &FFF (text), the ending of the name before the suffix decides instead: `.lisp` or `.lsp` gives &D22 (`RUNNER_LISP`: LispText, in RISC OS Open's registry), `.ss` or `.scm` gives &ED1, `.mst` or `.st` gives &A71, `.lua` gives &18C, `.py` gives &A73, `.tcl` gives &A6D, and `.lg` or `.logo` gives &A72. The last five may be in any case. When none of these endings matches, the result is &FFF for a text file and -1 for a file with no suffix.

`runner_of()` first reads the environment variable `ROSLIN_RUNNER_<TYPE>`, where `<TYPE>` is the type in upper-case hexadecimal with at least three digits, such as `ROSLIN_RUNNER_A75` or `ROSLIN_RUNNER_1001`. If it is set and not empty, its value is the runner, and it is not checked further. Otherwise `runner_of()` reads `/proc/self/exe`, removes its last two components to reach the directory that holds the applications, and looks up the type in the table below. A runner from the table counts only when `access()` finds it executable. `runner_of()` fails when `/proc/self/exe` cannot be read or the type is not in the table.

| Type | Language | Runner, under the applications directory | Arguments before the file | GamePane calls on output |
|---|---|---|---|---|
| &A75 | FasterBASIC | `!FasterBASIC/bin/fasterbasic` | none | no |
| &A76 | BCPL | `!BCPL/bin/bcpl` | none | no |
| &A7B | Modula-2 | `!Modula2/bin/modula2` | none | no |
| &A89 | Pascal | `!Pascal/bin/pascal` | none | no |
| &A73 | Python 3 | `!Python3/bin/python3` | none | no |
| &A6D | Tcl | `!Tcl/bin/tclsh` | none | no |
| &18C | Lua | `!LuaJIT/luajit` | none | no |
| &A74 | Forth | `!Forth/bin/f66` | none | no |
| &A88 | Dylan | `!Dylan/bin/dylan` | none | no |
| &FFB, &FD1 | BBC BASIC | `!BASIC/Engine-aarch64` or `!BASIC/Engine-x86_64` | `-run` | no |
| &A72 | Logo | `!Logo/Engine-aarch64` or `!Logo/Engine-x86_64` | `-run` | no |
| &D22 | Lisp | `!Lisp/Engine-aarch64` or `!Lisp/Engine-x86_64` | `--load` | no |
| &ED1 | Scheme | `!Scheme/Engine-aarch64` or `!Scheme/Engine-x86_64` | `--load` | yes |
| &A71 | Smalltalk | `!Smalltalk/bin/stpane` | none | yes |

The runner of BBC BASIC, Lisp, Logo and Scheme is the engine built for the processor that the engine itself was built for. For Tcl, `runner_of()` also sets `TCLLIBPATH` to `<!Tcl>/lib <!Tcl>/lib/tcl9.1`, so that the application's own packages come before the system's. The languages themselves are specified in [the language runtimes](M08-languages.md) and [the development tools](M09-dev-tools.md).

If a source's runner is missing, the engine does not play the file as VDU codes. It says which application is not there.

### 3.6 Child output to the screen

1. The engine reads up to 16384 bytes from the child's output pipe.
2. If GamePane calls are on, `gpd_stream_take_fn()` removes every GamePane call from the bytes and passes each to `gpv_call()`. `gpv_call()` writes the VDU codes that draw the call into the drivers. The bytes that remain are then written to the drivers. GamePane calls are drawing calls that the Scheme and Smalltalk game pane libraries write on standard output. Each call is the text `GP`, the call's name and its numbers, framed by ESC `_` before it and ESC `\` after it. They are specified in [the game pane](M07-gamepane.md).
3. If GamePane calls are off, all the bytes are written to the drivers.

The call splitter keeps its state from one read to the next, so a call split across two reads is still found. It keeps at most 2047 bytes of a call and drops the rest. An ESC that is not followed by `_` is dropped, and the byte after it is kept.

A read that returns 0, or fails with an error other than `EINTR` or `EAGAIN`, ends the child, as [section 3.10](#310-ending-a-child) describes. After every read the engine calls `draw()`.

Standard error is joined to standard output, so a program's error messages are drawn on its screen as VDU text.

### 3.7 Starting a child

`start_child()` does the following.

1. If a child is already running, it sends `SIGTERM` to that child's process group and ends it as [section 3.10](#310-ending-a-child) describes.
2. It creates two pipes, one for input and one for output. If either fails, it sends `error The program could not be started.` and stops.
3. It sets `FD_CLOEXEC` on the engine's ends of both pipes.
4. It sets up the child's descriptors: the input pipe's read end as descriptor 0, the output pipe's write end as descriptors 1 and 2, and descriptors 3 and 4 closed.
5. It resets the GamePane call splitter and records whether calls are on.
6. It sets `ROSLIN_TARGET=graphtask` in its own environment, so that the child inherits it.
7. It calls `posix_spawnp()` with `POSIX_SPAWN_SETPGROUP` and a process group of 0, so the child leads a new process group. A first argument with no `/` is found on `PATH`.
8. If the spawn fails, it sends `error LEAF could not be started.`, where `LEAF` is the title, and leaves no child.
9. Otherwise it keeps the input pipe's write end, made `O_NONBLOCK`, and the output pipe's read end. It sends `inspect`, which then reports `Running`.

### 3.8 Running a `*` command

The command `run SHELL|COMMAND` runs the `*` command `COMMAND` in the window. A line with no `|` is ignored.

1. The engine takes a title from the command's last word. It ignores trailing spaces and double quotes, then takes the text after the last space, `.`, `/`, `:` or `"`. A `,xxx` suffix is removed. If the command is empty or holds only spaces and quotes, the title is `GraphTask`.
2. It sends `title LEAF`.
3. It starts the child `SHELL --shell COMMAND` with GamePane calls off.

`SHELL` is the [task window](../glossary.md#t)'s program, which obeys one command line when given `--shell`. It is specified in [TaskWindow and Throwback](M05-taskwindow-throwback.md). The programs that the command starts are the shell's children. They share its output pipe and its process group, so their output is the window's VDU stream and ending the group ends them too.

This path serves StrongED's BASIC and Mojo modes and the Code IDE's Run in GraphTask, described in [the development tools](M09-dev-tools.md) and [RISC OS's applications](M10-riscos-apps.md). Those programs start `!GraphTask -cmd COMMAND` through `<GraphTask$Dir>`.

### 3.9 Drawing a frame

`draw()` copies the screen into the page and tells the shell. Only one frame is in flight at a time.

```mermaid
stateDiagram-v2
    [*] --> Unbound
    Unbound --> Ready : page W H K O
    Ready --> Waiting : draw()#58; render, send damage
    Waiting --> Ready : shown
    Waiting --> Ready : page W H K O
    Ready --> Ready : VDU bytes, nothing changed
```

1. `tell_doc()` sends a `doc` line if the mode number or the mode's size has changed since the last one.
2. `draw()` returns at once if there is no page buffer, a frame is waiting to be shown, the drivers' `changed` flag is clear, or no page is bound.
3. It returns if the page, at its offset, would end past the end of the buffer.
4. It calls `Vdu::render()`, which scales the shown screen bank into the page by nearest neighbour and writes RGBA pixels with alpha 255, with a row stride of four bytes a pixel.
5. It clears `changed`, marks the frame as waiting and sends `damage 0 0 W H`, which covers the whole page.

While a frame waits, the drivers go on taking VDU bytes. When `shown` arrives the engine draws the latest screen, so frames that arrive faster than the shell shows them are merged into one. A `page` line binds a new page, clears the wait, sets `changed` and draws at once. The page is described in [binding a page](../key/K14-rosapps.md#82-binding-a-page).

The `doc` line gives the document size in hundredths of a millimetre at 100% scale. The engine takes the mode's size in OS units and halves it, because a ROSLIN desktop pixel is two OS units: `w = (width << xeig) / 2` and `h = (height << yeig) / 2`. It then sends `doc 1 MW MH MW MH`, where `MW = w * 10000 / 354` and `MH = h * 10000 / 354` in integer arithmetic. MODE 28 gives `doc 1 18079 13559 18079 13559`.

### 3.10 Ending a child

`finish_child()` does the following.

1. It closes both pipes. The child sees end of file on its input.
2. It calls `waitpid()` with `WNOHANG` every 10 ms, up to 200 times.
3. After 100 waits of 10 ms, about 1 s, it sends `SIGTERM` to the child's process group, or to the child alone if the group signal fails.
4. If the child has still not gone after about 2 s, it sends `SIGKILL` the same way and waits for the child without a time limit.
5. It sends `SIGTERM` to the process group once more, to end anything the child started and left running.
6. It records that no child runs and sends `inspect`, which then reports `Finished`.

The loop is blocked while this runs, for up to about 2 s.

### 3.11 Keys

The shell sends `key CODE M` for each key typed in the window. If a child runs and `CODE` is from 1 to 255, the engine writes that one byte to the child's standard input. `M` is ignored. Because the pipe is non-blocking, the write fails when the pipe is full, and the key is lost. A program that never reads its input therefore cannot stall the engine. Codes of 256 and above, which are the cursor and function keys, are not passed on.

A program that asks whether a key is held, as `INKEY(-n)` does, reads it from a small file of shared memory, `struct gt_keys` in `apps/gamepane/gpcanvas.h`. At start the engine makes the file `/tmp/graphtask-keys-<pid>` with mode 0600, after removing any file of that name, and names it in `ROSLIN_GRAPHTASK_KEYS`, which every child inherits. A `held` line from the shell writes its four words of keys there, and a `focus` line whether the window has the caret. The cursor and function keys and the modifiers are among the keys held. The engine removes the file when it exits.

Under `ROSLIN_TARGET=graphtask`, libriscos's GamePane calls read keys from standard input with `poll()` and make A to Z lower case (`libriscos/gamepane.c`).

### 3.12 Screen banks and frame pacing

RISC OS lets a program draw in one screen bank while another is shown, and then show the finished bank, so that no frame is seen half drawn. A program selects the banks with OS_Byte 112 (the bank drawn in) and OS_Byte 113 (the bank shown), and waits for the display's vertical blank with OS_Byte 19. These calls change registers, not the stream, so ROSLIN carries them in the stream as a code of its own, described in [the bank control code](../key/K06-swi-wimp-vdu.md#56-the-bank-control-code).

```mermaid
sequenceDiagram
    participant P as Program
    participant L as libriscos
    participant E as vduengine
    participant S as Shell
    P->>L: OS_Byte 112, bank 2
    L->>E: VDU 23,31,R,L,1,2,0,0,0,0
    P->>L: drawing calls
    L->>E: VDU codes, drawn in bank 2
    P->>L: OS_Byte 113, bank 2
    L->>E: VDU 23,31,R,L,2,2,0,0,0,0
    E->>S: damage 0 0 W H
    P->>L: OS_Byte 19
    L->>E: VDU 23,31,R,L,3,0,0,0,0,0
    L-->>P: returns 20 ms after the last WAIT
    S->>E: shown
```

1. OS_Byte 112 or 113 takes the bank from the low byte of R1, and a value of 0 means bank 1. libriscos keeps the value for each call and returns the previous one in R1.
2. `swix_vdu_bank()` writes VDU 23,31,`R`,`L`,op,value,0,0,0,0 to standard output. Op 1 selects the bank drawn in, op 2 the bank shown, and op 3 is WAIT. It does this only when the stream goes to GraphTask and output is not redirected into a redraw or a sprite.
3. For WAIT, `swix_vdu_bank()` also paces the caller on `CLOCK_MONOTONIC`, at 20 ms a frame, which is 50 frames a second. Each WAIT sets its deadline 20 ms after the one before. If that deadline is still to come, the call sleeps until it with `nanosleep()`. On the first WAIT, or when the caller is already late, the call returns at once and the schedule restarts from the present time.
4. In the drivers, op 1 calls `Vdu::write_bank()` and op 2 calls `Vdu::display_bank()`. Op 3 has no effect there.
5. Drawing in a bank that is not shown leaves `changed` as it was, so the engine sends no damage for it. Showing a different bank sets `changed`.
6. Any mode change returns the drivers to a single bank.

Frame pacing is therefore done in the child by libriscos, not by the engine.

### 3.13 Ending the engine

1. The command `quit` sends `SIGTERM` to the child's group, ends the child as [section 3.10](#310-ending-a-child) describes, and exits with status 0.
2. End of file or an error on descriptor 3 sends `SIGTERM` to the child's group and exits with status 0, without waiting for the child.

With `run_quits 1`, an application that was started for one program ends with that program's window, and the shell's ending of its session ends the engine.

### 3.14 The welcome text

The commands `new` and `sample` write VDU 22,28 (select MODE 28) and then a short welcome text into the drivers. The text names GraphTask and says that a program dropped on the window or on GraphTask's icon is drawn there and receives the keys typed there. The engine then sends `inspect` and draws.

### 3.15 Offline replay

`vduplay STREAM OUTDIR` plays a file of VDU codes through a new `Vdu` and writes three files into `OUTDIR`. A file that cannot be created is skipped without a message, and `vduplay` still exits with status 0.

| File | Contents |
|---|---|
| `Screen` | The bank drawn in, one byte a pixel, top row first, `width * height` bytes |
| `Palette` | 256 entries of four bytes each, `&BBGGRR00`, in the host's byte order |
| `Mode` | One text line: the mode number, width, height and number of colours |

`tests/vdu-compare.py` runs each of its cases on the [farm](../glossary.md#f) and through `vduplay`, and compares the two `Screen` files byte for byte. It writes each case's files into `out/vdu-results/NAME/farm` and `out/vdu-results/NAME/roslin`, and prints one line a case: `same`, or how many bytes differ and the first that does. It uses BOX's VDU cases and farm runner (`compare.py` and `streams.py` in A7232ToolChain's `rosgd/tests/vdu`). The farm is RISC OS 5.30 on emulated Raspberry Pi 4 machines.

## 4. Requirements

- **M06-R01** The engine shall run at most one child program at a time, and shall end the running child before it starts another.
- **M06-R02** The engine shall start each child as the leader of a new process group.
- **M06-R03** The engine shall connect the child's standard output and standard error to one pipe whose bytes are the window's VDU stream.
- **M06-R04** The engine shall close descriptors 3 and 4 in every child.
- **M06-R05** The engine shall set `ROSLIN_TARGET=graphtask` in the environment of every child.
- **M06-R06** The engine shall write each `key` code from 1 to 255 as one byte to the running child's standard input without blocking.
- **M06-R07** The engine shall drop `key` codes outside 1 to 255.
- **M06-R08** The engine shall run a file as a source when its type has an executable runner and is not &E1F, &FE6 or &FF8.
- **M06-R09** The engine shall run an executable regular file that is not a source as itself.
- **M06-R10** The engine shall play any other readable file as VDU codes, from a fresh screen in MODE 28, except a source whose runner is missing and a compiled program that cannot run.
- **M06-R11** The engine shall send `error PATH cannot be read.` when a file to be played cannot be opened.
- **M06-R12** `runner_of()` shall use the value of `ROSLIN_RUNNER_<TYPE>` as the runner when that variable is set and not empty.
- **M06-R13** The engine shall take GamePane calls out of a child's output and draw them as VDU codes only when the child runs a Scheme or Smalltalk source.
- **M06-R14** The engine shall run `run SHELL|COMMAND` as the child `SHELL --shell COMMAND`.
- **M06-R15** The engine shall send `title` with the file's leaf, without its `,xxx` suffix, before it runs or plays a file.
- **M06-R16** The engine shall title a program named `!RunImage` with the name of its application directory without the `!`.
- **M06-R17** The engine shall send no further `damage` after a `damage` line until it receives `shown` or `page`.
- **M06-R18** The engine shall render the shown screen bank, never the bank drawn in when they differ.
- **M06-R19** The engine shall not write the page buffer when the page would extend past the end of the mapped buffer.
- **M06-R20** The engine shall ignore a `page` line whose width or height is outside 1 to 8192.
- **M06-R21** The engine shall send a `doc` line only when the mode number or the mode's size changes.
- **M06-R22** The engine shall report the mode number and whether a child runs in every `inspect` line.
- **M06-R23** The engine shall send `SIGTERM` to a child's process group about 1 s after closing its pipes and `SIGKILL` about 2 s after closing them, if the child has not exited.
- **M06-R24** The engine shall send `sound $ROSLIN_RES/Sounds/Beep.wav` for VDU 7 when `ROSLIN_RES` is set and not empty.
- **M06-R25** The engine shall exit with status 0 on `quit` or on end of file on descriptor 3.
- **M06-R26** The shell shall hand `!GraphTask -cmd BASIC ... PROGRAM` to `<BASIC$Dir>.!Run` when `BASIC$Dir` is set.
- **M06-R27** The shell shall end the application when the window of the one program it was started for is closed.
- **M06-R28** libriscos shall write OS_Byte 112, 113 and 19 into the stream as VDU 23,31,`R`,`L` with ops 1, 2 and 3 when `ROSLIN_TARGET` is `graphtask`.
- **M06-R29** libriscos shall hold a caller of OS_Byte 19 under GraphTask to a 20 ms schedule.
- **M06-R30** `vduplay` shall write the bank drawn in, the 256-entry palette and the mode line for a stream it is given.
- **M06-R31** The engine shall send the shell a `title` line, in UTF-8, when a program's stream gives a title with VDU 23,31,`R`,`L` ops 4 and 5.
- **M06-R32** The engine shall keep the keys held, as the shell's `held` lines give them, in the file that `ROSLIN_GRAPHTASK_KEYS` names, and shall remove the file when it exits.

## 5. Interfaces

### 5.1 Provided: engine commands

The shell sends these lines on descriptor 3. Each ends with a newline. Any other line is ignored.

| Line | Effect |
|---|---|
| `new` | Selects MODE 28, writes the welcome text, sends `inspect` and draws |
| `sample` | The same as `new` |
| `open PATH` or `open PATH\|NAME\|TYPE` | Runs or plays the file at `PATH`. The part from the first `\|` is ignored |
| `run SHELL\|COMMAND` | Runs the `*` command `COMMAND` through `SHELL --shell` |
| `key CODE M` | Writes byte `CODE` to the child's input if a child runs and `CODE` is from 1 to 255. `M` is ignored |
| `held K0 K1 K2 K3` | Writes the four words of keys held, in hexadecimal, into the file of the keys held |
| `focus 0\|1` | Writes whether the window has the caret into the same file |
| `page W H K O` | Binds a page of `W` by `H` pixels at byte offset `O` in the buffer. `K` is read and ignored. `W` and `H` must be from 1 to 8192 |
| `shown` or `shown ...` | The last frame is on the screen, so the next may be drawn |
| `quit` | Ends the child and exits with status 0 |

### 5.2 Provided: engine replies

The engine sends these lines on descriptor 3. A failed write ends that line silently.

| Line | When |
|---|---|
| `hello GraphTask 1 (ROSLIN's VDU drivers)` | Once, at start |
| `focus` and `keys` | Once, at start, when the file of the keys held has been made |
| `doc 1 MW MH MW MH` | At start, and whenever the mode number or size changes. The sizes are in 1/100 mm |
| `title LEAF` | When a file is opened or a command is run |
| `inspect MODE n\|Running\| \| ` or `inspect MODE n\|Finished\| \| ` | When a child starts or ends, after a file is played and after `new` |
| `damage 0 0 W H` | When a frame has been drawn into the page |
| `error TEXT` | When a program cannot be started, a file cannot be read or a source's language is missing |
| `sound PATH` | For VDU 7, when `ROSLIN_RES` is set |

The shell's handling of these lines is specified in [the shell's protocol](../key/K14-rosapps.md#53-the-shells-protocol).

### 5.3 Provided: the child's environment

| Item | Value |
|---|---|
| Descriptor 0 | The read end of the key pipe |
| Descriptors 1 and 2 | The write end of the VDU pipe |
| Descriptors 3 and 4 | Closed |
| `ROSLIN_TARGET` | `graphtask` |
| `ROSLIN_GRAPHTASK_KEYS` | The path of the file of the keys held |
| Process group | Its own, led by the child |

### 5.4 Provided: the stream extension

VDU 23,31,`R`,`L`,op,value,0,0,0,0 is ten bytes. VDU 23 codes 28 to 31 are left to programs by RISC OS, and the letters `R` and `L` mark the code as ROSLIN's.

| Op | Meaning | Effect in the drivers |
|---|---|---|
| 1 | The bank drawn in is `value` | `Vdu::write_bank()` |
| 2 | The bank shown is `value` | `Vdu::display_bank()` |
| 3 | WAIT, the end of a frame | None |
| 4 | Up to five more characters of the window's title, in the bytes from `value` on, ended by 0 if there are fewer | They are added to `Vdu::title_part` |
| 5 | The title is complete | `Vdu::title` is called with it, and the engine sends the shell a `title` line |

libriscos sends ops 1 to 3. ROSBAS's `GRAPHTASK` statement sends ops 4 and 5 (chapter K15).

A value of 1 or less means bank 1. Any other value means bank 2.

### 5.5 Provided: command lines

| Command | Meaning |
|---|---|
| `!GraphTask` | Opens a window with the welcome text |
| `!GraphTask FILE` | Runs or plays `FILE` in a new window. The application ends with that window |
| `!GraphTask -cmd COMMAND` | Runs the `*` command in a new window. The application ends with that window |
| `!GraphTask -cmd BASIC ... PROGRAM` | Hands `PROGRAM` to `!BASIC` when `BASIC$Dir` is set |
| `vduplay STREAM OUTDIR` | Plays a stream offline. Exits with 2 on wrong usage and 1 if the stream cannot be opened |
| `tests/vdu-compare.py [NAME...] [--machine M] [--vduplay PATH] [--retries N]` | Compares cases with RISC OS 5.30. The default machine is the first of the farm, the default player `out/host/vduplay` and the default number of retries 1. Exits with 1 if any case differs or fails on the farm |

The shell's general command line is specified in [the `!RunImage` command line](../key/K14-rosapps.md#55-the-runimage-command-line).

### 5.6 Used

| From | What |
|---|---|
| [ROSAPPS](../key/K14-rosapps.md) | The shell, its `AppConfig` reader, the engine link, the page buffer, the frame handshake, `run_quits` and the shared toolbar icons |
| [The Wimp and VDU](../key/K06-swi-wimp-vdu.md) | The VDU drivers, `struct Vdu`: `write()`, `render()`, `write_bank()`, `display_bank()`, the `changed` flag and the bell hook |
| [The SWI layer](../key/K05-swi-layer.md) | libriscos's raw stream under `ROSLIN_TARGET=graphtask`, and OS_Byte 19, 112 and 113 |
| [The OS layer](../key/K04-libriscos-os.md) | `os_read_var()`, `ro_file_type()`, `rosapps_linux_path()`, `ro_file_path()`, `os_cli()` and the `*` commands of `!Run` and `!Boot` |
| [TaskWindow and Throwback](M05-taskwindow-throwback.md) | The task window program's `--shell` mode |
| [BBC BASIC](../key/K15-bbc-basic.md) | `!BASIC`, which runs BASIC programs given to `-cmd BASIC` |
| [The game pane](M07-gamepane.md) | `apps/gamepane/gpvdu.h` and `apps/gamepane/gpdraw.h`, and the GraphTask target of `libriscos/gamepane.c` |
| [Language runtimes](M08-languages.md) | The runners named in [section 3.5](#35-choosing-a-runner) |
| [Sound](../key/K16-sound.md) | soundd, which plays the bell |
| [Build and test](../key/K20-build-test.md) | The Makefile rules, `tools/appicons.py`, the suite runner and the farm |
| Linux | `posix_spawnp()`, `pipe()`, `poll()`, `waitpid()`, `kill()`, `mmap()` and `/proc/self/exe` |

## 6. Configuration and files

### 6.1 `AppConfig`

`apps/graphtask/AppConfig` is read by the shell. Its format is specified in [the `AppConfig` file](../key/K14-rosapps.md#54-the-appconfig-file). The fields that matter to GraphTask are these.

| Field | Value | Meaning |
|---|---|---|
| `name` | `GraphTask` | The task name, which also turns on the shell's `-cmd` handling |
| `version` | `0.1 (11 Nov 2026)` | The version shown in the Info window |
| `purpose` | `Programs that draw, as RISC OS's VDU drivers draw` | The description |
| `icon` | `!graphtask` | The icon bar sprite |
| `types` | &E1F, &FE6, &A75, &A76, &A7B, &A73, &A6D, &18C, &A74, &ED1, &D22, &A72, &A89 | The file types it opens |
| `imports` | &FFF, &A71 | The file types it imports |
| `start` | `new` | The command for the window opened at start when no file or command is given |
| `new_line` | `new` | The command for a new window opened by a click on the icon bar icon or by the toolbar's New |
| `save_leaf` | `Screen` | The default leaf name for a save |
| `save_type` | `0x0` | Nothing is saved |
| `print_button` | `0` | Nothing is printed |
| `window` | `plain` | A plain window with no toolbar tools |
| `run_quits` | `1` | An application started for one program ends with its window |

The tools, actions, menus and exports are all empty. `pastes_text`, `places`, `props`, `view_toggles` and `rulers` are all 0.

### 6.2 The application directory

The Makefile's `graphtaskdir` rule builds `out/<target>/!GraphTask` with these files.

| File | Source |
|---|---|
| `AppConfig` | `apps/graphtask/AppConfig` |
| `!Boot,feb` | `apps/graphtask/Boot,feb` |
| `!Run,feb` | `apps/graphtask/Run,feb` |
| `!Sprites,ff9` | BOX's built `!GraphTask/!Sprites,ff9`, copied only if it exists |
| `!SpritesV,a6f` | The ROSAPPS shell's shared toolbar icons |
| `Engine-<suffix>` | `vduengine`. The suffix is `macos` for the host build, and `aarch64` or `x86_64` for the Linux targets |
| `!RunImage` | The shell, `rosapp` |

The rule then runs `tools/appicons.py` on the directory. The host engine is built with the host's C++ compiler, `-std=c++20 -O2 -Wall`. The Linux engines are built with `zig c++ -target <target>-linux-musl -static -std=c++20 -O2 -Wall` from `vduengine.cpp`, `vdu.cpp` and `vduplot.cpp`. `vduplay` is built for the host only, as `out/<host>/vduplay`. Application directories in general are described in [the high-level design](../01-high-level-design.md#113-application-directories).

### 6.3 Variables

| Variable | Kind | Use |
|---|---|---|
| `GraphTask$Dir` | System variable | The application's directory, set by `!Boot` and `!Run`. Other programs hand work to `<GraphTask$Dir>` |
| `TaskWindow$RunImage` | System variable | The task window's program for `-cmd`. The default is `taskwindow` |
| `BASIC$Dir` | System variable | When set, `-cmd BASIC` goes to `!BASIC` |
| `ROSLIN_TARGET` | Environment | Set to `graphtask` for every child |
| `ROSLIN_GRAPHTASK_KEYS` | Environment | Set to `/tmp/graphtask-keys-<pid>`, the file of the keys held |
| `ROSLIN_RES` | Environment | The resources directory that holds `Sounds/Beep.wav`. With it unset there is no bell |
| `ROSLIN_RUNNER_<TYPE>` | Environment | Overrides the runner for one type |
| `TCLLIBPATH` | Environment | Set by `runner_of()` for Tcl sources |

## 7. Errors and limits

### 7.1 Errors

| Condition | Result |
|---|---|
| `pipe()` fails when starting a child | `error The program could not be started.` |
| `posix_spawnp()` fails | `error LEAF could not be started.` |
| A file to be played cannot be opened | `error PATH cannot be read.` |
| A source's runner is missing | `error LEAF is a LANGUAGE program, and APP, which runs it, is not beside GraphTask.` |
| A compiled program is for another processor, or is not executable | An `error` line that says which |
| A malformed `page`, a `key` with no child or out of range, a `run` with no `\|` | Ignored |
| A write to descriptor 3 fails | That line is abandoned. `SIGPIPE` is ignored |
| End of file on descriptor 3 | The engine exits with status 0 |
| A VDU feature the drivers lack | Noted once on the engine's standard error as `vdu: WHAT is not done yet`, and otherwise ignored |
| An unknown mode number | Noted as `that mode`, and MODE 28 is used. MODE 7 is noted as `MODE 7 (teletext)` and also gives MODE 28 |
| A VDU 23 code the drivers lack | Noted as `that VDU 23 code` |
| PLOT codes 208 and above | Noted as `PLOT 208 and up (fonts, sprites)` |
| `WimpTask Run <BASIC$Dir>.!Run` fails | `rosapp: !BASIC could not be started: ERR` on the shell's standard error, and the command runs in GraphTask instead |

The shell reports `error` lines to the user. A child's own errors appear on its screen, because its standard error is part of the stream.

### 7.2 Limits

| Item | Limit |
|---|---|
| Programs per window | 1 |
| Page width and height | 1 to 8192 pixels |
| Read from descriptor 3 | 4096 bytes at a time |
| Read from the child | 16384 bytes at a time |
| One GamePane call | 2047 bytes, the rest dropped |
| Played file | Read 65536 bytes at a time |
| Child shutdown | `SIGTERM` at 1 s, `SIGKILL` at 2 s, polled every 10 ms |
| Frame pacing in libriscos | 20 ms (50 Hz) |
| Runner path | 1100 bytes |
| Child arguments | 6 slots, including the terminating null |
| Screen banks | 2 |
| Palette | 256 entries |
| Largest modes | 1056 by 256 and 800 by 600 pixels |
| Colours | 256 at most, stored as one byte a pixel |
| Memory asked by `!Run` | `WimpSlot -min 4000K` |

The modes, palettes and drawing limits of the drivers are given in [the VDU drivers section](../key/K06-swi-wimp-vdu.md#55-the-vdu-drivers).

### 7.3 Security

The engine runs whatever executable or source it is given with the user's rights. It relies on the desktop's general privilege model, described in [the high-level design](../01-high-level-design.md#10-security-and-privilege). The child cannot reach descriptors 3 and 4, because they are closed in the child and the engine's pipe ends are close-on-exec. Ending the process group ends everything the program started. Runner lookup trusts `ROSLIN_RUNNER_<TYPE>` and the applications directory beside the engine.

## 8. Verification

| Test | Suite | What it shows |
|---|---|---|
| `tests/vdubanktest.cpp` | `vdubanktest` | Drawing in the bank not shown is not seen and does not set `changed`. WAIT changes nothing. Showing the other bank shows its pixels and sets `changed`. Drawing in the shown bank is seen at once. A mode change returns to one bank. A title sent with ops 4 and 5 comes whole and draws nothing |
| `tests/vdu-compare.py` | Run against the farm | Screen memory from `vduplay` is byte-identical with RISC OS 5.30 for the cases `text28`, `scroll28`, `window28`, `pending28`, `palette28`, `vdu20_28`, `text32`, `text_c256`, `lines28`, `actions28`, `shapes28`, `fills28`, `copies28`, `ecf28`, `vdu528` and `worigin28` |
| `tests/rosappstest.cpp`, part `graphtask` | `rosapps-graphtask` | `!GraphTask` starts and opens its window. `tests/vdudemo`, dropped as `VduDemo,e1f`, is titled `VduDemo`, reports `Running`, and draws its red rectangle and green circle. Typing `x` and then `q` ends it, and it reports `Finished` |
| `tests/rosappstest.cpp`, part `rqgraphtask` | `rosapps-graphtask` | Started with a program, the application, its icon and its engine end when the window is closed. Started with no program, it stays |
| `tests/rosappstest.cpp`, parts `mojoshapes` and `mojoshapesapp` | `rosapps-mojodraw` | A Mojo program dropped on GraphTask is drawn, and `!Shapes` run from the Filer starts GraphTask titled `Shapes` |
| `tests/rosappstest_langs.inc`, parts `fasterbasic-gfx` and `lua` | `fasterbasic-gfx`, `ports-lua` | A FasterBASIC source and a Lua script dropped on GraphTask's icon are drawn and end |
| `tests/rosappstest_tw.inc`, part `python` | `ports-python` | A Python script that uses the gamepane module, dropped on GraphTask, is drawn in GraphTask's window |
| `tests/rosappstest_smalltalk.inc`, part `stmst` | `ports-smalltalk-mst` | A Smalltalk `.mst` program is drawn in a GraphTask window, through the GamePane calls on its output |
| `tests/rosappstest_code.inc`, part `codesdk` | `rosapps-codesdk` | The Code IDE's Run in GraphTask builds and draws its examples, and quitting GraphTask ends the run |
| `tests/rosappstest_strongedlang.inc`, part `strongedlang` | `ports-strongedlang` | StrongED's BASIC and Mojo modes draw in a GraphTask window |

`tests/vdudemo.cpp` is the test program. It selects MODE 28, prints yellow text, draws a red rectangle, a green circle and a blue triangle, and echoes the keys it reads until it reads `Q` or `q`. The suites and their runner are specified in [build and test](../key/K20-build-test.md).

## 9. Known limitations

- A window runs one program. Opening another file or running another command ends the first program.
- Only key codes 1 to 255 reach the program's input. Cursor keys, function keys and the modifiers are seen only as keys held.
- The drivers have no MODE 7 (teletext), no 32 768, 65 536 or 16 million colour modes, no sprite or font plotting (PLOT codes 208 and above), no VDU 23,7 or 23,8, and do not obey the direction bits of VDU 23,16.
- Every frame damages the whole page, and the screen is scaled by nearest neighbour.
- Nothing in the window can be saved or printed.
- BBC BASIC programs do not draw in GraphTask. `-cmd BASIC` hands them to `!BASIC`, which draws in its own window.
- Running a program needs Linux. On the macOS host build the language tests are skipped.
- `vduplay` writes the bank drawn in, not the bank shown.
- Keys that a program does not read are lost once the pipe is full.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), for engines and shells in general.
- [The glossary](../glossary.md).
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md), for the shell, the engine link and `AppConfig`.
- [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md), for the VDU drivers and the bank control code.
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md), for libriscos's output under GraphTask.
- [libriscos: the OS layer](../key/K04-libriscos-os.md), for system variables, file types and `*` commands.
- [TaskWindow and Throwback](M05-taskwindow-throwback.md), for the `--shell` program.
- [The game pane](M07-gamepane.md), for GamePane calls and their VDU form.
- [Language runtimes](M08-languages.md), for the runners.
- [Development tools](M09-dev-tools.md), for the Code IDE's Run in GraphTask and Mojo.
- [RISC OS's applications](M10-riscos-apps.md), for StrongED's BASIC and Mojo modes.
- [BBC BASIC](../key/K15-bbc-basic.md), for `!BASIC`.
- [Sound](../key/K16-sound.md), for the bell.
- [Build, packaging and test system](../key/K20-build-test.md), for the Makefile, the suites and the farm.

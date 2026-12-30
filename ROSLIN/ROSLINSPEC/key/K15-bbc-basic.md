# K15 BBC BASIC

[BBC BASIC](../glossary.md#b) on ROSLIN is [RISC OS](../glossary.md#r) 5's own BBC BASIC V interpreter, translated into C, running as an ordinary Linux program. The interpreter and the parts of RISC OS that it needs below the Wimp are linked into one process, `basengine`, which is a ROSAPPS [engine](../glossary.md#e). The application `!BASIC` is the ROSAPPS [shell](../glossary.md#s) over that engine. A bridge inside the engine connects BASIC's `SYS` statement, which calls a [SWI](../glossary.md#s), to ROSLIN's [Wimp](../glossary.md#w), so BASIC desktop programs run as real ROSLIN tasks. The component also includes the operating-system layer for compiled BASIC programs and the tokeniser that Edit's BASIC mode uses.

## 1. Purpose

The component exists so that BBC BASIC programs run on ROSLIN with the behaviour they have on RISC OS 5.30. It serves four kinds of use:

- interactive BASIC at the `>` prompt, in a `!BASIC` window;
- a program opened in `!BASIC` by a double-click, a drop or a menu, whose screen is drawn in the window;
- a program run on its own with no window, by `*BASIC -quit FILE`, from a [task window](../minor/M05-taskwindow-throwback.md), or as the body of a desktop application such as ChangeFSI;
- BASIC desktop programs that call the Wimp through `SYS`, including RISC OS's own `!Chars` and ChangeFSI, hand-written Wimp programs and [Declaritive](K13-declaritive.md) programs.

It also provides two smaller services to the rest of ROSLIN:

- the operating-system layer of ROSBAS, so that `*RosBas` and `*RosBasRun` can compile a BASIC program into a native ROSLIN program;
- `bastxt_tokenise()` and `bastxt_detokenise()`, which [RISC_OSLib](K09-risc-oslib.md) calls for Edit's BASIC mode.

## 2. Scope and context

The component covers these files:

| File | Contents |
|---|---|
| `apps/basic/basengine.c` | The engine: the main loop, the engine protocol, drawing, keys, the mouse, the supervisor-prompt sequence, the alone mode, temporary directories, fault reports and printing |
| `apps/basic/swi_bridge.c`, `apps/basic/swi_bridge.h` | The native runtime modules that carry the Wimp, Hourglass, Declaritive, Synth, GamePane, Gamepad, Joystick, DragASprite, TaskManager, Squash, DDEUtils, TaskWindow and PDriver SWIs and ROSLIN's `*` commands, the register bridge, HostFS disc mounting, the Choices directory and the redraw-to-sprite hooks |
| `apps/basic/print_bridge.c` | Printing by a BASIC program: the `printer:` filing system, the job handles and the picture that a rectangle is drawn in |
| `apps/basic/audio_ring.c`, `apps/basic/audio_ring.h` | The runtime's audio sink, which writes an [ASND ring](../glossary.md#a) |
| `apps/basic/mouse_read.c` | The wrapper around the runtime's OS_Mouse that tells the engine which buttons the program read |
| `apps/basic/cfsi_add.c`, `apps/basic/cfsi_jmem.c` | The addition of the CFSI, ZLib and CompressPNG modules for ChangeFSI, and libjpeg-turbo's memory manager for CFSI, in the box engines only |
| `apps/basic/AppConfig`, `apps/basic/Run,feb`, `apps/basic/Boot,feb`, `apps/basic/Types,ff9` | The `!BASIC` application's configuration, `!Run`, `!Boot` and file-type icons |
| `apps/rosbas/rb_os_roslin.c`, `apps/rosbas/rosbas.mk` | The ROSBAS runtime's operating-system layer and its build |
| `rlib/basic/bastxt.c`, `rlib/basic/rosgd/cpu.h` | RISC_OSLib's `bastxt` in C |
| `tools/build-basic.sh`, `tools/bas_png_none.c` | The build of `libbbc.a`, the interpreter library, and the stub that stands in for the library's PNG writer |

Several terms recur in this document:

- **Tier 3** is [BOX](../glossary.md#b)'s hand translation of RISC OS 5's BASICVFP ROM into C. The **[twin](../glossary.md#t)** is the generated file `rom_basicvfp_t3.c` with the hand-written units appended. Its output is compared byte for byte with the output of RISC OS 5.30 on the [farm](../glossary.md#f).
- **The runtime** is BOX's hosted runtime for RISC OS code: the kernel's SWIs, the VDU drivers and the modules below the Wimp (FileSwitch, SpriteExtend, ColourTrans, Draw, FontManager, the sound modules and others). It comes from `src/BBCBASICVforMac` in the same tree.
- **The arena** is the runtime's BASIC memory. It is addressed by 32-bit addresses. The runtime's `ros_ptr()` turns an arena address into a host pointer, and `ros_addr()` turns a pointer back.
- **The runtime's RMA** is the runtime's own module heap (`ros_rma_alloc()`), inside the arena. It is private to the engine and is unrelated to ROSLIN's lack of a shared [RMA](../glossary.md#r).
- **The supervisor's prompt** is the runtime's `*` command line. The engine starts BASIC and programs from it.
- **Alone mode** is the engine run as `basengine -run PROGRAM`, with no shell and no window.
- **HostFS** is BOX's filing system for Linux files, described in [the glossary](../glossary.md#h).

Other RISC OS terms, such as [VDU](../glossary.md#v), [sprite](../glossary.md#s), [OS unit](../glossary.md#o), [mode](../glossary.md#m), [module](../glossary.md#m), [Obey file](../glossary.md#o), [file type](../glossary.md#f), [system variable](../glossary.md#s) and [task window](../glossary.md#t), are defined in the glossary.

```mermaid
flowchart TD
    Shell["!BASIC shell: rosapp"]
    Eng["basengine"]
    Interp["Tier 3 interpreter and runtime: libbbc.a"]
    Bridge["SWI bridge: swi_bridge.c"]
    Ring["ASND ring in the page buffer"]
    Lib["libriscos register layer"]
    Wimpd["wimpd"]
    Soundd["soundd"]
    Synth["Music service"]
    Filer["Filer"]
    TW["Task window, ChangeFSI, runarm32"]
    Shell -- "fd 3 lines, fd 4 page" --> Eng
    Eng --> Interp
    Interp -- "SYS" --> Bridge
    Bridge --> Lib
    Lib --> Wimpd
    Lib --> Synth
    Lib --> Filer
    Interp -- "sound modules" --> Ring
    Shell -- "ring offset" --> Soundd
    Soundd -.-> Ring
    TW -- "!RunImage -run" --> Eng
```

The [ROSAPPS specification](K14-rosapps.md) describes the shell and the engine protocol in general. This document describes what the BASIC engine sends and accepts, and everything inside the engine.

## 3. Responsibilities

The component:

- runs the tier 3 interpreter and the runtime in one Linux process, interactive at the `>` prompt or running an opened program;
- speaks the ROSAPPS engine protocol on descriptor 3 and draws BASIC's screen into the shared page on descriptor 4;
- turns the shell's Wimp key codes, pointer positions, button changes and held-key bitmap into BASIC's keyboard, `MOUSE`, OS_Mouse and `INKEY(-n)` state;
- starts BASIC and programs at the supervisor's prompt, detects when a program has ended, and makes a running program quit when another is opened;
- maps Linux paths to the runtime's file names by mounting each top-level Linux directory as a HostFS disc;
- runs an application's program in place, with `<App>$Dir` and `<App>$Path` set, and gives the runtime the user's Choices directory;
- runs a program alone for `*BASIC -quit`, task windows, ChangeFSI and [runarm32](../minor/M14-runarm32.md), with the task window's terminal as its keyboard;
- answers `SYS` calls to the Wimp, Hourglass, Declaritive and Synth SWI chunks through libriscos's typed SWI table;
- converts file names in Wimp file-transfer messages in both directions;
- captures a Wimp program's VDU drawing during a redraw into a sprite and hands its pixels to libriscos;
- provides the `*Filer_*`, music and ROSLIN `*` commands to BASIC;
- feeds the runtime's sound output into an ASND ring for [soundd](K16-sound.md), in the shell's buffer or, alone, in one of its own;
- prints BASIC's screen as a sprite;
- carries ChangeFSI's C module on the box builds;
- removes its temporary directories when it ends, and reports a fatal fault on standard error;
- provides the ROSBAS runtime's operating-system layer for compiled programs;
- provides `bastxt_tokenise()` and `bastxt_detokenise()` for Edit's BASIC mode.

## 4. Requirements

Each requirement traces to a [high-level requirement](../01-high-level-design.md#3-design-requirements) where one applies.

| Id | Requirement | Traces to |
|---|---|---|
| K15-R01 | Each `!BASIC` document shall run the tier 3 interpreter and the runtime in a `basengine` process of its own. | HLD-R01 |
| K15-R02 | The engine shall draw BASIC's screen only into the page that the shell's latest `page` line describes, and only when that page fits inside the descriptor 4 buffer. | HLD-R17 |
| K15-R03 | The engine shall send a `damage` line only after the shell has answered the previous one with `shown`, or has sent a new `page` line. | HLD-R17 |
| K15-R04 | The engine shall send a `doc` line whenever the size or the generation of BASIC's screen mode changes. | HLD-R17 |
| K15-R05 | The engine shall show neither the supervisor prompt's `*` nor the line it types to start BASIC or a program. | |
| K15-R06 | When a program is opened while BASIC or another program has the keyboard, the engine shall send Escape and type `QUIT` 10 ticks later, and shall start the new program only at the supervisor's prompt. | |
| K15-R07 | When an opened program ends, the engine shall leave its screen as the program left it, and shall start BASIC only when the next key arrives. | |
| K15-R08 | A program that lies directly inside an application directory shall run in place, with `<App>$Dir` and `<App>$Path` set to that directory. Any program `Prog` shall have the directory it was opened from in `<Prog>$Dir`, if its name is letters, digits and `_` and not a library application's, also where it is run from a copy. | |
| K15-R09 | A program outside an application directory whose leaf ends in `,fd1` or `,fff` shall run from a copy whose name has no type suffix. | HLD-R26 |
| K15-R10 | The engine shall turn the Wimp key codes &180 to &1AF into BASIC's codes &80 to &AF. | |
| K15-R11 | The engine shall store each `held` bitmap in the runtime's host key state, so that `INKEY(-n)` reads it. | |
| K15-R12 | A button release shall reach the program only after the program has read the button down, or after 80 ms (a program that has never read the mouse) or 2000 ms (one that has) from the press. | |
| K15-R13 | In alone mode the engine shall run one program without descriptors 3 and 4, and shall exit with status 0 if the program ends without an error and 1 otherwise. | |
| K15-R14 | In alone mode with `ROSLIN_TASKWINDOW` set, the engine shall pass its terminal's input to the program with LF turned into CR, and shall restore the terminal's settings when it ends. | |
| K15-R15 | Every `SYS` call to the Wimp, Hourglass, Declaritive and Synth chunks shall be answered through libriscos's typed SWI table, and the bridge shall hold no window state. | HLD-R14 |
| K15-R16 | A SWI that neither the typed table nor a module of the runtime holds shall fail with error &1E6 and shall be recorded in the missing-SWI log, and so shall a SWI asked for by a name that neither knows. | HLD-R14 |
| K15-R17 | Wimp_ReadSysInfo shall fail with error &1E6. | |
| K15-R18 | A pointer register with the value 0 or &FFFFFFFF shall pass through the bridge unchanged. | HLD-R14 |
| K15-R19 | The file name in a DataSaveAck, DataLoad, DataLoadAck or DataOpen message shall be a Linux path when the program sends it and a name on one of the engine's discs when the program receives it. | HLD-R26 |
| K15-R20 | The bridge shall convert Wimp_PollIdle's time from the runtime's monotonic clock to libriscos's. | |
| K15-R21 | A Wimp program's VDU output during a redraw shall be drawn into a 32 bpp sprite whose pixels are handed to libriscos for the window. | HLD-R08 |
| K15-R22 | On Linux, Wimp_SlotSize shall resize the runtime's application space. | |
| K15-R23 | The engine shall write its sound only into the ASND ring and shall open no sound device. | HLD-R18 |
| K15-R24 | The audio pump shall write 441 frames every 10 ms, and shall move the ring's read index to leave 2205 frames when more than 8820 are queued. | HLD-R18 |
| K15-R25 | The engine shall remove its temporary directories when it exits normally, and shall remove the files it created when it receives SIGTERM, SIGINT or SIGHUP. | |
| K15-R26 | A fatal signal for which the runtime installed no handler shall be reported on standard error with the program counter and the callers before the engine ends. | HLD-R04 |
| K15-R27 | A `printpage` request shall write BASIC's screen as a sprite file of one 32 bpp sprite. | |
| K15-R28 | A ROSBAS program's heap and stack shall lie below 2 GB. | HLD-R15 |
| K15-R29 | A ROSBAS program shall refuse `CALL` and `USR` with an error. | |
| K15-R30 | A ROSBAS program shall report an unhandled error with its line number and exit with status 1. | |
| K15-R31 | `bastxt_tokenise()` and `bastxt_detokenise()` shall produce the same bytes as RISC_OSLib's `bastxt` over RISC OS 5.30's BASIC. | |
| K15-R32 | `bastxt` shall map the BASIC ROM image read-only at its ROM address without replacing any existing mapping, and shall raise error &1E7 when it cannot. | HLD-R15 |
| K15-R33 | `basengine` shall build as a static musl program for `aarch64` and `x86_64` Linux, and as a host program for the Mac. | HLD-R27 |
| K15-R34 | The `aarch64` and `x86_64` engines shall carry the CFSI, ZLib and CompressPNG modules. | |
| K15-R35 | Every `SYS` call to the GamePane chunk (&C0280 to &C0297) shall be answered through libriscos's typed SWI table, as for the chunks of K15-R15. | HLD-R14 |
| K15-R36 | The sprite file named in `GamePane_LoadSprites`' R1 shall reach libriscos as a Linux path. | HLD-R26 |
| K15-R37 | In alone mode with `ROSLIN_TARGET` set to `gamepane`, the engine shall set its own `GamePane$Dir` to the desktop's, in its own form, before it runs the program. | HLD-R26 |
| K15-R38 | The bridge shall answer `GamePane_Tiles` with reason 0 or 6 through libriscos's typed game pane calls, with R2 (reason 0) or R4 (reason 6) made a host pointer into BASIC's memory, since the typed table holds those registers as 32-bit numbers. | HLD-R14 |
| K15-R39 | In alone mode, unless `ROSLIN_TARGET` is `gamepane`, when the program calls `OS_Byte` 129 with R2 = &FF and R1 from &80 to &FF (`INKEY(-1)` to `INKEY(-128)`), the engine shall answer whether internal key (R1 EOR &FF) is held from wimpd's keys held (libriscos's `os_keys_held`), read when the call is made. | HLD-R14 |
| K15-R40 | While a program redraws a window (from `Wimp_RedrawWindow` or `Wimp_UpdateWindow` to the last `Wimp_GetRectangle`), each character it writes shall go to the VDU drivers alone, drawn in the window, and not to the engine's standard output. | HLD-R14 |
| K15-R41 | When a program calls `Wimp_CreateMenu` with R1 one of its own windows (a dialogue box opened as a menu), the bridge shall pass R1 to libriscos as the window's handle, not as an address in BASIC's memory. | HLD-R14 |
| K15-R42 | Every Linux name that the engine or the bridge gives the runtime shall spell a space as a hard space (&A0) and a Latin-1 character as its one byte, as the runtime's HostFS spells a host's names, and every name it gives back to libriscos shall spell them as Linux does; a Linux name with a space that it puts in a command for libriscos shall be in double quotes. | HLD-R26 |
| K15-R43 | When BASIC starts and before each program, the engine shall mount every disc the Filer shows (libriscos `ro_disc_names()`: Home, the mounted filing systems, the shares and the sticks), except Linux's root, as a HostFS disc of the same name, so that `HostFS::Home.$.x` is the same file in `!BASIC` as everywhere else. | HLD-R26 |
| K15-R44 | When the shell is started with a program and further words (`!BASIC FILE ARGS`, as `Alias$@RunType_FFB` gives them), it shall send `args ARGS` before `open FILE`, or pass them after the file on a line of their own to a copy already running, and the program shall find them after its name in `OS_GetEnv`. | HLD-R14 |
| K15-R45 | In editor mode (section 8.16), the engine shall report the program's start, each error with its number and line, each return to the `>` prompt, and the program BASIC holds there, so that `!BASIC`'s editor can follow them; an error with neither a number nor a line shall not be reported. | HLD-R14 |
| K15-R46 | While the editor's debugger is on (`debug 1`), the engine shall stop a program at the start of each line that has a breakpoint, and at the next line after `step`, report the line, and wait until `go` or `step`, with the screen and the keys working; Escape while stopped shall stop the program as Escape does. While it is off the interpreter shall behave as before, its output byte for byte the same. | HLD-R14 |
| K15-R47 | While a program is stopped, `vars NAMES` shall report each named variable's value as BASIC holds it at that moment (an integer, a real, a string), or that it has none yet. | HLD-R14 |
| K15-R48 | While a program is stopped by the debugger, the engine shall report the `PROC`s and `FN`s it is in, the innermost first, each with the line it was called from; a call that has returned, by `ENDPROC`, `=` or an error, shall not be reported. | HLD-R14 |
| K15-R49 | While the debugger is on, the engine shall stop a program at the start of the line after a line that changed a watched variable's value (its making included), and report the variable, its value before and after, and the line that changed it. | HLD-R14 |
| K15-R50 | A breakpoint with a condition shall stop a program only when the condition holds as the line starts: the variable named compared with the number or string given; a variable not made yet shall not hold it. | HLD-R14 |
| K15-R51 | While a program is stopped by the debugger, `set NAME VALUE` shall set a variable the program has made: an integer to a whole number, a real to a number, a string to one no longer than it is; anything else shall be refused with the reason, and the variable left as it was. | HLD-R14 |
| K15-R52 | When BASIC, started at the window's prompt, ends by `QUIT`, the engine shall end the run as for a program that has ended: the supervisor's `*` prompt shall not be shown, the status shall be `Finished`, and the next key shall start BASIC again. | HLD-R14 |
| K15-R53 | Where a program holds `REM {DIALECT WIMP}`, or `rosbas` is given `--dialect wimp`, ROSBAS shall compile the desktop dialect's statements and properties (WIMPBASIC.md); otherwise it shall compile BBC BASIC as before, to the same C. | HLD-R14 |
| K15-R54 | With the dialect on, ROSBAS shall compile a program that BBC BASIC accepts without an error or a warning to the same C as with it off, names spelt like the dialect's words included. | HLD-R14 |
| K15-R55 | When a control that has a handler is clicked, `EVENTS` shall call the handler's procedure; when the last window has closed or the desktop has asked the task to quit, `EVENTS` shall return. | HLD-R14 |
| K15-R56 | If an error reaches no handler in a program that has made a window or used `TASK`, then the program shall show the error and its line in the Wimp's error box before it ends as K15-R30 says. | HLD-R14 |
| K15-R57 | When ROSBAS compiles `LOAD WINDOW`, it shall take the window from the file of layouts into the program, so that the program runs without the file. If the file or the window is not there, or the file is damaged, then it shall refuse the program and say where. | HLD-R14 |
| K15-R58 | When a control or menu item of a window made by `LOAD WINDOW` gives an event that the layout names, `EVENTS` shall call `PROCwindow_event`, unless the program gave that control a procedure with `ON CLICK` or `ON CHANGE`. ROSBAS shall warn of each such event that has no procedure. | HLD-R14 |
| K15-R59 | When the user closes a window, chooses Quit, or the desktop asks the task to quit, `EVENTS` shall call the procedure that `ON CLOSE`, `ON CLOSE TASK` or the layout's `quit` event gives it. If the procedure uses `CANCEL EVENT`, or an error stops it, then the window shall open again, or the program shall go on, except after Message_Quit, when it shall end. | HLD-R14 |
| K15-R60 | `TEXT$(` shall give the first 255 characters of a control's text and `LENGTH(` the number of all of them, `PART$(` shall give any 255 of them, and `TEXT$(` with `+=` shall add to a text of any length without losing any of it. | HLD-R14 |
| K15-R61 | While a window's `UNSAVED(` is `TRUE`, the program shall object to Message_PreQuit until its procedure has agreed to quit. | HLD-R14 |
| K15-R62 | When an item of a window's `MENU` or of `ICONBAR`'s menu is chosen, or the icon is clicked, `EVENTS` shall call its procedure. The item called `quit` shall end the program as Quit does (K15-R59). | HLD-R14 |
| K15-R63 | When a `SAVEBOX` gives a file to write, `EVENTS` shall call its procedure with the name, and when the procedure returns it shall tell the receiver that the file is there. If the procedure uses `CANCEL EVENT`, or an error stops it, then the receiver shall not be told. | HLD-R14 |
| K15-R64 | When a file is let go over a window or the icon that has an `ON DROP`, `EVENTS` shall call its procedure with the file's name and type. If the data came by memory transfer, then the runtime shall put it in a file first, and delete that file when the procedure returns. | HLD-R14 |
| K15-R65 | `LOAD TEXT` and `SAVE TEXT` shall move a text of any length between a file and a text area without losing any of it. A file loaded as Latin-1 or as UTF-8 shall be saved as it was. If the file has a zero byte, then `LOAD TEXT` shall raise an error and leave the text as it was. | HLD-R14 |
| K15-R66 | If a program names a procedure for typing in a layout's field, and the layout does not say whether the field is `live`, then ROSBAS shall warn that typing does not call it. | HLD-R14 |
| K15-R67 | When a window with a `CANVAS` has been made, and after each `REDRAW` of it, `EVENTS` and `POLL` shall call its procedure once, with what the procedure plots and prints going to a picture of the canvas and with the origin at its bottom left. The window shall show that picture in every redraw without calling the program. | HLD-R14 |
| K15-R68 | If an error stops a `CANVAS`'s procedure, then the program's output shall go back to where it went before, at the next `EVENTS`. | HLD-R14 |
| K15-R69 | When the pointer is pressed on a `CANVAS`, `EVENTS` shall call the procedure of `ON CLICK`, and when it moves with a button held or is let go, the procedure of `ON DRAG`, with its place from the canvas's bottom left in `EVENT("x")` and `EVENT("y")`. | HLD-R14 |
| K15-R70 | While `ON TIME n` is in force, `EVENTS` shall call its procedure every `n` centiseconds, shall take the Wimp's events between two calls, and shall not make up for times that were missed. | HLD-R14 |
| K15-R71 | When a key comes to a window of the program and no field takes it, `EVENTS` shall call the procedure that `ON KEY` names for its code, and shall give the key to Wimp_ProcessKey if there is none. | HLD-R14 |
| K15-R72 | `POLL` shall deal with the events that are waiting and return, with the event of the procedure that called it as it was. A `POLL` inside a procedure that a `POLL` called shall do nothing. | HLD-R14 |
| K15-R73 | When `GRAPHTASK` runs outside a GraphTask window, the runtime shall start `!GraphTask` with the program as its file and end the program; inside one, it shall give the window the title. `FRAME` shall show the bank drawn in, wait for the next fiftieth of a second, and draw in the other. | HLD-R14 |
| K15-R74 | Every `SYS` call to the Gamepad and Joystick chunks shall be answered through libriscos's typed SWI table, and `ADVAL` 0 to 4 (`OS_Byte` 128) from the game controllers ([M34](../minor/M34-game-controllers.md)). | HLD-R14 |
| K15-R75 | Every `SYS` call to the DragASprite, TaskManager, Squash, DDEUtils, TaskWindow and PDriver chunks shall be answered through libriscos's typed SWI table, and every address returned shall be one in BASIC's memory. | HLD-R14 |
| K15-R76 | What a program draws between PDriver_DrawPage and PDriver_EndJob shall be on the printed page and not on the screen, over the rectangle's background. | HLD-R14 |
| K15-R77 | In alone mode the engine shall give the runtime, before the program starts, each of the desktop's system variables that the runtime has not, and shall give the desktop, when the program has ended, each variable that the program set, changed or removed. File names shall be in the receiver's form. The variables that each side keeps to itself are `Alias$*`, `File$*`, `Sys$*`, `Key$*`, `CLI$*`, `Run$*`, `Font$*`, `Choices$*`, `FileSwitch$*` and `Obey$Failed*`. | HLD-R14 |

## 5. Interfaces provided

### 5.1 Engine protocol, shell to engine

The shell writes lines ending in LF on descriptor 3. The engine reads them into a buffer of 8192 bytes. A line longer than the buffer is dropped, tail included.

| Line | Meaning |
|---|---|
| `new`, `sample` | Nothing is done. BASIC's prompt is there from the start. |
| `open PATH[\|name]` | Run the program at the Linux path `PATH`. Anything after `\|` is ignored. |
| `key CODE` | A key typed, as a Wimp key code. |
| `held A B C D` | The keys held, as four hexadecimal words of a bitmap indexed by RISC OS internal key number. |
| `press X Y M`, `dclick X Y M` | A button pressed at page pixel (X, Y). Bit 3 of M (value 8) means ADJUST. Otherwise it is SELECT. |
| `drag X Y M` | The pointer moved with a button held. Only the position is used. |
| `release X Y M` | The buttons released. |
| `pointer X Y` | The pointer moved. |
| `page W H K O` | The page is W by H pixels at byte offset O in the descriptor 4 buffer. K is read and not used. |
| `shown` | The last damage is on the screen. |
| `printstart` | The start of a print job. |
| `printpage PG DPI PATH` | Write page PG to the file at PATH. |
| `args TEXT` | The arguments of the next program opened (K15-R44). |
| `menu 3 0`, `menu 3 1` | The window's Program menu: start the editor ([section 8.16](#816-the-editors-lines)). |
| `quit` | Print the sound meter on standard error and exit with status 0. |

End of file on descriptor 3 also ends the engine with status 0.

### 5.2 Engine protocol, engine to shell

| Line | When it is sent |
|---|---|
| `hello BASIC 1 (RISC OS 5's BBC BASIC V, BOX's tier 3)` | At start-up. |
| `keys` | At start-up, right after `hello`. It asks the shell for `held` lines. |
| `doc 1 MW MH MW MH` | When the mode's size or generation changes. MW and MH are the screen's size in hundredths of a millimetre, computed as (OS units / 2) × 10000 / 354. |
| `inspect W x H, B bpp\|STATUS\| \| ` | With every `doc`, and whenever the supervisor's prompt starts or stops reading. STATUS is `Ready`, `Running` or `Finished`. |
| `damage 0 0 W H` | After the page is drawn. The whole page is always given. |
| `title LEAF` | When a program is opened. LEAF is the leaf name up to its first comma. |
| `audio 67108864` | Once, after the first `page` line, when the buffer holds the sound ring. |
| `printpage PG 1` | When the sprite file is written. |
| `error TEXT` | On the failures listed in [errors and failure](#10-errors-and-failure). |

### 5.3 The page buffer and the sound ring

Descriptor 4 is a shared-memory file that the shell creates. The engine maps all of it with `MAP_SHARED`, readable and writable. The page is written at the offset the `page` line gives, as 4 bytes a pixel in the order red, green, blue, alpha, with alpha 255. The engine decodes the screen as blue, green, red, alpha and swaps red and blue as it scales. The ASND ring starts at byte offset 67108864 (64 MiB), described in [the ASND ring](#72-the-asnd-ring).

### 5.4 Alone mode

`basengine -run PROGRAM [ARGS]` runs one program with no shell. The shell's `!RunImage -run P ARGS` execs it: the shell turns `P` into a Linux path with `ro_host_path()` and runs `.engine/Engine-<arch>` if that is executable, and otherwise `Engine-<arch>`. `<arch>` is `macos`, `aarch64` or `x86_64`.

In alone mode:

- the engine looks for `PROGRAM`, then `PROGRAM,ffb`, then `PROGRAM,fd1`, and fails with status 1 if none is there;
- each argument that starts with `/` is turned into the runtime's name for it;
- when the last argument starts with `-`, a trailing space is added to the command line, because ChangeFSI tells from `-wimp ` with its space that it was given no file;
- standard output is a duplicate of standard error;
- the application space for the program is `WimpSlot -next 640K`, or the value of `$BASENGINE_SLOT`;
- the program runs as `BASICVFP -quit NAME ARGS`;
- the program's sound goes into a ring that the engine makes, and passes to soundd itself with `sound_stream()` when the program first makes a sound.

### 5.5 The `!BASIC` application

The application directory holds `!RunImage` (the shell), `Engine-macos`, `Engine-aarch64` or `Engine-x86_64` (the engine), `AppConfig`, `!Boot`, `!Run`, `!Sprites`, `!SpritesV`, `Types`, `Editor` (the BASIC editor) and `Examples`. `Examples` holds Declaritive's BASIC examples and ROSLIN's `declaritive/examples/*,fd1`.

`!Boot` sets these [aliases](../glossary.md#a):

| Variable | Value | Effect |
|---|---|---|
| `Alias$@RunType_FFB` | `Run <BASIC$Dir>.!Run %*0` | A double-clicked BASIC program opens in `!BASIC`. |
| `Alias$@RunType_FD1` | `Run <BASIC$Dir>.!Run %*0` | The same for BASIC kept as text (&FD1). |
| `Alias$@EditType_FFB`, `Alias$@EditType_FD1` | `Run <BASIC$Dir>.Editor %*0` | Shift and a double-click opens the program in the editor. |
| `Alias$BASIC` | `Run <BASIC$Dir>.!RunImage -run %*1` | `*BASIC -quit FILE ARGS` runs FILE alone, with its arguments. |
| `Alias$BASIC64` | `Run <BASIC$Dir>.!RunImage -run %*1` | The same, by RISC OS's other name. |

`!Run` sets `BASIC$Dir`, loads the icons, runs `WimpSlot -min 4000K` and runs `!RunImage` with its arguments. The `AppConfig` keys that matter here are:

| Key | Value | Meaning in the shell |
|---|---|---|
| `types` | &FFB, &FD1, &FFF | The file types the application opens |
| `imports` | &FFF | The file type it accepts by a drop |
| `window` | `plain` | A window with no toolbar or rulers |
| `run_quits` | 1 | Started for one program, the application ends when that window closes |
| `fit`, `refit` | 1, 1 | The window fits the document's size, and fits again when it changes |
| `save_leaf` | `Screen` | The leaf name offered when the screen is saved |

### 5.6 SWIs and commands added to the runtime

`bas_swi_bridge()` adds fifteen native modules of ROSLIN's to the runtime, and BOX's Territory Manager with the UK's territory. On the box builds `bas_cfsi_add()` adds three more.

| Module | SWI chunk | SWIs | Commands | Name and version in the help string |
|---|---|---|---|---|
| WindowManager | &400C0, prefix `Wimp` | 64 | none | `WindowManager 5.00 (11-Nov-26)` |
| Hourglass | &406C0, prefix `Hourglass` | 8 | none | `Hourglass 2.00 (11-Nov-26)` |
| Declaritive | &C0380, prefix `Declaritive` | 24, of which 5 are reserved | none | `Declaritive 0.11 (11-Nov-26)` |
| ROSLINFiler | none | none | `*Filer_Run`, `*Filer_OpenDir`, `*Filer_CloseDir`, `*Filer_Boot` | `ROSLINFiler 2.00 (13-Nov-26)` |
| Synth | &C03C0, prefix `Synth` | 16 | `*PlayABC`, `*PlayMIDI`, `*MusicStop`, `*MusicStatus`, `*MusicEngine`, `*SoundFont`, `*MusicRender` | `Synth 1.00 (14-Nov-26)` |
| GamePane | &C0280, prefix `GamePane` | 24 | none | `GamePane 1.00 (26-Nov-26)` |
| Gamepad | &C04C0, prefix `Gamepad` | 6 | none | `Gamepad 1.00 (22-Dec-26)` |
| Joystick | &43F40, prefix `Joystick` | 3 | none | `Joystick 1.00 (22-Dec-26)` |
| DragASprite | &42400, prefix `DragASprite` | 2 | none | `DragASprite 0.21 (28-Dec-26)` |
| TaskManager | &42680, prefix `TaskManager` | 4 | none | `TaskManager 1.54 (28-Dec-26)` |
| Squash | &42700, prefix `Squash` | 2, of which libriscos answers `Decompress` | none | `Squash 0.31 (28-Dec-26)` |
| DDEUtils | &42580, prefix `DDEUtils` | 10, of which libriscos answers the five `Throwback` SWIs | none | `DDEUtils 0.01 (28-Dec-26)` |
| TaskWindow | &43380, prefix `TaskWindow` | 1 | none | `TaskWindow 0.85 (28-Dec-26)` |
| PDriver | &80140, prefix `PDriver` | 30 ([section 8.13](#813-printing)) | none | `PDriver 3.41 (28-Dec-26)` |
| ROSLINCommands | none | none | `*TaskWindow`, `*WimpTask`, `*IconSprites`, `*WimpTheme`, `*MachineInfo`, `*Printers`, `*PrintTo`, `*RosBas`, `*RosBasRun`, `*Mojo` | `ROSLINCommands 1.00 (16-Nov-26)` |
| CFSI (boxes only) | &C0140 | `CFSI_Readers`, `CFSI_Devious`, `CFSI_Generate` | none | BOX's |
| ZLib, CompressPNG (boxes only) | BOX's, CompressPNG at &59E00 | BOX's | none | BOX's |

The WindowManager module carries all 64 of RISC OS's Wimp SWI names, from `Wimp_Initialise` to `Wimp_AutoScroll` and two reserved names, so that `SYS` by any Wimp name is found. The Hourglass names are `On`, `Off`, `Smash`, `Start`, `Percentage`, `LEDs`, `Colours` and `Reserved7`. The Declaritive names are `Initialise`, `CloseDown`, `Create`, `Delete`, `Open`, `Close`, `Dispatch`, `Set`, `Get`, `Update`, `Patch`, `Validate`, `Handles`, `Press`, `Find`, `Enumerate`, `ModelSet`, `ModelGet`, `Load` and five reserved names. The Synth names are `Load`, `Play`, `Stop`, `Pause`, `Seek`, `Status`, `Free`, `Note`, `MIDI`, `Chip`, `SoundFont`, `Render`, `Volume`, `Engine` and two reserved names. No name in these tables is empty, because the runtime's lookup stops at the first empty name.

The ROSLINCommands module takes each command's syntax and help from libriscos's command table through `os_command_get()`. A command that the table does not hold is left out of the module. The CFSI SWIs return addresses in BASIC's memory that the program `CALL`s. They have no typed interface in libriscos.

A SWI of libriscos whose chunk is not in the table is not passed on: `SYS` says that it is not known, and the runtime's hook `ros_swi_unknown` writes it to the SWI log. A number inside a chunk that libriscos lacks is refused, and is written to the SWI log. `Wimp_PlotIcon` is one of these.

### 5.7 C interface of the bridge

`apps/basic/swi_bridge.h` declares:

| Function | Effect | Result |
|---|---|---|
| `int bas_swi_bridge(void)` | Installs the fifteen modules and the territory modules, the pointer hook, the low area, the redraw hooks and the colour hook | 0, or -1 if any part failed |
| `int bas_mount_top(const char *name)` | Mounts `/name` as the HostFS disc `name` | 0 or -1 |
| `int bas_mount_as(const char *name, const char *root)` | Mounts the Linux directory `root` as the HostFS disc `name`, and remembers it | 0 or -1 |
| `int bas_choices_dir(char *ro, size_t n)` | Gives the user's Choices directory in the runtime's form | 1, or 0 if there is none |
| `void bas_bridge(struct ros_cpu *s, uint32_t no)` | Passes a SWI to libriscos | in `s` |
| `void bas_print_swi(struct ros_cpu *s, uint32_t no)` | Answers a PDriver SWI (`print_bridge.c`) | in `s` |
| `int bas_cfsi_add(void)` | Installs CFSI, ZLib and CompressPNG | 0 or -1 |

### 5.8 bastxt

`rlib/basic/bastxt.c` provides RISC_OSLib's two `bastxt` calls with RISC_OSLib's own signatures and protocol:

```c
void bastxt_detokenise(int output_buffer, int input_address, int *flag, int *detokeniser);
void bastxt_tokenise(char **output_buffer, char **input_buffer, int *line_number, int *tokeniser, int increment);
```

`tools/rlib-stage.py` stages the file into `rlib.a` with the three lexical units of tier 3 beside it, their `basicvfp_` names renamed to `rlbas_`, and the ROM image as `basic/rom_basicvfp.h`. Edit's `txtfile.c` calls the two functions for files of type &FFB. The [RISC_OSLib specification](K09-risc-oslib.md) describes the caller.

### 5.9 The ROSBAS operating-system layer

`apps/rosbas/rb_os_roslin.c` implements the ROSBAS runtime's `rb_os.h` layer: `rb_main()`, `rb_os_swi()`, `rb_os_swi_number()`, `rb_os_memory()`, `rb_os_scratch()`, `rb_os_grow()`, `rb_os_stack_low()`, `rb_os_code()`, `rb_os_error_exit()`, `rb_os_exit()`, `rb_wrch()`, `rb_newline()`, `rb_poll()`, which does nothing, and the variables `rb_escape_flag` and `rb_poll_word`. `rb_poll_word` stays null, because a compiled program has no system poll word. It is built into `librb.a` with the ROSBAS runtime and the BASIC assembler's encoders. `tools/build-sdk.sh` puts the compiler in the SDK as `usr/bin/rosbas`, the headers in `roslin/rosbas/include` and `librb.a` in `roslin/lib`. It also writes the SDK's link file `roslin/lib/rosbas.rsp`, which links a compiled program statically with `lowmem.o`, `librb.a`, Mojo's modules, libriscos and the graphics libraries that libriscos needs.

`*RosBas <source> [-o prog] [-L dir]... [--quirk n]... [--quirks all]` and `*RosBasRun` with the same arguments and `--no-run` are libriscos's commands (`libriscos/boxtools.cpp`). Each runs `rosbas compile` to make `OUT.rosbas.c`, then the SDK's `clang` with `-w -std=gnu11 -O2 -fno-PIE -funsigned-char -ffp-contract=off -fno-strict-aliasing -Dmain=ro_main`, then links with `@roslin/lib/rosbas.rsp`. The intermediate C and object files are removed afterwards. Without `-o`, `*RosBas` names the program after a source called `bas.<name>` or `<name>/bas`, and fails for any other source name. Without `-o`, `*RosBasRun` writes a scrap image to `<Wimp$ScrapDir>/RosBasRun`, or beside the source as its name without the type suffix followed by `_jit`, runs it and removes it. An image named by `-o` is run and kept. `--no-run` only compiles.

## 6. Interfaces required

| From | What is used |
|---|---|
| BBCBASICVforMac (`src/BBCBASICVforMac`) | The twin, the runtime, the modules, the assemblers, the editor units, and the embedding interface in `render/bbc_app.h`: `bbc_app_start()`, `bbc_app_cli_start()`, `bbc_app_cli_reading()`, `bbc_app_obey()`, `bbc_app_busy()`, `bbc_app_error()`, `bbc_app_key()`, `bbc_app_keys()`, `bbc_app_escape()`, `bbc_app_screen()`, `bbc_app_decode()`, `bbc_app_vdu()`, `bbc_app_display_refresh()`, `bbc_app_workdir()` |
| [ROSAPPS](K14-rosapps.md) | The shell as `!RunImage`: the engine protocol, the page buffer, the `audio` and `keys` lines, `tell_held()`, the AppConfig flags, printing a sprite, and the `-run` exec |
| [Sound](K16-sound.md) | soundd plays the ring that the shell passes to `sound_stream()`. The Synth SWIs and commands reach the music service through libriscos. |
| [The SWI layer](K05-swi-layer.md) | `swix_signature()`, `swix_regs()`, `swix_set_ptr()`, `swix_set_low()`, `swix_set_redraw()`, `swix_set_colour_hook()`, `swix_monotonic_cs()`, `swix_log_missing()`, `_kernel_swi()` and `_kernel_swi_c()` for ROSBAS, and `lowmem.c` for ROSBAS and `bastxt` |
| [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | The Wimp SWIs on RISC OS blocks, the redraw loop's picture, templates and indirected icons |
| [The Wimp client](K03-libriscos-wimp.md) | The connection to wimpd that a BASIC program's Wimp_Initialise makes, and the Hourglass |
| [The OS layer](K04-libriscos-os.md) | `os_cli()`, `os_read_var()`, `os_command_get()`, `ro_host_path()`, `ro_riscos_name()`, `os_keys_held()` (in the shell), and the rule that runs a type &FFB program from runarm32 as `BASIC -quit` |
| [Declaritive](K13-declaritive.md) | The library behind the Declaritive chunk, and the examples |
| [The Filer](K18-filer.md) | Answers `*Filer_Run`, `*Filer_OpenDir`, `*Filer_CloseDir` and `*Filer_Boot` |
| [wimpd](K01-wimpd.md) | Sets `Choices$Write`, and is the window server for BASIC Wimp tasks |
| [RISC_OSLib](K09-risc-oslib.md) | `txtfile.c` calls `bastxt`, and `tools/rlib-stage.py` stages it |
| [Build and test](K20-build-test.md) | The Makefile rules, `zig cc` musl builds, the image libraries (libjpeg, libpng16, libz), `tools/build-sdk.sh`, `rosappstest` and `tests/suites.tab` |
| [Task windows](../minor/M05-taskwindow-throwback.md) | Set `ROSLIN_TASKWINDOW` and give an alone engine a terminal |
| [GraphTask](../minor/M06-graphtask.md) | Hands `-cmd BASIC -quit PROG` to `!BASIC`, and draws compiled ROSBAS programs |
| [RISC OS's applications](../minor/M10-riscos-apps.md) | ChangeFSI 1.70, staged by `tools/changefsi-stage.py` and run by `!RunImage -run`, and Edit's BASIC mode |
| basic-tier3 | The lexical units `lexical_scan.c`, `lexical_list.c` and `lexical_match.c`, and the ROM image `rom_basicvfp[]` |
| BOX's rosbas (Rust) | The compiler and its runtime `rosbas/runtime/rb_*.c` with its headers |
| Linux | `mmap()`, threads, `poll()`, `termios`, `mkdtemp()`, `nftw()`, `sigaction()` with `ucontext`, `clock_gettime(CLOCK_MONOTONIC)` |

## 7. Data structures

### 7.1 The screen description

`struct bbc_app_screen` (`render/bbc_app.h` in BBCBASICVforMac) has the fields `present`, `generation`, `width`, `height`, `bpp`, `frame`, `xeig` and `yeig`. `generation` changes on each mode change. `xeig` and `yeig` are the mode's eigen factors: an OS unit is a pixel shifted left by the eigen factor. The engine reads this structure every tick to decide on `doc`, to draw and to scale the mouse.

### 7.2 The ASND ring

The ring has a header of sixteen 32-bit words followed by the frames.

| Word | Value |
|---|---|
| 0 | `0x444E5341` ("ASND"), written last, which marks the header as valid |
| 1 | 1 |
| 2 | 44100, the sample rate in hertz |
| 3 | 65536, the number of frames, a power of two |
| 4 | The write count in frames, advanced by the engine |
| 5 | The read count in frames, advanced by soundd |
| 8 | 256 |
| others | 0 |

A frame is two signed 16-bit samples, left then right, 4 bytes in all. The ring holds 65536 frames, about 1.49 s. Its total size is 64 + 65536 × 4 bytes. The engine sets the ring up only when the buffer is at least 64 MiB plus that size.

### 7.3 The sound meter

`struct ros_audio_meter` holds `frames` (frames made), `loud` (frames with any non-zero sample), `full` (frames with a sample at 32766 or more in size) and `peak`. The pump updates it and the engine prints it when it receives `quit`.

### 7.4 The engine's session state

The engine keeps its sequence in a few flags in `basengine.c`:

| Flag | Meaning |
|---|---|
| `want_basic` | Start BASIC at the next supervisor's prompt. |
| `want_run` | The path of the program to start at the next prompt, or empty. |
| `need_quit` | A program was opened, so whatever has the keyboard is made to quit. |
| `quit_in` | Ticks until `QUIT` is typed. |
| `starting` | A start line is typed and its marker file is still there. |
| `star_hidden` | The prompt's `*` has been deleted from the screen. |
| `running` | An opened program is running. |
| `ran` | An opened program has run. |
| `rested` | An opened program has ended and nothing has started since. |
| `waiting` | Damage was sent and `shown` has not come back. |

### 7.5 The start file and its marker

Each start writes `Go,feb` in the session directory, which the runtime sees as `HostFS::Host.$`. It contains `FX 3,0`, then `Remove HostFS::Host.$.Going`, then the commands to run. The marker file `Going` is created beside it with mode 0600. While the marker exists, the typed line has not been obeyed.

### 7.6 The HostFS discs

`tops[48]` in `swi_bridge.c` records the discs the bridge made: each entry has a disc name of up to 64 bytes and a Linux root of up to 300 bytes. `linux_name()` reads it to turn a runtime name back into a Linux path. A disc mounted beyond the forty-eighth is mounted but not recorded.

### 7.7 The runtime modules

Each module is a `struct ros_module` with a title, a help string, a SWI chunk, a SWI count, a table of thunks, a table of names, a prefix and a command table. Each thunk `t_<chunk>_<n>` calls `bas_bridge()`, or `bas_print_swi()` for PDriver, with the chunk's base plus `n`. `os_command_info` in `swi_bridge.c` is a local copy of libriscos's command record (name, section, syntax, help, origin, flags, arguments). It must match `libriscos/riscos_os.h`.

### 7.8 The print sprite file

The file is 14 words of header followed by the pixels.

| Words | Contents |
|---|---|
| 0 to 2 | The sprite area: 1 sprite, first at offset 16, free space at 16 + size |
| 3 | The sprite's size: 44 + width × height × 4 |
| 4 to 6 | The name `screen`, padded with zeros |
| 7, 8 | Width - 1 (in words) and height - 1 |
| 9, 10 | First bit 0, last bit 31 |
| 11, 12 | Image and mask offsets, both 44 (no mask) |
| 13 | The mode word `(6 << 27) \| (90 << 14) \| (90 << 1) \| 1`: 32 bpp, 90 dpi |

Each pixel is the word &00BBGGRR, with red in the low byte.

### 7.9 The bastxt processor state

`rlib/basic/rosgd/cpu.h` gives a minimal `struct ros_cpu`, with sixteen registers and the N, Z, C, V and Q flags, and load and store helpers whose addresses are the process's own. The lexical units run on it inside a 32-bit-clean program.

## 8. Behaviour

### 8.1 Engine start-up

1. `main()` sets the OS_Mouse report hook, and opens `$ROSLIN_MOUSE_TRACE` if it is set.
2. It ignores SIGPIPE, registers the removal of its temporary directories with `atexit()`, and sets SIGTERM, SIGINT and SIGHUP to a handler that restores the terminal, unlinks the engine's own files and calls `_exit(128 + signal)`.
3. Unless the first argument is `-run`, it maps descriptor 4.
4. It sets `ROSGD_HOSTED_DISPLAY=640x480` if that is not set.
5. With a shell, it points standard output at `/dev/null`, because the runtime echoes the VDU stream there. Alone, it points standard output at standard error, keeps descriptor 0 as [alone mode](#86-alone-mode) describes, and registers the restoration of the terminal with `atexit()`.
6. If the buffer is large enough, it sets up the ASND ring at 64 MiB.
7. It creates the session directory `/tmp/roslin-bbc-<pid>-XXXXXX` and starts the runtime in it with `bbc_app_start()`. If `mkdtemp()` fails, the runtime makes a scratch directory of its own, which the engine does not remove. With a shell it also starts the supervisor's prompt with `bbc_app_cli_start()`. If either fails it sends `error BBC BASIC could not be started.` and exits with status 1.
8. It installs fault reporters for SIGSEGV, SIGBUS, SIGILL, SIGFPE and SIGABRT where the runtime left the default action.
9. It calls `bas_swi_bridge()`, and on the box builds `bas_cfsi_add()`.
10. It sends `hello` and `keys`, and sets `want_basic`.
11. With a shell, it enters the main loop. Alone, it runs the program as [alone mode](#86-alone-mode) describes.

The main loop polls descriptor 3 with a timeout of 20 ms. Each time 20 ms has passed since the last tick, it calls `bbc_app_display_refresh(50)`, counts `quit_in` down and types `QUIT` when it reaches 0, runs `at_prompt()` and `mouse_tick()`, and draws. Then it handles every complete line it has read.

### 8.2 The session at the supervisor's prompt

The runtime's supervisor's prompt is the base of the session. BASIC and programs are started from it, and the engine knows a program has ended when the prompt is reading again. `at_prompt()` runs every tick.

```mermaid
stateDiagram-v2
    [*] --> Prompt
    Prompt --> Starting : start line typed
    Starting --> InBasic : marker removed, BASIC
    Starting --> Running : marker removed, program
    InBasic --> Quitting : program opened
    Running --> Quitting : another program opened
    Quitting --> Prompt : Escape, then QUIT
    Running --> Rested : prompt reading again
    Rested --> Starting : key typed or program opened
    InBasic --> Rested : QUIT typed by user
```

BASIC started for the window (`want_basic`, the flag `in_basic`) ends the run when the prompt reads again, as a program does: its `QUIT`, the user's, makes the engine set `rested`, so the prompt's `*` is taken off, the status is `Finished`, and a key starts BASIC again (K15-R52). The `QUIT` the engine types to make way for an opened program comes to the same state, and the program then starts from it.

To start something, `start()` follows these steps:

1. It writes `Go,feb` and creates the marker `Going`, as [the start file](#75-the-start-file-and-its-marker) describes.
2. It deletes the prompt's `*` from the screen with VDU 127, once for each prompt.
3. It turns the VDU drivers' output off with OS_Byte 3 with the value 2, so that the typed line is not echoed.
4. It sets `starting` and types `Obey HostFS::Host.$.Go` followed by Return.
5. The Obey file's first command, `FX 3,0`, turns the output on again. Its second removes the marker.

While `starting` is set, `at_prompt()` types nothing and treats nothing as the end of a program, and Escape from the shell is ignored. If the marker is still there after 250 ticks (5 s) with the prompt reading, the engine turns the VDU output on, so that an error from the start line can be seen.

The commands in the start file depend on what is started:

| What | Commands |
|---|---|
| BASIC alone | `BASICVFP` |
| A program file | `Set BT$Dir HostFS::Host.$.BT`, `Set BT$Test hello`, `WimpSlot 16M`, `BASICVFP -quit <BT$Dir>.LEAF` |
| A program in an application directory | `Set Choices$Write RO`, `Set Choices$Path <Choices$Write>.`, `Set App$Dir RO`, `Set App$Path <App$Dir>.`, `BASICVFP -quit RO-PATH` |

For a program file, `file_commands()` copies the file into the session directory's `BT` subdirectory. The copy keeps its type suffix, which the runtime's HostFS reads as the file type. A host extension such as `.bas` is dropped from the leaf, and the name given to BASIC has no type suffix. The Choices commands are left out when wimpd gives no Choices directory. If the copy or the start fails, the engine sends `error The program could not be run.` and starts BASIC instead.

When the prompt is reading again while `running` is set, the program has ended. The engine clears `running`, sets `ran` and `rested`, and reports `Finished` in the inspector. In the rested state the next key from the shell is not passed to BASIC. It only sets `want_basic`, and BASIC then starts under the program's screen.

### 8.3 Opening a program

```mermaid
sequenceDiagram
    participant S as Shell
    participant E as basengine
    participant R as Runtime
    S->>E: open PATH
    E->>S: title LEAF
    E->>E: copy to NAME.bas if needed
    E->>E: set want_run and need_quit
    Note over E: next tick
    E->>R: Escape, if BASIC has the keyboard
    Note over E: 10 ticks later
    E->>R: types QUIT
    Note over E: prompt reading
    E->>R: types the start line
    R->>R: obeys Go, runs the program
    E->>S: inspect with Running
```

1. The engine sends `title` with the leaf name up to its first comma.
2. If the path is not directly inside an application directory and its leaf ends in `,fd1` or `,fff`, `staged()` copies it to `/tmp/roslin-basic-XXXXXX/NAME.bas`. The runtime would otherwise read the suffix as a file type. Up to 32 copies are recorded for removal.
3. The engine sets `want_run` to the path and sets `need_quit`.
4. At the next tick, if the prompt is not reading, BASIC or a program has the keyboard. The engine sends Escape with `bbc_app_escape()` and sets `quit_in` to 10. `QUIT` is typed 10 ticks (200 ms) later, after the Escape has flushed the keyboard buffer.
5. At the prompt the engine starts the program as the previous section describes, and sets `running`.

### 8.4 Drawing

1. `draw()` reads the screen description. If the size or generation has changed, it sends `doc` and `inspect`.
2. It draws nothing when `waiting` is set, when there is no page, or when the page does not fit in the buffer.
3. It decodes the screen with `bbc_app_decode()` into a buffer of 1920 × 1200 × 4 bytes, the largest screen the runtime allows. It then reads the screen's size again and discards the frame if the size has changed, because the program runs on its own thread and may change mode during the decode.
4. It compares the frame with the last frame drawn and stops if they are equal, unless a redraw is forced. A new page or a new screen size forces one.
5. It scales the frame into the page by nearest neighbour. Each page pixel takes the screen pixel at (x × width / page width, y × height / page height).
6. It sets `waiting` and sends `damage 0 0 W H`.

`shown` clears `waiting` and draws again. A `page` line sets the page's size and offset, clears `waiting`, forces a redraw and draws.

### 8.5 Keys and the mouse

A `key` line is handled in this order:

1. In the rested state any key sets `want_basic` and is not passed on.
2. Code 27 calls `bbc_app_escape()`, except while `starting`.
3. Codes &180 to &18F, &190 to &19F and &1A0 to &1AF (function keys, Copy and the cursor keys, plain, with Shift and with Ctrl) have &100 taken off.
4. A code from 1 to 255 is passed to `bbc_app_key()`. Others are dropped.

A `held` line stores its four words in the runtime's `ros_host_keys[4]` with relaxed atomic stores. `INKEY(-n)` reads them when no keyboard handler is installed. The shell sends `held` only while the caret is in the page's window or in the window that holds it.

A pointer line gives page pixels. The engine scales x to OS units as x × (width << xeig) / page width, and y as height in OS units - 1 - y × (height << yeig) / page height, so that y counts upwards. A `press` or `dclick` sets the buttons to 4 (SELECT), or to 1 (ADJUST) when bit 3 of M is set. `release` sets them to 0. `drag` and `pointer` move only.

The position and the buttons reach the runtime as background work, queued by `ros_post()`. It runs under the runtime's lock at the next safe point, and OS_Mouse is one. The work calls PointerV (vector &26) with reason 3, device type &FE and R4 = &6F736241 ("Abso"), which gives an absolute position. If the buttons have changed it calls `ros_key_mouse_buttons()`.

A game reads the buttons with `MOUSE` once a frame, and a quick click could come and go between two reads. The engine therefore holds back a release until the program has seen the press:

```mermaid
stateDiagram-v2
    [*] --> Up
    Up --> Down : press
    Down --> Seen : program reads buttons down
    Seen --> Up : release
    Down --> Kept : release before a read
    Kept --> Up : program reads buttons down
    Kept --> Up : deadline passed
```

The build renames the runtime's OS_Mouse entry to `bas_thunk_OS_Mouse()` in `apps/basic/mouse_read.c`. That function calls the runtime's OS_Mouse, then reports the buttons read to the engine. The deadline for a kept release is 80 ms after the press if the program has never called OS_Mouse, and 2000 ms if it has. `mouse_tick()` applies the deadline on each tick.

### 8.6 Alone mode

```mermaid
sequenceDiagram
    participant C as Caller
    participant Sh as !RunImage -run
    participant E as basengine
    participant R as Runtime
    C->>Sh: P ARGS
    Sh->>E: exec Engine-arch -run path ARGS
    E->>E: keep fd 0 if ROSLIN_TASKWINDOW
    E->>R: bbc_app_start
    E->>R: Set Choices, App Dir and Path
    E->>R: the desktop's other variables
    E->>R: WimpSlot -next 640K
    E->>R: BASICVFP -quit NAME ARGS
    R-->>E: not busy
    E->>E: variables changed go to wimpd
    E->>E: restore terminal, remove files
    E-->>C: exit 0 or 1
```

1. The engine sets `alone` and does not use descriptors 3 and 4. Lines it would send to a shell are dropped.
2. If `ROSLIN_TASKWINDOW` is set, it duplicates descriptor 0 to a descriptor of 10 or above, with close-on-exec, before the runtime starts. The runtime puts a pipe of its own on descriptor 0.
3. After the runtime starts, if the kept descriptor is a terminal and the engine is in its foreground process group, the engine turns off canonical mode and echo and sets VMIN to 1. The terminal's interrupt stays on, so Escape in a task window still ends the program.
4. A detached thread copies the kept input into the runtime's keyboard with `bbc_app_keys()`. LF becomes CR, and a CR followed by LF counts once. At the end of the input it sends nothing more, and sends no Escape.
5. If `BASENGINE_DUMP` is set, a thread writes the screen as a PPM file at the interval it gives.
6. `obey_wait()` runs each command with `bbc_app_obey()`, retrying every 10 ms until it is accepted, then polls `bbc_app_busy()` every 10 ms until the command has ended. It does not wait on the runtime's lock, which the running program holds.
7. The commands are the Choices settings, the application's `$Dir` and `$Path` if the program is directly inside an application directory, the `WimpSlot -next` command and `BASICVFP -quit`.
8. Before `WimpSlot`, `bas_vars_in()` (`swi_bridge.c`) gives the runtime the desktop's variables that it has not, and notes every variable. After the program, `bas_vars_out()` gives the desktop what differs from the note (K15-R77). A file name in a value, or in a list with commas between, is turned: `/home/App` is `HostFS::home.$.App` in the runtime. A number stays a number and a macro a macro. A program that goes on running, as a Wimp task does, gives its variables only when it ends.
9. The engine restores the terminal, removes its temporary directories and calls `_exit()` with 0, or with 1 after printing `basengine: P ended with an error (-1): the engine exits 1`. The number in that line is always -1, the result of `obey_wait()`. An error from one of the earlier commands is printed but does not stop the run. `_exit()` does not wait for the connection to wimpd that the Hourglass may have opened.

The alone engine is used by:

- `*BASIC -quit FILE`, through `Alias$BASIC`;
- [task windows](../minor/M05-taskwindow-throwback.md), which set `ROSLIN_TASKWINDOW`;
- ChangeFSI's `!Run`, which runs `Run <BASIC$Dir>.!RunImage -run <ChangeFSI$Dir>.ChangeFSI -wimp %*0`;
- a type &FFB program started from inside [runarm32](../minor/M14-runarm32.md) while `Alias$BASIC` is set, which libriscos runs as `BASIC -quit P ARGS`.

The shell hands `!GraphTask -cmd BASIC -quit FILE` (or `BASIC64`) to `!BASIC` as `WimpTask Run <BASIC$Dir>.!Run FILE` when `BASIC$Dir` is set, because the interpreter draws with its own VDU drivers rather than writing a VDU stream for GraphTask.

### 8.7 Names: Linux paths and the runtime's discs

BOX's HostFS refuses every name on a disc rooted at `/`. The engine therefore mounts each top-level Linux directory as a disc of its own.

- `ro_root_path()` takes a Linux path `/X/a/b.c`. It mounts `/X` as the HostFS disc `X`. When X is `host` in any case, the disc is named X followed by `Top`, such as `hostTop`, because the runtime already has a disc called `Host`. The result is `HostFS::X.$.a.b/c`. Each `/` becomes `.`, each `.` becomes `/`, each space becomes a hard space (&A0), a Latin-1 character in UTF-8 becomes its one byte, and a trailing four-character `,xxx` suffix is dropped (`bas_guest_names()` in `swi_bridge.c`). A RISC OS name cannot hold a space: `BASICVFP -quit HostFS::home.$.Apps.My Things.!Hello.Main` stopped at it ("File 'HostFS::home.$.Apps.My' not found"), and in quotes it gave "String not recognised". The runtime's HostFS (BBCBASICVforMac's `hostfs.c`) spells a host's space as a hard space both ways, as RISC OS's HostFS and LanManFS do, so `/home/Apps/My Things/!Hello/Main` is `HostFS::home.$.Apps.My\xA0Things.!Hello.Main` and the program's `<Hello$Dir>` names files beside it (K15-R42).
- `linux_name()` reverses this for a name on a disc the bridge mounted, a hard space becoming a space and a Latin-1 byte UTF-8. It resolves the name with the runtime's FileSwitch (`fsw_resolve()`), which also handles path variables and the current directory. A name on any other disc or filing system is returned unchanged. The Filer's, Synth's and ROSLIN's own commands put a Linux name with a space in double quotes before they give it to libriscos's command line.
- `to_disc_name()` handles a name that arrives from another task. libriscos has already turned the Linux path into its canonical RISC OS name, such as `HostFS::Host.$.a.b.c`. `to_disc_name()` turns that into a Linux path with `ro_host_path()`, then into `$.a.b.c` with `ro_riscos_name()`, mounts the disc `a` and gives `HostFS::a.$.b.c`, its spaces hard spaces.
- `mount_discs()` in `basengine.c` mounts the Filer's discs (K15-R43): `ro_disc_names()` gives them as `Name=/path` lines, and each, except one rooted at `/` and one called `Host` or `Root`, is mounted by `bas_mount_as()`. It runs when BASIC starts and at each `chain`, and does nothing while the list is as it was. A disc is never taken away: BOX's HostFS has no call for it, so a stick that has gone stays a disc until the engine ends.
- `bas_choices_dir()` reads `Choices$Write`, which wimpd sets to a Linux path, and gives it in the runtime's form, mounting its top directory, as `ro_root_path()` spells it.

The [OS layer specification](K04-libriscos-os.md) describes libriscos's own naming. The [high-level design](../01-high-level-design.md#112-risc-os-names-on-linux-files) describes RISC OS names on Linux files.

### 8.8 SYS through the bridge

```mermaid
sequenceDiagram
    participant B as BASIC program
    participant R as Runtime
    participant Br as bridge()
    participant L as libriscos swix_regs
    participant W as wimpd
    B->>R: SYS "Wimp_..."
    R->>Br: module thunk
    Br->>Br: special cases, signature, convert registers
    Br->>L: registers as host values
    L->>W: typed call
    W-->>L: reply or event
    L-->>Br: registers or error
    Br->>Br: convert names and out registers
    Br-->>B: registers, or error with V set
```

1. The runtime dispatches a SWI in one of the bridged chunks ([section 5.6](#56-swis-and-commands-added-to-the-runtime)) to its thunk, which calls `bridge()` with the SWI number.
2. Three Wimp SWIs are handled first:
   - Wimp_SlotSize (&400EC), on Linux only, resizes the runtime's application space with `ros_task_resize_space()`, as [Wimp_SlotSize](#89-wimp_slotsize-and-wimp_readpixtrans) describes.
   - Wimp_ReadSysInfo (&400F2) fails with error &1E6. The runtime's `*WimpSlot` asks this SWI whether the desktop is running. If the answer were yes, the runtime would pass the command to a WindowManager module that the engine does not have, and a `!Run` file's `*WimpSlot` would fail. With the SWI unknown, the runtime sizes the slot itself.
   - Wimp_ReadPixTrans (&400ED) is computed locally.
3. `swix_signature()` gives each register's kind going in and coming out. A SWI that the table does not hold is passed to `swix_log_missing()` and fails with error &1E6 `SWI &X not known`.
4. Each register of kind `p` going in is turned into a host pointer with `ros_ptr()`, except that 0 and &FFFFFFFF are kept. RISC OS uses -1 to mean "none", for example Wimp_CreateMenu with R1 = -1 closes the menus. Other registers are sign-extended.
5. Wimp_OpenTemplate's (&400D9) file name in R1, Synth_Load's R1 when bit 0 of R0 is set, Synth_Render's R1 (&C03CB) and Synth_SoundFont's R0 (&C03CA) are turned into Linux paths with `linux_name()`.
6. For Wimp_SendMessage (&400E7) with reason 17 or 18 and a message whose action is 2 to 5 (DataSaveAck, DataLoad, DataLoadAck, DataOpen), the bridge copies 256 bytes of the message, writes the Linux path in place of the name at offset 44, and sends the copy. The path is cut to 211 bytes, and the size word at offset 0 is set to fit the new name, rounded up to a whole word. Afterwards it copies the sender, `my_ref` and `your_ref` fields (bytes 4 to 15) back into the program's own block.
7. For Wimp_PollIdle (&400E1), R2 is a time on the runtime's monotonic clock, which starts at 0 with the engine. The bridge gives libriscos `swix_monotonic_cs()` plus the difference between R2 and the runtime's time.
8. `swix_regs()` makes the call. An error becomes the runtime's SWI error with the same number and text.
9. After Wimp_Poll (&400C7) or Wimp_PollIdle with reason 17 or 18 and a file-naming message, `to_disc_name()` rewrites the name in the runtime's form.
10. Each register of kind `p` coming out becomes the arena address if it points into the arena. Otherwise it is a string the library keeps, and BASIC receives a copy in the runtime's RMA. The bridge keeps the last 8 copies and frees older ones. Registers of kind `i` are copied. Other registers keep their values.

Declaritive_Dispatch builds a block and strings for the program. `bas_swi_bridge()` gives libriscos a 64 KiB area in the runtime's RMA with `swix_set_low()`, and the block is built there, so the integers in it are BASIC addresses.

### 8.9 Wimp_SlotSize and Wimp_ReadPixTrans

Wimp_SlotSize takes R0 as the slot wanted and R1 as the next slot. A value that is not positive only reads. If the resize fails, the slot stays as it was and the SWI does not fail. On exit:

- R0 is the limit of application space, read with XOS_ChangeEnvironment (&20040), minus the base of application space;
- R1 is the next slot, initially &80000;
- R2 is the size of application space less R0.

On the Mac the runtime moves a slot to new memory when it grows, which a running BASIC program does not survive. On the Mac, Wimp_SlotSize therefore goes through the typed table like any other SWI and gets libriscos's answer, and ChangeFSI does not run.

Wimp_ReadPixTrans reads the sprite's mode with OS_SpriteOp 40 (&2002E) and the eigen factors of the sprite's mode and the screen with OS_ReadModeVariable (&20035) variables 4 and 5. The four scale factors are 1 shifted left by each eigen factor. The translation table, when asked for, is the identity, one byte a colour, for modes of up to 256 colours.

### 8.10 A Wimp program's redraw loop

```mermaid
sequenceDiagram
    participant P as BASIC program
    participant L as libriscos
    participant Br as redraw hooks
    participant R as Runtime VDU
    P->>L: Wimp_RedrawWindow
    L->>Br: redraw_begin(window, box, colour)
    Br->>R: create sprite roslindraw, switch output
    Br->>R: VDU 29 origin, VDU 5
    P->>R: GCOL, RECTANGLE, PRINT
    P->>L: Wimp_GetRectangle
    L->>Br: redraw_end
    Br->>R: VDU 4, restore output
    Br-->>L: 0xFFRRGGBB pixels
    L->>L: draws the picture into the window
```

1. libriscos calls `redraw_begin()` from Wimp_RedrawWindow with the window, the visible box in OS units and the work area's colour. A work area of colour 255 (transparent) is given as white. The sprite is half the box in each direction, in pixels, and at most 4096 × 4096.
2. The hook allocates a sprite area of 16 + 44 + width × height × 4 + 64 bytes in the runtime's RMA. It creates the sprite `roslindraw` with OS_SpriteOp 15 + 256 in mode &301680B5 (32 bpp, 90 dpi), and switches output to it with OS_SpriteOp 60 + 256, keeping R0 to R3 to switch back.
3. It clears the sprite to the background colour in the pixel order that the runtime's mode flags give. With the flag `MF_RGB` red is the high byte, and otherwise red is the low byte.
4. It writes VDU 29 to move the graphics origin so that screen coordinates fall on the sprite, then VDU 5, so that text is drawn at the graphics cursor as the Wimp sets it in a redraw.
5. `redraw_end()` writes VDU 4, switches output back, converts the pixels to 0xFFRRGGBB in a reusable buffer and gives them to libriscos. libriscos calls it from Wimp_GetRectangle. If the program polls again without calling Wimp_GetRectangle, libriscos ends the redraw at that poll in the same way.

Wimp_SetColour and Wimp_SetFontColours reach the runtime through the colour hook, as XColourTrans_SetGCOL (&60743) and XColourTrans_SetFontColours (&6074F). The [Wimp and VDU specification](K06-swi-wimp-vdu.md) describes libriscos's side of the redraw loop.

### 8.11 The `*` commands

- The ROSLINFiler commands take the first word of the command tail as the object's name, drop the rest, turn the name into a Linux path and give `Filer_X PATH` to libriscos's `os_cli()`, which asks the filer. Each command is logged on standard error. `*Filer_Boot` takes exactly one argument. The others take 1 to 255.
- The Synth commands turn every word that does not start with `-` into a Linux path, except for `*MusicEngine`, and give the line to `os_cli()`.
- The ROSLINCommands commands give the line to `os_cli()`. For `*TaskWindow`, `*WimpTask`, `*WimpTheme` and `*PrintTo` the tail is passed as it is. For the others each word that does not start with `-` is turned into a Linux path. The command's standard output is redirected to a temporary file. Afterwards each byte of it is written to BASIC's screen with OS_WriteC, and each LF is followed by CR.

### 8.12 Sound

```mermaid
flowchart LR
    Mods["Runtime sound modules"]
    Fill["Fillers, at most 4"]
    Pump["Pump thread, every 10 ms"]
    Ring["ASND ring at 64 MiB"]
    Shell["Shell: audio line"]
    Soundd["soundd"]
    Mods --> Fill
    Fill --> Pump
    Pump --> Ring
    Shell --> Soundd
    Soundd -- "reads" --> Ring
```

1. The runtime's sound modules (SharedSound, the scheduler and the sound channels) register fillers with `ros_audio_start()` or `ros_audio_add()`. The first filler starts the pump thread.
2. Every 10 ms by the monotonic clock, the pump fills 441 frames from the fillers under `chain_mu`, writes zeros instead if sound is muted (`*Speaker Off`), and updates the meter.
3. It writes the frames into the ring and then advances the write count.
4. If more than 8820 frames (200 ms) are queued, it moves the read count up to leave 2205 frames (50 ms). The ring is never lapped, whether soundd is reading or not.
5. If the present time's whole seconds are more than 1 ahead of the schedule's, for example because the process was stopped, the pump restarts the schedule from the present time rather than catching up.
6. The engine sends `audio 67108864` after the first `page` line. The shell passes the ring to soundd, which plays it until the document closes. In alone mode the ring is in shared memory that the engine makes, and the engine passes it to soundd at the program's first sound, until the engine ends.

The runtime's sound queue counts its beats from the frames filled, so the monotonic clock paces BASIC's music. The sink lists no outputs, refuses output selection and refuses capture, because soundd chooses the device.

### 8.13 Printing

There are two kinds of printing: the program's own, and the shell's of the screen.

**A program prints** as it does on RISC OS: it opens `printer:`, selects the job, gives its rectangles, and draws each one that PDriver_DrawPage and PDriver_GetRectangle return. The jobs and pages are libriscos's ([printing](K19-printing.md)). `print_bridge.c` does four things.

1. `ros_printerfs`, in place of BOX's `printerfs.c`, opens a libriscos job for each file on `printer:`. Up to 8 may be open. Bytes written to a file go to its job, which prints them as text if no page was drawn.
2. The program's file handle is the runtime's, and libriscos's is another. `job_of_handle()` asks FileSwitch for the file's extent and notes which job was asked, so that no part of FileSwitch is changed. A handle that is not a print job's is refused with `That print job is not open`.
3. The runtime's VDU, fonts and Draw module do not reach libriscos's page. So for each rectangle, output goes to a sprite with one pixel to an OS unit, 180 to the inch. At the next GetRectangle, or at EndJob or a close, the pixels drawn on are put in the page's recording by `swix_pdriver_image()`. Pixels not drawn on are left out, so the rectangle's background shows. The background is libriscos's to paint.
4. A rectangle of more than 12 million pixels, or one with no memory for it, is drawn at 90 and then at 45 pixels to the inch. A3 needs 6.2 million.

Characters go only to the page while a rectangle is drawn, and not to standard output. The system font is 16 by 32 OS units. When a job is deselected in the middle of a rectangle, its sprite and its VDU state are kept until it is selected again.

**The shell prints the screen.** The engine has no vector printing. It answers `printstart` with `error the screen is printed as a picture`, which makes the shell ask for each page as a sprite. For `printpage PG DPI PATH` it decodes the screen and writes the sprite file described in [the print sprite file](#78-the-print-sprite-file). It replies `printpage PG 1`, or `error the screen could not be printed` if the screen cannot be read or the file cannot be written in full. The [printing specification](K19-printing.md) describes the rest of the path.

### 8.14 A compiled ROSBAS program

1. `rb_main()` makes standard output unbuffered, puts a terminal on standard input into a mode with no canonical input and no echo, and sets SIGINT to set `rb_escape_flag`.
2. It allocates a 64 MiB heap and a 128 MiB stack with `malloc()`, halving each request until it succeeds, down to 64 KiB for the heap and 4 MiB for the stack. `lowmem.c` keeps the heap below 2 GB. If either cannot be had, the program ends with `No room for the program's memory`.
3. It runs the program on a thread whose stack is that block, and sets the stack limit to the block's base plus 256 KiB. A routine entered below the limit raises error 37 `No room for function/procedure call`. The main thread blocks SIGINT, so the interrupt reaches the program's thread and ends its wait for a key. If the thread cannot be made, the program runs on the main thread with no stack check.
4. The keyboard SWIs are answered from standard input: OS_ReadC, OS_ReadLine, OS_ReadEscapeState, OS_Byte &81 with Y below &80, OS_Byte 15, OS_Byte 21 with X = 0, and OS_Byte 124, 125 and 126. Every other SWI goes to libriscos's `_kernel_swi_c()`.
5. At the end of standard input, a wait for a key with no time limit returns Escape, so `GET` and `INPUT` raise error 17.
6. `END` and `QUIT` end the program with `_exit()` and the low 8 bits of the return code. An unhandled error writes CR LF, the message, ` at line N` when `ERL` is set, and CR LF, then ends with status 1.
7. `CALL` and `USR` raise `CALL and USR are not available on this target`.

### 8.15 bastxt for Edit

On first use, `rom_mapped()` maps an anonymous region at `BASTXT_ROM_BASE` with `MAP_FIXED_NOREPLACE`, rounded up to whole 64 KiB, copies the ROM image into it and makes it read-only. The lexical units read the keyword tables at the ROM's own addresses: INDEXTAB &FC10DF00, LEXICALADR &FC10DEAC, RTABLE &FC10E0EC and PLEXA &FC10E244. These lie above the program's 2 GB and below 4 GB, so the mapping never meets the program's own memory.

`bastxt_detokenise()` turns one tokenised line into text:

1. A first byte of &FF is the end of the program, and `*flag` becomes 0.
2. Unless `*flag` asks for line numbers to be stripped, the line number is written padded to five characters.
3. Each token is expanded through `TOKENADDR` into its keyword. Text between double quotes is copied as it is.
4. A &8D byte is an encoded line number, which is written as a number. If numbers are being stripped, `*flag` becomes -1 and the call returns.
5. After REM (&F4) no more tokens are expanded.
6. At the line's CR the call writes LF and NUL, `*flag` gets the next line's address and `*detokeniser` gets the end of the output.

`bastxt_tokenise()` turns one line of text into a tokenised line:

1. A leading line number sets bit 31 of `*line_number`. A line without one sets bit 30 and takes the previous number plus `increment`.
2. The call writes the line number with its high byte first, and runs the MATCH state machine through `AUMATCH`, with its destination given through R8 and a 64-word stack.
3. It strips trailing spaces, writes CR and the length byte, and turns an ELSE token (&8B) at the start of the line into the statement ELSE (&CC).
4. `*tokeniser` receives MATCH's state.

These follow RISC_OSLib's ARM `bastxt` line by line, with RISC OS's quirks kept.

### 8.16 The editor's lines

`!BASIC`'s window has a menu of the application's own, **Program** (AppConfig's `menu_names`), whose entries reach the engine as `menu 3 0` and `menu 3 1`. The engine starts the editor, `Editor` beside its own binary (found by `_NSGetExecutablePath` or `/proc/self/exe`, so `<BASIC$Dir>` is not needed), by `ro_run_as` as a Linux program: with no file for **New program in the editor**, and with the file it last opened for **Edit this program**, whatever that file's type. With no file opened, or no editor, it says why by `note`.

`!BASIC`'s editor (`apps/basicedit`, docs/BASIC-EDITOR.md) starts its own engine and sends `editor` first. In editor mode the engine takes these lines besides the shell's:

| Line | What it does |
|---|---|
| `editor` | Editor mode: the reports below are sent. |
| `fit 1` | The screen is scaled to fit the surface it is shown in, keeping its aspect. |
| `args TEXT` | The next program's arguments, each Linux path in the runtime's form, as alone mode gives them (K15-R44). |
| `chain PATH` or `chain PATH\|AS` | Run PATH, as `open` does, but by `CHAIN` at the prompt, so the program's variables stay at the `>` prompt when it ends. With AS, PATH is the editor's copy of the file AS: the title, `<X$Dir>` and the program's own name are AS's. |
| `load PATH` | At the next prompt, `LOAD` PATH: the editor's text replaces BASIC's program without running it, so that `LIST` and `RUN` typed at the prompt are of the editor's program. |
| `debug 1`, `debug 0` | The debugger on or off (K15-R46). Off, a program stopped by it goes on. |
| `break N N ...` | The lines, by BASIC's numbers, with breakpoints; `break` alone, none. It may be sent while a program runs. |
| `set NAME VALUE` | Stopped: set the variable NAME, which the program has made, to VALUE, a number, or a string in double quotes no longer than the one it has (K15-R51). |
| `cond N NAME OP VALUE` | After `break`: line N's breakpoint stops only when NAME compares by OP (`=` `<>` `<` `>` `<=` `>=`) with VALUE, a number, or a string in double quotes for a `$` variable (K15-R50). `cond` alone forgets every condition. |
| `watch NAME NAME ...` | The variables watched (16 at most; `watch` alone, none). It may be sent while a program runs; a watch kept keeps the value it had (K15-R49). |
| `step` | Stopped: run to the start of the next line, and stop there. Before a run: stop at its first line. |
| `go` | Stopped: go on, to the next breakpoint. |
| `vars NAME NAME ...` | The variables' values (K15-R47). Names are as BASIC writes them: `a%`, `x`, `name$`; an array (`a(`) is said to be one. |

It reports:

| Line | When |
|---|---|
| `basic running` | A program has started. |
| `basic error N LINE\|TEXT` | A program stopped with error N at LINE (0 for none), TEXT being BASIC's message (K15-R45). |
| `basic prompt` | BASIC is at its `>` prompt, reading a line. |
| `basic program PATH` | After the prompt has obeyed a line: PATH is BASIC's program, saved, for the editor to compare with its own (a numbered line typed there changes it). |
| `basic calls NAME@LINE\|NAME@LINE...` | Just before `basic stopped`: the `PROC`s and `FN`s the program is in, the innermost first, each with the line (BASIC's number) it was called from (K15-R48). Empty in the program's main part. Calls deeper than 64 are said as one, `(N calls deeper)@0`. |
| `basic changed NAME\|OLD\|NEW\|LINE` | Just before `basic calls` and `basic stopped`: the watched variable NAME changed from OLD to NEW at LINE (BASIC's number), as `vars` writes values (K15-R49). |
| `basic stopped N` | The debugger has stopped the program at the start of line N (BASIC's number). |
| `basic set NAME`, `basic notset NAME\|WHY` | The answer to `set`: done, or why not (not stopped, not made yet, not a number, a fraction for an integer, a longer string). |
| `basic vars NAME=VALUE\|NAME=VALUE...` | The answer to `vars`: a string in double quotes, `(not yet)` for a variable not made yet. A `\|` in a string is shown as `.`. |
| `loaded` and `error WHY` | The answer to `load`. |

The prompt is known by `basic_prompt_reading()` (`vendor/units/clrstk.c`): BASIC's immediate loop sets it around `INLINE`, and the engine reads it each tick. This is a change in the interpreter's translated code and is gated by the seven-suite and Rosetta goldens (K15-R13).

The debugger (K15-R46) uses TRACE's own way into every line. BASIC goes to DOEXCEPTION at a line break when ESCWORD (ARGP-112) is not zero, and TRACE ON makes it so by TRCFLG, its second byte. In the hand units (`vendor/units/basic_stmt.c`) the calls to DOEXCEPTION go through `basicvfp_hand_DOEXCEPTION`, which first calls `basic_line_hook` when it is set and LINE is at the start of a program's line (a CR four bytes back, a length of four or more, and the next line's CR where the length says). While the hook is set, CRLINE keeps TRCFLG &80; TRACE's number (TRCNUM) stays 0, so DOTRACE prints nothing. The hook, in `basengine.c`, reads the line's number from the two bytes at LINE-3, and to stop it says `basic stopped N`, gives up the runtime's lock and waits on a condition until `go`, `step`, `debug 0` or Escape. A program's own `TRACE` still works; `TRACE OFF` puts TRCFLG to 0, and CRLINE sets it again at the next line it carries. `debug 0` clears TRCFLG unless TRCNUM is set. When the hook is not set the hand units call DOEXCEPTION as before, so the change is gated by the seven-suite and Rosetta goldens like the prompt's (K15-R13).

The calls (K15-R48) come from a second hook, `basic_call_hook`, which `basicvfp_hand_FNBODY` (`vendor/units/funct_call.c`) calls first when it is set: every `PROC`, `FN` and `ON ... PROC` comes in there, with AELINE (R11) at the name and the token (&F2 `PROC`, else `FN`) before it. The engine keeps the name, the line the line hook last came to, and SP (R13). Both hooks drop the calls whose SP the stack is back up to, since such a call has returned by `ENDPROC`, `=` or an error's unwinding. Unset, the hook is not called and nothing changes.

`vars` reads BASIC's variable lists (VARPTR, ARGP-&200, a list for each first letter, as `basic_lookup.c` walks them) under the runtime's lock: an entry is a link word, the name after its first letter, a zero, then the value. An integer (4 bytes) and a real (VFP's 8 bytes) start at the next word, as CREALP aligns them; a string's address and length (5 bytes) follow the zero straight away. In a PROC, a LOCAL or a parameter is the one BASIC holds, as BASIC's names are dynamic.

## 9. Concurrency and resources

### 9.1 Threads

| Thread | Work |
|---|---|
| Main | Polls descriptor 3, ticks every 20 ms, draws, handles the shell's lines |
| Interpreter | The runtime's own thread, started by `bbc_app_start()`. BASIC, the program and its Wimp_Poll run here. |
| Audio pump | Fills and writes the ring every 10 ms |
| Keys (alone only) | Copies the kept input into the runtime's keyboard |
| Dump (alone, testing only) | Writes the screen as a PPM file |

### 9.2 Shared state and its guards

- The runtime's lock (`ros_lock()`) guards the runtime's state. Work queued by `ros_post()` runs under it at the next safe point. `vdu_output()`, `bas_mount_as()`, `bas_swi_bridge()` and `bas_cfsi_add()` take it explicitly.
- The mouse state shared between the main thread and the interpreter thread (`mouse_posted`, `press_unseen`, `release_kept`, `mouse_reads`) is read and written with atomic operations. `ros_host_keys[]` is stored with relaxed atomics.
- The screen is decoded into a buffer of the largest screen size, and the size is checked again after the decode, because the program may change mode at any moment.
- `chain_mu` guards the list of fillers and the sound meter.
- In the ring, the engine writes the frames before it advances the write count. The read count belongs to soundd, except when the engine moves it up because soundd has fallen behind. This is the only memory the engine shares with another process apart from the page, as the [high-level design](../01-high-level-design.md#8-the-shared-state) requires (HLD-R02).

In alone mode `obey_wait()` polls the command's busy flag rather than the runtime's lock, because the running program holds the lock.

A ROSBAS program runs on its own thread with its low stack. The main thread only waits for it.

### 9.3 Resources

| Resource | Owner and lifetime |
|---|---|
| `/tmp/roslin-bbc-<pid>-XXXXXX` | The session directory, `HostFS::Host.$`. Created at start-up, removed whole by `nftw()` at a normal exit. |
| `/tmp/roslin-basic-XXXXXX` | Copies of opened `,fd1` and `,fff` programs. Created on first need, removed at exit. |
| The descriptor 4 mapping | Mapped at start-up for the engine's life. |
| Sprite area for redraws | Allocated in the runtime's RMA on each redraw, freed at the next. |
| The low area | 64 KiB in the runtime's RMA, for the engine's life. |
| The kept terminal settings | Restored at exit and from the signal handler. |

## 10. Errors and failure

### 10.1 To the shell

| Line | Cause | What follows |
|---|---|---|
| `error BBC BASIC could not be started.` | The runtime or the supervisor's prompt did not start | The engine exits with status 1 |
| `error The program could not be run.` | The program could not be copied or the start file not written | BASIC is started instead |
| `error the screen is printed as a picture` | Answer to `printstart` | The shell prints by sprite |
| `error the screen could not be printed` | The screen could not be read or the file written | No page |

### 10.2 On standard error

- `basengine: SYS to the Wimp and Declaritive could not be added`, when a module or the low area could not be added. The engine goes on without them.
- `basengine: the CFSI module could not be added`, on the boxes.
- `basengine: P: no such program`, alone. The engine exits with status 1.
- `basengine: TEXT`, for a runtime error from a command in alone mode.
- `basengine: P ended with an error (-1): the engine exits 1`.
- `basengine: soundd cannot be reached: the program's sound is not heard`, once, in alone mode.
- `basengine: sound: N frames, N loud, peak N`, on `quit`.
- `basengine: *Filer_X NAME (PATH)`, for each Filer command.

A fatal signal is reported in two lines. The first is `basengine: signal N (NAME) at pc 0x..., address P, from A1 A2 ...`, with up to 10 return addresses read from the frame records while the frame pointer is 8-byte aligned. The second is `basengine: in ...`, giving the build ID and each address as an offset for `tools/symbolise.sh`. The Mac build has no build ID and writes no second line. The handler is installed with `SA_RESETHAND` and re-raises the signal, so the engine still ends by it and the shell sees the fault (HLD-R04).

### 10.3 To a BASIC program

| Error | Cause |
|---|---|
| &1E6 `SWI &X not known` | A SWI in a bridged chunk that the typed table lacks, and Wimp_ReadSysInfo |
| libriscos's number and text | Any other failure of a bridged SWI |
| &D6 `Not found` or `The command failed`, or the command's own message | A Filer or ROSLIN command that fails |
| &C03C5 `Synth: that could not be done`, or the command's own message | A Synth command that fails |

### 10.4 bastxt

When the ROM region cannot be mapped, both calls raise error &1E7 `BASIC mode is not available` through OS_GenerateError without the X bit, so the error goes to the program's error handler and the call does not return. The lexical units' own error and output exits (`ERSYNT`, `ERTYPESTR`, `CHOUT`) raise the same error. They are not reached on the paths `bastxt` uses.

### 10.5 ROSBAS

- Error 37 `No room for function/procedure call` when the stack is within 256 KiB of its end.
- `No room for the program's memory` when the heap or stack cannot be allocated.
- `CALL and USR are not available on this target`.
- An unhandled error is printed with ` at line N` and the program exits with status 1.

`*RosBas` and `*RosBasRun` fail with a message when the SDK lacks the compiler, when the source did not compile, when the output would be written over the source, when `*RosBas` is given no `-o` and a source whose name does not show the program's name, or when the program could not be run. Exit status 130 from a step is reported as `Escape`.

## 11. Configuration

### 11.1 Environment variables

| Variable | Effect |
|---|---|
| `ROSGD_HOSTED_DISPLAY` | The runtime's display size. The engine sets 640x480 when it is not set. |
| `ROSLIN_TASKWINDOW` | In alone mode, the engine reads its own standard input as keys. Task windows set it. |
| `ROSLIN_MOUSE_TRACE=FILE` | Logs each press, release and read with its time. |
| `ROSLIN_SWI_TRACE` | Makes the bridge trace every bridged SWI, Wimp_SlotSize, each redraw picture and each rewritten message file name on standard error. libriscos's own SWI trace also reads it. |
| `ROSLIN_SWILOG` | The directory for libriscos's missing-SWI log. `off` or `0` turns the log off. Without it the log is in `SWILogs` in `$ROSLIN_HOME`, or else in `$HOME`. The log is `<program>,fff`, and the engine logs as `BASIC`. |
| `BASENGINE_DUMP=FILE,MS` | In alone mode, writes the screen as a PPM file every MS milliseconds. For tests. |
| `BASENGINE_SLOT=SIZE` | In alone mode, the `WimpSlot -next` size in place of 640K. For tests. |
| `BASENGINE_SOUND_STATE=FILE` | Writes the sound system's counts to FILE five times a second. For tests. |
| `BASENGINE_HURRY` | Runs `at_prompt()` twice a tick. For tests of the start sequence. |

### 11.2 System variables

| Variable | Set by | Use |
|---|---|---|
| `Choices$Write` | wimpd | The source of the runtime's own `Choices$Write` and `Choices$Path` |
| `BASIC$Dir` | `!Boot`, `!Run` | The application directory |
| `Alias$BASIC`, `Alias$BASIC64`, `Alias$@RunType_FFB`, `Alias$@RunType_FD1`, `Alias$@EditType_FFB`, `Alias$@EditType_FD1` | `!Boot` | See [the `!BASIC` application](#55-the-basic-application) |
| `Wimp$ScrapDir` | The session | Where `*RosBasRun` puts its scrap image |

### 11.3 Build settings

- `tools/build-basic.sh TARGET OUT` builds `OUT/libbbc.a`. TARGET is `host` (clang) or `aarch64` or `x86_64` (`zig cc -target T-linux-musl`). The source is `$BBCBASIC`, by default `src/BBCBASICVforMac`.
- The script joins `vendor/rosgd/gen/rom_basicvfp_t3.c` and `vendor/units/*.c` into one translation unit, and fails unless both `basicvfp_register` and `basicvfp_hand_DISPAT` are present in it.
- The flags are `-std=c11 -O2 -g0 -w -D_GNU_SOURCE -DROS_ARENA_HOSTED -DROS_HOSTED_OWN_AUDIO -DBASICASM_HAVE_X64=1 -DBASICASM_HAVE_A64=1 -ffp-contract=off`, with `-DROS_CAPP_A64_JIT=1` or `-DROS_CAPP_X64_JIT=1` for the processor, so that code from BASIC's assembler can run. `vendor/rosgd/gen/api_gen.c` is also given `-Dros_thunk_OS_Mouse=bas_thunk_OS_Mouse`.
- The library also holds the editor units of BBCBASICVforMac, the BASIC assemblers for x86-64 and AArch64, `apps/basic/audio_ring.c` and `apps/basic/mouse_read.c`.
- The modules built are buffers, resourcefs, messagetrans, fileswitch, vfpsupport, input, drmvideo, systemdevs, spriteextend (without `jpeg.c`), colourtrans, draw, spriteutils, supersample, fontmanager, sharedsnd, soundsched and sound. `printer:` is the engine's own (`apps/basic/print_bridge.c`). `apps/basic/audio_ring.c` replaces the Mac's CoreAudio, and `tools/bas_png_none.c` replaces its PNG writer.
- The compiler and flags are saved in `OUT/flags`. A change rebuilds every object. Otherwise an object is rebuilt when it is older than its source.
- The box engines are compiled with `-DROSLIN_CFSI` and linked statically with the CFSI objects, libjpeg, libpng16 and libz. The Mac engine has no CFSI.
- `apps/rosbas/rosbas.mk` builds the compiler with `cargo --locked --offline --release` for `T-unknown-linux-musl` with `rust-lld`, and `librb.a` with `-std=gnu11 -O2 -fno-PIE -funsigned-char -ffp-contract=off -fno-strict-aliasing -DRB_OS_STACK_CHECK`.

## 12. Security

- The engine runs with the user's privileges and has no [cell](../glossary.md#c). A BASIC program can read and write any file the user can, as on RISC OS. Its HostFS discs reach any top-level Linux directory that a program names.
- The temporary directories are made with `mkdtemp()`, so they have mode 0700. The marker file has mode 0600.
- From a signal handler the engine removes only the files it created itself, using `unlink()` and `rmdir()`, which are async-signal-safe. A directory into which a program wrote other files stays behind. The session directory's name holds the process ID, so a test can find a dead engine's leftovers.
- The Filer and ROSLIN commands pass the program's words to libriscos's `os_cli()`. A BASIC program can therefore start tasks, compile programs and drive the filer, as on RISC OS. libriscos's own rules still apply, including [the Downloads rule](../glossary.md#d) (HLD-R24).
- A ROSBAS program refuses `CALL` and `USR`, so it never jumps into BASIC's memory.
- `bastxt` maps the ROM image read-only, and `MAP_FIXED_NOREPLACE` ensures that it never replaces an existing mapping.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Largest screen | 1920 × 1200 pixels (9,216,000 bytes at 4 bytes a pixel) |
| Engine tick | 20 ms, so the display refreshes at 50 Hz |
| Shell line buffer | 8192 bytes |
| Sound format | 44100 Hz, 16-bit stereo |
| Sound fill | 441 frames every 10 ms |
| Sound ring | 65536 frames (about 1.49 s) at offset 64 MiB |
| Sound queued before the read count is moved | 8820 frames (200 ms), leaving 2205 (50 ms) |
| Sound fillers | 4 |
| Kept mouse release | 80 ms or 2000 ms after the press |
| Delay from Escape to `QUIT` | 10 ticks (200 ms) |
| Wait before the VDU output is turned back on | 250 ticks (5 s) |
| Copies of opened programs recorded | 32 |
| Files recorded in the session directory | 40 |
| HostFS discs recorded | 48 |
| SWI string copies kept | 8 |
| Declaritive low area | 64 KiB |
| Redraw sprite | 4096 × 4096 pixels |
| Application space | 640K alone by default, 16M for a program file run in the window, all of application space (the runtime's default) for an application's program run in the window, at least 4000K for `!BASIC` |
| File name in a Wimp message | 211 bytes |
| Program path and arguments | 4096 bytes each |
| ROSBAS stack | 128 MiB, at least 4 MiB, with a 256 KiB margin |
| ROSBAS heap | 64 MiB, at least 64 KiB |
| bastxt MATCH stack | 64 words |
| bastxt ROM mapping | Rounded up to 64 KiB |

Drawing scales the whole screen into the page and reports the whole page as damaged. A screen that has not changed since the last frame drawn costs one decode and one comparison each tick.

## 14. Verification

The suites are named in `tests/suites.tab` (HLD-R28). Most run in `rosappstest` (`tests/rosappstest.cpp`) on the boxes.

| Suite | What it covers | Requirements |
|---|---|---|
| `rosapps-basic`, part `basic` | `!BASIC` starts and reaches `Ready` with exactly two text lines in the window and no engine command shown. A dropped program in MODE 27 draws a red rectangle and a green circle, checked by pixel, makes sound that soundd plays, and reports its title and `Running`. Keys end it, the status becomes `Finished`, the screen stays, and a further key brings BASIC back. `SYS "Synth_Note"` plays. | K15-R01 to K15-R07, K15-R09, K15-R10, K15-R23, K15-R24 |
| `rosapps-basic`, part `basic`, desktop programs | Declaritive's `Hello` and `Tree` examples. `tests/WimpTest,fd1`: a window from a block, a writable icon, a menu, a submenu by MenuWarning, Wimp_DecodeMenu, a user message. `tests/WimpDraw,fd1`: redraw pixels in red, blue and white. A template loaded with Wimp_LoadTemplate. RISC OS's own `!Chars`, unchanged. Message_Quit ends `!BASIC` and leaves no engine. | K15-R08, K15-R15, K15-R18, K15-R21 |
| `rosapps-basic`, part `basic`, alone mode | `!RunImage -run Alone,fd1` with standard input from `/dev/null` prints its line and exits with status 0. No session directory of a dead engine remains. | K15-R13, K15-R25 |
| `rosapps-basic`, part `basicvars` | An application's `!Run` runs a BASIC program with an argument, as a !Run runs ResFind. The program opens a file by a variable that the `!Run` set, and sets, changes and removes variables. The next line of the `!Run` uses one of them, so it has waited for the program (`tests/rosappstest_basicvars.inc`). | K15-R77, K04-R41 |
| `basiceditor` | `!BASIC`'s editor worked by keys: a program opened without its numbers and saved unchanged; arguments kept and given; an error at its line; a line typed at the prompt in the editor and undone; saved as text; the views; Escape; the debugger's breakpoint, step, variables, going on and Escape while stopped. | K15-R44, K15-R45, K15-R46, K15-R47 |
| `basprog` | Every BASIC program in the build opened, saved unchanged and edited by the editor's own reader and writer. | |
| `filestest-basic`, the disc cases | A name on a disc of the Filer's list, whatever its case, is found by a BASIC program. | K15-R43 |
| `rosapps-basic`, part `basic`, a folder with a space | `!Hello` in `My Things`, run as the filer runs it: its `!Run` runs `Main` by its type in `!BASIC`'s window, and `Main` reads `<Hello$Dir>.Data` and writes `<Hello$Dir>.Out`. `My letter` in `My Things` run by its type: `!Reader`'s `!Run` runs `Main` alone, and `Main` reads the document named in its command line. `My note` run by its type: `!Writer`'s `!Run` runs `Main` by its type in `!BASIC`'s window, and `Main` reads the document named last in its command line. | K15-R08, K15-R13, K15-R42, K15-R44 |
| `rosapps-basic`, part `rqbasic` | With `run_quits`, `!BASIC` started for a program ends when its window closes, and started bare it stays. | K15-R01 |
| `classic-menus-basic` | Every menu item, submenu and dialogue box of `!BASIC`, on a new document and on each sample. | K15-R01, K15-R06 |
| `ports-games` | A probe reads `INKEY(-n)` for held and released keys and `MOUSE` with SELECT. Each of BOX's BASIC games is double-clicked from the filer, and held keys, clicks and scores are checked. | K15-R11, K15-R12 |
| `ports-changefsi` | ChangeFSI starts as the filer starts it, as a task with no `!BASIC` window, in an alone engine with CFSI. JPEG and PNG images dropped on it are converted, checked within an error of 24, and saved from its save box. | K15-R13, K15-R19, K15-R22, K15-R34 |
| `taskwindow` | `BASIC -quit` on a program that reads a line, in a task window. | K15-R13, K15-R14 |
| `samples-basic` | The BBC BASIC samples, each started from `!Code` as a double-click starts it (`samples/basic`). Meteors, a Wimp task run alone: Z held turns the ship ("Z held: the ship turns"), which it reads with `INKEY(-98)`. Meteors run alone with its standard output kept: its score, redrawn as VDU 5 text, is not there ("the score it draws in its redraws is not on its standard output"). Mines, Reversi and Doodle, Wimp tasks of `SYS` calls; Doodle's save box, opened by F3 as a menu ("F3 opens the save box"); Calc in a task window. | K15-R13, K15-R39, K15-R40, K15-R41 |
| `rosapps-gpbasic` | Worm and Copper (BOX's) given to `!GamePane`: titled by the program, drawn frame after frame, run by `!BASIC`'s engine below the pane's child, and ended by Q held, read through `GamePane_Input`. | K15-R35, K15-R36, K15-R37, K15-R38 |
| `cli` | ROSLIN's own commands run from BASIC's `OSCLI`. | K15-R15 |
| `gamepads`, part `languages`, and `tests/gamepadlangs.sh` | A program reads a made-up controller by `SYS` and `ADVAL`. | K15-R74 |
| `ports-strongedlang` | StrongED's BASIC mode runs a program by `BASIC -quit`. `*RosBasRun` compiles and runs one, `*RosBas` compiles one to a program, a program draws in GraphTask and on the interpreter's screen, and an error is reported with its line. A program in the desktop dialect opens its window, a press of its button changes its text and loads a window from a layout, whose event calls its procedure, a form is filled in, a text area holds 600 characters, a menu's item and the icon bar icon call their procedures, a text is saved by the save box and a dropped file loaded, a quit is refused, and it quits. A canvas is drawn, and drawn again after a key, a timer calls its procedure, and a program that asks for a GraphTask window gets one. | K15-R13, K15-R28 to K15-R30, K15-R53, K15-R55, K15-R57 to K15-R60, K15-R62 to K15-R65, K15-R67, K15-R70, K15-R71, K15-R73 |
| ROSBAS's `tests/wimp/run.py`, on the Mac | The desktop dialect against a stand-in for the Wimp: specs (read by Declaritive's own reader), clicks, closing, quitting, errors, refusals, and plain BASIC's names and phrases. Every file of layouts in ROSLIN compiles, and its events are those that `!Glazier` finds. | K15-R53 to K15-R73 |
| ROSBAS's `tests/wimp/desktop.py`, on the Mac | Programs in the desktop dialect on ROSLIN's own Declaritive and `wimpd`, in a desktop in memory: every control worked with the pointer, the keys and `decl_press`, a text of 3000 characters, a close and a quit refused and agreed to, a menu opened, and a text saved by dragging the save box's icon back to the program's window, a canvas drawn, clicked and dragged on, a timer, and keys; and a program with `GRAPHTASK` in `!GraphTask`'s own engine. | K15-R55, K15-R58 to K15-R60, K15-R62 to K15-R65, K15-R67, K15-R69 to K15-R71, K15-R73 |
| `ports-manuals` | F1 in StrongED's BASIC mode opens a keyword's page. | |
| `printtest`, the BASIC program (`tests/basicswis.inc`) | `!BASIC`'s engine runs a program that lists the tasks, decompresses, asks for its task window, sends throwback to itself, drags a sprite, and prints a page and a text. The page's PDF is read back: its colours, what was not drawn on, and the background under them. | K15-R75, K15-R76 |
| `rosapps-edittools`, Edit's BASIC mode | `bastxt` detokenises and tokenises six programs, with and without line numbers, and an edited text. The bytes are compared with RISC OS 5.30's output from the farm (`tests/editbasic/`, `tests/rosappstest_editbasic.inc`). | K15-R31, K15-R32 |
| `wimpcmp-basic` | wimpd's Wimp compared with RISC OS 5.30's, driven by a BASIC player through the register layer. | K15-R15, K15-R16 |

The build of each target checks K15-R33. No suite forces a fault in the engine, so K15-R26 has no test. K15-R17, K15-R20 and K15-R27 have no suite of their own.

## 15. Known limitations

- The screen is scaled by nearest neighbour into the page, and every change reports the whole page as damaged.
- The screen is printed only as a bitmap sprite, never as vectors. A page that a program prints is a picture too: its text cannot be searched or copied in the PDF.
- Wimp_PlotIcon is refused (it is in libriscos only for the programs written for RISC OS), on the screen and on a page.
- `CALL` and `USR` run code that BASIC's assembler made for the machine's own processor, x86-64 or AArch64. ARM code does not run.
- On every target the library's PNG writer is a stub, so `bbc_app_dump_png()` fails. The shell saves the screen instead.
- On the Mac, Wimp_SlotSize does not resize the slot, the CFSI module is absent, and ChangeFSI does not run.
- Wimp_ReadSysInfo is refused, so a program that asks whether the desktop is running gets an error.
- Wimp_ReadPixTrans gives an identity colour table and scale factors from eigen factors only.
- Redraw output is captured only up to 4096 × 4096 pixels.
- Only the last 8 strings that bridged SWIs return stay valid in the runtime's RMA.
- File names in Wimp messages are rewritten only for DataSaveAck, DataLoad, DataLoadAck and DataOpen, and in throwback's messages as they arrive, and only names on discs that this engine mounted are turned into Linux paths.
- A top-level Linux directory called `host` appears as a disc whose name is the directory's name followed by `Top`, such as `hostTop`.
- A program whose name ends in `,fd1` or `,fff` outside an application directory runs from a copy. A program that saves beside its own file writes beside the copy.
- If the engine is killed by a signal, files that a program wrote in the session's `$` stay in `/tmp`.
- Escape typed while a start line is being obeyed is dropped.
- In alone mode the engine reads the keyboard only when `ROSLIN_TASKWINDOW` is set and, for a terminal, when the engine is in the foreground. Otherwise `INPUT` waits for ever.
- `!BASIC`'s FileSwitch keeps a disc that has gone (a stick taken out) until the engine ends, and a disc's name in it has no spaces (K15-R43).
- A ROSBAS program refuses `CALL` and `USR`, and takes its keys from standard input rather than from the Wimp.
- `bastxt` needs the ROM's address range to be free. When it is not, Edit's BASIC mode is not available.

## 16. Related documents

- [Glossary](../glossary.md) and [the high-level design](../01-high-level-design.md), in particular [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program).
- [ROSAPPS: the application shell and engines](K14-rosapps.md), for the shell and the engine protocol.
- [Sound](K16-sound.md), for soundd, the ASND ring's reader and the music service.
- [The SWI layer and the 32-bit-clean process](K05-swi-layer.md), for `swix_regs()` and `lowmem.c`.
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md), for the Wimp SWIs and the redraw picture.
- [Graphics SWIs](K07-swi-graphics.md) and [system SWIs](K08-swi-system.md), for the SWIs a ROSBAS program reaches through libriscos.
- [libriscos: the Wimp client library](K03-libriscos-wimp.md) and [libriscos: the OS layer](K04-libriscos-os.md).
- [RISC_OSLib and RISC OS's own C programs](K09-risc-oslib.md), for the caller of `bastxt`.
- [Declaritive](K13-declaritive.md), [the Filer](K18-filer.md), [printing](K19-printing.md) and [wimpd](K01-wimpd.md).
- [Build, packaging and test system](K20-build-test.md).
- [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md), [GraphTask](../minor/M06-graphtask.md), [development tools](../minor/M09-dev-tools.md), [RISC OS's applications](../minor/M10-riscos-apps.md), [music](../minor/M12-music.md), [runarm32](../minor/M14-runarm32.md) and [help](../minor/M04-help.md).

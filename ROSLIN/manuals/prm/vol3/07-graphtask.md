# GraphTask

## Introduction and Overview

!GraphTask gives a program its own RISC OS screen. It runs the program as a Linux child process, treats everything the program writes on its standard output and standard error as a VDU stream, and draws that stream with ROSLIN's own VDU drivers in a desktop window. The keys typed in the window become the program's standard input.

On RISC OS a program may draw by writing VDU codes to the whole screen. On ROSLIN a program normally draws in its own windows (chapter *Graphics SWIs*). GraphTask is for the programs that expect a whole screen: BBC-style graphics demonstrations, language programs that use a `riscos.vdu` library, programs built for a GraphTask target, and `*` commands whose output uses VDU codes.

GraphTask is a ROSAPPS application. Its window belongs to the shared shell (`apps/rosapp/rosapp.cpp`, installed as `!GraphTask/!RunImage`), and its work is done by an engine called `vduengine` (`apps/graphtask/vduengine.cpp`). The engine runs at most one child program at a time. Volume 5 describes the ROSAPPS shell and its engine link in general; this chapter describes what a program sees when it runs under GraphTask, and GraphTask's own lines on the link.

## Technical details

### How a program's output reaches the window

```mermaid
flowchart TD
    Shell[Shell: the window]
    Engine[vduengine]
    Child[The program]
    Vdu[VDU drivers]
    Shell -->|fd 3 lines, keys| Engine
    Engine -->|fd 4 page pixels| Shell
    Engine -->|stdin: keys| Child
    Child -->|stdout: VDU stream| Engine
    Engine --> Vdu
```

*The processes of a GraphTask window*

A child that links libriscos finds `ROSLIN_TARGET=graphtask` in its environment. libriscos then writes the program's whole VDU stream, unchanged, to standard output, so that the engine's drivers receive every code. Without that variable, and outside a window's redraw, libriscos sends only printable text to standard output and discards other control codes. The session of a Task window sets the same variable for the programs it runs, and shows their streams as text or as a screen.

Standard error is joined to standard output, so a program's error messages are drawn on its screen as VDU text.

The child is started with:

| Item | Value |
|---|---|
| Descriptor 0 | The read end of the key pipe |
| Descriptors 1 and 2 | The write end of the VDU pipe |
| Descriptors 3 and 4 | Closed |
| `ROSLIN_TARGET` | `graphtask` |
| `ROSLIN_GRAPHTASK_KEYS` | The file of the keys held (below) |
| Process group | Its own, led by the child |

Ending the process group ends everything the program started.

### The screen

The drivers start in MODE 28: 640 by 480 pixels, 256 colours, both eigen factors 1. A program may select another mode with VDU 22 (chapter *Graphics SWIs* lists the modes the drivers have). An unknown mode, or MODE 7 (teletext), selects MODE 28. The largest modes are 1056 by 256 and 800 by 600 pixels. There are at most 256 colours, stored as one byte a pixel, and two screen banks.

The engine scales the shown bank into the window's page. A VDU 7 plays `$ROSLIN_RES/Sounds/Beep.wav`.

A VDU feature the drivers lack is reported once on the engine's standard error, as `vdu: WHAT is not done yet`, and otherwise ignored. PLOT codes 208 and above (fonts and sprites) are among them.

### Keys

Each key typed in the window with a code from 1 to 255 is written as one byte to the child's standard input. Codes of 256 and above (the cursor and function keys) are not passed on. The pipe is non-blocking, and a key is lost when it is full, so a program that never reads its input cannot stall the engine.

A program reads its keys from its standard input. Under GraphTask, the game pane's key calls read keys from standard input and convert A to Z to lower case (chapter *The game pane*).

The engine also asks the shell which keys are held and whether the window has the input focus. It keeps both in a small shared file, named in `ROSLIN_GRAPHTASK_KEYS`, from which the game pane's calls in libriscos answer a negative INKEY number.

### Screen banks and frame pacing

A program that animates draws each frame in a bank that is not shown and then shows that bank, so that no frame is seen half drawn. It selects the banks with OS_Byte 112 (the bank drawn in) and OS_Byte 113 (the bank shown), and waits for the next frame with OS_Byte 19. These calls change registers, not the stream, so libriscos writes them into the stream as ROSLIN's own VDU sequence:

```
VDU 23,31,"R","L",op,value,0,0,0,0
```

| Op | Meaning | Effect in the drivers |
|---|---|---|
| 1 | The bank drawn in is *value* | Selects the bank written |
| 2 | The bank shown is *value* | Selects the bank displayed |
| 3 | WAIT, the end of a frame | None |
| 4 | Up to five characters of a window title, from *value* on | Kept until op 5 |
| 5 | The end of the title | Sets the window's title |

For ops 1 and 2, a value of 1 or less means bank 1, and any other value means bank 2. VDU 23 codes 28 to 31 are reserved for programs by RISC OS, and the letters `R` and `L` mark the sequence as ROSLIN's.

OS_Byte 112 and 113 return the previous value in R1, and a value of 0 means bank 1. OS_Byte 19 paces the caller on the monotonic clock at 20 ms a frame, 50 frames a second. Each wait ends 20 ms after the previous one, or immediately if the caller is already late, in which case the schedule restarts from the present time. Frame pacing is done in the child, by libriscos.

Drawing in a bank that is not shown changes nothing in the window. Showing a different bank sends the frame. A mode change returns the drivers to one bank.

### Frames

The engine draws a frame into the page and tells the shell with a `damage` line. Only one frame is in flight at a time. While a frame waits to be shown, the drivers continue to accept VDU bytes, and when the shell sends `shown` the engine draws the latest screen. Frames that arrive faster than the shell shows them are merged.

### Choosing what runs

`open PATH` runs or plays a file:

1. The window's title is the file's leaf, without a `,xxx` suffix. A `!RunImage` takes its application's name as the title, without the `!`.
2. A program that is running in the window is ended, and MODE 28 is selected, so that the file starts on a fresh screen.
3. A *source* (a file of a language whose runner is installed) is run by its runner, with the arguments the runner needs. If the language's application is not there, an error says so.
4. An executable file is run directly, with no arguments. A compiled program that is for another processor, or is not marked as executable, gives an error.
5. Anything else is *played*: its bytes are written to the drivers as VDU codes. A file of VDU codes is therefore drawn, and a text file appears as text.

The runner of a source is found by its file type. `ROSLIN_RUNNER_<TYPE>` (the type in upper-case hexadecimal, at least three digits) overrides the table. Otherwise the runner is looked for under the directory that holds the applications:

| Type | Language | Runner |
|---|---|---|
| &A75 | FasterBASIC | `!FasterBASIC/bin/fasterbasic` |
| &A76 | BCPL | `!BCPL/bin/bcpl` |
| &A7B | Modula-2 | `!Modula2/bin/modula2` |
| &A73 | Python 3 | `!Python3/bin/python3` |
| &A6D | Tcl | `!Tcl/bin/tclsh` |
| &18C | Lua | `!LuaJIT/luajit` |
| &A74 | Forth | `!Forth/bin/f66` |
| &D22 | Lisp (LispText; `.lisp`, `.lsp`) | `!Lisp/Engine-<cpu>` |
| &ED1 | Scheme | `!Scheme/Engine-<cpu>` |
| &A71 | Smalltalk | `!Smalltalk/bin/stpane` |
| &FFB, &FD1 | BBC BASIC | `!BASIC/Engine-<cpu>` |
| &A72 | Logo | `!Logo/Engine-<cpu>` |
| &A89 | Pascal | `!Pascal/bin/pascal` |
| &A88 | Dylan | `!Dylan/bin/dylan` |

For the Scheme and Smalltalk runners, the engine also looks for the game pane's calls on the child's output and draws them (chapter *The game pane*). A file with no type suffix, or a Text file, is given a type by its ending: `.lisp` and `.lsp` are &D22, `.ss` and `.scm` are &ED1, `.mst` and `.st` are &A71, `.lua` is &18C, `.py` is &A73, `.tcl` is &A6D, and `.lg` and `.logo` are &A72.

### Running a * command

`run SHELL|COMMAND` runs a `*` command in the window. The child is `SHELL --shell COMMAND`, where SHELL is the task window's program, which obeys one command line when given `--shell`. The programs the command starts share its output pipe and its process group, so their output is the window's VDU stream. StrongED's BASIC and Mojo modes and !Code's Run in GraphTask use this, by starting `!GraphTask -cmd COMMAND` through `<GraphTask$Dir>`.

A command `-cmd BASIC PROGRAM` (or `BASIC64`) is passed to !BASIC when `BASIC$Dir` is set, because BBC BASIC draws with its own VDU drivers in its own window and writes no VDU stream.

### Ending a program

When a program is ended (the window closed, another program started, or the engine told to quit), the engine sends `SIGTERM` to the child's process group and closes both pipes, so the child also sees the end of its input. If the child has not ended after about 1 s it sends `SIGTERM` again, and after about 2 s `SIGKILL`. It then sends `SIGTERM` to the group once more, to end anything the child left running. When the window is closed, the shell allows the engine half a second to end and then stops it with `SIGKILL`, so a child that takes longer receives only the first `SIGTERM`.

An application started for one program (`!GraphTask FILE`, `!GraphTask -cmd COMMAND`) ends with that program's window.

### Limits

| Item | Limit |
|---|---|
| Programs per window | 1 |
| Page width and height | 1 to 8192 pixels |
| Read from the child | 16384 bytes at a time |
| One game pane call | 2047 bytes, the rest dropped |
| Child shutdown | `SIGTERM` at once and at 1 s, `SIGKILL` at 2 s |
| Frame pacing | 20 ms (50 Hz) |
| Screen banks | 2 |
| Palette | 256 entries |

## Command lines

GraphTask is started by running its application directory. Its `!Run` sets `GraphTask$Dir`, loads its icons and runs `!RunImage` with the arguments it was given.

| Command line | Meaning |
|---|---|
| `!GraphTask` | Opens a window with the welcome text |
| `!GraphTask FILE` | Runs or plays FILE in a new window. The application ends with that window |
| `!GraphTask -cmd COMMAND` | Runs the `*` command in a new window. The application ends with that window |
| `!GraphTask -cmd BASIC ... PROGRAM` | Passes PROGRAM to !BASIC when `BASIC$Dir` is set |
| `vduplay STREAM OUTDIR` | Plays a stream offline (below) |

`vduplay` plays a file of VDU codes through the drivers offline and writes three files into OUTDIR: `Screen` (the bank drawn in, one byte a pixel, top row first), `Palette` (256 entries of &BBGGRR00) and `Mode` (a line with the mode number, width, height and number of colours). It exits with 2 on incorrect usage and 1 if the stream cannot be opened. `tests/vdu-compare.py` runs the same streams on RISC OS 5.30 and compares the `Screen` files byte for byte. `vduplay` is built for the Mac host only.

## The engine link

The shell and `vduengine` exchange text lines on descriptor 3, and descriptor 4 is the shared page buffer of RGBA pixels. Volume 5 describes the link in general.

### `new`

**Syntax**

`new` or `sample`, from the shell.

**Use**

Selects MODE 28, writes the welcome text, and draws.

### `open`

**Syntax**

`open PATH` or `open PATH|NAME|TYPE`, from the shell.

**Answer**

`title LEAF`, then `inspect`, or `error PATH cannot be read.`, or `error LEAF could not be started.` Other `error` lines say that a language's application is missing, or that a compiled program cannot run here.

**Use**

Runs or plays the file at the Linux path PATH, as *Choosing what runs* describes. The part from the first `|` is ignored.

### `run`

**Syntax**

`run SHELL|COMMAND`, from the shell.

**Answer**

`title LEAF`, then `inspect`.

**Use**

Runs the `*` command COMMAND through `SHELL --shell`. A line with no `|` is ignored. The title is the command's last word.

### `key`

**Syntax**

`key CODE M`, from the shell.

**Use**

Writes byte CODE to the child's input if a child is running and CODE is from 1 to 255. M is ignored.

### `held`

**Syntax**

`held K0 K1 K2 K3`, from the shell, after the engine has sent `keys`.

**Use**

The keys held, as four words in hexadecimal.

### `focus`

**Syntax**

`focus N`, from the shell, after the engine has sent `focus`.

**Use**

N is 1 when the window has the input focus.

### `page`

**Syntax**

`page W H K O`, from the shell.

**Use**

Binds a page of W by H pixels (1 to 8192) at byte offset O in the buffer. K is read and ignored. A new page clears any frame in flight and draws immediately.

### `shown`

**Syntax**

`shown`, from the shell.

**Use**

The last frame is on the screen, so the next may be drawn.

### `quit`

**Syntax**

`quit`, from the shell.

**Use**

Ends the child and exits with status 0. End of file on descriptor 3 does the same, without waiting for the child.

### `hello`

**Syntax**

`hello GraphTask 1 (ROSLIN's VDU drivers)`, from the engine, once at start.

### `doc`

**Syntax**

`doc 1 MW MH MW MH`, from the engine.

**Use**

Sent at start and when the mode changes. The sizes are the document's at 100% scale in hundredths of a millimetre: the mode's size in OS units, halved (a desktop pixel is two OS units), times 10000 / 354. MODE 28 gives `doc 1 18079 13559 18079 13559`.

### `inspect`

**Syntax**

`inspect MODE n|Running| | ` or `inspect MODE n|Finished| | `, from the engine.

**Use**

Sent when a child starts or ends, after a file is played, and after `new`.

### `damage`

**Syntax**

`damage 0 0 W H`, from the engine.

**Use**

A frame has been drawn into the page, covering the whole page.

### `sound`

**Syntax**

`sound PATH`, from the engine.

**Use**

Sent for VDU 7, when `ROSLIN_RES` is set. The shell plays the file.

## Variables

### `GraphTask$Dir`

**Value**

The application's directory, set by its `!Boot` and `!Run`.

**Use**

Other programs pass work to `<GraphTask$Dir>`.

### `ROSLIN_TARGET`

**Value**

An environment variable: `graphtask` in every child of GraphTask, and in the programs that a Task window's session runs. !GamePane sets it to `gamepane`.

**Use**

When it is `graphtask`, libriscos writes the whole VDU stream to standard output, and paces OS_Byte 19.

### `ROSLIN_RUNNER_<TYPE>`

**Value**

An environment variable: the path of a runner.

**Use**

Overrides the runner for one file type, given in upper-case hexadecimal with at least three digits (`ROSLIN_RUNNER_A75`).

## Application notes

### Writing a program for GraphTask

A C program that links libriscos and draws with OS_WriteC, OS_Plot and the colour SWIs draws in GraphTask's window when it is run there, with no change. A Task window shows the same program's screen in its session. Where `ROSLIN_TARGET` is not `graphtask`, the program prints only its text. A program that needs keys reads its standard input, and one that animates uses OS_Byte 112, 113 and 19 as on RISC OS.

### Showing a stream that was saved

A file of VDU codes (saved from a program's output, for example) dropped on GraphTask is played and drawn. It starts in MODE 28, and a stream that begins with its own VDU 22 sets its own mode.

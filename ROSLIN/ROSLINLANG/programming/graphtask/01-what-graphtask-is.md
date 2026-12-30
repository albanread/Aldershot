# What GraphTask is

`!GraphTask` gives a program its own RISC OS screen, in a desktop window. It runs the program as a child process, and treats everything that the program writes on standard output and standard error as a [VDU stream](../glossary.md#v). This is the stream of bytes that RISC OS's screen drivers accept, in which printable characters are drawn as text and control codes select modes, set colours, move the cursors and plot graphics. ROSLIN's own VDU drivers draw the stream. The keys typed in the window become the program's standard input.

A program written this way draws in the same way as a program on a RISC OS machine, with `MODE`, `GCOL`, `PLOT` and text at the cursor. It needs no window code, no poll loop and no binding to the desktop. Any language that can write bytes to standard output can draw in GraphTask.

```mermaid
flowchart LR
    U["User"] -->|"drops a program, types keys"| GT["!GraphTask"]
    GT -->|"starts, keys on standard input"| P["The program"]
    P -->|"VDU codes on standard output and error"| GT
    GT --> D["ROSLIN's VDU drivers"]
    D --> Win["The window: the program's screen"]
```

## Running a program in GraphTask

| Way | What happens |
|---|---|
| Drag the program onto `!GraphTask`'s icon on the icon bar, or onto its window | A new window opens and runs the program |
| Double-click `!GraphTask` with no program | A window opens with a welcome text. A program dropped on it runs there |
| `!Code`'s Run in GraphTask | `!Code` builds the program if necessary and runs it in a GraphTask window |
| `*Run <GraphTask$Dir> FILE` | Runs `FILE` in a new window. `GraphTask$Dir` is set once the Filer has seen `!GraphTask` |
| `*Run <GraphTask$Dir> -cmd COMMAND` | Runs the `*` command `COMMAND` in a new window, through the task window's command line |
| An application made by `!Code`'s Build for | Its `!Run` runs its `!RunImage` in GraphTask |

When `!GraphTask` is started for one program, it ends when that program's window is closed. A window runs one program at a time. Dropping another program on the window ends the first.

When the program ends, its screen remains as the program left it, and the window's status strip shows `Finished`. When the window is closed or another program is dropped on it, GraphTask closes the program's pipes. A program that is still running then sees the end of its input, and is sent `SIGTERM` after about 1 s and `SIGKILL` after about 2 s, together with every process it started.

## Which programs GraphTask runs

`!GraphTask` runs an executable file directly, such as a Linux program of type &E1F or &FE6. A source file in a language that it recognises is run by that language's program, its **runner**, which `!GraphTask` finds in the applications directory beside it:

| Type | Language | Runner |
|---|---|---|
| &A75 | FasterBASIC | `!FasterBASIC/bin/fasterbasic` |
| &A76 | BCPL | `!BCPL/bin/bcpl` |
| &A7B | Modula-2 | `!Modula2/bin/modula2` |
| &A89 | Pascal | `!Pascal/bin/pascal` |
| &A73 | Python 3 | `!Python3/bin/python3` |
| &A6D | Tcl | `!Tcl/bin/tclsh` |
| &18C | Lua | `!LuaJIT/luajit` |
| &A74 | Forth | `!Forth/bin/f66` |
| `.lisp` | Common Lisp | `!Lisp`'s engine |
| &ED1, `.ss` or `.scm` | Scheme | `!Scheme`'s engine |
| &A71, `.st` or `.mst` | Smalltalk | `!Smalltalk/bin/stpane` |
| &A72, `.lg` or `.logo` | Logo | `!Logo`'s engine |

The environment variable `ROSLIN_RUNNER_XXX`, where `XXX` is the type in upper-case hexadecimal, names another runner for type `XXX`. Any other file that `!GraphTask` is given is played, which means that its bytes are drawn as VDU codes on the current screen. A file saved from a VDU stream can therefore be shown again.

C, C++ and Mojo programs, and the compiled programs of other languages, are executables, so they run directly.

### BBC BASIC

BBC BASIC draws with its own VDU drivers, in `!BASIC`'s own window, and writes no VDU stream. `!GraphTask` therefore passes a BBC BASIC program to `!BASIC`. When it is asked to run `BASIC ... PROGRAM` and `!BASIC` has been seen, it runs the program in a `!BASIC` window instead. A BBC BASIC program that draws does not need GraphTask, because double-clicking it runs it in a `!BASIC` window, which has its own full VDU screen, in modes of up to 16 million colours.

## What the program is given

| Item | Value |
|---|---|
| Standard input | A pipe that carries the codes of the keys typed in the window |
| Standard output and standard error | One pipe, whose bytes are the window's VDU stream |
| `ROSLIN_TARGET` | `graphtask` |
| The screen | MODE 28: 640 by 480 pixels in 256 colours |

Standard error is part of the stream, so a program's error messages, such as a Python traceback, are drawn on its screen as text.

A program can tell from `ROSLIN_TARGET` that it is running in GraphTask. A program that links libriscos and calls `OS_WriteC` and the other VDU SWIs has its output written in full to the stream when `ROSLIN_TARGET` is `graphtask`. When the program runs anywhere else, such as in a task window, libriscos passes on only printable text and line ends, and discards the other codes.

## See also

- [Drawing with VDU codes](02-drawing-with-vdu-codes.md)
- [Input, frames and limits](03-input-frames-and-limits.md)
- [The game pane in GraphTask](../gamepane/01-what-the-game-pane-is.md#the-game-pane-in-graphtask)

# Running programs

A FasterBASIC program is compiled and run by `bin/fasterbasic` each time it is started. This chapter describes the ways to start it, the four places it can run, and bundles, which are programs packed into a single executable file.

## How a run proceeds

```mermaid
flowchart LR
    src["Source file (&A75)"] --> lex["Lexer"]
    lex --> parse["Parser"]
    parse --> sem["Semantic checks"]
    sem --> gen["LLVM code generation"]
    gen --> jit["Machine code in memory"]
    jit --> run["The program runs"]
```

1. `bin/fasterbasic` loads the source file.
2. The lexer splits the text into tokens, and the parser builds the program's structure.
3. The semantic checks find undeclared labels, unmatched blocks, wrong uses of `SHARED` and similar mistakes.
4. LLVM turns the program into machine code for the processor, which is AArch64 on an Arm machine and x86-64 on an Intel one.
5. The code runs immediately in the same process. When it ends, the process ends with the program's exit status.

An error at any step before the program runs stops the run. The errors are printed, followed by `FasterBASIC: the program did not compile`.

FasterBASIC has no interactive prompt where you type one statement at a time. Each run compiles a whole source file. To try a statement, put it in a program in the [IDE](02-the-ide.md) and press F5.

## Ways to start a program

| Way | What happens |
|---|---|
| Double-click a source file | A task window named `FasterBASIC` opens, and the program runs in it. |
| `*FasterBASIC <file>` in a task window | The program runs in that task window. |
| F5 in the IDE | The program runs in the IDE's output pane, or in `!GraphTask` or `!GamePane`, as Run in chooses. |
| Drop a source file on `!GraphTask`'s or `!GamePane`'s icon | That application runs the program in its window. |
| Run a bundle | The bundle runs its own program. |

## Task windows

A [task window](../glossary.md#t) is a desktop window that acts as a text terminal for a command. The program's output appears in it, and what you type in it is the program's input.

The [Task window](../../taskwindow/README.md) shows each program that you run in a block of its own. If the program uses the [graphics statements](../riscos/03-graphics.md), its screen appears in its block, as in `!GraphTask`, and Shift-F11 shows that screen in the whole window.

The Task window is a full terminal, as `!Terminal` is. The following codes are the most useful to FasterBASIC programs:

| Output | Effect in a task window |
|---|---|
| Line feed | Starts a new line. |
| Tab | Moves to the next multiple of 8 columns. |
| `ESC [ 2 J` | Clears the window. |
| `ESC [ row ; col H` | Places the cursor, counting from 1 at the top left. `LOCATE` writes this. |
| `ESC [ 0 K`, `ESC [ 0 J` | Clear to the end of the line, or of the screen. |
| `ESC [ A`, `B`, `C`, `D` | Move the cursor up, down, right or left. |
| Colour codes (`ESC [ ... m`) | Set the text's colour. `COLOR` writes these. |

Escape typed in a task window interrupts the program, which ends immediately.

## Run targets

A program's **run target** is where its [graphics statements](../riscos/03-graphics.md) are drawn. Text output always goes to the program's standard output. The target is chosen in this order:

1. The environment variable `ROSLIN_TARGET`, when it is set. `!GraphTask`, `!GamePane` and the Task window set it for the programs they run.
2. Otherwise, a bundle's own target.
3. Otherwise, the command target.

| Target | `ROSLIN_TARGET` | Graphics | Keys and mouse |
|---|---|---|---|
| Command | not set, or any other value | Not drawn. `SCREEN` is ignored, and `GSCREENWIDTH` and `GSCREENHEIGHT` return 640 and 480. | `GINKEY` reads a key typed in the terminal. |
| GraphTask | `graphtask` | Written as [VDU codes](../glossary.md#v) on standard output, which `!GraphTask` or the Task window draws in screen mode 28, 640 by 480 pixels in 256 colours. | `GINKEY` reads a key from the program's window. |
| GamePane | `gamepane` | Drawn on the game pane's canvas, 320 by 240 pixels unless `SCREEN` asks for another size, at most 640 by 480. | `GINKEY` reads keys typed in the pane. `GMOUSEX`, `GMOUSEY` and `GMOUSEBUTTON` read the pointer. |
| Wimp task | `wimp` | Not drawn. | As the command target. |

In the command target, the first graphics statement prints one line, which says that graphics are drawn only in GraphTask or GamePane.

A program run in the game pane must be started by `!GamePane`. Otherwise its first graphics statement prints `GamePane: this program is not in a game pane: drag it onto !GamePane` and no graphics are drawn.

### Running in GraphTask

`!GraphTask` gives a program its own RISC OS screen in a desktop window. It treats everything the program writes, on standard output and standard error, as a VDU stream, and draws it. Keys typed in the window become the program's input.

To run a program there:

1. Make sure `!GraphTask` and `!FasterBASIC` are in the same directory.
2. Drag the source file to `!GraphTask`'s icon on the icon bar, or choose Run in, GraphTask in the IDE and press F5.

`!GraphTask` looks for the program that runs a file of type &A75 at `!FasterBASIC/bin/fasterbasic` beside its own application. The environment variable `ROSLIN_RUNNER_A75` names another program to use instead.

### Running in the game pane

`!GamePane` shows a picture for games in a desktop window, in which each pixel is a colour number. A FasterBASIC program draws on it with the graphics statements, and `VSYNC` ends each frame.

1. Make sure `!GamePane` and `!FasterBASIC` are in the same directory.
2. Drag the source file to `!GamePane`'s icon, or choose Run in, GamePane in the IDE and press F5.

While the pane's window is closed, the program waits at its next `VSYNC` until the window is opened again. If the pane goes away, the program prints `The game pane has gone` and ends with exit status 1.

## Arguments

Words that follow the file name on the command line are passed to the program. The program sees the file's name first and then the words. In this build the program cannot read them, because `COMMAND$` and `COMMANDCOUNT` are not provided (see [What this build provides](../appendix/03-roslin-build.md)). A program that needs settings can read a [system variable](../riscos/02-files-and-commands.md#system-variables) instead.

## Bundles

A **bundle** is one executable file that contains `bin/fasterbasic` with a program's source appended. The IDE's Build for writes it. A bundle has file type &FE6 (UnixEx), so you can:

- double-click it, or run it with `*Run`;
- run it in a task window;
- drop it on `!GraphTask`'s or `!GamePane`'s icon.

When a bundle runs, it finds its own source at its end, writes it to a new directory of the form `/tmp/roslin-run-XXXXXX`, runs it, and removes the directory when it ends. Its target is the one it was built for, unless `ROSLIN_TARGET` names another. Arguments given to the bundle are passed to the program.

### The bundle format

A bundle is the program `bin/fasterbasic` followed by:

| Part | Size |
|---|---|
| The source text | As long as the source |
| The library entries | Each: a path, a zero byte, a length of 8 bytes (little-endian), and the file's bytes |
| The source's leaf name | 64 bytes, padded with zeros |
| The target | 4 bytes, little-endian: 0 command, 1 GraphTask, 2 GamePane, 3 Wimp task |
| The source's length | 8 bytes, little-endian |
| The library entries' total length | 8 bytes, little-endian |
| The magic | The 10 characters `ROSLINRUN2` |

FasterBASIC has no library directory, so its bundles have no library entries. An older form of trailer, ending in `ROSLINRUN1`, has no library length and is also accepted. A source of 1 GB (2^30 bytes) or more is not accepted.

## Faults

A program that reads or writes memory it does not own, or runs an illegal instruction, is stopped. The command reports the signal, the address and the program counter:

```
FasterBASIC: the program stopped with signal 11 at &0 (pc &FFFF8A2C1040)
```

The run ends with exit status 1. [The ROSLIN environment](../riscos/05-environment.md#faults) gives the details.

## See also

- [The IDE](02-the-ide.md)
- [Graphics statements](../riscos/03-graphics.md)
- [The ROSLIN environment](../riscos/05-environment.md)

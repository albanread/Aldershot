# The !FasterBASIC application

FasterBASIC on ROSLIN is one RISC OS [application directory](../glossary.md#a), `!FasterBASIC`. It contains the compiler, the [IDE](02-the-ide.md), some example programs and the files that tell the desktop about FasterBASIC source files. This chapter describes what is in the application, the `*FasterBASIC` command, the file type and what happens when you open a source file.

## What the application contains

The application is a directory whose name starts with `!`. The desktop treats such a directory as one program. A double-click runs it, and its icon represents it in a Filer window.

| Item | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the desktop runs when it first sees the application. It sets the system variables and the file type described below. |
| `!Run` | The Obey file that a double-click runs. It runs `!Boot` and then starts the IDE. |
| `!Sprites` | The icons for the application and for its file type. |
| `!SpritesV` | Vector forms of the same icons, for desktops that draw icons as outlines. |
| `!Help` | A short text about FasterBASIC. |
| `bin/fasterbasic` | The compiler and runtime: one static 64-bit Linux program. |
| `bin/ide` | The IDE, which edits, runs and builds programs. |
| `Examples` | Eleven example programs, and `Alien/sprtz`, a sprite file that the `Sprites` example loads. |

`bin/fasterbasic` is an ordinary Linux program. It reads a source file, compiles it to machine code in memory with LLVM, and runs that code immediately in its own process. No object file or executable is written. The same program contains the whole runtime: strings, arrays, lists, hashmaps, classes, workers and the RISC OS calls.

## What !Boot sets

`!Boot` sets these [system variables](../glossary.md#s) when the desktop first sees the application.

| Variable | Value | Effect |
|---|---|---|
| `FasterBASIC$Dir` | The application's directory | Other commands find the application through it. |
| `Alias$FasterBASIC` | `Run <FasterBASIC$Dir>.bin.fasterbasic %*0` | Defines the `*FasterBASIC` command. |
| `File$Type_A75` | `FBasic` | Names file type &A75. |
| `Alias$@RunType_A75` | `TaskWindow "<FasterBASIC$Dir>.bin.fasterbasic %0" -name FasterBASIC` | Runs a source file in a [task window](../glossary.md#t) when you double-click it. |
| `Alias$@EditType_A75` | `Run <FasterBASIC$Dir>.bin.ide -lang fasterbasic %*0` | Opens a source file in the IDE when the desktop asks for it to be edited. |

It also loads the application's sprites with `IconSprites`, so that FasterBASIC files show their own icon.

## The file type

A FasterBASIC source file has the [file type](../glossary.md#f) &A75, named `FBasic`. ROSLIN keeps a file's type in its Linux name, as a suffix of a comma and three hexadecimal digits. A program that the desktop shows as `Hello` is stored as `Hello,a75` on the Linux disc.

A source file is plain text. Lines end with a line feed. A carriage return before the line feed is ignored. Other file types also work with the command, because the compiler reads any file you name, whatever its type.

## Starting the application

1. Double-click `!FasterBASIC` in a Filer window. `!Run` runs `!Boot` and starts the IDE with no file. The IDE opens the program you worked on last, or the first time a new program that prints a greeting.
2. Drag a FasterBASIC file to the `!FasterBASIC` icon, or start the application with a file. `!Run` passes the file to the IDE, which loads it.
3. Double-click a FasterBASIC file. The desktop runs `Alias$@RunType_A75`, so a task window named `FasterBASIC` opens and the program runs in it. The window stays open at its `*` prompt when the program ends.

The [IDE chapter](02-the-ide.md) describes the editor. The [running programs chapter](03-running-programs.md) describes the places a program can run.

## The *FasterBASIC command

`*FasterBASIC` compiles a program and runs it. You can type it in a task window, at the `*` prompt of a command line, or in an Obey file.

```
*FasterBASIC [-c] [-t] [-O0..3] <file> [<arguments>]
```

| Option | Meaning |
|---|---|
| `-c` | Compile only. The program is checked and compiled, and any errors are reported, but it is not run. |
| `-t` | Report the compile time after compiling, with its parts. |
| `-O0`, `-O1`, `-O2`, `-O3` | The LLVM optimisation level. The default is `-O2`. |
| `<file>` | The source file, given as a RISC OS name or a Linux path. |
| `<arguments>` | Words passed to the program after its file name. |

Options must come before the file name. The first word that does not start with `-` is the file, and everything after it belongs to the program. A word that starts with `-` but is not one of the options above also ends the options and is taken as the file name.

The file is found as RISC OS finds files. A Linux path that exists is used unchanged. Otherwise the name is read as a RISC OS name, and a file of that name with any `,xxx` type suffix is accepted. The [files chapter](../riscos/02-files-and-commands.md#how-a-file-name-is-found) gives the rules.

### What -t prints

With `-t` the compiler prints one line after compiling, of this form:

```
Compiled 12 lines in 41.20 ms (LLVM O2: IR 3.10, passes 9.80, code 20.40)
```

The first time is the whole compile, in milliseconds. The three times in brackets are the generation of LLVM's intermediate code, LLVM's optimisation passes and the generation of machine code.

### The optimisation levels

The optimisation level also changes how array subscripts are treated.

| Level | Array subscripts |
|---|---|
| `-O0` | A subscript outside the array's bounds stops the program with a fault. |
| `-O1` | A subscript outside the bounds is moved to the nearest bound. |
| `-O2` (default) | Subscripts are not checked. |
| `-O3` | Subscripts are not checked, and some extra loop optimisations are made. |

See [array bounds](../language/06-arrays.md#bounds-and-subscripts) for what this means for your programs.

## Messages from the command

The command reports its own problems as one line each on its standard error. In a task window and in the IDE, standard error appears with the program's output.

| Message | Meaning | Exit status |
|---|---|---|
| `Syntax: FasterBASIC [-c] [-t] [-O0..3] <file> [<arguments>]` | No file was named. | 2 |
| `FasterBASIC: <file> not found` | The file does not exist, or is a directory. | 1 |
| `FasterBASIC: the program did not compile` | The compiler found errors. They are printed before this line. | 1 |
| `FasterBASIC: not enough memory` | The compiler ran out of memory. | 1 |
| `FasterBASIC: the program could not be run` | The compiled program has no entry point. | 1 |
| `FasterBASIC: the program stopped with signal N at &ADDR (pc &PC)` | The program caused a memory fault or ran an illegal instruction. | 1 |

When the program runs to its end, the command's exit status is the program's own exit status, from 0 to 255. A program that ends normally returns 0. [Exit status and faults](../riscos/05-environment.md#exit-status) describes the other values.

## The example programs

The `Examples` directory contains eleven programs and one file that is not a program, `Alien/sprtz`, which is a sprite file that the `Sprites` example loads. The IDE's File > Examples menu lists the programs only.

| Program | What it shows |
|---|---|
| `Hello` | `PRINT`, a `FOR` loop and a string. |
| `Input` | `INPUT` of a line of text. |
| `Sieve` | An array of integers and a timed loop, using `OS_ReadMonotonicTime`. |
| `SWIs` | `SYS` by name and number, `BLOCK`, `PEEK$`, `POKE` and an X SWI's flags. |
| `Greeter` | A desktop window made with [Declaritive](../riscos/04-desktop.md). |
| `Shapes` | The [graphics statements](../riscos/03-graphics.md): rectangles, lines, circles, points and text, in GraphTask or on the game pane. |
| `Sprites` | [Sprites](../riscos/03-graphics.md): one placed six ways, one drawn in a block, and one loaded from `Alien/sprtz`, in GraphTask or on the game pane. |
| `Bounce` | A ball in a box for half a minute, sixty frames a second, in GraphTask or on the game pane. |
| `Counter` | A window with buttons, a Wimp task made with Declaritive. |
| `Harbour` | A [class](../language/09-classes.md), classes that extend it, a list that holds their objects, and destructors. |
| `Tank` | An [abstract class](../language/09-classes.md#abstract) of swimmers, each of which moves and draws itself, in GraphTask or on the game pane. |

Open any of them in the IDE and press F5 to run it. `Hello`, `Input`, `Sieve`, `SWIs` and `Harbour` print, and run anywhere. `Greeter` and `Counter` are Wimp tasks. The others draw, so choose GraphTask or GamePane with F7 first.

## Other tools that run FasterBASIC

`!Code`, ROSLIN's general IDE, also builds and runs FasterBASIC files. Its Build runs `*FasterBASIC -c <file>` and its Run runs `*FasterBASIC <file>`. It reads the compiler's error lines and places each at its line and column.

## See also

- [The IDE](02-the-ide.md)
- [Running programs](03-running-programs.md)
- [The ROSLIN environment](../riscos/05-environment.md)

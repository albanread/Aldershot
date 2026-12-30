# The !BCPL application

BCPL on ROSLIN is one [application directory](../glossary.md#a), `!BCPL`. It contains the compiler, the IDE, the library of BCPL modules and a set of example programs. This chapter describes what is inside it, what it sets up when the desktop first sees it, and what happens when you open a BCPL file.

## What the application holds

| Item | What it is |
|---|---|
| `!Boot` | An Obey file that the filer runs when it first shows the application. It sets the system variables and the file type described below. |
| `!Run` | An Obey file that runs when you double-click `!BCPL`. It runs `!Boot`, then opens the IDE. |
| `!Sprites` | The application's icons, and the icon for BCPL source files. |
| `!Help` | A short text that describes the application. |
| `bin/bcpl` | The compiler and run-time system, a static 64-bit Linux program. It compiles a program and runs it immediately. |
| `bin/ide` | The IDE, which edits a program, runs it and shows its output. |
| `lib` | The library of BCPL source modules that programs can use. |
| `Examples` | Example programs, each a BCPL source file. |

### The library directory

`lib` contains these modules. Each is a BCPL source file whose name ends `.bcl`.

| Module | Contents | Chapter |
|---|---|---|
| `libhdr` | The constant `ENDSTREAMCH` | [Library modules](../library/07-library-modules.md#libhdr) |
| `maths` | Small integer routines such as `maths_sq` | [Library modules](../library/07-library-modules.md#maths) |
| `geom` | Areas and perimeters, such as `geom_area_of_rect` | [Library modules](../library/07-library-modules.md#geom) |
| `riscos` | Common RISC OS calls, such as `riscos_time` | [The riscos module](../riscos/02-the-riscos-module.md) |
| `declaritive` | Desktop windows described in JSON | [Declaritive windows](../riscos/04-declaritive.md) |
| `gamepane` | Drawing in the game pane | [The game pane](../riscos/05-gamepane.md) |
| `gamepad` | Game controllers | [The game pane](../riscos/05-gamepane.md#game-controllers) |

A program uses a library module by calling one of its routines with the module's name as a prefix, for example `riscos_time()`. The compiler recognises the prefix and links the module in. [Modules and GET](../language/11-modules-and-get.md) explains the rule.

### The examples

| Example | What it shows |
|---|---|
| `Hello` | Output, a `FOR` loop, `WRITEF`, a string's characters and a line of input |
| `SWIs` | SWI calls by number and by name, registers in and out, and an error from the X form |
| `Files` | A file written and read back through RISC OS streams |
| `Greeter` | A desktop window made with Declaritive, with typing, ticks and a Quit button |
| `Bench` | Timing tests: a recursive Fibonacci function, a sieve of primes and a hash table |
| `Mandelbrot` | The Mandelbrot set drawn in characters with floating-point arithmetic |
| `Primes` | The primes below a number that you type, found with a sieve |
| `Lines` | String art drawn with the game pane's routines, for GraphTask or GamePane |
| `Bat` | A small game with a bat and a ball, for GamePane |
| `Shapes` | [Classes](../language/14-classes-and-objects.md), drawn in characters in the output pane |
| `Pond` | An animation whose fish, ducks and ripples are objects, for GamePane or GraphTask |
| `Timers` | A desktop program of several windows, each an object |

## What !Boot sets

When the filer first shows `!BCPL`, it runs `!Boot`. `!Boot` sets these [system variables](../glossary.md#s).

| Variable | Value | Effect |
|---|---|---|
| `BCPL$Dir` | The application's directory | Other variables and commands find the application through it. |
| `Alias$BCPL` | `Run <BCPL$Dir>.bin.bcpl %*0` | Defines the [*BCPL command](02-the-bcpl-command.md). |
| `File$Type_A76` | `BCPL` | Gives file type &A76 the name `BCPL`. |
| `Alias$@RunType_A76` | `TaskWindow "<BCPL$Dir>.bin.bcpl %0" -name BCPL` | A double-click on a BCPL file runs it in a task window named `BCPL`. |
| `Alias$@EditType_A76` | `Run <BCPL$Dir>.bin.ide -lang bcpl %*0` | Editing a BCPL file opens it in the IDE. |

`!Boot` also loads `!Sprites` with `IconSprites`, so that BCPL files show their own icon.

## The BCPL file type

A BCPL source file has [file type](../glossary.md#f) &A76, named `BCPL`. On the Linux file system ROSLIN records the type as a `,a76` suffix on the file's name, so `Hello,a76` is a BCPL file called `Hello`. A file of type &FFF (text) can also contain BCPL source, and the compiler reads either.

What happens to a BCPL file depends on how you open it.

| Action | Result |
|---|---|
| Double-click the file | The program runs in a task window named `BCPL`. Its output appears there, and it reads its input there. |
| Edit the file (the filer's edit action) | The IDE opens with the file loaded. |
| Double-click `!BCPL` | The IDE opens with the program that was open last, or with a short example the first time. |
| Drag the file onto the IDE's window | The IDE loads it. |
| Drag the file onto `!GraphTask` or `!GamePane` | The program runs in that pane. See [run targets](04-running-programs.md#run-targets). |

## Starting the IDE

`!Run` runs `!Boot` and then `<BCPL$Dir>.bin.ide -lang bcpl`, with any file that was passed to it. [The IDE](03-the-ide.md) describes the IDE's window, keys and menus.

## See also

- [The *BCPL command](02-the-bcpl-command.md)
- [Running programs](04-running-programs.md)
- [Files and names](../riscos/03-files-and-names.md)

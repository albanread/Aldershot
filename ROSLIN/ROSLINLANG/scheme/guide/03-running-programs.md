# Running programs

A Scheme program is a file of forms that are evaluated in order. On ROSLIN it can run in four places: the IDE's REPL, a task window, `!GraphTask` and `!GamePane`. It can also be run as the `*Scheme` command. This chapter describes each, and what a program can use in each.

## Run in the REPL

Run (Ctrl-R) evaluates the active buffer in the engine that draws the IDE, as [the IDE chapter](02-the-ide.md#evaluation) describes. The buffer does not need to be saved. Its output appears in the REPL, and its definitions remain in the REPL's top level afterwards. This is the only place where a program can create its own windows.

## Run in a task window

Run in > A task window (the command) runs the buffer's saved file in a [task window](../glossary.md#t), which is a text window of the desktop in which a command runs as if at a terminal. The front end starts the command

```
TaskWindow "<Scheme$Dir>/Engine-<arch> --load <path>" -name SchemeRun
```

so a second engine, without the IDE, loads the file. Its output appears in the task window, and what you type there is its standard input, which `read` and [`read-char`](../library/10-reading-and-writing.md#read-char) read. The buffer must be saved first; otherwise an error box shows `Save the buffer first: it is the file that is run.`

## Run in GraphTask or GamePane

Run in > GraphTask and Run in > GamePane start `!GraphTask` or `!GamePane`, the applications beside `!Scheme`, with the buffer's saved file. Each runs a second engine as a plain command, which loads the file with `--load`, and sets the environment variable `ROSLIN_TARGET` to `graphtask` or `gamepane`.

The program draws with the [game pane library](../riscos/05-game-pane.md), whose calls are sent to its standard output as escape sequences. `!GamePane` draws them on its 640 by 360 canvas. `!GraphTask` turns them into VDU drawing codes and draws them in its window. Text the program writes that is not a call is shown as text.

Dropping a Scheme file, of type &ED1 or with a name ending in `.ss` or `.scm`, on `!GraphTask`'s or `!GamePane`'s icon runs it in the same way.

## The `*Scheme` command

`*Scheme` runs the engine as an ordinary command: in a task window, at a command prompt, or from an Obey file. It takes any number of these options in any order, and carries them out from left to right.

| Option | Meaning |
|---|---|
| `--eval EXPR`, `-e EXPR` | Evaluates the forms of `EXPR`. The value of the last form is printed on its own line. |
| `--load FILE`, `-l FILE` | Loads the file `FILE`, a Linux path, with [`load`](../language/11-evaluation-and-environments.md#load). |
| `--version` | Prints `Chez Scheme Version 10.4.1`. |

With no option, the engine prints `Chez Scheme Version 10.4.1 on the BOX` and reads forms from its standard input with the prompt `> `. A form may run over several lines. It is evaluated when its brackets balance, and the next prompt is two spaces. The end of the input ends the engine.

```
*Scheme --eval "(display (* 6 7))"
42
*Scheme --eval "(car 1)"
error: Exception in car: 1 is not a pair
```

Each run loads `init.ss` first, so [`load-module`](../library/20-roslin-library.md#load-module) and the modules are available. A condition is printed on standard error after `error: `, and the engine continues with the next option. The exit status is 0 when every option succeeded, 1 when any raised a condition, and 2 for an option the engine does not recognise, after the message `scheme-engine: OPTION? (--eval EXPR, --load FILE)`.

As in the IDE, `exit` does not end the engine. It ends the current option's evaluation and prints `error: exit: the engine stays; quit !Scheme to end it`.

## Run from !Code

`!Code`, ROSLIN's editor for projects, runs a Scheme program with Ctrl-F5. It starts the engine with `--load` and shows the output in its Output tab. `!Code`'s New project can make a Scheme project, whose program is `main.ss`.

## What a program can use where

| Facility | REPL | Task window, `*Scheme` | GraphTask, GamePane |
|---|---|---|---|
| Output with `display`, `printf` | The REPL | The window or terminal | Shown as text |
| Keyboard input with `read-char`, `get-line` | No input: end of file immediately | Standard input | Keys typed in `!GraphTask` |
| Files, with Linux paths | Yes | Yes | Yes |
| Windows: the [Declaritive library](../riscos/04-declaritive-windows.md) | Yes | No: `no front end` | No |
| SWIs: the [riscos library](../riscos/03-swis.md) | An error from the front end | No: `there is none` | No |
| The [game pane library](../riscos/05-game-pane.md) | No: `not in a game pane` | No | Yes |
| Stopping a running program | Escape or Stop | Escape in the task window, which interrupts the engine; the evaluation ends with `error: break` | The IDE's Stop does not reach it |

## Loading other files

A program can load other source files with [`load`](../language/11-evaluation-and-environments.md#load), which takes a Linux path, or [`include`](../language/08-libraries-and-modules.md#include), which reads a file into the place where it appears. Libraries in the R6RS form are found through [`library-directories`](../language/08-libraries-and-modules.md#library-directories), which starts with the Scheme tree's `lib` directory. The modules of the Scheme tree are loaded with [`load-module`](../library/20-roslin-library.md#load-module), which loads each one once.

```scheme
(load-module 'json)
(load "/tmp/helpers.ss")
(import (rnrs sorting))
```

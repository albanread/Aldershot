# Running programs

A Forth program on ROSLIN is a source file of type &A74. There is no separate compile step and no executable to build, because Forth compiles the file as it loads it. This chapter describes the places a program can run, and what each one provides.

```mermaid
flowchart LR
    F["Forth source file"] -->|"double-click or *Forth"| T["Task window"]
    F -->|"include or drop"| S["Forth shell"]
    F -->|"drag onto !GraphTask"| G["GraphTask screen"]
    F -->|"drag onto !GamePane"| P["Game pane"]
    F -->|"*WimpTask Forth"| W["Its own Wimp task"]
    T --> C["Forth compiles each definition as it reads it"]
    S --> C
    G --> C
    P --> C
    W --> C
```

The table gives the details of each run target:

| Run target | How to start it | Output | Input | Graphics |
|---|---|---|---|---|
| A task window | Double-click the file, or type `*Forth file` | Text in the task window | The task window's keys | No |
| The Forth shell | Drop the file on the shell, or type `include file` in it | The shell's output | The shell's entry and keys | No |
| `!GraphTask` | Drag the file onto `!GraphTask` | A RISC OS screen in a window | Keys typed in the window | VDU codes |
| `!GamePane` | Drag the file onto `!GamePane` | The game pane | Keys and the mouse on the pane | The `GamePane_` SWIs |
| Its own Wimp task | `*WimpTask Forth file` | Its own windows | Its own windows | Declaritive windows |

## In a task window

Double-clicking a Forth file in the Filer runs it in a task window named `Forth`. The command that does this is the file type's run action, set by `!Forth.!Boot`:

```text
TaskWindow "<Forth$Dir>.bin.f66 %0" -name Forth
```

The task window stays open when the program ends, so its output can be read. Close it with its close icon.

To run a file from a task window that is already open, type `*Forth` and the file's name. Add `-i` to stay at the Forth prompt afterwards, with the file's words defined:

```text
*Forth -i <Forth$Dir>.Examples.Defining
```

[The Forth command](02-the-forth-command.md) describes the command in full.

## In the Forth shell

The Forth shell keeps one Forth session open while you work. Including a file there defines its words in that session, so you can then try them by hand:

```forth
include <Forth$Dir>.Examples.Hanoi    \ needs !Forth: Examples.Hanoi is a file of the application
```

Dropping a file on the shell's window does the same. To run the program you are writing in one of the other places, choose Run in from the shell's menu. A program that waits for keys, with `key` or `accept`, reads them from the shell. See [The Forth shell](03-the-forth-shell.md).

## Under GraphTask

`!GraphTask` gives a program its own RISC OS screen, in a desktop window. It runs the program as a child, and draws everything the program writes as VDU codes: text, colours, lines and shapes. Keys typed in the window are sent to the program.

Drag a Forth file onto `!GraphTask`'s window or icon to run it there. GraphTask finds the program for type &A74, which is `!Forth.bin.f66`, and runs the file with it. The program sees the environment variable `ROSLIN_TARGET` set to `graphtask`, and its SWIs `OS_WriteC`, `OS_Plot` and the other VDU calls are then sent to GraphTask's screen. See [Graphics and the game pane](../riscos/05-graphics-and-the-game-pane.md#vdu-codes).

## In the game pane

`!GamePane` shows a picture of 640 by 360 pixels for games. Drag a Forth file onto it to run the file there. The program draws with the `GamePane_` SWIs and reads the keys and the mouse with `GamePane_Input`. See [Graphics and the game pane](../riscos/05-graphics-and-the-game-pane.md#the-game-pane).

## As a desktop program

A program that opens windows with Declaritive must run as its own Wimp task. Start it with `*WimpTask`:

```text
*WimpTask Forth <Forth$Dir>.Examples.Greeter
```

See [Desktop windows with Declaritive](../riscos/03-declaritive-windows.md).

## From an Obey file

An Obey file can run a Forth program like any other command:

```text
| Make the report, then open the directory that holds it
Forth <Obey$Dir>.MakeReport
Filer_OpenDir <Wimp$ScrapDir>
```

`*Forth` sets `Sys$ReturnCode` to 1 when the program fails, and an Obey file can test it with `If`.

## The program that runs a Forth file

GraphTask and the game pane look up the program for a file type in ROSLIN's table of runners. For type &A74 it is `!Forth/bin/f66`, found beside the application that looks it up. The environment variable `ROSLIN_RUNNER_A74`, when it is set, names another program to use instead.

Forth has no bundles, so a program is always run from its source file.

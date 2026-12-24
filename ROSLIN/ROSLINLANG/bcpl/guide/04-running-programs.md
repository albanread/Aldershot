# Running programs

A BCPL program on ROSLIN is compiled and run by one Linux program, `bin/bcpl`. Where its output goes and where its input comes from depend on how it was started. This chapter describes the ways to run a program, the run targets, bundles, and what happens when a program goes wrong.

## The stages of a run

```mermaid
flowchart LR
    src["Source file"] --> front["Read, parse and check"]
    lib["Library modules it names"] --> front
    front --> ir["LLVM intermediate code"]
    ir --> jit["MCJIT: machine code in memory"]
    jit --> start["START runs"]
    start --> status["Exit status"]
```

Every run compiles the program again. There is no separate compiled file. With the default optimisation, a small program compiles in a fraction of a second.

## Task windows

A double-click on a BCPL file runs the program in a [task window](../glossary.md#t) named `BCPL`. A task window is a desktop window that acts as a text terminal for one program.

- What the program writes with `WRITES`, `WRITEF` and the other output routines appears in the window.
- `RDCH` reads what you type in the window. The terminal collects a whole line, so `RDCH` returns nothing until you press Return. Each line ends with the character 10, `'*N'`.
- When the input ends, `RDCH` returns -1, which `libhdr` names `ENDSTREAMCH`.

You can also open a task window yourself and type `*BCPL <file>` in it.

## The output pane of the IDE

The IDE runs a program on its own pseudo-terminal and shows the output in its output pane. Input works as in a task window, and the keys you type while the program runs are sent to it. See [the IDE](03-the-ide.md#running-a-program).

## Output and input in detail

- Output is sent to the program's standard output, which is the task window or the IDE's pane. Each output call is written immediately.
- Text is written byte for byte. A byte from 128 to 255 is a Latin-1 character in RISC OS's alphabet.
- A program can send output to a file instead, with `FINDOUTPUT` and `SELECTOUTPUT`, and read a file with `FINDINPUT` and `SELECTINPUT`. See [input and streams](../library/02-input-and-streams.md).

## Run targets

A run target is the place where a program shows its output. ROSLIN has four.

| Target | Where output goes | How a BCPL program gets there |
|---|---|---|
| Command | A task window or the IDE's output pane | A double-click on the file, `*BCPL`, or F5 in the IDE |
| GraphTask | `!GraphTask`'s window, which draws VDU codes as graphics | Drag the file onto `!GraphTask`, or Run in GraphTask in the IDE |
| GamePane | `!GamePane`'s 640 x 360 picture | Drag the file onto `!GamePane`, or Run in GamePane in the IDE |
| Wimp task | The program's own desktop windows | A program that uses Declaritive, from any of the above |

When you drag a BCPL file onto `!GraphTask` or `!GamePane`, the application recognises the file type &A76 and runs `bin/bcpl` from the `!BCPL` that is beside it in the same directory. It sets the Linux environment variable `ROSLIN_TARGET` to `graphtask` or `gamepane` for the program, which tells libriscos's game pane SWIs where the program is.

- In GraphTask, text and the VDU codes that `riscos_vdu`, `riscos_plot` and the other [riscos module](../riscos/02-the-riscos-module.md) routines send are drawn as RISC OS graphics. See [graphics and sound](../riscos/06-graphics-and-sound.md).
- In the game pane, the [gamepane module](../riscos/05-gamepane.md) draws on the pane's canvas.
- A program that creates a [Declaritive](../riscos/04-declaritive.md) window becomes a Wimp task with its own windows, wherever it was started.

## Bundles

A bundle is one executable file, of type &FE6, that contains the BCPL compiler, a program's source and a copy of the library. The IDE's Build for command creates it. A bundle runs anywhere on ROSLIN without `!BCPL` being present. You can double-click it, run it in a task window, or drop it on `!GraphTask` or `!GamePane`.

When a bundle starts, these steps happen:

1. The compiler finds the bundle's trailer at the end of its own file.
2. It creates a temporary directory, `/tmp/roslin-run-XXXXXX`, and writes the program's source and the library into it. The directory is removed when the program ends.
3. It records the run target that the bundle was built for, unless `ROSLIN_TARGET` is already set. The record is internal to the program. It does not set `ROSLIN_TARGET`, and the game pane SWIs read only that variable, so a bundle built for GamePane draws only when it is dropped on `!GamePane`.
4. It compiles and runs the source as `*BCPL` would, with the bundle's own library.

Any arguments given to the bundle follow the source on the command line, so `*BCPL`'s options do not apply to them. A bundle has at most 65 arguments in all.

The bundle's targets are Command, GraphTask, GamePane and Wimp task. [The IDE](03-the-ide.md#building-a-bundle) describes how to build one.

## Faults

A fault happens when a program reads or writes memory it does not own, or runs an instruction that the processor refuses. The compiler catches the fault, so it ends the program and not the desktop.

```text
BCPL: the program stopped: it used a zero pointer (signal 11, address &8, pc &7F12345678)
```

The message gives the reason, the signal, the address that was touched and the program counter at the time. The reason is `it used a zero pointer` for an address below 4096, `it used memory it may not use` for any other bad address, and `an instruction it may not run` for an illegal instruction. Signal 11 is a bad memory access (SIGSEGV), 7 is a bus error (SIGBUS) and 4 is an illegal instruction (SIGILL). The exit status is 1. A typical cause is writing through a word that is not an address:

```bcpl
LET START() BE $(
    LET p = 8
    !p := 1          // address 8 is not the program's: a fault
$)
```

## Run-time errors

Some routines end the program with an error message when they cannot continue. The most common is `SYS`, which ends the program when the SWI it calls returns an error. The message is written on the standard output, and the command then writes `BCPL: the program stopped with an error` and ends with status 1. [Errors](../language/12-errors.md) explains how a program can check for errors itself instead.

## Stopping a program

- In the IDE, Escape ends the running program with a termination signal. The status line then shows `Stopped`.
- A program ends itself by returning from `START`, or immediately with [`STOP`](../library/06-time-and-program-control.md#stop) from anywhere.

## See also

- [The *BCPL command](02-the-bcpl-command.md)
- [The IDE](03-the-ide.md)
- [The game pane](../riscos/05-gamepane.md)
- [Declaritive windows](../riscos/04-declaritive.md)

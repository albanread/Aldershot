# The *BCPL command

`*BCPL` compiles a BCPL program and runs it. It is the command that a double-click on a BCPL file uses, and the command that the IDE runs for you. You can type it at a command line, in a task window or in an Obey file.

### *BCPL

```text
*BCPL [-c] [-t] [-d] [-O0|-O1|-O2|-O3] <file> [<arguments>]
```

`*BCPL` is an alias for `<BCPL$Dir>.bin.bcpl`. It carries out these steps in order:

1. It reads its options. Options must come before the file name, and the first word that does not start with `-` is the file.
2. It finds the file. The name may be a RISC OS name, such as `RAM::RamDisc0.$.Hello`, or a Linux path. A file with a type suffix, such as `Hello,a76`, is found from its plain name.
3. It compiles the program and every library module that the program names.
4. Unless `-c` was given, it runs the program's `START` routine.
5. It ends with an exit status that shows how the program finished.

| Option | Meaning |
|---|---|
| `-c` | Compile only. The whole compiler runs, including LLVM's code generator, so every error is found, but the program is not run. |
| `-t` | Report the compile time as `Compiled in N ms (front end M ms)` before the program runs. The front end is the part that reads and checks the source. |
| `-d` | Report where the JIT places each section of code and data and where `START` is, as `JIT code ... at &ADDRESS`, `JIT data ... at &ADDRESS` and `START &ADDRESS`. The command's syntax message does not mention this option. |
| `-O0` to `-O3` | LLVM's optimisation level. `-O0` does no optimisation and compiles fastest. The default is `-O2`. |

The words after the file name are collected but not passed to the program. A BCPL program on ROSLIN cannot read its command-line arguments.

#### Examples

```text
*BCPL Hello
*BCPL -c MyProg
*BCPL -t -O0 <BCPL$Dir>.Examples.Bench
```

The first runs `Hello`. The second only checks `MyProg` for errors. The third compiles the benchmark example without optimisation and reports how long the compile took.

#### Errors

If no file is named, the command writes its syntax on the standard error stream and stops with exit status 2.

```text
Syntax: BCPL [-c] [-t] [-O0..3] <file> [<arguments>]
```

If the file does not exist, it writes `BCPL: <file> not found` and stops with exit status 1. An option that the command does not know, such as `-x`, is taken as the file name, and so produces the same message.

## Compile errors

The compiler writes each error on its own line in this form:

```text
<file>:<line>: error: <message>
```

`<file>` is the RISC OS name of the file that contains the error, which may be a file that `GET` included. `<line>` is the line number, counting from 1. A line number of 0 means that the error belongs to the whole file rather than to one line, as when a routine is missing. For one missing name in the program's own file, the command finds the line where the name is first used and writes `<file>:<line>: error: no such name: <name>` instead, so that the IDE can go to it. When several names are missing they are reported together at line 0. The compiler shows at most 50 errors and then writes `(more errors not shown)`. After the errors, the command writes `BCPL: the program did not compile` on the standard error stream.

The IDE reads these lines. It moves the caret to the line of the first error. [Messages](../appendix/01-messages.md) lists every message.

## Exit status

When the program ends, the command ends with an exit status. A program's exit status is recorded by the command line in the system variable `Sys$ReturnCode`.

| How the program ended | Message on the standard error stream | Exit status |
|---|---|---|
| `START` returned normally | None | `START`'s result ANDed with 255 |
| The program called `STOP(n)` | None | `n` ANDed with 255 |
| The program did not compile | `BCPL: the program did not compile` | 1 |
| The program could not be started, or the compiler failed internally | `BCPL: the program could not be started` | 1 |
| A fault, such as a bad address | `BCPL: the program stopped: <reason> (signal N, address &ADDRESS, pc &PC)` | 1 |
| A run-time error, such as a failed SWI | `BCPL: the program stopped with an error` | 1 |
| `-c` and the program compiled | None | 0 |

A `START` routine written with `BE` returns 0, so a program that finishes normally ends with status 0. A `START` function written with `=` returns its value. A run-time error writes its own message on the standard output first, followed by the line in the table.

The compiler writes its errors on the standard output, where the IDE and a task window show them, whereas the command's own lines are written to the standard error stream. When the IDE's Escape stops a program, the program is ended by a signal rather than by the command, so none of these lines appears.

Inside the command, the results -1, -3, -4 and -5 stand for the failures in the table above, and -6 stands for an Escape condition, which writes `Escape`. On ROSLIN nothing raises that condition, because the IDE ends a program with a signal instead. A program that calls `STOP` with one of these values therefore produces that message and status 1 instead of its own status. Use statuses from 0 to 255.

## The library directory

The command looks for library modules in the application's `lib` directory, which is `<BCPL$Dir>.lib`. A bundle carries its own copy of the library and uses that instead. See [bundles](04-running-programs.md#bundles).

## See also

- [Running programs](04-running-programs.md)
- [Errors](../language/12-errors.md)
- [STOP](../library/06-time-and-program-control.md#stop)
- [Messages](../appendix/01-messages.md)

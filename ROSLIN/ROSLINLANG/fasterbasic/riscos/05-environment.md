# The ROSLIN environment

This chapter describes the surroundings of a running FasterBASIC program on ROSLIN: the process it runs in, the variables that affect it, its exit status, what happens on Escape and on a fault, and the temporary files it uses.

## The process

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. A FasterBASIC program runs inside one Linux process, that of `bin/fasterbasic`, which is a static 64-bit program. That process contains:

- the compiler, which has finished its work by the time the program starts;
- the program's machine code, made in memory by LLVM;
- the runtime: strings, arrays, collections, objects, the memory manager and the workers' threads;
- libriscos, which answers the program's SWIs.

The program's addresses are 64 bits wide. Registers passed to SWIs, `BLOCK` addresses and `PEEK` and `POKE` addresses all hold whole 64-bit values. A RISC OS program written for 32-bit addresses may need its address arithmetic checked.

On an Arm machine the code is AArch64, and on an Intel machine it is x86-64.

## Variables that affect a program

### System variables

| Variable | Set by | Meaning |
|---|---|---|
| `FasterBASIC$Dir` | `!Boot` | The `!FasterBASIC` application's directory. |
| `Alias$FasterBASIC` | `!Boot` | Defines the `*FasterBASIC` command. |
| `File$Type_A75` | `!Boot` | The name `FBasic` for file type &A75. |
| `Alias$@RunType_A75` | `!Boot` | What a double-click on a source file does. |
| `Alias$@EditType_A75` | `!Boot` | How a source file is opened for editing. |

### Environment variables

| Variable | Meaning |
|---|---|
| `ROSLIN_TARGET` | The [run target](../guide/03-running-programs.md#run-targets): `graphtask`, `gamepane` or `wimp`. If it is not set, or has any other value, the command target is used. `!GraphTask`, `!GamePane` and the Task window set it for the programs they run. The Task window sets `graphtask`. It takes precedence over a bundle's own target. |
| `ROSLIN_GAMEPANE` | The file of the game pane's shared picture. `!GamePane` sets it. |
| `ROSLIN_RUNNER_A75` | When set, the program that `!GraphTask` and `!GamePane` run for a FasterBASIC source, instead of `!FasterBASIC/bin/fasterbasic`. |
| `TERM` | The IDE sets it to `dumb` for the programs it runs. |

## Exit status

When a program ends, `*FasterBASIC` ends with the program's exit status, which a calling Obey file or command can read as `Sys$ReturnCode`.

| How the program ended | Exit status |
|---|---|
| It reached its end, or ran `END` | 0 |
| An unhandled run-time error, an `ASSERT` that failed, `OUT OF DATA` | 1 |
| An error from a SWI called in its plain form | 1 |
| A fault | 1 |
| It did not compile | 1 |
| The file was not found | 1 |
| No file was named | 2 |

Only the low 8 bits of a status are kept.

## Escape

In a task window, Escape interrupts the program, which ends immediately without running any more of its statements. In the IDE, Escape stops the running program. In both cases its output so far stays on the screen.

A program that must not be interrupted in the middle of its work, such as while it writes a file, should do that work quickly. A program cannot catch Escape: on ROSLIN `OS_ReadEscapeState` never reports one.

## Faults

A **fault** is a memory access the process is not allowed to make, or an illegal instruction. These are the Linux signals `SIGSEGV`, `SIGBUS` and `SIGILL`. A FasterBASIC program can cause one by a `POKE` to read-only memory, by passing a bad address to a SWI, or by indexing an array far outside its bounds at optimisation level `-O2` or `-O3`.

The fault is caught on a separate 64 KB stack. The command then prints one line and ends with exit status 1:

```
FasterBASIC: the program stopped with signal 11 at &10 (pc &FFFF8E4C2A10)
```

| Part | Meaning |
|---|---|
| `signal 11` | The signal: 11 is `SIGSEGV`, 7 is `SIGBUS` and 4 is `SIGILL`. |
| `at &10` | The address that was accessed. |
| `pc &...` | The address of the instruction that faulted. |

A fault cannot be caught by the program. To find one, run the program with `-O0`, which checks array subscripts.

## Temporary files

| File | Created by | Removed |
|---|---|---|
| `/tmp/ide-XXXXXX/Program` | The IDE, for an untitled program it runs | When the IDE quits |
| `/tmp/roslin-run-XXXXXX/` | A bundle, for its source | When the bundle's program ends |

## Memory

Memory for strings, arrays, objects and collections comes from the process's heap, managed by the runtime, which frees a value when nothing refers to it any more. [BLOCK](01-sys.md#block) memory is kept until the program ends. There is no fixed limit on a program's memory other than the machine's.

## See also

- [Running programs](../guide/03-running-programs.md)
- [SWIs and memory](01-sys.md)
- [Limits](../appendix/02-limits.md)

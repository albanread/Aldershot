# Compiling with ROSBAS

ROSBAS is a compiler for BBC BASIC programs. It turns a BASIC program into C, and ROSLIN's SDK then compiles and links that C into a native ROSLIN program, which runs without the BASIC interpreter. A compiled program behaves as the interpreter does, statement for statement, with a small number of exceptions that this chapter lists. Use it for a finished program that has to run fast, or that you want to give to others as a single file.

ROSBAS needs ROSLIN's SDK: the compiler `rosbas`, its runtime library and the C compiler. The two commands below report an error when the SDK is not installed.

## The commands

### *RosBas

```basic
*RosBas <source> [-o <program>] [-L <directory>]... [--quirk <name>]... [--quirks all]
```

`*RosBas` compiles the BASIC program `source` into the program `program`.

| Option | Meaning |
|---|---|
| `source` | The BASIC program, tokenised or text, as a RISC OS or a Linux name |
| `-o program` | The program to make. Without it, a source called `bas.<name>` or `<name>/bas` produces a program called `<name>` beside the `bas` directory. Any other source name needs `-o`. |
| `-L directory` | A directory to search for files that `LIBRARY` names. It may be given more than once. |
| `--quirk name` | Copies one of the interpreter's quirks into the program, as [quirks](#quirks) describes |
| `--quirks all` | Copies every quirk |

The command runs the compiler to make `<program>.rosbas.c`, compiles that with `clang` and links it, and then removes the C and object files.

```basic
*RosBas HostFS::home.$.Documents.bas.Sums
*Sums
```

### *RosBasRun

```basic
*RosBasRun <source> [-o <image>] [-L <directory>]... [--quirk <name>]... [--no-run]
```

`*RosBasRun` compiles the program and runs it immediately. Without `-o`, it writes the program to `<Wimp$ScrapDir>.RosBasRun`, or beside the source with `_jit` added to its name, runs it and removes it afterwards. A program named with `-o` is run and kept. `--no-run` compiles without running.

### Errors

The commands fail with a message in these cases:

- the SDK has no compiler;
- the source does not exist;
- the program would be written over its source;
- `*RosBas` is given no `-o` and a source name that does not show the program's name;
- the compiler rejects the program, as [what is not compiled](#what-is-not-compiled) describes;
- the program could not be run.

An Escape while a step runs is reported as `Escape`.

## How a compiled program runs

A compiled program is an ordinary ROSLIN program. It reads the keyboard from its standard input and writes its text to its standard output, so it suits a task window or a terminal. Its graphics statements write VDU codes, which `!GraphTask` draws when it runs the program. Its `SYS` statements are passed to ROSLIN's SWI layer, the same layer that serves every RISC OS program on ROSLIN.

The program has a heap of 64 MB and a stack of 128 MB, or less when the machine cannot provide that much. When its memory cannot be allocated at all, it ends with the message `No room for the program's memory`. A routine called when the stack is within 256 KB of its end raises error 37, `No room for function/procedure call`, as the interpreter does when its stack is full.

At the end of its standard input, a wait for a key returns Escape, so `GET` and `INPUT` raise error 17, `Escape`.

`END` and `QUIT` end the program. `QUIT n` makes `n` the program's exit status, taken modulo 256. An error that the program does not handle prints its message, followed by ` at line N` when the line is known, and ends the program with exit status 1.

## What is not compiled

The compiler refuses a program, and reports why, when the program needs something that only the interpreter provides:

| What | Why it is refused |
|---|---|
| `CHAIN` | A compiled program cannot load and run another BASIC program |
| `OVERLAY` | It loads routines from files while the program runs |
| `LIBRARY` with a name that is not a string constant | The compiler reads each library when it compiles the program |
| A line number used in a library | Libraries are compiled into the program, which has its own line numbers |
| `TRACE`, other than `TRACE OFF` | Tracing is not provided |
| An assignment to `PAGE` | The program is not held in BASIC's memory |
| `GOTO`, `GOSUB` or `ON` with a computed line number | The compiler must know every destination |
| A loop or structure that is entered by more than one path | The compiler must know which loops are open at each statement |
| A tokenised line longer than 251 bytes, or a text file whose last line has no line end | The interpreter itself cannot load such a program reliably |

The program commands, such as `LIST`, `SAVE` and `RENUMBER`, raise `Syntax error` when they run in a program, in the interpreter and in a compiled program alike. The compiler warns about them.

`CALL` and `USR` raise the error `CALL and USR are not available on this target` in a ROSLIN program.

## Quirks

RISC OS's BBC BASIC has a few behaviours that the compiler does not copy unless it is asked to, because they give wrong answers or can make a program hang. Each has a name. A compiled program behaves correctly by default, and behaves as the interpreter does when the quirk is turned on with `--quirk name`, with `--quirks all`, or with a statement `REM {QUIRKS name, ...}` in the program.

| Name | What the interpreter does |
|---|---|
| `int-add-wrap` | Integer `+` and `-` wrap round at 32 bits instead of giving a real result |
| `int-array-mul-wrap` | Whole-array `*` and the matrix product on integer arrays wrap round at 32 bits |
| `vfp-tan` | `TAN` is wrong near odd multiples of π/2 |
| `vfp-pow` | A negative number raised to some very large even powers has the wrong sign |
| `inf-leak` | `^` can give an infinity instead of the error `Number too big` |
| `cond-truncate` | A real condition is truncated to an integer, so `IF 0.5` is false |
| `for-byte-word` | `NEXT` on a `?` control variable writes four bytes instead of one |
| `error-keeps-locals` | An error caught outside a routine leaves its `LOCAL` variables unrestored |
| `array-late-fp-error` | A real whole-array operation reports a floating-point error only at the end |
| `dollar-no-cr` | Reading `$a` with no carriage return in 256 bytes gives an empty string |
| `five-byte-zero` | `INPUT#` reads BASIC V's five-byte zero as a tiny non-zero number |
| `sys-string-255` | A string of 255 bytes or more returned by `SYS` comes back empty |
| `stale-local-handler` | An `ON ERROR LOCAL` handler can outlive its routine |
| `restore-data-pop` | A failing `RESTORE DATA` damages BASIC's stack |
| `instr-start-wrap` | `INSTR` with a start position of 256 or more searches from the start |
| `substr-assign-range` | `LEFT$`, `MID$` and `RIGHT$` assignment with a length of 0 still changes the string |

[Differences](../appendix/04-differences.md) gathers the places where `!BASIC`, the interpreter and a compiled program differ.

## See also

- [Windows in BASIC](07-windows-in-basic.md), for a desktop program with no `SYS` in it.
- [Running programs](03-running-programs.md), for running a program in the interpreter without a window.
- [Libraries](../language/08-libraries.md), for `LIBRARY`, which the compiler reads at compile time.
- [The inline assembler](../language/11-inline-assembler.md), for assembly language in BASIC programs.

# The Modula2 command

The `*Modula2` command compiles a program module and every module it imports, and then runs the program. It is the alias that `!Modula2`'s `!Boot` sets for `<Modula2$Dir>.bin.modula2`. You can type it at the command line, in a task window, or in an Obey file, and the IDE, `!Code` and the run action of type &A7B all use it.

### Modula2

```
*Modula2 [-c] [-t] [-d] [-O0 | -O1 | -O2 | -O3] <file> [<arguments>]
```

The command compiles `<file>` and the modules it imports, then runs the program with `<arguments>` as its command-line arguments.

| Option | Meaning |
|---|---|
| `-c` | Compile only. The program is compiled to machine code, so every error that the code generator finds is reported, but it is not run. |
| `-t` | Report the compile time on the program's output, as `Compiled in N ms (front end M ms)`. |
| `-d` | Write the JIT's sections and entry points as the program is compiled. This is for finding faults in the compiler. |
| `-O0` to `-O3` | LLVM's optimisation level. The default is `-O2`. |

The command also takes [`-build` and `-app`](10-applications-and-the-wimp-library.md#building-a-program), which build a program instead of running it.

Options come before the file name. The first argument that does not start with `-`, or that is not one of these options, is taken as the file. Everything after the file belongs to the program.

`<file>` may be a RISC OS name, such as `Hello`, `$.Programs.Hello` or `<Modula2$Dir>.Examples.Hello`, or a Linux path such as `/home/me/Programs/Hello,a7b`. A RISC OS name may omit the file type, so `Hello` finds `Hello,a7b`. [Source files and the search path](03-source-files.md) describes how the file and its imports are found.

#### Example

```
*Modula2 -t <Modula2$Dir>.Examples.Bench
*Modula2 -c MyProg
*Modula2 Copy InFile OutFile
```

The third line runs the program `Copy` with two arguments, which the program reads through [`ProgramArgs`](../library/05-channels-and-files.md#programargs).

#### Errors

| Message | Exit status | Cause |
|---|---|---|
| `Syntax: Modula2 [-c] [-t] [-O0..3] <file> [<arguments>]` | 2 | No file was given. |
| `Modula-2: <file> not found` | 1 | The file does not exist. |
| `Modula-2: the program did not compile` | 1 | The compiler found errors. They are printed before this line. |
| `Modula-2: the program could not be started` | 1 | The compiled program could not be started, or the compiler stopped with an internal error. |
| `Modula-2: the program stopped with signal N at &ADDR (pc &PC)` | 1 | The program caused a memory fault or executed an illegal instruction. |
| `Modula-2: the program stopped with an error` | 1 | An exception was raised and not handled. The exception is reported before this line. |
| `Escape` | 1 | The program called `HALT(-6)`. The command does not handle Escape itself on ROSLIN, so it prints this message only for that exit value. |

An internal failure of the compiler prints `Modula-2: internal error: <text>` before `Modula-2: the program could not be started`.

The command's own messages are written to the standard error stream. The compiler's error lines and the description of an unhandled exception are written to the program's output.

## What the command does

A run proceeds through these steps.

1. The command sets up a handler for memory faults (`SIGSEGV`, `SIGBUS` and `SIGILL`) on an alternative stack of 64 KB, so that a fault in the program is reported instead of ending the process silently.
2. If the program is a [bundle](06-run-targets-and-bundles.md#bundles), it unpacks the source and library carried in itself, and runs that source with the bundle's arguments.
3. It reads the options and finds the file. If the file does not exist, the command ends with `Modula-2: <file> not found`.
4. It sets the standard library to the bundle's library, or to `lib` in the application directory.
5. It compiles the program module and every module it imports, in the order of their imports. Definition modules are checked before the modules that import them.
6. If there are errors, it prints up to 50 of them and stops.
7. It runs the module bodies, the imported modules first and the program module last.
8. When the program ends, the module finalisers run in the reverse order, and the command ends with the program's exit status.

The diagram shows the same steps as a flow.

```mermaid
flowchart TD
    A["*Modula2 file"] --> B{"Is the program a bundle?"}
    B -- yes --> C["Unpack the source and library"]
    B -- no --> D["Read the options and find the file"]
    C --> E["Compile every module in memory"]
    D --> E
    E --> F{"Any errors?"}
    F -- yes --> G["Print the errors and stop"]
    F -- no --> H["Run the imported module bodies"]
    H --> I["Run the program module body"]
    I --> J["Run the finalisers in reverse order"]
    J --> K["End with the exit status"]
```

## Compile errors

Each compile error is one line in this form:

```
<file>:<line>:<column>: error: <message>
```

`<file>` is the RISC OS name of the module's file, and the line and column are the place of the error. An error that has no column leaves it out. When a compilation has errors, its warnings are printed among them in the same form, with `warning` in place of `error`. If there are more than 50 errors, the compiler prints the first 50 and then `(more errors not shown)`.

A syntax error, or a module that is not found, stops the compiler before it can check the program, and is the only error printed:

```
Prog:7:3: error: expected statement, found THEN
Prog:2:8: error: module Queue not found: it is looked for beside the program as Queue/def and Queue/mod (or def.Queue and mod.Queue), then in the library
```

The IDE and `!Code` both read these lines. They move the caret to the line that the error names. [Messages](../appendix/01-messages.md) lists the messages of the compiler.

## Exit status

| How the program ends | Exit status |
|---|---|
| The program module's body finishes | 0 |
| `HALT` | 1 |
| `HALT(n)` | `n` AND 255, except that -1, -3, -4, -5 and -6 are read as the command's own results (see [Ending a program](05-running-programs.md#ending-a-program)) |
| An unhandled exception | 1, after `Modula-2: the program stopped with an error` |
| A fault | 1, after the signal message |
| The program did not compile | 1 |

An Obey file or a Makefile can test the status through the system variable `Sys$ReturnCode`, as for any command.

## Unhandled exceptions

An exception that no `EXCEPT` part handles ends the program. The run-time system prints a line that names the module and the exception, and then the command prints its own message:

```
unhandled exception in Exceptions: source 2 number 9: nine
Modula-2: the program stopped with an error
```

The `FINALLY` parts of the modules that were initialised still run, in reverse order, before the program ends. [Exceptions and termination](../language/09-exceptions.md) describes exceptions.

## Faults

A memory fault, such as a write through a pointer that does not point to memory, is caught and reported:

```
Modula-2: the program stopped with signal 11 at &0 (pc &7F3A2C10)
```

Signal 11 is `SIGSEGV`, 7 is `SIGBUS` and 4 is `SIGILL`. The first address is the address that the program tried to reach, and the second is the address of the instruction. A fault ends only the program, never the desktop.

The compiler checks array indexes, `CASE` selectors, division by zero and the dereferencing of `NIL`, and raises an exception for each instead of allowing a fault to occur. [Exceptions and termination](../language/09-exceptions.md#language-exceptions) lists these checks.

## See also

- [Source files and the search path](03-source-files.md)
- [Running programs](05-running-programs.md)
- [Messages](../appendix/01-messages.md)

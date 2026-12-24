# Running programs

A Modula-2 program on ROSLIN is an ordinary Linux process, `bin/modula2`, which compiles the program and then runs it. This chapter describes where its output goes, where its input comes from, how it receives its arguments, and how it ends.

## Ways to run a program

| Way | Where the program runs |
|---|---|
| Double-click a file of type &A7B | A [task window](../glossary.md#t) called `Modula2` |
| F5 in the IDE | The IDE's output pane, or GraphTask or the game pane |
| `*Modula2 <file>` in a task window | That task window |
| `*Modula2 <file>` from an Obey file or the command line | The task window or terminal of the caller |
| Ctrl-F5 in `!Code` | `!Code`'s task window |
| Drop the file on `!GraphTask` or `!GamePane` | That application's window |
| A bundle | Wherever the bundle is run |

A task window is a desktop window that contains a text-only command session. Programs in it read the keys typed into the window and write text to it. On ROSLIN the window is a pseudo-terminal, and the program's standard input and output are connected to it.

## Output

Output from `STextIO`, `SWholeIO`, `InOut` and the other text modules is written to the program's standard output, and is flushed after each write. A line mark, written by `WriteLn`, is a linefeed character.

A `CHAR` in this implementation is a 16-bit code unit, but RISC OS text is made of bytes. Each character is written as one byte in the Latin-1 character set. A character above 255 is written as `?`. [Character set](../appendix/05-character-set.md) gives the details.

## Input

Input comes from standard input a line at a time. A read procedure such as `STextIO.ReadString` or `SWholeIO.ReadInt` requests a line when it has none, and then takes characters from that line. A read never passes the end of a line, and `STextIO.SkipLine` moves on to the next one. The read result, returned by `SIOResult.ReadResult()`, shows whether the read succeeded, met the end of the line, or met the end of input.

```modula2
MODULE Ask;
FROM STextIO IMPORT WriteString, WriteLn, ReadString, SkipLine;
VAR name: ARRAY [0..79] OF CHAR;
BEGIN
  WriteString("What is your name? ");
  ReadString(name); SkipLine;
  WriteString("Hello, "); WriteString(name); WriteLn
END Ask.
```

The prompt appears before the program waits, because output is flushed immediately.

To read one key without waiting for Return, call the RISC OS `OS_Byte` 129 SWI through the [`SWI`](../riscos/01-swis.md) module. The example `Guess` does this, and [System recipes](../riscos/06-system-recipes.md#reading-a-key) shows how.

## Command-line arguments

Everything after the file name on the `*Modula2` command line is passed to the program. The ISO module `ProgramArgs` reads the arguments as an input channel. `ProgramArgs.ArgChan()` is a channel that contains the current argument, `ProgramArgs.IsArgPresent()` reports whether there is one, and `ProgramArgs.NextArg()` moves to the next.

```modula2
MODULE Args;
IMPORT ProgramArgs, TextIO;
FROM STextIO IMPORT WriteString, WriteLn;
VAR a: ARRAY [0..255] OF CHAR; n: CARDINAL;
BEGIN
  n := 0;
  WHILE ProgramArgs.IsArgPresent() DO
    TextIO.ReadToken(ProgramArgs.ArgChan(), a);
    INC(n); WriteString(a); WriteLn;
    ProgramArgs.NextArg()
  END;
  IF n = 0 THEN WriteString("no arguments"); WriteLn END
END Args.
```

`*Modula2 Args one two` prints `one` and `two` on two lines. At most 62 arguments reach the program.

## Memory

`NEW`, `DISPOSE` and `Storage.ALLOCATE` take memory from the C library's heap of the `bin/modula2` process. There is no separate limit beyond the memory of the machine. Memory is not collected automatically, so a program frees what it allocates with `DISPOSE` or `Storage.DEALLOCATE`. When the program ends, the process ends and all its memory is freed.

Any address in the program may be passed to a RISC OS SWI, because the SWI registers hold 64 bits. [SWIs](../riscos/01-swis.md#addresses-and-strings) explains how to pass addresses.

## Ending a program

A program ends when one of these things happens:

- The body of the program module reaches its `END`. The exit status is 0.
- The program calls `HALT` or `HALT(n)`. The exit status is 1 or `n` AND 255.
- An exception is raised and no `EXCEPT` part handles it. The run-time system reports the exception and the exit status is 1.
- The program causes a fault. The command reports the signal and the address, and the exit status is 1.

In each case except a fault, the module finalisers run. These are the `FINALLY` parts of the module bodies, which run in the reverse order of initialisation. Files that the program left open are closed.

Avoid `HALT` with the values -1, -3, -4, -5 and -6. The command reads those values as its own results and prints the matching message, such as `Modula-2: the program did not compile`, and the exit status is then 1. `HALT(-2)` produces the exit status 254, as `n` AND 255 implies.

## Stopping a program

- In the IDE, press Escape or choose Run, Stop. The IDE sends the program the signal `SIGTERM`.
- In a task window, close the window or use its menu to kill the task.
- A program in GraphTask or the game pane stops when you close that application's window.

A program stopped this way does not run its finalisers.

## Faults

A memory fault, an illegal instruction or a bus error is caught by the command and reported:

```
Modula-2: the program stopped with signal 11 at &10 (pc &7F12345678)
```

The fault ends the program only. The compiler adds checks that catch the common causes of faults first. An array index out of range, a `CASE` selector with no matching label, a division by zero and the use of a `NIL` pointer each raise an exception instead. [Exceptions and termination](../language/09-exceptions.md#language-exceptions) lists them.

## Time to compile

The compiler compiles the whole program, with its library modules, each time it runs. A small program with a few library modules takes a fraction of a second. The option `-t` prints the time:

```
*Modula2 -t Hello
Compiled in 210 ms (front end 35 ms)
```

The lower optimisation levels, `-O0` and `-O1`, compile faster and run slower.

## See also

- [The Modula2 command](02-the-modula2-command.md)
- [Run targets and bundles](06-run-targets-and-bundles.md)
- [Text input and output](../library/03-text-io.md)

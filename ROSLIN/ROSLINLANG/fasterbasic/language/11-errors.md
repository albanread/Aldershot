# Errors and error handling

Errors in a FasterBASIC program are of two kinds. **Compile-time errors** are found before the program runs, and stop it from running. **Run-time errors** occur while it runs. This chapter describes how both are reported, and the statements that raise and handle run-time errors: `THROW`, `ASSERT`, `TRY ... CATCH`, `ERR` and `ERL`.

## Compile-time errors

The compiler reports each error on a separate line:

```
Error at line 3, column 9 (parse): Expected THEN after IF condition
FasterBASIC: the program did not compile
```

| Part | Meaning |
|---|---|
| `line`, `column` | Where the compiler found the error. Lines and columns count from 1. |
| `(lex)` | The text could not be split into symbols: a bad number, an unclosed string, an unknown character. |
| `(parse)` | A statement is not written as the language expects. |
| `(semantic)` | The statements are well formed but do not fit together: an undefined label, an unmatched block, a missing `SHARED`. |
| `(codegen)` | The machine code could not be generated. |

A program that calls a routine the runtime does not have fails with a line of a different form, naming the routine:

```
Error: the box's runtime has no basic_open
```

This is how this build reports a statement or function that it recognises but cannot run. [What this build provides](../appendix/03-roslin-build.md) lists them.

Warnings have the form `Warning at line L, column C: message`, and do not stop the program.

[Messages and error numbers](../appendix/01-messages.md) lists the messages.

## Run-time errors

A run-time error has an **error number**. When nothing handles it, the program stops with exit status 1 and a message:

```
Unhandled exception at line 0: Subscript out of range (error code 9)
```

The line in these messages is always 0 in this build, because the compiled code does not record the line it is running.

| Number | Message |
|---|---|
| 3 | RETURN without GOSUB |
| 5 | Illegal function call |
| 6 | Overflow |
| 7 | Too many GOSUBs without a RETURN |
| 9 | Subscript out of range |
| 11 | Division by zero |
| 13 | Type mismatch |
| 52 | Bad file number |
| 53 | File not found |
| 61 | Disk full |
| 62 | Input past end |
| 71 | Disk not ready |
| 97 | Assertion failed |

Any other number is reported as `Unknown error`. A program may raise any number with `THROW`.

Some run-time errors stop the program directly, without a number:

```
Runtime error: OUT OF DATA
```

An error from a SWI called with `SYS` is reported separately, as described in [SWI errors](../riscos/01-sys.md#swi-errors).

The diagram shows what happens to a run-time error in this build.

```mermaid
flowchart TD
    err["A run-time error is raised"] --> kind{"Where does it come from?"}
    kind -->|"THROW, ASSERT or the runtime"| msg["The error message is printed"]
    kind -->|"a SWI in its plain form"| swi["The SWI's message and number are printed"]
    kind -->|"a SWI in its X form"| flag["The V flag is set and the program continues"]
    msg --> stop["The program stops with exit status 1"]
    swi --> stop
```

## Raising and catching errors

A program raises its own errors with `THROW` or `ASSERT`. `TRY` catches errors, and `ERR` and `ERL` describe the most recent one.

### THROW

```
THROW [number]
```

`THROW` raises a run-time error with the given number, or 0. When the program has no handler, it stops with the message for that number.

```fasterbasic
IF count < 0 THEN THROW 13
```

See also: [ERR](#err).

### ASSERT

```
ASSERT condition [, message]
```

`ASSERT` checks that a condition is true. When it is false, it raises error 97. If the error is not handled, the program stops with:

```
Assertion failed at line 0: message
```

or, without a message, `Unhandled exception at line 0: Assertion failed (error code 97)`.

```fasterbasic
ASSERT n >= 0, "n must not be negative"
```

See also: [THROW](#throw), [ERR](#err).

### TRY

```
TRY
    statements
CATCH [number, ...]
    statements
[CATCH ...]
[FINALLY
    statements]
END TRY
```

`TRY` runs its statements. If a run-time error is raised in them, or in a procedure they call, the program continues at the `CATCH` clause. `ERR()` then returns the error's number. `FINALLY` statements run after the `TRY` part or the `CATCH` part, whichever ran. `TRY` blocks may be nested, and an error is passed to the innermost.

This compiler reads the numbers after `CATCH` but does not keep them, so the first `CATCH` clause receives every error, and later `CATCH` clauses never run. Test `ERR()` inside the clause to tell errors apart.

**This build cannot run `TRY`.** A program that contains `TRY` fails to compile with the error `Error: the box's runtime has no _setjmp`. Avoid errors where you can, by testing values before using them and by calling SWIs in their X form, whose errors are returned in the flags instead of being raised (see [SWI errors](../riscos/01-sys.md#swi-errors)).

```fasterbasic
' The form TRY takes in other builds of FasterBASIC:
TRY
    THROW 42
CATCH
    PRINT "caught error "; ERR()
END TRY
```

See also: [THROW](#throw), [ERR](#err), [SWI errors](../riscos/01-sys.md#swi-errors).

### ERR

```
ERR()
ERR
```

`ERR` returns the number of the most recent run-time error, or 0 if there has been none. The brackets are optional.

```fasterbasic
PRINT "Last error number: "; ERR()     ' 0 when there has been none
```

See also: [ERL](#erl), [THROW](#throw), [messages and error numbers](../appendix/01-messages.md).

### ERL

```
ERL()
ERL
```

`ERL` returns the line of the most recent run-time error. In this build it is always 0.

```fasterbasic
PRINT "Line of the last error: "; ERL   ' always 0 in this build
```

See also: [ERR](#err).

## Faults

A memory fault or an illegal instruction is not a run-time error and cannot be handled. The program stops immediately. See [faults](../riscos/05-environment.md#faults).

## See also

- [Messages and error numbers](../appendix/01-messages.md)
- [SWIs and memory](../riscos/01-sys.md)
- [What this build provides](../appendix/03-roslin-build.md)

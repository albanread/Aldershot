# Errors

When something goes wrong, such as a division by zero, a missing file or Escape, BBC BASIC raises an error. An error has a number and a message. Unless the program handles it, an error stops the program and BASIC reports it. This chapter describes how a program catches its own errors, how it raises errors, how it reads the details of the last error, and how `TRACE` helps you follow a program while you test it. [Error messages](../appendix/01-error-messages.md) lists every error BASIC raises.

## What happens when an error is raised

```mermaid
flowchart TD
    Err["An error is raised"]
    Zero{"Number 0, or ERROR EXT?"}
    Local{"An ON ERROR LOCAL handler in force?"}
    Global{"An ON ERROR handler in force?"}
    RunL["Run the local handler, inside its routine"]
    RunG["Run the handler, with all loops and calls closed"]
    Stop["The program ends and the error is reported"]
    Err --> Zero
    Zero -- "yes" --> Stop
    Zero -- "no" --> Local
    Local -- "yes" --> RunL
    Local -- "no" --> Global
    Global -- "yes" --> RunG
    Global -- "no" --> Stop
```

1. BASIC sets `ERR` to the error's number, `ERL` to the number of the line where it happened, and `REPORT$` to its message.
2. If a handler is in force, BASIC runs it. A handler set with `ON ERROR` runs as if it were in the main program, with every loop, subroutine and routine call closed. A handler set with `ON ERROR LOCAL` runs inside the routine or loop where it was set.
3. If no handler is in force, the program ends.

Variables keep their values after an error, files stay open, and the screen is not cleared.

### When no handler catches an error

At the `>` prompt, and in a program run with `RUN`, BASIC prints the message followed by ` at line ` and the line number, and returns to the prompt:

```basic
Division by zero at line 120
```

In a program run with `-quit`, which is how `!BASIC` runs every program it opens, the error ends BASIC and is passed to whatever started it. In a `!BASIC` window the message appears on the screen. In alone mode it appears as `Error: Division by zero (Error number &12)`.

### Errors that cannot be caught

An error with number 0 always ends the program, whatever handler is in force. These errors have number 0:

- `Stopped`, raised by `STOP`;
- an error raised with `ERROR 0, message`;
- `Error control status not found on stack for RESTORE ERROR`;
- `No room`, when BASIC runs out of memory;
- the other errors numbered 0 in [error messages](../appendix/01-error-messages.md).

`ERROR EXT` also ends the program without running any handler.

### Escape

Pressing Escape sets RISC OS's Escape condition. BASIC notices it between statements and raises error 17, `Escape`. A handler can catch it like any other error, so a program can tidy up when the user presses Escape. A program that catches Escape and carries on cannot then be stopped with Escape, so give it another way out.

## Handlers

### ON ERROR

```basic
ON ERROR statements
ON ERROR OFF
```

`ON ERROR` sets the program's error handler, which is the statements after `ON ERROR`, to the end of the line. When the statement itself runs, it only records the handler, and the program continues with the next line. When an error happens later, BASIC closes every open loop, subroutine and routine call and runs the handler's statements. The program then continues with the line after the handler's line, unless the handler sends it elsewhere.

`ON ERROR OFF` removes the handler, so that errors stop the program again.

```basic
10 ON ERROR PROCerror : END
20 PROCmain
30 END
100 DEF PROCerror
110 PRINT "Error "; ERR; ": "; REPORT$; " at line "; ERL
120 ENDPROC
```

A handler stays in force while it runs, so an error inside the handler runs the handler again. A handler that always fails in the same way never ends. Keep handlers short, and end them with `END` or a jump to a known point.

Only one handler is in force at a time. Each `ON ERROR`, `ON ERROR LOCAL` and `ON ERROR OFF` replaces it.

See also: [ON ERROR LOCAL](#on-error-local), [ERR](#err), [REPORT](#report).

### ON ERROR LOCAL

```basic
ON ERROR LOCAL statements
```

`ON ERROR LOCAL` sets a handler that runs inside the routine, loop or subroutine where it was set, instead of in the main program. When an error happens, BASIC closes only the structures opened since the handler was set, then runs the handler. In the handler, `ENDPROC` or `=` ends the routine normally, and `NEXT` continues the loop.

The handler also catches errors in routines that its routine calls.

```basic
PRINT FNsafe_divide(10, 4), FNsafe_divide(1, 0)
END

DEF FNsafe_divide(a, b)
ON ERROR LOCAL = 0
= a / b
```

This prints `2.5` and `0`.

A local handler is meant to last only as long as its routine. Put `LOCAL ERROR` before `ON ERROR LOCAL`, as the next section shows, so that the handler that was in force before is restored when the routine ends.

See also: [LOCAL ERROR](#local-error), [ON ERROR](#on-error).

### LOCAL ERROR

```basic
LOCAL ERROR
```

`LOCAL ERROR` saves the handler that is in force, so that it can be restored. The saved handler is restored when the routine that ran `LOCAL ERROR` ends, or when `RESTORE ERROR` runs.

```basic
DEF PROCload(name$)
LOCAL ERROR
ON ERROR LOCAL PRINT "Could not load "; name$ : ENDPROC
f% = OPENIN(name$)
REM ... read the file ...
CLOSE#f%
ENDPROC
```

`LOCAL ERROR` may be used in the main program and in loops as well as in routines. In a routine, any `LOCAL` statement must come before it.

See also: [RESTORE ERROR](#restore-error), [ON ERROR LOCAL](#on-error-local).

### RESTORE ERROR

```basic
RESTORE ERROR
```

`RESTORE ERROR` restores the handler that the last `LOCAL ERROR` saved. The `LOCAL ERROR` must be the most recent entry on BASIC's stack, which means that no loop or call opened after it may still be open.

Errors: 0, `Error control status not found on stack for RESTORE ERROR`, when there is no such entry. This error cannot be caught.

See also: [LOCAL ERROR](#local-error).

## Raising an error

### ERROR

```basic
ERROR number, message
ERROR EXT number, message
```

`ERROR` raises an error with the given number and message, as if BASIC had found it. Handlers catch it in the same way, and `ERR` and `REPORT$` return its number and message.

| Parameter | Meaning |
|---|---|
| `number` | Any 32-bit integer |
| `message` | A string of up to 255 bytes. A zero byte ends it. |

`ERROR 0, message` raises an error that no handler can catch.

`ERROR EXT` ends the program immediately and passes the error to whatever started BASIC, without running any handler. Use it in a program run with `-quit` to report a failure to its caller.

```basic
IF f% = 0 THEN ERROR 214, "File " + name$ + " not found"
```

Choose numbers that do not clash with BASIC's own, which run from 0 to 55, and with those of the operating system. Numbers above 255 are free for programs.

Errors: 5, `Missing ,`, when the comma is missing.

See also: [ON ERROR](#on-error).

## Reading the last error

### ERR

```basic
ERR
```

`ERR` returns the number of the last error, or 0 if there has been none. An error from the operating system keeps all 32 bits of its number, so `ERR` can be large or negative.

```basic
ON ERROR IF ERR = 17 THEN PRINT "Escape pressed" : END ELSE REPORT : END
```

See also: [ERL](#erl), [REPORT$](#report).

### ERL

```basic
ERL
```

`ERL` returns the line number of the statement that raised the last error, or 0 if there has been none. For an error inside a function called from `EVAL`, or inside a `DATA` item that `READ` evaluates, it is the line of the statement that was running. For an error in a library, it is the line number within the library.

In a program without line numbers, the lines are numbered from 10 as BASIC loaded them, so `ERL` still identifies the line. Line 10 is the first line of the file, 11 the second, and so on.

See also: [ERR](#err).

### REPORT

```basic
REPORT
REPORT$
```

The statement `REPORT` prints a newline and then the message of the last error. The function `REPORT$` returns the message as a string, with no newline. Before the first error, the message is BASIC's banner, `ARM BBC BASIC VI (VFP) (C) Acorn 1989`, followed by a linefeed and a carriage return.

The `$` must follow `REPORT` with no space.

```basic
ON ERROR PRINT "Problem: "; REPORT$; " ("; ERR; ")" : END
```

When the error happened in a library whose first line is `REM > name`, the message ends with ` in "name"`.

See also: [ERR](#err), [ERL](#erl).

## Tracing

### TRACE

```basic
TRACE ON
TRACE line
TRACE PROC
TRACE ENDPROC
TRACE STEP ON
TRACE STEP line
TRACE STEP PROC
TRACE OFF
TRACE TO filename
TRACE CLOSE
```

`TRACE` makes BASIC print the path the program takes while you test it. The trace appears on the screen, or in a file after `TRACE TO`.

| Form | What it does |
|---|---|
| `TRACE ON` | Prints the number of each line as the program reaches it, in brackets: `[120]` |
| `TRACE line` | Prints only line numbers below `line` |
| `TRACE PROC` | Prints the name of each procedure and function as it is called: `[PROCdraw]`. `TRACE FN` is the same. |
| `TRACE ENDPROC` | Prints `[ENDPROC]` or `[ENDFN]` each time a routine ends |
| `TRACE STEP ...` | As the form without `STEP`, but waits for a key after each item |
| `TRACE OFF` | Stops line, routine and step tracing |
| `TRACE TO filename` | Sends the trace to the named file instead of the screen |
| `TRACE CLOSE` | Closes the trace file and sends the trace to the screen again |

Line tracing and routine tracing can be on together: `TRACE PROC : TRACE ON`.

As a function, `TRACE` returns the channel of the trace file, or 0 when there is none. A program can write its own lines into the trace file:

```basic
TRACE TO "HostFS::home.$.Documents.trace"
TRACE ON
PROCmain
TRACE OFF
IF TRACE THEN BPUT#TRACE, "The count is " + STR$ count%
TRACE CLOSE
```

If writing to the trace file fails, BASIC closes it and forgets it. BASIC closes the trace file when it ends.

See also: [LVAR](../library/01-program-commands.md#lvar), [STOP](06-control-flow.md#stop).

## See also

- [Error messages](../appendix/01-error-messages.md), for every error with its number.
- [Procedures and functions](07-procedures-and-functions.md#how-a-routine-ends-after-an-error), for what an error does to a routine's local variables.
- [Running programs](../guide/03-running-programs.md#errors-in-alone-mode), for errors in programs run without a window.

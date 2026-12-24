# Time and program control

These routines end the program, measure time and wait. For the clock that RISC OS keeps, in centiseconds, see [`riscos_time`](../riscos/02-the-riscos-module.md#riscos_time).

## Ending the program

### STOP

```bcpl
STOP(code)
```

`STOP` ends the program immediately, from any procedure, with exit status `code` ANDed with 255. Open files are closed and what was written to them is saved. `STOP` does not return.

| Parameter | Meaning |
|---|---|
| `code` | The exit status, from 0 to 255. 0 means success. |

Avoid the codes -1 to -6, which the `*BCPL` command reads as its own results and reports with its own messages. See [exit status](../guide/02-the-bcpl-command.md#exit-status).

```bcpl
LET check(n) BE IF n < 0 DO $(
    WRITES("negative input*N")
    STOP(3)
$)

LET START() BE $(
    check(5)
    check(-1)
    WRITES("not reached*N")
$)
```

See also: [FINISH](#finish), [START](../language/06-procedures-and-programs.md#start).

### FINISH

```bcpl
FINISH
```

In a program, `FINISH` is a keyword and a statement. It returns from the current procedure, so in `START` it ends the program with status 0, and elsewhere it returns to the caller. See [FINISH](../language/05-statements.md#finish). To end the program from inside another procedure, use `STOP(0)`.

The run-time system also has a routine called `FINISH`. Because the capital word is the keyword, a program reaches the routine only through its lower-case name. `finish()` ends the whole program immediately with exit status 0, as `STOP(0)` does.

## Measuring time

### TIMER_START

```bcpl
t := TIMER_START()
```

`TIMER_START` returns the current time, in nanoseconds, counted from the first call of any timer routine in the run. Keep the result to measure from.

### TIMER_END

```bcpl
ns := TIMER_END(t)
```

`TIMER_END` returns the number of nanoseconds since `t`, a value from `TIMER_START`.

### TIMER_DISPLAY

```bcpl
TIMER_DISPLAY(ns)
```

`TIMER_DISPLAY` writes a number of nanoseconds as seconds with three decimal places, followed by `s` and a new line, such as `0.125s`.

```bcpl
LET fib(n) = n < 2 -> n, fib(n - 1) + fib(n - 2)

LET START() BE $(
    LET t = TIMER_START()
    LET r = fib(30)
    WRITEF("fib(30) = %d in ", r)
    TIMER_DISPLAY(TIMER_END(t))
$)
```

The timers use the system's monotonic clock, which does not jump when the time of day is changed.

## Waiting

### SLEEP

```bcpl
SLEEP(ms)
```

`SLEEP` waits for at least `ms` milliseconds, then returns. A value of 0 or less returns immediately. While it waits, the program does nothing else. A desktop window that the program owns is not redrawn, so in a Declaritive program wait with `declaritive_poll` instead.

```bcpl
FOR i = 3 TO 1 BY -1 DO $( WRITEF("%d...*N", i); SLEEP(1000) $)
WRITES("Go!*N")
```

## Debugging

### BRK

`BRK` is a statement that writes a report on the standard error stream. See [BRK](../language/05-statements.md#brk).

## See also

- [Running programs](../guide/04-running-programs.md)
- [The riscos module](../riscos/02-the-riscos-module.md)

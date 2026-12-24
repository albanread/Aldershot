# Control flow

A program runs its statements in order, line by line, unless a statement sends it elsewhere. This chapter describes the statements that choose, repeat and jump: `IF`, `CASE`, `FOR`, `REPEAT`, `WHILE`, `GOTO`, `GOSUB`, `ON`, `END` and `STOP`. Procedures and functions are described in [procedures and functions](07-procedures-and-functions.md).

## How BASIC keeps track of structures

BASIC keeps a stack of the loops, subroutines and routine calls that are open. `FOR`, `REPEAT`, `WHILE`, `GOSUB` and every call of a procedure or function add an entry to it, and `NEXT`, `UNTIL`, `ENDWHILE`, `RETURN`, `ENDPROC` and `=` remove their entry.

- A closing statement belongs to the structure that the same routine or subroutine opened. `NEXT` in a procedure cannot close a loop that the caller opened.
- Structures may be nested to any depth that memory allows. When the stack is full, `FOR`, `REPEAT`, `WHILE` and `GOSUB` raise error 44, `Too many nested structures`.
- `IF` and `CASE` do not use the stack. They find their ends by searching forward through the program text.

## Choosing

### IF

```basic
IF condition [THEN] statements [ELSE statements]
IF condition THEN line [ELSE line]
IF condition THEN
  statements
[ELSE
  statements]
ENDIF
```

`IF` runs statements when its condition is true, that is, not zero. It has a single-line form and a block form.

**The single-line form.** Everything after the condition, to the end of the line, belongs to the `IF`. When the condition is true, BASIC runs the statements after `THEN`, up to `ELSE` or the end of the line. When it is false, BASIC runs the statements after `ELSE`, or continues with the next line if there is no `ELSE`. `THEN` may be omitted when statements follow. A line number after `THEN` or `ELSE` is a jump to that line.

```basic
IF score% > best% THEN best% = score% : PRINT "New best"
IF x < 0 THEN PRINT "negative" ELSE PRINT "not negative"
IF answer$ = "q" THEN 900
```

**The block form.** When `THEN` is the last thing on its line, the `IF` is a block that ends at `ENDIF`. An `ELSE` that starts a line divides the block. Each of `ELSE` and `ENDIF` must be the first statement on its line.

```basic
IF balance < 0 THEN
  PRINT "Overdrawn"
  PROCwarn
ELSE
  PRINT "In credit"
ENDIF
```

Block `IF`s may be nested. Each `ENDIF` closes the nearest open `IF`.

A real condition is truncated to an integer before it is tested, so a condition between -1 and 1, such as 0.5, counts as false. Write `IF x<>0` to test a real.

Errors:

| Error | Cause |
|---|---|
| 49, `Missing ENDIF` | A block `IF` with no `ENDIF` |
| 41, `No such line` | A line number after `THEN` or `ELSE` that does not exist |

See also: [CASE](#case), [THEN](#then), [ELSE](#else), [ENDIF](#endif).

### THEN

`THEN` separates the condition of an `IF` from the statements to run when it is true. At the end of a line, it starts a block `IF`. See [IF](#if).

### ELSE

`ELSE` separates the statements an `IF` runs when its condition is true from those it runs when the condition is false. In a block `IF`, `ELSE` must start its line. In `ON ... GOTO`, `ON ... GOSUB` and `ON ... PROC`, `ELSE` gives the statements to run when the index is out of range. See [IF](#if) and [ON](#on).

### ENDIF

`ENDIF` ends a block `IF`. It must be the first statement on its line. See [IF](#if).

### CASE

```basic
CASE expression OF
WHEN value [, value ...] : statements
  statements
[OTHERWISE : statements
  statements]
ENDCASE
```

`CASE` compares one value with a list of choices and runs the statements of the first choice that matches.

1. BASIC evaluates the expression after `CASE`. It may be a number or a string.
2. It compares the value with each value after each `WHEN`, in order.
3. At the first match it runs the statements that follow that `WHEN`, up to the next `WHEN`, `OTHERWISE` or `ENDCASE` at the start of a line. It then continues after `ENDCASE`.
4. If nothing matches, it runs the statements after `OTHERWISE`, or, if there is no `OTHERWISE`, continues after `ENDCASE`.

```basic
CASE key$ OF
  WHEN "n", "N" : PROCnew
  WHEN "s", "S" : PROCsave
  WHEN "q", "Q" : done% = TRUE
  OTHERWISE : PRINT "Unknown command"
ENDCASE
```

Rules:

- `CASE ... OF` must be the last thing on its line.
- `WHEN`, `OTHERWISE` and `ENDCASE` must each be the first statement on a line. The statements of a choice may follow on the same line after a colon, and may continue on further lines.
- The values after `WHEN` are expressions, compared with `=`. They must be of the same kind as the `CASE` value.
- `CASE` statements may be nested.

Errors:

| Error | Cause |
|---|---|
| 47, `Missing ENDCASE` | No `ENDCASE` follows |
| 48, `OF missing from CASE statement` | `OF` is missing |
| 48, `CASE..OF statement must be the last thing on a line` | Something follows `OF` |
| 6, `Type mismatch` | A `WHEN` value of the wrong kind |

See also: [OF](#of), [WHEN](#when), [OTHERWISE](#otherwise), [ENDCASE](#endcase), [IF](#if).

### OF

`OF` ends the expression of a `CASE` statement. See [CASE](#case). It is also used in `COLOUR OF` and `GCOL OF`, as [screen modes and colours](../library/08-screen-modes-and-colour.md#colour) describes.

### WHEN

`WHEN` starts one choice of a `CASE` statement and lists the values that select it, separated by commas. See [CASE](#case).

### OTHERWISE

`OTHERWISE` starts the choice of a `CASE` statement that runs when no `WHEN` matches. See [CASE](#case).

### ENDCASE

`ENDCASE` ends a `CASE` statement. See [CASE](#case).

## Loops

### FOR

```basic
FOR variable = start TO limit [STEP step]
  statements
NEXT [variable [, variable ...]]
```

`FOR` repeats statements while a control variable counts from `start` to `limit`.

1. BASIC sets the control variable to `start`, and records `limit` and `step`. `step` is 1 when it is omitted.
2. It runs the statements down to `NEXT`.
3. `NEXT` adds `step` to the variable. If the variable has not passed `limit`, that is, it is not greater than `limit` for a positive step or less than it for a negative one, BASIC returns to the statement after `FOR`. Otherwise it continues after `NEXT`.

The body always runs at least once, because the test is made at `NEXT`. After the loop, the variable holds the first value that passed the limit.

| Part | Meaning |
|---|---|
| `variable` | A numeric variable, real or integer, or an array element or indirection. It is the control variable. |
| `start`, `limit` | Numeric expressions, evaluated once |
| `step` | A numeric expression, evaluated once, not zero |

```basic
FOR i% = 1 TO 10
  PRINT i%, i% * i%
NEXT i%

FOR x = 1 TO 0 STEP -0.25 : PRINT x; " "; : NEXT : PRINT
```

`NEXT` with a variable checks that it closes the loop of that variable. `NEXT` with no variable closes the innermost open loop. `NEXT j%, i%` closes two loops. A program may leave a loop early with `GOTO` or by returning from its procedure, but a loop left with `GOTO` stays on BASIC's stack.

An integer control variable is faster than a real one. With a real step such as 0.1, rounding can make the last value fall just beyond the limit, so the loop runs one time fewer than expected. Count with integers where possible.

Errors:

| Error | Cause |
|---|---|
| 4, `Missing = in FOR statement` | No `=` after the variable |
| 34, `Bad FOR control variable` | The variable is a string or cannot be a control variable |
| 35, `The step cannot be zero` | `STEP 0` |
| 36, `Missing TO` | No `TO` |
| 32, `Not in a FOR loop` | `NEXT` with no open `FOR` |
| 33, `Can't match FOR` | `NEXT` names a variable that no open loop uses |

See also: [NEXT](#next), [TO](#to), [STEP](#step), [REPEAT](#repeat), [WHILE](#while).

### TO

`TO` separates the start from the limit in a `FOR` statement. See [FOR](#for). It also appears in `SYS ... TO`, `RECTANGLE ... TO`, `MOUSE TO`, `POINT TO` and `TRACE TO`, and starts the name `TOP`.

### STEP

`STEP` gives the amount by which a `FOR` loop's variable changes on each pass. See [FOR](#for). It also appears in `TRACE STEP` and `MOUSE STEP`.

### NEXT

`NEXT` ends the body of a `FOR` loop and moves to the next value. See [FOR](#for).

### REPEAT

```basic
REPEAT
  statements
UNTIL condition
```

`REPEAT` runs statements, then tests the condition after `UNTIL`. When the condition is false, BASIC runs the statements again. When it is true, BASIC continues after `UNTIL`. The body always runs at least once.

```basic
REPEAT
  INPUT "Guess", g%
  IF g% < n% PRINT "Higher"
  IF g% > n% PRINT "Lower"
UNTIL g% = n%
```

`REPEAT` and `UNTIL` may be on the same line: `REPEAT x%+=1 : UNTIL x%>9`.

Errors: 43, `Not in a REPEAT loop`, for `UNTIL` with no open `REPEAT`.

See also: [UNTIL](#until), [WHILE](#while).

### UNTIL

`UNTIL` ends a `REPEAT` loop and gives its condition. See [REPEAT](#repeat).

### WHILE

```basic
WHILE condition
  statements
ENDWHILE
```

`WHILE` tests its condition first. When it is true, BASIC runs the statements down to `ENDWHILE` and then tests again. When it is false, BASIC continues after the matching `ENDWHILE`. The body may therefore not run at all.

```basic
WHILE NOT EOF#f%
  line$ = GET$#f%
  PRINT line$
ENDWHILE
```

Errors: 46, `Not in a WHILE loop`, for `ENDWHILE` with no open `WHILE`.

See also: [ENDWHILE](#endwhile), [REPEAT](#repeat).

### ENDWHILE

`ENDWHILE` ends a `WHILE` loop. See [WHILE](#while).

## Jumps and subroutines

### GOTO

```basic
GOTO line
GOTO (expression)
```

`GOTO` makes the program continue at the start of the given line. A number written directly after `GOTO` is renumbered with the program. A line given by an expression in brackets is computed when the statement runs, and `RENUMBER` does not change it.

```basic
10 PRINT "Again"
20 GOTO 10
```

Structured statements make most programs clearer than `GOTO`.

Errors: 41, `No such line`.

See also: [GOSUB](#gosub), [ON](#on).

### GOSUB

```basic
GOSUB line
GOSUB (expression)
```

`GOSUB` calls a subroutine. It records its position, jumps to the line, and returns to the statement after the `GOSUB` when the subroutine runs `RETURN`. Subroutines have no parameters or local variables. Procedures are usually a better choice.

```basic
10 GOSUB 100
20 PRINT "back"
30 END
100 PRINT "in the subroutine"
110 RETURN
```

Errors: 41, `No such line`; 44, `Too many nested structures`.

See also: [RETURN](#return), [PROC](07-procedures-and-functions.md#proc).

### RETURN

```basic
RETURN
```

`RETURN` ends a subroutine and returns to the statement after the `GOSUB` that called it. In the parameter list of a procedure or function, `RETURN` has a different meaning, described in [procedures and functions](07-procedures-and-functions.md#return-parameters).

Errors: 38, `Not in a subroutine`.

See also: [GOSUB](#gosub).

### ON

```basic
ON index GOTO line1, line2, ... [ELSE statements]
ON index GOSUB line1, line2, ... [ELSE statements]
ON index PROCname1, PROCname2, ... [ELSE statements]
```

`ON` chooses one of several destinations by number. When `index` is 1 it takes the first destination, when 2 the second, and so on. When `index` is below 1 or above the number of destinations, it runs the statements after `ELSE`, or raises an error if there is no `ELSE`.

- `ON ... GOTO` jumps to the chosen line.
- `ON ... GOSUB` calls the chosen line as a subroutine.
- `ON ... PROC` calls the chosen procedure. Each procedure may have its own parameters.

```basic
ON choice% GOSUB 1000, 2000, 3000 ELSE PRINT "No such choice"
ON mode% PROCslow, PROCfast(2) ELSE PROCdefault
```

`ON ERROR` is a different statement, described in [errors](09-errors.md#on-error).

Errors:

| Error | Cause |
|---|---|
| 39, `ON syntax` | The statement is not well formed |
| 40, `ON range` | The index is out of range and there is no `ELSE` |
| 41, `No such line` | A chosen line does not exist |

See also: [GOTO](#goto), [GOSUB](#gosub).

## Ending a program

### END

```basic
END
```

`END` ends the program. At the prompt, BASIC prints the prompt again with no message. In a program run with `-quit`, BASIC ends too. A program also ends when it runs past its last line.

As a function, `END` returns the address of the first free byte above the program's variables. `END=` changes the amount of memory BASIC has. [Memory and indirection](10-memory-and-indirection.md#end) describes both.

See also: [STOP](#stop), [QUIT](../library/12-system.md#quit).

### STOP

```basic
STOP
```

`STOP` ends the program with the error `Stopped`, number 0, which no `ON ERROR` handler can catch. At the prompt, BASIC prints `Stopped at line` and the line number. Use it to stop a program at a chosen point while you test it, and then examine its variables at the prompt.

See also: [END](#end), [errors that cannot be caught](09-errors.md#errors-that-cannot-be-caught).

## See also

- [Procedures and functions](07-procedures-and-functions.md), for named routines.
- [Errors](09-errors.md), for `ON ERROR` and how errors change the flow of a program.
- [Limits](../appendix/03-limits.md), for how deeply structures may be nested.

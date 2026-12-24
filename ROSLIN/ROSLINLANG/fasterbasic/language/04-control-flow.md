# Control flow

Statements run one after another, from the top of the program. This chapter describes the statements that choose, repeat and jump: `IF`, `SELECT CASE`, the loops, `EXIT`, `GOTO`, `GOSUB`, `ON` and `END`.

## Choosing

### IF

```
IF condition THEN statements [ELSE statements]
IF condition THEN line_number [ELSE line_number]

IF condition THEN
    statements
[ELSEIF condition THEN
    statements] ...
[ELSE
    statements]
END IF
```

`IF` runs statements when a condition is true, that is, not zero.

- In the **single-line form**, the statements after `THEN`, and after `ELSE`, are on the same line, separated by colons.
- `IF condition THEN 100` jumps to line 100 when the condition is true. A line number may stand after `ELSE` too.
- When one line has several `IF`s, an `ELSE` belongs to the nearest one before it that has none.
- In the **block form**, `THEN` ends its line. Any number of `ELSEIF` parts may follow, then at most one `ELSE`. The block ends with `END IF` or `ENDIF`.
- `ELSEIF` is one word. `ELSE IF` is an `ELSE` with another `IF` inside it, and when its `THEN` ends the line that is another block, with an `END IF` of its own.

```fasterbasic
IF x < 0 THEN PRINT "negative" ELSE PRINT "not negative"

IF score >= 90 THEN
    grade$ = "A"
ELSEIF score >= 70 THEN
    grade$ = "B"
ELSE
    grade$ = "C"
END IF
```

An `END` on its own inside an `IF` block ends the program, because only `END IF` closes the block.

Errors: `Expected THEN after IF condition`, `Expected THEN after ELSEIF condition`, `IF without END IF`, `END IF without IF`, `ELSE without IF`, `ELSEIF needs the block form of IF: THEN at the end of its line`.

See also: [SELECT CASE](#select-case), [IIF](03-expressions.md#iif).

### SELECT CASE

```
SELECT CASE expression
CASE value [, value ...]
    statements
CASE low TO high
    statements
CASE IS operator value
    statements
CASE ELSE
    statements
END SELECT
```

`SELECT CASE` compares one value with a series of cases and runs the statements of the first case that matches. Only one case runs. If none matches and there is no `CASE ELSE`, nothing runs.

| Case | Matches when |
|---|---|
| `CASE 3` | the value equals 3 |
| `CASE 1, 3, 5` | the value equals any of them |
| `CASE 10 TO 20` | the value is from 10 to 20, both included |
| `CASE IS > 100` | the comparison is true; the operator is one of `= <> < <= > >=` |
| `CASE ELSE` | no earlier case matched |

The expression may be a number or a string.

```fasterbasic
SELECT CASE day$
    CASE "Sat", "Sun"
        PRINT "weekend"
    CASE ELSE
        PRINT "weekday"
END SELECT

SELECT CASE n
    CASE IS < 0
        PRINT "negative"
    CASE 0
        PRINT "zero"
    CASE 1 TO 9
        PRINT "one digit"
    CASE ELSE
        PRINT "large"
END SELECT
```

The block may also end with `END CASE` or `ENDCASE`. `WHEN` may be written in place of `CASE` before a case, and `CASE OTHERWISE`, or `OTHERWISE` alone, in place of `CASE ELSE`. The statements of a case may begin on its line, after a colon: `CASE 1 : PRINT "one"`.

An `END` alone in an arm is a statement of that arm, and it ends the program when the arm runs. An `END` followed by another word, such as `END IF`, does not close a `SELECT CASE` block, and the compiler rejects it.

Errors: `Expected CASE after SELECT`, `Expected CASE before the first statement of the block`, `SELECT CASE without END SELECT`, `Expected SELECT after END in a SELECT CASE block, or END alone`.

See also: [IF](#if), [ON](#on), [MATCH TYPE](10-lists-and-hashmaps.md#match-type).

## Loops

### FOR

```
FOR variable = start TO end [STEP step]
    statements
NEXT [variable]
```

`FOR` sets the variable to `start` and runs the statements while the variable has not passed `end`. After each pass it adds `step`, or 1. With a negative step the variable counts down, and the loop runs while it is not below `end`. If `start` is already past `end`, the statements do not run.

```fasterbasic
FOR i = 1 TO 5
    PRINT i;
NEXT i
PRINT

FOR t = 10 TO 0 STEP -2
    PRINT t;
NEXT
PRINT
```

`FOR` always counts in integers. The loop variable is a 64-bit integer, even when it has been declared as a double, and `start`, `end` and `step` are truncated to integers before the loop begins. So `FOR x = 0 TO 1 STEP 0.1` has a step of 0 and never ends. For a fractional step, count in integers and scale, or use [WHILE](#while):

```fasterbasic
FOR k = 0 TO 10
    x = k / 10
    PRINT x;
NEXT k
```

The name after `NEXT` may be omitted. When it is written it is the variable of the innermost loop, the one that this `NEXT` ends: `NEXT j` before `NEXT i` when the loop of `j` is inside the loop of `i`. A whole loop can be written on one line: `FOR i = 1 TO 3 : PRINT i : NEXT`.

Errors: `Expected variable name after FOR`, `Expected '=' after FOR variable`, `Expected TO in FOR statement`, `FOR without NEXT`, `NEXT without FOR`, `NEXT I ends the FOR of J`.

See also: [FOR EACH](#for-each), [EXIT](#exit).

### FOR EACH

```
FOR EACH variable IN collection
    statements
NEXT [variable]

FOR EACH variable, index IN collection
FOR variable IN collection
```

`FOR EACH` runs its statements once for each element of an array, a list or a hashmap, with the variable set to the element.

| Collection | The variable takes |
|---|---|
| An array, written `name()` | Each element from subscript 1 to the upper bound. Element 0 is skipped. |
| A list | Each element in order. |
| A hashmap | Each key. With two variables, `FOR k, v IN map`, the key and its value. |

With a second variable after a comma, an array or list loop also sets it to the element's position. The word `EACH` may be omitted.

```fasterbasic
DIM nums(3) AS INTEGER
nums(1) = 10 : nums(2) = 20 : nums(3) = 30
FOR EACH v IN nums()
    total = total + v
NEXT
PRINT total                 ' prints 60

DIM colours AS LIST OF STRING = LIST("red", "green", "blue")
FOR EACH c IN colours
    PRINT c
NEXT c
```

For a list of mixed types, `FOR EACH T, E IN list` sets `T` to each element's type tag and `E` to its value, but [MATCH TYPE](10-lists-and-hashmaps.md#match-type) is the clearer way to use them.

Errors: `Expected variable name after FOR EACH`, `Expected IN after FOR EACH variable`, `Expected IN after FOR variable`.

See also: [FOR](#for), [walking a list](10-lists-and-hashmaps.md#walking-a-list), [walking a hashmap](10-lists-and-hashmaps.md#walking-a-hashmap).

### WHILE

```
WHILE condition
    statements
WEND
```

`WHILE` tests the condition first, and runs the statements and tests again for as long as it is true.

```fasterbasic
n = 1
WHILE n < 1000
    n = n * 2
WEND
PRINT n                     ' prints 1024
```

Errors: `WHILE without WEND`, `WEND without WHILE`.

See also: [DO](#do), [REPEAT](#repeat), [EXIT](#exit).

### REPEAT

```
REPEAT
    statements
UNTIL condition
```

`REPEAT` runs the statements, then tests the condition, and repeats until it is true. The statements always run at least once.

```fasterbasic
REPEAT
    INPUT "Type yes: "; a$
UNTIL a$ = "yes"
```

Errors: `REPEAT without UNTIL`, `UNTIL without REPEAT`.

See also: [DO](#do), [WHILE](#while).

### DO

```
DO [WHILE condition | UNTIL condition]
    statements
LOOP [WHILE condition | UNTIL condition]
```

`DO ... LOOP` repeats its statements. A condition may be given at the top, at the bottom, or at neither.

| Form | Repeats |
|---|---|
| `DO WHILE c ... LOOP` | while `c` is true, tested before each pass |
| `DO UNTIL c ... LOOP` | until `c` is true, tested before each pass |
| `DO ... LOOP WHILE c` | while `c` is true, tested after each pass |
| `DO ... LOOP UNTIL c` | until `c` is true, tested after each pass |
| `DO ... LOOP` | for ever, until `EXIT DO` or `END` |

```fasterbasic
DO
    k = GINKEY()
    IF k = 27 THEN EXIT DO
LOOP
```

Errors: `DO without LOOP`, `LOOP without DO`.

See also: [WHILE](#while), [REPEAT](#repeat), [EXIT](#exit).

### EXIT

```
EXIT FOR | EXIT DO | EXIT WHILE | EXIT REPEAT | EXIT FUNCTION | EXIT SUB
```

`EXIT` leaves the innermost loop of the named kind, or the current function or procedure. `EXIT` on its own is `EXIT FOR`.

```fasterbasic
FOR i = 1 TO 100
    IF i * i > 50 THEN EXIT FOR
NEXT i
PRINT i                     ' prints 8
```

`EXIT FUNCTION` returns the value assigned to the function so far, or 0.

Errors: `EXIT FOR is not inside a FOR loop`, and the same for `DO`, `WHILE` and `REPEAT`.

See also: [FOR](#for), [DO](#do), [RETURN in functions](05-procedures.md#return-in-functions).

## Jumping

### GOTO

```
GOTO label
GOTO line_number
```

`GOTO` continues the program at a label or a numbered line. The label is one of the same procedure, or, at the top level, one of the program's own: each `SUB`, `FUNCTION`, method and worker has its own labels, and two of them may use the same name.

```fasterbasic
n = 0
again:
n = n + 1
IF n < 3 THEN GOTO again
PRINT n
```

Errors: `Expected label or line number after GOTO`, `Undefined label in GOTO`.

See also: [GOSUB](#gosub), [ON](#on), [labels](01-lexical-structure.md#labels).

### GOSUB

```
GOSUB label
GOSUB line_number
```

`GOSUB` jumps to a label or line, as `GOTO` does, and remembers where it came from. A `RETURN` then continues the program after the `GOSUB`. A subroutine reached with `GOSUB` sees and changes the program's variables directly.

```fasterbasic
x = 7
GOSUB DoubleX
PRINT x                     ' prints 14
END

DoubleX:
    x = x * 2
    RETURN
```

Put an `END` before the subroutines, so that the program does not run into them.

Up to 256 `GOSUB`s in one procedure, or in the main program, may be waiting for their `RETURN` at once. One more stops the program with error 7, `Too many GOSUBs without a RETURN`.

Errors: `Expected label or line number after GOSUB`, `Undefined label in GOSUB`.

See also: [RETURN](#return), [SUB](05-procedures.md#sub).

### RETURN

```
RETURN
RETURN expression
```

After a `GOSUB`, `RETURN` continues after the `GOSUB` statement. When no `GOSUB` of the same procedure is waiting, `RETURN` ends a `SUB`, a function or a method. In the main program it stops the program with error 3, `RETURN without GOSUB`. A subroutine placed after the main program therefore needs an `END` before it. Inside a `FUNCTION` or a method, `RETURN expression` returns that value. See [RETURN in functions](05-procedures.md#return-in-functions).

```fasterbasic
GOSUB Banner
PRINT "Back from the subroutine"
END

Banner:
    PRINT "*** FasterBASIC ***"
    RETURN
```

See also: [GOSUB](#gosub), [RETURN in functions](05-procedures.md#return-in-functions).

### ON

```
ON expression GOTO target1, target2, ...
ON expression GOSUB target1, target2, ...
```

`ON` chooses a target by number. A value of 1 chooses the first target, 2 the second, and so on. Each target is a label or a line number. When the value is 0, or past the last target, no jump is made and the program continues at the statement after the `ON`.

```fasterbasic
choice = 2
ON choice GOSUB First, Second, Third
END
First:  PRINT "one" : RETURN
Second: PRINT "two" : RETURN
Third:  PRINT "three" : RETURN
```

Errors: `Expected GOTO or GOSUB after ON expression`.

See also: [GOSUB](#gosub), [SELECT CASE](#select-case).

### END

```
END
```

`END` ends the program immediately, with exit status 0. Reaching the last line of the program ends it in the same way. Words such as `END IF` and `END SUB` close blocks and do not end the program.

`END` ends the program wherever it runs: at the top level, in a [SUB](05-procedures.md#sub) or a [FUNCTION](05-procedures.md#function), in a [METHOD](09-classes.md#method) or a [CONSTRUCTOR](09-classes.md#constructor), and in an arm of `SELECT CASE`, of [MATCH TYPE](10-lists-and-hashmaps.md#match-type) or of [MATCH RECEIVE](12-workers.md#match-receive). It cannot be used in a [WORKER](12-workers.md#worker) or in a [DESTRUCTOR](09-classes.md#destructor), because a worker is another thread and a destructor runs when its object is freed. The compiler rejects it there, wherever it appears.

```fasterbasic
INPUT "Continue (y/n)? "; a$
IF a$ <> "y" THEN END
PRINT "Continuing"
```

See also: [exit status](../riscos/05-environment.md), [EXIT](#exit).

## Pausing

The statements `WAIT`, `WAIT_MS` and `SLEEP`, which pause the program, are described with the [console statements](../library/01-console-io.md#wait).

## See also

- [Procedures and functions](05-procedures.md)
- [Errors and error handling](11-errors.md)
- [Lists and hashmaps](10-lists-and-hashmaps.md)

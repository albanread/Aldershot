# Statements

A statement does something: it assigns, calls, tests or repeats. The body of a routine is a statement, usually a block of statements. This chapter describes every statement.

## Separating statements

Statements follow one another with nothing between them, or with semicolons. The usual style is one statement on each line, with semicolons used only to place several statements on one line.

```bcpl
x := 1
y := 2
x := 1; y := 2
```

Because a new line does not end a statement, an expression continues onto the next line when that line could continue it. A line that starts with `(` or with a binary operator, such as `-`, continues the statement above:

```bcpl
a := b
(c)          // read as a := b(c), a call of b
```

Start such a line with something else, or end the statement above with a semicolon.

## Assignment

### Assignment statement

```bcpl
target := expression
target1, target2, ... := expression1, expression2, ...
```

Assignment stores a value. The target is one of these:

| Target | Stores |
|---|---|
| `x` | The local variable, parameter or global `x` |
| `v!i`, `!p` | A word in memory |
| `v%i`, `%p` | One byte in memory: the low 8 bits of the value |
| `v.%i` | A float in a float vector |
| `w %% (s, n)` | The `n` bits of `w` from bit `s`, leaving the other bits unchanged |
| `p.\|k\|` | One lane of the pack in variable `p` |

In a multiple assignment the numbers of targets and values must match. The values are evaluated and stored one pair at a time, from left to right. Therefore `a, b := b, a` does not swap the variables. It sets `a` to `b`, then sets `b` to the new `a`. To swap, use a third variable.

```bcpl
LET t = a
a, b := b, t
```

#### Errors

- ``multi-assignment has N targets but M values``.
- ``expected `:=` after comma-separated targets, got `...` ``: a list of expressions that is not an assignment.

## Calls and expressions as statements

Any expression can be used as a statement. Its value is discarded. The usual case is a call:

```bcpl
WRITES("Done*N")
draw(x, y)
```

## Blocks

### Block

```bcpl
$( statement statement ... $)
{ statement statement ... }
```

A block groups statements into one statement and opens a new scope for names declared in it. The two kinds of bracket differ in memory use. A block in braces `{ }` frees the vectors that it allocated for its own use at its closing brace. A block in section brackets `$( $)` keeps them until its procedure returns. See [where memory comes from](07-vectors-and-memory.md#where-memory-comes-from).

### POOL

```bcpl
POOL { statements }
```

`POOL` before a block marks it for the macOS compiler's autorelease pools. On ROSLIN it has no further effect, and a `POOL` block behaves as the block after it. `POOL` must be followed by a block, or the compiler reports ``expected `{` or `$(` block after POOL, got `...` ``.

## Conditional statements

### IF

```bcpl
IF condition THEN statement
IF condition DO statement
IF condition statement
IF condition THEN statement ELSE statement
```

`IF` runs its statement when the condition is non-zero. `THEN` and `DO` are interchangeable, and either may be left out. An `ELSE` part runs when the condition is zero. An `ELSE` belongs to the nearest `IF` before it that has none.

```bcpl
IF n < 0 THEN WRITES("negative*N") ELSE WRITES("not negative*N")
IF same(a, b) RESULTIS TRUE
```

### UNLESS

```bcpl
UNLESS condition DO statement
```

`UNLESS` runs its statement when the condition is zero. `THEN` may be written instead of `DO`, and either may be left out. `UNLESS` has no `ELSE` part.

### TEST

```bcpl
TEST condition THEN statement ELSE statement
```

`TEST` chooses between two statements. The `ELSE` part is required, and without it the compiler reports ``expected `ELSE` after TEST … THEN …, got `...` ``. `THEN` may be left out, but `DO` is not accepted in its place.

```bcpl
TEST t < 0 THEN RESULTIS r!1 = 255 -> TRUE, FALSE
ELSE RESULTIS r!2 = 0 -> r!1, -1
```

### THEN

`THEN` separates the condition of `IF`, `UNLESS` or `TEST` from its statement. It may be left out, and after `IF` and `UNLESS` it may be replaced by `DO`.

### ELSE

`ELSE` introduces the second statement of `IF` or `TEST`. It belongs to the nearest `IF` or `TEST` before it that has none.

### DO

`DO` separates a condition or a loop's header from its statement, in `IF`, `UNLESS`, `WHILE`, `UNTIL`, `FOR`, `FOREACH` and `USING`. It may always be left out. `TEST` does not accept it.

`OR` is never an else marker.

## Loops

### WHILE

```bcpl
WHILE condition DO statement
```

`WHILE` tests its condition and runs the statement while it is non-zero. `DO` may be left out.

### UNTIL

```bcpl
UNTIL condition DO statement
```

`UNTIL` tests its condition and runs the statement while it is zero.

```bcpl
LET c = RDCH()
UNTIL c = '*N' | c < 0 DO $( WRCH(c); c := RDCH() $)
```

### REPEAT

```bcpl
statement REPEAT
```

`REPEAT` after a statement runs it for ever, until a `BREAK`, `RESULTIS`, `RETURN` or `STOP` leaves the loop.

### REPEATWHILE

```bcpl
statement REPEATWHILE condition
```

`REPEATWHILE` runs the statement, then repeats it while the condition is non-zero. The statement always runs at least once.

### REPEATUNTIL

```bcpl
statement REPEATUNTIL condition
```

`REPEATUNTIL` runs the statement, then repeats it until the condition is non-zero.

```bcpl
$( d%k := '0' + n REM 10; n := n / 10; k := k + 1 $) REPEATUNTIL n = 0
```

`REPEAT`, `REPEATWHILE` and `REPEATUNTIL` apply to the single statement just before them. After `IF c THEN s`, the loop word applies to `s` inside the `IF`. Put the statement to repeat in a block to make the meaning plain.

### FOR

```bcpl
FOR name = start TO end DO statement
FOR name = start TO end BY step DO statement
```

`FOR` declares the variable `name`, known only inside the loop, sets it to `start`, and runs the statement while the variable has not passed `end`. After each pass it adds `step`, or 1 when there is no `BY`. `DO` may be left out.

- The loop counts down when the step is written as a negative number, such as `BY -1`. Then it runs while the variable is at least `end`. Otherwise it runs while the variable is at most `end`.
- A step that is not a number written in the program, such as `BY d`, is always treated as counting up, even if `d` is negative at run time.
- `end` and `step` are evaluated again before each pass, so a loop whose `end` changes inside the body sees the new value.
- The variable is an integer. Assigning to it inside the body changes the following passes.

```bcpl
FOR i = 1 TO 10 DO WRITEF("%d ", i)
FOR i = LEN(s) - 1 TO 0 BY -1 DO WRCH(s % i)
FOR j = i * i TO limit BY i DO sieve!j := FALSE
```

#### Errors

``expected `TO` in FOR loop, got `...` ``.

### TO

`TO` separates the start of a `FOR` loop from its end. It is required.

### BY

`BY` specifies the step of a `FOR` loop. Without it, the step is 1.

### FOREACH

```bcpl
FOREACH name IN list-or-vector DO statement
FOREACH (name1, name2, ...) IN collection DO statement
FOREACH name AS Type IN collection DO statement
```

`FOREACH` runs its statement once for each element of a list or a vector, with `name` set to the element. For a list it follows the cells from the first to the last. For a vector `v` it visits `v!0` to `v!(LEN(v) - 1)`. The bracketed form unpacks each element, which must be a [pack](10-packs.md), into one name for each lane. An `AS` annotation, which must be a plain name such as `INTEGER`, is read and ignored. See [lists](09-lists.md#foreach).

```bcpl
FOREACH x IN LIST(10, 20, 30) DO WRITEF("%d*N", x)
```

#### Errors

- ``expected `IN` in FOREACH, got `...` ``.
- ``expected `,` or `)` in FOREACH destructuring, got `...` ``.

## SWITCHON

### SWITCHON

```bcpl
SWITCHON expression INTO $(
    CASE constant: statements
    CASE constant: CASE constant: statements
    DEFAULT: statements
$)
```

`SWITCHON` evaluates the expression and jumps to the `CASE` whose constant equals it, or to `DEFAULT` when none does. Without a `DEFAULT`, it then does nothing. `INTO` may be left out, and the body may be in braces.

- Each `CASE` constant must be a number, a character constant or a `MANIFEST` name, and no two may be the same.
- Control runs on from one case into the next, as in C. End a case with `ENDCASE` to leave the `SWITCHON`.
- Several `CASE` labels in a row share the statements that follow them.
- The last case runs on into the `DEFAULT` statements.

```bcpl
SWITCHON c INTO $(
    CASE 'a': CASE 'e': CASE 'i': CASE 'o': CASE 'u':
        vowels := vowels + 1
        ENDCASE
    CASE ' ': CASE '*N':
        ENDCASE
    DEFAULT:
        others := others + 1
$)
```

#### Errors

- ``expected `$(` or `{` after SWITCHON, got `...` ``.
- ``expected CASE, DEFAULT or `$)` in SWITCHON, got `...` ``: a statement before the first `CASE`.
- ``unterminated SWITCHON — expected `$)` ``.

### CASE

`CASE constant:` labels a place in a `SWITCHON` body. See [SWITCHON](#switchon).

### DEFAULT

`DEFAULT:` labels the place in a `SWITCHON` body that is reached when no `CASE` matches. See [SWITCHON](#switchon).

### INTO

`INTO` separates the expression of a `SWITCHON` from its body. It may be left out.

### ENDCASE

```bcpl
ENDCASE
```

`ENDCASE` leaves the nearest enclosing `SWITCHON` or loop. Inside a `SWITCHON` that is not inside a nearer loop, it continues after the `SWITCHON`. When a loop inside a case is nearer, `ENDCASE` leaves that loop, as `BREAK` would.

## Leaving loops and procedures

### BREAK

```bcpl
BREAK
```

`BREAK` leaves the nearest enclosing loop or `SWITCHON`, and continues after it. Inside a `SWITCHON` inside a loop, `BREAK` leaves the `SWITCHON` only. Outside any loop or `SWITCHON` it does nothing.

### LOOP

```bcpl
LOOP
```

`LOOP` ends the current pass of the nearest enclosing loop and starts the next one. It passes over any `SWITCHON` in between. In a `FOR` loop it continues with the step, in `WHILE` and `UNTIL` with the test, in `REPEATWHILE` and `REPEATUNTIL` with the test after the body, and in `REPEAT` with the start of the body.

```bcpl
FOR i = 1 TO 20 DO $(
    IF i REM 3 = 0 LOOP
    IF i > 10 BREAK
    WRITEF("%d ", i)
$)
```

### RESULTIS

```bcpl
RESULTIS expression
```

`RESULTIS` ends the innermost `VALOF` that contains it and gives that `VALOF` its value. Outside any `VALOF`, it returns from the current procedure with that value.

### RETURN

```bcpl
RETURN
```

`RETURN` leaves the current routine immediately. In a function, it returns 0.

### FINISH

```bcpl
FINISH
```

`FINISH` leaves the current procedure, exactly as `RETURN` does. In `START` that ends the program with exit status 0. In any other procedure it returns to the caller, and the program continues. To end the whole program from anywhere, call [`STOP`](../library/06-time-and-program-control.md#stop).

## Jumps

### GOTO

```bcpl
GOTO label
```

`GOTO` jumps to a label in the same procedure.

### Labels

```bcpl
label:
```

A name followed by a colon, at the start of a statement, is a label. It marks the place where the following statement begins. Labels belong to their procedure, so a `GOTO` cannot reach a label in another procedure.

```bcpl
LET START() BE $(
    LET n = 0
again:
    n := n + 1
    IF n < 5 GOTO again
    WRITEF("%d*N", n)
$)
```

## Other statements

### BRK

```bcpl
BRK
```

`BRK` writes a report on the standard error stream, and the program then continues. The report names the procedure and the line of the `BRK`, and shows the heap's live bytes and blocks and the program counter, stack pointer and frame pointer. It is intended for finding where a program has reached.

### USING

```bcpl
USING name = expression DO statement
```

`USING` declares `name` with the value of the expression for the statement that follows. If the value is an object, it is disposed of when the statement ends. See [classes and objects](14-classes-and-objects.md#using). For any other value `USING` only declares a variable. `THEN` may be written instead of `DO`, and either may be left out.

### RETAIN

```bcpl
RETAIN name
RETAIN name = expression
```

`RETAIN` keeps an object after the end of its block, so that something else can go on using it. ROSLIN keeps such an object without being told, so `RETAIN` is only needed in programs that also run on macOS. It has no effect on other values. The second form also declares `name`.

## See also

- [Expressions and operators](04-expressions.md)
- [Procedures and programs](06-procedures-and-programs.md)
- [Classes and objects](14-classes-and-objects.md)

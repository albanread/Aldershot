# A tutorial

This chapter builds up a few small programs, one idea at a time. Each step is a complete program that you can type into the IDE and run with F5. The later chapters of this manual describe each feature in full, whereas this one shows how the pieces fit together.

## Step 1: a program that prints

```bcpl
LET START() BE WRITES("Hello from BCPL*N")
```

- `LET START() BE ...` declares a routine called `START` with no parameters. Every program has one, and the program begins there.
- `BE` introduces the body of a routine, which is a statement to carry out. A routine returns no useful value.
- `WRITES` writes a string. `*N` is a new line, because BCPL writes special characters in strings with `*` rather than a backslash.

Press F5. The IDE saves the program, compiles it and runs it, and `Hello from BCPL` appears in the output pane. The status line shows `Finished`.

## Step 2: variables and a loop

```bcpl
LET START() BE $(
    LET total = 0
    FOR i = 1 TO 100 DO total := total + i
    WRITEF("The sum of 1 to 100 is %d*N", total)
$)
```

- `$(` and `$)` are section brackets. They group several statements into one block, so that `START`'s body can contain more than one statement. `{` and `}` work too.
- `LET total = 0` declares a local variable. Every variable holds one 64-bit word, and there are no type declarations.
- `FOR i = 1 TO 100 DO ...` runs its statement with `i` taking each value from 1 to 100. The loop declares `i` itself.
- `:=` assigns. `=` is the equality test, never assignment.
- `WRITEF` writes formatted text. `%d` is replaced by the next argument in decimal.

Statements are separated by new lines. A semicolon also separates statements, so several can share a line.

## Step 3: a function

```bcpl
LET factorial(n) = VALOF $(
    LET f = 1
    FOR i = 2 TO n DO f := f * i
    RESULTIS f
$)

LET START() BE
    FOR n = 0 TO 10 DO WRITEF("%d! = %d*N", n, factorial(n))
```

- `LET factorial(n) = ...` declares a function. A function's body is an expression, after `=`, and its value is the function's result.
- `VALOF` turns a block of statements into an expression. `RESULTIS f` ends the block and makes `f` its value.
- A procedure can be used before the line that declares it. `START` could come first.

A shorter way to write the same function uses recursion and the conditional operator `->`:

```bcpl
LET factorial(n) = n <= 1 -> 1, n * factorial(n - 1)
```

`a -> b, c` means "if `a` then `b`, otherwise `c`".

## Step 4: making an error on purpose

Change `RESULTIS f` in step 3 to `RESULTIS f +` and press F5. The output pane shows a line like this:

```text
RAM::RamDisc0.$.Factorial:5: error: expected expression, got `$)`
```

The IDE moves the caret to line 5 and the status line shows ``Error at line 5: expected expression, got `$)` ``. Restore the line and run the program again.

## Step 5: reading a line

```bcpl
// readline: reads one line into the byte vector buf, at most max bytes.
// Gives the line's length, or -1 at the end of the input.
LET readline(buf, max) = VALOF $(
    LET n, c = 0, RDCH()
    UNTIL c = '*N' | c < 0 DO $(
        IF n < max DO $( buf%n := c; n := n + 1 $)
        c := RDCH()
    $)
    buf%n := 0
    RESULTIS c < 0 & n = 0 -> -1, n
$)

LET START() BE $(
    LET buf = GETVEC(32)              // 33 words: room for 264 bytes
    LET n = 0
    WRITES("Type a line: ")
    n := readline(buf, 255)
    TEST n < 0 THEN WRITES("No input*N")
    ELSE $(
        WRITEF("You typed %d characters. Backwards: ", n)
        FOR i = n - 1 TO 0 BY -1 DO WRCH(buf%i)
        NEWLINE()
    $)
    FREEVEC(buf)
$)
```

- `RDCH()` reads one character and returns its code, or -1 at the end of the input. Input arrives a line at a time, so the first call waits until you press Return.
- `GETVEC(32)` allocates a vector of 33 words on the heap. `FREEVEC` frees it.
- `buf%n` is the byte at offset `n` in the vector, so a vector of words also serves as a buffer of bytes.
- `UNTIL c = '*N' | c < 0 DO ...` repeats while the condition is false. `'*N'` is the new-line character.
- `TEST ... THEN ... ELSE ...` chooses between two statements.
- `BY -1` makes the loop count down.

When the program runs in the IDE, type a line in the output pane and press Return.

## Step 6: a vector of flags

```bcpl
MANIFEST $( LIMIT = 100 $)

LET START() BE $(
    LET prime = VEC LIMIT             // words 0 to LIMIT
    FOR i = 2 TO LIMIT DO prime!i := TRUE
    FOR i = 2 TO LIMIT DO
        IF prime!i DO $(
            WRITEF("%d ", i)
            FOR j = i * i TO LIMIT BY i DO prime!j := FALSE
        $)
    NEWLINE()
$)
```

- `MANIFEST` names a constant. `LIMIT` is replaced by 100 wherever it appears.
- `VEC LIMIT` creates a vector of `LIMIT + 1` words, numbered 0 to `LIMIT`. Its size must be a number or a `MANIFEST` name.
- `prime!i` is word `i` of the vector. `!` is BCPL's subscript and indirection operator.
- `TRUE` is 1 and `FALSE` is 0.

## Step 7: calling RISC OS

```bcpl
LET START() BE $(
    LET start = riscos_time()
    LET n = 0
    FOR i = 1 TO 1000000 DO n := n + i REM 7
    WRITEF("n = %d, in %d centiseconds*N", n, riscos_time() - start)
    WRITES("Your scrap directory is ")
    WRITES(riscos_getenv("Wimp$ScrapDir"))
    NEWLINE()
$)
```

- `riscos_time()` comes from the library module `riscos`. Because the program names a routine that starts `riscos_`, the compiler links the module in. No declaration is needed.
- `riscos_getenv` reads a system variable and returns its value as a string.
- `REM` is the remainder operator.

The routines in `riscos` are written in BCPL and call SWIs with `SYS`. [SWI calls](../riscos/01-swi-calls.md) shows how to call any SWI yourself.

## Step 8: a program in two files

Save this file as `Util` in a directory:

```bcpl
// Util: helpers shared by other programs
LET larger(a, b) = a > b -> a, b
LET smaller(a, b) = a < b -> a, b
```

Save this one as `Main` in the same directory:

```bcpl
GET "Util"

LET START() BE
    WRITEF("larger %d, smaller %d*N", larger(3, 9), smaller(3, 9))
```

`GET "Util"` reads `Util` as if its text appeared in place of the `GET`. The compiler looks for the file beside the program first, then in the library. [Modules and GET](../language/11-modules-and-get.md) describes the search.

## Where to go next

- [Statements](../language/05-statements.md) and [expressions](../language/04-expressions.md) describe the whole language.
- [Output](../library/01-output.md) lists every format that `WRITEF` understands.
- [Declaritive windows](../riscos/04-declaritive.md) shows how to open a desktop window from BCPL.
- The `Examples` directory inside `!BCPL` contains longer programs.

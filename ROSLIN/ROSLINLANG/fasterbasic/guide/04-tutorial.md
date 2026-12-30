# A first session

This chapter follows a short session with FasterBASIC on ROSLIN. You write a program in the IDE, run it, add input, procedures and arrays, call RISC OS, and draw on the game pane. Each step links to the chapter that describes it in full.

## Step 1: start the IDE

1. Open the Filer window that contains `!FasterBASIC`.
2. Double-click `!FasterBASIC`. The first time, the IDE opens with the program below. Later it opens the program you used last. Then choose File, New, which gives you an empty program, and type this one:

```fasterbasic
' A FasterBASIC program: F5 runs it
PRINT "Hello from FasterBASIC on ROSLIN"
```

3. Press F5. The output pane shows `Hello from FasterBASIC on ROSLIN`, and the status line shows `Finished`.

The first line is a comment, and everything after `'` is ignored. `PRINT` writes its items and then starts a new line.

## Step 2: variables and a loop

Replace the program with this one and press F5.

```fasterbasic
total = 0
FOR i = 1 TO 10
    total = total + i * i
NEXT i
PRINT "The squares of 1 to 10 add up to "; total
name$ = "RISC OS"
PRINT name$; " has "; LEN(name$); " letters"
```

The output is:

```
The squares of 1 to 10 add up to 385
RISC OS has 7 letters
```

- A variable is created the first time it is assigned a value. `total` has no suffix, so it holds a double-precision number. `name$` ends in `$`, so it holds a string. See [types and variables](../language/02-types-and-variables.md).
- `FOR ... NEXT` repeats its body with `i` set to 1, 2 and so on up to 10. See [FOR](../language/04-control-flow.md#for).
- A semicolon between `PRINT` items prints them with nothing between them. See [PRINT](../library/01-console-io.md#print).

## Step 3: reading input

```fasterbasic
INPUT "What is your name? "; who$
INPUT "How old are you? "; age$
years = VAL(age$)
PRINT "Hello, "; who$; ". In ten years you will be "; years + 10; "."
```

Press F5, click in the window and type your answers. Each answer ends with Return.

`INPUT` prints its prompt and reads one line of text into a string variable, or a number into a numeric one. This program reads the age as text and converts it to a number with `VAL`. See [INPUT](../library/01-console-io.md#input).

## Step 4: a function and a procedure

```fasterbasic
DIM count AS INTEGER

FUNCTION Square(x AS DOUBLE) AS DOUBLE
    Square = x * x
END FUNCTION

SUB Report(label AS STRING, value AS DOUBLE)
    SHARED count
    count = count + 1
    PRINT count; ": "; label; " = "; value
END SUB

Report "the square of 12", Square(12)
Report "the square of 1.5", Square(1.5)
```

- A `FUNCTION` returns a value. Assigning to the function's own name sets the result.
- A `SUB` returns nothing. Call it by its name followed by its arguments, or with `CALL Report(...)`.
- A procedure cannot see the program's top-level variables unless it names them with `SHARED`.

See [procedures and functions](../language/05-procedures.md).

## Step 5: an array

```fasterbasic
DIM primes(100) AS INTEGER
found = 0
n = 2
WHILE found < 10
    isprime = 1
    FOR d = 2 TO SQR(n)
        IF n MOD d = 0 THEN isprime = 0
    NEXT d
    IF isprime THEN
        found = found + 1
        primes(found) = n
    END IF
    n = n + 1
WEND
FOR i = 1 TO found
    PRINT primes(i); " ";
NEXT i
PRINT
```

The output is `2 3 5 7 11 13 17 19 23 29`. `DIM primes(100)` creates an array with subscripts 0 to 100. See [arrays](../language/06-arrays.md).

## Step 6: calling RISC OS

`SYS` calls a RISC OS [SWI](../glossary.md#s), by name or by number.

```fasterbasic
SYS "OS_ReadMonotonicTime" TO t%
PRINT "Centiseconds since the machine started: "; t%
b = BLOCK(64)
SYS "OS_ReadVarVal", "Sys$Time", b, 63, 0, 3 TO , , got%
POKE b + got%, 0
PRINT "The time is "; PEEK$(b)
```

- `TO t%` stores the value of register R0 after the call in `t%`.
- `BLOCK(64)` returns the address of 64 bytes of memory that a SWI can fill.
- Empty places in the `TO` list skip registers, so `got%` receives R2.

See [SWIs and memory](../riscos/01-sys.md).

## Step 7: graphics on the game pane

```fasterbasic
SCREEN 320, 240
FOR frame = 0 TO 299
    GCLS 0
    x = 160 + 100 * SIN(frame / 30)
    CIRCLEF x, 120, 20, &HFF0000
    RECT 10, 10, 309, 229, 255
    DRAWTEXT 12, 12, "Frame " + STR$(frame), 255
    VSYNC
NEXT frame
```

1. In the IDE, choose Run, Run in, GamePane.
2. Press F5. `!GamePane` opens and shows a red disc moving across a black pane in a white frame, with the frame's number in white at the top left, for five seconds.

`SCREEN` sets the pane's size. `GCLS` clears it, `CIRCLEF` draws a filled circle, `RECT` a rectangle and `DRAWTEXT` text. A colour from 0 to 255 is a palette entry, the same on the game pane as in `!GraphTask`. For example, 0 is black and 255 is white. A larger number such as `&HFF0000` is a red, green and blue colour. `VSYNC` shows the frame and waits for the next, 60 times a second. See [graphics statements](../riscos/03-graphics.md).

## Step 8: build a runnable program

1. Save the program with Ctrl-S, as `Bounce` in a directory of your choice.
2. Choose Run, Build for, GamePane. The status line shows `Built for GamePane: Bounce-GamePane`.
3. Drag `Bounce-GamePane` from the Filer to `!GamePane`'s icon. The program runs without the IDE.

See [bundles](03-running-programs.md#bundles).

## Where to go next

- The [language reference](../language/01-lexical-structure.md) describes every part of the language.
- The [library reference](../library/01-console-io.md) describes the built-in statements and functions.
- [Desktop windows with Declaritive](../riscos/04-desktop.md) shows how a FasterBASIC program opens a desktop window.

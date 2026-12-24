# Console input and output

This chapter describes the statements and functions that write text, read typed input, place the cursor and pause the program. Text output is sent to the program's standard output, which is the task window, the IDE's output pane or the window of `!GraphTask`. Input comes from the same place.

## Output

### PRINT

```
PRINT [item [; | ,] item ...] [; | ,]
? [items]
PRINT #number, items
```

`PRINT` writes its items and then starts a new line. `?` is short for `PRINT`.

| Between items | Effect |
|---|---|
| `;` | Nothing. The next item follows immediately. |
| `,` | A tab character. |
| `;` or `,` at the end | No new line is started, so the next output continues the line. |

Each item is an expression, written as follows.

| Value | Written as |
|---|---|
| An integer | Its digits, with a `-` sign when negative: `42`, `-7`. |
| A double | The C format `%g`: at most six significant digits, with no trailing zeros, and an exponent for very large or small values: `3.5`, `0.333333`, `1e+10`. |
| A string | Its characters, as UTF-8. |
| A comparison | `1` or `0`. |

No space is written before or after a number. To write more digits of a double, convert it with `STR$`, which returns up to 15 significant digits.

```fasterbasic
PRINT "Total: "; 6 * 7
PRINT "a", "b", "c"
PRINT "no new line ";
PRINT "here"
PRINT 1 / 3, STR$(1 / 3)        ' 0.333333 and 0.333333333333333
PRINT
```

A `PRINT` with no items starts a new line.

`PRINT #number, ...` writes to an open file. This build cannot run it; see [file statements](../riscos/02-files-and-commands.md#file-statements).

Errors: `Expected comma after file number in PRINT`.

See also: [CONSOLE](#console), [STR$](04-conversion-and-bits.md#str), [SPACE$](03-string-functions.md#space).

### CONSOLE

```
CONSOLE [items]
```

`CONSOLE` writes its items in the same way as `PRINT`, to the same output.

```fasterbasic
CONSOLE "Starting: "; 3; " tasks"
```

See also: [PRINT](#print).

### Writing control codes

A control character can be written with `PRINT CHR$(n);`. In a task window `PRINT CHR$(12);` clears the window. `CHR$` of a code from 128 makes a character that is written as two or more bytes of UTF-8, and `CHR$(0)` writes nothing. To write any single byte, including 0 and the [VDU codes](../glossary.md#v) of `!GraphTask`, call the SWI `OS_WriteC`:

```fasterbasic
SYS "OS_WriteC", 12        ' VDU 12: clear the text window
SYS "OS_WriteC", 7         ' VDU 7: the bell
```

See also: [CHR$](04-conversion-and-bits.md#chr), [SYS](../riscos/01-sys.md#sys).

## Input

### INPUT

```
INPUT ["prompt" (; | ,)] variable [, variable ...]
```

`INPUT` writes the prompt, if there is one, and reads one line of typed text for each variable. The prompt is written exactly as given, and no `?` is added.

In this build, `INPUT` reads a number into a numeric variable, and a line of text into a string variable. A variable of integer type, such as `n%`, reads a whole number, and any other numeric variable reads a real one. A line that is not a number gives 0. To read text and convert it to a number, read a string and use `VAL`, as here:

```fasterbasic
INPUT "Your name: "; name$
INPUT "Your age: "; a$
age = VAL(a$)
PRINT name$; " will be "; age + 1; " next year"
```

A line can contain up to 1023 characters. At the end of the input, for example when input comes from a file that has been read to its end, the variable is set to the empty string, or to 0.

`INPUT #number, ...` reads from an open file, which this build cannot run.

Errors: `Expected comma after file number in INPUT`, `INPUT not allowed inside a WORKER (no I/O in isolated threads)`.

See also: [LINE INPUT](#line-input), [VAL](04-conversion-and-bits.md#val).

### LINE INPUT

```
LINE INPUT ["prompt" (; | ,)] variable$
```

`LINE INPUT` reads a whole line into a string variable, commas included. Write `LINE INPUT` in capitals.

```fasterbasic
LINE INPUT "Address: "; addr$
```

See also: [INPUT](#input).

### GINKEY

```
GINKEY()
```

`GINKEY` returns the code of a key that has been typed, without waiting, or 0 when no key is waiting. The source of the key depends on the [run target](../guide/03-running-programs.md#run-targets), which is the terminal or task window, `!GraphTask`'s window, or the game pane. Return gives 13. This function is the way to read single keys in this build. `GINKEY$` is another name for it.

```fasterbasic
PRINT "Press Q to stop"
DO
    k = GINKEY()
    IF k = ASC("q") OR k = ASC("Q") THEN EXIT DO
    WAIT_MS 20
LOOP
```

See also: [GKEYDOWN](../riscos/03-graphics.md#gkeydown).

### KBRAW

```
KBRAW on
```

With a value that is not 0, `KBRAW` puts the terminal into raw mode, in which each key is passed to the program immediately, without waiting for Return, and keys are not shown. `KBRAW 0` restores the normal mode. It applies when the program's input is a terminal, as in a task window.

```fasterbasic
KBRAW 1
PRINT "Press any key"
DO
    k = GINKEY()
    WAIT_MS 10
LOOP UNTIL k <> 0
KBRAW 0
PRINT "You pressed "; CHR$(k)
```

See also: [KBECHO](#kbecho), [GINKEY](#ginkey).

### KBECHO

```
KBECHO on
```

`KBECHO 0` stops the terminal from showing typed keys, and `KBECHO 1` starts it again. It applies when the program's input is a terminal.

```fasterbasic
KBECHO 0
LINE INPUT "Password: "; pw$
KBECHO 1
PRINT
```

See also: [KBRAW](#kbraw).

### KBFLUSH

```
KBFLUSH
KBCLEAR
```

`KBFLUSH`, also written `KBCLEAR`, discards keys that have been typed but not yet read by the runtime's keyboard functions. If there is nothing more to read, it returns immediately.

```fasterbasic
PRINT "Get ready..."
WAIT 2
KBFLUSH
PRINT "Go!"
```

See also: [GINKEY](#ginkey).

## The cursor and the screen

These statements write ANSI terminal codes. A task window obeys the cursor codes and ignores the colour codes, and the IDE's output pane obeys none of them. `!GraphTask` reads output as VDU codes, in which the codes' characters appear as text, so do not use these statements in programs that run there.

### LOCATE

```
LOCATE row [, column]
```

`LOCATE` moves the cursor. Rows and columns count from 0 at the top left. Without a column, the cursor moves to column 0.

```fasterbasic
PRINT CHR$(12);
LOCATE 5, 10
PRINT "Row 5, column 10"
```

See also: [CLS](#cls), [CURSOR_SAVE](#cursor_save).

### CLS

```
CLS
```

`CLS` resets the runtime's record of the cursor position to the top left. In this build it writes nothing, so it does not clear a task window. Use `PRINT CHR$(12);` to clear one.

```fasterbasic
CLS
PRINT CHR$(12);           ' clears a task window
```

See also: [LOCATE](#locate), [writing control codes](#writing-control-codes).

### COLOR

```
COLOR foreground [, background]
```

`COLOR` sets the text colour with an ANSI code. Colours 0 to 7 are the eight basic terminal colours, and 8 to 15 are their bright forms. The background is accepted and ignored. A task window ignores colour codes.

```fasterbasic
COLOR 2
PRINT "green in a terminal"
COLOR_RESET
```

See also: [COLOR_RESET](#color_reset), [PALETTE](../riscos/03-graphics.md#palette).

### COLOR_RESET

```
COLOR_RESET
```

`COLOR_RESET` writes the ANSI code that resets colours and styles.

```fasterbasic
COLOR 9
PRINT "bright red"
COLOR_RESET
PRINT "normal again"
```

See also: [COLOR](#color), [STYLE_RESET](#style_reset).

### STYLE_RESET

```
STYLE_RESET
```

`STYLE_RESET` writes the ANSI code that resets text styles.

```fasterbasic
STYLE_RESET
```

See also: [COLOR_RESET](#color_reset).

### CURSOR_HIDE

```
CURSOR_HIDE
```

`CURSOR_HIDE` writes the code that hides the cursor. A task window ignores it.

```fasterbasic
CURSOR_HIDE
FOR i = 1 TO 10
    PRINT CHR$(13); "Step "; i;
    WAIT_MS 200
NEXT i
CURSOR_SHOW
PRINT
```

See also: [CURSOR_SHOW](#cursor_show).

### CURSOR_SHOW

```
CURSOR_SHOW
```

`CURSOR_SHOW` writes the code that shows the cursor.

```fasterbasic
CURSOR_SHOW
```

See also: [CURSOR_HIDE](#cursor_hide).

### CURSOR_SAVE

```
CURSOR_SAVE
```

`CURSOR_SAVE` writes `ESC [ s`, which asks the terminal to remember the cursor's position. A task window ignores this code, because it understands only `ESC 7`.

```fasterbasic
CURSOR_SAVE
LOCATE 0, 60
PRINT "12:00";
CURSOR_RESTORE
```

See also: [CURSOR_RESTORE](#cursor_restore), [LOCATE](#locate).

### CURSOR_RESTORE

```
CURSOR_RESTORE
```

`CURSOR_RESTORE` writes `ESC [ u`, which returns the cursor to the position remembered by `CURSOR_SAVE`.

```fasterbasic
CURSOR_SAVE
LOCATE 20, 0
PRINT "Status: ready";
CURSOR_RESTORE
```

See also: [CURSOR_SAVE](#cursor_save).

### SCREEN_ALTERNATE

```
SCREEN_ALTERNATE
```

`SCREEN_ALTERNATE` writes the code that switches a terminal to its alternate screen. A task window ignores it.

```fasterbasic
SCREEN_ALTERNATE
PRINT "A full-screen view"
WAIT 2
SCREEN_MAIN
```

See also: [SCREEN_MAIN](#screen_main).

### SCREEN_MAIN

```
SCREEN_MAIN
```

`SCREEN_MAIN` writes the code that returns to the main screen.

```fasterbasic
SCREEN_MAIN
```

See also: [SCREEN_ALTERNATE](#screen_alternate).

## Pausing

### WAIT

```
WAIT seconds
```

`WAIT` pauses the program for a number of seconds, which may have a fraction. A value of 0 or less does not pause.

```fasterbasic
PRINT "Wait for it..."
WAIT 1.5
PRINT "Done"
```

`WAIT FRAMES n` is recognised, but cannot be run in this build. Use `VSYNC` in a loop to wait for frames.

See also: [WAIT_MS](#wait_ms), [SLEEP](#sleep), [VSYNC](../riscos/03-graphics.md#vsync).

### WAIT_MS

```
WAIT_MS milliseconds
```

`WAIT_MS` pauses the program for a number of milliseconds.

```fasterbasic
FOR i = 3 TO 1 STEP -1
    PRINT i
    WAIT_MS 500
NEXT i
```

See also: [WAIT](#wait), [SLEEP](#sleep).

### SLEEP

```
SLEEP [seconds]
```

`SLEEP` pauses for a number of seconds, as `WAIT` does. Without a value it does not pause.

```fasterbasic
SLEEP 2
PRINT "Two seconds later"
```

See also: [WAIT](#wait), [WAIT_MS](#wait_ms).

## Running commands

### SHELL

```
SHELL command$
SYSTEM command$
```

`SHELL` runs a RISC OS [* command](../glossary.md#s) through the SWI `OS_CLI`, and continues when it has finished. `SYSTEM` is another name for it. If the command fails, its error message is printed and the program continues.

```fasterbasic
SHELL "Set MyProg$Mode fast"
SHELL "Echo Hello from a command"
```

See also: [Files, commands and system variables](../riscos/02-files-and-commands.md).

## Ending the program

`END` ends the program immediately. See [END](../language/04-control-flow.md#end).

## Statements and functions this build cannot run

These console words are recognised by the compiler, but a program that uses one does not compile in this build. The error names the missing runtime routine.

| Word | Use instead |
|---|---|
| `INKEY`, `KBHIT`, `KBGET`, `KBPEEK`, `KBCODE`, `KBSPECIAL`, `KBMOD`, `KBCOUNT` | `GINKEY()` |
| `POS`, `ROW`, `CSRLIN` | Keep your own count of the cursor's position. |
| `SCREENWIDTH`, `SCREENHEIGHT` | `GSCREENWIDTH()`, `GSCREENHEIGHT()`, or the SWI `OS_ReadVduVariables`. |
| `TAB(n)` in `PRINT` | `SPACE$(n)` |
| `AT x, y` | `LOCATE` |
| `BOLD`, `ITALIC`, `UNDERLINE`, `BLINK`, `INVERSE`, `NORMAL` | No text styles. |
| `CURSOR_ON`, `CURSOR_OFF` | `CURSOR_SHOW`, `CURSOR_HIDE` |
| `FLUSH`, `BEGINPAINT`, `ENDPAINT` | Not needed, because output is flushed at each line. |

`WRCH` and `WRSTR` are recognised but compiled to nothing, so they write nothing. Use `SYS "OS_WriteC"` and `PRINT s$;` instead.

## See also

- [String functions](03-string-functions.md)
- [Graphics statements](../riscos/03-graphics.md)
- [Running programs](../guide/03-running-programs.md)

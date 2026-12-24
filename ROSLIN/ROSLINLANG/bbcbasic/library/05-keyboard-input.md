# Keyboard input

This chapter describes how a program reads the keyboard: `INPUT` and `INPUT LINE` read whole lines, `GET` and `GET$` wait for one key, and `INKEY` and `INKEY$` read a key with a time limit or test whether a key is held down. Reading the mouse is described in [the mouse](10-the-mouse.md), and reading files in [files](07-files.md).

In a `!BASIC` window, the keyboard belongs to the window, so keys reach the program while the window has the caret. In alone mode, the keyboard is the task window's typing, as [running programs](../guide/03-running-programs.md#the-keyboard-in-alone-mode) describes.

## Reading lines

### INPUT

```basic
INPUT [prompt] variable [, [prompt] variable ...]
```

`INPUT` reads values typed at the keyboard into variables. For each variable it needs, it reads a line with RISC OS's line editor, which shows what is typed and lets the user correct it with Delete, until Return ends the line.

The list may mix prompts and variables:

| Element | Effect |
|---|---|
| `"text"` | Prints the text as a prompt |
| `'`, `TAB(x)`, `SPC n` | Prints as in `PRINT` |
| a variable | Reads the next value into it |
| `,` or `;` | Separates elements |

Before reading a line, `INPUT` prints `?`, unless the variable follows a prompt directly with no comma or semicolon between them. So `INPUT "Name" n$` prints `Name`, while `INPUT "Name", n$` prints `Name?`.

A line may contain several values separated by commas. Each variable takes the next value from the line, and `INPUT` reads another line only when the current one is used up. A string value may be enclosed in quotation marks to include a comma. Spaces at the start of a value are skipped.

A numeric variable takes the value that `VAL` reads from the text, so a value that is not a number gives 0 rather than an error.

```basic
INPUT "Your name", name$
INPUT "Width and height: " w, h
INPUT "Age " age%
```

The line editor accepts at most 238 characters. Escape abandons the input and raises error 17, `Escape`.

Errors: 17, `Escape`; 55, `Invalid arithmetic operation`, when a value too large is read into an integer variable.

See also: [INPUT LINE](#input-line), [GET](#get), [INPUT#](07-files.md#input).

### INPUT LINE

```basic
INPUT LINE [prompt] variable$ [, ...]
LINE INPUT [prompt] variable$ [, ...]
```

`INPUT LINE` reads a whole line into each variable, exactly as it was typed. Spaces at the start, commas and quotation marks are all kept. `LINE INPUT` is the same statement. Prompts and `?` work as in `INPUT`.

```basic
INPUT LINE "Address: " addr$
```

See also: [INPUT](#input).

## Reading single keys

### GET

```basic
GET
```

`GET` waits until a key is pressed and returns its character code, from 0 to 255. It does not show the key on the screen.

```basic
PRINT "Press any key"
k% = GET
IF k% = 13 THEN PRINT "Return"
```

Keys that do not type a character, such as the cursor and function keys, return codes from &80 to &AF, as [keys and characters](../appendix/05-keys-and-characters.md#key-codes) lists.

`GET#` is not a form of `GET`. To read a byte from a file, use `BGET#`.

See also: [GET$](#get-1), [INKEY](#inkey).

### GET$

```basic
GET$
GET$#channel
```

`GET$` waits for a key, as `GET` does, and returns it as a string of one character. `GET$#` reads a line from a file instead, as [files](07-files.md#get) describes.

```basic
REPEAT
  a$ = GET$
UNTIL INSTR("YyNn", a$)
```

See also: [GET](#get).

### INKEY

```basic
INKEY(time)
INKEY(-key)
INKEY(-256)
```

`INKEY` reads a key without waiting indefinitely.

| Argument | Returns |
|---|---|
| 0 to 32767 | The code of the next key pressed within that many centiseconds, or -1 if none is pressed in time. `INKEY(0)` does not wait at all. |
| -1 to -255 | `TRUE` if the key with that negative INKEY number is currently held down, and `FALSE` if not |
| -256 | A number that identifies the operating system: &AA for RISC OS 5 |

The negative form tests the physical key, so it sees Shift, Ctrl and Alt, and keys held down together. It is the usual way for a game to read its controls. [Keys and characters](../appendix/05-keys-and-characters.md#inkey-numbers) lists the numbers. For example, -99 is the space bar, -26 the left arrow and -122 the right arrow.

```basic
REM wait up to two seconds for a key
k% = INKEY(200)
IF k% = -1 THEN PRINT "Too slow"

REM move while the arrow keys are held
IF INKEY(-26) THEN x% -= 4
IF INKEY(-122) THEN x% += 4
```

In a `!BASIC` window, held keys are seen only while the window has the caret.

See also: [INKEY$](#inkey-1), [GET](#get).

### INKEY$

```basic
INKEY$(time)
```

`INKEY$` works as `INKEY`, and returns the key as a string of one character, or the empty string if no key is pressed in time.

```basic
a$ = INKEY$(50)
IF a$ = "" THEN PRINT "No key"
```

See also: [INKEY](#inkey).

## The keyboard buffer

Keys typed while the program is busy wait in RISC OS's keyboard buffer, and `GET`, `INKEY` and `INPUT` read them in order. To discard keys typed earlier, empty the buffer before reading:

```basic
*FX 15,1
k% = GET
```

`ADVAL(-1)` returns the number of keys waiting in the buffer, as [system statements](12-system.md#adval) describes.

## Escape

Pressing Escape normally stops the program with error 17, `Escape`. A program can catch it with `ON ERROR`, as [errors](../language/09-errors.md#escape) describes.

## See also

- [Text output](04-text-output.md), for the prompts that `INPUT` prints.
- [The mouse](10-the-mouse.md), for reading the pointer and buttons.
- [Data statements](06-data.md), for values written in the program itself.

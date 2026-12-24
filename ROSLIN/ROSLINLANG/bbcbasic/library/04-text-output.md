# Text output

This chapter describes how a program writes text to the screen: `PRINT` with its separators and formatting, the number format `@%`, `TAB` and `SPC`, the functions `COUNT`, `POS` and `VPOS`, `WIDTH`, `CLS`, the cursor statements `ON` and `OFF`, and `VDU`, which sends bytes straight to the screen drivers. Colours are described in [screen modes and colours](08-screen-modes-and-colour.md), and output to files in [files](07-files.md).

All text output passes through RISC OS's VDU drivers, the part of the system that draws text and graphics on BASIC's screen. In a `!BASIC` window, the screen is the window. In alone mode, the text is also sent to the terminal or task window, as [running programs](../guide/03-running-programs.md#basic-a-program-with-no-window) describes.

## PRINT

### PRINT

```basic
PRINT [item] [separator item] ...
```

`PRINT` writes numbers and strings to the screen. It works through its items from left to right, and ends with a newline unless its last item is a semicolon.

| Item | Effect |
|---|---|
| a number | Writes the number in decimal, in the format that `@%` sets |
| a string | Writes the string unchanged |
| `;` | Writes nothing. The numbers after it are not padded. |
| `,` | Moves to the start of the next print zone, and pads the numbers after it |
| `'` | Writes a newline |
| `~` | Writes the numbers after it in hexadecimal, until the next `,` or `;` |
| `TAB(x)` | Moves to column `x` |
| `TAB(x, y)` | Moves the text cursor to column `x` of row `y` |
| `SPC n` | Writes `n` spaces |

At the start of a `PRINT`, numbers are padded on the left to the field width, which is 10 by default. A `;` turns the padding off, and a `,` turns it on again. Strings are never padded. A number whose text is longer than the field is written whole.

A print zone is a column as wide as the field width. `,` writes spaces up to the start of the next zone, measured by `COUNT`. When `COUNT` is already at the start of a zone, `,` writes nothing, so two numbers that each fill a zone are written with no space between them.

```basic
PRINT "Total"; total%
PRINT 1, 2, 3
PRINT "Name"; TAB(12); "Score"
PRINT ~255                 : REM prints FF in a field of 10
PRINT "Line one" ' "Line two"
PRINT "No newline after this ";
```

`PRINT` with no items writes a newline.

Errors: 55, `Invalid arithmetic operation`, when a real too large for an integer is printed in hexadecimal, or given to `TAB` or `SPC`.

See also: [@% format](#-format), [TAB](#tab), [VDU](#vdu), [PRINT#](07-files.md#print).

### TAB

```basic
TAB(x)
TAB(x, y)
```

`TAB` is used in `PRINT` and `INPUT` to place the text.

- `TAB(x)` moves to column `x`, counting from 0, as `COUNT` measures it. If the output is already past column `x`, it writes a newline first. It writes spaces, so it also works when the output is sent to a file or a printer.
- `TAB(x, y)` moves the text cursor to column `x` of row `y` of the screen or text window, counting from 0 at the top left. It sends the VDU code 31, and does not change `COUNT`.

```basic
PRINT TAB(20); "Right"
PRINT TAB(0, 0); "Top left"
```

See also: [SPC](#spc), [POS](#pos).

### SPC

```basic
SPC n
```

`SPC` is used in `PRINT` and `INPUT` to write `n` spaces. A negative `n` writes nothing.

```basic
PRINT "A"; SPC 5; "B"
```

See also: [TAB](#tab).

## The number format

### @% format

```basic
@% = number
@% = "format"
```

The resident integer `@%` controls how `PRINT` writes numbers, and how `STR$` writes them when its byte 3 is not 0. Its four bytes are:

| Byte | Bits | Meaning |
|---|---|---|
| 0 | 0 to 7 | The field width, used to pad numbers and to place print zones |
| 1 | 8 to 15 | The number of digits |
| 2 | 16 to 22 | The format: 0 for G, 1 for E, 2 for F |
| 2 | 23 | The decimal point: clear for `.`, set for `,` |
| 3 | 24 to 31 | When not 0, `STR$` uses this format too |

The three formats are:

| Format | Digits mean | Example with 3 digits |
|---|---|---|
| G, general | Significant digits. The number is written plainly when that fits, and with an exponent otherwise. | `3.14`, `1.23E4` |
| E, exponent | Significant digits, always with an exponent | `3.14E0`, `1.23E4` |
| F, fixed | Digits after the decimal point | `3.142` |

The default is `&0000090A`: G format, 9 digits, field width 10. More than 17 digits are not meaningful, because a real holds about 17.

`@%` can also be set from a string, which names only the parts to change:

| String | Effect |
|---|---|
| `"G10.9"` | G format, field width 10, 9 digits, which is the default |
| `"F10.2"` | F format, field width 10, 2 decimal places |
| `"E12.4"` | E format, field width 12, 4 digits |
| `"+F10.2"` | As `"F10.2"`, and `STR$` uses it too |
| `"10"` | Only the field width |
| `".5"` | Only the number of digits |
| `","` | A comma as the decimal point |

Any string form without `+` makes `STR$` return to its own format.

```basic
@% = "F10.2"
PRINT 3.14159, 2           : REM prints      3.14      2.00
@% = &90A                  : REM back to the default
```

`LVAR` shows `@%` in its string form. `HELP @` summarises the forms.

See also: [PRINT](#print), [STR$](03-string-functions.md#str).

## Where the text is

### COUNT

```basic
COUNT
```

`COUNT` returns the number of characters that `PRINT` has written since the last newline it wrote. It counts every byte, spaces and control codes included. Output from `VDU` and `*` commands does not change it. `CLS`, `CLG` and `MODE` set it to 0.

```basic
PRINT "abc"; : PRINT COUNT       : REM prints abc and 3
```

See also: [POS](#pos), [WIDTH](#width).

### POS

```basic
POS
```

`POS` returns the column of the text cursor, counting from 0 at the left of the text window, as the VDU drivers report it.

```basic
IF POS > 70 THEN PRINT
```

See also: [VPOS](#vpos), [COUNT](#count).

### VPOS

```basic
VPOS
```

`VPOS` returns the row of the text cursor, counting from 0 at the top of the text window.

```basic
row% = VPOS : PRINT TAB(0, row% + 1); "Below"
```

See also: [POS](#pos).

### WIDTH

```basic
WIDTH n
WIDTH
```

The statement `WIDTH n` makes `PRINT` start a new line before it writes a character when `COUNT` has reached `n`, so that no line of its output is longer than `n` characters. `WIDTH 0`, the starting setting, turns this off.

As a function, `WIDTH` returns the width last set, or 0.

```basic
WIDTH 40
PRINT STRING$(100, "*")    : REM written as lines of 40
WIDTH 0
```

See also: [COUNT](#count).

## The screen and the cursor

### CLS

```basic
CLS
```

`CLS` clears the text window to the text background colour, moves the text cursor to its top left and sets `COUNT` to 0. It is the same as `VDU 12`, except that `VDU 12` does not change `COUNT`.

See also: [CLG](08-screen-modes-and-colour.md#clg), [MODE](08-screen-modes-and-colour.md#mode).

### OFF

```basic
OFF
```

`OFF` hides the text cursor. It sends `VDU 23,1,0;0;0;0;`.

See also: [ON](#on).

### ON

```basic
ON
```

`ON`, used as a statement on its own, shows the text cursor again. It sends `VDU 23,1,1;0;0;0;`. `ON` followed by an expression is a different statement, described in [control flow](../language/06-control-flow.md#on).

See also: [OFF](#off).

## VDU

### VDU

```basic
VDU value [, value | ; value | ...] [;] [|]
```

`VDU` sends bytes straight to the VDU drivers. Each value is sent as one byte, its low eight bits. A value followed by `;` is sent as two bytes, low byte first, which is how the drivers receive coordinates. A `|` sends nine zero bytes, which completes any VDU sequence in progress.

```basic
VDU 7                       : REM the bell
VDU 22, 28                  : REM the same as MODE 28
VDU 25, 4, 100; 100;        : REM the same as MOVE 100,100
VDU 23, 1, 0|               : REM hide the cursor
```

[The screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-codes) lists what each code does.

As a function, `VDU n` returns the value of VDU variable `n`, which describes the current screen mode and the graphics and text windows. For example, `VDU 11` is the largest x coordinate in pixels. [The screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-variables) lists the variables.

```basic
PRINT "The screen is "; VDU 11 + 1; " pixels wide"
```

See also: [PRINT](#print), [PLOT](09-drawing.md#plot).

## See also

- [Keyboard input](05-keyboard-input.md), for `INPUT`, which shares `PRINT`'s prompts.
- [Screen modes and colours](08-screen-modes-and-colour.md), for `MODE`, `COLOUR` and text windows.
- [Files](07-files.md), for writing to files with `PRINT#` and `BPUT#`.

# Screen modes and colours

BASIC draws on a screen whose size, number of colours and text grid are set by its screen mode. This chapter describes how a program chooses a mode with `MODE`, clears the screen with `CLG`, and chooses colours for text and graphics with `COLOUR`, `GCOL` and `TINT`. Drawing is described in [drawing](09-drawing.md), and text output in [text output](04-text-output.md).

## Screen modes

A screen mode has:

- a size in pixels, such as 640 by 480;
- a colour depth: 2, 4, 16 or 256 colours, or 16 million;
- a text grid, such as 80 columns by 60 rows of 8 by 8 pixel characters;
- eigen factors, which give the number of [OS units](../glossary.md#o) in a pixel. Most modes have 2 OS units to a pixel in each direction, so a screen of 640 by 480 pixels is 1280 by 960 OS units.

In a `!BASIC` window, the engine starts with a screen of 640 by 480 pixels in 16 million colours, with an 80 by 60 text grid. The window changes its shape to fit whenever the program changes mode. The largest screen is 1920 by 1200 pixels.

[The screen and VDU codes](../riscos/07-the-screen-and-vdu.md#numbered-screen-modes) lists the numbered modes.

### MODE

```basic
MODE number
MODE width, height, bpp [, rate]
MODE width, height, flags, colours, log2bpp [, rate]
MODE
```

`MODE` changes the screen mode. It clears the screen, resets the text and graphics windows, the colours, the palette and the graphics origin, moves the cursors to their home positions and sets `COUNT` to 0.

| Form | Meaning |
|---|---|
| `MODE n` | The numbered mode `n`, from 0 to 53. Mode 28 is 640 by 480 in 256 colours. |
| `MODE w, h, bpp` | A mode `w` by `h` pixels with `bpp` bits for each pixel |
| `MODE w, h, flags, colours, log2bpp` | A mode with explicit mode flags, number of colours less one, and depth as a power of two |

`bpp` may be 1 (2 colours), 2 (4 colours), 4 (16 colours), 6 (256 colours with the old fixed palette), 8 (256 colours with a full palette) or 32 (16 million colours). The optional `rate` is the frame rate in hertz, passed on to the operating system.

A number of 256 or more is taken as the address of a mode selector block, as RISC OS's `OS_ScreenMode` uses.

As a function, `MODE` returns the current mode: its number for a numbered mode, or the address of its mode selector otherwise.

```basic
MODE 28                       : REM 640 x 480, 256 colours
MODE 1024, 768, 32            : REM 1024 x 768, 16 million colours
PRINT MODE
```

Errors:

| Error | Cause |
|---|---|
| 25, `Bad MODE` | A mode that does not exist |
| 53, `Bad screen depth` | A `bpp` that is not one of the values above |
| &1ED, `Screen mode not available` | A size larger than 1920 by 1200, or a depth the screen cannot show, such as 16 bits for each pixel |
| &1E7, `OS_ScreenMode 15 is not implemented` | A mode given as a string |

See also: [CLS](04-text-output.md#cls), [CLG](#clg), [VDU](04-text-output.md#vdu).

### CLG

```basic
CLG
```

`CLG` clears the graphics window to the graphics background colour, and sets `COUNT` to 0. It is the same as `VDU 16`.

```basic
GCOL 128 + 4 : CLG            : REM clear to colour 4
```

See also: [CLS](04-text-output.md#cls), [GCOL](#gcol).

## Colours

RISC OS has two ways to specify a colour:

- **A colour number**, as in `COLOUR 3` or `GCOL 2`. In a mode with 2, 4, 16 or 256 colours, a colour number picks an entry of the mode's palette. The default 16-colour palette is: 0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 magenta, 6 cyan, 7 white, and 8 to 15 the same colours flashing.
- **Red, green and blue amounts**, each from 0 to 255, as in `GCOL 255, 128, 0`. BASIC asks RISC OS's ColourTrans module for the nearest colour the mode can show. This form works in every mode, including 16 million colours, and is recommended for new programs.

Text and graphics each have their own foreground and background colours.

### COLOUR

```basic
COLOUR c
COLOUR c TINT t
COLOUR [OF] r, g, b
COLOUR ON r, g, b
COLOUR OF c ON c2
COLOUR n, r, g, b
COLOUR n, physical
```

`COLOUR` sets the colours that text is written in. `COLOR` is accepted as the same keyword.

| Form | Effect |
|---|---|
| `COLOUR c` | Text foreground to colour number `c`. Adding 128 sets the background instead, as in `COLOUR 128+4`. |
| `COLOUR c TINT t` | As `COLOUR c`, with tint `t` in a 256-colour mode |
| `COLOUR r, g, b` or `COLOUR OF r, g, b` | Text foreground to the nearest colour to red `r`, green `g` and blue `b` |
| `COLOUR ON r, g, b` | Text background to the nearest colour to `r`, `g`, `b` |
| `COLOUR OF c ON c2` | Foreground to colour number `c` and background to `c2` |
| `COLOUR n, r, g, b` | Changes palette entry `n` to the colour `r`, `g`, `b` |
| `COLOUR n, physical` | Changes palette entry `n` to the old fixed colour `physical`, from 0 to 15 |

```basic
COLOUR 255, 255, 0            : REM yellow text
COLOUR ON 0, 0, 128           : REM on dark blue
CLS                           : REM clear to the background
PRINT "Warning"
```

A palette change with `COLOUR n, ...` affects everything already drawn in colour `n`, in modes of 256 colours or fewer.

See also: [GCOL](#gcol), [TINT](#tint).

### GCOL

```basic
GCOL c
GCOL action, c
GCOL [action,] c TINT t
GCOL r, g, b
GCOL action, r, g, b
GCOL OF [action,] r, g, b
GCOL ON [action,] r, g, b
GCOL OF [action,] c ON [action,] c2
```

`GCOL` sets the colour and the plotting action for graphics. Its forms match those of `COLOUR`: a colour number, adding 128 for the background, or red, green and blue amounts. `OF` sets the foreground and `ON` the background.

The plotting action determines how the colour is combined with what is already on the screen:

| Action | Effect |
|---|---|
| 0 | Store the colour |
| 1 | OR the colour with the screen |
| 2 | AND the colour with the screen |
| 3 | Exclusive-OR the colour with the screen |
| 4 | Invert the screen, ignoring the colour |
| 5 | Leave the screen unchanged |
| 6 | AND the screen with the inverse of the colour |
| 7 | OR the screen with the inverse of the colour |

Exclusive-OR, action 3, is useful for drawing something that is later removed by drawing it again in the same place.

```basic
GCOL 0, 255, 0                : REM green lines and fills
RECTANGLE FILL 100, 100, 400, 300
GCOL 3, 7 : LINE 0, 0, 1279, 959   : REM a line that can be undrawn
```

See also: [COLOUR](#colour), [CLG](#clg).

### TINT

```basic
TINT kind, t
TINT(x, y)
```

In a 256-colour mode with the old fixed palette, each colour number from 0 to 63 has four tints, which make it lighter. The tint is 0, 64, 128 or 192.

The statement `TINT kind, t` sets the tint of one of the four colours:

| `kind` | Colour |
|---|---|
| 0 | Text foreground |
| 1 | Text background |
| 2 | Graphics foreground |
| 3 | Graphics background |

`COLOUR c TINT t` and `GCOL c TINT t` set a colour and its tint together.

As a function, `TINT(x, y)` returns the tint of the pixel at the point (`x`, `y`), in OS units.

```basic
MODE 13
GCOL 2 TINT 192
RECTANGLE FILL 0, 0, 200, 200
PRINT TINT(100, 100)
```

See also: [POINT(](09-drawing.md#point-1), [GCOL](#gcol).

## Reading the screen

- `POINT(x, y)` returns the colour number of the pixel at (`x`, `y`). [Drawing](09-drawing.md#point-1) describes it.
- `VDU n` returns VDU variable `n`, which describes the current mode. `VDU 11` and `VDU 12` are the largest x and y in pixels, `VDU 3` is the number of colours less one, and `VDU 9` is the depth as a power of two. [The screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-variables) lists them.

```basic
PRINT "Mode: "; VDU 11 + 1; " x "; VDU 12 + 1; " pixels, "; VDU 3 + 1; " colours"
```

## Windows on the screen

RISC OS can confine text and graphics to rectangles of the screen, called the text window and the graphics window. They are set with VDU codes:

| Code | Effect |
|---|---|
| `VDU 28, left, bottom, right, top` | Sets the text window, in character positions |
| `VDU 24, left; bottom; right; top;` | Sets the graphics window, in OS units |
| `VDU 26` | Restores both windows to the whole screen |

`CLS` and `CLG` clear only their window, and output outside it is not drawn.

```basic
VDU 28, 0, 59, 79, 50         : REM text in the bottom ten rows
VDU 24, 0; 200; 1279; 959;    : REM graphics above them
```

## See also

- [Drawing](09-drawing.md), for the statements that draw with these colours.
- [The screen and VDU codes](../riscos/07-the-screen-and-vdu.md), for every VDU code and variable.
- [Text output](04-text-output.md), for `CLS`, `VDU` and the text cursor.

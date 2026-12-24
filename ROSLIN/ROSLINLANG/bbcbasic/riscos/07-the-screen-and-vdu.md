# The screen and VDU codes

BASIC's text and graphics pass through RISC OS's VDU drivers, the part of the system that maintains the screen, its mode, its windows, its colours and its cursors, and draws on it. Every `PRINT`, `PLOT` or `COLOUR` becomes a stream of bytes, the VDU codes, which the drivers obey. This chapter lists the VDU codes, the VDU variables that describe the screen, and the numbered screen modes, and describes how the engine's screen reaches the `!BASIC` window.

## The engine's screen

The engine keeps BASIC's screen in its own memory, as a RISC OS machine keeps its display. In a `!BASIC` window:

- The screen starts at 640 by 480 pixels in 16 million colours. A program can choose any mode up to 1920 by 1200 pixels, in 2, 4, 16 or 256 colours or 16 million. Modes of 16 bits for each pixel are not available.
- The window shows the whole screen, scaled to the window's size by repeating or dropping pixels. The window takes the screen's shape when the mode changes.
- The engine checks the screen 50 times a second and redraws the window when the screen has changed.
- A program that runs alone still has a screen in memory, but it is not shown.

The window's menu can save the screen as a picture and print it. The engine prints the screen as a single 32-bit sprite at 90 dots per inch, on one page.

## VDU codes

`VDU` sends codes directly, and `PRINT CHR$` and `*FX` statements reach the same drivers. Codes 32 to 126 and 128 to 255 are printed as characters. The codes below 32, and 127, are commands. Each takes the number of further bytes shown.

| Code | Bytes after | Effect |
|---|---|---|
| 0 | 0 | Does nothing |
| 1 | 1 | Sends the next byte to the printer only |
| 2 | 0 | Starts sending output to the printer as well |
| 3 | 0 | Stops sending output to the printer |
| 4 | 0 | Writes text at the text cursor |
| 5 | 0 | Writes text at the graphics cursor |
| 6 | 0 | Turns the VDU drivers on |
| 7 | 0 | Sounds the bell |
| 8 | 0 | Moves the text cursor back one character |
| 9 | 0 | Moves the text cursor forward one character |
| 10 | 0 | Moves the text cursor down one line |
| 11 | 0 | Moves the text cursor up one line |
| 12 | 0 | Clears the text window, as `CLS` |
| 13 | 0 | Moves the text cursor to the start of the line |
| 14 | 0 | Turns paged mode on: output stops after each screenful until Shift is pressed |
| 15 | 0 | Turns paged mode off |
| 16 | 0 | Clears the graphics window, as `CLG` |
| 17 | 1 | Sets a text colour, as `COLOUR` |
| 18 | 2 | Sets a graphics action and colour, as `GCOL` |
| 19 | 5 | Sets a palette entry: logical colour, physical colour or 16, red, green, blue |
| 20 | 0 | Restores the default colours and palette |
| 21 | 0 | Turns the VDU drivers off until code 6 |
| 22 | 1 | Changes the screen mode, as `MODE` |
| 23 | 9 | Many purposes: defines characters and sets cursor and other options |
| 24 | 8 | Sets the graphics window: left; bottom; right; top; in OS units |
| 25 | 5 | Plots, as `PLOT`: code, x; y; |
| 26 | 0 | Restores the default text and graphics windows |
| 27 | 0 | Does nothing |
| 28 | 4 | Sets the text window: left, bottom, right, top, in characters |
| 29 | 4 | Sets the graphics origin: x; y;, as `ORIGIN` |
| 30 | 0 | Moves the text cursor to the top left of the text window |
| 31 | 2 | Moves the text cursor to column x, row y, as `TAB(x,y)` |
| 127 | 0 | Deletes the character before the text cursor |

In `VDU`, a value followed by `;` is sent as two bytes, low byte first, as codes 24, 25 and 29 need.

### VDU 23

| Sequence | Effect |
|---|---|
| `VDU 23, 1, 0;0;0;0;` | Hides the text cursor, as `OFF` |
| `VDU 23, 1, 1;0;0;0;` | Shows the text cursor, as `ON` |
| `VDU 23, 17, kind, tint, 0;0;0;` | Sets a tint, as `TINT` |
| `VDU 23, c, b1, b2, b3, b4, b5, b6, b7, b8` | Defines the shape of character `c`, from 32 to 255, as eight rows of eight bits |

```basic
VDU 23, 240, &18, &3C, &7E, &FF, &FF, &7E, &3C, &18   : REM a diamond
PRINT CHR$ 240
```

See also: [VDU](../library/04-text-output.md#vdu).

## VDU variables

`VDU n` in an expression returns VDU variable `n`, and `SYS "OS_ReadVduVariables"` reads several at once. Variables 0 to 12 describe the current mode:

| Number | Name | Meaning |
|---|---|---|
| 0 | ModeFlags | The mode's flags |
| 1 | ScrRCol | The last text column |
| 2 | ScrBRow | The last text row |
| 3 | NColour | The number of colours less one, or -1 for 16 million |
| 4 | XEigFactor | OS units to a pixel across, as a power of two |
| 5 | YEigFactor | OS units to a pixel up, as a power of two |
| 6 | LineLength | Bytes in each row of pixels |
| 7 | ScreenSize | Bytes in the screen |
| 8 | YShftFactor | Kept for old programs |
| 9 | Log2BPP | Bits for each pixel, as a power of two |
| 10 | Log2BPC | Bits for each character's width, as a power of two |
| 11 | XWindLimit | The largest x coordinate, in pixels |
| 12 | YWindLimit | The largest y coordinate, in pixels |

The others describe the windows, cursors and colours:

| Number | Meaning |
|---|---|
| 128 to 131 | The graphics window: left, bottom, right, top, in pixels |
| 132 to 135 | The text window: left, bottom, right, top, in characters |
| 136, 137 | The graphics origin, in OS units |
| 138, 139 | The graphics cursor, in OS units |
| 140 to 143 | The two previous graphics cursor positions |
| 144, 145 | The graphics cursor, in pixels |
| 148 | The address of the screen memory that output goes to |
| 149 | The address of the screen memory shown |
| 150 | The total size of the screen memory |
| 151, 152 | The graphics foreground and background actions |
| 153, 154 | The graphics foreground and background colours |
| 155, 156 | The text foreground and background colours |
| 157 to 160 | The tints of the four colours |
| 161 | The highest numbered mode, 53 |
| 162 to 165 | The size and spacing of graphics characters, in pixels |
| 167 to 170 | The size and spacing of text characters, in pixels |
| 256, 257 | The width and height of the text window, in characters |

```basic
PRINT "Pixels: "; VDU 11 + 1; " x "; VDU 12 + 1
PRINT "Text: "; VDU 1 + 1; " x "; VDU 2 + 1
PRINT "OS units to a pixel: "; 1 << VDU 4
```

## Numbered screen modes

The numbered modes are those of RISC OS. Each has the size, colours and text grid below, and eigen factors that determine its OS units. A pixel is 2 to the power of the eigen factor OS units.

| Mode | Pixels | Colours | Text | Eigen x, y |
|---|---|---|---|---|
| 0 | 640 × 256 | 2 | 80 × 32 | 1, 2 |
| 1 | 320 × 256 | 4 | 40 × 32 | 2, 2 |
| 2 | 160 × 256 | 16 | 20 × 32 | 3, 2 |
| 3 | 640 × 250 | 2 | 80 × 25 | 1, 2 |
| 4 | 320 × 256 | 2 | 40 × 32 | 2, 2 |
| 5 | 160 × 256 | 4 | 20 × 32 | 3, 2 |
| 6 | 320 × 250 | 2 | 40 × 25 | 2, 2 |
| 7 | 800 × 600, teletext | teletext | 40 × 25 | |
| 8 | 640 × 256 | 4 | 80 × 32 | 1, 2 |
| 9 | 320 × 256 | 16 | 40 × 32 | 2, 2 |
| 10 | 160 × 256 | 256 | 20 × 32 | 3, 2 |
| 11 | 640 × 250 | 4 | 80 × 25 | 1, 2 |
| 12 | 640 × 256 | 16 | 80 × 32 | 1, 2 |
| 13 | 320 × 256 | 256 | 40 × 32 | 2, 2 |
| 14 | 640 × 250 | 16 | 80 × 25 | 1, 2 |
| 15 | 640 × 256 | 256 | 80 × 32 | 1, 2 |
| 16 | 1056 × 256 | 16 | 132 × 32 | 1, 2 |
| 17 | 1056 × 250 | 16 | 132 × 25 | 1, 2 |
| 18 | 640 × 512 | 2 | 80 × 64 | 1, 1 |
| 19 | 640 × 512 | 4 | 80 × 64 | 1, 1 |
| 20 | 640 × 512 | 16 | 80 × 64 | 1, 1 |
| 21 | 640 × 512 | 256 | 80 × 64 | 1, 1 |
| 22 | 768 × 288 | 16 | 96 × 36 | 0, 1 |
| 23 | 1152 × 896 | 2 | 144 × 56 | 1, 1 |
| 24 | 1056 × 256 | 256 | 132 × 32 | 1, 2 |
| 25 | 640 × 480 | 2 | 80 × 60 | 1, 1 |
| 26 | 640 × 480 | 4 | 80 × 60 | 1, 1 |
| 27 | 640 × 480 | 16 | 80 × 60 | 1, 1 |
| 28 | 640 × 480 | 256 | 80 × 60 | 1, 1 |
| 29 | 800 × 600 | 2 | 100 × 75 | 1, 1 |
| 30 | 800 × 600 | 4 | 100 × 75 | 1, 1 |
| 31 | 800 × 600 | 16 | 100 × 75 | 1, 1 |
| 32 | 800 × 600 | 256 | 100 × 75 | 1, 1 |
| 33 | 768 × 288 | 2 | 96 × 36 | 1, 2 |
| 34 | 768 × 288 | 4 | 96 × 36 | 1, 2 |
| 35 | 768 × 288 | 16 | 96 × 36 | 1, 2 |
| 36 | 768 × 288 | 256 | 96 × 36 | 1, 2 |
| 37 | 896 × 352 | 2 | 112 × 44 | 1, 2 |
| 38 | 896 × 352 | 4 | 112 × 44 | 1, 2 |
| 39 | 896 × 352 | 16 | 112 × 44 | 1, 2 |
| 40 | 896 × 352 | 256 | 112 × 44 | 1, 2 |
| 41 | 640 × 352 | 2 | 80 × 44 | 1, 2 |
| 42 | 640 × 352 | 4 | 80 × 44 | 1, 2 |
| 43 | 640 × 352 | 16 | 80 × 44 | 1, 2 |
| 44 | 640 × 200 | 2 | 80 × 25 | 1, 2 |
| 45 | 640 × 200 | 4 | 80 × 25 | 1, 2 |
| 46 | 640 × 200 | 16 | 80 × 25 | 1, 2 |
| 47 | 360 × 480 | 256 | 45 × 60 | 2, 2 |
| 48 | 320 × 480 | 16 | 40 × 60 | 2, 1 |
| 49 | 320 × 480 | 256 | 40 × 60 | 2, 1 |
| 50 | 320 × 240 | 2 | 40 × 30 | 2, 2 |
| 51 | 320 × 240 | 4 | 40 × 30 | 2, 2 |
| 52 | 320 × 240 | 16 | 40 × 30 | 2, 2 |
| 53 | 320 × 240 | 256 | 40 × 30 | 2, 2 |

The 256-colour numbered modes use the old fixed palette of 64 colours with four tints, as [screen modes and colours](../library/08-screen-modes-and-colour.md#tint) describes. Mode 7 is the teletext mode, with its own character set and control codes. It is shown on a screen of 800 by 600 pixels.

A mode given by size and depth, as `MODE 1024,768,32`, may be any size up to 1920 by 1200 pixels.

## Sprites and fonts

The engine includes RISC OS's sprite and font modules, so programs that use sprites and outline fonts work as on RISC OS:

- `OS_SpriteOp` and the `*S` commands load, create, plot and save sprites, RISC OS's bitmap images. `*ScreenSave` saves the screen as a sprite file.
- `Font_FindFont`, `Font_Paint` and the other `Font_` SWIs draw text in outline fonts. The engine has RISC OS's ROM fonts.
- `ColourTrans_` SWIs choose colours and translate between modes.

## See also

- [Text output](../library/04-text-output.md), for `VDU` and `PRINT`.
- [Screen modes and colours](../library/08-screen-modes-and-colour.md), for `MODE` and the colour statements.
- [Drawing](../library/09-drawing.md), for `PLOT` and the shapes.

# Drawing

BBC BASIC draws lines, shapes and filled areas with its graphics statements, in the colour and plotting action that `GCOL` sets. This chapter describes the coordinate system, the graphics cursor, and the statements `ORIGIN`, `MOVE`, `DRAW`, `LINE`, `POINT`, `CIRCLE`, `ELLIPSE`, `RECTANGLE`, `FILL` and `PLOT`, and the function `POINT(`. Choosing colours and modes is described in [screen modes and colours](08-screen-modes-and-colour.md).

## Coordinates

Graphics positions are given in OS units, RISC OS's device-independent measure. The origin (0,0) is at the bottom left of the screen, x grows to the right and y grows upwards. In most modes a pixel is 2 OS units wide and 2 high, so a screen of 640 by 480 pixels is 1280 by 960 OS units. `VDU 4` and `VDU 5` read the eigen factors that give the size of a pixel, as [the screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-variables) describes.

All coordinates are integers. A real is truncated. Points outside the graphics window are not drawn, and drawing to them is not an error.

### The graphics cursor

BASIC keeps a graphics cursor, the position of the last point visited. `MOVE` sets it without drawing, and every drawing statement leaves it at the last point it used. Many shapes are drawn between the cursor and the point given, or between the last two points visited.

### ORIGIN

```basic
ORIGIN x, y
```

`ORIGIN` moves the graphics origin to (`x`, `y`), given in OS units from the bottom left of the screen. Later coordinates are measured from the new origin. It is the same as `VDU 29, x; y;`.

```basic
ORIGIN 640, 480               : REM (0,0) at the centre of a 1280 x 960 screen
CIRCLE 0, 0, 200
```

See also: [MOVE](#move).

## Lines and points

### MOVE

```basic
MOVE x, y
MOVE BY dx, dy
```

`MOVE` moves the graphics cursor to (`x`, `y`) without drawing. `MOVE BY` moves it by (`dx`, `dy`) from its current position.

```basic
MOVE 100, 100
```

See also: [DRAW](#draw).

### DRAW

```basic
DRAW x, y
DRAW BY dx, dy
```

`DRAW` draws a line from the graphics cursor to (`x`, `y`), which becomes the new cursor position. `DRAW BY` draws to the point (`dx`, `dy`) away from the cursor.

```basic
MOVE 100, 100
DRAW 500, 100 : DRAW 300, 400 : DRAW 100, 100     : REM a triangle
DRAW BY 200, 0
```

`BY` is not a keyword. After `MOVE`, `DRAW`, `POINT` and `FILL`, BASIC treats the letters `BY` as the relative form, so a variable whose name starts with `BY` cannot be the first coordinate.

See also: [MOVE](#move), [LINE](#line).

### LINE

```basic
LINE x1, y1, x2, y2
```

`LINE` draws a line from (`x1`, `y1`) to (`x2`, `y2`). It is the same as `MOVE x1,y1 : DRAW x2,y2`.

```basic
LINE 0, 0, 1279, 959
```

`LINE INPUT` is a different statement, described in [keyboard input](05-keyboard-input.md#input-line).

See also: [DRAW](#draw).

### POINT

```basic
POINT x, y
POINT BY dx, dy
POINT TO x, y
```

The statement `POINT` plots a single point at (`x`, `y`), or at (`dx`, `dy`) from the graphics cursor with `POINT BY`. `POINT TO` moves the mouse pointer instead, as [the mouse](10-the-mouse.md#point-to) describes.

```basic
FOR i% = 0 TO 1000 : POINT RND(1280), RND(960) : NEXT
```

See also: [POINT(](#point-1).

### POINT(

```basic
POINT(x, y)
```

The function `POINT(` returns the colour number of the pixel at (`x`, `y`). It returns -1 for a point outside the graphics window. In a mode of 16 million colours the number is the pixel's colour value.

```basic
IF POINT(x%, y%) <> 0 THEN PRINT "Something is there"
```

See also: [TINT](08-screen-modes-and-colour.md#tint).

## Shapes

### CIRCLE

```basic
CIRCLE x, y, radius
CIRCLE FILL x, y, radius
```

`CIRCLE` draws the outline of a circle with centre (`x`, `y`) and the given radius, in OS units. `CIRCLE FILL` draws a filled circle.

```basic
GCOL 255, 0, 0
CIRCLE FILL 640, 480, 150
```

See also: [ELLIPSE](#ellipse).

### ELLIPSE

```basic
ELLIPSE x, y, a, b [, angle]
ELLIPSE FILL x, y, a, b [, angle]
```

`ELLIPSE` draws the outline of an ellipse with centre (`x`, `y`), horizontal semi-axis `a` and vertical semi-axis `b`. With `angle`, given in radians, the ellipse is turned anticlockwise by that angle. `ELLIPSE FILL` draws a filled ellipse.

```basic
ELLIPSE 640, 480, 300, 100
ELLIPSE FILL 640, 480, 300, 100, PI/6
```

Errors: 55, `Invalid arithmetic operation`, for an ellipse with an angle whose axes are both 0.

See also: [CIRCLE](#circle).

### RECTANGLE

```basic
RECTANGLE x, y, width [, height]
RECTANGLE FILL x, y, width [, height]
RECTANGLE x, y, width [, height] TO x2, y2
RECTANGLE FILL x, y, width [, height] TO x2, y2
```

`RECTANGLE` draws the outline of a rectangle whose bottom left corner is (`x`, `y`), and `RECTANGLE FILL` draws it filled. A missing height is taken to be the width, which gives a square.

With `TO`, the statement copies the rectangular area of the screen to (`x2`, `y2`) instead of drawing. `RECTANGLE ... TO` copies it and leaves the original, whereas `RECTANGLE FILL ... TO` moves it, clearing the original area to the background colour.

```basic
RECTANGLE 100, 100, 400, 200
RECTANGLE FILL 600, 100, 150          : REM a filled square
RECTANGLE 100, 100, 400, 200 TO 100, 500   : REM copy the area upwards
```

See also: [CIRCLE](#circle).

### FILL

```basic
FILL x, y
FILL BY dx, dy
```

`FILL` flood-fills an area in the graphics foreground colour. Starting at (`x`, `y`), it colours every connected point that is in the graphics background colour, up to the boundary of other colours.

```basic
GCOL 0, 0, 0 : CLG
GCOL 255, 255, 255 : CIRCLE 640, 480, 200
GCOL 0, 0, 255 : FILL 640, 480
```

See also: [GCOL](08-screen-modes-and-colour.md#gcol).

## PLOT

### PLOT

```basic
PLOT code, x, y
```

`PLOT` is the general drawing statement. Every other drawing statement is a form of it. The code chooses what to draw and how, and (`x`, `y`) is the point. It is the same as `VDU 25, code, x; y;`.

The code is made of a shape, a group of eight, and a variant, the low three bits:

| Variant | Meaning |
|---|---|
| 0 | Move relative to the cursor, without drawing |
| 1 | Draw relative, in the foreground colour |
| 2 | Draw relative, in the inverse colour |
| 3 | Draw relative, in the background colour |
| 4 | Move to the absolute point, without drawing |
| 5 | Draw to the absolute point, in the foreground colour |
| 6 | Draw absolute, in the inverse colour |
| 7 | Draw absolute, in the background colour |

| Codes | Shape |
|---|---|
| 0 to 7 | A solid line from the cursor |
| 8 to 15 | A solid line without its last point |
| 16 to 63 | Dotted and dashed lines |
| 64 to 71 | A single point |
| 72 to 79 | Fill a line sideways to the left and right of the point |
| 80 to 87 | A filled triangle with the last two points visited |
| 88 to 95 | Fill a line sideways to the right |
| 96 to 103 | A filled rectangle with the last point visited as the other corner |
| 104 to 111 | Fill a line sideways to the left and right up to the foreground colour |
| 112 to 119 | A filled parallelogram with the last two points visited |
| 120 to 127 | Fill a line sideways to the right up to the foreground colour |
| 128 to 135 | Flood fill up to a colour other than the background |
| 136 to 143 | Flood fill up to the foreground colour |
| 144 to 151 | A circle outline, centred on the last point visited, through this point |
| 152 to 159 | A filled circle, as above |
| 160 to 167 | A circular arc |
| 168 to 175 | A segment of a circle |
| 176 to 183 | A sector of a circle |
| 184 to 191 | Copy or move a block of the screen |
| 192 to 199 | An ellipse outline |
| 200 to 207 | A filled ellipse |
| 232 to 239 | Plot a sprite |

For example, `PLOT 85, x, y` (80 + 5) draws a filled triangle between the last two points visited and (`x`, `y`).

```basic
MOVE 100, 100 : MOVE 500, 100
PLOT 85, 300, 400             : REM a filled triangle
```

See also: [VDU](04-text-output.md#vdu), [the screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-codes).

## Drawing with the operating system

BASIC's drawing statements use the VDU drivers. A program can also draw through other RISC OS modules with `SYS`:

- `Draw_Fill` and `Draw_Stroke` draw paths with curves, thick lines and joins.
- `OS_SpriteOp` creates, loads and plots sprites, RISC OS's bitmap images.
- `Font_Paint` draws text in outline fonts.
- `ColourTrans_SetGCOL` chooses a colour by its red, green and blue amounts, as `GCOL r,g,b` does.

[SWIs](../riscos/02-swis.md) explains how to call them.

## See also

- [Screen modes and colours](08-screen-modes-and-colour.md), for colours, modes and windows.
- [The mouse](10-the-mouse.md), for reading the pointer in graphics coordinates.
- [Desktop programs](../riscos/04-wimp-programs.md#drawing-in-a-window), for drawing in a desktop window.

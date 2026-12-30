# Graphics statements

FasterBASIC's graphics statements draw points, lines, rectangles, circles, ellipses, triangles and text on a screen of pixels, and display [sprites](#sprites) over it. On ROSLIN they draw where the program runs, which is in `!GraphTask`'s window, in the program's block in the [Task window](../../taskwindow/README.md), or on the game pane of `!GamePane`. In the IDE's output pane, or as a desktop task, they draw nothing. The Task window draws exactly as `!GraphTask` does, so what this chapter says of `!GraphTask` is true of both, except where it names the Task window. This chapter describes the coordinates and colours, each statement and function, and how each [run target](../guide/03-running-programs.md#run-targets) draws them.

## Coordinates

Positions are in pixels. The origin (0, 0) is the top left corner of the screen, x increases to the right and y increases downwards. Coordinates may be fractions, which are truncated to whole pixels. A point outside the screen is not drawn.

The screen is 640 by 480 pixels in `!GraphTask`, and 320 by 240 on the game pane, until [SCREEN](#screen) sets another size.

## Colours

A colour is a number.

| Value | Meaning |
|---|---|
| 0 to 255 | A palette entry. [PALETTE](#palette) changes an entry's colour. |
| Above 255 | A red, green and blue colour written `&RRGGBB`, such as `&FF0000` for red or `&H00FF00` for green. |

A red, green and blue colour is given its own palette entry, from 255 downwards. When the same colour is used again, it reuses its entry. When the entries down to 16 are used up, allocation starts again from 255, so a program that uses many different colours replaces the colours of earlier ones.

A number below 256 is always an entry, however it is written. For example, `&H0000FF` is 255, which is white and not blue, and `&H000080` is entry 128. Blue is entry 139, (51, 51, 255), or a colour from 256 upwards such as `&H0100FF`, which is (1, 0, 255) and looks blue.

### The game pane's palette

On the game pane the palette is the one that RISC OS gives to a 256-colour screen mode, which is also the palette of `!GraphTask`'s mode 28. An entry has the same colour in both, until [PALETTE](#palette) sets it. Entry 0 is black and entry 255 is white.

An entry's eight bits are `B3 G3 G2 R3 B2 R2 T1 T0`. There are two bits for each of blue, green and red, worth 4 and 8, and a tint from 0 to 3 that is added to all three. Each of red, green and blue is 17 times the sum of its own two bits and the tint. For example, entry 23, `00010111`, has red 17 times (8 + 4 + 3), which is 255, and green and blue 17 times 3, which is 51, giving a red of (255, 51, 51).

| Entry | Colour |
|---|---|
| 0 | Black (0, 0, 0) |
| 3 | Dark grey (51, 51, 51) |
| 211 | Grey (187, 187, 187) |
| 252 | Light grey (204, 204, 204) |
| 255 | White (255, 255, 255) |
| 7 | Dark red (119, 51, 51) |
| 23 | Red (255, 51, 51) |
| 64 | Dark green (0, 136, 0) |
| 99 | Green (51, 255, 51) |
| 131 | Dark blue (51, 51, 187) |
| 139 | Blue (51, 51, 255) |
| 36 | Dark yellow (68, 68, 0) |
| 119 | Yellow (255, 255, 51) |
| 159 | Magenta (255, 51, 255) |
| 235 | Cyan (51, 255, 255) |

```fasterbasic
GCLS 0                    ' black
RECT 10, 10, 50, 50, 23, 1   ' red
```

See also: [PALETTE](#palette), [GraphTask's palette](#graphtasks-palette).

### GraphTask's palette

In `!GraphTask` the screen is RISC OS screen mode 28, which has 256 colours. An entry from 0 to 255 has that mode's standard colour until [PALETTE](#palette) sets it. The standard colours are those of [the game pane's palette](#the-game-panes-palette). Red, green and blue colours are given entries as described above, so they appear as requested.

```fasterbasic
GCLS &010080              ' dark blue, (1, 0, 128), given an entry from 255 down
```

See also: [The game pane's palette](#the-game-panes-palette), [PALETTE](#palette).

## Setting up the screen

### SCREEN

```
SCREEN width, height [, scale]
```

`SCREEN` sets the size of the program's screen in pixels, and clears it. The scale is accepted but has no effect on ROSLIN.

| Target | Effect |
|---|---|
| GraphTask | Sets the size from 16 by 16 pixels upwards, and selects screen mode 28 again. The program's pixels are scaled to fill GraphTask's 640 by 480 screen. |
| Game pane | Sets the size from 16 by 16 to 640 by 480 pixels, and clears the pane to entry 0. A size outside that range keeps the old size. |
| Command, Wimp task | Does nothing. [GSCREENWIDTH](#gscreenwidth) and [GSCREENHEIGHT](#gscreenheight) continue to return 640 and 480. |

```fasterbasic
SCREEN 320, 240
```

Errors: `Expected ',' after width`.

See also: [GSCREENWIDTH](#gscreenwidth), [GCLS](#gcls).

### SCREENTITLE

```
SCREENTITLE title$
```

`SCREENTITLE` sets a title for the program's screen. ROSLIN's targets do not show it.

```fasterbasic
SCREENTITLE "Bouncing ball"
```

See also: [SCREEN](#screen).

### SCREENCLOSE

```
SCREENCLOSE
```

`SCREENCLOSE` closes the program's screen. ROSLIN's targets ignore it, and the window remains until the program ends.

```fasterbasic
SCREENCLOSE
```

See also: [SCREEN](#screen).

### SCREENMODE

```
SCREENMODE mode$
```

`SCREENMODE` is accepted and does nothing on ROSLIN.

```fasterbasic
SCREENMODE "640x480"
```

See also: [SCREEN](#screen).

### SCREENACTIVE

```
SCREENACTIVE()
```

`SCREENACTIVE` returns 1 in `!GraphTask` and on the game pane, and 0 elsewhere.

```fasterbasic
IF SCREENACTIVE() = 0 THEN PRINT "Run this program in GraphTask or on the game pane" : END
```

See also: [run targets](../guide/03-running-programs.md#run-targets).

### GSCREENWIDTH

```
GSCREENWIDTH()
```

`GSCREENWIDTH` returns the width of the program's screen in pixels.

```fasterbasic
SCREEN 320, 240
PRINT GSCREENWIDTH(); " by "; GSCREENHEIGHT()   ' 320 by 240 on the game pane
```

See also: [GSCREENHEIGHT](#gscreenheight), [SCREEN](#screen).

### GSCREENHEIGHT

```
GSCREENHEIGHT()
```

`GSCREENHEIGHT` returns the height of the program's screen in pixels.

```fasterbasic
cy = GSCREENHEIGHT() / 2
LINE 0, cy, GSCREENWIDTH() - 1, cy, 7
```

See also: [GSCREENWIDTH](#gscreenwidth).

## Drawing

### GCLS

```
GCLS [colour]
CLG [colour]
```

`GCLS` fills the whole screen with a colour, or with entry 0. `CLG` is another name.

```fasterbasic
GCLS 0          ' black, in !GraphTask too
```

See also: [PALETTE](#palette), [VSYNC](#vsync).

### PSET

```
PSET x, y, colour
```

`PSET` sets one pixel.

```fasterbasic
FOR i = 0 TO 319
    PSET i, 120 + 50 * SIN(i / 20), &H0100FF
NEXT i
```

Errors: `Expected ',' after x`, `Expected ',' after y`.

See also: [PGET](#pget), [LINE](#line).

### LINE

```
LINE x1, y1, x2, y2, colour
GLINE x1, y1, x2, y2, colour
HLINE x1, y1, x2, y2, colour
VLINE x1, y1, x2, y2, colour
```

`LINE` draws a straight line between two points, both included. `GLINE`, `HLINE` and `VLINE` are other names that take the same five values. Write `LINE` in capitals.

```fasterbasic
LINE 0, 0, 319, 239, 11
```

Errors: `Expected ',' after x`, `Expected ',' after y1`, `Expected ',' after x2`, `Expected ',' after y2`.

See also: [PSET](#pset), [RECT](#rect).

### RECT

```
RECT x1, y1, x2, y2, colour [, filled]
```

`RECT` draws the rectangle with the corners (x1, y1) and (x2, y2), including the corners and every pixel between them. The corners may be given in either order. If `filled` is not 0 the rectangle is filled, and otherwise only its outline is drawn. A part outside the screen is not drawn.

```fasterbasic
RECT 100, 100, 299, 199, &HFF0000, 1   ' a red block, 200 by 100
```

Errors: `Expected ',' after x1`, `Expected ',' after y1`, `Expected ',' after x2`, `Expected ',' after y2`.

See also: [LINE](#line), [CIRCLE](#circle).

### CIRCLE

```
CIRCLE x, y, radius, colour [, filled]
```

`CIRCLE` draws a circle around (x, y). If `filled` is not 0, the circle is filled.

```fasterbasic
CIRCLE 160, 120, 50, 11       ' an outline
CIRCLE 160, 120, 20, 14, 1    ' filled
```

Errors: `Expected ',' after x`, `Expected ',' after y`, `Expected ',' after radius`.

See also: [CIRCLEF](#circlef).

### CIRCLEF

```
CIRCLEF x, y, radius, colour
```

`CIRCLEF` draws a filled circle. It is the same as `CIRCLE` with `filled` set to 1.

```fasterbasic
CIRCLEF 450, 150, 60, &H00FF00
```

See also: [CIRCLE](#circle), [RECT](#rect).

### ELLIPSE

```
ELLIPSE x, y, rx, ry, colour [, filled]
```

`ELLIPSE` draws an ellipse around (x, y). `rx` is half its width and `ry` is half its height. If `filled` is not 0, the ellipse is filled. A semi-axis of 0 draws a line.

```fasterbasic
ELLIPSE 160, 120, 80, 50, 11       ' an outline
ELLIPSE 160, 120, 40, 25, 14, 1    ' filled
```

Errors: `Expected ',' after x`, `Expected ',' after y`, `Expected ',' after rx`, `Expected ',' after ry`.

See also: [CIRCLE](#circle), [TRIANGLE](#triangle).

### TRIANGLE

```
TRIANGLE x1, y1, x2, y2, x3, y3, colour [, filled]
```

`TRIANGLE` draws the triangle whose corners are (x1, y1), (x2, y2) and (x3, y3). If `filled` is not 0, the triangle is filled.

```fasterbasic
TRIANGLE 100, 200, 300, 60, 500, 200, 11       ' an outline
TRIANGLE 150, 170, 300, 100, 450, 170, 14, 1    ' filled
```

Errors: `Expected ',' after x1`, `Expected ',' after y1`, `Expected ',' after x2`, `Expected ',' after y2`, `Expected ',' after x3`, `Expected ',' after y3`.

See also: [LINE](#line), [ELLIPSE](#ellipse).

### FILLAREA

```
FILLAREA x, y, colour
```

`FILLAREA` fills from the point (x, y) with `colour`. Every point that is connected to it by points of the same colour is given the new colour, as far as the points of another colour. The point (x, y) must be on the screen. If it is off the screen, nothing is filled.

```fasterbasic
RECT 20, 20, 279, 199, 11       ' an outline
FILLAREA 60, 60, 14             ' the points inside it, as far as the outline
```

In !GraphTask the flood fill is RISC OS's own, and it fills the points that have the screen's background colour. That is the colour of the last `GCLS`, or black if there has been none. It therefore fills the cleared screen inside a shape, as on the game pane. However, from a point of any other colour, such as one in a filled rectangle, nothing is filled there, whereas the game pane fills the points of that colour. This difference ends once the [buffers](#buffers) exist, because `!GraphTask` then draws in memory, as the game pane does, and the flood fills the colour of its starting point on both.

Errors: `Expected ',' after x`, `Expected ',' after y`.

See also: [RECT](#rect), [GSCROLL](#gscroll).

### GSCROLL

```
GSCROLL dx, dy [, colour]
```

In this build `GSCROLL` moves the whole picture `dx` pixels to the right and `dy` pixels down. A negative number moves it the other way. FasterBASIC's own description of the statement says only that the contents shift by (dx, dy) and gives no example, so this direction is ROSLIN's interpretation of it. The area that the move uncovers at the edges of the screen is filled with `colour`, or with entry 0 if none is given. The shift is measured in screen pixels, whatever the screen's size.

```fasterbasic
GSCROLL 0, -4           ' the picture moves up four pixels: four rows at the bottom are entry 0
GSCROLL 8, 0, 1         ' it moves right: eight columns at the left take entry 1
```

A shift larger than the screen fills the whole screen with `colour`.

Errors: `Expected ',' after dx`.

In !GraphTask the picture is copied by RISC OS's own block copy (`PLOT 190`), and then the strips at the edges are filled. The copy is measured in [OS units](../glossary.md#o), two for each pixel of a 640 by 480 screen and four for each pixel of a 320 by 240 one. With a size that does not divide the screen's, such as 500 by 400, a shift of one pixel is less than three OS units and is rounded down to two, so the picture moves by less than a pixel.

See also: [GCLS](#gcls), [FILLAREA](#fillarea).

### DRAWTEXT

```
DRAWTEXT x, y, text$ [; text$ ...], colour [, font]
```

`DRAWTEXT` draws text with its top left corner at (x, y). Several strings may be joined with semicolons, and each is drawn where the previous one ended, 8 pixels further right for each character. In this build the items must be strings, so convert numbers with `STR$`, because a numeric item does not compile.

`font` is 1 for a font 16 pixels tall. Any other number, or none, selects the font of 8 by 8 pixels. The tall font is the 8 by 8 font with each row drawn twice.

| Target | Text |
|---|---|
| Game pane | The 8 by 8 pixel system font. Characters below 32 are skipped. |
| GraphTask | RISC OS's system font, drawn at the graphics cursor in the colour given. The tall font is requested as a character size of 8 by 16 (`VDU 23,17,7`). |

```fasterbasic
DRAWTEXT 10, 10, "Score: " + STR$(score), 15
DRAWTEXT 10, 30, "FasterBASIC", 15, 1     ' 16 pixels tall
DRAWTEXT 10, 50, "Score: "; STR$(score), 15    ' joined by a semicolon: the second item starts where the first ended
```

Errors: `Expected ',' after X`, `Expected ',' after Y`, `Expected ',' after text block for DRAWTEXT colour`.

See also: [TEXTWIDTH](#textwidth), [TEXTHEIGHT](#textheight), [STR$](../library/04-conversion-and-bits.md#str).

### PALETTE

```
PALETTE entry, red, green, blue
```

`PALETTE` sets the colour of a palette entry from 0 to 255. Red, green and blue are each from 0 to 255. An entry outside 0 to 255 is ignored. Pixels already drawn in that entry change colour on the game pane. In `!GraphTask` the new colour is sent when the entry is next used.

```fasterbasic
PALETTE 1, 255, 128, 0          ' entry 1 is orange
GCLS 1
```

Errors: `Expected ','`.

See also: [colours](#colours), [GCLS](#gcls), [RESETPALETTE](#resetpalette).

### RESETPALETTE

```
RESETPALETTE
```

`RESETPALETTE` restores every entry of the palette to its default colour, as shown in the table under [the game pane's palette](#the-game-panes-palette), and so undoes everything that `PALETTE` has set. Pixels already drawn take the new colour of their entry. This also applies to an entry that was given to [a colour above 255](#colours). It has its default colour until that colour is used again, when an entry is set to the colour again.

| Target | How |
|---|---|
| Game pane | The pane's palette is set again. |
| GraphTask | `VDU 20` is sent, which restores the mode's default palette. |

```fasterbasic
PALETTE 1, 255, 0, 0          ' entry 1 is red
RESETPALETTE                 ' entry 1 is nearly black again, (17, 17, 17)
```

See also: [PALETTE](#palette), [colours](#colours).

### PGET

```
PGET(x, y)
```

`PGET` returns the palette entry of the pixel at (x, y) on the game pane, or 0 for a point outside the pane. On the other targets it returns 0.

```fasterbasic
GCLS 0
PSET 10, 10, 11
PRINT PGET(10, 10), PGET(11, 10)    ' 11 0 on the game pane
```

See also: [PSET](#pset).

## Frames

### VSYNC

```
VSYNC
```

`VSYNC` ends a frame. On the game pane it shows what has been drawn, waits for the next frame, about a sixtieth of a second, and waits for as long as the pane's window is closed. In `!GraphTask` it sends the drawing so far and waits about 16 milliseconds. In the IDE's output pane it does nothing and does not wait.

Call `VSYNC` once in each pass of an animation loop.

```fasterbasic
FOR frame = 1 TO 360
    GCLS 0
    CIRCLEF frame, 120, 10, 11
    VSYNC
NEXT frame
```

See also: [FLIP](#flip), [WAIT](../library/01-console-io.md#wait).

### FLIP

```
FLIP
```

`FLIP` waits as [VSYNC](#vsync) does. Once the [buffers](#buffers) exist it also swaps the two display buffers. The back buffer, which was being drawn in, becomes the one shown, and the other becomes the new back buffer and the target from then on, whatever `SETTARGET` had chosen before. Until the buffers exist it only waits, so a program that does not use the buffers is not affected by it.

```fasterbasic
DO
    GCLS 0
    CIRCLEF GMOUSEX(), GMOUSEY(), 8, 23   ' red
    FLIP
LOOP UNTIL GINKEY() = 27
```

See also: [VSYNC](#vsync), [the buffers](#buffers).

## Buffers

FasterBASIC has eight buffers, numbered 0 to 7. Each is a picture of palette entries, the size of the screen plus a margin of a tenth of each side, and at least 64 pixels. For a screen of 320 by 240 that is 384 by 304, and for 640 by 480 it is 704 by 544.

The buffers are the program's own memory. They are created by the first statement that names one: `SETTARGET`, `SETSCROLL`, a `BLIT`, `GBASE`, `GBUFFERWIDTH`, `GBUFFERHEIGHT` or `FRONTBUFFER`. In this build a screen must be open first, because the buffers are created for the screen's size, so before `SCREEN` the functions `GBASE`, `GBUFFERWIDTH` and `GBUFFERHEIGHT` return 0. A screen is open only in `!GraphTask` and on the game pane. In the IDE's output pane, or as a desktop task, `SCREEN` does nothing and the buffers are never created. Until the buffers exist the program draws on the screen as this chapter describes. Afterwards every drawing statement draws into the target buffer, and `VSYNC` shows the display buffer. When they are created, buffer 0 and buffer 1 each contain a copy of the screen as it is at that moment, and buffers 2 to 7 are empty, at entry 0. Therefore nothing that was drawn before is lost and the screen does not change, because the program continues to draw into the back buffer, which the screen shows.

Buffer 0 and buffer 1 are the display buffers. After `SCREEN` the target is buffer 1, the back buffer, and the screen shows it, so a program that never calls `FLIP` continues to draw on the screen as before. `FLIP` makes the other display buffer the one shown, and the new back buffer becomes the target again. `SETTARGET` chooses another target until the next `FLIP`. Buffers 2 to 7 contain whatever the program draws in them, ready to be copied by the `BLIT` statements.

```fasterbasic
SCREEN 320, 240
SETTARGET 7                     ' the background, in buffer 7
GCLS 1
RECT 0, 100, 319, 239, 3, 1
SETTARGET 1                     ' the back buffer
GCLS 2
FLIP                            ' the back buffer is shown; buffer 0 is drawn in from now on
```

### SETTARGET

```
SETTARGET buffer
```

`SETTARGET` makes `buffer`, from 0 to 7, the target, so the statements after it draw there. A number outside 0 to 7 leaves the target unchanged. The target remains until the next `SETTARGET`, or until the next [FLIP](#flip), which makes the new back buffer the target again.

See also: [FLIP](#flip), [the buffers](#buffers).

### SETSCROLL

```
SETSCROLL sx, sy
```

`SETSCROLL` moves the screen over the display buffer. The point (x, y) of the screen shows the buffer's point ((x + sx) modulo the buffer's width, (y + sy) modulo its height), so the picture wraps round at the buffer's edges. With `sx` and `sy` both 0 the screen shows the buffer's top left corner, and the margin is to the right and below. The margin allows scrolling without copying. Draw into it, and then move the screen.

```fasterbasic
SETSCROLL -32, 0                ' the picture moves 32 pixels to the right; what leaves at the left comes back at the right
```

Errors: `Expected ',' after x`, `Expected ',' after y`.

See also: [the buffers](#buffers), [GSCROLL](#gscroll).

### FRONTBUFFER

```
FRONTBUFFER()
```

`FRONTBUFFER` returns 0 or 1, the number of the front display buffer, which is the buffer shown after a `FLIP`. It is 0 until the first `FLIP`.

See also: [FLIP](#flip).

### GBUFFERWIDTH and GBUFFERHEIGHT

```
GBUFFERWIDTH()
GBUFFERHEIGHT()
```

These functions return the width and the height of a buffer, including the margin, which are 384 and 304 for a screen of 320 by 240.

See also: [GBASE](#gbase).

### GBASE

```
GBASE(buffer)
```

`GBASE` returns the address of buffer `buffer` in memory, for use with [GPOKE](#gpoke) and [GPEEK](#gpeek). A buffer is stored in rows of `GBUFFERWIDTH()` bytes from its top left corner. For a `buffer` outside 0 to 7 it returns 0.

```fasterbasic
SCREEN 320, 240
GPOKE GBASE(7), 10 * GBUFFERWIDTH() + 20, 12    ' the point (20, 10) of buffer 7 takes entry 12
```

Run this program in `!GraphTask` or on the game pane. In the IDE's output pane, or as a desktop task, `SCREEN` does nothing, the buffers are not created and `GBASE` returns 0, so `GPOKE` stops the program with the error named under [GPOKE](#gpoke).

See also: [GPOKE](#gpoke), [the buffers](#buffers).

### BLIT

```
BLIT dst, dx, dy, src, sx, sy, w, h
```

`BLIT` copies a block of `w` by `h` pixels from (`sx`, `sy`) of buffer `src` to (`dx`, `dy`) of buffer `dst`. A pixel that is entry 0 in the source is not copied, so the contents of `dst` remain there. Entry 0 is always the transparent colour, and there is no other. A black to be drawn by `BLIT` must therefore be entry 1, (17, 17, 17), and not entry 0. To copy every pixel, including entry 0, see [BLITSOLID](#blitsolid).

A pixel whose position is outside its buffer, in the source or in the destination, is not copied, and nothing wraps round, so a block may be placed partly off the screen. A block copied within one buffer to a place where it overlaps itself is copied as if through a third buffer. In this build both rules are ROSLIN's interpretation, because the reference does not specify them.

```fasterbasic
SETTARGET 7                     ' the pictures: a red square with a hole of entry 0
GCLS 0
RECT 10, 10, 29, 29, &HFF0000, 1
RECT 14, 14, 17, 17, 0, 1
SETTARGET 1                     ' the back buffer
GCLS 2
BLIT 1, 100, 50, 7, 10, 10, 20, 20      ' drawn at (100, 50): the hole shows the field, entry 2
BLIT 1, 310, 230, 7, 10, 10, 20, 20     ' part way off the screen: only the part on it is drawn
```

Errors: `Expected ',' after dst`, `Expected ',' after dx`, `Expected ',' after dy`, `Expected ',' after src`, `Expected ',' after sx`, `Expected ',' after sy`, `Expected ',' after w`.

See also: [BLITSOLID](#blitsolid), [the buffers](#buffers), [SETTARGET](#settarget).

### BLITSOLID

```
BLITSOLID dst, dx, dy, src, sx, sy, w, h
```

`BLITSOLID` is [BLIT](#blit) with every pixel copied, including entry 0. Use it to copy a whole picture from one buffer to another, to clear part of a buffer from an empty area, or to keep in another buffer a picture that is on the screen.

Errors: the same as for [BLIT](#blit).

See also: [BLIT](#blit), [the buffers](#buffers).

### BLITSCALE

```
BLITSCALE dst, dx, dy, dw, dh, src, sx, sy, sw, sh
```

`BLITSCALE` is [BLIT](#blit) with the block scaled. The `sw` by `sh` pixels from (`sx`, `sy`) of buffer `src` are drawn as `dw` by `dh` pixels at (`dx`, `dy`) of buffer `dst`. Each pixel of the destination takes the source pixel nearest to the middle of its own position in the block, with no smoothing. A pixel that is entry 0 in the source is omitted, as in `BLIT`, and so is one whose source or destination is outside its buffer. A block may be scaled onto the area it is drawn from, in the same buffer, because it is copied as if through a third buffer, as with [BLIT](#blit). A `dw` or a `dh` of 0 or less draws nothing.

```fasterbasic
BLITSCALE 1, 40, 100, 40, 40, 7, 10, 10, 10, 10      ' four times over: from (40, 100) to (79, 139)
BLITSCALE 1, 200, 100, 5, 5, 7, 10, 10, 10, 10       ' half: from (200, 100) to (204, 104)
BLIT 1, 100, 180, 7, 10, 10, 10, 10                  ' the square drawn at (100, 180)
BLITSCALE 1, 100, 180, 40, 40, 1, 100, 180, 10, 10   ' grown onto itself, four times over: from (100, 180) to (139, 219)
```

Errors: `Expected ',' after dst`, `Expected ',' after dx`, `Expected ',' after dy`, `Expected ',' after dw`, `Expected ',' after dh`, `Expected ',' after src`, `Expected ',' after sx`, `Expected ',' after sy`, `Expected ',' after sw`.

See also: [BLIT](#blit), [BLITFLIP](#blitflip), [the buffers](#buffers).

### BLITFLIP

```
BLITFLIP dst, dx, dy, src, sx, sy, w, h, mode
```

`BLITFLIP` is [BLIT](#blit) with the block turned over. `mode` 1 turns it left to right, 2 top to bottom, and 3 both, which is a half turn. In this build a `mode` of 0 draws it unchanged, and the two turns are the two bits of `mode`, so any number turns it one way, the other, both or neither. That is ROSLIN's interpretation, because the reference gives 1, 2 and 3 only. A block may be turned over onto itself, in the same buffer, which mirrors a picture in place, because it is copied as if through a third buffer, as with [BLIT](#blit).

```fasterbasic
BLITFLIP 1, 40, 40, 7, 10, 10, 10, 10, 1      ' left to right
BLITFLIP 1, 100, 40, 7, 10, 10, 10, 10, 2     ' top to bottom
BLITFLIP 1, 160, 40, 7, 10, 10, 10, 10, 3     ' a half turn
BLIT 1, 100, 100, 7, 10, 10, 10, 10            ' the square drawn at (100, 100)
BLITFLIP 1, 100, 100, 1, 100, 100, 10, 10, 1    ' turned over onto itself: its hole goes to its top right
```

Errors: `Expected ',' after dst`, `Expected ',' after dx`, `Expected ',' after dy`, `Expected ',' after src`, `Expected ',' after sx`, `Expected ',' after sy`, `Expected ',' after w`, `Expected ',' after h`.

See also: [BLIT](#blit), [BLITSCALE](#blitscale), [the buffers](#buffers).

## Sprites

A sprite is a small picture that moves over the program's drawing, such as a ball, a ship or a character. FasterBASIC has two kinds of number for them. A definition, from 0 to 1023, is the picture, which is at most 256 by 256 pixels in 16 colours, of which colour 0 is transparent. An instance, from 0 to 511, is a definition placed on the screen, and several instances may show one definition. The reference says 256 instances, but the macOS edition's runtime and its galaxigans guide have 512, and so has this build. Each instance has a position, a rotation, a scale, an anchor, a transparency and a priority.

A sprite is never drawn into a [buffer](#buffers). It is placed over the picture at the moment the picture is shown. At each [VSYNC](#vsync) and at each [FLIP](#flip), the display buffer's window is taken and the visible sprites are composed over it in order of priority, and the result is sent to the screen. Three things follow. A moving sprite leaves no trail, because the buffer under it is never changed. [PGET](#pget) and the `BLIT` statements see the buffers without the sprites. Finally, [SPRITE ALPHA](#sprite-alpha) is blended once a frame, whatever a loop does.

Placing an instance creates the buffers, as the first statement that names one does. A program that ends without a `VSYNC` or a `FLIP` has not shown its last changes, so end a still picture with [SPRITE SYNC](#sprite-sync), which shows it immediately.

```fasterbasic
SCREEN 320, 240
GCLS 0
SPRITE DEF 0, 8, 8                   ' definition 0: 8 by 8 pixels, all transparent
FOR x = 0 TO 7
    SPRITE DATA 0, x, 0, 2           ' its top and bottom rows in colour 2, which is white
    SPRITE DATA 0, x, 7, 2
    SPRITE DATA 0, 0, x, 2           ' and its left and right columns: a hollow square
    SPRITE DATA 0, 7, x, 2
NEXT x
SPRITE 0, 0, 80, 120                 ' instance 0 shows definition 0, its middle at (80, 120)
SPRITE 1, 0, 240, 120
SPRITE ROT 1, 45                     ' instance 1 is the same, turned 45 degrees: a diamond
SPRITE SYNC                          ' the picture is shown now, sprites and all
FOR f = 1 TO 600
    VSYNC                            ' and stays for ten seconds
NEXT f
```

In the IDE's output pane, or as a desktop task, the sprite statements do nothing and their functions return 0.

In this build most sprite statements report the same message when one of their numbers is missing, `Expected ',' in SPRITE statement`, whichever statement and whichever number it is. The messages for [SPRITE ROW](#sprite-row) and [SPRITE LOAD](#sprite-load) name the statement, and so do those for the functions, as [their section](#the-sprites-functions) describes.

### SPRITE DEF

```
SPRITE DEF def, width, height
```

`SPRITE DEF` creates definition `def` as a picture of `width` by `height` pixels, each in one of the 16 colours, and all transparent at first. [SPRITE DATA](#sprite-data) sets its pixels one at a time, [a block](#drawing-into-a-sprite-sprite-begin-and-sprite-end) draws into it with the graphics statements, and [SPRITE LOAD](#sprite-load) creates it from a file. `width` and `height` are from 1 to 256. For any other size the statement does nothing, and the definition is unchanged. A definition that is created again replaces the old one, all transparent and with the standard colours, and the instances that show its number show the new one.

### SPRITE DATA

```
SPRITE DATA def, x, y, colour
```

`SPRITE DATA` sets the pixel (`x`, `y`) of definition `def` to `colour`, one of its 16 colours, taken from the low four bits of the number. Colour 0 is transparent, so the pixel shows what is under the sprite. A pixel outside the definition is not set.

### SPRITE PALETTE

```
SPRITE PALETTE def, entry, red, green, blue
```

`SPRITE PALETTE` sets colour `entry`, from 1 to 15, of definition `def` to the colour given by `red`, `green` and `blue`, each from 0 to 255. It does not change the screen's palette. See [the sprites' colours](#the-sprites-colours) for how a sprite's colour is shown. Until a colour is set, it has its value from the first of the standard palettes that the reference names, the C64's: 1 black, 2 white, 3 red, 4 cyan, 5 purple, 6 green, 7 blue, 8 yellow, 9 orange, 10 brown, 11 pink, 12 dark grey, 13 grey, 14 light green and 15 light grey. That is ROSLIN's interpretation, because the reference does not specify it.

A program written for the macOS edition behaves differently here. In that edition colours 2 to 15 of a new definition are white, so a sprite that sets none of its colours shows white where it shows a colour here.

```fasterbasic
SPRITE PALETTE 0, 2, 255, 221, 0     ' colour 2 of definition 0 is yellow
```

### SPRITE FRAMES

```
SPRITE FRAMES def, frame width, frame height, count
```

A definition may contain several pictures side by side, called its frames, each `frame width` by `frame height`. There are `count` of them, so `count` times `frame width` is the definition's width, and `frame height` is its height. An instance shows one frame at a time; see [SPRITE FRAME](#sprite-frame) and [SPRITE ANIMATE](#sprite-animate). Until `SPRITE FRAMES` is used a definition is one frame. If the numbers do not fit the definition, the statement does nothing.

### Drawing into a sprite: SPRITE BEGIN and SPRITE END

```
SPRITE BEGIN def
SPRITE END
```

Between `SPRITE BEGIN` and `SPRITE END` the drawing statements draw into definition `def` instead of onto the screen: [GCLS](#gcls), [PSET](#pset), [LINE](#line), [RECT](#rect), [CIRCLE](#circle), [CIRCLEF](#circlef), [ELLIPSE](#ellipse), [TRIANGLE](#triangle), [FILLAREA](#fillarea), [GSCROLL](#gscroll) and [DRAWTEXT](#drawtext), and [PGET](#pget) reads it. Their coordinates are the definition's own, from (0, 0) at its top left, and anything that falls outside it is clipped. A colour is one of the definition's colours, given by its number from 0 to 15, so `GCLS 0` makes it all transparent, and `GCLS 2` fills it with colour 2. The pixels are stored in the definition immediately, as with [SPRITE DATA](#sprite-data), and its instances show them at the next `VSYNC` or `FLIP`.

```fasterbasic
SPRITE DEF 0, 16, 8
SPRITE BEGIN 0
GCLS 1                          ' black, which is colour 1
DRAWTEXT 0, 0, "Hi", 2          ' in white, which is colour 2 until SPRITE PALETTE says otherwise
SPRITE END
SPRITE 0, 0, 100, 100
SPRITE SCALE 0, 4, 4
```

Every other statement works as it does outside a block, including the sprites' statements, [PALETTE](#palette), the statements of the [buffers](#buffers), `VSYNC` and `FLIP`.

`SPRITE BEGIN` for a definition that was never created opens nothing, so the statements that follow draw on the screen. `SPRITE BEGIN` inside a block opens the other definition instead, and `SPRITE END` with no block open does nothing. [SPRITE DEF](#sprite-def) can create a definition again while a block is open on it, and the block continues to draw in the new one. A block that is never closed continues to the end of the program.

Inside a block [SPRITE FRAME](#sprite-frame) with one value restricts the drawing to one frame's rectangle, with that frame's own coordinates from (0, 0).

### SPRITE ROW

```
SPRITE ROW row, pixels
```

Inside a block, `SPRITE ROW` sets row `row` of the definition. `pixels` has one hexadecimal character for each pixel of the row, `0` to `9` and `A` to `F` in either case, starting from the left. Spaces are ignored, the characters may be in quotes, and a `'` or a `REM` ends them. Up to 512 characters are read. Those past the row's end are ignored, and the pixels that the characters do not reach keep their value. A row outside the definition is not written. With no block open the statement does nothing.

```fasterbasic
SPRITE DEF 0, 8, 8
SPRITE PALETTE 0, 2, 255, 220, 0     ' colour 2 is yellow
SPRITE BEGIN 0
SPRITE ROW 0, "01111110"           ' 0 is transparent, so the corners are left out
SPRITE ROW 1, 12222221
SPRITE ROW 2, 12323221             ' the eyes
SPRITE ROW 3, 1222 2221            ' spaces are ignored
SPRITE ROW 4, 12133121             ' the mouth
SPRITE ROW 5, 12211221
SPRITE ROW 6, 12111121
SPRITE ROW 7, 01111110
SPRITE END
SPRITE 0, 0, 80, 60
SPRITE SCALE 0, 4, 4
SPRITE SYNC
```

Errors: `Expected ',' after row index in SPRITE ROW`.

### SPRITE LOAD

```
SPRITE LOAD def, filename$
```

`SPRITE LOAD` creates definition `def` from the file `filename$`, which is a `.sprtz` file as written by the sprite editor. The file contains a picture of at most 255 by 255 pixels with its 16 colours, as [SPRITE DEF](#sprite-def) and [SPRITE PALETTE](#sprite-palette) would create it, in one frame. Instances that show the definition's number show the new picture. Give the file's whole name, as the example does. The file is found as [a file name given to a SWI is found](02-files-and-commands.md#how-a-file-name-is-found), so a bare name is looked for in the current directory, which a program dropped on a window does not choose. The file may be at most a megabyte.

```fasterbasic
SPRITE LOAD 5, "<FasterBASIC$Dir>.Examples.Alien/sprtz"
SPRITE 10, 5, 160, 120
SPRITE SCALE 10, 4, 4
```

If the file does not exist, or is not a complete `.sprtz` file of version 1 or 2, nothing is loaded. The definition is unchanged, and one line giving the reason is written to the standard error, which the game pane shows in its inspector and a command window shows on the screen:

```
SPRITE LOAD: <FasterBASIC$Dir>.Examples.Alien/sprtz: the file is not there
```

The message is not repeated for the same file and the same fault until the file loads. An invalid definition number loads nothing and reports nothing.

Errors: `Expected ',' after definition id in SPRITE LOAD`.

**The file's form.** The file starts with the four bytes `SPTZ`, followed by the version, 1 or 2, in two bytes, the less significant first; the width and the height, one byte each; and the numbers of bytes that the pixels occupy unpacked and packed, in four bytes each, the less significant first. Version 1 then has 42 bytes, which are the red, green and blue of colours 2 to 15. Version 2 has one byte first, which is either 255, followed by the same 42 bytes, or a standard palette's number, 0 to 31. The packed pixels follow. Each pixel is one byte, starting from the top left. Colour 0 is transparent and colour 1 is black whatever the file says, because the file contains only the other fourteen. A byte above 15 is reduced to its low four bits.

The pixels are a zlib stream of exactly width times height bytes, with its checksum verified as zlib verifies it. Files that follow the format's first description have the pixels in a run-length form instead, and these are also read. In that form a byte is a run of up to 15 pixels, with its count in the high four bits and its colour in the low four, and `&HF0` begins a run of up to 255, which is a byte of count and then a byte with the colour in its high four bits. Pixels that the runs omit stay transparent, and anything beyond the picture's size is not read. The two forms are distinguished by the first two bytes of the packed data, with one precaution. A file whose run-length bytes begin like a zlib stream is read as a stream first, and in the run-length form when that fails. It is then accepted only if its runs end with the picture at the file's last byte.

Of the standard palettes only the first, the C64's, has its colours defined, and [SPRITE PALETTE](#sprite-palette) lists them. A file with palette 0 has those colours. A file with palette 1 to 31 has white in colours 2 to 15, as on the macOS edition, where `SPRITE STD PAL`, which would set one, does nothing.

### SPRITE COMMIT and SPRITE STD PAL

```
SPRITE COMMIT def
SPRITE STD PAL def, palette
```

Both are recognised and do nothing. `SPRITE COMMIT` has nothing to do here, because [SPRITE DATA](#sprite-data) and [a block](#drawing-into-a-sprite-sprite-begin-and-sprite-end) write into a definition immediately. `SPRITE STD PAL` is reserved in the reference, and the standard palettes are not defined beyond the first, which [SPRITE DEF](#sprite-def) gives to a new definition. A program written for the macOS edition, which has both statements, therefore runs unchanged.


### SPRITE

```
SPRITE inst, def, x, y
```

`SPRITE` places instance `inst`, from 0 to 511, which shows definition `def` with its anchor at (`x`, `y`). All the instance's other settings have their initial values: the anchor is its middle, it is not rotated or mirrored, the scale is 1, the sprite is opaque, its priority is 0, it shows its first frame, it is in no collision group, and it is shown. The change appears on the screen at the next `VSYNC` or `FLIP`. Placing an instance creates the [buffers](#buffers). An instance of a definition that was never created shows nothing. `SPRITE` is the only statement that creates an instance. The others do nothing for an instance that is not placed, or for an invalid number.

A program written for the macOS edition behaves differently here. In that edition a placed instance is hidden until [SPRITE SHOW](#sprite-show-and-sprite-hide) shows it, whereas here it is shown immediately, as the reference says.

In that edition a placed instance's priority is 128, and here it is 0.

Also, in that edition `SPRITE` for a definition that was never created places no instance, so [SPRITECOUNT](#the-sprites-functions) does not count it. Here an instance is placed, which shows nothing and is counted.

### SPRITE POS and SPRITE MOVE

```
SPRITE POS inst, x, y
SPRITE MOVE inst, dx, dy
```

`SPRITE POS` moves the anchor of instance `inst` to (`x`, `y`). `SPRITE MOVE` moves it by (`dx`, `dy`).

### SPRITE ROT

```
SPRITE ROT inst, degrees
```

`SPRITE ROT` rotates instance `inst` by `degrees`, clockwise, about its anchor. A sprite is drawn pixel by pixel, with no smoothing, so each pixel of the screen takes the pixel of the definition whose middle is nearest to its own.

### SPRITE SCALE

```
SPRITE SCALE inst, sx, sy
```

`SPRITE SCALE` multiplies the width of the instance by `sx` and its height by `sy`, about its anchor. A scale of 2 doubles the sprite, and a scale of a half halves it. A scale of 0 or less shows nothing.

### SPRITE ANCHOR

```
SPRITE ANCHOR inst, ax, ay
```

`SPRITE ANCHOR` sets the anchor of instance `inst` to (`ax`, `ay`), each a fraction from 0 to 1 of the definition's width and height. (0.5, 0.5) is the middle, which is the anchor until this statement is used, (0, 0) is the top left corner, and (1, 1) is the bottom right corner. The anchor is the point that [SPRITE](#sprite) places at the instance's position, and the point about which it is rotated and scaled.

### SPRITE FLIP

```
SPRITE FLIP inst, left to right, top to bottom
```

`SPRITE FLIP` mirrors the picture of instance `inst`. A `left to right` other than 0 mirrors it left to right, and a `top to bottom` other than 0 mirrors it top to bottom. The picture is mirrored inside the rectangle the instance covers, which does not move.

### SPRITE SHOW and SPRITE HIDE

```
SPRITE SHOW inst
SPRITE HIDE inst
```

`SPRITE HIDE` removes instance `inst` from the screen, and `SPRITE SHOW` restores it. A hidden instance is still placed, so its statements continue to work, it is counted by [SPRITECOUNT](#the-sprites-functions), and [SPRITEHIT](#the-sprites-functions) does not take account of whether a sprite is shown. [SPRITEVISIBLE](#the-sprites-functions) reports whether it is shown.

### SPRITE ALPHA

```
SPRITE ALPHA inst, alpha
```

`SPRITE ALPHA` sets how much of instance `inst` is seen: 1 shows all of it, 0.5 shows half of it over what is under it, and 0 shows none of it. The colour of each of its pixels is blended once a frame, when the picture is shown, with the colour under it. A sprite that is not opaque costs more than one that is; see [the sprites' colours](#the-sprites-colours).

### SPRITE PRIORITY

```
SPRITE PRIORITY inst, priority
```

`SPRITE PRIORITY` sets the priority of instance `inst`. Of two sprites that overlap, the one with the greater priority is on top. Two with the same priority are ordered by their numbers, with the greater on top. That is ROSLIN's interpretation, because the reference gives only the first rule.

### SPRITE COLLIDE

```
SPRITE COLLIDE inst, group
```

`SPRITE COLLIDE` puts instance `inst` in collision group `group`, from 0 to 255, for [SPRITEOVERLAP](#the-sprites-functions). A number outside 0 to 255 removes the instance from every group.

### SPRITE FRAME

```
SPRITE FRAME inst, frame
```

`SPRITE FRAME` sets the frame that instance `inst` shows, where 0 is the first. A number beyond the last frame wraps round. An instance that is animated continues from that frame. With one value, inside a block, `SPRITE FRAME frame` makes the following statements draw in that frame's rectangle of the definition, as [drawing into a sprite](#drawing-into-a-sprite-sprite-begin-and-sprite-end) describes.

### SPRITE ANIMATE

```
SPRITE ANIMATE inst, frames a VSYNC
```

`SPRITE ANIMATE` makes instance `inst` advance through its frames, by `frames a VSYNC` at each [VSYNC](#vsync). A whole number advances it that many frames at each `VSYNC`, and a fraction is carried over to the following `VSYNC`s, so a quarter shows each frame for four `VSYNC`s. The frames wrap round, and 0 leaves the frame unchanged.

### SPRITE REMOVE and SPRITE REMOVE ALL

```
SPRITE REMOVE inst
SPRITE REMOVE ALL
```

`SPRITE REMOVE` removes instance `inst`. Its number becomes free, it shows nothing, and its functions return 0. `SPRITE REMOVE ALL` removes every instance. The definitions remain. `SCREEN` and `SCREENCLOSE` discard every definition and instance.

### SPRITE SYNC

```
SPRITE SYNC
```

`SPRITE SYNC` shows the picture immediately, as `VSYNC` does, without waiting for the next frame. It does nothing before the buffers exist, so it shows nothing until an instance is placed.

### The sprites' functions

```
SPRITEX(inst)
SPRITEY(inst)
SPRITEGETROT(inst)
SPRITEVISIBLE(inst)
SPRITEGETFRAME(inst)
SPRITEHIT(inst a, inst b)
SPRITECOUNT()
SPRITEOVERLAP(group a, group b)
```

| Function | Returns |
|---|---|
| `SPRITEX`, `SPRITEY` | The x and y position of the anchor of instance `inst` |
| `SPRITEGETROT` | The rotation of instance `inst`, in degrees |
| `SPRITEVISIBLE` | 1 if instance `inst` is shown, and 0 if it is hidden |
| `SPRITEGETFRAME` | The frame that instance `inst` shows, counting from 0 |
| `SPRITEHIT` | 1 if the rectangles of the two instances overlap, and 0 if not, or if they only touch |
| `SPRITECOUNT` | The number of instances placed, including hidden ones |
| `SPRITEOVERLAP` | 1 if any instance of group `a` meets any instance of group `b`, by the same test as `SPRITEHIT`, and 0 if not |

The rectangle of an instance is the area it covers on the screen with its rotation and its scale, and two that are rotated or scaled are compared by their corners. A function called for an instance that is not placed returns 0, and so does `SPRITEOVERLAP` for an invalid group. A group compared with itself tests whether two of its instances meet. The reference's rule is that the rectangles are compared and not the pixels.

```fasterbasic
IF SPRITEHIT(0, 1) THEN SPRITE REMOVE 1
IF SPRITECOUNT() = 0 THEN PRINT "No sprites left"
```

Errors: `Expected '(' after` the function's name, `Expected ',' in` its name and ` arguments` for `SPRITEHIT` and `SPRITEOVERLAP`, and `Expected ')' after` its name and ` arguments`, or `Expected ')' after SPRITECOUNT()`.

### The sprites' colours

A sprite's colour is never added to the screen's palette. Each of a definition's colours is shown in the palette entry whose colour is nearest at that moment, and a sprite that is not opaque takes the entry nearest to the colour between its own and the one under it. Therefore a colour that is in the palette is exact, and a program that needs an exact colour sets it there with [PALETTE](#palette). When the palette changes, every sprite's colours are matched again.

Of the sixteen default colours, nine are exact in the default palette of the two graphics targets: black, which has two of the sixteen, white, red, purple, pink, dark grey, grey and light grey. The other seven take the nearest entry. Five of them differ from it by 17 in one component, and blue and brown differ by 17 in all three. For example, cyan is shown as (170, 238, 238).

The time a frame takes increases with the area that the sprites cover on the screen, and a rotated or scaled sprite covers more than one that is not. These times were measured on one Mac, on a screen of 320 by 240. Showing a frame takes about a tenth of a millisecond with 32 sprites of 16 by 16, as it does with none, because the window is copied whole; a fifth with 256 of them; a quarter with 32 of 64 by 64; and one and a half milliseconds with 256 of them, or two and a quarter when they are rotated. In `!GraphTask` the changed points are also sent as codes. There, 256 sprites of 16 by 16 that move a pixel a frame take under a millisecond more, and produce about 180 KB of codes a frame, which is under a tenth of what a frame can carry, as [the targets](#graphtask) describes.

## Keys, the mouse and controllers

### GINKEY

```
GINKEY()
```

`GINKEY` returns the code of a key typed in the program's window, or 0 when no key is waiting. It does not wait. See [GINKEY in the console chapter](../library/01-console-io.md#ginkey).

```fasterbasic
DO
    k = GINKEY()
    IF k = 27 THEN EXIT DO
    VSYNC
LOOP
```

See also: [GKEYDOWN](#gkeydown), [GMOUSEBUTTON](#gmousebutton).

### GKEYDOWN

```
GKEYDOWN(key)
```

`GKEYDOWN` returns 1 while a key is held down, and 0 when it is not. It does not wait, and it does not remove a key from those that [GINKEY](#ginkey) reads.

| Target | Effect |
|---|---|
| GraphTask | The keys held while GraphTask's window has the caret. In the Task window, 0. |
| Game pane | The keys held while the pane's window has the caret. |
| Command, Wimp task | 0. |

The number of a key is its number on a Mac's keyboard. A letter's key is the key that types the letter. The letters are numbered as in this table:

| Keys | Numbers |
|---|---|
| A, S, D, F, H, G | 0, 1, 2, 3, 4, 5 |
| Z, X, C, V, B | 6, 7, 8, 9, 11 |
| Q, W, E, R, Y, T | 12, 13, 14, 15, 16, 17 |
| U, I, O, P | 32, 34, 31, 35 |
| J, K, L | 38, 40, 37 |
| N, M | 45, 46 |

| Key | Number |
|---|---|
| Return | 36 |
| Space | 49 |
| Escape | 53 |
| Left arrow, right arrow, up arrow, down arrow | 123, 124, 126, 125 |
| Shift | 56 (left), 60 (right) |
| Ctrl | 59 (left), 62 (right) |
| Alt | 58 (left), 61 (right) |

A key that is not in these tables, such as a digit or Tab, gives 0.

```fasterbasic
x = 160
DO
    GCLS 0
    IF GKEYDOWN(123) THEN x = x - 2   ' left arrow
    IF GKEYDOWN(124) THEN x = x + 2   ' right arrow
    CIRCLEF x, 120, 10, 23            ' red
    VSYNC
LOOP UNTIL GINKEY() = 27
```

See also: [GINKEY](#ginkey).

### GMOUSEX

```
GMOUSEX()
```

On the game pane, `GMOUSEX` returns the pointer's x position in the pane's pixels, or -1 when the pointer is outside the picture. On the other targets it returns 0.

```fasterbasic
DO
    x = GMOUSEX() : y = GMOUSEY()
    IF x >= 0 THEN PSET x, y, 11
    VSYNC
LOOP UNTIL GINKEY() = 27
```

See also: [GMOUSEY](#gmousey), [GMOUSEBUTTON](#gmousebutton).

### GMOUSEY

```
GMOUSEY()
```

On the game pane, `GMOUSEY` returns the pointer's y position, or -1 when the pointer is outside the picture. On the other targets it returns 0.

```fasterbasic
PRINT "Pointer at "; GMOUSEX(); ", "; GMOUSEY()
```

See also: [GMOUSEX](#gmousex).

### GMOUSEBUTTON

```
GMOUSEBUTTON(n)
```

On the game pane, `GMOUSEBUTTON` returns 1 when a mouse button is held and 0 when it is not. The buttons are numbered as RISC OS numbers their bits: 1 is ADJUST, 2 is MENU and 3 is SELECT. On the other targets it returns 0.

```fasterbasic
IF GMOUSEBUTTON(3) THEN PSET GMOUSEX(), GMOUSEY(), 11
```

See also: [GMOUSEX](#gmousex), [GMOUSEY](#gmousey).

### GMOUSESCROLL

```
GMOUSESCROLL()
```

`GMOUSESCROLL` returns the scroll wheel's movement. On ROSLIN it always returns 0.

```fasterbasic
s = GMOUSESCROLL()          ' always 0 on ROSLIN
```

See also: [GMOUSEBUTTON](#gmousebutton).

### JOYCOUNT

```
JOYCOUNT()
```

`JOYCOUNT` returns the number of game controllers that are connected, 0 to 4. Controllers may be connected and disconnected while a program runs. The three functions work wherever the program runs, including in a task window. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers.

```fasterbasic
IF JOYCOUNT() = 0 THEN PRINT "Connect a controller, or use the keys."
```

See also: [JOYAXIS](#joyaxis), [JOYBUTTON](#joybutton).

### JOYAXIS

```
JOYAXIS(controller, axis)
```

`JOYAXIS` returns how far a stick or a trigger is pushed. The controller is 0 to 3, or -1 for every controller as one.

| Axis | Is | Values |
|---|---|---|
| 0, 1 | The left stick, x and y | -1 to 1: right and up are positive |
| 2, 3 | The right stick, x and y | -1 to 1 |
| 4, 5 | The left trigger and the right one | 0 to 1 |

A stick at rest gives 0. So does a controller or an axis that does not exist.

```fasterbasic
x = x + JOYAXIS(-1, 0) * 4
y = y - JOYAXIS(-1, 1) * 4   ' up is positive on the stick, and y grows downwards on the screen
```

See also: [JOYBUTTON](#joybutton), [JOYCOUNT](#joycount).

### JOYBUTTON

```
JOYBUTTON(controller, button)
```

`JOYBUTTON` returns 1 while a button is held, and 0 when it is not. The controller is as in [JOYAXIS](#joyaxis). The four buttons under the right thumb are numbered by position.

| Button | Is |
|---|---|
| 0, 1, 2, 3 | The lowest (A, or Cross), the right one, the left one, the top one |
| 4, 5 | The left and the right shoulder button |
| 6, 7 | The left and the right trigger, pulled past a half |
| 8, 9, 10 | Back, Start, and the maker's own button |
| 11, 12 | The left and the right stick, pressed in |
| 13, 14, 15, 16 | The D-pad: up, down, left, right |
| 17, 18 | Share (or Capture), the touchpad |

```fasterbasic
SCREEN 640, 480
x = 320 : y = 240
DO
    GCLS 0
    x = x + JOYAXIS(-1, 0) * 4
    y = y - JOYAXIS(-1, 1) * 4
    IF JOYBUTTON(-1, 0) THEN c = &HFF8000 ELSE c = &HFFFFFF
    CIRCLEF x, y, 12, c
    VSYNC
LOOP UNTIL GINKEY() = 27 OR JOYBUTTON(-1, 9)
```

The buttons pressed since the last reading, and rumble, are available through [SYS](01-sys.md) and the `Gamepad_` SWIs.

See also: [JOYAXIS](#joyaxis), [GKEYDOWN](#gkeydown).

### TEXTWIDTH

```
TEXTWIDTH(text$ [, font])
```

`TEXTWIDTH` returns the width of a text in pixels, which is 8 for each character in either font. Every target returns the same value.

```fasterbasic
msg$ = "Game over"
DRAWTEXT (GSCREENWIDTH() - TEXTWIDTH(msg$)) / 2, 100, msg$, 11
```

See also: [TEXTHEIGHT](#textheight), [DRAWTEXT](#drawtext).

### TEXTHEIGHT

```
TEXTHEIGHT([font])
```

`TEXTHEIGHT` returns the height of a line of text in pixels: 16 for font 1, and 8 for any other font, or for none. Every target returns the same value.

```fasterbasic
DRAWTEXT 10, 10, "Line one", 15
DRAWTEXT 10, 10 + TEXTHEIGHT(), "Line two", 15
```

See also: [TEXTWIDTH](#textwidth), [DRAWTEXT](#drawtext).

## How each target draws

### GraphTask

The graphics statements become [VDU codes](../glossary.md#v) on the program's standard output. The first statement selects screen mode 28 (`VDU 22, 28`). A colour is chosen with `GCOL` and `TINT` codes, after a `VDU 19` palette change when one is needed. Shapes are drawn with `PLOT` codes. A program pixel is scaled to the mode's [OS units](../glossary.md#o), 1280 by 960 for the whole screen, with y turned the right way up. `CIRCLE`, `ELLIPSE` and a filled `TRIANGLE` are RISC OS's own shapes, so their outlines may differ from the game pane's by a pixel. `FILLAREA` is RISC OS's own flood, which fills the background colour only; see [FILLAREA](#fillarea). `GSCROLL` is RISC OS's own block copy of the screen, `PLOT 190`, followed by a filled rectangle for each strip it leaves. All of this applies until the first statement that names a [buffer](#buffers). From `SCREEN` onwards, FasterBASIC also keeps its own copy of what has been drawn, point by point, as the game pane would draw it, because the screen cannot be read back. From the first statement that names a buffer, or that places a sprite, the statements draw into the target buffer in memory, with the game pane's own shapes and text and not RISC OS's. The two display buffers begin as that copy, so the screen does not change, and what RISC OS drew remains until the program changes it. At each `VSYNC` and `FLIP` each run of one entry among the points of the screen that changed is sent as a filled rectangle, `PLOT 101`. The two targets then draw identically. The cost of a changed frame there was measured on one Mac. A screen that changes to one entry, or to bands of a few, takes about a millisecond and 6 to 12 KB of codes; tiles of 16 by 16 take 2 to 4 milliseconds; and a sixteenth of the screen, changed in such tiles, takes under 2. The worst case, a different entry at every point, takes 14 milliseconds for 320 by 240, and 52 for 640 by 480, with 7 MB of codes, which is three frames. Therefore in `!GraphTask` a program that fills the screen with small changes should keep to 320 by 240. The [sprites](#sprites) are composed over that picture first, in memory, and their cost is given in their section. Text is drawn with `VDU 5` at the graphics cursor, and then `VDU 4` returns to text at the text cursor. `DRAWTEXT`'s font 1 is a character size of 8 by 16 (`VDU 23,17,7`), which is restored to 8 by 8 after the text.

Because text output and graphics share one stream, `PRINT` and the graphics statements can be mixed freely in `!GraphTask`.

See also: [GraphTask in the guide](../guide/03-running-programs.md).

### The game pane

The statements draw directly into the pane's shared picture, one byte per pixel, by the program's own processor. `VSYNC` tells `!GamePane` that a frame is ready. If the program was not started by `!GamePane`, its first graphics statement prints `GamePane: this program is not in a game pane: drag it onto !GamePane` and nothing is drawn. From the first statement that names a [buffer](#buffers), `VSYNC` shows the display buffer's window, and at each `VSYNC` and `FLIP` that window is copied into the pane's picture with the [sprites](#sprites) drawn over the copy.

See also: [the game pane in the guide](../guide/03-running-programs.md).

### Command and Wimp task

No graphics are drawn, and `SCREEN` is ignored. The statements that name a [buffer](#buffers) do nothing there, and the functions among them return 0. The [sprite](#sprites) statements do nothing there either, and their functions return 0. `GINKEY` reads the terminal. `GSCREENWIDTH` and `GSCREENHEIGHT` return 640 and 480, `TEXTWIDTH` and `TEXTHEIGHT` return the width and the height of the 8 by 8 font, and the other queries return 0.

See also: [run targets](../guide/03-running-programs.md#run-targets).

## Graphics statements this build cannot run

These are recognised by the compiler. The first group does not compile in this build, with an error naming the missing routine. The second group compiles to nothing.

| Does not compile | Accepted and does nothing |
|---|---|
| `LINEPALETTE`, `PALCYCLE`, `PALFADE`, `PALPULSE`, `PALGRADIENT`, `PALSTROBE`, `PALSTOP`, `PALSTOPALL`, `PALPAUSE`, `PALRESUME`, `SCREENSAVE`, `WAIT FRAMES`, and the functions `PALETTEGET`, `LINEPALETTEGET`, `GFENCE`, `GFENCEDONE`, `GCOLLIDE`, `GCOLLIDERESULT`, `POINT` | `GCOMMIT`, `GWAIT`, `GCOLLIDESETUP`, `GCOLLIDESRC`, `GCOLLIDETEST` |

### GPOKE

```
GPOKE base, offset, value
```

`GPOKE` writes the low 8 bits of `value` to the byte at `base + offset`, with only one check. It is intended for a graphics buffer address from [GBASE](#gbase), and a `base` of 0, which `GBASE` returns when the buffers do not exist, stops the program with an error instead. Any other wrong address causes a [fault](05-environment.md#faults), so do not use it. Use [POKE](01-sys.md#poke) instead, which checks its address.

Errors: `Runtime error: GPOKE's base is 0: no buffer is there`.

See also: [POKE](01-sys.md#poke), [GPEEK](#gpeek).

### GPEEK

```
GPEEK(base, offset)
```

`GPEEK` returns the byte at `base + offset`, from 0 to 255, with only one check: like `GPOKE`, it stops the program with an error when `base` is 0. It is the reading counterpart of `GPOKE`, and has the same danger. Use [PEEK](01-sys.md#peek) instead.

Errors: `Runtime error: GPEEK's base is 0: no buffer is there`.

[What this build provides](../appendix/03-roslin-build.md) lists the sprite statements that do not compile in this build, and the sound statements, none of which play on ROSLIN. The [sprites](#sprites) that this build provides are described in this chapter.

See also: [PEEK](01-sys.md#peek), [GPOKE](#gpoke).

## See also

- [Running programs](../guide/03-running-programs.md)
- [Console input and output](../library/01-console-io.md)
- [Desktop windows with Declaritive](04-desktop.md)

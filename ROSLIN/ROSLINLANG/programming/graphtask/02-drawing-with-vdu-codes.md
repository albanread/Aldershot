# Drawing with VDU codes

A GraphTask program draws by writing VDU codes to its standard output. This chapter lists the codes, the screen modes and the plot codes, and shows the same short drawing in several languages.

## The VDU codes

Each byte from 32 to 126, and from 128 to 255, is a printable character, drawn in the system font. The bytes below 32, and 127, are commands. Each command takes a fixed number of further bytes, its parameters. A coordinate is two bytes, with the low byte first.

| Code | Parameters | Action |
|---|---|---|
| 4 | none | Text is written at the text cursor |
| 5 | none | Text is written at the graphics cursor |
| 7 | none | Sounds the bell |
| 8, 9, 10, 11 | none | Move the text cursor left, right, down and up |
| 12 | none | Clears the text window |
| 13 | none | Moves the text cursor to the start of its line |
| 16 | none | Clears the graphics window |
| 17 | colour | Sets the text colour, as BASIC's `COLOUR` |
| 18 | action, colour | Sets the graphics colour, as `GCOL` |
| 19 | entry, type, red, green, blue | Sets a palette entry. Type 16 takes the red, green and blue values |
| 20 | none | Restores the default colours and palette |
| 22 | mode | Selects a screen mode, as `MODE` |
| 23 | nine bytes | Defines a character, or sets cursors, patterns, tints and character sizes |
| 24 | left, bottom, right, top, two bytes each | Sets the graphics window |
| 25 | plot code, x, y, two bytes each | Plots, as `PLOT` |
| 26 | none | Restores the default windows |
| 28 | left, bottom, right, top | Sets the text window, in characters |
| 29 | x, y, two bytes each | Sets the graphics origin |
| 30 | none | Moves the text cursor to the top left |
| 31 | column, row | Moves the text cursor, as `TAB(x,y)` |
| 127 | none | Deletes the character before the cursor |

## Screen modes

The screen starts in MODE 28, which is 640 by 480 pixels in 256 colours. VDU 22 selects another mode. GraphTask's drivers support the modes 0, 1, 2, 4, 5, 8, 9, 10, 12, 13, 15, 16, 18 to 21 and 24 to 32, all of 256 colours or fewer. MODE 27 is 640 by 480 pixels in 16 colours, and MODE 12 is 640 by 256 pixels in 16 colours, as on RISC OS. An unknown mode selects MODE 28.

The window takes the shape of the mode, and the screen is scaled to fill the window.

## Coordinates

Graphics coordinates are in [OS units](../glossary.md#o), with (0, 0) at the bottom left and y counting upwards. In MODE 27 and MODE 28 one pixel is 2 OS units in each direction, so the screen extends from (0, 0) to (1279, 959). Text positions for VDU 31 are columns and rows of 8 by 8 pixels from the top left, giving 80 columns by 60 rows in those modes.

## Plot codes

VDU 25 is followed by a plot code and a point. The low two bits of the code choose the colour: 0 none, 1 the foreground, 2 inverted and 3 the background. With bit 2 set the point is absolute, and without it the point is relative to the last point. The code divided by 8 chooses the shape. The most commonly used codes are these:

| Code | Action |
|---|---|
| 4 | Move to the point |
| 5 | Draw a line to the point |
| 69 | Plot a point |
| 85 | Fill a triangle with the last two points |
| 101 | Fill a rectangle with the last point as the opposite corner |
| 149 | Draw a circle through the point, centred on the last point |
| 157 | Fill a circle through the point, centred on the last point |

Plot codes from 0 to 207 are drawn: lines, points, fills, triangles, rectangles, parallelograms, flood fills, circles, arcs, segments, sectors, block copies and ellipses. Codes 208 and above, which plot fonts and sprites on RISC OS, are not drawn.

## Colours

In a 16-colour mode, `VDU 18,0,c` sets the graphics colour to colour `c`. In the default palette, 0 to 7 are black, red, green, yellow, blue, magenta, cyan and white. In a 256-colour mode a colour is specified in two parts, six bits of colour to VDU 18 and two bits of tint to VDU 23,17, as each language manual's GraphTask chapter shows. VDU 19 with type 16 sets a palette entry to any red, green and blue values. A program that links libriscos can call `ColourTrans_SetGCOL` with a 24-bit colour instead, and the nearest colour is chosen.

## The same drawing in five languages

Each of these selects MODE 27, draws a red rectangle and a green circle, writes `Press a key` at the top left, and ends when a key is pressed.

BBC BASIC, in a `!BASIC` window:

```basic
MODE 27
GCOL 1
RECTANGLE FILL 100, 100, 400, 300
GCOL 2
CIRCLE FILL 800, 250, 150
PRINT TAB(2, 2) "Press a key"
key% = GET
```

Python:

```python
import sys

out = sys.stdout.buffer

def vdu(*codes):
    out.write(bytes(c & 255 for c in codes))

def plot(k, x, y):
    vdu(25, k, x & 255, x >> 8, y & 255, y >> 8)

vdu(22, 27)                          # MODE 27
vdu(18, 0, 1)                        # GCOL 0,1: red
plot(4, 100, 100); plot(101, 500, 400)
vdu(18, 0, 2)                        # green
plot(4, 800, 250); plot(157, 950, 250)
vdu(31, 2, 2)                        # TAB(2, 2)
out.write(b"Press a key")
out.flush()
sys.stdin.buffer.read(1)
```

Lua:

```lua
local function vdu(...) io.write(string.char(...)) end
local function plot(k, x, y)
  vdu(25, k, x % 256, math.floor(x / 256), y % 256, math.floor(y / 256))
end

vdu(22, 27)                          -- MODE 27
vdu(18, 0, 1)                        -- red
plot(4, 100, 100) plot(101, 500, 400)
vdu(18, 0, 2)                        -- green
plot(4, 800, 250) plot(157, 950, 250)
vdu(31, 2, 2)
io.write("Press a key")
io.stdout:flush()
io.read(1)
```

Tcl:

```tcl
chan configure stdout -translation binary
chan configure stdin -translation binary
proc vdu {args} { puts -nonewline [binary format c* $args] }
proc plot {k x y} { vdu 25 $k [expr {$x & 255}] [expr {$x >> 8}] [expr {$y & 255}] [expr {$y >> 8}] }

vdu 22 27
vdu 18 0 1
plot 4 100 100; plot 101 500 400
vdu 18 0 2
plot 4 800 250; plot 157 950 250
vdu 31 2 2
puts -nonewline "Press a key"
flush stdout
read stdin 1
```

C, which needs no library:

```c
#include <stdio.h>

static void vdu(int c) { putchar(c); }
static void word(int v) { vdu(v & 255), vdu((v >> 8) & 255); }
static void plot(int k, int x, int y) { vdu(25), vdu(k), word(x), word(y); }

int main(void)
{
    vdu(22), vdu(27);                       /* MODE 27 */
    vdu(18), vdu(0), vdu(1);                /* red */
    plot(4, 100, 100), plot(101, 500, 400);
    vdu(18), vdu(0), vdu(2);                /* green */
    plot(4, 800, 250), plot(157, 950, 250);
    vdu(31), vdu(2), vdu(2);
    printf("Press a key");
    fflush(stdout);
    getchar();
    return 0;
}
```

Each language writes the same bytes. Each flushes its output before it waits for a key, because standard output is a pipe here, and a pipe's output is kept in a buffer until it is flushed.

## Other languages

| Language | How it draws |
|---|---|
| Mojo | The `riscos.vdu` module, which draws as BBC BASIC does: `mode`, `gcol`, `plot`, `circle` |
| FasterBASIC | Its graphics statements, which become VDU codes in GraphTask |
| BCPL, Modula-2, Forth | Their VDU and graphics libraries |
| Lua | Also `riscos.sys("OS_Plot", code, x, y)` and the other VDU SWIs |
| Common Lisp, Scheme, Smalltalk | Their game pane calls, which GraphTask draws as VDU codes |
| Python, Tcl | Also their `gamepane` modules, which write VDU codes in GraphTask |

[Targets by language](../languages/01-targets-by-language.md#graphtask-programs) lists the chapter of each manual.

## See also

- [What GraphTask is](01-what-graphtask-is.md)
- [Input, frames and limits](03-input-frames-and-limits.md)
- [The screen and VDU codes](../../bbcbasic/riscos/07-the-screen-and-vdu.md) in the BBC BASIC manual, for the VDU 23 codes and the screen modes

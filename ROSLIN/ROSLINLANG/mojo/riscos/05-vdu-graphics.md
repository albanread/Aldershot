# riscos.vdu

`riscos.vdu` draws as BBC BASIC draws. Its functions are BASIC's graphics statements under the same names, where Mojo allows: `MODE`, `CLS`, `CLG`, `COLOUR`, `GCOL`, `MOVE`, `DRAW`, `PLOT`, `POINT`, `LINE`, `CIRCLE`, `ELLIPSE`, `RECTANGLE`, `FILL`, `ORIGIN`, `VDU` and `WAIT`. Coordinates are OS units, with the origin at the bottom left, as in BASIC. The calls are OS_WriteC and OS_Plot, ColourTrans for colours given by red, green and blue, and OS_Byte and OS_ReadModeVariable.

```mojo
from riscos import vdu


def main():
    vdu.mode(28)
    vdu.gcol_rgb(255, 200, 0)
    vdu.circle_fill(640, 512, 200)
    vdu.gcol_rgb(0, 0, 160)
    vdu.text_at(520, 520, "Hello")
```

## Where VDU output goes

The same calls draw in two different places, depending on what the program is.

- **A program that is not a Wimp task** writes its VDU codes to standard output as bytes. When it is run by `!GraphTask`, a ROSLIN application whose window is a screen for such a program, the codes are drawn. When it is run in a task window, they are not drawn, because the task window shows text only. [!Code](../guide/03-code-ide.md) runs such a program in GraphTask when Run is set to GraphTask (F7), and reports `Run in GraphTask (F7, or the Project menu) gives it a screen` when it is run in the task window.
- **A Wimp task** draws into a window while it redraws it. During a redraw, between Wimp_RedrawWindow and the last Wimp_GetRectangle, VDU codes, OS_Plot and the colour calls draw into the rectangle being redrawn, with the graphics window set to it and the origin at the screen's bottom left. [`desktop.WimpApp.redraw`](07-desktop-applications.md#wimpappredraw) is called at that point, so a desktop program's redraw handler calls these functions with screen coordinates, which [`Redraw.x`](07-desktop-applications.md#redrawx) and [`Redraw.y`](07-desktop-applications.md#redrawy) provide.

A program that `print`s as well as drawing mixes the two in one stream, which `!GraphTask` shows as text on its screen.

On ROSLIN, OS_ReadModeVariable always describes the desktop's screen at 32 bits a pixel, with two OS units to a pixel each way, whichever mode is queried. Therefore [`screen_width`](#screen_width), [`screen_height`](#screen_height) and [`mode_variable`](#mode_variable) return the desktop's size even for a program in GraphTask, whose screen is the mode it chose.

## Constants

### PLOT codes

OS_Plot's codes, to which a mode is added: +0 to +3 are relative to the graphics cursor, +4 to +7 absolute. See [plot](#plot).

| Constant | Value | Plots |
|---|---|---|
| `PLOT_MOVE` | 4 | A move, absolute |
| `PLOT_DRAW` | 5 | A line, absolute, in the foreground colour |
| `PLOT_POINT` | 69 | A point |
| `PLOT_TRIANGLE_FILL` | 85 | A filled triangle |
| `PLOT_RECTANGLE_FILL` | 101 | A filled rectangle |
| `PLOT_FLOOD_FILL` | 133 | A flood fill |
| `PLOT_CIRCLE` | 149 | A circle outline |
| `PLOT_CIRCLE_FILL` | 157 | A filled circle |
| `PLOT_ELLIPSE` | 197 | An ellipse outline |
| `PLOT_ELLIPSE_FILL` | 205 | A filled ellipse |

### GCOL actions

| Constant | Value | The colour is |
|---|---|---|
| `ACTION_SET` | 0 | Stored |
| `ACTION_OR` | 1 | ORed with the screen |
| `ACTION_AND` | 2 | ANDed with the screen |
| `ACTION_EOR` | 3 | Exclusive-ORed with the screen |
| `ACTION_INVERT` | 4 | Ignored: the screen is inverted |

### Mode variables

| Constant | Value | Variable |
|---|---|---|
| `XEIG_FACTOR` | 4 | OS units per pixel across, as a power of two |
| `YEIG_FACTOR` | 5 | OS units per pixel up, as a power of two |
| `LOG2_BPP` | 9 | Bits per pixel, as a power of two |
| `XWIND_LIMIT` | 11 | The screen's width in pixels, less one |
| `YWIND_LIMIT` | 12 | The screen's height in pixels, less one |

The module also defines the SWI numbers `OS_WriteC` (&00), `OS_Write0` (&02), `OS_Byte` (&06), `OS_Mouse` (&1C), `OS_ReadModeVariable` (&35), `OS_ReadVduVariables` (&31), `OS_Plot` (&45), `ColourTrans_SetGCOL` (&40743) and `ColourTrans_SetTextColour` (&40761).

## VDU codes and text

### vdu

```
vdu(*codes: Int) -> None
```

Sends bytes to the VDU drivers, as BASIC's `VDU a, b, c` does. Each value's low 8 bits are sent.

See also: [vdu_word](#vdu_word).

### vdu_word

```
vdu_word(n: Int) -> None
```

Sends a 16-bit value, low byte first: BASIC's `VDU n;`.

See also: [vdu](#vdu), [write](#write).

### write

```
write(text: String) -> None
```

Writes text at the text cursor, or at the graphics cursor after `vdu5` (OS_Write0). Unlike `print`, nothing is added after it.

See also: [vdu_word](#vdu_word), [newline](#newline).

### newline

```
newline() -> None
```

Moves to the start of the next line (VDU 13, 10).

See also: [write](#write), [text_at](#text_at).

### text_at

```
text_at(x: Int, y: Int, text: String) -> None
```

Draws text with its top left at a point, in the graphics colour: VDU 5, a move, the text, VDU 4. While the text is written, wrapping at the graphics window's edge is turned off (VDU 23,16), so text that passes the edge is clipped, not moved to the next line. This matters in a redraw, whose graphics window may be a narrow strip.

See also: [newline](#newline), [vdu5](#vdu5).

### vdu5

```
vdu5() -> None
```

Text is drawn at the graphics cursor, in the graphics colour (VDU 5).

See also: [text_at](#text_at), [vdu4](#vdu4).

### vdu4

```
vdu4() -> None
```

Text returns to the text cursor (VDU 4).

See also: [vdu5](#vdu5), [tab](#tab).

### tab

```
tab(x: Int, y: Int) -> None
```

Moves the text cursor to column `x`, row `y` (VDU 31): BASIC's `PRINT TAB(x, y)`.

See also: [vdu4](#vdu4), [cursor_off](#cursor_off).

### cursor_off

```
cursor_off() -> None
```

Hides the text cursor (VDU 23, 1, 0; 0; 0; 0;).

See also: [tab](#tab), [cursor_on](#cursor_on).

### cursor_on

```
cursor_on() -> None
```

Shows the text cursor (VDU 23, 1, 1; 0; 0; 0;).

See also: [cursor_off](#cursor_off), [beep](#beep).

### beep

```
beep() -> None
```

Sounds the bell (VDU 7).

See also: [cursor_on](#cursor_on).

## The screen

### mode

```
mode(m: Int) -> None
```

Changes the screen mode (VDU 22): BASIC's `MODE m`. The screen is cleared, and the colours and windows are reset. Under `!GraphTask` this sets the size and colours of its screen. For example, mode 28 is 640 by 480 pixels in 256 colours, and mode 12 is 640 by 480 in 16 colours.

See also: [cls](#cls).

### cls

```
cls() -> None
```

Clears the text window to the text background colour (VDU 12).

See also: [mode](#mode), [clg](#clg).

### clg

```
clg() -> None
```

Clears the graphics window to the graphics background colour (VDU 16).

See also: [cls](#cls), [origin](#origin).

### origin

```
origin(x: Int, y: Int) -> None
```

Moves the graphics origin (VDU 29): BASIC's `ORIGIN x, y`.

See also: [clg](#clg), [graphics_window](#graphics_window).

### graphics_window

```
graphics_window(x0: Int, y0: Int, x1: Int, y1: Int) -> None
```

Restricts graphics to a rectangle, in OS units from the origin (VDU 24).

See also: [origin](#origin), [default_windows](#default_windows).

### default_windows

```
default_windows() -> None
```

Sets the text and graphics windows back to the whole screen, and the origin to the bottom left (VDU 26).

See also: [graphics_window](#graphics_window), [wait](#wait).

### wait

```
wait() -> None
```

Waits for the start of the next frame (OS_Byte 19): BASIC's `WAIT`. Drawing immediately after it, into a hidden bank, keeps movement smooth. On ROSLIN, a program in `!GraphTask` waits for its next fiftieth of a second, and elsewhere the wait is 20 ms.

See also: [default_windows](#default_windows), [write_bank](#write_bank).

### write_bank

```
write_bank(bank: Int) -> None
```

Chooses the screen bank that drawing is sent to, counting from 1 (OS_Byte 112). With `display_bank`, a program draws one frame while showing the last. Under `!GraphTask` the calls are passed to its own VDU drivers, in the program's output, so a frame drawn in the bank that is not shown is never seen half drawn. Elsewhere there is one bank, and these calls do nothing.

See also: [wait](#wait), [display_bank](#display_bank).

### display_bank

```
display_bank(bank: Int) -> None
```

Chooses the screen bank that is shown, counting from 1 (OS_Byte 113).

See also: [write_bank](#write_bank), [mode_variable](#mode_variable).

### mode_variable

```
mode_variable(variable: Int, mode: Int = -1) -> Int
```

A mode variable of a mode, or of the current one (OS_ReadModeVariable): `XWIND_LIMIT`, `LOG2_BPP` and the others. See [where VDU output goes](#where-vdu-output-goes) for what ROSLIN returns.

See also: [display_bank](#display_bank), [screen_width](#screen_width).

### screen_width

```
screen_width() -> Int
```

The screen's width in OS units.

See also: [mode_variable](#mode_variable), [screen_height](#screen_height).

### screen_height

```
screen_height() -> Int
```

The screen's height in OS units.

See also: [screen_width](#screen_width), [pixel_size](#pixel_size).

### pixel_size

```
pixel_size() -> Int
```

The width of a pixel in OS units (1 shifted left by XEigFactor), which is the step to use when drawing a line of single pixels.

See also: [screen_height](#screen_height).

## Colours

### rgb

```
rgb(red: Int, green: Int, blue: Int) -> Int
```

A colour as a RISC OS palette entry, &BBGGRR00, which is the form that ColourTrans, the Font Manager and the Draw module accept. Each component is 0 to 255.

See also: [colour](#colour).

### colour

```
colour(c: Int) -> None
```

Sets the text colour to a colour number, where 128 and above sets the background (VDU 17): BASIC's `COLOUR c`.

See also: [rgb](#rgb), [gcol](#gcol).

### gcol

```
gcol(c: Int, action: Int = ACTION_SET) -> None
```

Sets the graphics colour to a colour number, with an action, where 128 and above sets the background (VDU 18): BASIC's `GCOL action, c`.

See also: [colour](#colour), [gcol_rgb](#gcol_rgb).

### gcol_rgb

```
gcol_rgb(red: Int, green: Int, blue: Int, action: Int = ACTION_SET, background: Bool = False) -> None
```

Sets the graphics colour by its red, green and blue, 0 to 255 (ColourTrans_SetGCOL): BASIC's `GCOL r, g, b`. The nearest colour available in the mode is used, dithered in modes with few colours. With `background=True` it sets the background colour.

On ROSLIN, a program that is not a Wimp task sends the nearest colour of a 256-colour mode, as a GCOL and a tint, which is what `!GraphTask` draws with. In a redraw the colour itself is used.

See also: [gcol](#gcol), [colour_rgb](#colour_rgb).

### colour_rgb

```
colour_rgb(red: Int, green: Int, blue: Int, background: Bool = False) -> None
```

Sets the text colour by its red, green and blue (ColourTrans_SetTextColour): BASIC's `COLOUR r, g, b`.

```mojo
from riscos import vdu


def main():
    vdu.mode(28)
    vdu.colour_rgb(255, 255, 255)
    vdu.colour_rgb(0, 0, 80, background=True)
    vdu.cls()
    vdu.tab(4, 2)
    vdu.write("Colours")
    for i in range(8):
        vdu.gcol_rgb(i * 32, 255 - i * 32, 128)
        vdu.rectangle_fill(100 + i * 130, 300, 120, 300)
```

See also: [gcol_rgb](#gcol_rgb).

## Drawing

### plot

```
plot(k: Int, x: Int, y: Int) -> None
```

BASIC's `PLOT k, x, y` (OS_Plot). `k` is a shape plus a mode. See [PLOT codes](#plot-codes).

See also: [move](#move).

### move

```
move(x: Int, y: Int) -> None
```

Moves the graphics cursor: BASIC's `MOVE x, y`.

See also: [plot](#plot), [move_by](#move_by).

### move_by

```
move_by(dx: Int, dy: Int) -> None
```

Moves the graphics cursor by an amount: BASIC's `MOVE BY dx, dy`.

See also: [move](#move), [draw](#draw).

### draw

```
draw(x: Int, y: Int) -> None
```

Draws a line from the graphics cursor to a point: BASIC's `DRAW x, y`.

See also: [move_by](#move_by), [draw_by](#draw_by).

### draw_by

```
draw_by(dx: Int, dy: Int) -> None
```

Draws a line by an amount: BASIC's `DRAW BY dx, dy`.

See also: [draw](#draw), [point](#point).

### point

```
point(x: Int, y: Int) -> None
```

Plots a point: BASIC's `POINT x, y`.

See also: [draw_by](#draw_by), [line](#line).

### line

```
line(x0: Int, y0: Int, x1: Int, y1: Int) -> None
```

Draws a line between two points: BASIC's `LINE`.

See also: [point](#point), [rectangle](#rectangle).

### rectangle

```
rectangle(x: Int, y: Int, width: Int, height: Int) -> None
```

Draws a rectangle's outline from its bottom left corner: BASIC's `RECTANGLE x, y, w, h`.

See also: [line](#line), [rectangle_fill](#rectangle_fill).

### rectangle_fill

```
rectangle_fill(x: Int, y: Int, width: Int, height: Int) -> None
```

Fills a rectangle from its bottom left corner: BASIC's `RECTANGLE FILL x, y, w, h`.

See also: [rectangle](#rectangle), [triangle_fill](#triangle_fill).

### triangle_fill

```
triangle_fill(x0: Int, y0: Int, x1: Int, y1: Int, x2: Int, y2: Int) -> None
```

Fills a triangle: two moves and PLOT 85.

See also: [rectangle_fill](#rectangle_fill), [circle](#circle).

### circle

```
circle(x: Int, y: Int, radius: Int) -> None
```

Draws a circle's outline: BASIC's `CIRCLE x, y, r`.

See also: [triangle_fill](#triangle_fill), [circle_fill](#circle_fill).

### circle_fill

```
circle_fill(x: Int, y: Int, radius: Int) -> None
```

Fills a circle: BASIC's `CIRCLE FILL x, y, r`.

See also: [circle](#circle), [ellipse](#ellipse).

### ellipse

```
ellipse(x: Int, y: Int, a: Int, b: Int) -> None
```

Draws an ellipse's outline, `a` across and `b` up from its centre: BASIC's `ELLIPSE x, y, a, b`.

See also: [circle_fill](#circle_fill), [ellipse_fill](#ellipse_fill).

### ellipse_fill

```
ellipse_fill(x: Int, y: Int, a: Int, b: Int) -> None
```

Fills an ellipse: BASIC's `ELLIPSE FILL x, y, a, b`.

See also: [ellipse](#ellipse), [fill](#fill).

### fill

```
fill(x: Int, y: Int) -> None
```

Flood-fills the area of background colour around a point: BASIC's `FILL x, y`.

```mojo
from riscos import vdu


def main():
    vdu.mode(28)
    vdu.gcol_rgb(60, 150, 60)
    vdu.ellipse_fill(640, 200, 500, 150)
    vdu.gcol_rgb(200, 190, 170)
    vdu.rectangle_fill(500, 250, 280, 200)
    vdu.gcol_rgb(170, 50, 40)
    vdu.triangle_fill(480, 450, 800, 450, 640, 600)
    vdu.gcol_rgb(0, 0, 0)
    vdu.rectangle(500, 250, 280, 200)
    vdu.line(0, 50, 1280, 50)
    vdu.text_at(520, 700, "A house")
```

See also: [ellipse_fill](#ellipse_fill).

## The mouse

### Mouse

```
struct Mouse(Copyable, Movable)
```

The pointer's position and its buttons. Its fields are `x` and `y`, in OS units, and `buttons`: 4 for Select, 2 for Menu and 1 for Adjust, added together.

See also: [mouse](#mouse-1).

### mouse

```
mouse() -> Mouse
```

The pointer's position and the buttons held (OS_Mouse): BASIC's `MOUSE x, y, b`.

See also: [Mouse](#mouse).

## An animation

This program, a shorter form of the Shapes example, spins a star over a still picture. Each frame is drawn in the bank that is not shown, then shown after `wait`:

```mojo
from std.math import sin, cos
from riscos import vdu, system

comptime PI = 3.141592653589793


def star(cx: Int, cy: Int, r: Int, turn: Float64):
    for k in range(10):
        var a0 = turn + PI * Float64(k) / 5.0
        var a1 = turn + PI * Float64(k + 1) / 5.0
        var r0 = r if k % 2 == 0 else r * 2 // 5
        var r1 = r if k % 2 == 1 else r * 2 // 5
        vdu.triangle_fill(cx, cy,
                          cx + Int(Float64(r0) * sin(a0)), cy + Int(Float64(r0) * cos(a0)),
                          cx + Int(Float64(r1) * sin(a1)), cy + Int(Float64(r1) * cos(a1)))


def main():
    vdu.mode(28)
    vdu.cursor_off()
    var bank = 1
    for frame in range(500):
        bank = 3 - bank
        vdu.write_bank(bank)
        vdu.gcol_rgb(20, 40, 120)
        vdu.rectangle_fill(0, 0, 1280, 960)
        vdu.gcol_rgb(255, 255, 255)
        star(640, 480, 200, Float64(frame) * 0.05)
        vdu.wait()
        vdu.display_bank(bank)
        if system.inkey(0) != -1:
            break
    vdu.cursor_on()
```

## See also

- [Sprites and fonts](06-sprites-and-fonts.md)
- [Desktop applications: redraw](07-desktop-applications.md#wimpappredraw)
- [Kinds of program](../guide/04-kinds-of-program.md)

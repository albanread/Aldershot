# VDU graphics

On RISC OS a program draws on the screen by writing [VDU](../glossary.md#v) codes, which are printable characters, and control codes followed by a fixed number of bytes of parameters. RISC OS's VDU drivers turn the stream into text and graphics. On ROSLIN, `!GraphTask` gives a program its own screen and draws its VDU stream in a desktop window. A Modula-2 program writes VDU codes through the SWIs `OS_WriteC` and `OS_Plot`.

## Where to run a VDU program

Run a program that draws with VDU codes in GraphTask:

1. In the IDE, press F7 until the status shows `F5 runs it in: GraphTask`, and press F5.
2. Or drag the program's file onto `!GraphTask`.

A VDU program run in the Task window is drawn there, in its block. The IDE's output pane shows its text but not its graphics. The examples `Figures` and `Bounce` are VDU programs.

## Writing VDU codes

`OS_WriteC`, SWI number 0, writes one byte to the VDU stream. A small procedure makes this convenient:

```modula2
VAR r: SWI.Regs;

PROCEDURE Vdu (c: CARDINAL);
BEGIN r[0] := c; SWI.Call(0, r) END Vdu;
```

Text written with `STextIO` is sent to the same stream, so text and VDU codes can be mixed.

### Common VDU codes

| Code | Parameters | Effect |
|---|---|---|
| 4 | | Write text at the text cursor |
| 5 | | Write text at the graphics cursor |
| 12 | | Clear the text window |
| 16 | | Clear the graphics window |
| 17 | colour | Set the text colour; add 128 for the background |
| 18 | action, colour | Set the graphics colour |
| 19 | logical, physical, red, green, blue | Change the palette |
| 22 | mode | Change the screen mode |
| 25 | k, x low, x high, y low, y high | Plot; the same as `OS_Plot` |
| 30 | | Move the text cursor to the top left |
| 31 | x, y | Move the text cursor to column x, row y |

```modula2
PROCEDURE At (col, row: CARDINAL);
BEGIN Vdu(31); Vdu(col); Vdu(row) END At;

PROCEDURE Ink (n: CARDINAL);
BEGIN Vdu(17); Vdu(n) END Ink;

At(2, 2); Ink(3); WriteString("frame "); WriteInt(frame, 4)
```

## Drawing with OS_Plot

`OS_Plot` takes a plot code in R0 and a point in R1 and R2. Coordinates are in OS units, with (0, 0) at the bottom left of the screen, and a pixel is usually two OS units across. The plot code selects the action, and the point is the end of a line or a corner of a shape. Most shapes use the last points visited as their other corners, so a shape starts with one or two moves.

| Code | Action |
|---|---|
| 4 | Move to the point |
| 5 | Draw a line to the point |
| 85 | Fill a triangle with the last two points |
| 101 | Fill a rectangle with the last point as the opposite corner |
| 149 | Draw a circle outline; the last point is the centre and this point is on the circle |
| 157 | Fill a circle; the last point is the centre and this point is on the circle |

```modula2
PROCEDURE Plot (k, x, y: INTEGER);
BEGIN
  r[0] := k; r[1] := VAL(CARDINAL32, x); r[2] := VAL(CARDINAL32, y);
  SWI.CallName("OS_Plot", r)
END Plot;

Plot(4, 100, 100); Plot(101, 500, 400);       (* a filled rectangle *)
Plot(4, 800, 250); Plot(157, 950, 250)        (* a disc of radius 150 *)
```

## Colours

`ColourTrans_SetGCOL` sets the graphics colour from a 24-bit colour in the form &BBGGRR00:

```modula2
PROCEDURE Colour (bgr: CARDINAL32);
BEGIN
  r[0] := bgr; r[1] := 0; r[2] := 0; r[3] := 0; r[4] := 0;
  SWI.CallName("ColourTrans_SetGCOL", r)
END Colour;

Colour(0000FF00H)      (* red *)
```

## The size of the screen

`OS_ReadModeVariable` reads the properties of the screen mode. With R0 = -1 (written `0FFFFFFFFH`) it reads the current mode, and R1 selects the variable:

| R1 | Variable |
|---|---|
| 4 | The x eigen factor: OS units to a pixel are 2 to its power |
| 5 | The y eigen factor |
| 9 | The log of the bits per pixel |
| 11 | The width in pixels, less one |
| 12 | The height in pixels, less one |

```modula2
PROCEDURE ModeVar (n: CARDINAL32): CARDINAL32;
BEGIN r[0] := 0FFFFFFFFH; r[1] := n; SWI.CallName("OS_ReadModeVariable", r); RETURN r[2] END ModeVar;

width := ModeVar(11) + 1
```

## Animation

To animate, draw a frame, wait, erase what moved and draw it again. `OS_ReadMonotonicTime` returns the time in centiseconds:

```modula2
PROCEDURE Wait (cs: CARDINAL32);
VAR t: CARDINAL32;
BEGIN
  SWI.CallName("OS_ReadMonotonicTime", r); t := r[0] + cs;
  REPEAT SWI.CallName("OS_ReadMonotonicTime", r) UNTIL r[0] >= t
END Wait;
```

For games, the game pane is often easier, because it has a frame loop, keys and a fixed picture size. See [The game pane](04-gamepane.md).

## See also

- [SWIs](01-swis.md)
- [The game pane](04-gamepane.md)
- [Run targets and bundles](../guide/06-run-targets-and-bundles.md)

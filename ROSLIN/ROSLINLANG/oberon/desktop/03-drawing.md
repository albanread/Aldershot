# Drawing

There are two ways to draw. A `View` is drawn by the program. In a `Drawing` the program places shapes, which remain until it removes them.

## A View

The program extends `Wimp.View` and replaces `Draw`.

```oberon
MODULE Clock;
  IMPORT Wimp, Dates, Math;

  CONST Name* = "Clock"; Purpose* = "Tells the time";

  TYPE
    App = POINTER TO RECORD (Wimp.Application) END;
    Face = POINTER TO RECORD (Wimp.View) time: Dates.Time END;
    Main = POINTER TO RECORD (Wimp.Window) face: Face END;

  VAR app: App;

  (* A hand, or a mark: part is how far round it is, from 0 to 1 *)
  PROCEDURE Hand (VAR g: Wimp.Canvas; part: REAL; from, to, thickness, colour: INTEGER);
    VAR x, y, s, c: REAL;
  BEGIN
    x := g.width / 2; y := g.height / 2; s := Math.sin(2 * Math.pi * part); c := Math.cos(2 * Math.pi * part);
    g.Stroke(ENTIER(x + from * s), ENTIER(y - from * c), ENTIER(x + to * s), ENTIER(y - to * c), thickness, colour)
  END Hand;

  PROCEDURE (f: Face) Draw (VAR g: Wimp.Canvas);
    VAR i, r: INTEGER; minutes: REAL;
  BEGIN
    r := MIN(g.width, g.height) DIV 2 - 10;
    FOR i := 0 TO 11 DO Hand(g, i / 12, r - 20, r, 6, Wimp.black) END;
    minutes := f.time.minute + f.time.second / 60;
    Hand(g, (f.time.hour + minutes / 60) / 12, 0, r DIV 2, 14, Wimp.black);
    Hand(g, minutes / 60, 0, r * 3 DIV 4, 8, Wimp.black);
    Hand(g, f.time.second / 60, 0, r - 30, 4, Wimp.RGB(200, 0, 0))
  END Draw;

  PROCEDURE (w: Main) Build;
  BEGIN
    w.SetTitle("Clock"); NEW(w.face); w.View(w.face, 400, 400); w.SetTick(100)
  END Build;

  PROCEDURE (w: Main) Update;
    VAR date: Dates.Date;
  BEGIN
    Dates.Now(date, w.face.time); w.face.Redraw
  END Update;

  PROCEDURE (a: App) Start;
    VAR w: Main;
  BEGIN
    NEW(w); w.Open
  END Start;

BEGIN
  NEW(app); app.Run(Name, Purpose, 0)
END Clock.
```

`Draw` is called whenever the desktop needs the picture, for example after another window has been in front of it. It therefore draws what the program knows, and changes nothing. When something has changed, call `Redraw`, and the desktop asks again. The picture is initially white.

`SetTick(100)` asks for a tick every 100 hundredths of a second. This program does nothing on a tick itself, because `Update` follows each one.

### Where things are

Positions are in OS units from the View's top left, with y increasing downwards. Two OS units are usually one pixel. `g.width` and `g.height` give the size of the View, which changes with the window.

| `Canvas` | |
|---|---|
| `Line(x0, y0, x1, y1, colour)` | a thin line |
| `Stroke(x0, y0, x1, y1, thickness, colour)` | a thick line, with round ends |
| `Rect(x, y, width, height, colour)` | filled |
| `Frame(x, y, width, height, colour)` | the outline only |
| `Triangle(x0, y0, x1, y1, x2, y2, colour)` | filled |
| `Disc(x, y, radius, colour)`, `Circle(x, y, radius, colour)` | filled, and the outline only |
| `Words(x, y, s, font, colour)` | text. The letters stand on the line at y, so most of each is above it, and begin at x. `font` is 0 for the desktop's font, or a value from `RiscOS.Font(name, size)` |
| `WidthOf(s, font)` | the width that text would have |
| `Sprite(name, x, y)` | one of the desktop's sprites, with its top left at that position |

A colour is `Wimp.RGB(red, green, blue)`, each from 0 to 255, or `Wimp.black` or `Wimp.white`.

### The pointer

These are the View's own procedures, which the program replaces, as in `PROCEDURE (v: Paper) Pressed (x, y, button: INTEGER)`. Each receives the position in the View, and all the parameters are `INTEGER`s.

| | |
|---|---|
| `Pressed(x, y, button)` | a button was pressed, either `Wimp.select` or `Wimp.adjust` |
| `Dragged(x, y)` | the pointer moved with the button held |
| `Released(x, y)` | the button was released |
| `DoubleClicked(x, y)` | |

The program calls these:

| | |
|---|---|
| `Redraw` | all of it has changed |
| `RedrawPart(x, y, width, height)` | only this part, which is quicker |
| `Width()`, `Height()` | its size |

The example Sketch, on the File menu under Examples, draws with the pointer, and supports undo.

## A Drawing

`w.Drawing(width, height)` in `Build` creates one. Each shape in it has a name.

| | |
|---|---|
| `Rect(name, x, y, width, height, colour, drag)` | if `drag` is `TRUE`, the user may move it |
| `Oval(name, x, y, width, height, colour, drag)` | |
| `Line(name, x0, y0, x1, y1, colour, thickness)` | |
| `Words(name, x, y, text, size, colour)` | `size` is in points |
| `Move(name, dx, dy)` | moves a shape by that amount |
| `SetColour(name, colour)` | |
| `Raise(name)` | brings it in front of the others |
| `Delete(name)`, `Clear` | remove one shape, and all of them |

Two of the window's procedures are called:

| | |
|---|---|
| `Clicked(g, name)` | a shape in the drawing g was clicked |
| `Moved(g, name, dx, dy)` | the user has moved a shape, by that amount |

The example Planner has furniture that can be dragged around a room.

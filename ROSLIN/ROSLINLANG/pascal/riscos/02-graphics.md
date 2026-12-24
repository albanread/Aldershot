# Graphics

The unit `Graph` draws lines, shapes and text in sixteen colours, on a screen of 640 by 480 dots. It uses the names of Turbo Pascal's graphics, so programs and books written for that can be used. Write `uses Graph;` to use it.

## Running a program that draws

The pictures appear in `!GraphTask`, which gives a program a screen in a window.

- In the editor, press F7 until it shows `F5 runs it in: GraphTask`, and then press F5.
- Or drag the program's file to `!GraphTask`.

Graphics are not available anywhere else, and `InitGraph` reports this.

## Beginning

`InitGraph(DRIVER, MODE, '')` starts graphics. The two variables are `Integer`s, and the first has the value `Detect`. `CloseGraph` returns to text. The picture stays in the window after the program has ended.

```pascal graph
program House;
uses Graph;
var
  driver, mode: Integer;
begin
  driver := Detect;
  InitGraph(driver, mode, '');
  if GraphResult <> grOk then begin
    Writeln('Run this in !GraphTask');
    Halt(1)
  end;

  SetFillStyle(SolidFill, LightBlue);
  Bar(0, 0, GetMaxX, 300);
  SetFillStyle(SolidFill, Green);
  Bar(0, 301, GetMaxX, GetMaxY);

  SetColor(White);
  SetFillStyle(SolidFill, Yellow);
  Bar(220, 200, 420, 360);
  Rectangle(220, 200, 420, 360);
  SetFillStyle(SolidFill, Brown);
  Bar(300, 280, 340, 360);

  SetColor(Red);
  Line(200, 200, 320, 110);
  Line(320, 110, 440, 200);
  Line(440, 200, 200, 200);

  SetColor(Yellow);
  SetFillStyle(SolidFill, Yellow);
  FillEllipse(540, 80, 40, 40);

  SetColor(White);
  SetTextJustify(CenterText, TopText);
  OutTextXY(320, 400, 'Home');
  CloseGraph
end.
```

![The house, its roof as lines, and the sun](../pictures/house.png)

The dot 0, 0 is at the top left. X increases to the right, up to `GetMaxX`, which is 639, and Y increases downwards, up to `GetMaxY`, which is 479.

## Colours

The numbers 0 to 15 are the colours `Black`, `Blue`, `Green`, `Cyan`, `Red`, `Magenta`, `Brown`, `LightGray`, `DarkGray`, `LightBlue`, `LightGreen`, `LightCyan`, `LightRed`, `LightMagenta`, `Yellow` and `White`.

| Call | Does |
|---|---|
| `SetColor(C)` | sets the colour of lines and text. It is `White` initially |
| `SetFillStyle(PATTERN, C)` | sets the colour that shapes are filled with. Every pattern is solid, except `EmptyFill`, which is the background's colour |
| `SetBkColor(C)` | sets the colour that `ClearDevice` clears to |
| `GetColor`, `GetBkColor` | are the two colours |
| `GetMaxColor` | is 15 |
| `SetRGBPalette(N, R, G, B)` | changes the colour N, including where it has already been drawn. The three values are from 0 to 255 |

Both `Crt` and `Graph` have names for the colours, and they are the same numbers and colours.

## Lines

There is a current point, from which some lines continue. It starts at 0, 0.

| Call | Draws |
|---|---|
| `Line(X1, Y1, X2, Y2)` | a line. The current point does not move |
| `LineTo(X, Y)` | a line from the current point, which moves to its end |
| `LineRel(DX, DY)` | the same, by that distance to the right and down |
| `MoveTo(X, Y)`, `MoveRel(DX, DY)` | nothing, but move the current point |
| `Rectangle(X1, Y1, X2, Y2)` | the four sides |
| `DrawPoly(N, POINTS)` | lines through N points, which are an array of `PointType` |
| `PutPixel(X, Y, C)` | one dot in the colour C |

`GetX` and `GetY` are the current point.

```pascal graph
program Star;
uses Graph;
var
  driver, mode, i: Integer;
  angle: Real;
begin
  driver := Detect;
  InitGraph(driver, mode, '');
  SetColor(LightCyan);
  MoveTo(320 + 200, 240);
  for i := 1 to 9 do begin
    angle := i * 160 * Pi / 180;
    LineTo(320 + Round(200 * Cos(angle)), 240 - Round(200 * Sin(angle)))
  end;
  CloseGraph
end.
```

![A star of nine points](../pictures/star.png)

## Round things

Angles are in degrees, measured anticlockwise from the right.

| Call | Draws |
|---|---|
| `Circle(X, Y, R)` | a circle around X, Y |
| `Arc(X, Y, FROM, TO, R)` | a part of one |
| `Ellipse(X, Y, FROM, TO, RX, RY)` | a part of an ellipse, or all of it from 0 to 360 |

## Filled shapes

| Call | Draws |
|---|---|
| `Bar(X1, Y1, X2, Y2)` | a filled rectangle without a border |
| `Bar3D(X1, Y1, X2, Y2, DEPTH, TOP)` | one with a border and a side, and a top if `TOP` is true |
| `FillEllipse(X, Y, RX, RY)` | a filled ellipse. It has no border |
| `PieSlice(X, Y, FROM, TO, R)` | a slice of a circle, with a border |
| `FillPoly(N, POINTS)` | a filled shape with N corners, and its border |
| `FloodFill(X, Y, C)` | fills from this dot outwards |

`FillPoly` correctly fills only a shape without dents. Draw any other shape in parts.

`FloodFill` fills the area that has the background's colour, up to anything else. It ignores the border colour C.

```pascal graph
program Chart;
uses Graph;
const
  N = 4;
  Share: array[1..N] of Integer = (40, 25, 20, 15);
  Name: array[1..N] of string[7] = ('Tea', 'Coffee', 'Milk', 'Water');
var
  driver, mode, i, from: Integer;
begin
  driver := Detect;
  InitGraph(driver, mode, '');
  SetColor(White);
  from := 0;
  for i := 1 to N do begin
    SetFillStyle(SolidFill, i + 8);
    PieSlice(180, 240, from, from + Share[i] * 18 div 5, 130);
    from := from + Share[i] * 18 div 5;
    Bar3D(310 + i * 60, 370 - Share[i] * 6, 345 + i * 60, 370, 12, True);
    OutTextXY(305 + i * 60, 385, Name[i])
  end;
  CloseGraph
end.
```

![A round chart, and the same numbers as four bars](../pictures/chart.png)

## Text

`OutTextXY(X, Y, S)` writes a string at a position, and `OutText(S)` writes it at the current point, which then moves on. A character is 8 dots wide and 8 high. That is the only size, and there is only one font.

`SetTextJustify(H, V)` sets what the position refers to: `LeftText`, `CenterText` or `RightText`, and `BottomText`, `CenterText` or `TopText`. Initially it is the top left corner of the text.

`TextWidth(S)` and `TextHeight(S)` are in dots.

`Write` also writes text, but at the text cursor, starting from the top of the screen.

To write a number, convert it to a string with [`Str`](../library/03-strings.md#str).

## Moving pictures

There is no second screen to draw on. Draw an object, wait with `Crt`'s `Delay`, draw it again in the background's colour, and then draw it at its next position.

```pascal graph
program Ball;
uses Crt, Graph;
var
  driver, mode, x: Integer;

procedure Draw(x: Integer; colour: Word);
begin
  SetFillStyle(SolidFill, colour);
  FillEllipse(x, 240, 20, 20)
end;

begin
  driver := Detect;
  InitGraph(driver, mode, '');
  x := 30;
  while x < 600 do begin
    Draw(x, LightRed);
    Delay(10);
    Draw(x, Black);
    x := x + 10
  end;
  Draw(x, LightRed);
  CloseGraph
end.
```

`ClearDevice` clears the whole screen.

## Keys

`ReadKey` and `KeyPressed` of the unit [Crt](../library/06-crt.md#keys) read keys while the window has the caret. `Readln` reads a line, and shows it at the text cursor. The cursor keys are not passed on.

The mouse cannot be read.

## Errors

`GraphResult` is the result of the last call that failed, and calling it resets it to 0. `GraphErrorMsg(N)` is a message for it.

| Number | Name | When |
|---|---|---|
| 0 | `grOk` | nothing went wrong |
| -1 | `grNoInitGraph` | something was drawn before `InitGraph` |
| -2 | `grNotDetected` | the program does not run in `!GraphTask` |

Without graphics, drawing does nothing, and the program continues:

```pascal
program Elsewhere;
uses Graph;
var driver, mode: Integer;
begin
  driver := Detect;
  InitGraph(driver, mode, '');
  Writeln(GraphErrorMsg(GraphResult));
  Line(0, 0, 100, 100);
  Writeln(GraphErrorMsg(GraphResult))
end.
```

```text
Graphics hardware not detected (run the program in GraphTask)
Graphics not initialized (use InitGraph)
```

## What is not there

- Reading the screen: `GetPixel` is always 0, and there is no `GetImage` or `PutImage`.
- Patterns, dotted or thick lines, other fonts and sizes. `SetLineStyle` and `SetTextStyle` exist but do nothing.
- Pages, `SetViewPort`, and modes other than this one. Whatever driver and mode are requested, the two variables are returned as `VGA` and `VGAHi`.

# The game pane

The [game pane](../glossary.md#g) is a picture of 640 by 360 pixels for games and animations, which the application `!GamePane` shows in a desktop window. Each pixel holds a colour number from 0 to 255, and a palette gives each number its colour. The Modula-2 module `GamePane`, in `lib.boxdef`, draws on the pane through the `GamePane_` SWIs. The same program also runs in `!GraphTask`, which draws the same calls with VDU codes.

## Running a game pane program

A game pane program must be run by `!GamePane` or `!GraphTask`:

1. In the IDE, press F7 until the status shows `F5 runs it in: GamePane`, and press F5.
2. Or drag the program's file onto the `!GamePane` icon or window.

The Task window also shows a pane, in the program's block. If the program is run in any other way, `GamePane.Attach` prints `GamePane: this program is not in a game pane: drag it onto !GamePane or !GraphTask` and returns 0.

## Coordinates and colours

- (0, 0) is the top left pixel and (639, 359) the bottom right. x increases to the right and y downwards.
- A colour is a number from 0 to 255. At the start each number has the colour of the RISC OS 256-colour palette. `GamePane.Colour` changes the colour of a number.
- `GamePane.Text` takes its colour as red, green and blue values instead, each from 0 to 255.

## A frame

Each frame of an animation follows the same steps:

1. `Begin` starts the frame.
2. `Clear` fills the pane with one colour.
3. `Plot`, `Rect`, `Line` and `Text` draw.
4. `Present` shows the finished frame.
5. `Wait` waits for the next frame, so the program runs at 60 frames a second.

```modula2
MODULE Ball;
IMPORT GamePane;
VAR p: GamePane.Pane; x, y, dx, dy, mx, my, b, after: INTEGER;
BEGIN
  p := GamePane.Attach();
  IF p = 0 THEN HALT(1) END;
  GamePane.Colour(p, 1, 255, 200, 0);                (* colour 1 is orange *)
  x := 320; y := 180; dx := 3; dy := 2;
  REPEAT
    GamePane.Begin(p);
    GamePane.Clear(p, 0);
    GamePane.Rect(p, x - 8, y - 8, 16, 16, 1);
    after := GamePane.Text(p, 8, 8, "Space to stop", 255, 255, 255, 1);
    GamePane.Present(p);
    GamePane.Wait(p);
    IF (x + dx < 8) OR (x + dx > 631) THEN dx := -dx END;
    IF (y + dy < 8) OR (y + dy > 351) THEN dy := -dy END;
    x := x + dx; y := y + dy;
    GamePane.Pointer(p, mx, my, b)
  UNTIL GamePane.Key(p, -99) OR (b = 4)            (* Space, or a click with SELECT *)
END Ball.
```

## Keys and the pointer

`Key` tests whether a key is held down, by its negative INKEY number, as BBC BASIC's `INKEY` uses them:

| Key | Number |
|---|---|
| Left | -26 |
| Right | -122 |
| Up | -58 |
| Down | -42 |
| Space | -99 |

`NextKey` returns the next key typed, as a character code, or 0 if none is waiting.

`Pointer` returns the pointer's position on the pane, or -1 when it is off the pane, and the mouse buttons as a sum: 4 for SELECT, 2 for MENU and 1 for ADJUST.

## The GamePane module

### GamePane.Pane

```
TYPE Pane = CARDINAL;
```

A handle of the pane. 0 means that the program is not in a pane.

### GamePane.Attach

```
PROCEDURE Attach (): Pane;
```

Connects the program to the pane it runs in, through `GamePane_Attach`, and returns its handle. A program has one pane, and its handle is always 1. Outside a pane it prints a message and returns 0.

```modula2
p := GamePane.Attach();
IF p = 0 THEN HALT(1) END
```

### GamePane.Begin

```
PROCEDURE Begin (p: Pane);
```

Starts a frame, through `GamePane_Begin`.

### GamePane.Present

```
PROCEDURE Present (p: Pane);
```

Shows the frame drawn since `Begin`, through `GamePane_Present`.

### GamePane.Wait

```
PROCEDURE Wait (p: Pane);
```

Waits until it is time for the next frame, at 60 frames a second, through `GamePane_Wait`.

### GamePane.Clear

```
PROCEDURE Clear (p: Pane; c: INTEGER);
```

Fills the pane with colour `c`.

### GamePane.Plot

```
PROCEDURE Plot (p: Pane; x, y, c: INTEGER);
```

Sets the pixel at (`x`, `y`) to colour `c`.

### GamePane.Rect

```
PROCEDURE Rect (p: Pane; x, y, w, h, c: INTEGER);
```

Fills a rectangle whose top left is at (`x`, `y`), `w` pixels wide and `h` pixels high, with colour `c`.

### GamePane.Line

```
PROCEDURE Line (p: Pane; x0, y0, x1, y1, c: INTEGER);
```

Draws a line from (`x0`, `y0`) to (`x1`, `y1`) in colour `c`.

### GamePane.Colour

```
PROCEDURE Colour (p: Pane; i, r, g, b: INTEGER);
```

Sets colour number `i` to the colour with red `r`, green `g` and blue `b`, each from 0 to 255, for the whole pane.

```modula2
GamePane.Colour(p, 1, 255, 0, 0)        (* colour 1 is red *)
```

### GamePane.Text

```
PROCEDURE Text (p: Pane; x, y: INTEGER; s: ARRAY OF CHAR; r, g, b, scale: INTEGER): INTEGER;
```

Draws the string `s` with its top left at (`x`, `y`), in the colour `r`, `g`, `b`, magnified by `scale`. A `scale` of 1 is the normal 8 by 8 character size. The pane takes `scale` AND 15 and then keeps it between 1 and 8. Returns the x coordinate just after the text, which is `x` plus 8 times the scale for each character. The string is limited to 1023 characters. A character above 255 becomes `?`, and on `!GamePane`'s canvas the characters from 128 to 255 occupy their space but are not drawn.

```modula2
x := GamePane.Text(p, 10, 10, "Score ", 255, 255, 255, 2);
x := GamePane.Text(p, x, 10, scoreText, 255, 255, 0, 2)
```

### GamePane.Key

```
PROCEDURE Key (p: Pane; k: INTEGER): BOOLEAN;
```

`TRUE` while the key with the negative INKEY number `k` is held down.

```modula2
IF GamePane.Key(p, -26) THEN DEC(x, 4) END     (* Left *)
```

### GamePane.NextKey

```
PROCEDURE NextKey (p: Pane): INTEGER;
```

The code of the next key typed, or 0 if none is waiting.

### GamePane.Pointer

```
PROCEDURE Pointer (p: Pane; VAR x, y, buttons: INTEGER);
```

Returns the pointer's position on the pane, or -1 for a coordinate off the pane, and the buttons held: 4 SELECT, 2 MENU, 1 ADJUST.

### GamePane.Close

```
PROCEDURE Close (p: Pane);
```

Closes the pane's window. The program continues without it.

### GamePane.Tune

```
PROCEDURE Tune (abc: ARRAY OF CHAR): INTEGER;
```

Gives a tune in ABC notation a number, and returns it. The same text always has the same number. The result is -1 if the player cannot read the text. The text is limited to 1023 characters.

### GamePane.Music

```
PROCEDURE Music (tune: INTEGER; loop: BOOLEAN);
```

Plays the tune with that number, once, or repeatedly if `loop` is `TRUE`. A negative number stops the music.

### GamePane.Effect

```
PROCEDURE Effect (effect, param: INTEGER);
```

Plays a sound effect: `Shot`, `Explosion`, `Dive`, `PickUp` or `Lost`, which are the constants 0 to 4. An effect does not interrupt the music.

### GamePane.Mute

```
PROCEDURE Mute (off: BOOLEAN);
```

`TRUE` silences the music and the effects, which continue unheard. `FALSE` makes them heard again.

## Sound

The game pane has two emulated sound chips and plays music written in ABC notation. `Tune`, `Music`, `Effect` and `Mute` call these SWIs, which a program can also call with the `SWI` module:

| SWI | Number | Registers |
|---|---|---|
| `GamePane_Tune` | &C0292 | R0 the ABC text. Out: R0 a tune number |
| `GamePane_Music` | &C0293 | R0 the tune, R1 bit 0 set to loop. R0 = -2 mutes the sound chips when R1 is 1 and unmutes them when R1 is 0. Any other negative R0 stops the music. |
| `GamePane_Effect` | &C0294 | R0 an effect, R1 a parameter. The effects are 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up and 4 the player's end. |

The ABC text is passed as a string address made with `SWI.Str`. The text ends at its zero byte or at any control character other than a linefeed or a tab. Because a Modula-2 string literal cannot contain a line break, build the text in an array with `Strings.Append` (import `Strings` and `SWI`) and `CHR(10)` between its lines, then pass `SWI.Str(text)`:

```modula2
VAR abc: ARRAY [0..255] OF CHAR; nl: ARRAY [0..0] OF CHAR; r: SWI.Regs;
nl[0] := CHR(10);
abc := "X:1"; Strings.Append(nl, abc);
Strings.Append("K:C", abc); Strings.Append(nl, abc);
Strings.Append("CDEF GABc|", abc);
r[0] := SWI.Str(abc); SWI.CallName("GamePane_Tune", r);
r[1] := 1; SWI.CallName("GamePane_Music", r)        (* R0 still holds the tune: play it, looping *)
```

The pane holds at most 64 tunes.

## Game controllers

The module `GamePad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

| Name | Meaning |
|---|---|
| `GamePad.Count()` | The number of controllers connected |
| `GamePad.Event(slot)` | What has been connected or removed since the program last asked, one change for each call: `GamePad.Came`, `GamePad.Gone` or `GamePad.Nothing`, and its slot |
| `GamePad.Read(slot, s)` | Reads slot 0 to 3, or `GamePad.Any` for every controller as one, into `s`, a `GamePad.State`. `FALSE` when none is connected |
| `s.held`, `s.pressed` | Sets of buttons: `GamePad.South IN s.pressed` |
| `s.lx`, `s.ly`, `s.rx`, `s.ry` | The sticks, -32767 to 32767: right and up are positive |
| `s.lt`, `s.rt` | The triggers, 0 to 32767 |
| `GamePad.Rumble(slot, strong, weak, cs)` | Shakes the controller, 0 to 100, for at most 500 centiseconds |
| `GamePad.Release` | The program has finished with them for now |

The definition module names the buttons.

## In GraphTask

In `!GraphTask` the drawing calls produce VDU codes in screen mode 28 instead of drawing on a canvas. Drawing, text, keys and the pointer work. The sprite and tile SWIs of the game pane, which the `GamePane` module does not use, fail there with the message `GamePane's sprites and tiles are !GamePane's: drag the program onto it`.

## Errors

| Message | Cause |
|---|---|
| `GamePane: this program is not in a game pane: drag it onto !GamePane or !GraphTask` | `Attach` outside a pane. It returns 0. |
| `this program is not in a game pane: drag it onto !GamePane or !GraphTask` | A drawing call without `Attach`, raised as an exception from `SWI.Call` |
| `the game pane has room for 64 tunes` | Too many calls of `GamePane_Tune` |
| `that tune is not ABC the player knows` | `GamePane_Tune` with text that the player cannot read |
| `there is no tune of that number` | `GamePane_Music` with a tune number that `GamePane_Tune` did not return |
| `there is no sound effect of that number` | `GamePane_Effect` with an effect above 4 |

## See also

- [Run targets and bundles](../guide/06-run-targets-and-bundles.md)
- [SWIs](01-swis.md)
- [VDU graphics](05-vdu-graphics.md)

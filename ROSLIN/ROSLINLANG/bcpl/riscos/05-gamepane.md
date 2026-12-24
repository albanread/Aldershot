# The game pane

The game pane is a fixed picture of 640 by 360 pixels for games, shown by the `!GamePane` application. Each pixel is a colour number from 0 to 255. A program draws a frame, presents it, and waits for the next frame, sixty times a second. The `gamepane` library module gives BCPL programs access to the pane through the GamePane SWIs, &C0280 to &C0296.

## Running in the game pane

A program draws in the game pane only when `!GamePane` runs it. There are three ways:

- Drag the BCPL file onto `!GamePane`'s icon.
- In the IDE, choose Run in, GamePane, and press F5.
- Build a bundle for GamePane and drag it onto `!GamePane`.

A program run in GraphTask instead can also use the module, and its drawing calls become VDU codes in a 640 by 480 screen mode of 256 colours, MODE 28. Sprites and tiles are available only in `!GamePane`.

## Coordinates and colours

- The pane is 640 pixels wide and 360 high. (0, 0) is the top left pixel, and y counts downwards.
- A pixel holds a colour number from 0 to 255. Each colour number starts as the colour of RISC OS's 256-colour palette, and `gamepane_colour` changes it.
- Text colours are given as red, green and blue levels from 0 to 255.

## A frame

```mermaid
stateDiagram-v2
    [*] --> Attached: gamepane_attach
    Attached --> Drawing: gamepane_begin
    Drawing --> Drawing: clear, plot, rect, line, text
    Drawing --> Shown: gamepane_present
    Shown --> Attached: gamepane_wait
    Attached --> [*]: the program ends
```

## An example

```bcpl
LET START() BE $(
    LET p = gamepane_attach()
    LET x, y = 300, 160
    IF p = 0 RETURN
    gamepane_colour(p, 1, 255, 200, 0)            // colour 1 is amber
    UNTIL gamepane_key(p, -113) DO $(             // until Escape is held
        IF gamepane_key(p, -26) DO x := x - 4     // Left
        IF gamepane_key(p, -122) DO x := x + 4    // Right
        IF gamepane_key(p, -58) DO y := y - 4     // Up
        IF gamepane_key(p, -42) DO y := y + 4     // Down
        gamepane_begin(p)
        gamepane_clear(p, 0)
        gamepane_rect(p, x, y, 40, 40, 1)
        gamepane_text(p, 8, 8, "Arrows move, Escape ends", 255, 255, 255, 1)
        gamepane_present(p)
        gamepane_wait(p)
    $)
$)
```

## The routines

#### gamepane_attach

```bcpl
p := gamepane_attach()
```

Attaches the program to the pane with `GamePane_Attach` (&C0285) and returns a handle for the other routines. When the program is not running in a pane, it writes `GamePane: this program is not in a game pane: drag it onto !GamePane or !GraphTask` and returns 0. Call it once, at the start.

#### gamepane_begin

```bcpl
gamepane_begin(p)
```

Starts a frame, with `GamePane_Begin` (&C0284).

#### gamepane_clear

```bcpl
gamepane_clear(p, c)
```

Fills the whole pane with colour `c`, with `GamePane_Clear` (&C0286).

#### gamepane_plot

```bcpl
gamepane_plot(p, x, y, c)
```

Sets the pixel at (`x`, `y`) to colour `c`, with `GamePane_Plot` (&C0287).

#### gamepane_rect

```bcpl
gamepane_rect(p, x, y, w, h, c)
```

Fills a rectangle `w` pixels wide and `h` high, with its top left corner at (`x`, `y`), in colour `c`, with `GamePane_Rect` (&C0288). The rectangle is clipped to the pane.

#### gamepane_line

```bcpl
gamepane_line(p, x0, y0, x1, y1, c)
```

Draws a line from (`x0`, `y0`) to (`x1`, `y1`) in colour `c`, with `GamePane_Line` (&C0289).

#### gamepane_colour

```bcpl
gamepane_colour(p, i, red, green, blue)
```

Sets colour number `i` to the given red, green and blue levels, each from 0 to 255, with `GamePane_Colour` (&C028A). Pixels already drawn in colour `i` change too.

#### gamepane_text

```bcpl
x := gamepane_text(p, x, y, s, red, green, blue, scale)
```

Writes the string `s` with its top left corner at (`x`, `y`), in the 8 by 8 pixel font, in the given colour, with `GamePane_Text` (&C0290). `scale` multiplies the size of each character, and 1 is 8 pixels high. Returns the x coordinate just after the text, so that text can be written in pieces.

| Parameter | Meaning |
|---|---|
| `x`, `y` | The top left corner of the text |
| `s` | The text, a string |
| `red`, `green`, `blue` | The colour, each from 0 to 255 |
| `scale` | The size, from 1; only its low four bits are used |

#### gamepane_present

```bcpl
gamepane_present(p)
```

Shows the frame drawn since `gamepane_begin`, with `GamePane_Present` (&C0281).

#### gamepane_wait

```bcpl
gamepane_wait(p)
```

Waits until it is time for the next frame, with `GamePane_Wait` (&C0296). Frames occur sixty times a second.

#### gamepane_key

```bcpl
held := gamepane_key(p, k)
```

Returns `TRUE` while the key with the negative INKEY number `k` is held down, and `FALSE` otherwise, with `GamePane_Input` (&C0291). An INKEY number is the number that BBC BASIC's `INKEY` uses to test one key.

| Key | INKEY number |
|---|---|
| Left arrow | -26 |
| Right arrow | -122 |
| Up arrow | -58 |
| Down arrow | -42 |
| Space | -99 |
| Return | -74 |
| Escape | -113 |

The letters have their BBC keyboard numbers too, such as -66 for A and -98 for Z.

#### gamepane_nextkey

```bcpl
k := gamepane_nextkey(p)
```

Returns the code of the next key typed, from the pane's queue of keys, or 0 when no key is waiting.

#### gamepane_pointer

```bcpl
gamepane_pointer(p, v)
```

Stores the pointer's position and buttons in the vector `v`: `v!0` is x and `v!1` is y, both -1 when the pointer is off the pane, and `v!2` is the mouse buttons that are held.

```bcpl
LET m = VEC 2
gamepane_pointer(p, m)
IF m!2 ~= 0 DO gamepane_plot(p, m!0, m!1, 1)
```

### Helper routines

#### gamepane_rgb

```bcpl
c := gamepane_rgb(red, green, blue)
```

Returns the colour as one word, &BBGGRR: blue in bits 16 to 23, green in bits 8 to 15 and red in bits 0 to 7. This is the form the GamePane SWIs take.

#### gamepane_call1

```bcpl
gamepane_call1(n, p)
```

Calls the SWI `n` with R0 set to `p`. `gamepane_begin`, `gamepane_present` and `gamepane_wait` use it.

## Sound, sprites and scenes

These routines use the pane's other features. The sound routines work in GraphTask as well as in `!GamePane`, since the pane has two emulated sound chips, one for tunes and one for effects. The others work only in `!GamePane`. Except `gamepane_colour_lines` and `gamepane_close`, they call their SWIs with `XSYS`, so an error does not stop the program. A routine with a result returns -1, and the others do nothing.

#### gamepane_tune

```bcpl
t := gamepane_tune(abc)
```

Makes a tune from the string `abc`, written in ABC notation, and returns its number, or -1 when the tune is not valid. See [sound](06-graphics-and-sound.md#sound).

#### gamepane_music

```bcpl
gamepane_music(t, loop)
```

Plays tune `t`, repeatedly when `loop` is `TRUE`.

#### gamepane_silence

```bcpl
gamepane_silence()
```

Stops the music.

#### gamepane_effect

```bcpl
gamepane_effect(e, k)
```

Plays sound effect `e`: 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up, 4 the player's end. `k` varies it.

#### gamepane_colour_lines

```bcpl
gamepane_colour_lines(p, i, red, green, blue, first, last)
```

Sets colour `i`, from 0 to 15, to the given red, green and blue levels on the pane's lines `first` to `last` only. It calls its SWI with `SYS`, so an error stops the program.

#### gamepane_scene

```bcpl
gamepane_scene(p, s, over)
```

Shows backdrop scene `s` behind the canvas, or none for -1. When `over` is `TRUE` the canvas is drawn over the scene.

#### gamepane_define_sprite

```bcpl
f := gamepane_define_sprite(p, w, h, pixels, scheme)
```

Defines a sprite frame `w` pixels wide and `h` high from the bytes `pixels%0` onwards, one byte for each pixel, row by row. A byte is a colour from 0 to 15, and 0 is clear. `scheme` is the colour scheme it uses. Returns the frame's number, or -1.

#### gamepane_sprite_colour

```bcpl
gamepane_sprite_colour(p, scheme, c, red, green, blue)
```

Sets colour `c` of colour scheme `scheme`.

#### gamepane_sprite

```bcpl
gamepane_sprite(p, x, y, frame, flags, alpha)
```

Adds sprite frame `frame` at (`x`, `y`) to the frame being drawn. An `alpha` of 0 is opaque.

```bcpl
// Defines a 2 by 2 sprite and draws it at (100, 50)
LET pix = GETVEC(1)
LET f = 0
pix%0, pix%1, pix%2, pix%3 := 1, 2, 2, 1
f := gamepane_define_sprite(p, 2, 2, pix, 0)
gamepane_sprite(p, 100, 50, f, 0, 0)
```

#### gamepane_close

```bcpl
gamepane_close(p)
```

Closes the pane.

## Game controllers

The library module `gamepad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

| Routine | Does |
|---|---|
| `gamepad_count()` | Returns the number of controllers connected |
| `gamepad_event(v)` | Returns what has changed since the program last asked, one change for each call: 1 a controller was connected, 2 one was disconnected, 0 nothing more. `v!0` is its slot |
| `gamepad_read(slot, v)` | Reads slot 0 to 3, or -1 for every controller as one, into `v!0` to `v!7`: the buttons held, those pressed since the last read, the left stick's x and y, the right stick's, and the triggers. Returns `FALSE` when none is present |
| `gamepad_rumble(slot, strong, weak, cs)` | Shakes the controller, at strengths from 0 to 100, for at most 500 centiseconds |
| `gamepad_release()` | The program has finished with them for now |

Once a frame, `IF gamepad_read(-1, v) DO x := x + v!2 / 8192` moves `x` by the left stick, and `(v!1 & 1) ~= 0` is true once at each press of the lowest button.

## Other GamePane SWIs

The module does not cover loading sprites from a file or the tile layers. A program can use them, and any of the SWIs above, by calling the SWIs itself with [`SYS`](01-swi-calls.md#sys). Put the handle from `gamepane_attach` in R0 for those that take it.

| Number | Name | Registers in | Registers out |
|---|---|---|---|
| &C0282 | `GamePane_Close` | R0 the handle | |
| &C028A | `GamePane_Colour` | R1 colour, R2 &BBGGRR, R3 first line, R4 last line | |
| &C028B | `GamePane_Scene` | R1 the scene; R2 bit 0 set to draw the canvas over it | |
| &C028C | `GamePane_DefineSprite` | R1 width, R2 height, R3 the pixels (one byte each), R4 colour scheme | R0 the frame number |
| &C028D | `GamePane_LoadSprites` | R1 a sprite file's name, R2 colour scheme | R0 the first frame, R1 how many |
| &C028E | `GamePane_SpriteColour` | R1 scheme, R2 colour, R3 &BBGGRR | |
| &C028F | `GamePane_Sprite` | R1 x, R2 y, R3 frame, R4 flags, R5 alpha | |
| &C0292 | `GamePane_Tune` | R0 a tune in ABC notation | R0 the tune |
| &C0293 | `GamePane_Music` | R0 the tune, R1 bit 0 set to loop; a negative R0 stops the music | |
| &C0294 | `GamePane_Effect` | R0 the effect, R1 a parameter | |
| &C0295 | `GamePane_Tiles` | R1 a reason, 0 to 6, and its registers | |

Each SWI fails with error &C0284, `this program is not in a game pane`, when the program is not attached. Under GraphTask the sprite and tile SWIs fail with &C0285. [Graphics and sound](06-graphics-and-sound.md#sound) shows a tune played this way.

```bcpl
// The sprite above, through the SWIs
LET r = VEC 9
LET pix = GETVEC(1)
pix%0, pix%1, pix%2, pix%3 := 1, 2, 2, 1
r!0 := p; r!1 := 2; r!2 := 2; r!3 := pix; r!4 := 0
SYS(#XC028C, r)                           // GamePane_DefineSprite
r!3 := r!0                                // the frame
r!0 := p; r!1 := 100; r!2 := 50; r!4 := 0; r!5 := 0     // alpha 0: opaque
SYS(#XC028F, r)                           // GamePane_Sprite
```

## Errors

The drawing, key and pointer routines call their SWIs with `SYS`, so an error from the pane stops the program with the pane's message. If the pane closes while the program runs, the program writes `The game pane has gone` on the standard error stream and ends with exit status 1.

## See also

- [Running programs](../guide/04-running-programs.md#run-targets)
- [Graphics and sound](06-graphics-and-sound.md)
- [SWI calls](01-swi-calls.md)

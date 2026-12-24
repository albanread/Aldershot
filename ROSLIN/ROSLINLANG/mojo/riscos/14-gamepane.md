# riscos.gamepane

`riscos.gamepane` draws in ROSLIN's game pane, which is a canvas of 640 by 360 pixels in `!GamePane`'s window, with sprites, tile layers, a backdrop scene and two sound chips. A Mojo program draws there as a BBC BASIC, C or Lua program does, with the GamePane SWIs, which here are the methods of a `GamePane`. The module calls the game pane's C functions in ROSLIN's library (`riscos_gamepane.h`), which the SWIs are a layer over. It is linked in with ROSLIN's libraries, as every program that imports the riscos package is.

```mojo
from riscos.gamepane import GamePane, KEY_LEFT, KEY_RIGHT


def main() raises:
    var gp = GamePane()             # the pane it runs in, or an error
    gp.colour(1, 255, 0, 0)         # colour number 1 is red
    var x = 300
    while True:
        var k = gp.key()            # the next key typed in the pane, or 0
        if k == ord("q"):
            return
        if k == KEY_LEFT:
            x -= 8
        elif k == KEY_RIGHT:
            x += 8
        gp.begin()
        gp.clear(0)                 # 0 is black
        gp.rect(x, 150, 40, 40, 1)
        gp.present()
        gp.wait()                   # the next sixtieth of a second
```

!Code's mojo-gamepane template is a program of this kind. Choose New project, mojo-gamepane, then press Ctrl-F5.

## Where the program runs

Where the program is run determines what it draws on:

| Run | Draws on |
|---|---|
| In `!GamePane`: !Code's Run in GamePane, or the program dropped on `!GamePane`'s icon | The pane's canvas, with every call |
| In `!GraphTask`: !Code's Run in GraphTask | GraphTask's screen, by VDU codes (MODE 28, the pane in its middle 360 rows). Only the canvas calls draw: `clear`, `plot`, `rect`, `line`, `colour` and `text` |
| Anywhere else | Nothing: `GamePane()` raises `not in a game pane: Run in GamePane, or drop this program on !GamePane` |

[`where`](#where) reports which, without raising an error.

## Coordinates and colours

The canvas's origin is its top left, and y increases downwards, one pixel at a time, so x is 0 to 639 and y is 0 to 359. A pixel contains a colour number, 0 to 255. The numbers start as RISC OS's 256 colours (0 black, 255 white), and [`colour`](#gamepanecolour) sets one from its red, green and blue. Colours 0 to 15 can also be set for one line of the pane, for copper bars.

## Constants

### NONE, CANVAS, GRAPHTASK

What [`where`](#where) returns: not in a pane, `!GamePane`'s canvas, or `!GraphTask`'s screen.

### WIDTH, HEIGHT

The canvas's size, 640 and 360.

### KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_ESCAPE

The arrow keys and Escape as [`key`](#gamepanekey) returns them, which are RISC OS's key codes &18C, &18D, &18F, &18E and 27.

### INKEY_LEFT, INKEY_RIGHT, INKEY_UP, INKEY_DOWN, INKEY_SPACE

The keys' negative INKEY numbers, for [`held`](#gamepaneheld): -26, -122, -58, -42 and -99.

## Functions

### rgb

`rgb(red: Int, green: Int, blue: Int) -> Int`

A colour as the C calls take it, &BBGGRR.

### where

`where() -> Int`

Where the program is: `NONE`, `CANVAS` or `GRAPHTASK`.

## GamePane

The pane the program was run in. A program creates one when it starts.

### GamePane()

`GamePane() raises`

Attaches to the pane. Raises `not in a game pane` if the program is not in one. Its field `place` is `CANVAS` or `GRAPHTASK`.

### GamePane.begin

`begin()`

Begins a frame. Draw it, then call [`present`](#gamepanepresent).

### GamePane.present

`present()`

Shows the frame drawn since `begin`.

### GamePane.wait

`wait()`

Waits for the next sixtieth of a second, so that a program that calls it once a frame runs at 60 frames a second, and one that calls it twice at 30.

### GamePane.close

`close()`

Closes the pane.

### GamePane.colour

`colour(number: Int, red: Int, green: Int, blue: Int, line: Int = -1)`

Sets a colour number from its red, green and blue, 0 to 255 each: for the whole pane, or, with `line`, colours 0 to 15 for that line of it (`!GamePane` only).

### GamePane.clear

`clear(colour: Int)`

Fills the canvas with a colour number.

### GamePane.plot

`plot(x: Int, y: Int, colour: Int)`

Sets one pixel.

### GamePane.rect

`rect(x: Int, y: Int, width: Int, height: Int, colour: Int)`

A filled rectangle, its top left at x, y.

### GamePane.line

`line(x0: Int, y0: Int, x1: Int, y1: Int, colour: Int)`

A line between two points.

### GamePane.text

`text(x: Int, y: Int, s: String, red: Int, green: Int, blue: Int, scale: Int = 1)`

A string with its top left at x, y, in a colour given by its red, green and blue, at a scale of 1 to 8. [`text_end`](#gamepanetext_end) does the same and returns the x after the string.

### GamePane.text_end

`text_end(x: Int, y: Int, s: String, red: Int, green: Int, blue: Int, scale: Int = 1) -> Int`

As [`text`](#gamepanetext), and returns the x after the string, for text that follows it.

### GamePane.scene

`scene(scene: Int, over: Bool = True)`

The backdrop scene behind the canvas, or -1 for none. With `over`, the canvas is drawn over it. `!GamePane` only.

### GamePane.key

`key() -> Int`

The next key typed in the pane since the last call, as RISC OS codes it (`KEY_LEFT` for the Left arrow), or 0 if there is none. Each key typed is returned once, so a program reads them all at the start of each frame.

### GamePane.held

`held(inkey: Int) -> Bool`

Whether a key is held down now, by its negative INKEY number (`INKEY_LEFT` and the others). Where the pane cannot tell, a key typed in the last quarter of a second counts as held.

### GamePane.pointer

`pointer() -> PanePointer`

Where the pointer is over the pane: a `PanePointer`, whose `x` and `y` are on the canvas (-1 when the pointer is off it) and whose `buttons` are 4 for Select, 2 for Menu and 1 for Adjust.

### GamePane.focus

`focus() -> Bool`

Whether the pane has the input focus.

### GamePane.tune

`tune(abc: String) -> Int`

Sends the sound chips a tune in ABC notation. Returns its number, the same number for the same text, or -1 if it cannot be read.

### GamePane.music

`music(tune: Int, looping: Bool = True)`

Plays a tune, repeatedly unless `looping` is False. A negative tune stops the music.

### GamePane.effect

`effect(effect: Int)`

Plays an effect on the second chip, so that it never interrupts the tune: 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up, 4 the player's end.

While the pane's window is closed, no sound is played.

## Game controllers

The module `riscos.gamepad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

| Name | Meaning |
|---|---|
| `read_pad(slot: Int = ANY) -> Pad` | A reading of slot 0 to 3, or of every controller as one |
| `pad.connected` | Whether a controller is connected |
| `pad.is_held(buttons)`, `pad.was_pressed(buttons)` | Whether a button is held, and whether it was pressed since the program's last read. The buttons are `SOUTH`, `EAST`, `WEST`, `NORTH`, `L1`, `R1`, `L2`, `R2`, `BACK`, `START`, `GUIDE`, `L3`, `R3`, `UP`, `DOWN`, `LEFT` and `RIGHT` |
| `pad.lx`, `pad.ly`, `pad.rx`, `pad.ry` | The sticks, -1.0 to 1.0: right and up are positive |
| `pad.lt`, `pad.rt` | The triggers, 0.0 to 1.0 |
| `pad_event()` | What has been connected or removed since the program last asked, one event a call: `CAME`, `GONE` or `NOTHING`, and the slot |
| `pad_count()`, `rumble(strong, weak, ms, slot = ANY)`, `release_pads()` | The number of controllers; vibrates one; releases them for now |

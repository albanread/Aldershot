# The gamepane module

The **game pane** is a picture of 640 by 360 pixels for games and other animated programs, in which each pixel has a colour number from 0 to 255. The `gamepane` module lets a Python program draw on it, frame by frame, and read the keys typed in it. This chapter describes the module in full: how a program attaches to a pane, every method, the colours, the keys, and how the calls reach the screen.

The module is ROSLIN's own. It is in `!Python3/lib/python3.14/gamepane.py`, so `import gamepane` works in any Python program.

## Where the pane is

A program has a pane when it is run by one of these applications:

| Application | How to run a program there | What the pane is |
|---|---|---|
| `!GamePane` | Drag the Python file onto `!GamePane`'s window or icon, or choose GamePane as `!Code`'s run place | The game pane's own canvas, drawn by `!GamePane` |
| `!GraphTask` | Drag the Python file onto `!GraphTask`, or choose GraphTask as `!Code`'s run place | The middle 360 rows of a RISC OS screen in MODE 28 |
| `!TaskWin`, the Task window | Double-click the Python file, or run it with `*Python3` | The same screen, shown in the program's block |

Each application sets the environment variable `ROSLIN_TARGET`, to `gamepane` or `graphtask`, and the module draws in the way that suits it. The same program runs unchanged in `!GamePane` and `!GraphTask`.

The Task window suits a program that draws and reads no keys. The window's terminal gives a program its keys a line at a time, so `getkey()` and `key()` see them only after Return, and Escape raises `KeyboardInterrupt` instead of arriving as code 27. Run a game in `!GamePane` or `!GraphTask`.

```mermaid
flowchart LR
    Prog["Python program"] -->|"pane.rect(...)"| Mod["gamepane module"]
    Mod -->|"gamepane: GP escape calls"| Out["Standard output"]
    Mod -->|"graphtask: VDU codes"| Out
    Out --> GP["!GamePane draws on its canvas"]
    Out --> GT["!GraphTask draws with its VDU drivers"]
    K["Keys typed in the window"] -->|"standard input"| Mod
```

## Coordinates and colours

The pane is 640 pixels wide and 360 high. The point (0, 0) is its top left corner, x grows to the right and y grows downwards, so the bottom right pixel is (639, 359).

A colour is a number from 0 to 255, an index into the pane's palette of 256 entries. Initially each entry contains the colour of the same number in RISC OS's standard 256-colour palette, so colour 0 is black and colour 255 is white. `Pane.colour()` changes an entry to any red, green and blue.

The standard palette entry for colour `i` is derived from its bits as follows, where each of red, green and blue is a value from 0 to 15, multiplied by 17 to give 0 to 255:

| Bits of `i` | Give |
|---|---|
| 0 and 1 | The tint, added to all three |
| 2, 4 | Red: bit 2 adds 4, bit 4 adds 8 |
| 5, 6 | Green: bit 5 adds 4, bit 6 adds 8 |
| 3, 7 | Blue: bit 3 adds 4, bit 7 adds 8 |

Some useful standard colours are 0 black, 255 white, 23 red (255, 51, 51), 99 green, 139 blue, 119 yellow, 159 magenta, 235 cyan, 87 orange (255, 187, 51) and 208 mid grey (136, 136, 136). Setting your own palette with `colour()` is usually clearer.

## Module functions

### gamepane.attach

```python
gamepane.attach(window=0)
```

Returns a `Pane` object for the pane that the program runs in. Call it once, before any drawing. `window` is accepted for compatibility with BOX's module of the same name, and is not used.

Under `!GamePane`, attaching sends the `Attach` call, which resets the pane: its size, its palette and its font. Under `!GraphTask` and in the Task window, attaching selects MODE 28 with `VDU 22,28`, and sets up the palette table.

```python
import gamepane
pane = gamepane.attach()
```

Errors: `RuntimeError: this program is not in a game pane: drag it onto !GamePane or !GraphTask`, when `ROSLIN_TARGET` is neither `gamepane` nor `graphtask`, as in a task window of Edit, StrongED or `!Code`.

See also: [Pane](#gamepanepane), [The environment and processes](03-environment-and-processes.md#telling-where-a-program-runs).

### gamepane.rgb

```python
gamepane.rgb(r, g, b)
```

Packs a red, green and blue value, each from 0 to 255, into one number in the RISC OS form `&BBGGRR`: blue in bits 16 to 23, green in bits 8 to 15 and red in bits 0 to 7. Each value is masked to 8 bits.

```python
import gamepane
print(hex(gamepane.rgb(255, 128, 0)))     # 0x80ff
```

### gamepane.FLIP_X

The value 64. In BOX's game pane it is the sprite flag that flips a sprite left to right. Sprites are not drawn on ROSLIN, so it has no use there, and exists so that programs written for BOX load.

### gamepane.FLIP_Y

The value 128, the sprite flag that flips a sprite top to bottom. Like `FLIP_X`, it has no use on ROSLIN.

## The Pane class

### gamepane.Pane

```python
gamepane.Pane(where)
```

The class of the object that `attach()` returns. `where` is `"gamepane"` or `"graphtask"`. Create a pane with `attach()`, which chooses `where` from the environment, rather than calling the class.

A `Pane` has these attributes:

| Attribute | Meaning |
|---|---|
| `where` | `"gamepane"` or `"graphtask"` |
| `keys` | The list of key codes read but not yet taken by `getkey()` |
| `key_at` | A dictionary from each key code to the `time.monotonic()` time it was last typed |
| `due` | The time at which the next frame is due, for `wait()` |
| `out` | The binary standard output stream that the pane writes to |

Under GraphTask, `pal` holds the palette that the program has set, as 256 values of the form `&RRGGBB`, and `sent` holds the palette entries already sent to the screen.

### Drawing a frame

A program draws each frame between `begin()` and `finish()`, then calls `wait()` to keep to sixty frames a second:

```python
while running:
    pane.begin()
    pane.clear(0)
    # ... draw ...
    pane.finish()
    pane.wait()
```

#### Pane.begin

```python
pane.begin()
```

Marks the start of a frame. On ROSLIN it does nothing, and exists so that programs written for BOX's game pane run unchanged.

#### Pane.finish

```python
pane.finish()
```

Marks the end of a frame. Under `!GamePane` it sends the `Present` call, which shows the frame. Under both targets it flushes standard output, so that everything drawn reaches the screen.

```python
pane.begin(); pane.clear(0); pane.rect(0, 0, 10, 10, 255); pane.finish()
```

#### Pane.present

```python
pane.present()
```

The same as `finish()`.

#### Pane.wait

```python
pane.wait()
```

Flushes standard output, then sleeps until the next frame is due. Frames are due every sixtieth of a second, about 16.7 ms. If the program falls behind by more than 0.1 s, or this is the first call, the schedule starts again from now, so that a slow frame does not cause a burst of fast ones.

```python
import time
start = time.monotonic()
for _ in range(60):
    pane.wait()
print(round(time.monotonic() - start, 1))   # 1.0
```

`wait()` blocks the whole program while it sleeps. An `asyncio` program should pace its frames with `await asyncio.sleep(1 / 60)` instead.

#### Pane.scene

```python
pane.scene(n, over=False)
```

In BOX's game pane, chooses one of twelve backdrop scenes. On ROSLIN it does nothing.

### Drawing

Every drawing method takes a colour number. Shapes are clipped to the pane.

#### Pane.clear

```python
pane.clear(c)
```

Fills the whole pane with colour `c`.

```python
pane.clear(0)          # black
```

#### Pane.plot

```python
pane.plot(x, y, c)
```

Sets the pixel at (`x`, `y`) to colour `c`. Under GraphTask a point outside the pane is not drawn.

```python
import math
for t in range(360):
    a = math.radians(t)
    pane.plot(320 + int(100 * math.cos(a)), 180 + int(100 * math.sin(a)), 255)
```

#### Pane.rect

```python
pane.rect(x, y, w, h, c)
```

Fills a rectangle `w` pixels wide and `h` high, whose top left corner is (`x`, `y`), with colour `c`. A rectangle with no area draws nothing.

```python
pane.rect(300, 160, 40, 40, 23)    # a red square near the middle
```

#### Pane.line

```python
pane.line(x0, y0, x1, y1, c)
```

Draws a straight line from (`x0`, `y0`) to (`x1`, `y1`), both ends included, in colour `c`.

```python
pane.line(0, 0, 639, 359, 255)     # corner to corner
```

#### Pane.colour

```python
pane.colour(i, r, g, b)
```

Sets palette entry `i` to the colour with red `r`, green `g` and blue `b`, each from 0 to 255. Every later use of colour `i` draws in the new colour.

```python
pane.colour(1, 255, 200, 0)     # colour 1 is orange
pane.colour(2, 40, 40, 120)     # colour 2 is dark blue
```

Under `!GamePane` the call sets the global palette immediately. Under GraphTask the new colour is sent to the screen the next time colour `i` is used.

#### Pane.line_colour

```python
pane.line_colour(i, y, r, g, b)
```

In BOX's game pane, sets colour `i` for one scan line `y` only, for effects such as colour bars. ROSLIN's pane has one palette for every line, so this method does nothing.

#### Pane.text

```python
pane.text(x, y, s, r=255, g=255, b=255, scale=1)
```

Draws the string `s` with its top left corner at (`x`, `y`), in the colour with red `r`, green `g` and blue `b`, in the 8 by 8 pixel system font. `scale` multiplies the size of each character, from 1 to 8, and a value outside that range is clamped to it. Control characters are removed from the string, and characters outside Latin-1 are drawn as `?`.

| Parameter | Meaning |
|---|---|
| `x`, `y` | The top left corner of the first character |
| `s` | The text; any object, converted with `str()` |
| `r`, `g`, `b` | The colour, each from 0 to 255. The default is white. |
| `scale` | The size: each character is `8 * scale` pixels square |

Returns the x coordinate just after the text, which is `x + len(s) * 8 * scale`, counted after control characters are removed. This lets a program draw several pieces of text in a row.

```python
x = pane.text(8, 8, "Score: ")
pane.text(x, 8, 1200, 255, 255, 0)                 # the number, in yellow
pane.text(200, 160, "GAME OVER", 255, 0, 0, 4)      # 288 pixels wide
```

The colour is given as red, green and blue rather than as a colour number. Under `!GamePane` the text is drawn in the palette colour nearest to it. Under GraphTask the module chooses the palette entry that is exactly that colour, or else the nearest, weighting differences in green most and blue least.

### Keys

The keys typed in the pane's window arrive on the program's standard input, one byte for each key, for the codes from 1 to 255. The module reads them without waiting. It converts the capital letters A to Z to lower case, so that a key reads the same with or without Shift.

The cursor keys and function keys have codes above 255, and are not passed to the program.

#### Pane.getkey

```python
pane.getkey()
```

Returns the code of the next key typed, or 0 if no key is waiting. Keys queue up in the order they were typed, so a program that calls `getkey()` once a frame misses none.

| Key | Code |
|---|---|
| Escape | 27 |
| Return | 13 |
| Space | 32 |
| Delete | 127 |
| Backspace | 8 |
| A letter | Its lower-case letter: `ord("a")` is 97 |
| A digit | `ord("0")` is 48 |

```python
while True:
    k = pane.getkey()
    if k == 27:
        break
    if k:
        print("typed", chr(k))      # under GamePane, shown in the inspector
    pane.wait()
```

#### Pane.key

```python
pane.key(k)
```

Returns `True` if the key with **INKEY number** `k` is held down. An INKEY number is the negative number that BBC BASIC's `INKEY` function uses to ask about one key. A program without SWIs cannot see the keyboard directly, so the module counts a key as held when it was typed within the last quarter of a second. Holding a key down makes the keyboard repeat it, which keeps it held.

The module knows these INKEY numbers:

| Key | INKEY number | Key | INKEY number |
|---|---|---|---|
| Space | -99 | Return | -74 |
| Escape | -113 | | |
| A | -66 | N | -86 |
| B | -101 | O | -55 |
| C | -83 | P | -56 |
| D | -51 | Q | -17 |
| E | -35 | R | -52 |
| F | -68 | S | -82 |
| G | -84 | T | -36 |
| H | -85 | U | -54 |
| I | -38 | V | -100 |
| J | -70 | W | -34 |
| K | -71 | X | -67 |
| L | -87 | Y | -69 |
| M | -102 | Z | -98 |

Any other number, including those of the cursor keys, returns `False`. Games written for ROSLIN should use letters for movement, such as Z and X for left and right.

```python
x = 320
while not pane.key(-113):          # until Escape
    if pane.key(-98):              # Z
        x -= 4
    if pane.key(-67):              # X
        x += 4
    pane.begin(); pane.clear(0); pane.rect(x, 340, 32, 8, 255); pane.finish()
    pane.wait()
```

#### Pane.pointer

```python
pane.pointer()
```

Returns a tuple `(x, y, buttons)` for the mouse pointer. A program without SWIs is not given the pointer, so on ROSLIN this always returns `(-1, -1, 0)`, which means off the pane with no button pressed.

## How the calls reach the screen

### Under !GamePane

The module writes each call to standard output as a **GP escape**: the bytes `ESC _`, the text `GP` and the call's name, the call's numbers in decimal separated by spaces, any text, and the bytes `ESC \`. `!GamePane` reads the program's output, finds each escape, and draws it on its canvas.

| Method | Escape written |
|---|---|
| `attach()` | `GPAttach` |
| `finish()`, `present()` | `GPPresent` |
| `clear(c)` | `GPClear c` |
| `plot(x, y, c)` | `GPPlot x y c` |
| `rect(x, y, w, h, c)` | `GPRect x y w h c` |
| `line(x0, y0, x1, y1, c)` | `GPLine x0 y0 x1 y1 c` |
| `colour(i, r, g, b)` | `GPColour i bbggrr -1`, the last number meaning the global palette |
| `text(x, y, s, r, g, b, scale)` | `GPText x y bbggrr scale s` |

The numbers are passed through `int()`, so floats are truncated. `!GamePane` keeps at most 2047 bytes of one call, and draws at most 1024 characters of one piece of text.

Text that the program prints, outside the escapes, is not drawn on the pane. `!GamePane` keeps the last line of it to show in its inspector.

When the user closes `!GamePane`'s window without quitting, `!GamePane` stops reading the program's output. The program's next writes then block, so it pauses until the window is opened again.

### Under !GraphTask

The module writes VDU codes, the drawing codes of RISC OS's screen drivers, to standard output, and `!GraphTask` draws them in its window.

| Step | VDU codes |
|---|---|
| `attach()` | `VDU 22,28`: MODE 28, 640 by 480 pixels in 256 colours |
| Choosing colour `c` | `VDU 19,c,16,r,g,b` when the palette entry has changed, then `VDU 18,0,c'` and `VDU 23,17,2,tint`, which set the graphics colour in a 256-colour mode |
| A point | `PLOT 69` at the point |
| A line | `PLOT 4` to the start, `PLOT 5` to the end |
| A rectangle | `PLOT 4` to one corner, `PLOT 101` to the other |
| Text | `VDU 5`, `PLOT 4` to the text's corner, the characters, `VDU 4`; above scale 1, `VDU 23,17,7,6` sets the character size first and restores it after |

The pane fills rows 60 to 419 of the 480-row screen, so it sits in the middle with 60 rows above and below. A pane pixel (`x`, `y`) is the RISC OS graphics point `(x * 2, (419 - y) * 2)`, because a MODE 28 pixel is 2 OS units each way and RISC OS counts y upwards from the bottom.

`clear(c)` fills the pane's rectangle, not the whole screen. Text that the program prints with `print()` appears on the screen as VDU text, among the drawing. [GraphTask and the VDU](05-graphtask-and-vdu.md) describes how.

## A complete example

This program is a small game in which you catch the falling blocks with a bat moved by Z and X.

```python
"""Catch: move the bat with Z and X; Escape ends."""
import random
import gamepane

pane = gamepane.attach()
pane.colour(1, 255, 255, 255)      # bat
pane.colour(2, 255, 80, 40)        # blocks
pane.colour(3, 20, 20, 60)         # background

bat_x, score, missed = 300, 0, 0
blocks = []                        # [x, y] of each block
frame = 0

while missed < 5 and not pane.key(-113):
    if pane.key(-98):
        bat_x = max(0, bat_x - 6)
    if pane.key(-67):
        bat_x = min(640 - 60, bat_x + 6)
    frame += 1
    if frame % 30 == 0:
        blocks.append([random.randrange(0, 624), 0])
    for b in blocks:
        b[1] += 3
    for b in blocks[:]:
        if b[1] >= 340 and bat_x - 16 < b[0] < bat_x + 60:
            score += 1
            blocks.remove(b)
        elif b[1] > 360:
            missed += 1
            blocks.remove(b)

    pane.begin()
    pane.clear(3)
    for x, y in blocks:
        pane.rect(x, y, 16, 16, 2)
    pane.rect(bat_x, 344, 60, 8, 1)
    pane.text(8, 8, f"Score {score}   Missed {missed}/5")
    pane.finish()
    pane.wait()

pane.begin()
pane.clear(3)
end = pane.text(176, 160, "GAME OVER", 255, 255, 0, 4)
pane.text(260, 210, f"Score {score}")
pane.finish()
```

## Game controllers

The module `gamepad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

```python
import gamepad

pad = gamepad.read()                    # once a frame: every controller as one
if pad:                                 # None when there is none
    print("%.2f %.2f" % (pad.lx, pad.ly))
    if gamepad.SOUTH in pad.pressed:
        gamepad.rumble(70, 0, 0.2)
```

| Call | Gives |
|---|---|
| `gamepad.count()` | How many are connected |
| `gamepad.events()` | The controllers connected and disconnected since the program last asked: `("came", slot)` or `("gone", slot)` for each |
| `gamepad.read(slot=-1)` | A reading of slot 0 to 3, or of every controller as one; `None` when none is connected |
| `pad.held`, `pad.pressed` | The buttons held, and those pressed since the program's last read. `gamepad.SOUTH in pad.held` tests one. The others are `EAST`, `WEST`, `NORTH`, `L1`, `R1`, `L2`, `R2`, `BACK`, `START`, `GUIDE`, `L3`, `R3`, `UP`, `DOWN`, `LEFT`, `RIGHT`, `SHARE` and `TOUCHPAD` |
| `pad.lx`, `pad.ly`, `pad.rx`, `pad.ry` | The sticks, -1.0 to 1.0: right and up are positive |
| `pad.lt`, `pad.rt` | The triggers, 0.0 to 1.0 |
| `gamepad.info(slot)` | Its `name`, `kind`, `bluetooth`, `can_rumble`, `charging`, `battery`, `vendor` and `product`, or `None` |
| `gamepad.rumble(strong, weak, seconds, slot=-1)` | Shakes it, 0 to 100, for at most 5 seconds |
| `gamepad.release()` | The program has finished with them for now |

## Limits

| Property | Value |
|---|---|
| Pane size | 640 by 360 pixels |
| Colours | 256 palette entries, 0 to 255 |
| Frame rate of `wait()` | 60 a second; the schedule restarts after a delay of more than 0.1 s |
| Text | The 8 by 8 pixel font, scale 1 to 8, Latin-1 characters, at most 1024 characters to a call under `!GamePane` |
| One call under `!GamePane` | At most 2047 bytes |
| Keys | Codes 1 to 255; letters folded to lower case |
| A key held, for `key()` | Typed within the last 0.25 s |
| Pointer | Not available: always `(-1, -1, 0)` |
| Sprites, tiles, scenes, per-line colours, sound | Not available on ROSLIN |

## See also

- [GraphTask and the VDU](05-graphtask-and-vdu.md)
- [Python on ROSLIN](01-python-on-roslin.md)
- [A first session](../guide/06-tutorial.md#step-7-draw-in-the-game-pane)

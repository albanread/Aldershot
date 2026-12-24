# The game pane

The game pane is a fixed picture of 640 by 360 pixels for games. Each pixel holds a colour number from 0 to 255, which a palette converts to a colour. The pane redraws 60 times a second, has a choice of twelve backdrop scenes, draws text, reads the keyboard and the pointer, and plays music and sound effects on two emulated sound chips. The `gamepane` module draws on it from Lua.

```lua
local gp = require "gamepane"
```

The module is the file `lib/gamepane.lua` inside `!LuaJIT`. Each of its methods is one `GamePane_` SWI, which `libriscos` handles.

## Where a game pane program runs

A program that uses the module must be run by a pane:

| Run by | What the program draws on |
|---|---|
| `!GamePane`: drop the Lua file on its icon or window | The pane's canvas, shown in `!GamePane`'s window, with every feature |
| `!GraphTask`: drop the Lua file on it | VDU codes in a 640 by 480 screen mode of 256 colours, with the pane in the middle 360 rows. Scenes are not drawn, and colours for single lines are ignored. |
| `!Code`'s Run, with GamePane or GraphTask chosen | As above |

Both panes find `!LuaJIT` beside their own application and run the file with `luajit`. They recognise a Lua file by the `,18c` suffix of its Linux name, so a file called only `game.lua` must be given the type Lua first.

When the program is run any other way, `gp.attach()` fails with `GamePane_Attach: this program is not in a game pane: drag it onto !GamePane or !GraphTask`.

## Coordinates and colours

- (0, 0) is the top left pixel. x grows to the right up to 639, and y grows downwards up to 359.
- A colour number is from 0 to 255. Each starts as the colour of RISC OS's standard 256-colour palette, in which 0 is black and 255 is white.
- `pane:colour(i, r, g, b)` changes colour `i`. Colours 0 to 15 can also be set for single lines with `pane:line_colour`, for effects such as a sky that shades from top to bottom.
- Methods that take a colour as red, green and blue use values from 0 to 255. `gp.rgb` packs them as `&BBGGRR`.

## A frame

Each frame is drawn in four steps:

1. `pane:begin()` starts the frame.
2. The drawing methods draw it: `clear`, `rect`, `line`, `plot`, `text` and `sprite`.
3. `pane:finish()` shows it.
4. `pane:wait()` waits until the next frame is due, a sixtieth of a second after the last.

```lua
local gp = require "gamepane"
local pane = gp.attach()
pane:colour(1, 40, 160, 255)

local x, dx = 0, 3
while true do
  pane:begin()
  pane:clear(0)
  pane:rect(x, 150, 60, 60, 1)
  pane:text(10, 10, "Escape stops", 255, 255, 255)
  pane:finish()
  pane:wait()
  x += dx
  if x < 0 or x > 580 then dx = -dx end
  if pane:key(-113) then break end   -- Escape
end
```

The frame cycle, with the pause that the next paragraph describes, looks like this:

```mermaid
stateDiagram-v2
    [*] --> Attached: gp.attach
    Attached --> Drawing: pane begin
    Drawing --> Drawing: clear, rect, line, plot, text
    Drawing --> Shown: pane finish
    Shown --> Waiting: pane wait
    Waiting --> Paused: window closed
    Paused --> Waiting: window opened
    Waiting --> Drawing: next frame due
    Waiting --> [*]: program ends
```

While the pane's window is closed but `!GamePane` is still running, `pane:wait()` does not return, so the program pauses and uses no processor time. It continues from the same frame when the window opens again.

## Errors

Each method checks its SWI's result. A failure raises a Lua error at the line that called the method, with the SWI's name before the message, such as `GamePane_Tune: that tune is not ABC the player knows`.

## The module

### gp.attach

```lua
gp.attach([window])
```

Attaches to the pane that the program was run in, resets it to a clear 640 by 360 picture with the standard palette and no scene, and returns a pane object. A program has one pane. `window` is passed to the SWI and is normally omitted.

Errors: `GamePane_Attach: this program is not in a game pane: drag it onto !GamePane or !GraphTask`.

### gp.rgb

```lua
gp.rgb(r, g, b)
```

Returns the colour with red `r`, green `g` and blue `b`, each 0 to 255, packed as the number `&BBGGRR`. Values are taken modulo 256.

```lua
print(string.format("&%06X", gp.rgb(255, 128, 0)))   --> &0080FF
```

### gp.tune

```lua
gp.tune(abc)
```

Sends the music chip a tune written in ABC, a text notation in which notes are letters, and returns the tune's number for `gp.music`. The same text always returns the same number. The pane holds up to 64 tunes.

```lua
local tune = gp.tune("X:1\nT:Scale\nM:4/4\nL:1/8\nK:C\nCDEF GABc|")
gp.music(tune, true)
```

Errors: `GamePane_Tune: that tune is not ABC the player knows`, or the player's own reason; `GamePane_Tune: the game pane has room for 64 tunes`.

### gp.music

```lua
gp.music(tune [, loop])
```

Plays the tune with the number `tune`. When `loop` is true, the tune repeats when it ends. A tune that is already playing is stopped first.

Errors: `GamePane_Music: there is no tune of that number`.

### gp.no_music

```lua
gp.no_music()
```

Stops the music.

### gp.effect

```lua
gp.effect(effect [, param])
```

Plays a sound effect on the effects chip, which runs alongside the music so that an effect never interrupts the tune. `param` changes the sound and defaults to 0.

| Effect | Sound |
|---|---|
| 0 | A shot |
| 1 | An explosion |
| 2 | A dive |
| 3 | A pick-up |
| 4 | The player's end |

No sound is heard while the pane's window is closed.

Errors: `GamePane_Effect: there is no sound effect of that number`.

### gp.mute

```lua
gp.mute(on)
```

When `on` is true, the chips continue to run but are silent. `gp.mute(false)` restores the sound.

## Pane methods

#### pane:begin

```lua
pane:begin()
```

Starts drawing a frame.

#### pane:finish

```lua
pane:finish()
pane:present()
```

Shows the frame that has been drawn. `present` is another name for the same method.

#### pane:wait

```lua
pane:wait()
```

Flushes standard output, then waits until the next frame is due, a sixtieth of a second after the previous one. Call it once a frame to keep the program at 60 frames a second.

#### pane:clear

```lua
pane:clear(c)
```

Fills the whole pane with colour `c`.

#### pane:plot

```lua
pane:plot(x, y, c)
```

Sets the pixel at (`x`, `y`) to colour `c`.

#### pane:rect

```lua
pane:rect(x, y, w, h, c)
```

Fills the rectangle with its top left at (`x`, `y`), `w` pixels wide and `h` pixels high, with colour `c`. The parts outside the pane are not drawn.

#### pane:line

```lua
pane:line(x0, y0, x1, y1, c)
```

Draws a line from (`x0`, `y0`) to (`x1`, `y1`) in colour `c`.

#### pane:text

```lua
pane:text(x, y, s [, r, g, b [, scale]])
```

Draws the string `s` in the 8 by 8 system font, with its top left at (`x`, `y`). The colour is red `r`, green `g` and blue `b`, white by default. `scale`, from 1 to 8, makes each character `8 * scale` pixels wide and high. Returns the x position after the last character.

```lua
local after = pane:text(10, 10, "Score: ", 255, 255, 0)
pane:text(after, 10, tostring(score), 255, 255, 255)
pane:text(200, 150, "GAME OVER", 255, 64, 64, 3)
```

#### pane:colour

```lua
pane:colour(i, r, g, b)
```

Sets colour number `i` to red `r`, green `g` and blue `b` for the whole pane. Pixels already drawn in that colour change too.

#### pane:line_colour

```lua
pane:line_colour(i, y, r, g, b)
```

Sets colour `i`, from 0 to 15, on line `y` of the pane only. Setting a colour on each line produces a gradient. It works in `!GamePane` only.

```lua
for y = 0, 359 do
  pane:line_colour(0, y, 0, 0, math.floor(y * 200 / 359))   -- a blue sky
end
```

#### pane:scene

```lua
pane:scene(n [, over])
```

Shows backdrop scene `n`, from 0 to 11, behind the pane, or none with -1. When `over` is true, the pane is drawn over the scene and colour 0 lets the scene show through. It works in `!GamePane` only.

#### pane:define_sprite

```lua
pane:define_sprite(rows [, scheme])
```

Creates a sprite and returns its frame number. `rows` is a table of rows, each a table of colour numbers from 0 to 15, all of one length. Colour 0 is transparent. `scheme`, from 0 to 31, is the set of fifteen colours it is drawn in unless `pane:sprite` specifies another. All the sprites of a program share a sheet of 512 by 512 pixels. It works in `!GamePane` only, as all the sprite and tile methods do.

```lua
pane:sprite_colour(0, 1, 255, 220, 0)
local ball = pane:define_sprite {
  { 0, 1, 1, 0 },
  { 1, 1, 1, 1 },
  { 1, 1, 1, 1 },
  { 0, 1, 1, 0 },
}
```

Errors: `GamePane's sprites and tiles are !GamePane's: drag the program onto it`.

#### pane:sprite_colour

```lua
pane:sprite_colour(scheme, c, r, g, b)
```

Sets colour `c`, from 1 to 15, of a scheme.

#### pane:sprite

```lua
pane:sprite(x, y, frame [, flags [, alpha]])
```

Draws a sprite in this frame, with its top left at (`x`, `y`), over the pixels and the sprites drawn before it. Sprites must be drawn again in every frame, because `pane:begin` discards them. `flags` is any of these added together:

| Flag | What it does |
|---|---|
| `gp.FLIP_X`, `gp.FLIP_Y` | Flips the sprite from left to right, or from top to bottom |
| `gp.scale(n)` | Draws it `n` times as large, from 1 to 4 |
| `gp.scheme(s)` | Draws it in the colours of scheme `s` |

`alpha`, from 1 to 255, is how opaque it is. 0, or no value, is opaque.

#### pane:define_tile

```lua
pane:define_tile(rows)
```

Creates a tile of 8 by 8 pixels from eight rows of eight colour numbers, 0 to 255, and returns its number. There is room for 512 tiles. Colour 0 is transparent.

#### pane:map, pane:cell, pane:fill, pane:scroll and pane:layer

```lua
pane:map(layer, w, h)
pane:cell(layer, x, y, tile)
pane:fill(layer, x, y, w, h, tile)
pane:scroll(layer, x, y)
pane:layer(layer [, on])
```

There are four layers of tiles, numbered from 0 at the back to 3. `map` sets a layer's size in cells, up to 128 by 64. `cell` places a tile in a cell, and `fill` places it in a rectangle of cells. A tile of -1 leaves a cell empty. `scroll` moves the layer by pixels. `layer` hides it when `on` is false. The layers are kept from frame to frame. The sample `GamePane.Lua.Painter` is a complete program that uses them.

#### pane:close

```lua
pane:close()
```

Tells the pane that the program has finished with it.

#### pane:key

```lua
pane:key(k)
```

Returns `true` if the key with the negative INKEY number `k` is held down. INKEY numbers are BBC BASIC's numbers for single keys.

| Key | INKEY number |
|---|---|
| Left | -26 |
| Right | -122 |
| Up | -58 |
| Down | -42 |
| Space | -99 |
| Return | -74 |
| Escape | -113 |
| A to Z | the BBC numbers, such as -66 for A and -98 for Z |

Where the pane cannot tell whether a key is held, a key typed in the last quarter of a second counts as held.

#### pane:getkey

```lua
pane:getkey()
```

Returns the code of the next key typed in the pane, or 0 when there is none. Letters are returned in lower case. Up to 64 keys are queued until they are read.

```lua
local k = pane:getkey()
if k == string.byte("p") then paused = not paused end
```

#### pane:pointer

```lua
pane:pointer()
```

Returns the pointer's position on the pane, x and y, and the mouse buttons held, as the sum of 4 for Select, 2 for Menu and 1 for Adjust. The position is -1, -1 when the pointer is off the pane. In GraphTask the position is always -1, -1.

```lua
local mx, my, buttons = pane:pointer()
if buttons & 4 ~= 0 and mx >= 0 then pane:plot(mx, my, 15) end
```

## A small game

```lua
-- Catch: move the bat with Left and Right to catch the falling ball
local gp = require "gamepane"
local pane = gp.attach()
pane:colour(1, 255, 220, 0)        -- the ball
pane:colour(2, 80, 200, 255)       -- the bat
local blip = gp.tune("X:1\nL:1/16\nK:C\nceg")

local bat, ball_x, ball_y, score = 300, math.random(620), 0, 0
while true do
  if pane:key(-26) then bat = math.max(0, bat - 6) end
  if pane:key(-122) then bat = math.min(560, bat + 6) end
  ball_y += 4
  if ball_y >= 330 then
    if ball_x + 10 >= bat and ball_x <= bat + 80 then
      score += 1
      gp.music(blip)
    else
      gp.effect(1)
    end
    ball_x, ball_y = math.random(620), 0
  end
  pane:begin()
  pane:clear(0)
  pane:rect(ball_x, ball_y, 10, 10, 1)
  pane:rect(bat, 340, 80, 8, 2)
  pane:text(8, 8, "Score " .. score)
  pane:finish()
  pane:wait()
  if pane:key(-113) then break end
end
```

## Game controllers

The module `gamepad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

```lua
local gamepad = require "gamepad"

local pad = gamepad.read()              -- once a frame: every controller as one
if pad then                             -- nil when there is none
  x = x + pad.lx * 4                    -- the left stick, -1 to 1
  if pad:pressed "south" then jump() end
end
```

| Call | Gives |
|---|---|
| `gamepad.count()` | The number of controllers connected |
| `gamepad.event()` | A controller connected or removed since the program last asked, one per call, as `"came"` or `"gone"` and the slot, or `nil` when there are no more |
| `gamepad.read(slot)` | A reading of slot 0 to 3, or of every controller as one when no slot is given; `nil` when none is connected |
| `pad:held(button)`, `pad:pressed(button)` | Whether a button is held, and whether it was pressed since the program's last read. The buttons are `south`, `east`, `west`, `north`, `l1`, `r1`, `l2`, `r2`, `back`, `start`, `guide`, `l3`, `r3`, `up`, `down`, `left`, `right`, `share` and `touchpad` |
| `pad.lx`, `pad.ly`, `pad.rx`, `pad.ry` | The sticks, -1 to 1, where right and up are positive |
| `pad.lt`, `pad.rt` | The triggers, 0 to 1 |
| `gamepad.info(slot)` | A table: `kind`, `bluetooth`, `can_rumble`, `charging`, `battery`, `vendor`, `product` |
| `gamepad.rumble(strong, weak, seconds, slot)` | Vibrates the controller, 0 to 100, for at most 5 seconds |
| `gamepad.release()` | The program has finished with them for now |

## The game kit

The module `gamekit` (`lib/gamekit.lua`) contains what ROSLIN's games share: random numbers from a seed that are the same in every language, the keys held and pressed in each step, games recorded and replayed, and a table of the ten best scores in Choices.

```lua
local kit = require "gamekit"
kit.state = 42                        -- the seed
print(kit.rand(6), kit.rand(6))       --> 1    5
```

`!Gemsmith`, in `Apps.Games`, is a complete game written with the two modules. Its source is the file `Gemsmith` inside it.

See also: [GraphTask and VDU output](06-graphtask-and-vdu.md), [SWI calls](02-swi-calls.md).

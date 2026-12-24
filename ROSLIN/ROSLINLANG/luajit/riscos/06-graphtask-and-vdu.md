# GraphTask and VDU output

RISC OS programs have long drawn on the screen by writing VDU codes, a stream of bytes in which printable characters are text and control codes move the cursor, set colours and plot graphics. `!GraphTask` gives a program its own RISC OS screen in a desktop window, and draws the program's VDU stream on it. This chapter shows how a Lua program draws there.

## How output reaches the screen

When GraphTask runs a program, it sets the Linux environment variable `ROSLIN_TARGET` to `graphtask` and reads everything the program writes to its standard output and standard error as VDU codes. The keys typed in its window become the program's standard input.

| Where the program runs | What happens to VDU output |
|---|---|
| GraphTask | Every code takes effect: text, colours, windows and graphics. |
| A task window | Only printable text and line ends are shown. Other control codes are discarded. |

A Lua program can write VDU codes in two ways:

- through RISC OS, with `riscos.sys("OS_WriteC", code)`, `OS_Write0` and `OS_Plot`;
- directly, with `io.write(string.char(...))`, because standard output is the VDU stream.

Both reach the same screen. Lua's `io.stdout` is buffered, so call `io.stdout:flush()` before a SWI when you mix the two, to keep the bytes in order.

## Starting a program in GraphTask

- Drop the Lua file on `!GraphTask`'s icon or window.
- Type `*GraphTask LuaJIT file` at a `*` prompt. GraphTask opens a window and runs the command in it.
- In `!Code`, choose GraphTask as the place to run, then use Run.

The screen starts in MODE 28, which is 640 by 480 pixels in 256 colours. Graphics coordinates are in OS units, two to a pixel, so the screen is 1280 by 960 units with (0, 0) at the bottom left.

## VDU codes

These are the codes that a drawing program uses most. The bytes after a code are its parameters, each written as a byte, except that a coordinate is two bytes, the low byte first.

| Code | Parameters | Effect |
|---|---|---|
| 4 | | Text at the text cursor |
| 5 | | Text at the graphics cursor |
| 7 | | Bell |
| 8, 9, 10, 11 | | Move the text cursor left, right, down, up |
| 12 | | Clear the text window |
| 13 | | Carriage return |
| 16 | | Clear the graphics window |
| 17 | colour | Set the text colour |
| 18 | action, colour | Set the graphics colour |
| 19 | colour, mode, red, green, blue | Set a palette entry |
| 22 | mode | Change the screen mode |
| 23 | nine bytes | Many settings, such as cursor shape and character size |
| 24 | left, bottom, right, top (two bytes each) | Set the graphics window |
| 25 | plot code, x, y (two bytes each) | Plot, as `OS_Plot` does |
| 26 | | Reset the text and graphics windows |
| 28 | left, bottom, right, top | Set the text window |
| 30 | | Move the text cursor home |
| 31 | x, y | Move the text cursor to column x, row y |

```lua
-- writes VDU codes with io.write
local function vdu(...) io.write(string.char(...)) end
local function word(v) return v % 256, math.floor(v / 256) % 256 end

vdu(12)                                -- clear the screen
vdu(31, 10, 5) io.write("Hello")       -- text at column 10, row 5
vdu(25, 4, word(200)) vdu(word(200))   -- move to (200, 200)
vdu(25, 5, word(1000)) vdu(word(700))  -- draw a line to (1000, 700)
io.stdout:flush()
```

## Drawing with OS_Plot

`OS_Plot` takes the plot code in R0 and the point in R1 and R2. It is the same as VDU 25 and is easier to call.

| Code | Plots |
|---|---|
| 4 | Move to the point |
| 5 | A line to the point |
| 101 | A filled rectangle from the last point to this one |

```lua
local riscos = require "riscos"

local function plot(code, x, y) riscos.sys("OS_Plot", code, x, y) end
local function colour(r, g, b)
  local w = b * 0x1000000 + g * 0x10000 + r * 0x100
  if w >= 0x80000000 then w = w - 0x100000000 end
  riscos.sys("ColourTrans_SetGCOL", w, 0, 0, 0, 0)
end

riscos.sys("OS_WriteC", 16)            -- clear the graphics window
for i = 0, 15 do
  colour(i * 16, 255 - i * 16, 128)
  plot(4, 80 + i * 70, 100)
  plot(101, 130 + i * 70, 100 + i * 50)
end
colour(255, 255, 255)
plot(4, 0, 0)
plot(5, 1279, 959)
```

`ColourTrans_SetGCOL` chooses the colour nearest to a 24-bit colour, so a program does not need to know the palette.

## Reading the screen's size

`OS_ReadModeVariable` returns the size of the current mode, so a program can work in any mode:

```lua
local riscos = require "riscos"
local function mode_var(v) return select(3, riscos.sys("OS_ReadModeVariable", -1, v)) end
local width = (mode_var(11) + 1) * 2 ^ mode_var(4)    -- in OS units
local height = (mode_var(12) + 1) * 2 ^ mode_var(5)
print(width, height)                                   --> 1280  960
```

## Keys

The keys typed in GraphTask's window arrive on standard input. `io.read("*l")` reads a line when Return is pressed, and `io.read(1)` reads one byte. Click in the window first so that it has the keyboard.

```lua
io.write("Your name? ") io.stdout:flush()
local name = io.read("*l")
print("Hello, " .. (name or "?"))
```

## The game pane in GraphTask

A program that uses the [gamepane module](05-gamepane.md) also runs in GraphTask. Its drawing calls are converted to VDU codes. The screen is set to MODE 28, the pane occupies the middle 360 rows, and its colours are set with VDU 19. Scenes, sprites, tiles and single-line colours are not drawn there, and the pointer is always reported as off the pane.

## An example: turtle graphics

The samples include `Examples.GraphTask.Lua.Turtle`, a turtle graphics program in Lua. Run it with:

```text
*GraphTask LuaJIT Examples.GraphTask.Lua.Turtle
```

It reads commands such as `FD 100`, `RT 90` and `REPEAT 36 [ FD 10 RT 10 ]`, draws with `OS_Plot` and `ColourTrans_SetGCOL`, sets a graphics window and a text window with VDU 24 and VDU 28, and reads the screen's size with `OS_ReadModeVariable`. It is a good model for a program that mixes text input with graphics.

See also: [SWI calls](02-swi-calls.md), [running programs](../guide/02-running-programs.md#running-a-program-in-graphtask), [the game pane](05-gamepane.md).

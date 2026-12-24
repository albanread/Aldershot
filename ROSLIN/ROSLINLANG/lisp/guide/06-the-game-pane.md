# The game pane

The package `gamepane` draws in !GamePane's canvas and in !GraphTask's screen.
The pane runs the program. A Lisp file dropped on the pane's icon, or sent to
it by Run in, starts ROSLIN's Lisp with the file, and the program attaches to
the pane and draws frames until it ends.

## Where the program is

```lisp
(gamepane:where)   ; => 0
```

Outside a pane, `gamepane:where` returns `gamepane:*none*`. In !GamePane it
returns `gamepane:*canvas*` and in !GraphTask `gamepane:*graphtask*`.
`gamepane:attach` binds the program to the pane it was started for, and
returns where it is. A program begins by calling it.

## A frame

`gamepane:begin` starts a frame, the drawing calls draw it, and
`gamepane:present` shows it. `gamepane:wait` waits for the next sixtieth of a
second, and ends the program if the pane has closed. A program that continues
to draw calls it once a frame.

| Call | What it draws |
|---|---|
| `gamepane:clear` colour | the whole canvas, in one colour |
| `gamepane:plot` x y colour | one pixel |
| `gamepane:rect` x y width height colour | a filled rectangle, its top left at x, y |
| `gamepane:line` x0 y0 x1 y1 colour | a line between two points |
| `gamepane:text` x y string colour scale | text with its top left at x, y, at scale 1 to 8; returns the x after it |
| `gamepane:colour` number bbggrr line | sets one of the pane's colours, for the whole canvas or for one line of it |

The canvas is 640 by 360 (`gamepane:*width*`, `gamepane:*height*`), with its
origin at the top left. A colour is a number `&BBGGRR`, with blue in its top
byte, green in the middle and red in the lowest, which `gamepane:rgb` builds
from its three parts:

```lisp
(gamepane:rgb 255 0 0)   ; => 255
(gamepane:rgb 0 255 0)   ; => 65280
(gamepane:rgb 0 0 255)   ; => 16711680
```

## A program

`examples/draw.lisp` draws one frame and holds it for
six seconds:

```common-lisp
(gamepane:attach)
(gamepane:colour 1 (gamepane:rgb 255 0 0))
(gamepane:colour 2 (gamepane:rgb 0 255 0))
(gamepane:begin)
(gamepane:clear 0)
(gamepane:rect 100 100 200 100 1)
(gamepane:rect 400 100 120 120 2)
(gamepane:line 320 220 600 340 2)
(gamepane:text 100 250 "drawn" (gamepane:rgb 255 255 255) 2)
(gamepane:present)
(dotimes (i 360) (gamepane:wait))
```

## Tiles

!GamePane has four layers of tiles, each 8 by 8 pixels in one of the pane's
sixteen colours. `gamepane:define-tile` creates a tile from its 64 colour
numbers and returns the tile's number. `gamepane:map` sets the size of a layer
in cells, `gamepane:cells` and `gamepane:row` place tiles on it,
`gamepane:scroll` scrolls it, and `gamepane:layer` says whether it is drawn.
These calls do nothing in !GraphTask, which draws VDU codes and has no tiles.

## Input

```lisp
(gamepane:pointer)
```

This returns three values: the pointer's x and y on the canvas, and its
buttons (4 Select, 2 Menu, 1 Adjust). The x and y are -1 and -1 when the
pointer is off the canvas. `gamepane:key` returns the next key typed in the
pane, as a RISC OS key code (27 is Escape), or 0. `gamepane:held` reports
whether a key is held (`-26` Left, `-122` Right, `-42` Down, `-58` Up, `-99`
Space).

## Game controllers

The package `gamepad` reads Xbox, PlayStation, Nintendo and other controllers.
Any program may read the controllers, including one that is not in a pane. 
[Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

`(gamepad:read-pad)` reads every controller as one, and `(gamepad:read-pad 0)`
reads the one in slot 0. It returns `nil` when there is none. On the value it
returns, `(gamepad:held-p pad :south)` tells whether a button is held and
`(gamepad:pressed-p pad :south)` whether it was pressed since the program's
last read. `gamepad:*buttons*` lists the buttons. `gamepad:lx`, `ly`, `rx` and
`ry` are the sticks, from -1.0 to 1.0, and `lt` and `rt` are the triggers.
`(gamepad:rumble 70 0 0.2)` makes it vibrate, `(gamepad:pad-count)` returns
how many there are, `(gamepad:pad-event)` returns `:came` or `:gone` and a
slot for each controller that has been connected or removed since the program
last asked, and `(gamepad:release)` declares that the program has finished
with them.

## !GraphTask

In !GraphTask the same calls are made with VDU codes, and there are no tiles.
For a program that draws with `riscos:vdu` directly, see
[running a file](03-running-a-file.md).

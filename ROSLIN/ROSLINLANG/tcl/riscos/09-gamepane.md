# The game pane

The `gamepane` package, version 1.1, lets a Tcl program draw simple graphics and read keys in one of two ROSLIN run targets: `!GamePane`, a window with a drawing canvas, or `!GraphTask`, a window that emulates a RISC OS screen. The procedures are those of BOX's `gamepane` package, version 1.0. This version is numbered 1.1 so that it is chosen where BOX's is also present.

```tcl
package require gamepane
set pane [gamepane::attach]
gamepane::colour $pane 1 255 0 0          ;# colour 1 is red
for {set x 0} {$x < 600} {incr x 4} {
    gamepane::begin $pane
    gamepane::clear $pane 0
    gamepane::rect $pane $x 150 40 40 1
    gamepane::text $pane 10 10 "Press Q to stop"
    gamepane::finish $pane
    if {[gamepane::getkey $pane] == 113} break
    gamepane::wait $pane
}
```

## Running a program in a pane

Drag the Tcl file onto the `!GamePane` or `!GraphTask` window, or choose that run target in the `!Code` editor. The run target starts `!Tcl`'s `tclsh` with the file, and sets the environment variable `ROSLIN_TARGET` to `gamepane` or `graphtask`, and `TCLLIBPATH` to `!Tcl`'s `lib` directories, so that the package is found.

ROSLIN's Tcl calls no SWIs for this package, and everything is written to standard output. In `!GamePane`, each call is a GamePane command in an escape sequence, which `!GamePane` draws on its canvas. In `!GraphTask`, each call is sent as VDU codes, in screen mode 28, with the pane in the middle 360 rows of the screen. Keys are read from standard input.

## The pane

The pane is 640 by 360 pixels, with (0, 0) at its top left and `y` increasing downwards. A colour is a number from 0 to 255. Each colour starts as the corresponding entry of RISC OS's 256-colour palette, until [gamepane::colour](#gamepanecolour) changes it. Sprites, tiles, scenes and sound are not available. The pane argument `p` that every procedure takes is the value [gamepane::attach](#gamepaneattach) returns.

## The procedures

### gamepane::attach

```tcl
gamepane::attach ?window?
```

Connects to the pane the program runs in, and returns the pane, which is 1. In `!GraphTask` it selects mode 28 and sets up the palette. `window` is accepted and ignored.

Errors: `this program is not in a game pane: drag it onto !GamePane or !GraphTask`, when `ROSLIN_TARGET` is not `gamepane` or `graphtask`.

See also: [gamepane::begin](#gamepanebegin), [gamepane::finish](#gamepanefinish).

### gamepane::begin

```tcl
gamepane::begin p
```

Starts a frame. It does nothing, and is kept for BOX's programs.

See also: [gamepane::attach](#gamepaneattach), [gamepane::finish](#gamepanefinish).

### gamepane::finish

```tcl
gamepane::finish p
```

Ends a frame. In `!GamePane`, it shows what has been drawn. It also flushes the output.

See also: [gamepane::begin](#gamepanebegin), [gamepane::present](#gamepanepresent).

### gamepane::present

```tcl
gamepane::present p
```

This is the same as [gamepane::finish](#gamepanefinish).

See also: [gamepane::finish](#gamepanefinish), [gamepane::wait](#gamepanewait).

### gamepane::wait

```tcl
gamepane::wait p
```

Waits until the next frame is due, a sixtieth of a second (16667 microseconds) after the last. If the program has fallen more than a tenth of a second behind, it starts counting again from the present moment. It flushes the output first.

See also: [gamepane::present](#gamepanepresent), [gamepane::clear](#gamepaneclear).

### gamepane::clear

```tcl
gamepane::clear p c
```

Fills the pane with colour `c`.

See also: [gamepane::wait](#gamepanewait), [gamepane::plot](#gamepaneplot).

### gamepane::plot

```tcl
gamepane::plot p x y c
```

Sets the pixel at `x`, `y` to colour `c`. A pixel outside the pane is ignored.

See also: [gamepane::clear](#gamepaneclear), [gamepane::rect](#gamepanerect).

### gamepane::rect

```tcl
gamepane::rect p x y w h c
```

Fills the rectangle with its top left at `x`, `y`, `w` wide and `h` high, with colour `c`. It is clipped to the pane.

See also: [gamepane::plot](#gamepaneplot), [gamepane::line](#gamepaneline).

### gamepane::line

```tcl
gamepane::line p x0 y0 x1 y1 c
```

Draws a line from `x0`, `y0` to `x1`, `y1` in colour `c`.

See also: [gamepane::rect](#gamepanerect), [gamepane::colour](#gamepanecolour).

### gamepane::colour

```tcl
gamepane::colour p i r g b
```

Sets colour `i` to the red, green and blue levels given, each from 0 to 255.

See also: [gamepane::line](#gamepaneline), [gamepane::text](#gamepanetext).

### gamepane::text

```tcl
gamepane::text p x y s ?r? ?g? ?b? ?scale?
```

Draws the string `s` with its top left at `x`, `y`, in the colour `r`, `g`, `b`, which defaults to white, magnified by `scale`, from 1 to 8, by default 1. Each character is 8 by 8 pixels before magnification. Control characters are removed. It returns the `x` just after the text. In `!GraphTask`, the nearest palette colour is used, and the text is sent as Latin-1.

```tcl
set x [gamepane::text $pane 10 10 "Score: " 255 255 0]
gamepane::text $pane $x 10 $score
```

See also: [gamepane::colour](#gamepanecolour), [gamepane::getkey](#gamepanegetkey).

### gamepane::getkey

```tcl
gamepane::getkey p
```

Returns the code of the next key typed in the pane, or 0 if none is waiting. Letters are returned in lower case.

See also: [gamepane::text](#gamepanetext), [gamepane::key](#gamepanekey).

### gamepane::key

```tcl
gamepane::key p k
```

Returns 1 if the key `k` is held. `k` is a negative INKEY number, as BBC BASIC uses: -99 Space, -74 Return, -113 Escape, and the letters, such as -17 Q, -98 Z, -66 A. Because the pane reports only typed characters, "held" means typed in the last quarter of a second.

See also: [gamepane::getkey](#gamepanegetkey), [gamepane::pointer](#gamepanepointer).

### gamepane::pointer

```tcl
gamepane::pointer p
```

Returns `-1 -1 0`, because a program without SWIs is not told where the pointer is.

See also: [gamepane::key](#gamepanekey), [gamepane::scene](#gamepanescene).

### gamepane::scene

```tcl
gamepane::scene p n ?over?
```

Does nothing. Scenes are not available.

See also: [gamepane::pointer](#gamepanepointer), [gamepane::linecolour](#gamepanelinecolour).

### gamepane::linecolour

```tcl
gamepane::linecolour p i y r g b
```

Does nothing. Colour changes by line are not available.

See also: [gamepane::scene](#gamepanescene), [gamepane::pointer](#gamepanepointer).

### Lower-level procedures

| Procedure | Purpose |
|---|---|
| `gamepane::rgb r g b` | A colour as a number: `b<<16 \| g<<8 \| r` |
| `gamepane::vidc256 i` | The RGB of RISC OS's 256-colour palette entry `i` |
| `gamepane::out bytes` | Writes bytes to the pane |
| `gamepane::vdu ?n ...?` | Writes VDU codes, each a byte |
| `gamepane::call name ?arg ...?` | Writes a GamePane command, in `!GamePane` |
| `gamepane::gx x`, `gamepane::gy y` | A pane position as `!GraphTask` OS units |
| `gamepane::plotk k x y` | A VDU 25 plot |
| `gamepane::gcol c` | Selects a colour in `!GraphTask` |
| `gamepane::keysin` | Reads waiting keys from standard input |

## Game controllers

The package `gamepad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

```tcl
package require gamepad

set pad [gamepad::read]                 ;# once a frame: every controller as one
if {$pad ne ""} {                       ;# empty when there is none
    puts "[dict get $pad lx] [dict get $pad ly]"
    if {"south" in [dict get $pad pressed]} { gamepad::rumble 70 0 200 }
}
```

| Procedure | Gives |
|---|---|
| `gamepad::count` | The number connected |
| `gamepad::event` | A controller connected or removed since the program last asked, one for each call, as `came` or `gone` and the slot. Empty when there is nothing more |
| `gamepad::read ?slot?` | A dict: `held` and `pressed`, lists of buttons; `lx`, `ly`, `rx` and `ry`, the sticks from -1.0 to 1.0; `lt` and `rt`, the triggers. Empty when no controller is connected |
| `gamepad::info slot` | A dict: `kind`, `bluetooth`, `canrumble`, `charging`, `battery` |
| `gamepad::rumble strong weak ms ?slot?` | Shakes the controller, 0 to 100, for at most 5000 ms |
| `gamepad::release` | The program has finished with them for now |

## See also

- [Running programs](../guide/03-running-programs.md#run-targets)
- [SWIs and memory](04-swis-and-memory.md)

# Drawing a frame

A game pane program redraws its picture for every frame. This chapter describes the frame loop, the colours, the drawing calls, and the same small program in several languages.

## The frame loop

```mermaid
stateDiagram-v2
    [*] --> Attached: attach
    Attached --> Drawing: begin
    Drawing --> Drawing: clear, plot, rect, line, text, sprites
    Drawing --> Shown: present
    Shown --> Waiting: wait
    Waiting --> Paused: the window is closed
    Paused --> Waiting: the window is opened
    Waiting --> Drawing: the next frame is due
    Waiting --> [*]: the program ends
```

1. **Attach**, once, before any drawing. It finds the pane that the program runs in and resets it to a clear 640 by 360 picture, the standard palette, no scene and the 8 by 8 font. Outside a pane, such as in a task window, it fails with the error `this program is not in a game pane: drag it onto !GamePane or !GraphTask`.
2. **Begin** starts a frame and empties its lists of sprites and text.
3. The drawing calls draw the frame.
4. **Present** shows it. `!GamePane` never shows a frame that is half drawn.
5. **Wait** sleeps until the next frame is due, a sixtieth of a second after the last. A program that falls more than a few frames behind restarts its timing from the current time, so that a slow frame does not cause a burst of fast ones.

The index plane keeps what was drawn in it from one frame to the next, so a program that draws only what changed does not need to clear the pane. The sprites and text are redrawn each frame from that frame's lists.

## Colours

A drawing call takes a colour number from 0 to 255. The colour call changes a palette entry to any red, green and blue values, for the whole pane or, for colours 0 to 15, for a range of lines. Text and sprite colours are given as red, green and blue, packed as the number &BBGGRR, with blue in bits 16 to 23, green in bits 8 to 15 and red in bits 0 to 7.

Setting the program's own palette at the start is clearer than using the standard colours by number.

## The drawing calls

| Call | Draws |
|---|---|
| clear `c` | The whole pane in colour `c` |
| plot `x y c` | One pixel |
| rect `x y w h c` | A filled rectangle `w` pixels wide and `h` high, with its top left at (`x`, `y`) |
| line `x0 y0 x1 y1 c` | A line, both ends included |
| colour `i r g b` | Sets palette entry `i` |
| text `x y s colour scale` | A string in the 8 by 8 font, with its top left at (`x`, `y`). Returns the x coordinate just after it |

Shapes are clipped to the pane.

## The same program in four languages

Each of these moves a blue square to and fro across the pane, with a line of text, until Escape is pressed.

Python, with the `gamepane` module:

```python
import gamepane

pane = gamepane.attach()
pane.colour(1, 40, 160, 255)
x, dx = 0, 3
while not pane.key(-113):              # Escape
    pane.begin()
    pane.clear(0)
    pane.rect(x, 150, 60, 60, 1)
    pane.text(10, 10, "Escape stops")
    pane.finish()
    pane.wait()
    x += dx
    if x < 0 or x > 580:
        dx = -dx
```

Lua, with its `gamepane` module:

```lua
local gp = require "gamepane"
local pane = gp.attach()
pane:colour(1, 40, 160, 255)

local x, dx = 0, 3
while not pane:key(-113) do            -- Escape
  pane:begin()
  pane:clear(0)
  pane:rect(x, 150, 60, 60, 1)
  pane:text(10, 10, "Escape stops", 255, 255, 255)
  pane:finish()
  pane:wait()
  x = x + dx
  if x < 0 or x > 580 then dx = -dx end
end
```

Tcl, with the `gamepane` package:

```tcl
package require gamepane
set pane [gamepane::attach]
gamepane::colour $pane 1 40 160 255
set x 0
set dx 3
while {![gamepane::key $pane -113]} {
    gamepane::begin $pane
    gamepane::clear $pane 0
    gamepane::rect $pane $x 150 60 60 1
    gamepane::text $pane 10 10 "Escape stops"
    gamepane::finish $pane
    gamepane::wait $pane
    incr x $dx
    if {$x < 0 || $x > 580} { set dx [expr {-$dx}] }
}
```

C, with the typed calls of `riscos_gamepane.h`, linked with ROSLIN's library:

```c
#include <stdio.h>

#include "riscos_gamepane.h"

int main(void)
{
    struct gamepane_input in;
    int x = 0, dx = 3;

    if (gamepane_attach() == GAMEPANE_NONE) {
        fprintf(stderr, "Drag this program onto !GamePane or !GraphTask\n");
        return 1;
    }
    gamepane_colour(1, 0xFFA028, -1);          /* &BBGGRR: red 40, green 160, blue 255 */
    for (;;) {
        gamepane_input(-113, &in);             /* Escape */
        if (in.held)
            break;
        gamepane_begin();
        gamepane_clear(0);
        gamepane_rect(x, 150, 60, 60, 1);
        gamepane_text(10, 10, "Escape stops", 0xFFFFFF, 1);
        gamepane_present();
        gamepane_wait();
        x += dx;
        if (x < 0 || x > 580)
            dx = -dx;
    }
    return 0;
}
```

In Python and Tcl, `finish` is the present call. In the escape-stream languages `begin` does nothing, and is kept so that programs written for BOX's game pane run unchanged.

BBC BASIC has no binding to the game pane. A BBC BASIC game draws in `!BASIC`'s own window, with its graphics statements and screen banks.

## See also

- [What the game pane is](01-what-the-game-pane-is.md)
- [Sprites, tiles and scenes](03-sprites-tiles-and-scenes.md)
- [Input and sound](04-input-and-sound.md)
- The game pane chapter of each language's manual, listed in [Targets by language](../languages/01-targets-by-language.md#game-pane-programs)

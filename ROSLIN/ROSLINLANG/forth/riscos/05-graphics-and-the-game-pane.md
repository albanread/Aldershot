# Graphics and the game pane

Forth has no drawing words of its own. A Forth program draws in one of two ways, each tied to the application that runs it:

- **Under `!GraphTask`**, with VDU codes. GraphTask gives the program its own RISC OS screen in a desktop window, and draws everything the program writes as a VDU stream: text, colours, lines, circles and filled shapes, in the manner of RISC OS's screen.
- **Under `!GamePane`**, with the `GamePane_` SWIs. The game pane is a picture of 640 by 360 pixels, each a colour number, with sprites, tiles, text and sound, made for games.

Run a program under either one by dragging its file onto the application's window or icon. The file's type, &A74, tells the application to run it with `!Forth.bin.f66`. See [Running programs](../guide/04-running-programs.md).

In a task window or the Forth shell, the drawing does not appear. From the shell, choose Run in from Run's menu to run the entry, or the file in the program pane, in either application.

## VDU codes

VDU codes are the byte stream that carries RISC OS's text and graphics output. A printable character is drawn as text. A control code from 0 to 31 starts a command, and the bytes after it are the command's arguments. A Forth program writes them with [`emit`](../library/09-console-and-time.md#emit), with [`page`](../library/09-console-and-time.md#page) and [`at-xy`](../library/09-console-and-time.md#at-xy), which write VDU 12 and 31, or with the SWIs `OS_WriteC` and `OS_Plot`.

| Code | Bytes after it | What it does |
|---|---|---|
| 4 | | Writes text at the text cursor |
| 5 | | Writes text at the graphics cursor |
| 12 | | Clears the text area |
| 16 | | Clears the graphics area |
| 17 | colour | Sets the text colour |
| 18 | action, colour | Sets the graphics colour |
| 22 | mode | Changes the screen mode |
| 25 | k, x low, x high, y low, y high | Plots: moves, draws lines, fills shapes |
| 29 | x low, x high, y low, y high | Moves the graphics origin |
| 31 | column, row | Moves the text cursor |

Coordinates are in OS units, with (0, 0) at the bottom left of the screen. GraphTask's screen starts as 640 by 480 pixels, which is 1280 by 960 OS units.

```forth
\ needs RISC OS: it calls a SWI
: plot ( k x y -- ) 3 swi" OS_Plot" sys ;
: move-to ( x y -- ) 4 -rot plot ;
: line-to ( x y -- ) 5 -rot plot ;
: box ( -- ) 100 100 move-to 600 100 line-to 600 500 line-to 100 500 line-to 100 100 line-to ;
page  box  10 2 at-xy ." A box drawn by Forth"
```

`OS_Plot` takes the plot code `k` in R0 and the point in R1 and R2, and writes VDU 25 with them. These plot codes are the most used:

| k | Plots |
|---|---|
| 4 | Moves to the point |
| 5 | A line to the point |
| 85 | A filled triangle with the last two points |
| 101 | A filled rectangle with the last point as the other corner |
| 149 | A circle, through the point, centred on the last point |
| 157 | A filled circle, through the point, centred on the last point |

`ColourTrans_SetGCOL` sets the graphics colour from a colour given as `&BBGGRR00`:

```forth
\ needs RISC OS: it calls a SWI
: colour ( &BBGGRR00 -- ) 0 0 0 0 5 swi" ColourTrans_SetGCOL" sys ;
$0000FF00 colour  700 300 move-to 800 300 157 -rot plot   \ a red disc
```

The examples Shapes, Bounce and Hanoi in `!Forth.Examples` draw this way. See [The examples](../guide/06-examples.md).

## The game pane

A program in the game pane draws a frame at a time. It begins a frame, draws into it, presents it, and waits for the next one. The pane is 640 pixels wide and 360 high, with (0, 0) at the top left, and each pixel is a colour number from 0 to 255. Colours start as RISC OS's 256-colour palette, with 0 black and 255 white.

Each drawing SWI takes the pane's handle in R0. A program has one pane, whose handle is 1.

```forth
\ needs RISC OS: it calls a SWI
: gp ( x0 ... xk-1 k n -- ) sys ;
: clear ( c -- ) 1 swap 2 swi" GamePane_Clear" gp ;
: rect ( x y w h c -- ) >r >r >r >r >r 1 r> r> r> r> r> 6 swi" GamePane_Rect" gp ;
: frame ( -- ) 1 1 swi" GamePane_Begin" gp ;
: show ( -- ) 1 1 swi" GamePane_Present" gp  1 1 swi" GamePane_Wait" gp ;
: run ( -- )
  1 1 swi" GamePane_Attach" gp
  320 0 do  frame 0 clear  i 150 40 40 255 rect  show  loop
  1 1 swi" GamePane_Close" gp ;
run
```

These are the SWIs that draw and read input. They work under `!GamePane` and under `!GraphTask`, which shows the pane in the middle of a MODE 28 screen.

| SWI | Registers in | Registers out | What it does |
|---|---|---|---|
| `GamePane_Attach` | R0 1 | R0 1, R1 the canvas or 0 | Joins the pane the program was run in |
| `GamePane_Begin` | R0 1 | R0 the canvas or 0 | Begins a frame |
| `GamePane_Clear` | R0 1, R1 colour | | Fills the frame with a colour |
| `GamePane_Plot` | R0 1, R1 x, R2 y, R3 colour | | Sets one pixel |
| `GamePane_Rect` | R0 1, R1 x, R2 y, R3 width, R4 height, R5 colour | | Fills a rectangle |
| `GamePane_Line` | R0 1, R1 x0, R2 y0, R3 x1, R4 y1, R5 colour | | Draws a line |
| `GamePane_Colour` | R0 1, R1 colour number, R2 &BBGGRR, R3 first line, R4 last line | | Sets a colour of the palette; R3 of -1 means the whole pane |
| `GamePane_Text` | R0 1, R1 x, R2 y, R3 string, R4 &BBGGRR, R5 scale | R0 | Writes text |
| `GamePane_Input` | R0 1, R1 an INKEY number, or 1 | R0 x, R1 y, R2 buttons, R3 held, R4 focus, R5 key | Reads the pointer and the keys |
| `GamePane_Present` | R0 1 | | Shows the frame |
| `GamePane_Wait` | R0 1 | | Waits for the next frame, at 60 frames a second |
| `GamePane_Close` | R0 1 | | Ends the program's use of the pane |

`GamePane_Input` returns the pointer's position on the pane, or -1 when it is off it, and the mouse buttons, 4 for Select, 2 for Menu and 1 for Adjust. With a negative INKEY number in R1, R3 shows whether that key is held down. With 1 in R1, R5 holds the next key typed in the pane, or 0.

Sprites, tiles, backdrop scenes and per-line colours work only under `!GamePane`: `GamePane_DefineSprite`, `GamePane_LoadSprites`, `GamePane_SpriteColour`, `GamePane_Sprite`, `GamePane_Tiles` and `GamePane_Scene`. The sound SWIs `GamePane_Tune`, `GamePane_Music` and `GamePane_Effect` play through the pane's two sound chips. These are described in ROSLIN's specification of the game pane.

Errors: a drawing SWI called by a program that is not in a game pane returns the error `this program is not in a game pane: drag it onto !GamePane or !GraphTask`. A sprite, tile or scene SWI called under `!GraphTask` returns `GamePane's sprites and tiles are !GamePane's: drag the program onto it`.

## The GamePane library

The file `!Forth.Library.GamePane` wraps the SWIs in a few words. Load it with `include <Forth$Dir>.Library.GamePane`.

| Word | What it does |
|---|---|
| `gp-attach ( -- )` | Joins the pane, or prints a message and throws -1 when the program is not in one |
| `gp-in-pane? ( -- flag )` | True when the program is in a pane |
| `gp-begin ( -- )` | Begins a frame |
| `gp-present ( -- )` | Shows the frame |
| `gp-wait ( -- )` | Waits for the next frame |
| `gp-clear ( c -- )` | Fills the frame with the colour `c` |
| `gp-plot ( x y c -- )` | Sets one pixel |
| `gp-rect ( x y w h c -- )` | Fills a rectangle |
| `gp-line ( x0 y0 x1 y1 c -- )` | Draws a line |
| `gp-colour ( i r g b -- )` | Sets colour number `i` of the palette |
| `gp-text ( x y z-text rgb scale -- x' )` | Writes text in the colour &RRGGBB, and returns the place where it ended |
| `gp-key? ( k -- flag )` | True while the key with the negative INKEY number `k` is held down |
| `gp-nextkey ( -- c )` | Returns the next key typed in the pane, or 0 |
| `gp-pointer ( -- x y buttons )` | Returns the pointer's position, -1 off the pane, and the mouse buttons |

```forth
\ needs !Forth: Library.GamePane is a file of the application
\ needs RISC OS: it calls a SWI
include <Forth$Dir>.Library.GamePane
: slide ( -- ) gp-attach  600 0 do  gp-begin 0 gp-clear  i 150 40 40 255 gp-rect  gp-present gp-wait  loop ;
slide
```

The example `Pane` uses it. See [The examples](../guide/06-examples.md).

## Game controllers

The library `GamePad` reads Xbox, PlayStation, Nintendo and other controllers. A program loads it with `include <Forth$Dir>.Library.GamePad`. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

| Word | Stack | What it does |
|---|---|---|
| `pad-count` | ( -- n ) | How many are connected |
| `pad-event` | ( -- slot what ) | What has connected or disconnected since the program last asked, one event a call: 1 one connected, 2 one disconnected, 0 nothing more |
| `pad-read` | ( slot -- ) | Reads slot 0 to 3, or -1 for every controller as one. The words below then return what it read |
| `pad-held`, `pad-pressed` | ( -- bits ) | The buttons held, and those pressed since the last read |
| `pad-lx`, `pad-ly`, `pad-rx`, `pad-ry` | ( -- n ) | The sticks, -32767 to 32767: right and up are positive |
| `pad-lt`, `pad-rt` | ( -- n ) | The triggers, 0 to 32767 |
| `pad-rumble` | ( slot strong weak cs -- ) | Shakes it, 0 to 100, for at most 500 centiseconds |
| `pad-release` | ( -- ) | The program has finished with them for now |

The buttons are constants, `pad-south` and the others. After `-1 pad-read`, the phrase `pad-pressed pad-south and` is true once at each press of the lowest button.

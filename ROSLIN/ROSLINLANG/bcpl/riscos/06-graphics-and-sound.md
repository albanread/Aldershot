# Graphics and sound

A BCPL program on ROSLIN draws in one of two ways. In GraphTask it sends VDU codes, RISC OS's stream of text and graphics commands, and GraphTask draws them. In the game pane it calls the `gamepane` module. Sound comes from the game pane's tunes and effects. This chapter describes VDU graphics and the sound calls, and [the game pane](05-gamepane.md) describes the other method.

## VDU graphics in GraphTask

[VDU](../glossary.md#v) codes are bytes that RISC OS reads as commands. Some bytes print characters, and others select a screen mode, set colours or plot shapes. `!GraphTask` runs a program and draws what its VDU codes describe in a window. The Task window draws them too, in the program's block, but the IDE's output pane does not. Run graphics programs in GraphTask, either by dragging the BCPL file onto `!GraphTask` or by choosing Run in, GraphTask in the IDE.

The default screen in GraphTask is 640 by 480 pixels. Graphics coordinates are in [OS units](../glossary.md#o), two to a pixel, so the screen is 1280 by 960 OS units, with (0, 0) at the bottom left and y counting upwards.

The [riscos module](02-the-riscos-module.md) sends the codes:

| VDU codes | Routine | Effect |
|---|---|---|
| 22, m | `riscos_mode(m)` | Selects screen mode m; mode 28 is 640 by 480 with 256 colours |
| 12 | `riscos_cls()` | Clears the text window |
| 16 | `riscos_vdu(16)` | Clears the graphics window |
| 17, c | `riscos_colour(c)` | Sets the text colour |
| 18, a, c | `riscos_vdu` three times | Sets the graphics colour c, with action a (0 to plot) |
| 25, k, x, y | `riscos_plot(k, x, y)` | Plots with code k at (x, y) |
| 31, x, y | `riscos_tab(x, y)` | Moves the text cursor |
| 5 and 4 | `riscos_vdu(5)`, `riscos_vdu(4)` | Prints text at the graphics cursor, or at the text cursor again |

`riscos_plot` calls `OS_Plot`, which is the same as VDU 25. The most commonly used plot codes are these.

| Code | Plots |
|---|---|
| 4 | Moves the graphics cursor to the point |
| 5 | Draws a line from the graphics cursor to the point |
| 69 | A single point |
| 85 | A filled triangle with the last two points |
| 101 | A filled rectangle with the last point as its opposite corner |
| 157 | A filled circle centred on the last point, through the given point |

```bcpl
// gcol: the graphics colour c
LET gcol(c) BE $( riscos_vdu(18); riscos_vdu(0); riscos_vdu(c) $)

LET START() BE $(
    riscos_mode(28)
    gcol(3)
    riscos_plot(4, 200, 200)              // move to a corner
    riscos_plot(101, 600, 500)            // fill a rectangle to the other
    gcol(1)
    FOR i = 0 TO 10 DO $(
        riscos_plot(4, 640, 480)
        riscos_plot(5, 100 * i + 140, 900)
    $)
    riscos_vdu(5)                         // text at the graphics cursor
    riscos_plot(4, 100, 80)
    WRITES("Drawn by BCPL")
    riscos_vdu(4)
$)
```

Text written with `WRITES` and the other output routines is sent to the same VDU stream, so it is mixed with the graphics in order.

## Sound

The run-time system's own `Sound_*` and `Music_*` routines produce no sound on ROSLIN. See [other run-time names](../library/08-other-runtime-names.md#sound-and-music). A program makes sound through the game pane instead, which has two emulated sound chips, a player for tunes in ABC notation and a set of sound effects. Run the program in `!GamePane` or `!GraphTask`.

| SWI | Number | Use |
|---|---|---|
| `GamePane_Tune` | &C0292 | R0 a tune in ABC notation. Returns R0, the tune's number. |
| `GamePane_Music` | &C0293 | R0 a tune's number, R1 bit 0 set to repeat it. A negative R0 stops the music; -2 mutes the chips (R1 1) or unmutes them (R1 0). |
| `GamePane_Effect` | &C0294 | R0 an effect's number, R1 a parameter |

ABC notation writes a tune as text: a few header lines such as `X:1`, `T:title` and `K:C` for the key, then the notes as letters.

```bcpl
LET START() BE $(
    LET p = gamepane_attach()
    LET r = VEC 9
    IF p = 0 RETURN
    r!0 := "X:1*NT:Scale*NK:C*NCDEF GABc|*N"
    SYS(#XC0292, r)                       // GamePane_Tune: R0 is now the tune
    r!1 := 0                              // play it once
    SYS(#XC0293, r)                       // GamePane_Music
    FOR i = 1 TO 180 DO $(                // three seconds of frames
        gamepane_begin(p); gamepane_clear(p, i REM 16)
        gamepane_present(p); gamepane_wait(p)
    $)
$)
```

The game pane has room for 64 tunes. A tune that is not valid ABC returns error &C028A, and a tune or effect number that does not exist returns &C028B or &C028C.

## See also

- [The game pane](05-gamepane.md)
- [The riscos module](02-the-riscos-module.md)
- [Running programs](../guide/04-running-programs.md#run-targets)

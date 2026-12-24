# GraphTask and the game pane

Two places on ROSLIN give a program its own screen without it being a desktop application. `!GraphTask` gives it a screen that it draws on with VDU codes, as a BBC BASIC program draws. `!GamePane` gives it a canvas of indexed colours, sprites, tiles and two sound chips, for a game. This chapter describes how a C or C++ program draws in each. Programming for ROSLIN, the first book on this shelf, describes both places in full, with the VDU codes and the game pane's calls in every language.

## GraphTask

A GraphTask program is a command-line program whose standard output is a stream of VDU codes. `!GraphTask` runs it, reads its output, and draws it in a window as RISC OS's VDU drivers draw: modes, text, colours, lines, rectangles, circles. The keys typed in the window are the program's standard input. In a task window the same program would only print its codes.

In `!Code`, press F7 until Run shows GraphTask, then Ctrl-F5. A project made from the `c-graphtask` or `cpp-graphtask` template is set to run there already. From the desktop, drop the program on `!GraphTask`'s icon. Build for GraphTask (Shift-F6) creates an application whose `!Run` does this.

### VDU codes from C

A VDU code is one byte, followed by the bytes of its parameters. A 16-bit number is sent low byte first. `putchar` sends each byte:

| Code | Bytes after it | Does | BBC BASIC |
|---|---|---|---|
| 12 | | Clears the text area | `CLS` |
| 16 | | Clears the graphics area | `CLG` |
| 17 | colour | Sets the text colour (add 128 for the background) | `COLOUR` |
| 18 | action, colour | Sets the graphics colour | `GCOL` |
| 19 | logical, physical, red, green, blue | Sets a colour of the palette | `COLOUR l, r, g, b` |
| 22 | mode | Changes the screen mode | `MODE` |
| 25 | plot code, x (2 bytes), y (2 bytes) | Plots | `PLOT` |
| 31 | x, y | Moves the text cursor | `PRINT TAB(x, y)` |

Graphics coordinates are OS units from the bottom left, with y counting up. The common plot codes are 4 (move), 5 (draw a line), 101 (fill a rectangle to the point from the last) and 157 (fill a circle centred on the last point, through this one).

```c
/* Picture: a red rectangle and a green circle, for !GraphTask. */
#include <stdio.h>

static void word(int v) { putchar(v & 255), putchar((v >> 8) & 255); }
static void plot(int k, int x, int y) { putchar(25), putchar(k), word(x), word(y); }
static void gcol(int c) { putchar(18), putchar(0), putchar(c); }

int main(void)
{
    putchar(22), putchar(12);                   /* MODE 12: 640 x 480, sixteen colours */
    gcol(1);                                    /* red */
    plot(4, 100, 100), plot(101, 500, 400);     /* a filled rectangle */
    gcol(2);                                    /* green */
    plot(4, 800, 300), plot(157, 950, 300);     /* a filled circle */
    putchar(31), putchar(2), putchar(2);        /* TAB(2, 2) */
    printf("A picture from C");
    fflush(stdout);
    getchar();                                  /* wait for a key in the window */
    return 0;
}
```

Call `fflush(stdout)` after drawing, because `stdout` is buffered when it is not a terminal, and the contents of the buffer are not drawn until they are sent. A program reads a key with `getchar()` or `read(0, ...)`.

The SDK's example `vdu.c` and the `c-graphtask` template draw this way. Programming for ROSLIN's GraphTask part lists every VDU code, mode and plot code.

## The game pane

`!GamePane` runs a program in a window containing a canvas, which is 640 by 360 pixels in the game pane's own form, with each pixel a colour number. A program draws a frame at a time, and reads keys, the pointer and the keys held down. In `!Code`, press F7 until Run shows GamePane, then Ctrl-F5, or drop the program on `!GamePane`'s icon. A C or C++ program draws on the canvas in one of two ways.

### riscos_gamepane.h

`riscos_gamepane.h`'s calls are the game pane's SWIs as C functions, in ROSLIN's library, so a program that includes it is linked with `libroslin.a`:

| Call | Does |
|---|---|
| `int gamepane_attach(void)` | Attaches to the pane the program runs in: `GAMEPANE_CANVAS` in `!GamePane`, `GAMEPANE_GRAPHTASK` in `!GraphTask`, `GAMEPANE_NONE` elsewhere |
| `void gamepane_begin(void)`, `gamepane_present(void)` | Begin a frame; show it |
| `void gamepane_wait(void)` | Wait for the next sixtieth of a second |
| `void gamepane_clear(int colour)` | Fill the canvas with a colour |
| `void gamepane_plot(int x, int y, int colour)` | Plots a pixel |
| `void gamepane_rect(int x, int y, int w, int h, int colour)` | Draws a filled rectangle |
| `void gamepane_line(int x0, int y0, int x1, int y1, int colour)` | Draws a line |
| `void gamepane_colour(int i, uint32_t bbggrr, int line)` | Sets colour number `i` to `&BBGGRR`; `line` -1 for the whole pane |
| `int gamepane_text(int x, int y, const char *s, uint32_t bbggrr, int scale)` | Draws text, with its top left at (x, y), scale 1 to 8 |
| `void gamepane_input(int inkey, struct gamepane_input *in)` | The pointer, its buttons, whether a key is held, and with `inkey` 1 the next key typed |
| `int gamepane_define_sprite(...)`, `gamepane_sprite(...)` | Sprites, in `!GamePane` only |
| `int gamepane_define_tile(...)`, `gamepane_map`, `gamepane_cells`, `gamepane_scroll`, `gamepane_layer` | Tiled layers, in `!GamePane` only |
| `int gamepane_tune(const char *abc)`, `gamepane_music`, `gamepane_effect` | Music in ABC notation, and five sound effects |

The canvas's coordinates are pixels from its top left, with y counting down. The colours are initially RISC OS's 256, with 0 black and 255 white. The `c-gamepane` template is a complete program that uses these calls, with a box that moves and a ball that the arrow keys steer. In `!GraphTask` the same calls draw with VDU codes, so a program that uses them runs in either place.

The arrow keys arrive as RISC OS's codes: &18C left, &18D right, &18E down, &18F up.

### gpcanvas.h

A program can also draw the canvas's pixels itself. `!GamePane` runs it with the environment variable `ROSLIN_GAMEPANE` naming the canvas, a file of shared memory laid out as `struct gp_canvas` in `gpcanvas.h`. The program maps it with `mmap`, sets its size (up to 640 by 480), fills its palette (`0x00RRGGBB`) and its pixels (`px`, one colour number each, top row first), and adds one to `seq` when a frame is done. Keys typed arrive in a ring (`keys`, `key_w`, `key_r`), and the keys held are in `keys_held`. Such a program needs none of ROSLIN's libraries. The `cpp-gamepane` template wraps the canvas in a C++ class, and the C++ sample `Meteors` is a complete game that uses it.

## Game controllers

`riscos_gamepad.h` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

`gamepad_read(GAMEPAD_ANY, &g)` fills a `struct gamepad` once a frame. `g.held` and `g.pressed` are bits such as `GAMEPAD_SOUTH`, `g.lx` and `g.ly` are the left stick from -32767 to 32767, and `g.lt` is a trigger from 0. `gamepad_event(&slot)` tells what has come or gone since the program last asked. `gamepad_count()`, `gamepad_info()`, `gamepad_rumble()`, `gamepad_button_name()` and `gamepad_release()` are the others, each described in the header.

## See also

- [Getting started](../guide/01-getting-started.md#the-examples-samples-and-templates)
- [!Code](../guide/05-code-ide.md#where-run-runs)

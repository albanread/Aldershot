# A Wimp task on SWIs

A desktop program can be written exactly as a C program for RISC OS is written, with the Window Manager's SWIs, called through `_swix`, on blocks laid out as RISC OS's manuals describe. libriscos's SWI layer answers them. This is the way to bring a program from RISC OS, and the way to write a program that RISC OS's own manuals describe call for call. This chapter describes such a task, with a complete program. [Calling SWIs](02-calling-swis.md) describes `_swix` and the masks.

The C samples `Reversi` and `Meteors` are larger programs written this way.

## The shape of a task

A task on the Wimp's SWIs does what every task does:

1. Wimp_Initialise: become a task.
2. Wimp_CreateWindow, Wimp_CreateIcon: make its windows and its icon bar icon.
3. Wimp_Poll, again and again, each time handling the event it returns.
4. Wimp_CloseDown, when it is told to quit or decides to.

## Blocks

The Wimp's SWIs take blocks of 32-bit words. Declare each as a structure of fixed-width integers, so that its layout is RISC OS's, and keep it in static data, because an address stored in a block must fit in 32 bits, which is true of static data but not of the stack (see [32-bit words in blocks](02-calling-swis.md#32-bit-words-in-blocks)).

This is Wimp_CreateWindow's block, with room for icons:

```c
#include <stdint.h>

struct window_def {
    int32_t vis[4];                     /* the visible area: x0, y0, x1, y1 */
    int32_t scroll[2];                  /* the scroll offsets */
    int32_t behind;                     /* -1: in front */
    uint32_t flags;
    uint8_t title_fg, title_bg, work_fg, work_bg, scroll_outer, scroll_inner, title_focus, extra;
    int32_t extent[4];                  /* the work area */
    uint32_t title_flags, work_flags;
    int32_t sprite_area;                /* 1: the Wimp's sprites */
    int16_t min_w, min_h;
    int32_t title_data[3];              /* the title: 12 characters, or an indirected text's address, validation and length */
    int32_t nicons;
    struct { int32_t box[4]; uint32_t flags; int32_t data[3]; } icons[8];
};
```

This is a menu block:

```c
#include <stdint.h>

struct menu_item { uint32_t flags; int32_t sub; uint32_t icon_flags; char text[12]; };
struct menu {
    char title[12];
    uint8_t title_fg, title_bg, work_fg, work_bg;
    int32_t width, height, gap;
    struct menu_item items[8];
};
```

A text of 12 characters or fewer is held in the block itself, so a short title or menu item needs no address at all. A longer one is *indirected*, which means that the block holds its address, and this must be the address of static data.

## The poll block

Wimp_Poll fills a block of 256 bytes. Declare it as 64 words and read them by index:

```c
#include <stdint.h>

static int32_t poll[64];
```

| Reason | Event | Words |
|---|---|---|
| 1 | Redraw_Window_Request | `poll[0]` the window |
| 2 | Open_Window_Request | the window's handle, visible area, scroll offsets and behind: pass the block to Wimp_OpenWindow |
| 3 | Close_Window_Request | `poll[0]` the window: pass the block to Wimp_CloseWindow |
| 6 | Mouse_Click | `poll[0]`, `poll[1]` the pointer (screen OS units), `poll[2]` the buttons (4 Select, 2 Menu, 1 Adjust), `poll[3]` the window (-2 the icon bar), `poll[4]` the icon |
| 8 | Key_Pressed | `poll[6]` the key's code |
| 9 | Menu_Selection | `poll[0]` the item chosen at the first level, `poll[1]` at the second, -1 after the last |
| 17, 18 | User_Message, User_Message_Recorded | `poll[4]` the message's action: 0 is Message_Quit |

## Redrawing

A redraw uses RISC OS's loop: Wimp_RedrawWindow, then draw, then Wimp_GetRectangle, until there are no more rectangles. On each pass, the block contains the rectangle to draw and the window's position, from which the work area's origin on the screen is `poll[1] - poll[5]` across and `poll[4] - poll[6]` up. The program draws with the graphics SWIs: ColourTrans_SetGCOL for a colour, given as `&BBGGRR00`, and OS_Plot to move and to plot.

| OS_Plot code | Does |
|---|---|
| 4 | Move to the point |
| 5 | Draw a line to the point |
| 101 | Fill a rectangle to the point, from the last |
| 157 | Fill a circle whose centre is the last point, through this one |

## A complete program

`Spots` adds an icon to the icon bar and opens a window. Select in the window adds a spot, and Menu opens a menu with Clear and Quit.

```c
/* Spots: a task on the Wimp's own SWIs, as a RISC OS program is written.
 * Select adds a spot; Menu gives Clear and Quit. Every block is static:
 * an address in a block must fit in 32 bits. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "kernel.h"
#include "swis.h"

enum { W = 1200, H = 800, MAX = 100 };
enum { R_REDRAW = 1, R_OPEN = 2, R_CLOSE = 3, R_CLICK = 6, R_MENU = 9, R_MESSAGE = 17, R_RECORDED = 18 };

struct window_def {
    int32_t vis[4], scroll[2], behind;
    uint32_t flags;
    uint8_t title_fg, title_bg, work_fg, work_bg, scroll_outer, scroll_inner, title_focus, extra;
    int32_t extent[4];
    uint32_t title_flags, work_flags;
    int32_t sprite_area;
    int16_t min_w, min_h;
    char title[12];
    int32_t nicons;
};
struct menu_item { uint32_t flags; int32_t sub; uint32_t icon_flags; char text[12]; };
struct menu {
    char title[12];
    uint8_t title_fg, title_bg, work_fg, work_bg;
    int32_t width, height, gap;
    struct menu_item items[2];
};

static int32_t task, win, poll[64];
static struct window_def wdef = {
    {200, 200, 200 + W, 200 + H}, {0, 0}, -1,
    0x87000002u,                        /* new format; back, close and title; moveable */
    7, 2, 7, 0, 3, 1, 12, 0,            /* the colours: a white work area */
    {0, -H, W, 0},
    0x00000019u,                        /* the title: text, centred */
    3u << 12,                           /* clicks are reported */
    1, 0, 0, "Spots", 0};
static struct menu menu = {
    "Spots", 7, 2, 7, 0, 200, 44, 0,
    {{0, -1, 0x07000021u, "Clear"}, {0x80, -1, 0x07000021u, "Quit"}}};     /* 0x80: the last item */
static struct { int32_t window, box[4]; uint32_t flags; char name[12]; } bar = {
    -1, {0, 0, 68, 68}, 0x0000301Au, "application"};
static int nspots, spot_x[MAX], spot_y[MAX];

static void colour(uint32_t bbggrr00) { _swix(ColourTrans_SetGCOL, _IN(0) | _INR(3, 4), bbggrr00, 0, 0); }
static void plot(int code, int x, int y) { _swix(OS_Plot, _INR(0, 2), code, x, y); }

static void draw(int ox, int oy)        /* the work area, its origin at (ox, oy) */
{
    for (int i = 0; i < nspots; i++) {
        colour(i % 2 ? 0xCC660000u : 0x0000DD00u);
        plot(4, ox + spot_x[i], oy + spot_y[i]);
        plot(157, ox + spot_x[i] + 30, oy + spot_y[i]);
    }
}

static void redraw(void)
{
    int more = 0;
    _swix(Wimp_RedrawWindow, _IN(1) | _OUT(0), poll, &more);
    while (more) {
        draw(poll[1] - poll[5], poll[4] - poll[6]);
        _swix(Wimp_GetRectangle, _IN(1) | _OUT(0), poll, &more);
    }
}

static void click(void)
{
    int x = poll[0], y = poll[1], buttons = poll[2], w = poll[3];
    if (buttons == 2) {                                 /* Menu */
        _swix(Wimp_CreateMenu, _INR(1, 3), &menu, x - 64, w == -2 ? 96 + 2 * 44 : y);
        return;
    }
    static int32_t state[9];
    state[0] = win;
    _swix(Wimp_GetWindowState, _IN(1), state);
    if (w == -2) {                                      /* the icon bar icon: the window to the front */
        state[7] = -1;
        _swix(Wimp_OpenWindow, _IN(1), state);
        return;
    }
    if (w != win || nspots == MAX) return;
    spot_x[nspots] = x - (state[1] - state[5]);         /* screen to work area */
    spot_y[nspots] = y - (state[4] - state[6]);
    nspots++;
    _swix(Wimp_ForceRedraw, _INR(0, 4), win, 0, -H, W, 0);
}

int main(void)
{
    static const int32_t messages[] = {0};              /* only Message_Quit */
    _kernel_oserror *e = _swix(Wimp_Initialise, _INR(0, 3) | _OUT(1), 310, 0x4B534154, "Spots", messages, &task);
    if (e) { fprintf(stderr, "Spots: %s\n", e->errmess); return 1; }
    e = _swix(Wimp_CreateWindow, _IN(1) | _OUT(0), &wdef, &win);
    if (e) { fprintf(stderr, "Spots: %s\n", e->errmess); return 1; }
    _swix(Wimp_CreateIcon, _IN(1), &bar);
    static int32_t state[9];
    state[0] = win;
    _swix(Wimp_GetWindowState, _IN(1), state);
    state[7] = -1;
    _swix(Wimp_OpenWindow, _IN(1), state);

    for (int quit = 0; !quit;) {
        int reason = 0;
        _swix(Wimp_Poll, _INR(0, 1) | _OUT(0), 1, poll, &reason);   /* (mask bit 0: no null events) */
        switch (reason) {
        case R_REDRAW: redraw(); break;
        case R_OPEN: _swix(Wimp_OpenWindow, _IN(1), poll); break;
        case R_CLOSE: quit = 1; break;
        case R_CLICK: click(); break;
        case R_MENU:
            if (poll[0] == 0) nspots = 0, _swix(Wimp_ForceRedraw, _INR(0, 4), win, 0, -H, W, 0);
            if (poll[0] == 1) quit = 1;
            break;
        case R_MESSAGE: case R_RECORDED:
            if (poll[4] == 0) quit = 1;                 /* Message_Quit */
            break;
        }
    }
    _swix(Wimp_CloseDown, _INR(0, 1), task, 0x4B534154);
    return 0;
}
```

Notes on the program:

- Wimp_Initialise's R0 is the last version of RISC OS the program knows (310 for RISC OS 3.10 and later), R1 the word `TASK` (&4B534154), R2 the task's name, and R3 the list of messages it wants, ended by 0. An empty list asks for Message_Quit alone.
- The window block here has no icons, so it ends at `nicons`. The title, `Spots`, is held in the block's twelve bytes.
- The work area's colour `work_bg` 0 is white, so the Wimp clears it before each redraw. A program that paints every pixel itself uses 255.
- An icon bar icon is a block too: window -1 (the right of the bar), its box, its flags (a sprite, centred, clicks reported) and the sprite's name. `application` is the Wimp's sprite for an application without its own.

## Other things a task does

The rest of a RISC OS desktop program's calls are answered in the same way: the caret (Wimp_SetCaretPosition, Key_Pressed), drags (Wimp_DragBox, User_Drag_Box), the data transfer protocol (Message_DataSave, DataSaveAck, DataLoad, DataLoadAck, with the file names as Linux paths underneath), Wimp_ReportError, Wimp_StartTask, the Hourglass, the Font Manager, ColourTrans, OS_SpriteOp, Draw and DrawFile. Wimp_OpenTemplate, Wimp_LoadTemplate and Wimp_CloseTemplate load windows from a Templates file made on RISC OS. The buffer for their indirected data, like every block, must be static.

`Wimp_Poll` with null events is paced. A task that does nothing in its null events but poll again receives its next one after 5 milliseconds, so that a program written for RISC OS's co-operative desktop does not use a whole processor. `Wimp_PollIdle` with a time is not delayed.

When a SWI is not answered, the program's [SWI log](../guide/06-debugging.md#the-log-of-missing-swis) records which, and the SWIs manual in `!Manuals` lists each SWI ROSLIN has.

## Mixing the ways

The SWIs, `riscos_wimp.h` and Declaritive are one library underneath, so a task on SWIs may also call `riscos_os.h`'s calls and `riscos_wimp.h`'s calls that are not about its windows: `os_read_var()`, `wimp_report_error()`, `ro_host_path()`. However, each window belongs to one way of working, and a task polls in one place only, either its own Wimp_Poll loop, as here, or Declaritive's `dk_run()`.

## See also

- [Calling SWIs](02-calling-swis.md)
- [The Wimp from C](05-the-wimp-from-c.md)
- [Declaritive](07-declaritive.md)

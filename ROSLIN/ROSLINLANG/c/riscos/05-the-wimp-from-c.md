# The Wimp from C

`riscos_wimp.h` is ROSLIN's own interface to the Window Manager for C and C++. It has a function for each of the Wimp's calls, with the Wimp's names in lower case (`wimp_initialise()`, `wimp_create_window()`, `wimp_poll()`), and these take C structures rather than blocks of words. ROSLIN's own desktop programs use it. This chapter describes the calls, the events, redraw and painting, menus, the icon bar and messages, with a complete program.

```c
#include "riscos_wimp.h"
```

The header includes `wimpd_proto.h`, which defines the structures of the Wimp's protocol. Both are in the SDK's `roslin/include`. A program that includes them is linked with `libroslin.a`.

Every call returns 0, or an error number, one of the `WE_` codes: `WE_NO_TASK` (2) when the program is not a task, `WE_BAD_HANDLE` (3) for a handle that is not a window, `WE_BAD_PATH` (6) for a name that does not exist, and the rest in `wimpd_proto.h`. `wimp_error_message(code)` returns a code's text.

## What differs from RISC OS

The calls keep the Wimp's meanings, with three differences that make a program simpler:

- **Icons belong to the task.** `wimp_create_icon()` keeps a window's icons in the program, and the program's redraw draws them. `wimpd` never sees them.
- **A redraw is one event with all its rectangles.** The program calls `wimp_redraw()` with the event and a painting function. `wimp_redraw()` clears the work area, calls the painting function once, draws the icons and returns the picture. There is no `Wimp_GetRectangle` loop.
- **Reading state is cheap.** `wimp_get_window_state()`, `wimp_get_pointer_info()` and `wimp_get_caret_position()` read a copy of `wimpd`'s state in shared memory, without a round trip.

## A task's life

| Call | Does |
|---|---|
| `int wimp_initialise(const char *name, int32_t *task)` | Makes the program a task called `name`; `*task` receives its handle |
| `int wimp_poll(uint32_t mask, wimp_event *event)` | Waits for the next event. A bit set in `mask` suppresses that reason's events. Bit 0 is the null event |
| `int wimp_poll_idle(uint32_t mask, wimp_event *event, int32_t idle_ms)` | As `wimp_poll`, but with no null event sooner than `idle_ms` milliseconds |
| `int wimp_close_down(void)` | Ends the task |
| `int wimp_is_task(void)` | 1 if the program is a task now |
| `const char *wimp_task_name(void)` | The name given to `wimp_initialise` |

### Events

```c
typedef struct {
    struct wd_event e;                  /* e.reason, and e.u: the reason's details */
    const wimp_box *rects;              /* a redraw's rectangles */
} wimp_event;
```

`e.reason` is the reason code, as RISC OS numbers them, and `e.u` holds the details in a union:

| Reason | Constant | Details in `e.u` |
|---|---|---|
| 0 | `WR_NULL` | |
| 1 | `WR_REDRAW` | `redraw`: the window's handle; pass the event to `wimp_redraw()` |
| 2 | `WR_OPEN` | `open`: the window's handle, visible area, scroll offsets and the window it is behind; pass it to `wimp_open_window()` |
| 3 | `WR_CLOSE` | `close.handle` |
| 4, 5 | `WR_POINTER_LEAVING`, `WR_POINTER_ENTERING` | `pointer.handle` |
| 6 | `WR_MOUSE_CLICK` | `mouse`: `x`, `y` (screen OS units), `buttons` (4 Select, 2 Menu, 1 Adjust), `handle`, `icon` |
| 7 | `WR_USER_DRAG` | `drag`: where the drag box ended |
| 8 | `WR_KEY` | `key`: the caret's window, icon and place, and `code`, the key |
| 9 | `WR_MENU` | `menu.sel`: the item chosen at each level, -1 after the last |
| 10 | `WR_SCROLL` | `scroll`: the window, and the directions `dx`, `dy` |
| 11, 12 | `WR_LOSE_CARET`, `WR_GAIN_CARET` | `caret` |
| 13 | `WR_POLLWORD` | |
| 17, 18, 19 | `WR_MESSAGE`, `WR_MESSAGE_RECORDED`, `WR_MESSAGE_ACK` | `message`: `size`, `sender`, `my_ref`, `your_ref`, `action`, `data` |

A key's code is the RISC OS code, which is a character's code, or &180 and above for the function keys (F1 is &181, the arrows &18C to &18F). A key the program does not use is passed on with `wimp_process_key(code)`, so that the Wimp's hot keys, including F12, still work.

## Windows

```c
typedef struct wd_window wimp_window;   /* Wimp_CreateWindow's block, without the icons */

struct wd_window {
    struct wd_box vis;                  /* the visible area: x0, y0, x1, y1, screen OS units */
    int32_t scx, scy;                   /* the scroll offsets */
    int32_t behind;                     /* -1 at the front */
    uint32_t flags;                     /* the Wimp's window flags */
    uint8_t colours[8];                 /* title fg, title bg, work fg, work bg, scroll outer, inner, title with the caret, extra */
    struct wd_box extent;               /* the work area: x0, y0, x1, y1 */
    uint32_t title_flags, work_flags;   /* the title's icon flags; the work area's button type */
    int32_t min_w, min_h;
    char title[256];
};
```

The window flags are the Wimp's own. The common ones are:

| Bit | Meaning |
|---|---|
| 1 | The window can be moved |
| 24 | A back icon |
| 25 | A close icon |
| 26 | A title bar |
| 27 | A toggle size icon |
| 28 | A vertical scroll bar |
| 29 | An adjust size icon |
| 30 | A horizontal scroll bar |
| 31 | The new format of flags (always set) |

A work area's button type is in bits 12 to 15 of `work_flags`, and 3 reports every click (`3u << 12`). A work area background colour of 255 leaves the area to the program.

| Call | Does |
|---|---|
| `int wimp_create_window(const wimp_window *def, int32_t *handle)` | Creates a window, closed |
| `int wimp_open_window(const wimp_open *open)` | Opens it, or moves it, sizes it, scrolls it, brings it to the front |
| `int wimp_close_window(int32_t handle)` | Closes it |
| `int wimp_delete_window(int32_t handle)` | Deletes it |
| `int wimp_get_window_state(int32_t handle, wimp_state *state)` | Where it is: `vis`, `scx`, `scy`, `behind`, `flags`, `open` |
| `int wimp_set_title(int32_t handle, const char *title)` | Changes its title |
| `int wimp_set_extent(int32_t handle, wimp_box extent)` | Changes its work area's size |
| `int wimp_force_redraw(int32_t handle, wimp_box work)` | Asks for part of its work area to be redrawn; handle -1 for the screen |

```c
typedef struct wd_open wimp_open;       /* { handle, vis, scx, scy, behind } */
```

### Work area coordinates

A window's work area has its origin at its top left, with y counting upwards, so the work area is below y = 0 and its extent's `y0` is negative. The screen position of the work area's origin is `vis.x0 - scx` across and `vis.y1 - scy` up. A click at screen (x, y) is at work area `(x - (vis.x0 - scx), y - (vis.y1 - scy))`. Coordinates are OS units, two to a desktop pixel.

## Redraw and painting

```c
typedef void (*wimp_paint_fn)(void *ctx, int32_t ox, int32_t oy);
int wimp_redraw(const wimp_event *ev, wimp_paint_fn paint, void *ctx);
```

On `WR_REDRAW`, call `wimp_redraw()` with the event. It clears the work area to its background, calls `paint` with the screen position of the work area's origin, `(ox, oy)`, draws the window's icons, and passes the picture to `wimpd`. Inside `paint`, the painting calls draw at work area `(x, y)` when given `(ox + x, oy + y)`:

| Call | Draws |
|---|---|
| `wimp_paint_rect(x0, y0, x1, y1, colour)` | A filled rectangle, `x1` and `y1` excluded |
| `wimp_paint_line(x0, y0, x1, y1, colour)` | A line |
| `wimp_paint_triangle(x0, y0, x1, y1, x2, y2, colour)` | A filled triangle |
| `wimp_paint_circle(cx, cy, r, colour, filled)` | A circle, filled or outlined |
| `wimp_paint_text(x, y, text, font, colour)` | Text, its baseline's left end at `(x, y)`; font 0 is the desktop font |
| `wimp_paint_text_utf8(x, y, text, font, colour)` | The same for UTF-8 text |
| `wimp_paint_sprite(name, x, y)` | A sprite from the desktop's pool, its bottom left at `(x, y)` |
| `wimp_paint_pixels(x, y, w, h, argb, stride)` | The program's own pixels, `0xAARRGGBB`, top row first |

Colours are `&BBGGRR00`: red is `0x0000FF00`, green `0x00FF0000`, blue `0xFF000000`. `wimp_text_width(text)` measures text in the desktop font, and `wimp_font_find(name, size16, &handle)` finds another font, with its size given in sixteenths of a point.

To change what a window shows, change the program's data and call `wimp_force_redraw()` for the area. The redraw arrives at the next poll. Never draw outside `paint`.

## Menus

```c
typedef struct {
    uint32_t flags;                     /* 1 ticked, 2 a dotted line after, 4 writable, 8 warn before a submenu */
    const wimp_menu *sub;               /* a submenu, or NULL */
    int32_t sub_window;                 /* or a window as the submenu (a dialogue box); 0 if none */
    uint32_t icon_flags;                /* the Wimp's icon flags: bit 22 shades the item */
    char text[64];
    char *buffer;                       /* a writable item's text, or NULL */
    int32_t buffer_size;
    const char *validation;
} wimp_menu_item;

struct wimp_menu {
    char title[16];
    int32_t width, height, gap;         /* the Style Guide's: 0, 44, 0 */
    int32_t nitems;
    const wimp_menu_item *items;
};
```

`wimp_create_menu(menu, x, y)` opens a menu with its top left at `(x, y)`, and `WIMP_CLOSE_MENU` closes it. A choice arrives as `WR_MENU`, with the item chosen at each level in `e.u.menu.sel`. After a choice made with Adjust, `wimp_menu_chosen_with_adjust()` returns 1, and the program opens the same menu again to keep it open. An icon bar menu is opened at `y = 96 + wimp_menu_height(menu)`, so that it sits just above the bar.

## The icon bar

| Call | Does |
|---|---|
| `int wimp_iconbar_create(int32_t side, const char *sprite, const char *text, int32_t *icon)` | Adds an icon to the icon bar. Side -1 is the right, where applications go, and -2 is the left |
| `int wimp_iconbar_set(int32_t icon, const char *sprite, const char *text)` | Changes its sprite or text |
| `int wimp_iconbar_delete(int32_t icon)` | Removes it |

A click on it arrives as `WR_MOUSE_CLICK` with `handle` -2 and `icon` the icon's handle.

## Messages

`WR_MESSAGE` and `WR_MESSAGE_RECORDED` deliver a message from another task. `e.u.message.action` identifies the message. For example, 0 is Message_Quit, which a task must always obey. A file name in Message_DataSaveAck, DataLoad, DataLoadAck, DataOpen or PrintTypeOdd reaches the program as a Linux path, whatever the sender supplied.

| Call | Does |
|---|---|
| `int wimp_send_message(int32_t reason, wimp_message *msg, int32_t dest, int32_t dest_is_window)` | Sends a message (17, 18 or 19) to a task, or to a window's owner; dest 0 broadcasts |
| `int wimp_send_message_to_window(int32_t reason, wimp_message *msg, int32_t window, int32_t icon)` | Sends to the owner of a window or, with window -2, of an icon bar icon |

To answer a message, copy it, set `your_ref` to its `my_ref`, and send it back to its `sender`.

## Errors to the user

```c
int wimp_report_error(const char *message, const char *title, uint32_t flags);
```

This call shows an error box. Bit 0 of the flags adds OK, and bit 1 adds Cancel. It returns 1 for OK and 2 for Cancel. `wimp_report_error_ex()` shows RISC OS 3.5's new style, with a category (error, information, warning, program error, question) and the program's own buttons.

## A complete program

`Circles` adds an icon to the icon bar and opens a window. Select in the window adds a circle where it is clicked, Menu opens a menu with Clear and Quit, and closing the window ends the program.

```c
/* Circles: a task on riscos_wimp.h. Select adds a circle where it is
 * clicked; Menu gives Clear and Quit. */
#include <stdio.h>
#include <string.h>

#include "riscos_wimp.h"

enum { MAX = 64, W = 1200, H = 800 };

static int32_t win, bar;
static int ncircles;
static struct { int32_t x, y, r; uint32_t colour; } circles[MAX];

static const wimp_menu_item items[] = {
    {0, NULL, 0, 0x07000021u, "Clear", NULL, 0, NULL},
    {0, NULL, 0, 0x07000021u, "Quit", NULL, 0, NULL},
};
static const wimp_menu menu = {"Circles", 0, 44, 0, 2, items};

/* the work area, drawn with its origin at (ox, oy) on the screen */
static void paint(void *ctx, int32_t ox, int32_t oy)
{
    (void)ctx;
    for (int i = 0; i < ncircles; i++)
        wimp_paint_circle(ox + circles[i].x, oy + circles[i].y, circles[i].r, circles[i].colour, 1);
    wimp_paint_text(ox + 16, oy - 40, ncircles ? "Menu for Clear and Quit" : "Click to add a circle", 0, 0x00000000u);
}

static void redraw_all(void)
{
    wimp_box all = {0, -H, W, 0};
    wimp_force_redraw(win, all);
}

static void click(const wimp_event *ev)
{
    int32_t x = ev->e.u.mouse.x, y = ev->e.u.mouse.y;
    if (ev->e.u.mouse.buttons == 2) {           /* Menu, on the window or the icon */
        wimp_create_menu(&menu, x - 64, ev->e.u.mouse.handle == -2 ? 96 + wimp_menu_height(&menu) : y);
        return;
    }
    if (ev->e.u.mouse.handle == -2) {           /* the icon bar icon: the window to the front */
        wimp_state st;
        wimp_get_window_state(win, &st);
        wimp_open o = {win, st.vis, st.scx, st.scy, -1};
        wimp_open_window(&o);
        return;
    }
    if (ev->e.u.mouse.handle != win || ncircles == MAX) return;
    wimp_state st;
    wimp_get_window_state(win, &st);
    static const uint32_t colours[] = {0x0000DD00u, 0x00BB0000u, 0xCC660000u, 0x00AADD00u};
    circles[ncircles].x = x - (st.vis.x0 - st.scx);
    circles[ncircles].y = y - (st.vis.y1 - st.scy);
    circles[ncircles].r = 40 + (ncircles * 23) % 60;
    circles[ncircles].colour = colours[ncircles % 4];
    ncircles++;
    redraw_all();
}

int main(void)
{
    int32_t task;
    if (wimp_initialise("Circles", &task)) {
        fprintf(stderr, "Circles: the desktop is not running\n");
        return 1;
    }
    wimp_window d;
    memset(&d, 0, sizeof d);
    d.vis = (wimp_box){200, 200, 200 + W, 200 + H};
    d.behind = -1;
    d.flags = (1u << 1) | (1u << 24) | (1u << 25) | (1u << 26) | (1u << 31);
    static const uint8_t colours[8] = {7, 2, 7, 0, 3, 1, 12, 0};      /* a white work area */
    memcpy(d.colours, colours, sizeof colours);
    d.extent = (wimp_box){0, -H, W, 0};
    d.title_flags = 1u | (1u << 3) | (1u << 4);                       /* text, centred */
    d.work_flags = 3u << 12;                                           /* report clicks */
    strcpy(d.title, "Circles");
    if (wimp_create_window(&d, &win)) return 1;
    wimp_iconbar_create(-1, "application", NULL, &bar);
    wimp_open o = {win, d.vis, 0, 0, -1};
    wimp_open_window(&o);

    for (int quit = 0; !quit;) {
        wimp_event ev;
        if (wimp_poll(1u << WR_NULL, &ev)) break;
        switch (ev.e.reason) {
        case WR_REDRAW: wimp_redraw(&ev, paint, NULL); break;
        case WR_OPEN: wimp_open_window(&ev.e.u.open); break;
        case WR_CLOSE: quit = 1; break;
        case WR_MOUSE_CLICK: click(&ev); break;
        case WR_MENU:
            if (ev.e.u.menu.sel[0] == 0) ncircles = 0, redraw_all();
            if (ev.e.u.menu.sel[0] == 1) quit = 1;
            else if (wimp_menu_chosen_with_adjust()) wimp_create_menu(&menu, 0, 0);
            break;
        case WR_MESSAGE:
        case WR_MESSAGE_RECORDED:
            if (ev.e.u.message.action == 0) quit = 1;       /* Message_Quit */
            break;
        default: break;
        }
    }
    wimp_close_down();
    return 0;
}
```

The icon bar icon uses `application`, the Wimp's own sprite for an application that has none. An application supplies its own sprite's name, after its `!Run` has loaded `!Sprites`. Reopening the menu after Adjust with `(0, 0)` is enough, because `wimp_create_menu()` with the same blocks keeps the open tree unchanged.

## Other calls

`riscos_wimp.h` has many more calls: icons (`wimp_create_icon`, `wimp_set_icon_state`, `wimp_get_icon_state`, `wimp_set_icon_text`), the caret (`wimp_set_caret_position`, `wimp_get_caret_position`), dragging (`wimp_drag_box`, `dragasprite_start`), data transfer between tasks (`wimp_ram_fetch`, `wimp_ram_transmit`), nested windows (`wimp_open_window_nested`), the pointer's shape (`wimp_set_pointer_shape`), the screen's size and modes, the Hourglass (`wimp_hourglass`), loading sprites into the pool (`wimp_icon_sprites`), poll words, paced null events, and filters on the poll. Each is described in a comment in the header.

For C++, `riscos_wimp.h` also declares `riscos::Mirror`, a consistent copy of `wimpd`'s state, and `riscos::paint_canvas()`, which gives a painting function Skia's canvas for drawing beyond the painting calls. Skia's own headers are not in the SDK, so the canvas is for programs that bring their own.

## See also

- [A Wimp task on SWIs](06-a-wimp-task-on-swis.md)
- [Declaritive](07-declaritive.md)
- [System variables and commands](04-system-variables-and-commands.md): `os_read_var` and `os_set_var` are in this header too

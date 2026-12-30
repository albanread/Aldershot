# The Wimp calls

## Introduction and Overview

This chapter describes every call of `libriscos/riscos_wimp.h`, the Wimp's interface for programs written for ROSLIN. The calls keep the Wimp's names and meanings, so `wimp_create_window()` is Wimp_CreateWindow, `wimp_poll()` is Wimp_Poll, and so on. Where a call differs from its SWI, the entry describes the difference.

The header includes `proto/wimpd_proto.h`, whose structures and constants the calls use: the event reasons (`WR_`), the error numbers (`WE_`), the message numbers (`MSG_`) and the blocks (`wd_`). The chapter *The Wimp protocol* describes those structures as they are sent to `wimpd`, and this chapter describes them as a program uses them.

Unless an entry says otherwise, a call returns 0 for success or an error number (`WE_...`). `wimp_error_message()` returns an error's text.

There are no calls for template files. A ROSLIN program lays out its windows with Declaritive (see the chapter *Declaritive*), whereas a program written for RISC OS keeps its templates and loads them with Wimp_OpenTemplate and Wimp_LoadTemplate (see the chapter *The Wimp SWIs and VDU*).

## Overview

A task's life is:

1. `wimp_initialise()`, which connects to `wimpd`, maps the mirror and the event ring, and loads the desktop's look.
2. Creating windows with `wimp_create_window()` and their icons with `wimp_create_icon()`, an icon bar icon with `wimp_iconbar_create()`, and opening windows with `wimp_open_window()`.
3. A loop round `wimp_poll()`, handling each event.
4. `wimp_close_down()`.

### What is different from the Wimp

- **Icons belong to the task.** `wimp_create_icon()` keeps an icon in the task, and `wimp_redraw()` draws it. `wimpd` never sees icons. A deleted icon's number is reused by the next icon created in that window, as in the Wimp.
- **A redraw is one event.** `WR_REDRAW` carries all its rectangles. Call `wimp_redraw()` with it. This clears the work area, calls your painter once, draws the icons and hands the surface back.
- **State is read from the mirror.** `wimp_get_window_state()`, `wimp_get_pointer_info()` and `wimp_get_caret_position()` read `wimpd`'s shared mirror, and wait for `wimpd` only if the task has just sent something that could change the answer.
- **Many calls do not wait.** Opening, closing, forcing a redraw, the extent, the title, the caret and messages are sent without waiting. libriscos checks the handles first, and an error found later in `wimpd` is reported as a late error (see `wimp_set_error_handler()`).
- **File names in messages are Linux paths.** `wimp_poll()` returns the name in DataSaveAck, DataLoad, DataLoadAck, DataOpen and PrintTypeOdd as a Linux path, whatever the sender supplied.
- **Memory transfer is by buffer number.** Message_RAMFetch names a buffer by a number that libriscos assigns, and `wimp_ram_fetch()` and `wimp_ram_transmit()` do the work.

### Threads

libriscos keeps its state without locks, and holds one task in a process. Every call in this chapter must be made from the thread that called `wimp_initialise()`, except where an entry says otherwise. The painting calls may be made only from inside a painter that `wimp_redraw()` is calling. Another thread wakes the Wimp thread through a poll word's descriptor (`wimp_poll_word()`).

## Technical details

### Event reasons

`wimp_poll()` fills a `wimp_event`. Its `e.reason` is one of these, and `e.u` holds the data:

| Reason | Value | Event | Data in `e.u` |
|---|---|---|---|
| `WR_NULL` | 0 | Null_Reason_Code | none |
| `WR_REDRAW` | 1 | Redraw_Window_Request | `redraw`: handle, visible area, scroll offsets, `nrects`; the rectangles are at `rects` |
| `WR_OPEN` | 2 | Open_Window_Request | `open`: a `wimp_open` block |
| `WR_CLOSE` | 3 | Close_Window_Request | `close`: handle and the buttons that clicked the close icon |
| `WR_POINTER_LEAVING` | 4 | Pointer_Leaving_Window | `pointer`: the handle |
| `WR_POINTER_ENTERING` | 5 | Pointer_Entering_Window | `pointer`: the handle |
| `WR_MOUSE_CLICK` | 6 | Mouse_Click | `mouse`: x, y, buttons, window, icon |
| `WR_USER_DRAG` | 7 | User_Drag_Box | `drag`: where the box ended, in screen coordinates |
| `WR_KEY` | 8 | Key_Pressed | `key`: the caret, the code, `chain`, and `hot` if offered as a hot key |
| `WR_MENU` | 9 | Menu_Selection | `menu`: `sel[10]` ended by -1, and `kept` |
| `WR_SCROLL` | 10 | Scroll_Request | `scroll`: the window's open block, and `dx`, `dy` |
| `WR_LOSE_CARET` | 11 | Lose_Caret | `caret`: the caret's block |
| `WR_GAIN_CARET` | 12 | Gain_Caret | `caret`: the caret's block |
| `WR_POLLWORD` | 13 | PollWord_NonZero | none |
| `WR_MESSAGE` | 17 | User_Message | `message`: a `wimp_message` |
| `WR_MESSAGE_RECORDED` | 18 | User_Message_Recorded | `message` |
| `WR_MESSAGE_ACK` | 19 | User_Message_Acknowledge | `message`: the message returned |

Bit n of a poll's mask stops reason n being given, as Wimp_Poll's mask does. The scroll sizes in `dx` and `dy` are 1 for a line, 2 for a page and 3 for an autoscroll. `kept` in a menu selection is specific to ROSLIN. It is set if the choice was made with ADJUST or MENU, which leaves the tree open.

```mermaid
flowchart TD
    A[Poll entered]
    C{Ring event}
    D{Redraw due}
    E{Poll word set}
    F{Null due}
    G[Wait]
    R[Event given]
    A --> C
    C -->|yes| R
    C -->|no| D
    D -->|yes| R
    D -->|no| E
    E -->|yes| R
    E -->|no| F
    F -->|yes| R
    F -->|no| G
```

*The order in which wimp_poll gives events*

### Button types

libriscos applies each icon's button type (bits 12 to 15 of its flags), or the work area's when no icon is hit, to the clicks `wimpd` reports. A work area of type 15 counts as type 10.

| Case | Rule |
|---|---|
| Auto-repeat | Given only for type 2, on an icon that is not shaded |
| Release | Given only for types 4 and 7 |
| MENU | Always given |
| Drag | Given for types 6, 7, 8, 10, 11, 12 and 14 |
| Types 0 and 15 | No click is given |
| Types 4, 5, 7, 8 and 11, on an unshaded icon | SELECT selects the icon and ADJUST toggles it |
| Types 5, 8 and 12 | Only the double click is given |
| Type 10 | The first click as the button times 256, the second click of a double as the button |

Pressing SELECT or ADJUST on a writable icon (type 14 or 15) places the caret in it at the nearest character, preceded by a Gain_Caret if the focus was elsewhere.

### Writable icons

Writable icons are edited by libriscos, in the task. Other keys are delivered to the task as `WR_KEY`, but these keys are handled by libriscos and generate no event:

| Key | Code | Effect |
|---|---|---|
| Backspace, Delete | &08, &7F | Delete a character |
| Left, Right | &18C, &18D | Move the caret |
| Home, Ctrl-Left | &1E, &1AC | Move to the start |
| Copy, Ctrl-Right | &18B, &1AD | Move to the end |
| Ctrl-U | &15 | Clear the text |
| A printable character | &20 to &FF | Insert it, while the text fits in 256 bytes |

The task also receives the key when the icon's validation string contains the `K` command with `N` (every key) or `D` (deletions). There is no selection and no clipboard inside an icon.

### Window and icon flags

The flags are the Wimp's. The names below are those of `gfx/look/look_skia.h` (namespace `rolook`), which C++ programs may use. A C program writes the numbers.

| Window flag | Bit | Meaning |
|---|---|---|
| `WF_MOVEABLE` | 1 | The window may be moved |
| `WF_AUTOREDRAW` | 4 | Auto-redraw (taken only by `wimp_set_auto_redraw()`) |
| `WF_PANE` | 5 | A pane |
| | 6 | May go off the screen |
| | 8, 9 | Scroll requests: auto-repeat, debounced |
| `WF_BACK` | 11 | A backdrop window |
| `WD_WF_HOTKEYS` | 12 | Wants hot keys |
| `WF_OPEN` | 16 | Status: open |
| `WF_TOGGLED` | 18 | Status: at full size |
| `WF_FOCUS` | 20 | Status: has the input focus, or a window nested in it has |
| `WF_BACKICON` | 24 | A back icon |
| `WF_CLOSE` | 25 | A close icon |
| `WF_TITLE` | 26 | A title bar |
| `WF_TOGGLE` | 27 | A toggle-size icon |
| `WF_VBAR` | 28 | A vertical scroll bar |
| `WF_SIZE` | 29 | An adjust-size icon |
| `WF_HBAR` | 30 | A horizontal scroll bar |
| `WF_NEW` | 31 | The furniture is specified by bits 24 to 30 |

| Icon flag | Bit | Meaning |
|---|---|---|
| `IF_TEXT` | 0 | Has text |
| `IF_SPRITE` | 1 | Has a sprite |
| `IF_BORDER` | 2 | Has a border |
| `IF_HCENTRE` | 3 | Centred horizontally |
| `IF_VCENTRE` | 4 | Centred vertically |
| `IF_FILLED` | 5 | Has a filled background |
| `IF_FONT` | 6 | Text in an outline font |
| `IF_INDIRECT` | 8 | Indirected |
| `IF_RJUST` | 9 | Right-justified |
| `IF_HALF` | 11 | Sprite at half size |
| | 12 to 15 | Button type |
| `IF_SELECTED` | 21 | Selected |
| `IF_SHADED` | 22 | Shaded |
| `IF_DELETED` | 23 | Deleted |

## The types

### `wimp_window`

**Definition**

```
typedef struct wd_window wimp_window;

struct wd_window {
    struct wd_box vis;
    int32_t scx, scy;
    int32_t behind;                     /* -1 top, -2 bottom, or a handle */
    uint32_t flags;                     /* the Wimp's window flags */
    uint8_t colours[8];
    struct wd_box extent;
    uint32_t title_flags, work_flags;
    int32_t min_w, min_h;
    char title[256];
};
```

**Fields**

| Field | Meaning |
|---|---|
| `vis` | The visible area, in screen OS units |
| `scx`, `scy` | The scroll offsets |
| `behind` | Where the window opens in the stack |
| `flags` | The window flags |
| `colours` | The title foreground and background, work area foreground and background, scroll bar outer and inner, title background with the focus, and the extra byte (bit 1: extended scroll requests) |
| `extent` | The work area's extent, in work area coordinates |
| `title_flags` | The title's icon flags |
| `work_flags` | The work area's flags; bits 12 to 15 are its button type |
| `min_w`, `min_h` | The minimum size |
| `title` | The title's text |

**Use**

The window block of Wimp_CreateWindow, without the sprite area and the icons. Icons are created afterwards with `wimp_create_icon()`.

### `wimp_box`

**Definition**

```
typedef struct wd_box wimp_box;
struct wd_box { int32_t x0, y0, x1, y1; };
```

**Use**

A rectangle in OS units. Whether it is in screen or work area coordinates depends on the call.

### `wimp_open`

**Definition**

```
typedef struct wd_open wimp_open;
struct wd_open { int32_t handle; struct wd_box vis; int32_t scx, scy, behind; };
```

**Use**

Wimp_OpenWindow's block, and the data of Open_Window_Request.

### `wimp_icon`

**Definition**

```
typedef struct {
    wimp_box box;                       /* work area coordinates */
    uint32_t flags;                     /* the Wimp's icon flags */
    char text[256];                     /* the text, or the sprite's name */
    char validation[128];
} wimp_icon;
```

**Use**

An icon. The text is held in the block, and `wimp_icon_buffer()` makes it the task's own buffer instead, like an indirected icon's.

### `wimp_event`

**Definition**

```
typedef struct {
    struct wd_event e;
    const wimp_box *rects;
} wimp_event;
```

**Fields**

`e.reason` is the event reason and `e.u` its data (see *Event reasons*). For a redraw, `rects` points at `e.u.redraw.nrects` boxes in screen OS units, valid until the next poll.

### `wimp_message`

**Definition**

```
typedef struct wd_message wimp_message;
struct wd_message {
    int32_t size;                       /* bytes, header included, multiple of 4, <= 256 */
    int32_t sender, my_ref, your_ref;
    uint32_t action;
    uint8_t data[236];
};
```

**Use**

Wimp_SendMessage's block.

### `wimp_state`

**Definition**

```
typedef struct {
    int32_t handle;
    wimp_box vis;
    int32_t scx, scy;
    int32_t behind;                     /* the handle in front of it in the stack, -1 if it is the front */
    uint32_t flags;
    int32_t open;
} wimp_state;
```

**Use**

The result of `wimp_get_window_state()`.

### `wimp_pointer`

**Definition**

```
typedef struct { int32_t x, y, buttons, handle, icon; } wimp_pointer;
```

**Use**

The result of `wimp_get_pointer_info()`.

### `wimp_caret`

**Definition**

```
typedef struct { int32_t handle, icon, x, y, height, index; } wimp_caret;
```

**Use**

Wimp_GetCaretPosition's whole block.

### `wimp_menu`

**Definition**

```
typedef struct {
    uint32_t flags;
    const wimp_menu *sub;               /* a submenu, or NULL */
    int32_t sub_window;                 /* or a window shown as the submenu (a dialogue box); 0 if none */
    uint32_t icon_flags;                /* the Wimp's icon flags: bit 22 shades it */
    char text[64];
    char *buffer;                       /* a writable item's indirected text, or NULL */
    int32_t buffer_size;
    const char *validation;
} wimp_menu_item;
struct wimp_menu {
    char title[16];
    int32_t width, height, gap;         /* the Style Guide's values are 0, 44, 0 */
    int32_t nitems;
    const wimp_menu_item *items;
};
```

**Fields**

An item's `flags` are the Wimp's: 1 ticked, 2 a dotted line after, 4 writable, 8 send Message_MenuWarning before opening the submenu.

**Use**

Menus are built like Wimp_CreateMenu's blocks, in which an item points at its submenu. A writable item works like the Wimp's indirected writable icon: `buffer` holds its text (`buffer_size` bytes, terminator included) and `validation` its validation string, whose `A` command is obeyed. While the menu is open the item has the caret. The buffer is up to date whenever the task receives an event, and Return chooses the item. With no buffer, `text` is shown and edited, and the task never sees what was typed.

### `wimp_autoscroll`

**Definition**

```
typedef struct { int32_t handle; int32_t pause_x0, pause_y0, pause_x1, pause_y1; int32_t pause; int32_t rout; } wimp_autoscroll;
```

**Use**

Wimp_AutoScroll's block: the pause zones (left, bottom, right, top), the pause in centiseconds (-1 for the default) and `rout` (1 for the Wimp's pointers).

## The calls

### Tasks

### `wimp_initialise()`

**Prototype**

```
int wimp_initialise(const char *name, int32_t *task);
```

**On entry**

`name` is the task's name, as the Task Manager shows it (at most 63 characters are sent). `task` receives the task's handle, or may be NULL.

**On exit**

Returns 0, `WE_NO_TASK` if `wimpd` cannot be reached, `WE_BAD_REQUEST` if this process is already a task, or `WE_NO_ROOM` if the event ring cannot be obtained.

**Threads**

The thread that calls it is the task's Wimp thread.

**Use**

Makes the program a task. It connects to `wimpd` at `$ROSLIN_WIMPD`, sends the start token from `$ROSLIN_START_TOKEN`, maps the mirror and the ring, and loads the desktop's look from `$ROSLIN_RES`. Every other task is sent Message_TaskInitialise.

**Related calls**

`wimp_close_down()`, `wimp_is_task()`

### `wimp_close_down()`

**Prototype**

```
int wimp_close_down(void);
```

**Use**

Ends the task. Its windows, icon bar icons and menus are removed, and every other task is sent Message_TaskCloseDown. The process may continue as an ordinary program.

**Related calls**

`wimp_initialise()`

### `wimp_start_task()`

**Prototype**

```
int wimp_start_task(const char *command, int32_t *child);
```

**On entry**

`command` is the command to run, in which a word in double quotes may contain spaces. `child` receives the child's task handle, or 0.

**On exit**

Returns 0, with `*child` 0 if the command could not be run or did not become a task.

**Use**

Wimp_StartTask. `wimpd` runs the command as a new process, which has this task's `Obey$Dir`. The call waits until the child first polls, or until the child is seen not to become a task (8 s at most), or 30 s after the child's Wimp_Initialise if it never polls. A task may have 16 starts unanswered.

### `wimp_task_name()`

**Prototype**

```
const char *wimp_task_name(void);
```

**On exit**

The name given to `wimp_initialise()`, or "" before that.

### `wimp_is_task()`

**Prototype**

```
int wimp_is_task(void);
```

**On exit**

1 if this program is a task on the desktop now, otherwise 0.

### `wimp_server_pid()`

**Prototype**

```
int wimp_server_pid(void);
```

**On exit**

The process number of the `wimpd` this task is connected to (the far end of its connection), or 0.

### `wimp_current_task()`

**Prototype**

```
int32_t wimp_current_task(void);
```

**On exit**

This task's handle, or 0 if the program is not a task. This is Wimp_ReadSysInfo 5.

### `wimp_on_desktop_gone()`

**Prototype**

```
#define WIMP_EXIT_DESKTOP_GONE 71
void wimp_on_desktop_gone(void (*fn)(void *ctx), void *ctx);
```

**Use**

When `wimpd` stops running, libriscos detects this at the task's next call that needs it, writes "NAME: wimpd has gone ..." and ends the process with status 71. A program that must outlive `wimpd`, such as a test that stops it, registers a function here instead. `fn` is called once, and from then on every call that needs `wimpd` returns `WE_NO_TASK` immediately.

### `wimp_set_error_handler()`

**Prototype**

```
typedef struct wd_late_error wimp_late_error;
typedef void (*wimp_error_fn)(void *ctx, const wimp_late_error *e);
void wimp_set_error_handler(wimp_error_fn fn, void *ctx);
```

**On entry**

`fn` is called with each late error: `e->type` is the request (`WD_OPEN_WINDOW` and so on), `e->err` the error and `e->handle` the handle it named.

**Use**

A call that is sent without waiting can fail in `wimpd` after it has returned, if the object it names has been removed in the meantime (for example, another task deleted the window). Such a late error arrives at the task's next `wimp_poll()` or `wimp_sync()`, and is passed once to this handler. With no handler it is written to standard error. A handler may call `wimp_report_error()`, and late errors that arrive meanwhile wait until it returns. The ring holds the last 16, and any more between two reads are lost.

**Related calls**

`wimp_sync()`, `wimp_error_message()`

### `wimp_error_message()`

**Prototype**

```
const char *wimp_error_message(int err);
```

**On exit**

The text of an error number, worded as in the Wimp, for example "Illegal window handle" for `WE_BAD_HANDLE`. A number with no text returns "Unknown Wimp error".

### `wimp_sync()`

**Prototype**

```
int wimp_sync(void);
```

**On exit**

0, or the first late error.

**Use**

Waits until `wimpd` has handled everything this task has sent, including requests sent without waiting. It is intended for tests that examine the screen.

### Windows

### `wimp_create_window()`

**Prototype**

```
int wimp_create_window(const wimp_window *def, int32_t *handle);
```

**On exit**

Returns 0 and sets `*handle`, or `WE_NO_ROOM` if there would be more than 256 windows in all or 128 for the task, or if the surface cannot be mapped.

**Use**

Creates a window, which is closed, and maps its surface. Flag bit 4 is not treated as auto-redraw. Call `wimp_set_auto_redraw()` instead.

**Related calls**

`wimp_open_window()`, `wimp_delete_window()`, `wimp_create_icon()`

### `wimp_delete_window()`

**Prototype**

```
int wimp_delete_window(int32_t handle);
```

**Use**

Deletes one of the task's windows, with its icons. Its child windows become top-level windows.

### `wimp_open_window()`

**Prototype**

```
int wimp_open_window(const wimp_open *open);
```

**Use**

Opens a window or moves it, at the position in the stack given by `open->behind`. The request is sent without waiting, after the handle has been checked. A task normally calls this with the block from an Open_Window_Request. See the chapter *wimpd* for how the area is clamped.

**Related calls**

`wimp_open_window_nested()`, `wimp_close_window()`

### `wimp_open_window_nested()`

**Prototype**

```
int wimp_open_window_nested(const wimp_open *open, int32_t parent, uint32_t links);
```

**On entry**

`parent` is the parent window, or -1 or 0 for the top level. `links` has two bits for each edge: x0 in bits 16 and 17, y0 in 18 and 19, x1 in 20 and 21, y1 in 22 and 23. Value 0 links the edge to the parent's work area (it scrolls with it), 1 to the parent's left or bottom edge, 2 to its right or top edge.

**Use**

Opens a nested child window, as Wimp_OpenWindow does with "TASK", a parent and link flags. A child is clipped to its parent's visible area and moves with it. A bad parent causes a late `WE_BAD_PARENT`.

### `wimp_open_window_nested_flags()`

**Prototype**

```
int wimp_open_window_nested_flags(const wimp_open *open, int32_t parent, uint32_t links, uint32_t flags);
```

**Use**

As `wimp_open_window_nested()`. With `links` bit 0 set, the window's flags also become `flags` (Wimp_OpenWindow's R4 bit 0, with the flags at R1+32), which changes its furniture as it opens. The status bits 16 to 21 are not changed.

### `wimp_close_window()`

**Prototype**

```
int wimp_close_window(int32_t handle);
```

**Use**

Removes the window from the screen. It keeps its handle and may be opened again.

### `wimp_set_extent()`

**Prototype**

```
int wimp_set_extent(int32_t handle, wimp_box extent);
```

**Use**

Sets the work area's extent, rounded down to even OS units. An open window is opened again in its place.

### `wimp_set_title()`

**Prototype**

```
int wimp_set_title(int32_t handle, const char *title);
```

**Use**

Sets the window's title, which `wimpd` draws in the next frame.

### `wimp_title_buffer()`

**Prototype**

```
int wimp_title_buffer(int32_t handle, const char *buf, int32_t size);
```

**Use**

Makes a window's title the task's own buffer of `size` bytes, like an indirected title. It is read again when `wimp_force_redraw()` is called for the screen (handle -1). A program that writes its title and then redraws the title bar expects this (RISC_OSLib's `win_settitle`).

### `wimp_set_auto_redraw()`

**Prototype**

```
int wimp_set_auto_redraw(int32_t handle, int on);
```

**Use**

Makes libriscos redraw a window itself, as RISC OS does for a window with flag bit 4. Its redraws are done inside the poll, with the work area's colour and the icons, and are never passed to the task.

### `wimp_force_redraw()`

**Prototype**

```
int wimp_force_redraw(int32_t handle, wimp_box work);
```

**On entry**

`work` is in work area coordinates. A handle of -1 means the whole screen.

**Use**

Marks part of a window as needing a redraw. The task is sent `WR_REDRAW` for it. Any task's window may be named. Icon buffers of the window are read again first.

### `wimp_get_window_state()`

**Prototype**

```
int wimp_get_window_state(int32_t handle, wimp_state *state);
```

**Use**

Wimp_GetWindowState, read from the mirror. It works for any task's window. `behind` is the handle of the window in front, or -1 if this is the front window, and `flags` has bit 16 set while the window is open.

### `wimp_get_window_info()`

**Prototype**

```
int wimp_get_window_info(int32_t handle, wimp_window *def, int32_t *nicons);
```

**Use**

Wimp_GetWindowInfo. Returns the window as it was created, but with the current values of its visible area, scroll offsets, the window in front, its flags (with the status bits; bit 16 is open) and its extent. `*nicons` receives the number of icons, including deleted ones. Read each with `wimp_get_icon_state()`.

### `wimp_get_window_outline()`

**Prototype**

```
int wimp_get_window_outline(int32_t handle, wimp_box *outline);
```

**Use**

Wimp_GetWindowOutline: the window's box with its furniture, in screen OS units.

### `wimp_get_furniture()`

**Prototype**

```
int wimp_get_furniture(int32_t handle, int32_t out[24]);
```

**Use**

Wimp_Extend 11: the sizes of a window's furniture, in the order of Wimp_Extend 11's block from +4: the left, bottom, right and top edges; the widths of the back, close, (reserved), title, iconise and toggle-size icons, then the toggle's height; the vertical bar's up arrow, bar and down arrow; the adjust-size icon's height and width; (three gaps), the horizontal bar, its right arrow, (gap), its left arrow, (gap). The theme's icons and arrows are treated as square, as wide as their bar is thick. The reserved and gap words are 0.

### Icons

### `wimp_create_icon()`

**Prototype**

```
int wimp_create_icon(int32_t handle, const wimp_icon *icon, int32_t *index);
```

**On exit**

Returns 0 and sets `*index`, or `WE_BAD_HANDLE` if the window is not this task's.

**Use**

Creates an icon in one of the task's windows. The icon is kept in the task. A deleted icon's number is reused.

**Related calls**

`wimp_delete_icon()`, `wimp_icon_buffer()`

### `wimp_delete_icon()`

**Prototype**

```
int wimp_delete_icon(int32_t handle, int32_t index);
```

**Use**

Deletes an icon. Its number may be reused.

### `wimp_set_icon_state()`

**Prototype**

```
int wimp_set_icon_state(int32_t handle, int32_t index, uint32_t eor, uint32_t clear);
```

**Use**

Wimp_SetIconState: the flags become `(flags & ~clear) ^ eor`, and the icon is redrawn. An indirected icon's text is read from its buffer first.

### `wimp_get_icon_state()`

**Prototype**

```
int wimp_get_icon_state(int32_t handle, int32_t index, wimp_icon *icon);
```

**Use**

Wimp_GetIconState, for one of the task's own icons.

### `wimp_resize_icon()`

**Prototype**

```
int wimp_resize_icon(int32_t handle, int32_t index, wimp_box box);
```

**Use**

Wimp_ResizeIcon: gives the icon a new box, in work area coordinates.

### `wimp_set_icon_text()`

**Prototype**

```
int wimp_set_icon_text(int32_t handle, int32_t index, const char *text);
```

**Use**

Changes an icon's text and redraws the icon.

### `wimp_icon_buffer()`

**Prototype**

```
int wimp_icon_buffer(int32_t handle, int32_t index, char *buf, int32_t size);
```

**On entry**

`buf` holds `size` bytes of text ended by a control character, or is NULL.

**Use**

Makes an icon's text the task's own buffer, like an indirected icon on RISC OS. The buffer is read again when the icon is to be redrawn, by `wimp_set_icon_state()` or `wimp_force_redraw()` of its window, and after each poll. Text typed into a writable icon is written back after each poll, ended by the terminator the buffer already had (CR if it had none). A `buf` of NULL ends the arrangement. Do that, or delete the icon, before freeing the buffer.

### `wimp_which_icon()`

**Prototype**

```
int wimp_which_icon(int32_t handle, uint32_t mask, uint32_t settings, int32_t *out, int max);
```

**On exit**

Returns the number of icons listed.

**Use**

Wimp_WhichIcon. Lists in `out` the icons of the window, excluding deleted ones, for which `(flags & mask) == (settings & mask)`. The list holds at most `max - 1` icons and ends with -1.

### Polling and events

### `wimp_poll()`

**Prototype**

```
int wimp_poll(uint32_t mask, wimp_event *event);
```

**On entry**

`mask` has bit n set for each reason n the task does not want.

**On exit**

Returns 0 with the next event in `*event`.

**Use**

Wimp_Poll. Returns one of the following, in this order of priority: an event queued in the ring, a redraw that is due, a poll word that is set, or a null event. Queued requests are sent before the poll waits. File names in DataSaveAck, DataLoad, DataLoadAck, DataOpen and PrintTypeOdd are returned as Linux paths. A redraw's rectangles are valid until the next poll.

**Related calls**

`wimp_poll_idle()`, `wimp_poll_given()`

### `wimp_poll_idle()`

**Prototype**

```
int wimp_poll_idle(uint32_t mask, wimp_event *event, int32_t idle_ms);
```

**Use**

Wimp_PollIdle: as `wimp_poll()`, but no null event is returned sooner than `idle_ms` milliseconds from now. Null events with a time are never paced.

### `wimp_poll_given()`

**Prototype**

```
int wimp_poll_given(uint32_t mask, wimp_event *event, int32_t idle_ms);
```

**Use**

As `wimp_poll_idle()`, but returns the file name in a message as it was sent. The SWI layer uses it, because RISC OS programs read RISC OS names. With `idle_ms` 0 it waits as `wimp_poll()` does.

### `wimp_message_names_file()`

**Prototype**

```
int wimp_message_names_file(uint32_t action);
```

**On exit**

Non-zero for the messages whose file name `wimp_poll()` converts to a Linux path: actions 2 to 5 (DataSaveAck, DataLoad, DataLoadAck, DataOpen) and &80145 (PrintTypeOdd).

### `wimp_poll_word()`

**Prototype**

```
int wimp_poll_word(volatile uint32_t *word, int fd, void (*fn)(void *ctx), void *ctx);
```

**On entry**

`word` is the poll word. `fd` is a descriptor to watch while the task waits, or -1. `fn` is called when `fd` is readable.

**Threads**

Another thread may set the word, and should make `fd` readable to wake the task.

**Use**

ROSLIN's poll words. While `*word` is not zero, `wimp_poll()` returns `WR_POLLWORD` (13), after queued events and redraws and before a null event, unless mask bit 13 is set. When `fd` is readable, `fn(ctx)` is called inside `wimp_poll()` and may set the word. A second call with the same word replaces the first, or removes the word if `fd` is -1 and `fn` is NULL.

### `wimp_pace_nulls()`

**Prototype**

```
void wimp_pace_nulls(int on);
void wimp_null_counts(uint32_t *nulls, uint32_t *paced);
```

**Use**

With `on` not 0, a task that returns immediately from its null events, four in a row within half a millisecond of each, receives its next null only when 5 ms have passed since its last. `Wimp$NullPace` sets the interval, in milliseconds or as `<n>Hz`; 0 is never. An event, a redraw or a poll word is still delivered immediately, and a poll with a time is not held back. The SWI layer sets pacing for Wimp_Poll, so every program written for RISC OS is paced, but a ROSLIN program is paced only if it asks. `wimp_null_counts()` returns the number of nulls this task has received and how many of them were held back.

### `wimp_bench_null_polls()`

**Prototype**

```
double wimp_bench_null_polls(int n);
```

**Use**

For benchmarks: polls `n` times and returns the mean time of a poll in microseconds.

### `wimp_register_pre_filter()`

**Prototype**

```
typedef uint32_t (*wimp_pre_filter_fn)(void *ctx, uint32_t mask, int32_t *idle_ms);
typedef int (*wimp_post_filter_fn)(void *ctx, wimp_event *ev);
int wimp_register_pre_filter(wimp_pre_filter_fn fn, void *ctx);
int wimp_deregister_pre_filter(wimp_pre_filter_fn fn, void *ctx);
int wimp_register_post_filter(wimp_post_filter_fn fn, void *ctx);
int wimp_deregister_post_filter(wimp_post_filter_fn fn, void *ctx);
```

**Use**

Filters on this task's own poll, like the Filter Manager's pre-filters and post-filters, for code that keeps a window inside another program (as the ColourPicker does). A pre-filter receives the mask and the wait (in ms) before each poll and returns the mask to poll with. One that clears bit 0 and sets `*idle_ms` to 0 receives null events, which the task does not see unless it asked for nulls itself. A post-filter receives each event and returns non-zero to claim it, and the task then never sees it. A poll made from inside a filter is not filtered. There are no filters across tasks.

### Redraw and painting

### `wimp_redraw()`

**Prototype**

```
typedef void (*wimp_paint_fn)(void *ctx, int32_t ox, int32_t oy);
int wimp_redraw(const wimp_event *ev, wimp_paint_fn paint, void *ctx);
```

**On entry**

`ev` is a `WR_REDRAW` event. `paint` is the task's painter, or NULL.

**Use**

Handles a redraw. It clears and tiles the work area with its colour, calls `paint`, draws the icons over what it painted, and hands the surface to `wimpd`. `paint` receives the screen position, in OS units, of the work area's origin. It draws with the painting calls below. A task that does not answer a redraw leaves the window's old picture on the screen.

**Related calls**

`wimp_paint_rect()`, `wimp_force_redraw()`

### `wimp_paint_rect()`

**Prototype**

```
void wimp_paint_rect(int32_t x0, int32_t y0, int32_t x1, int32_t y1, uint32_t colour);
void wimp_paint_line(int32_t x0, int32_t y0, int32_t x1, int32_t y1, uint32_t colour);
void wimp_paint_triangle(int32_t x0, int32_t y0, int32_t x1, int32_t y1, int32_t x2, int32_t y2, uint32_t colour);
void wimp_paint_circle(int32_t cx, int32_t cy, int32_t r, uint32_t colour, int filled);
```

**Threads**

Only inside a `wimp_paint_fn`.

**Use**

Coordinates are OS units in the frame the painter was given: work area (x, y) is at (ox + x, oy + y). Colours are &BBGGRR00. A rectangle includes x0, y0 and excludes x1, y1, like an OS_Plot rectangle fill to x1 - 1, y1 - 1.

### `wimp_paint_text()`

**Prototype**

```
void wimp_paint_text(int32_t x, int32_t y, const char *text, int32_t font, uint32_t colour);
```

**Use**

Paints text with the left end of its baseline at (x, y). Font 0 is the desktop font, and any other value is a handle from `wimp_font_find()`.

### `wimp_paint_sprite()`

**Prototype**

```
void wimp_paint_sprite(const char *name, int32_t x, int32_t y);
```

**Use**

Paints a sprite of the task's pool with its bottom left at (x, y).

### `wimp_paint_pixels()`

**Prototype**

```
void wimp_paint_pixels(int32_t x, int32_t y, int w, int h, const uint32_t *argb, size_t stride);
```

**Use**

Paints `w` by `h` pixels supplied by the program, with their bottom left at (x, y). Pixels are 0xAARRGGBB, premultiplied, top row first, rows `stride` bytes apart. A pixel is two OS units square.

### `wimp_read_palette()`

**Prototype**

```
void wimp_read_palette(uint32_t out[20]);
```

**Use**

Wimp_ReadPalette. Returns the Wimp's 16 colours, then the border colour and the pointer's three, as &BBGGRRxx, where xx is the colour's GCOL number in a 256-colour mode. A program may use it to EOR colours. The table is fixed and does not contain the theme's colours.

### `wimp_text_width()`

**Prototype**

```
int32_t wimp_text_width(const char *text);
int wimp_font_find(const char *name, int32_t size16, int32_t *handle);
int32_t wimp_font_width(int32_t handle, const char *text);
```

**Use**

`wimp_text_width()` returns a string's width in OS units in the desktop font. `wimp_font_find()` finds an outline font of `size16` sixteenths of a point, for `wimp_paint_text()`, and `wimp_font_width()` measures text in it.

### `wimp_paint_text_utf8()`

**Prototype**

```
void wimp_paint_text_utf8(int32_t x, int32_t y, const char *utf8, int32_t font, uint32_t colour);
int32_t wimp_text_width_utf8(const char *utf8);
int32_t wimp_font_width_utf8(int32_t handle, const char *utf8);
int wimp_font_glyphs_utf8(int32_t handle, const char *utf8, wimp_glyph_info *out, int max);
```

**Threads**

`wimp_paint_text_utf8()` only inside a `wimp_paint_fn`.

**Use**

The same as `wimp_paint_text()`, `wimp_text_width()` and `wimp_font_width()`, for UTF-8 text. A valid UTF-8 sequence is read as its character, and any other byte of &80 or more as its Latin-1 character, so text that mixes the two (as Declaritive's does) is read correctly. The text stops at the first control character. A character the font lacks is drawn from Sidney (Greek, mathematics, arrows), then Selwyn (dingbats), then as a drawn line or block (U+2500 to U+259F, a digit wide, so that they join in Corpus), and otherwise as a hollow box, two cells wide for an East Asian wide character or an emoji. A program that calls `wimp_use_font_set(1)` uses the system's font set (DejaVu) before the box, and takes all of Greek from it. !Keyboard, !Nvim, !Lem and Tk do this. A combining mark is not drawn and takes no space. The width is the distance that `wimp_paint_text_utf8()` advances. `wimp_font_glyphs_utf8()` returns, for each character, its code point, the source of its glyph (`WIMP_GLYPH_FONT`, `_SYMBOL`, `_DINGBATS`, `_LINES`, `_BOX`, `_NONE` or `_SET`), the glyph, and its cells in a grid. It fills up to *max* entries and returns how many characters the text has. On a printed page the glyphs carry their characters. The Latin-1 calls are unchanged, and the Wimp's own text (icons, titles, menus) and the Font SWIs remain Latin-1.

### `wimp_sprite_size()`

**Prototype**

```
int wimp_sprite_size(const char *name, int32_t *w, int32_t *h);
```

**Use**

The size in OS units of a sprite in the Wimp's pool. Sets the size to 0, 0 and returns `WE_BAD_HANDLE` if there is no such sprite.

### `wimp_sprite_pixels()`

**Prototype**

```
int wimp_sprite_pixels(const char *name, int32_t *w, int32_t *h, int32_t *xeig, int32_t *yeig, uint32_t *argb, size_t room);
```

**Use**

Reads a sprite of the Wimp's pool: its size in pixels and its eigen factors. If `argb` has room for w by h pixels (`room` counts pixels) it also receives them, as 0xAARRGGBB, not premultiplied, top row first. Returns `WE_BAD_HANDLE` if there is no such sprite.

### `wimp_icon_sprites()`

**Prototype**

```
int wimp_icon_sprites(const char *path);
```

**Use**

*IconSprites: loads a sprite file into this task's pool and the Wimp's, which draws the icon bar and menus.

### `wimp_area_sprites()`

**Prototype**

```
int wimp_area_sprites(const void *data, size_t len);
```

**On entry**

`data` is a sprite file's bytes (a sprite area less its first word).

**Use**

Adds a program's own sprites, such as a window's sprite area, to this program's pool, for its own icons. The Wimp's pool is not touched. Supplying the same area again adds nothing.

### `wimp_pool_area()`

**Prototype**

```
int wimp_pool_area(int32_t slot, const void *data, size_t len);
```

**Use**

As `wimp_area_sprites()`, and the sprites are also added to the Wimp's pool. Use it for an area whose sprites the program names as pointer shapes, because `wimpd` draws the pointer. `slot` (0 to 7) identifies which of the program's areas this is, and using a slot again replaces its previous contents. The bytes are passed to `wimpd` in shared memory.

### `wimp_gpu_layer()`

**Prototype**

```
int wimp_gpu_layer(const struct wd_gpu_layer *l, const int *fds, int *block, int *wake);
```

**On exit**

`*block` receives a descriptor for the layer's block (`wl_gpu_block`, `WL_GPU_BLOCK` bytes, to be mapped for writing) and `*wake` the write end of its wake pipe. The caller closes both. Returns `WE_NO_GPU` if there is no presenter and the display hardware has no layers of its own for it.

**Use**

Gives a window a layer that the program renders itself. The presenter, or a Raspberry Pi's display hardware, shows `l->nbufs` DMA-BUFs over `l->box` of the window's work area, scaled to fit. The descriptors in `fds` remain the caller's. `l->nbufs` 0 removes the layer.

### Menus

### `wimp_create_menu()`

**Prototype**

```
#define WIMP_CLOSE_MENU ((const wimp_menu *)-1)
int wimp_create_menu(const wimp_menu *menu, int32_t x, int32_t y);
```

**Use**

Opens a menu tree with its top left at (x, y). `WIMP_CLOSE_MENU` closes the open one. A choice is reported as `WR_MENU`, with item numbers in `e.u.menu.sel` and -1 after the last. As on RISC OS the tree closes when the task next polls after a choice, unless the task first creates its menu again. Calling `wimp_create_menu()` with the same blocks leaves the tree unchanged.

**Related calls**

`wimp_menu_chosen_with_adjust()`, `wimp_create_sub_menu()`

### `wimp_menu_chosen_with_adjust()`

**Prototype**

```
int wimp_menu_chosen_with_adjust(void);
```

**Use**

Called after a Menu_Selection, it returns true if the choice was made with ADJUST, so that the tree is still open. A RISC OS program finds this out with Wimp_GetPointerInfo, but this call does not depend on the button still being down.

### `wimp_create_sub_menu()`

**Prototype**

```
int wimp_create_sub_menu(const wimp_menu *sub, int32_t x, int32_t y);
int wimp_create_sub_window(int32_t handle, int32_t x, int32_t y);
```

**Use**

Called after Message_MenuWarning, these open the submenu, or a window as a dialogue box, at (x, y).

### `wimp_create_menu_window()`

**Prototype**

```
int wimp_create_menu_window(int32_t handle, int32_t x, int32_t y);
```

**Use**

Wimp_CreateMenu with a window handle: opens a dialogue box as a menu, with its top left at (x, y). It closes as a menu does, on a click outside it or Escape, and the task receives Message_MenusDeleted.

### `wimp_menu_warning_sub()`

**Prototype**

```
const wimp_menu *wimp_menu_warning_sub(const wimp_message *msg);
```

**On exit**

The menu block of the submenu a Message_MenuWarning is about, or NULL if it is a window.

### `wimp_menu_height()`

**Prototype**

```
int32_t wimp_menu_height(const wimp_menu *menu);
```

**On exit**

The height of a menu's items in OS units. An icon bar menu opened at y = 96 plus this ends just above the bar.

### `wimp_get_menu_state()`

**Prototype**

```
int wimp_get_menu_state(int flags, int32_t window, int32_t icon, int32_t sel[10]);
```

**Use**

Wimp_GetMenuState. `sel` receives item numbers, one for each level, with -1 after the last. If this task does not own the open menus, `sel[0]` is -1. With `flags` 0 it returns the items currently highlighted. With `flags` 1 it returns the path to item `icon` of menu window `window` (as given by `wimp_get_pointer_info()` or a HelpRequest), or to the item that leads to dialogue box `window`.

### Caret, keys and pointer

### `wimp_set_caret_position()`

**Prototype**

```
int wimp_set_caret_position(int32_t handle, int32_t icon, int32_t index);
```

**Use**

Places the caret in a writable icon at character `index`, giving the window the input focus. A handle of -1 removes the caret.

### `wimp_set_caret_position_at()`

**Prototype**

```
int wimp_set_caret_position_at(int32_t handle, int32_t icon, int32_t x, int32_t y, int32_t height, int32_t index);
```

**Use**

Wimp_SetCaretPosition with all its arguments. With icon -1 the task draws the caret itself, at (x, y) in the work area, or lets `wimpd` draw the Wimp's caret. `height` is the caret's height, with the Wimp's flags in its top bits. Lose_Caret, Gain_Caret and Key_Pressed return these values.

### `wimp_get_caret_position()`

**Prototype**

```
int wimp_get_caret_position(int32_t *handle, int32_t *icon, int32_t *index);
int wimp_get_caret(wimp_caret *c);
```

**Use**

`wimp_get_caret_position()` returns the caret's window, icon and index, each of which is -1 if the task does not have the caret. `wimp_get_caret()` returns Wimp_GetCaretPosition's whole block. Its x, y and height are as the task last set them with `wimp_set_caret_position_at()`, and are 0, 0 and -1 if the caret is not in the window the task put it in.

### `wimp_process_key()`

**Prototype**

```
int wimp_process_key(int32_t code);
```

**Use**

Wimp_ProcessKey. Called for a `WR_KEY` the task does not want, before it polls again, it passes the key on. The key is offered to the windows that want hot keys (flag bit 12, `WD_WF_HOTKEYS`), from the front of the stack to the back. Each owner receives it as `WR_KEY` with `e.u.key.hot` set and the caret as the first task had it, until one does not pass it on. If no task uses it, the Wimp's default action is taken: a function key is expanded (`Key$N`) into the writable icon with the caret. Called at any other time, it sends the key to the caret as if it had been typed.

### `wimp_get_pointer_info()`

**Prototype**

```
int wimp_get_pointer_info(wimp_pointer *p);
```

**Use**

Wimp_GetPointerInfo: the pointer's position, its buttons and what is under it. That is a window (its handle), an icon bar icon (handle -2, icon the icon's handle), or an open menu (handle `WD_MENU_HANDLE` plus its level, icon the item or -1). Over a window's furniture the icon is the part: -2 the back icon, -3 close, -4 the title bar, -5 toggle size, -6 to -8 the vertical scroll bar, -9 the size icon, -10 to -12 the horizontal scroll bar. Over one of this task's work areas it is the icon there, or -1. Over another task's work area it is always -1.

### `wimp_set_pointer_shape()`

**Prototype**

```
int wimp_set_pointer_shape(const char *sprite, int32_t ax, int32_t ay);
```

**On entry**

`sprite` is a sprite in the Wimp's pool (`ptr_write`, `ptr_menu`, `ptr_hand` and others, or one of the task's own after `wimp_icon_sprites()` or `wimp_pool_area()`). (ax, ay) is the active point, in pixels from the sprite's top left. NULL or "ptr_default" restores the Wimp's pointer.

**On exit**

`WE_BAD_PATH` if there is no such sprite.

**Use**

Sets the pointer's shape, as Wimp_SpriteOp 36 does. `wimpd` restores the Wimp's pointer itself when the pointer leaves the window it was over at the time of the call, and when the task ends. An icon whose validation string contains `P<sprite>[,<x>,<y>]` changes the pointer while it is over the icon, without a call. For `ptr_write` over a writable icon, use "Pptr_write,4,4".

### `wimp_move_pointer()`

**Prototype**

```
int wimp_move_pointer(int32_t x, int32_t y);
```

**Use**

Moves the pointer to (x, y) in OS units, as a RISC OS program may with OS_Word 21 (3 and 5). The buttons do not change.

### `wimp_hourglass()`

**Prototype**

```
int wimp_hourglass(int op, int32_t value);
```

**On entry**

`op` is `WH_ON` (0), `WH_OFF` (1), `WH_SMASH` (2), `WH_START` (3, `value` the delay in centiseconds) or `WH_PERCENT` (4, `value` 0 to 99, or -1 for none).

**Use**

The Hourglass. On and off nest, and each task has its own count.

### The icon bar

### `wimp_iconbar_create()`

**Prototype**

```
int wimp_iconbar_create(int32_t side, const char *sprite, const char *text, int32_t *icon);
```

**On entry**

`side` is -1 for the right, -2 for the left.

**Use**

Creates an icon bar icon from a sprite of the Wimp's pool and a text. A click on it is reported as `WR_MOUSE_CLICK` with handle -2 and the icon's handle.

**Related calls**

`wimp_iconbar_set()`, `wimp_iconbar_delete()`

### `wimp_iconbar_delete()`

**Prototype**

```
int wimp_iconbar_delete(int32_t icon);
```

**Use**

Removes one of the task's icon bar icons.

### `wimp_iconbar_set()`

**Prototype**

```
int wimp_iconbar_set(int32_t icon, const char *sprite, const char *text);
```

**Use**

Changes an icon's sprite and text. A sprite of NULL or "" leaves the sprite unchanged.

### `wimp_iconbar_animate()`

**Prototype**

```
int wimp_iconbar_animate(int32_t icon, const char *const *frames, int nframes, int32_t ms);
```

**Use**

Not in RISC OS. Plays a run of frames on an icon bar icon, once. `frames` holds `nframes` sprite names (1 to `WD_ANIM_FRAMES`, 16), shown one after another over `ms` milliseconds in all (1 to `WD_ANIM_MAX_MS`, 5000). The last frame remains as the icon's sprite. "name@N" is the sprite rotated N degrees clockwise, so a rotation needs only one sprite. `icon` 0 means this task's first icon. `wimpd` plays the frames itself, so the call returns immediately.

### `wimp_iconbar_create_icon()`

**Prototype**

```
int wimp_iconbar_create_icon(int32_t where, int32_t beside, const wimp_icon *icon, int32_t *handle);
int wimp_iconbar_set_icon(int32_t handle, const wimp_icon *icon);
```

**On entry**

`where` is -1 for the right or -2 for the left; -3 and -4 the same side as icon `beside`; -5 and -6 the left; -7 and -8 the right.

**Use**

Create an icon bar icon from an icon block, as Wimp_CreateIcon does, and set it again. The sprite is named by the `S` command of the validation string of an indirected text-and-sprite icon, and otherwise by the icon's text. Priorities are not used, and the icons on a side are in the order in which they were created. The SWI layer uses these calls.

### Drags

### `wimp_drag_box()`

**Prototype**

```
int wimp_drag_box(int32_t type, wimp_box box, wimp_box parent);
```

**Use**

Wimp_DragBox. Type 5 is a box the pointer moves, 6 a rubber box anchored at `box`'s x0, y0, and 7 a point. The drag is kept inside `parent` (no limit if it is empty). Boxes are in screen OS units. When the buttons are released the task receives `WR_USER_DRAG`, with the box's final position in `e.u.drag`. Type 0 cancels.

### `dragasprite_start()`

**Prototype**

```
int dragasprite_start(uint32_t flags, const void *area, size_t area_len, const char *name,
                      const wimp_box *box, const wimp_box *bbox);
int dragasprite_stop(void);
```

**On entry**

`flags` are `DS_HCENTRE` (1), `DS_RIGHT` (2), `DS_VCENTRE` (4), `DS_TOP` (8), `DS_BOUND_WINDOW` (&10), `DS_BOUND_BOX` (&20), `DS_BOUND_POINTER` (&40), `DS_SHADOW` (&80) and `DS_SOLID` (&100). `area` is NULL for the Wimp's pool, or `area_len` bytes of a sprite file. `bbox` is used with `DS_BOUND_BOX`.

**Use**

DragASprite_Start (SWI &42400). The pointer drags a copy of a sprite from `box` (screen OS units). Without `DS_SOLID` it is dithered. The drag ends with `WR_USER_DRAG`, as Wimp_DragBox's type 5 does. Then call `dragasprite_stop()` (DragASprite_Stop, SWI &42401). If there is no such sprite, or it is too big to send, a box is dragged instead.

**Related calls**

`wimp_solid_drags()`

### `wimp_solid_drags()`

**Prototype**

```
int wimp_solid_drags(void);
```

**On exit**

0 if the system variable `Wimp$SolidDrags` is "0", otherwise 1.

**Use**

Reports whether sprites should be dragged. On RISC OS this is CMOS byte 28 bit 1, which the PRM asks a program to read before DragASprite_Start.

### `wimp_auto_scroll()`

**Prototype**

```
int wimp_auto_scroll(uint32_t flags, wimp_autoscroll *block, uint32_t *state);
```

**On entry**

`flags` is R0: bit 0 horizontal, 1 vertical, 2 send Scroll_Request, 7 read the state. `block` is R1's block.

**On exit**

`*state` receives R0 on exit. A read fills the block if auto-scrolling is on.

**Use**

Wimp_AutoScroll, for one of the task's own windows.

### Messages and data transfer

### `wimp_send_message()`

**Prototype**

```
int wimp_send_message(int32_t reason, wimp_message *msg, int32_t dest, int32_t dest_is_window);
```

**On entry**

`reason` is 17, 18 (recorded) or 19 (acknowledge). `dest` is a task handle, a window handle (with `dest_is_window` set), or 0 for every task.

**On exit**

`msg->my_ref` and `msg->sender` are set.

**Use**

Wimp_SendMessage. The message is sent without waiting. A window may be any task's, or an open menu's handle, whose owner receives the message. Any other reason, with its block as Wimp_Poll returns it, may be sent only to the task itself, and is delivered at its next poll. Sending another reason to another task returns `WE_BAD_REQUEST`.

**Related calls**

`wimp_send_message_to()`, `wimp_send_message_to_window()`

### `wimp_send_message_to_window()`

**Prototype**

```
int wimp_send_message_to_window(int32_t reason, wimp_message *msg, int32_t window, int32_t icon);
```

**Use**

Wimp_SendMessage to the owner of a window. With window -2 it is sent to the owner of icon bar icon `icon`. These are the handles that `wimp_get_pointer_info()` returns.

### `wimp_send_message_to()`

**Prototype**

```
int wimp_send_message_to(int32_t reason, wimp_message *msg, int32_t dest, int32_t icon);
```

**Use**

Wimp_SendMessage to a handle of either kind: a task, any task's window, -2 with `icon` an icon bar icon, or 0 for every task.

### `wimp_ram_fetch()`

**Prototype**

```
int wimp_ram_fetch(const wimp_message *msg, void *buf, int32_t len, int32_t *my_ref);
```

**On entry**

`msg` is a DataSave or a RAMTransmit. `buf` is the buffer for up to `len` bytes.

**Use**

Sends Message_RAMFetch, recorded, to the sender of `msg`. When `wimp_poll()` returns the RAMTransmit, its bytes are already in `buf`, and data word 1 of the message gives the count. Fewer than `len` means that it was the last. `buf` must stay valid until then, or until the RAMFetch comes back unanswered (`WR_MESSAGE_ACK`). In that case the receiver uses `<Wimp$Scrap>` instead if it was the first RAMFetch, and gives up if it was a later one. `*my_ref` receives the RAMFetch's reference.

**Related calls**

`wimp_ram_transmit()`

### `wimp_ram_transmit()`

**Prototype**

```
int wimp_ram_transmit(const wimp_message *fetch, const void *data, int32_t n, int32_t *my_ref);
```

**Use**

The sender's answer to a RAMFetch. It writes `n` bytes of data (at most the buffer's length) to the receiver's buffer and sends RAMTransmit. The message is recorded if the buffer was filled, because more is to come and the receiver's next RAMFetch answers it. Returns `WE_TRANSFER_RANGE` if `wimpd` refused the transfer.

### `wimp_transfer_block()`

**Prototype**

```
int wimp_transfer_block(int32_t task, int32_t buffer, int32_t offset, const void *data, int32_t n);
```

**Use**

Wimp_TransferBlock itself: `n` bytes at `offset` into the numbered buffer of `task`, which must have sent this task a RAMFetch for it.

### Error boxes

### `wimp_report_error()`

**Prototype**

```
int wimp_report_error(const char *message, const char *title, uint32_t flags);
```

**On exit**

1 for OK, 2 for Cancel.

**Use**

Wimp_ReportError. Shows a box with the message and an OK button (flags bit 0), a Cancel button (bit 1), or both. A title of NULL gives "Error from" and the task's name. The call polls until a button is chosen. Return is the default button and Escape is Cancel. Clicks and keys meant for the task's other windows are lost while the box is displayed.

### `wimp_report_error_ex()`

**Prototype**

```
enum { WIMP_RE_ESC_CANCEL = 1 << 21, WIMP_RE_DESCRIBE = 1 << 23, WIMP_RE_QUIT = 1 << 22, WIMP_RE_DESCRIBED = 99 };
int wimp_report_error_ex(const char *message, const char *title, uint32_t flags, const char *sprite, const char *buttons);
```

**On entry**

`flags` is R1. Bit 8 selects the new style, in which OK reads Continue. Bits 9 to 11 are the category: 0 error, 1 information, 2 warning, 3 program error, 4 question. `WIMP_RE_QUIT` makes Cancel read Quit; `WIMP_RE_DESCRIBE` adds a Describe button. `sprite` names the application's sprite in the Wimp's pool; NULL means "!" and the task's name, in the new style. `buttons` is R5: a comma-separated list of extra buttons, or NULL.

**On exit**

1 for OK, 2 for Cancel, 3 and up for the extra buttons in the list's order, `WIMP_RE_DESCRIBED` for Describe.

**Use**

Wimp_ReportError in the new style (RISC OS 3.5 and later). `WIMP_RE_ESC_CANCEL` (bit 21) is specific to ROSLIN, and makes Escape choose the extra button called Cancel.

### Work that is not saved

Every application asks the same question before it loses a user's work: when a window is closed, at Quit, and at the desktop's shutdown. The calls are in `riscos_unsaved.h`, and `riscos_unsaved.hpp` provides them for C++ with lambdas. Most programs need only an `unsaved_quit`, which asks, saves each document and ends.

### `wimp_ask_unsaved()`

**Prototype**

```
enum { UNSAVED_DISCARD = 1, UNSAVED_CANCEL = 2, UNSAVED_SAVE = 3 };
enum { UNSAVED_NO_SAVE = 1u };
int wimp_ask_unsaved(const char *name, int count, uint32_t flags, int *shutdown);
```

**On entry**

`count` is how many documents are not saved. `name` is the document's name when there is one, or NULL. With `UNSAVED_NO_SAVE` there is no Save button. `shutdown` may be NULL.

**On exit**

The answer. `*shutdown` is set to 1 if the desktop began to shut down while the box was displayed. The program calls `wimp_answer_shutdown(2)` when it is ready for the shutdown to continue.

**Use**

Shows the question, and polls until it is answered. Return is Save, or Cancel when there is no Save. Escape is always Cancel.

### `wimp_object_to_quit()`

**Prototype**

```
int wimp_object_to_quit(const wimp_message *prequit);
```

**On exit**

1 if the desktop is shutting down, 0 if this task alone was asked to quit.

**Use**

Objects to a Message_PreQuit, by acknowledging it. It must be called in answer to the event that brought the message, before the next poll.

### `wimp_answer_shutdown()`

**Prototype**

```
void wimp_answer_shutdown(int go_on);
int wimp_shutdown_agreed(void);
```

**On entry**

`go_on` is 1 if the desktop's shutdown may continue with the work unsaved, 2 if it may continue because everything is saved (or this task is to be asked again), and 0 for Cancel.

**Use**

For a program that objected to the desktop's shutdown and does not use an `unsaved_quit`. With 1 the Task Manager asks every task again, and this task must not object while `wimp_shutdown_agreed()` is 1. It must not end before Message_Quit either, because the user may answer Cancel in another task and then continue working. With 0, MSG_SHUTDOWN_STOPPED (&53D43) is broadcast and the shutdown is abandoned.

### `unsaved_ask()`

**Prototype**

```
typedef struct unsaved_quit {
    int (*count)(void *ctx);
    const char *(*name)(void *ctx);
    int (*save)(void *ctx);
    void (*end)(void *ctx);
    void *ctx;
    int state, box, shutdown, left, by_prequit;
} unsaved_quit;
void unsaved_ask(unsaved_quit *q, const wimp_message *prequit);
void unsaved_ask_objected(unsaved_quit *q, int shutdown);
```

**On entry**

`count` returns how many documents are not saved and `name` the first one's name. `save` saves the first one. It returns `UNSAVED_SAVED`, `UNSAVED_FAILED`, `UNSAVED_LATER` when the answer comes later, or the Declaritive handle of a save box that it opened. `save` may be NULL. `end` quits the program or closes the window without asking. The last five fields belong to libriscos, and start as 0. `prequit` is the Message_PreQuit, or NULL for Quit and a close icon.

**Use**

Asks the question if anything is not saved, and then acts on the answer. After Save each document is saved in turn. A save that fails, or a save box that is dismissed, abandons the quit and the program continues. At the desktop's shutdown `end` is not called, because the program ends at Message_Quit, when every task has agreed. `unsaved_ask_objected()` is for a program that had to object first and find out afterwards what is not saved.

### `unsaved_saved()`

**Prototype**

```
void unsaved_saved(unsaved_quit *q);
void unsaved_writing(unsaved_quit *q);
void unsaved_box(unsaved_quit *q, int box);
void unsaved_stop(unsaved_quit *q);
void unsaved_check(unsaved_quit *q);
int unsaved_busy(const unsaved_quit *q);
```

**Use**

What the program tells a quit that is saving. `unsaved_saved()`: a document has been saved. `unsaved_writing()`: the save box has given a name, and the file is being written. `unsaved_box()`: this save box was opened, after `UNSAVED_LATER`. `unsaved_stop()`: abandon the quit. `unsaved_check()` is called once for each event, and detects a save box that was dismissed. `unsaved_busy()` is 1 while a quit is saving.

### The screen and the desktop

### `wimp_screen_size()`

**Prototype**

```
int wimp_screen_size(int32_t *w, int32_t *h);
```

**Use**

The screen's size in OS units. After Message_ModeChange it returns the new size.

### `wimp_screen_modes()`

**Prototype**

```
int wimp_screen_modes(int op, const struct wd_mode *m, struct wd_modes *out);
```

**On entry**

`op` is `WM_READ` (0) or `WM_SET` (1). A `wd_mode` is a resolution of w by h display pixels at a scale: each desktop pixel is scale by scale display pixels.

**Use**

`WM_READ` fills `out` with the modes, the index of the one in use and the panel's size. `WM_SET` makes `*m`, which must be in the list, the screen's mode immediately, then fills `out`. Only the Display Manager may set the mode, or any task if `wimpd` runs with `--control`. Every task is sent Message_ModeChange.

### `wimp_screen_depth()`

**Prototype**

```
int wimp_screen_depth(int depth, struct wd_modes *out);
```

**On entry**

*depth* is a `WDEPTH_` value from `proto/wimpd_depth.h`. *out* may be null.

**Use**

Shows the desktop in that colour depth from the next frame: 16 million colours, 64K, 256 or 16 colours, or 256 or 16 shades of grey. It is a filter on the way to the panel. The mode, the screen's size and every program's pixels are unchanged, and no Message_ModeChange is sent. The same tasks as for a mode may set it. *out*, if not null, is the list afterwards, with the depth in use in its `depth` field. The call makes the request `WD_MODE` with op `WM_DEPTH`. See the chapter *Appearance and themes* in volume 3.

### `wimp_night_light()`

**Prototype**

```
int wimp_night_light(int strength, int *now);
```

**On entry**

*strength* is 0 (off) to 100, or -1 to ask and change nothing. *now* may be null.

**Use**

Shades the whole screen to a warm colour from the next frame, as a filter on the way to the panel. *now*, if not null, is the strength in use afterwards. The same tasks as for a mode may set it, and others receive `WE_NOT_OWNER`. Any task may ask. The call makes the request `WD_MODE` with op `WM_NIGHT`. See the chapter *Appearance and themes* in volume 3.

### `wimp_mirror()`

**Prototype**

```
const struct wd_mirror *wimp_mirror(void);
int wimp_mirror_copy(struct wd_mirror *out);
```

**On exit**

`wimp_mirror_copy()` returns 0; `WE_NO_TASK` if this is not a task (`*out` is then zeros); `WE_BAD_REQUEST` if `wimpd` was writing at every try (`*out` is the last copy taken).

**Use**

`wimp_mirror()` returns the mirror itself, read-only, for tools and tests. `wimpd` may change it at any moment, one field after another, with its `seq` odd while it does. Copy what you need and check `seq` before and after, or use `wimp_mirror_copy()`, which takes a copy between two equal, even values of `seq`. In C++, `riscos::Mirror` holds such a copy.

### `wimp_set_theme()`

**Prototype**

```
int wimp_set_theme(const char *name);
```

**Use**

*WimpTheme: changes the desktop's theme. Every task is sent Message_WimpThemeChanged and every window is redrawn.

### `wimp_set_look()`

**Prototype**

```
int wimp_set_look(const char *lines);
```

**Use**

Overrides the theme's colours, icon set and desktop font with chosen ones. `lines` has the form of the look library's override lines, and "" restores the theme's own. Every task's look is reloaded immediately.

### `wimp_set_blank()`

**Prototype**

```
int wimp_set_blank(int minutes);
```

**Use**

*Configure ScreenBlanker: the screen is blanked after this many minutes with no input, and 0 means never. The value is not kept. !Appearance writes it to the choices file.

### `wimp_set_backdrop()`

**Prototype**

```
int wimp_set_backdrop(uint32_t colour, const char *tile);
int wimp_set_backdrop_laid(uint32_t colour, const char *tile, int layout);
```

**Use**

Sets the backdrop: a colour (&BBGGRR00) and a sprite file tiled over it, or NULL. `wimp_set_backdrop_laid()` lays the tile out as `WB_TILE`, `WB_CENTRE` or `WB_SCALE`.

### `wimp_set_moving()`

**Prototype**

```
int wimp_set_moving(int what);
```

**Use**

Sets what moves over the backdrop: `WMOV_NONE`, or `WMOV_SNOW`, `WMOV_LEAVES`, `WMOV_PETALS`, `WMOV_SEEDS` or `WMOV_FIREFLIES`. Any other value is refused. The GPU's presenter draws it. On battery power, or with no presenter, the backdrop is still. The value is not kept. !Appearance writes it to the choices file, as `moving snow` for example.

### System variables

### `os_set_var()`

**Prototype**

```
int os_set_var(const char *name, const char *value);
int os_read_var(const char *name, char *buf, size_t n);
```

**Use**

OS_SetVarVal and OS_ReadVarVal. `wimpd` keeps the variables and every task sees the same ones, except `Obey$Dir`. Each process that obeys a file has its own, which `os_obey_dir()` sets (volume 1, *The program environment*). A value of NULL unsets the variable. `os_read_var()` gives "" and returns `WE_BAD_PATH` if the variable is unset. Both work before `wimp_initialise()`.

### `os_enum_vars()`

**Prototype**

```
int os_enum_vars(const char *pattern, void (*fn)(const char *name, const char *value, void *ctx), void *ctx);
```

**Use**

Calls `fn` with each variable whose name matches `pattern`, in name order: `*` matches any run of characters and `#` any one, without regard to case; NULL or "" matches all. A macro's value starts with a byte 1. Returns an error if `wimpd` cannot be asked.

### Other calls

| Call | What it does |
|---|---|
| `int wimp_draw_due(int (*draw)(const wimp_event *event, void *ctx), void *ctx)` | Draws what is due and takes no other event, for a program with long work to do before it polls. `draw` returns 0 for a redraw that is not its own. It must not be called while drawing |
| `int wimp_caret_near(int32_t handle, int32_t icon, int32_t x)` | Puts the caret in a writable icon between the two characters nearest to `x` on the screen. `WE_BAD_HANDLE` if the icon is not writable |
| `int32_t wimp_iconbar_top(void)` | The top of the icon bar's strip in OS units from the foot of the screen |
| `int wimp_last_release(int32_t handle, int32_t *x, int32_t *y, uint32_t *seq)` | Where the buttons were last released after a press on the window's work area. `*seq` counts the releases. Returns 1 if the last release was not on that window, or there has been none |
| `int wimp_private(int32_t handle, int on)` | Makes a window private, or ends that. While a private window is open no picture of the screen can be taken. A writable icon with a `D*` validation string has the same effect |
| `int wimp_lens(struct wd_lens *q)` | Enlarges a part of the screen in a window or a glass at the pointer (`WD_LENS`). The task is given no pixels |
| `int wimp_lens_pick(void)` | Lets the user drag out an area for the task that has the lens (`WD_LENS_PICK`) |
| `int wimp_keyboard(int op, int32_t a, int32_t b, const char *text, struct wd_keyboard *out)` | One of `WD_KEYBOARD`'s operations, and the state afterwards in `*out`, which may be NULL |
| `int wimp_take_characters(int on)` | Says that this task takes characters that the desktop's alphabet lacks. They arrive as keys, `WK_CHAR` and the code point |
| `uint32_t wimp_key_character(int32_t code)` | The code point that a key code types, or 0 |
| `int wimp_keyboard_country(void)` | The layout in use as RISC OS's country number, or 0 |
| `void wimp_pool_changed(void)` | Another program has loaded sprites for this one, so the next search for a sprite asks `wimpd` for them |
| `int os_kernel_var(const char *name, char *buf, size_t n)` | The built-in value of `Sys$Time`, `Sys$Date`, `Sys$Year`, `Sys$ReturnCode` or `Sys$RCLimit`, which `os_read_var()` gives while nothing has set the variable. Returns 1 for any other name |
| `int os_set_var_number(const char *name, int32_t value)` | Sets a number variable, as *SetEval does |
| `void wimp_paint_sprite_in(const char *name, wimp_box b)` | Draws a sprite in the middle of a box, as large as fits |
| `void wimp_use_font_set(int on)` | With 1, a character that the font and its companions lack is drawn from the system's font set |

### For C++ programs

### `riscos::Mirror`

**Definition**

```
class Mirror {
public:
    Mirror() { read(); }
    void read() { ok_ = wimp_mirror_copy(&m_) != WE_NO_TASK; }
    const wd_mirror *operator->() const { return &m_; }
    const wd_mirror &operator*() const { return m_; }
    operator const wd_mirror *() const { return ok_ ? &m_ : nullptr; }
private:
    wd_mirror m_;
    bool ok_;
};
```

**Use**

A consistent copy of the mirror, taken when the `Mirror` is made or `read()` again. It converts to `const wd_mirror *`, which is null if this is not a task. It does not change while it is held, so code that waits for the mirror to change reads it again each time.

### `riscos::paint_canvas()`

**Prototype**

```
SkCanvas *paint_canvas();
rolook::Look *paint_look();
```

**Use**

Inside a `wimp_paint_fn`: the Skia canvas and the look in use, for a C++ painter that draws with Skia directly.

### `riscos::set_window_painter()`

**Prototype**

```
void set_window_painter(bool (*paint)(int32_t handle, int32_t ox, int32_t oy), void (*done)(const wimp_event *redraw));
```

**Use**

Lets another part of libriscos paint in windows' work areas (an engine's page). `wimp_redraw()` calls `paint` after clearing the work area and before the program's painter, with the same origin, and calls `done` when the redraw has been handed back.

### `riscos::set_window_coverer()`

**Prototype**

```
void set_window_coverer(bool (*covers)(int32_t handle, int32_t ox, int32_t oy, int ph,
                                       int x0, int y0, int x1, int y1));
const SkRegion *paint_clip();
```

**On entry**

*covers* returns true if the painter given to `set_window_painter()` will cover every pixel of the box with opaque ones. The box is in the canvas's pixels, and *ph* is the canvas's height.

**Use**

Saves time in a redraw, because the work area's colour is not painted where the painter covers it. `paint_clip()` returns the region that a redraw paints in, in the canvas's pixels, while its painters run. It returns null at other times, and when the canvas has another clip.

**Related calls**

`set_window_painter()`

### `riscos::set_paint_target()`

**Prototype**

```
void set_paint_target(PaintTarget *target);
```

**Use**

For printing. While a target is set, the painting calls draw to it, with the coordinates they were given, instead of to a window. `PaintTarget` has a virtual function for each painting call.

### `riscos::draw_window_work()`

**Prototype**

```
int draw_window_work(int32_t handle, const wimp_box &area, SkCanvas *c);
```

**Use**

Draws part of a window's work area onto `c`, as `wimp_redraw()` would. `area` is in work area coordinates. The background is not cleared. The painter last given to `wimp_redraw()` for the window is called with origin 0, 0, then the icons are drawn, with no caret. The caller sets `c`'s matrix: a pixel is 2 OS units, and y runs down from a screen 0 OS units high.

## Application notes

### A complete task

```
#include <string.h>
#include "riscos_wimp.h"

static void paint(void *ctx, int32_t ox, int32_t oy)
{
    (void)ctx;
    wimp_paint_rect(ox + 40, oy - 200, ox + 400, oy - 40, 0x0000FF00u);   /* red */
    wimp_paint_text(ox + 40, oy - 240, "Hello", 0, 0x00000000u);
}

int main(void)
{
    int32_t task, w;
    if (wimp_initialise("Example", &task)) return 1;
    wimp_window d;
    memset(&d, 0, sizeof d);
    d.vis = (wimp_box){200, 200, 800, 600};
    d.behind = -1;
    d.flags = (1u << 1) | (1u << 24) | (1u << 25) | (1u << 26) | (1u << 31);
    uint8_t col[8] = {7, 2, 7, 1, 3, 1, 12, 0};
    memcpy(d.colours, col, 8);
    d.extent = (wimp_box){0, -400, 600, 0};
    d.title_flags = 1 | (1u << 3) | (1u << 4);   /* text, centred */
    strcpy(d.title, "Example");
    if (wimp_create_window(&d, &w)) return 1;
    wimp_open o = {w, d.vis, 0, 0, -1};
    wimp_open_window(&o);
    for (;;) {
        wimp_event ev;
        if (wimp_poll(1u << WR_NULL, &ev)) break;
        switch (ev.e.reason) {
        case WR_REDRAW: wimp_redraw(&ev, paint, NULL); break;
        case WR_OPEN: wimp_open_window(&ev.e.u.open); break;
        case WR_CLOSE: goto done;
        case WR_MESSAGE:
        case WR_MESSAGE_RECORDED:
            if (ev.e.u.message.action == 0) goto done;   /* Message_Quit */
            break;
        }
    }
done:
    wimp_close_down();
    return 0;
}
```

The window flags are moveable, back icon, close icon, title bar and the new style, and the title flags are text, centred both ways. The painter's origin is the work area's (0, 0), its top left, so the work area lies below it.

### Traps

- Answer every `WR_OPEN` with `wimp_open_window()`. A window that is dragged is moved only when the task opens it.
- A late error names a handle that has been removed. Do not treat it as a fault in the program unless the program deleted the window itself.
- `wimp_start_task()` waits for the child's first poll, up to the timeouts in the chapter *wimpd*.
- A buffer given to `wimp_icon_buffer()` or `wimp_ram_fetch()` must outlive the arrangement.
- `wimp_read_palette()` returns a fixed table. Read the theme's colours through the look in C++.

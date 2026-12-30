# K03 libriscos: the Wimp client library

The Wimp client library is the task side of the ROSLIN Wimp. It is the part of [libriscos](../glossary.md#l) that every ROSLIN desktop program links in order to become a Wimp task of [wimpd](K01-wimpd.md). It keeps RISC OS's Wimp call names and meanings, but each task is an ordinary 64-bit Linux process. The library sends requests to wimpd over one Unix stream socket, takes events from a ring in shared memory, reads window, pointer, menu and icon bar state from wimpd's read-only mirror, and paints the task's windows into shared surfaces. A small second part, the control connection, lets tests and tools drive the desktop without being tasks.

## 1. Purpose

This document specifies the Wimp client library: what it does, the calls it offers, the services it needs, its data structures, its behaviour and its limits. It is written for a reader who knows Linux and C and who has not used RISC OS. Terms are explained where they first appear, or are defined in the [glossary](../glossary.md).

On RISC OS, the Wimp (the Window, Icon, Menu and Pointer system) is a part of the operating system that every desktop program calls through SWIs (system calls). On ROSLIN, the Wimp is split between a server and a library. wimpd owns the window stack, the input devices, the menus, the icon bar and the composed screen. The library described here owns everything that RISC OS keeps per task or that can be decided inside the task: the icons, the editing of writable icons, the button-type rules for clicks, the error box, the poll loop with its null events, and the drawing of the task's own work areas. This split lets most Wimp calls complete inside the task without a system call.

The main RISC OS terms used here are defined in the glossary: [task](../glossary.md#t), [icon](../glossary.md#i), [indirected](../glossary.md#i) icons and titles, the [caret](../glossary.md#c), [null events](../glossary.md#n), [poll words](../glossary.md#p), [recorded messages](../glossary.md#r), the [mirror](../glossary.md#m), the [event ring](../glossary.md#e), [surfaces](../glossary.md#s), [late errors](../glossary.md#l), the [outbox](../glossary.md#o), [kicks](../glossary.md#k), the [look](../glossary.md#l), [OS units](../glossary.md#o), the [work area](../glossary.md#w) and the window [furniture](../glossary.md#f). RISC OS names the three mouse buttons SELECT (left), MENU (middle) and ADJUST (right).

## 2. Scope and context

The library consists of these files:

| File | Role |
|---|---|
| `libriscos/wimp.cpp` | The whole task-side implementation: the client state, the per-window records, the outbox, the requests, the poll, surfaces, icons, menus, the error box, system variables and the Task Manager calls |
| `libriscos/riscos_wimp.h` | The public C interface (`extern "C"`), and the C++ `riscos::` namespace of hooks for engines and printing |
| `libriscos/riscos_stroke.h` | The calls for a program that draws as the pointer moves |
| `libriscos/riscos_unsaved.h`, `libriscos/unsaved.c` | The question about work that is not saved, and the rest of a quit |
| `libriscos/riscos_clip.h`, `libriscos/clip.c`, `libriscos/clipfmt.c` | The clipboard |
| `libriscos/riscos_taskmanager.h` | Declarations of the `taskmanager_*` calls that `libriscos/wimp.cpp` implements |
| `libriscos/ctl.cpp` | `riscos::ctl`, the control connection to wimpd for tests and tools |
| `libriscos/riscos_ctl.h` | The interface of `riscos::ctl`, with the text formats of its replies |

The `Makefile` puts `proto/wire.cpp`, `libriscos/wimp.cpp` and `libriscos/ctl.cpp` into each target's `lib.a`. The library is compiled as C++20 at `-O2`.

The wire format and the shared structures belong to [the Wimp protocol](K02-wimp-protocol.md). wimpd's side of every request belongs to [the wimpd specification](K01-wimpd.md). The register layer, which turns RISC OS's SWIs and 32-bit memory blocks into calls of this library, belongs to [the SWI layer](K05-swi-layer.md) and [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md). The drawing of icons, text and sprites belongs to [the look](K10-gfx-look.md).

```mermaid
flowchart LR
    Prog["ROSLIN program"]
    Swi["Register layer: swix"]
    Lib["Wimp client library"]
    Ctl["Control connection: riscos::ctl"]
    Tool["Test or tool"]
    Look["Look library"]
    Wimpd["wimpd"]
    Mirror["Mirror: read-only"]
    Ring["Event ring"]
    Surf["Window surfaces"]
    Prog -- "typed calls" --> Lib
    Swi -- "typed calls" --> Lib
    Lib -- "draws with" --> Look
    Lib -- "socket requests" --> Wimpd
    Wimpd -- "writes" --> Ring
    Wimpd -- "writes" --> Mirror
    Lib -- "reads" --> Ring
    Lib -- "reads" --> Mirror
    Lib -- "paints" --> Surf
    Wimpd -- "shows" --> Surf
    Tool --> Ctl
    Ctl -- "control requests" --> Wimpd
```

## 3. Responsibilities

The library has these responsibilities:

- It connects a program to wimpd as a task, maps the mirror and the event ring, and loads the look.
- It creates, deletes, opens, closes and nests windows, maps each window's surface, and keeps a local copy of each window's definition.
- It keeps every icon of the task's windows. wimpd never sees icons.
- It runs Wimp_Poll inside the task, gives events in the Wimp's order, and makes null events itself.
- It queues requests that need no answer and sends them in a batch before the task next waits.
- It reads window, pointer, caret and menu state from the mirror without locks.
- It resolves clicks and help requests to icons, and applies the Wimp's button-type rules.
- It edits writable icons as the Wimp does, and keeps the task's indirected buffers in step with them.
- It draws redraws into a surface's back buffer, calls the program's painter, and draws the icons and the caret.
- It offers painting primitives for use inside a painter, and sends them to a print target while printing.
- It passes menu trees to wimpd, adds submenus on request, and closes a menu tree after a choice unless the program opens it again.
- It manages icon bar icons, pointer shapes, pointer zones and the task's sprite pools.
- It sends Wimp messages, numbers them, and rewrites RISC OS file names in data-transfer messages into Linux paths for ROSLIN's own programs.
- It carries out memory data transfer (RAMFetch and RAMTransmit).
- It shows the Wimp's error box as a window of the task.
- It reads and writes system variables and lists tasks, also before Wimp_Initialise.
- It offers the Task Manager's calls and the Filter Manager's poll filters for the task's own poll.
- It paces null events for programs that spin on them.
- It detects that wimpd has gone and ends the task, or tells the program.
- Through the control connection, it lets tests and tools move the pointer, type keys, take screenshots and list windows and menus.

## 4. Requirements

Each requirement traces to a requirement of the [high-level design](../01-high-level-design.md#3-design-requirements) where one applies.

| Id | Requirement | Traces to |
|---|---|---|
| K03-R01 | `wimp_initialise()` shall return `WE_NO_TASK` when no wimpd answers on the socket named by `$ROSLIN_WIMPD`, or on `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) when that variable is unset. | HLD-R16 |
| K03-R02 | The library shall map the mirror read-only. | HLD-R02 |
| K03-R03 | The library shall read the mirror only under its sequence count, retrying a copy that a write overlapped. | HLD-R03 |
| K03-R04 | A task's icons shall be held only in that task's process. | HLD-R08 |
| K03-R05 | The library shall draw a window's work area, its icons and its caret in the task's own process, into the surface buffer that is not on show. | HLD-R08 |
| K03-R06 | `wimp_poll()` shall give a task its events in this order: kept and self-sent events, then the events of the ring in the order wimpd wrote them, then a redraw, then a poll word, then a click on an icon of button type 1, then a null event. | HLD-R09 |
| K03-R07 | When a null event is due and a request sent without waiting has not been answered, the library shall complete a `WD_SYNC` round trip before it gives the null. | HLD-R09 |
| K03-R08 | The library shall make every null event inside the task, without a request to wimpd. | HLD-R09 |
| K03-R09 | A request that needs no answer shall be queued in the outbox and sent before the task's next wait or replied request, or when the outbox holds more than 32768 bytes. | HLD-R05 |
| K03-R10 | An open, close, nested open, set extent, set title, force redraw, caret or message request shall be checked against the task's own windows before it is queued, so that a bad handle is reported by the call itself. | |
| K03-R11 | An error that wimpd reports for a request sent without waiting shall be given once to the program's error handler, or printed on standard error when there is no handler. | |
| K03-R12 | A click shall reach the task only when the button-type rules of RISC OS 5.30 for the icon or work area under the pointer let it through. | |
| K03-R13 | A key given while the caret is in a writable icon of button type 14 or 15 shall edit the icon's text when it is an editing key, and shall be given to the task otherwise. | |
| K03-R14 | After each poll the library shall copy text typed into a writable icon into the task's indirected buffer, and copy a buffer the task changed back into the icon. | |
| K03-R15 | A menu tree for which a choice was given shall be closed at the task's next poll unless the task opens the menu again before then. | |
| K03-R16 | A message's `my_ref` shall carry the sending task's handle in its top 12 bits. | |
| K03-R17 | A non-message event that a task sends to itself shall be given at its next poll without a request to wimpd. | |
| K03-R18 | `wimp_poll()` and `wimp_poll_idle()` shall rewrite a RISC OS file name in a DataSaveAck, DataLoad, DataLoadAck, DataOpen or PrintTypeOdd message into a Linux path before the program sees it. | |
| K03-R19 | The register layer's poll shall give a program written for RISC OS the file names of messages exactly as they were sent. | HLD-R14 |
| K03-R20 | A RAMTransmit for a buffer that the task offered with `wimp_ram_fetch()` shall have its bytes copied into that buffer before the task sees the message. | |
| K03-R21 | `wimp_report_error_ex()` shall return 1 for OK or Continue, 2 for Cancel or Quit, 99 for Describe, and 3 or more for the extra buttons. | |
| K03-R22 | System variables shall be read and written in wimpd, also by a program that has not called `wimp_initialise()`. | HLD-R13 |
| K03-R23 | A task that returns from 4 null events in a row, each within 500 us of being given it, shall be held to one null event per pacing interval when pacing is on. | |
| K03-R24 | A message or redraw shall reach a paced task as soon as it is in the task's ring. | HLD-R06 |
| K03-R25 | When wimpd goes, a task that has not registered `wimp_on_desktop_gone()` shall end with exit status 71. | HLD-R16 |
| K03-R26 | When wimpd goes, a task that has registered `wimp_on_desktop_gone()` shall have its handler called once, and every later call that needs wimpd shall return `WE_NO_TASK`. | HLD-R16 |
| K03-R27 | `wimp_request_busy` shall be non-zero while bytes to wimpd are part sent or a request is unanswered. | HLD-R04 |
| K03-R28 | The control connection shall work without `wimp_initialise()`, and shall reconnect once to a restarted wimpd before it reports `WE_NO_TASK`. | HLD-R12 |
| K03-R29 | A theme change or mode change message shall be acted on only when its sender is 0, which is wimpd. | |
| K03-R30 | The question about work that is not saved shall have the same words and buttons in every application: Return shall save, or cancel where nothing can be saved, and Escape shall always cancel. | `docs/UNSAVED.md` |
| K03-R31 | While that question is shown, Message_PreQuit shall be objected to. | `docs/UNSAVED.md` |
| K03-R33 | No task shall end at the desktop's shutdown before every task has agreed, and one answer of Cancel shall leave every task running with its work. | `docs/UNSAVED.md` |
| K03-R34 | A holder that uses `riscos_clip.h` shall answer a clipboard DataRequest in the first type of the request's list that it holds or can convert to, else in its own first type, and shall serve several requesters at once, each from its own copy. | `docs/CLIPBOARD.md` CB-R2, CB-R4 |
| K03-R35 | A paste through `riscos_clip.h` shall give the data in the first type of the requester's list it can be made into, whole (NULs included), up to 256 MB, by memory or else by a scrap file that only it named, which it removes. | `docs/CLIPBOARD.md` CB-R3, CB-R8 |
| K03-R36 | A secret offer shall not be answered after its life (90 s unless the program sets another), and no message, however malformed, shall make the clipboard library read or write outside its buffers. | `docs/CLIPBOARD.md` CB-R7, CB-R11 |
| K03-R32 | A quit that saves shall end the program only when every document is saved. A save that fails, or a save box put away, shall leave it running. | `docs/UNSAVED.md` |

## 5. Interfaces provided

Every C call returns 0 for success or a `WE_` error number from [the Wimp protocol](K02-wimp-protocol.md#5-interfaces-provided), unless it is listed as returning a value. Coordinates are in OS units: RISC OS's screen unit, with y counting upwards. A desktop pixel is 2 OS units. Window handles and task handles are wimpd's.

### 5.1 Joining and leaving the desktop

| Call | Meaning |
|---|---|
| `wimp_initialise(name)` | Makes the program a task and returns its handle. It returns `WE_BAD_REQUEST` if the program is already a task, `WE_NO_TASK` if no wimpd answers or the reply lacks the mirror, and `WE_NO_ROOM` if the event ring cannot be mapped |
| `wimp_close_down()` | Sends `WD_CLOSEDOWN`, unmaps the ring and every surface, and closes the socket |
| `wimp_start_task(command, child)` | Asks wimpd to start a program as a new task, as Wimp_StartTask does, and waits for the reply. It stores the new task's handle in `*child` when the reply carries one |
| `wimp_is_task()`, `wimp_current_task()`, `wimp_task_name()` | Report whether the program is a task, its handle, and the name it gave. The name is `""` before the program is a task |

### 5.2 Windows

| Call | Meaning |
|---|---|
| `wimp_create_window()` | Creates a window and waits for wimpd's reply, which carries the window's surface descriptor. It returns `WE_NO_ROOM` if the surface cannot be mapped |
| `wimp_delete_window()` | Deletes a window and waits for the reply |
| `wimp_open_window()`, `wimp_close_window()` | Open and close a window. They are sent without waiting, after a local check of the handle |
| `wimp_open_window_nested()`, `wimp_open_window_nested_flags()` | Open a window as a child of another. The links are two bits for each edge: x0 in bits 16 and 17, y0 in bits 18 and 19, x1 in bits 20 and 21, y1 in bits 22 and 23. When bit 0 of the links is set, the flags are set too, keeping status bits 16 to 21. A parent of -1 or 0 makes the window a top-level window. The call returns `WE_BAD_PARENT` when the parent is the window itself or is not a known window |
| `wimp_set_extent()`, `wimp_set_title()`, `wimp_title_buffer()` | Change the work area extent and the title. A title can be held in the program's own buffer |
| `wimp_force_redraw()` | Marks an area for redraw. Handle -1 means the whole screen, and also re-reads indirected titles first. It is allowed on other tasks' windows |
| `wimp_set_auto_redraw()` | Makes the library answer the window's redraws itself, with no painter |
| `wimp_private()` | Makes a window private, or no longer so. While a private window is open no picture of the screen can be taken (`docs/CAPTURE.md` 3.1) |

### 5.3 Icons

Icons are kept by the library alone. A deleted icon is marked `IF_DELETED`, and its number is reused by the next icon created in that window. Deleting an icon, moving it, changing its state and changing its text each queue a `WD_FORCE_REDRAW` of the icon's box, and moving an icon queues one for its old box and one for its new. Creating an icon queues no redraw.

| Call | Meaning |
|---|---|
| `wimp_create_icon()`, `wimp_delete_icon()`, `wimp_resize_icon()` | Make, remove and move an icon |
| `wimp_set_icon_state()`, `wimp_get_icon_state()` | Change flags by a clear-and-toggle pair, and read the icon |
| `wimp_set_icon_text()` | Replace the icon's text |
| `wimp_icon_buffer()` | Ties an icon to a buffer in the program's memory, as RISC OS's indirected icons are |
| `wimp_which_icon()` | Lists the icons whose flags match a mask and value |

### 5.4 The poll

| Call | Meaning |
|---|---|
| `wimp_poll(mask, ev)` | The same as `wimp_poll_idle(mask, ev, 0)` |
| `wimp_poll_idle(mask, ev, ms)` | Waits for an event, giving a null no sooner than `ms` milliseconds from the call. It rewrites file names in messages into Linux paths |
| `wimp_poll_given(...)` | The poll without the file-name rewriting. The register layer uses it |
| `wimp_draw_due(draw, ctx)` | Gives `draw` each redraw that is due, once wimpd has done what was asked before, and takes no other event. A redraw that `draw` answers 0 to is given by the next poll. It does at most 64. For a program that has long work to do before it polls |
| `wimp_message_names_file(action)` | True for message actions 2 to 5 (DataSaveAck, DataLoad, DataLoadAck and DataOpen) and `0x80145` (PrintTypeOdd) |
| `wimp_poll_word()` | Registers a poll word: a word that makes the poll return reason 13 when non-zero, with an optional descriptor and callback |
| `wimp_pace_nulls()`, `wimp_null_counts()`, `wimp_bench_null_polls(n)` | Turn null pacing on or off, report the counts of nulls given and held, and time `n` null polls |
| `wimp_register_pre_filter()`, `wimp_register_post_filter()` and their `deregister` calls | Filters on the task's own poll. Deregistering a filter that is not registered returns `WE_BAD_HANDLE` |
| `wimp_set_error_handler()`, `wimp_sync()` | Set the handler for late errors, and wait until wimpd has handled everything sent. `wimp_sync()` returns the request's error, or else the first late error |
| `wimp_on_desktop_gone()` | Registers a function to call when wimpd goes, in place of ending the task |
| `wimp_track_pointer()`, `wimp_trail_next()`, `wimp_trail_read()` | For a program that draws as the pointer moves (`libriscos/riscos_stroke.h`): a null event as soon as the pointer has moved, but not within 2 ms of the last, and every place the pointer has been, of which wimpd keeps the last 512 |
| `wimp_server_pid()` | The process number of the wimpd the task is on, or 0 |
| `wimp_error_message(err)` | The text of an error number |

### 5.5 Redraw and painting

`wimp_redraw()` handles a redraw event. It calls the window's painter with the screen position, in OS units, of the work area's origin. Inside a painter, the program draws with `wimp_paint_rect()`, `wimp_paint_line()`, `wimp_paint_triangle()`, `wimp_paint_circle()`, `wimp_paint_text()`, `wimp_paint_sprite()`, `wimp_paint_sprite_in()` (in the middle of a box, as large as it can be there) and `wimp_paint_pixels()`. `wimp_paint_text_utf8()` draws UTF-8 text. Colours are written `&BBGGRR00`. A rectangle excludes its x1 and y1 edges.

### 5.6 State from the mirror

| Call | Meaning |
|---|---|
| `wimp_get_window_state()` | The visible area, the scroll offsets, the handle of the window in front of it (-1 at the front), the flags and whether it is open. Bit 16 of the flags comes from the mirror. The library sets bit 17 when the window is in the stack and no top-level window in front of it overlaps its outline, and bit 20 when it is in the stack and it, or a window nested in it, has the input focus |
| `wimp_get_window_outline()` | The window's outline, including its furniture |
| `wimp_get_window_info()` | The local definition, with the live visible area, scroll offsets, window in front, flags and extent laid over it. It returns `WE_BAD_HANDLE` for a window of another task |
| `wimp_get_pointer_info()` | The pointer's position, buttons, window and icon |
| `wimp_get_caret_position()`, `wimp_get_caret()` | Where the caret is |
| `wimp_get_menu_state()` | The path of selected items in the open menu tree, when this task owns it |
| `wimp_get_furniture()` | An estimate of the furniture's sizes |
| `wimp_screen_size()`, `wimp_read_palette()`, `wimp_mirror()` | The screen size (before the program is a task the library asks wimpd for the mode), a fixed Wimp palette, and a pointer to the mirror |
| `wimp_mirror_copy()`, `riscos::Mirror` | A whole copy of the mirror, taken under its sequence count |
| `wimp_iconbar_top()` | The top of the icon bar's strip, in OS units from the screen's foot |
| `wimp_last_release()` | Where the buttons were last let go over a window's work area, and a count of the releases seen |

### 5.7 Caret, keys and messages

| Call | Meaning |
|---|---|
| `wimp_set_caret_position()`, `wimp_set_caret_position_at()` | Place the caret. Handle -1 turns the caret off. Other tasks' windows are allowed |
| `wimp_caret_near()` | Puts the caret in a writable icon of the task's, at the character nearest to a place on the screen |
| `wimp_process_key()` | Passes a key the task did not use on to the hot-key windows |
| `wimp_keyboard()`, `wimp_keyboard_country()` | The keyboard's layout and choices (`WD_KEYBOARD`), and the layout as RISC OS's country number |
| `wimp_take_characters()`, `wimp_key_character()` | Ask for the characters that RISC OS's Latin-1 lacks, which then come in Key_Pressed as `WK_CHAR` and the code point; and the code point a key code types, or 0 |
| `wimp_send_message()` | Sends an event to a task (handle 0 broadcasts). Reasons 17, 18 and 19 are messages. Reasons 2 to 16 may be sent only to the task itself, and any other reason gives `WE_BAD_REQUEST` |
| `wimp_send_message_to_window()`, `wimp_send_message_to()` | Send to a window's owner, to an icon bar icon's owner (window -2), or to a menu level |

### 5.8 Menus

| Call | Meaning |
|---|---|
| `wimp_create_menu(menu, x, y)` | Opens a menu tree. `NULL` or `WIMP_CLOSE_MENU` closes the tree |
| `wimp_create_sub_menu()` | Opens a submenu, also one that is not in the tree yet |
| `wimp_create_sub_window()`, `wimp_create_menu_window()` | Open a window as a submenu or as a whole menu (a dialogue box) |
| `wimp_menu_warning_sub()` | The menu block named by a MenuWarning message |
| `wimp_menu_height()`, `wimp_menu_chosen_with_adjust()` | The height of a menu, and whether the last choice was made with ADJUST |

### 5.9 Icon bar, pointer and drags

| Call | Meaning |
|---|---|
| `wimp_iconbar_create()`, `wimp_iconbar_delete()`, `wimp_iconbar_set()`, `wimp_iconbar_animate()` | Icon bar icons. Side -1 is the right, -2 the left |
| `wimp_iconbar_create_icon()`, `wimp_iconbar_set_icon()` | The same from a RISC OS icon block. Positions -1, -7 and -8 go on the right, and -2, -5 and -6 on the left. Positions -3 and -4 go on the side of the icon named by `beside`, judged by whether its `box.x0` is less than half the screen width, and on the right when that icon is not found. Any other position gives `WE_BAD_REQUEST`. For an indirected text-and-sprite icon the sprite is named by the `S` command of the validation string. Otherwise it is named by the icon's text |
| `wimp_set_pointer_shape()`, `wimp_move_pointer()` | Set the pointer's shape and move the pointer. The sprite name must be shorter than 16 bytes and the active point must be 0 to 63 pixels on each axis, or the call returns `WE_BAD_REQUEST` |
| `wimp_drag_box()`, `wimp_auto_scroll()` | Start a drag and start or stop auto-scrolling |
| `dragasprite_start()`, `dragasprite_stop()`, `wimp_solid_drags()` | Drag a sprite. If the sprite is unknown or too big, a type 5 drag box is used instead. `wimp_solid_drags()` is false when `Wimp$SolidDrags` is `0` |

### 5.10 Sprites and fonts

`wimp_icon_sprites()` loads a sprite file into the pool, as `*IconSprites` does. `wimp_area_sprites()` and `wimp_pool_area()` add the task's own sprite areas. `wimp_sprite_size()`, `wimp_sprite_pixels()`, `wimp_text_width()`, `wimp_font_find()` and `wimp_font_width()` measure and fetch sprites and fonts in the task's look. `wimp_text_width_utf8()`, `wimp_font_width_utf8()` and `wimp_font_glyphs_utf8()` do the same for UTF-8 text. A character that the font lacks is drawn from Sidney or Selwyn, as a drawn line or block, or as a hollow box; `wimp_use_font_set(1)` has the system's own font set tried before the box.

### 5.11 Data transfer, errors, variables and services

| Call | Meaning |
|---|---|
| `wimp_ram_fetch()`, `wimp_ram_transmit()`, `wimp_transfer_block()` | Memory data transfer with numbered buffers |
| `wimp_report_error()`, `wimp_report_error_ex()` | The error box. `wimp_report_error()` passes only flag bits 0 to 7 and no extra buttons. With `wimp_report_error_ex()`, the flag `WIMP_RE_DESCRIBE` (bit 23) adds a Describe button, whose answer is `WIMP_RE_DESCRIBED` (99), `WIMP_RE_QUIT` (bit 22) renames Cancel as Quit, and a comma-separated list adds extra buttons |
| `os_set_var()`, `os_set_var_number()`, `os_read_var()`, `os_enum_vars()` | System variables |
| `os_kernel_var()` | The five variables that RISC OS's kernel works out at each reading: `Sys$Time`, `Sys$Date`, `Sys$Year`, `Sys$ReturnCode` and `Sys$RCLimit` |
| `os_obey_dir()`, `os_obey_dir_now()`, `os_obey_dir_env()` | The process's own `Obey$Dir`, and handing it to a child |
| `wimp_set_theme()`, `wimp_set_look()`, `wimp_set_blank()`, `wimp_set_backdrop()`, `wimp_set_backdrop_laid()`, `wimp_set_moving()`, `wimp_hourglass()`, `wimp_screen_modes()`, `wimp_screen_depth()`, `wimp_night_light()`, `wimp_lens()`, `wimp_lens_pick()`, `wimp_gpu_layer()` | Desktop-wide settings and services. Each is a round-trip request |
| `taskmanager_enumerate_tasks()`, `taskmanager_task_name_from_handle()`, `taskmanager_shutdown()`, `taskmanager_shutdown_complete()` | The Task Manager module's calls. `taskmanager_shutdown()` returns `WE_AMBIGUOUS` when more than one of the exit, restart and power-off flags is set, and otherwise sends the shutdown message to the task named `Task Manager`. `taskmanager_shutdown_complete()` sends `WD_SHUTDOWN` |
| `taskmanager_read_stats()` | The desktop's figures and each task's (`WD_STATS`, `docs/PERFMON.md` 5.3) |

### 5.12 C++ hooks

The `riscos::` namespace in `libriscos/riscos_wimp.h` serves [ROSAPPS engines](K14-rosapps.md) and [printing](K19-printing.md):

- `paint_canvas()` and `paint_look()` give a painter the Skia canvas and the look.
- `set_window_painter()` adds a painter that runs before the program's own painter, and a function called when a redraw is done.
- `set_window_coverer()` gives a function that says whether that painter covers every pixel of a given box with opaque ones. The library then does not paint the background under them.
- `PaintTarget` and `set_paint_target()` send the painting primitives to another target while a page is printed.
- `draw_window_work()` draws a window's work area off-screen with its last painter, with no background and no caret.

### 5.13 The busy flag

`wimp_request_busy` is an `extern "C" volatile int`. It is non-zero while `flush()` is sending the outbox or while `request()` is sending a request or waiting for its reply. The fault handler in `libriscos/lowmem.c` reads it and, when it is set, ends the program without an error box, because the box's own requests would corrupt the half-sent stream.

### 5.14 The control connection

`riscos::ctl` (`libriscos/riscos_ctl.h`) talks to wimpd with control requests, numbered from 100. The caller need not be a task, and receives no events. wimpd refuses every control request with `WE_NO_CONTROL` unless it was started with `--control`.

| Call | Meaning |
|---|---|
| `connect()` | Opens the connection to `$ROSLIN_WIMPD`, or to `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) when that variable is unset. It returns true if the connection is open |
| `pointer(x, y, buttons)` | Moves the pointer with the buttons given |
| `click(x, y, buttons)` | A press, then a release |
| `drag(x0, y0, x1, y1, buttons, steps)` | A press, `steps` moves (8 by default) along the line, then a release |
| `key(code)`, `modifiers(mods)` | Types a key, and holds Shift, Ctrl or Alt from then on |
| `hold(internal_key, down)` | Holds a key down or lets it go by its internal key number, without typing |
| `rawkey(code, value)` | A keyboard's own key by Linux's code: 1 pressed, 0 let go, 2 repeated |
| `scroll(dx, dy)` | Scrolls the window under the pointer as a wheel does. Positive `dy` is up |
| `shot(png)`, `theme(name)`, `stats()`, `quit()` | A screenshot to a PNG file, a theme change, wimpd's statistics as text, and a request for wimpd to end |
| `menus()`, `titles()`, `windows(err)` | The open menus and windows as text, in the formats below |
| `iconbar(err)` | The icon bar's icons as text, in the format below |
| `window(handle, op)` | Asks a window's owner to bring it to the front (op 1) or to close it (op 2) |
| `frames(handle, count, at_us)` | How many frames of a window wimpd has shown, and when the last was. With two more arguments, when a redraw of it was last asked for and handed out |
| `lock(op, helper, err)` | Locks the screen (op 1) or only asks (op 0), and gives the lock's state as text |

The text replies have these forms. Coordinates are screen OS units.

| Reply | Lines |
|---|---|
| `menus()` | `task T levels N`, then for each level `level L node N box x0 y0 x1 y1 title T` or `level L dialogue H`, then its items as `item L K y y0 y1 arrow AX flags F sub S window W shaded 0\|1 text T` |
| `titles()` | `window H task T title ...`, front first |
| `windows()` | `window H task T box X0 Y0 X1 Y1 scroll SX SY flags F parent P caret C name N title ...`, front first. P is 0 for no parent. C is 1 if the caret is in the window. N is the task's name with `_` for each space |
| `iconbar()` | `icon H task T box X0 Y0 X1 Y1 name N`, left to right |

## 6. Interfaces required

| From | What the library uses |
|---|---|
| [wimpd](K01-wimpd.md) | The Unix socket, on which wimpd answers requests in order. wimpd writes the ring and the mirror, makes surfaces, and owns menus, the icon bar, drags, variables and tasks |
| [The Wimp protocol](K02-wimp-protocol.md) | The packet header `wd_hdr`, the `WD_` request types, `WD_VERSION` (8), `WD_NOREPLY`, `WD_REPLY` (`0x8000`), `WD_KICK` (50), `WD_MAX_PACKET` (65536 bytes), the ring `wd_ring`, the surface header `wd_surface`, the mirror `wd_mirror`, and the helpers in `proto/wire.cpp` |
| [The look](K10-gfx-look.md) | `rolook::Look`: loading a theme, drawing a work area and its icons, building menus, measuring text, finding fonts, and the sprite pool. Also the `rolook::IF_*` and `WF_*` flags and `rosprite::Sprite` |
| [The OS layer](K04-libriscos-os.md) | `ro_host_file()`, which turns a RISC OS file name into a Linux path |
| [The SWI layer](K05-swi-layer.md) | `swix_clean32`, set by `libriscos/lowmem.c` for programs written for RISC OS, and the fault handler that reads `wimp_request_busy` |
| Skia | `SkCanvas::MakeRasterDirect`, `SkRegion` and `SkImage::readPixels`, on N32 premultiplied pixels |
| Linux or macOS | `AF_UNIX` stream sockets with `SCM_RIGHTS`, `mmap` with `MAP_SHARED`, `poll(2)`, `ioctl(FIONREAD)`, `MSG_NOSIGNAL` (or `SO_NOSIGPIPE` on macOS), `sched_setaffinity`, `CLOCK_MONOTONIC`, and the resident set size from `/proc/<pid>/status` (or `proc_pidinfo` on macOS) |
| faultid | `faultid_install(name)`, called by `wimp_initialise()`, so that a fault writes the program's build ID and the faulting offset |

`proto/wire.cpp` gives the library `socket_path()` (`$ROSLIN_WIMPD`, else `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`)), `connect_to()`, packet send and receive with descriptors, `shm_make()` and `shm_map()` for shared memory, `pin_desktop_cpu()` and `now_us()`.

## 7. Data structures

### 7.1 The client state

All of a process's Wimp state is one global structure, `C`, of type `Client` (`libriscos/wimp.cpp`). There is one per process. Its fields fall into these groups:

| Group | Fields |
|---|---|
| Connection | `sock`, `seq`, `task`, `name`, `gone`, `closing`, `gone_looked`, `gone_fn`, `gone_ctx` |
| Screen | `sw`, `sh` (the screen size), `uw`, `uh` (the surface size) |
| Shared memory | `mirror`, `mirror_size`, `ring`, `redraw_seen` |
| Look | `theme`, the look paths, `look`, `look_loaded`, `icon_sprite_files` and their pixel count, `own_areas`, `pool_slots`, `canvas` |
| Windows | `wins` (a map from window handle to `LocalWin`), `rects`, `caret_w`, `caret_x`, `caret_y`, `caret_h` |
| Requests | `outbox`, `zones_dirty`, `unsynced`, `unanswered`, `errors_seen`, `error_fn`, `error_ctx`, `in_error_fn` |
| Events | `given_recorded`, `polled`, `kept`, `self_sent`, `gain_first`, `skip_gain`, `key_chain`, `key_caret`, `menu_kept`, `menu_chosen`, `next_ref` |
| Transfers | `ram_bufs`, `next_buf` |
| Error box | `error_win` |
| Poll words | `words` |
| Pacing | `pace`, `after_null`, `null_given`, `pace_us`, `pace_read`, `quick_nulls`, `nulls`, `nulls_paced`, `track`, `track_seen` |
| Hooks | `win_paint`, `win_done`, `win_covers`, `target` |

### 7.2 LocalWin

`LocalWin` is the task's record of one of its windows.

| Field | Meaning |
|---|---|
| `def` | The window's definition (`wd_window`), with the visible area and scroll offsets of the last redraw |
| `px`, `size` | The mapped surface and its length |
| `stale[2]` | For each buffer, the region (`SkRegion`) that it lacks of the newest frame |
| `frames` | The count of frames drawn |
| `icons` | The window's icons (`wimp_icon`), indexed by icon number |
| `caret_icon`, `caret_index`, `lost` | The icon holding the caret (-1 for none), the caret's index in its text, and whether the caret was lost |
| `paint`, `paint_ctx` | The painter last given to `wimp_redraw()` |
| `zones` | The pointer zones last sent to wimpd |
| `pressed_icon`, `pressed_dragged` | The icon pressed with SELECT or ADJUST, for button types 4 and 7, until its release |
| `bufs` | Indirected buffers: a map from icon number to the buffer's address, its size, and the text last synchronised |
| `title_buf`, `title_size` | An indirected title |
| `auto_redraw` | Whether the library answers redraws itself |

### 7.3 Blocks of the public interface

| Block | Fields |
|---|---|
| `wimp_icon` | `box` (work area OS units), `flags` (the Wimp's icon flags), `text[256]`, `validation[128]` |
| `wimp_event` | An event `wd_event` (a reason and a 256-byte union), and `rects`, a pointer to the redraw rectangles. `rects` is valid until the next poll |
| `wimp_state` | `handle`, `vis`, `scx`, `scy`, `behind`, `flags`, `open` |
| `wimp_pointer` | `x`, `y`, `buttons`, `handle`, `icon` |
| `wimp_caret` | `handle`, `icon`, `x`, `y`, `height`, `index` |
| `wimp_autoscroll` | `handle`, the pause zones, `pause`, the routine |
| `wimp_menu` | `title[16]`, `width`, `height` and `gap` (the Style Guide's 0, 44 and 0), `nitems`, `items` |
| `wimp_menu_item` | `flags` (1 tick, 2 dotted line after, 4 writable, 8 MenuWarning), `sub`, `sub_window`, `icon_flags` (bit 22 shaded), `text[64]`, `buffer`, `buffer_size`, `validation` |

### 7.4 File statics

| Static | Meaning |
|---|---|
| `menu_nodes` | The flattened menu tree last opened |
| `menu_gen` | A generation count, so that typed text from an older tree is dropped |
| `menu_items_sent` | The number of items wimpd holds, which is the base of a `WD_MENU_ADD` |
| `pre_filters`, `post_filters` | Lists of a function and a context |
| `in_filter` | A guard, so that a poll made inside a filter is not filtered |
| `vsock` | The private connection for variables before the task exists |
| `sock`, `seq` in `libriscos/ctl.cpp` | The control connection and its sequence number |

### 7.5 Shared structures used

These structures are owned by [the Wimp protocol](K02-wimp-protocol.md#7-data-structures). The library uses them as follows:

- **The event ring** (`wd_ring`) holds `head`, `tail`, `sleeping`, `redraw_seq`, `size`, `errors`, `entry_tail`, sixteen late-error slots, and 256 KiB of data. A record is a 32-bit length, a multiple of 4, followed by a `wd_event`. A record may wrap round the end of the data.
- **A surface** (`wd_surface`) has a 4096-byte header with a `state` word, two buffer descriptions `buf[2]` of `w`, `h`, `frame` and `stride`, a `shown` word, and two damage records `damage[2]` of `box` and `base`. Bit 0 of `state` is the buffer on show (the front buffer). Bit 1 is `WD_SURF_PENDING`, which says the other buffer holds a new frame.
- **The mirror** (`wd_mirror`) holds up to 256 windows, the window stack, the pointer, the focus, up to 8 menu levels, up to 64 icon bar icons, the theme, the user's look and the keys held.

## 8. Behaviour

### 8.1 Becoming a task

`wimp_initialise()` takes these steps:

1. It returns `WE_BAD_REQUEST` if the socket is already open. Otherwise it clears `gone`.
2. It calls `faultid_install(name)` and then `wire::pin_desktop_cpu()`, which pins the thread to `$ROSLIN_DESKTOP_CPU` on Linux.
3. It connects to `wire::socket_path()`. If this fails, it returns `WE_NO_TASK`.
4. It sends `WD_INITIALISE` with `WD_VERSION` (8), the start token read from `$ROSLIN_START_TOKEN` (0 if unset), and the name in 64 bytes, and waits. The reply carries the task handle, the screen size, the mirror's size, the theme name, the surface size and the mirror's descriptor. If wimpd reports an error, the call returns it. If the reply is too short or carries no descriptor, the call returns `WE_NO_TASK`.
5. It maps the mirror read-only. The surface size is the reply's, or the screen size when the reply gives 0.
6. It sets the look's paths to `Themes`, `Wimp` and `Fonts` under `$ROSLIN_RES` (by default `res`). It loads the look, applies the user's overrides from the mirror when the mirror is long enough to hold them, and reloads any icon sprite files, own areas and pool slots.
7. It sends `WD_OPEN_RING` and receives the ring's descriptor. It maps the ring read-write. If this fails, it returns `WE_NO_ROOM`.
8. It returns the task handle.

```mermaid
sequenceDiagram
    participant P as Program
    participant L as Library
    participant W as wimpd
    P->>L: wimp_initialise(name)
    L->>W: connect to the socket
    L->>W: WD_INITIALISE version 8, token, name
    W-->>L: task, screen, surface size, mirror fd
    L->>L: map the mirror read-only
    L->>L: load the look from ROSLIN_RES
    L->>W: WD_OPEN_RING
    W-->>L: ring fd
    L->>L: map the ring read-write
    L-->>P: task handle
    P->>L: first wimp_poll()
    L->>W: WD_POLLED first=1
```

The first poll sends `WD_POLLED` with `first` set. This releases a parent that is waiting in Wimp_StartTask for the child to start.

The task's lifecycle has these states:

```mermaid
stateDiagram-v2
    [*] --> NotATask
    NotATask --> Task : WD_INITIALISE and WD_OPEN_RING
    Task --> NotATask : wimp_close_down()
    Task --> Exited : wimpd gone, no handler
    Task --> Gone : wimpd gone, handler registered
    Gone --> NotATask : wimp_close_down()
    Exited --> [*]
```

While the program is not a task, the socket is -1. Variable, IconSprites and task-list requests then use a private connection. `wimp_close_down()` resets `gone` and `closing`.

### 8.2 Requests

A request either waits for its reply or is queued in the outbox.

1. `send_later()` appends a header (length, type, the next sequence number, `WD_NOREPLY`) and the body to the outbox. It sets `unsynced` for open, nested open, close, set-extent and set-caret requests, as `wimp_create_menu_window()` does too, because they change what the mirror says. It sets `unanswered` for every type except `WD_POLLED`. It flushes when the outbox holds more than 32768 bytes.
2. `flush()` first sends any changed pointer zones, then sends the whole outbox, retrying on `EINTR`. A failure clears the outbox and calls `desktop_gone()`.
3. `request()` flushes, then sends its own packet, with descriptors if any. It reads packets, skipping kicks, until the reply comes. It then clears `unanswered`, because wimpd handles a task's requests in order. A reply whose sequence number or type does not match gives `WE_BAD_REQUEST`. It returns the reply's error, with the body and a received descriptor if the caller asked for them.
4. `sync_mirror()` sends `WD_SYNC` only when `unsynced` is set. Every call that reads the mirror calls it first, so that the answer reflects the task's own queued requests.

These requests are sent without waiting: open window, close window, force redraw, set extent, set title, set caret, send message, redraw done, polled, open nested, process key, pointer zones, private, track, the type 0 drag box of `dragasprite_stop()`, and the empty menu tree that closes a menu after a choice. Every other request waits for its reply.

Before a request is queued without waiting, `check_window()` checks the handle. It returns 0 for a window of the task, and `WE_NOT_OWNER` for another task's window. Force redraw, caret and message calls accept another task's window and get 0. Any other handle gives `WE_BAD_HANDLE`.

### 8.3 The poll

`poll_raw()` is the heart of the poll. It takes these steps:

1. If the last poll gave a null, it counts a quick null when the task came back within 500 us, and otherwise resets the count.
2. If a recorded message was given last time, or this is the first poll, it queues `WD_POLLED` with the message's reference and the first-poll flag. The polls that an error box makes do not count as the task's, so a message given before the box is not reported by them.
3. It flushes the outbox, then stores the ring's tail in `entry_tail`. wimpd gives the next key only after the task has published this, as a keyboard buffer would.
4. If a menu choice was given and the menu was not opened again, it queues an empty `WD_CREATE_MENU` to close the tree.
5. It gives kept events first, unless an error box is up, and then self-sent events. Kept events are those that arrived for other windows while the task's error box was up. A self-sent event whose reason the mask excludes is dropped.
6. It works out when a null is due from the idle time. With pacing on, no idle time, nulls not masked and at least 4 quick nulls, the null is due one pacing interval after the last null.
7. It enters a loop. Each pass first gives any late errors to the handler. It then takes ring records in order:
    - Typed text for writable menu items goes into the menu's buffers and is not shown to the task.
    - In a Lose_Caret or Gain_Caret for a window whose caret is in an icon, the library writes the local caret icon and index into the event. It records whether the caret is lost, and redraws the caret icon.
    - A recorded message that the mask excludes is passed on at once with `WD_POLLED`.
    - A key may be used by the writable icon with the caret (see [writable icon editing](#86-writable-icon-editing)). Otherwise the library fills in the icon and index from the local caret, and remembers the key for Wimp_ProcessKey.
    - A Gain_Caret that the library already gave before a click is dropped.
    - The local fix-ups of [section 8.5](#85-local-fix-ups-and-click-rules) are applied, and the button-type rules may swallow a click.
    - If a click placed the caret in a new window, Gain_Caret is given first and the click is kept for the next poll.
    - A menu choice sets `menu_chosen` and records whether the tree was kept open, which happens when the choice was made with ADJUST or MENU.
8. If the ring's `redraw_seq` differs from the value last seen, it sends `WD_POLL` and waits. A redraw reply carries its rectangles after the event, and the poll gives it. Any other reply records the sequence as seen, and the loop goes on.
9. It runs the poll words' descriptors, at most 64 rounds. If a word is non-zero and reason 13 is not masked, it gives reason 13.
10. If clicks are not masked and the mirror puts the pointer over the work area of this task's window, on an unshaded icon of button type 1 (always), it gives a click with buttons 0.
11. When a null is due but requests sent without waiting are unanswered, it sends `WD_SYNC` first, so that events those requests cause come before the null.
12. To give a null, it checks at most every 100 ms whether wimpd has gone, then returns reason 0 and updates the null counts.
13. Otherwise it sleeps. It sets the ring's `sleeping` word to 1, then looks at `head` and `redraw_seq` again, and stops sleeping if either changed. It then calls `poll()` on the socket and the poll words' descriptors, with a timeout up to the time the null is due. On a kick it reads the packet. If the read fails, it calls `desktop_gone()`.

```mermaid
flowchart TD
    Entry["Poll entry: flush, publish entry_tail"]
    Kept["Kept and self-sent events"]
    Ring["Ring records"]
    Redraw["Redraw by WD_POLL"]
    Words["Poll words"]
    Always["Button type 1 click"]
    Null["Null event"]
    Sleep["Sleep on socket and fds"]
    Entry --> Kept
    Kept -- "none" --> Ring
    Ring -- "none" --> Redraw
    Redraw -- "none" --> Words
    Words -- "none" --> Always
    Always -- "none" --> Null
    Null -- "not due" --> Sleep
    Sleep -- "woken" --> Ring
```

Three layers sit above `poll_raw()`:

1. `poll_filtered()` runs each pre-filter, which may change the mask and the idle time, then calls `poll_raw()`, then offers the event to each post-filter. A post-filter that claims the event drops it. A null that only the filters wanted is dropped. A poll made inside a filter is not filtered.
2. `wimp_poll_given()` answers redraws of auto-redraw windows itself and goes on polling. After the event, `buffers_after_poll()` brings indirected writable buffers into step.
3. `wimp_poll_idle()` calls `linux_names()`. For messages 2 to 5 and `0x80145` whose size is 48 to 256 bytes and whose file name, at data offset 24, does not start with `/`, it replaces the name with the Linux path from `ro_host_file()`, using the file type at data offset 20. A message that comes back as an acknowledgement (reason 19) is treated in the same way. It sets the size to `(44 + n + 1 + 3) & ~3`, where n is the length of the new name.

The register layer calls `wimp_poll_given()` with pacing on for Wimp_Poll and off for Wimp_PollIdle. A RISC OS program therefore sees file names as they were sent.

### 8.4 Null pacing

Some programs written for RISC OS poll for null events in a tight loop and do nothing with them. On RISC OS this cost little, because no other task was waiting. On ROSLIN it would spin a processor. The library paces such a task:

- A null is quick when the task polls again within 500 us of being given it.
- After 4 quick nulls in a row, the next null is held until one pacing interval after the last.
- The interval is 5 ms by default. The system variable `Wimp$NullPace` sets it in milliseconds, or as `<n>Hz`. A value of 0 turns pacing off. A value above 1000 ms is clamped to 1 s. The variable is read again at most every 500 ms.
- A task that works for 500 us or more in each null is never held.
- Pacing delays only the null. A message, a redraw or any other ring event wakes the task at once.

### 8.5 Local fix-ups and click rules

`finish_event()` adjusts an event before the task sees it:

| Event | Fix-up |
|---|---|
| RAMTransmit for one of the task's buffers | Pulls the bytes into the buffer with repeated `WD_TRANSFER_TAKE`, and sets data word 1 to the number of bytes received |
| RAMFetch returned as an acknowledgement | Forgets the buffer |
| Redraw | Stores the visible area and scroll offsets in the window's definition |
| Click | Finds the icon under the pointer from the mirror's visible area and scroll offsets, trying the highest-numbered icon first. A press of SELECT or ADJUST on a writable icon places the caret at the nearest character. If the focus was elsewhere, Gain_Caret is to be given first |
| HelpRequest (`0x502`) with icon -1 over a window of the task | Fills in the icon under the pointer |
| Theme changed (`0x53D00`) from sender 0 | Reloads the look with the new theme name |
| Message_ModeChange (`0x400C1`) from sender 0 | Takes the new screen size if it fits within the surface size |

Each icon, and each window's work area, has a button type: a number from 0 to 15 that says which mouse actions reach the task and how. wimpd reports a single click as the button value times 256, a double click as the button value, and a drag as the button value times 16. A release has bit `0x10000` set and an auto-repeat has bit `0x20000` set. `click_as_type()` then applies the button type: bits 12 to 15 of the icon's flags, or of the window's work area flags when no icon is hit. A work area of type 15 counts as type 10.

| Case | Rule |
|---|---|
| Auto-repeat | Given only for type 2 on an icon that is not shaded |
| Release | Given only for types 4 and 7. It deselects a type 4 icon always, and a type 7 icon unless it was dragged, when the release is on the same unshaded icon |
| MENU button | Always given |
| Drag | Given for types 6, 7, 8, 10, 11, 12 and 14 |
| Another task's window, such as the icon bar | The click is given without its release and auto-repeat codes |
| Single click on an unshaded icon of type 4, 5, 7, 8 or 11 | By the selection group in bits 16 to 20 of the icon's flags. An icon in no group is toggled by SELECT and by ADJUST. An icon in a group is selected and the others of the group are deselected, but ADJUST toggles only the icon itself when its flag bit 10 is set |
| Single click, by type | Types 0 and 15 give nothing. Types 4 and 7 wait for the release. Types 5, 8 and 12 give only the double click. Type 10 gives the first click as the button times 256 and the second click of a double as the button value. Other types give the button value |

`wimp_get_pointer_info()` resolves the pointer in this order. A menu level under the pointer wins, giving the menu handle (`0x7E000000` plus the level) and the item. Next, if the mirror says the pointer is over the icon bar, the result is window -2 and the icon bar icon. Next comes the front-most window whose outline holds the pointer, with child windows clipped to their parent's visible area. A backdrop window counts only when wimpd's own pointer window is that window. The furniture part comes from the mirror. Last, over the task's own work area, the local icon is found. Over another task's work area the icon is -1, because icons are kept only in their own task.

### 8.6 Writable icon editing

A writable icon has button type 14 or 15. When the caret is in such an icon, and the icon is neither shaded nor deleted, `edit_key()` handles these keys:

| Key | Effect |
|---|---|
| `0x08` (Backspace), `0x7F` (Delete) | Delete a character |
| `0x18C`, `0x18D` | Move left, move right |
| `0x1E`, `0x1AC` | Move to the start |
| `0x18B` (Copy), `0x1AD` | Move to the end |
| `0x15` (Ctrl-U) | Clear the text |
| `0x20` to `0xFF` | Insert the character while the text fits in 256 bytes. A character that the icon's `A` validation command refuses goes to the task |

Other keys, such as Return, the function keys and the up and down arrows, go to the task. A key that the icon used redraws the icon. The task also gets the key when the icon's validation string has the `K` command with `N` (every key) or `D` (Delete, Backspace and Ctrl-U).

The caret's index for a click comes from `index_at()`. The text starts 12 OS units in from the left edge of the box, is centred for a horizontally centred icon, or ends 12 OS units in from the right edge for a right-justified icon. The caret goes to the nearest midpoint between characters, measured with the look.

An indirected icon's text lives in the program's buffer. `refresh_icon()` reads the buffer up to the first control character, limited to the buffer's size for a writable icon and to 255 bytes otherwise. After each poll, `buffers_after_poll()` compares each side of every writable text icon with the text last synchronised. Typed text is written to the buffer, keeping the buffer's own terminator, or a CR when it has none. A buffer that the task changed is copied to the icon. `wimp_set_icon_state()` and `wimp_force_redraw()` of the window read an icon's buffer again, writable or not. `wimp_open_window()` reads again the title's buffer and those of the icons that are not writable. `wimp_force_redraw(-1)` reads the titles again too.

### 8.7 Redraw into a surface

A redraw is drawn into the buffer that is not on show. `wimp_redraw()` takes these steps:

1. It returns `WE_BAD_REQUEST` if the event is not a redraw, and `WE_BAD_HANDLE` if the window is not one of the task's windows with a mapped surface. It then computes the area to draw in pixels: the smaller of half the visible width and half the surface width, and the same for the height. The clip is the union of the redraw rectangles, turned into pixels from the top left. When the area is empty or the look is not loaded, steps 2 to 4 are skipped.
2. `surface_begin()` reads the state word. The back buffer is the front buffer's other. If the back buffer is still pending, it tries to take it back by compare-and-swap. If wimpd took it first, the library draws into the old front buffer instead. It copies in from the other buffer the stale region less the area to be redrawn. A buffer whose stride changed is marked all stale.
3. It makes a Skia raster canvas on the buffer. The look clears and tiles the work area, calls the engine painter if one is set, calls the program's painter with the work area origin, and draws the icons, with the caret unless the caret is lost.
4. `surface_end()` writes the buffer's width, height, frame number and stride (width times 4). It adds the damage to the other buffer's stale region. It writes the bounds of that stale region as the damage box, with its base frame the other buffer's frame when the two buffers have the same size, and 0 otherwise. It stores the state word, with release ordering, as the front buffer's number with `WD_SURF_PENDING` set.
5. It queues `WD_REDRAW_DONE` and calls the redraw-done hook.

```mermaid
sequenceDiagram
    participant W as wimpd
    participant L as Library
    participant P as Painter
    W->>L: ring redraw_seq raised
    L->>W: WD_POLL
    W-->>L: Redraw_Window_Request and rectangles
    L->>L: surface_begin: pick back buffer, copy stale pixels
    L->>P: paint at the work area origin
    P-->>L: done
    L->>L: draw icons and caret
    L->>L: surface_end sets damage and marks the front PENDING
    L->>W: WD_REDRAW_DONE, no reply
    W->>W: compose takes the pending buffer by CAS
```

A surface's buffers pass through these states:

```mermaid
stateDiagram-v2
    [*] --> Shown : front f, nothing pending
    Shown --> Pending : task draws f^1 and sets PENDING
    Pending --> Shown : wimpd flips front to f^1
    Pending --> Pending : task takes f^1 back by CAS and redraws
```

### 8.8 Menus

1. `wimp_create_menu()` clears `menu_chosen`. It flattens the tree breadth-first, and stops looking for further submenus once 64 nodes are listed. It raises `menu_gen`, and packs each node (height 44 by default) and item. A writable item (flag value 4) with a buffer sends its text up to the first control character, with its maximum length one less than the buffer's size. It sends `WD_CREATE_MENU` and waits.
2. `NULL` or `WIMP_CLOSE_MENU` sends an empty tree, which closes the menu.
3. `wimp_create_sub_menu()` with a block that is not in the tree, as the Toolbox uses, adds the block and its submenus, and stops looking for further submenus once 128 nodes are listed. It sends `WD_MENU_ADD` with the index of the first new node and the generation, and then `WD_CREATE_SUB_MENU`. If wimpd refuses the addition, the new nodes are removed again and the error is returned. A block that is in the tree but has changed since it was sent is sent again. A block that is neither in the tree nor addable gives `WE_BAD_HANDLE`.
4. `wimp_create_sub_window()` sends the window's title, then `WD_CREATE_SUB_MENU` with node -1 and the window's handle, and gives the caret to the window's first writable icon. `wimp_create_menu_window()` sends `WD_MENU_WINDOW` in the same form, and returns `WE_BAD_HANDLE` for a window that is not the task's. After a successful `WD_MENU_WINDOW` it puts the caret at the end of the window's first writable, unshaded icon.
5. A choice arrives as reason 9. Whether ADJUST kept the tree comes from the event.

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open : wimp_create_menu()
    Open --> Chosen : reason 9 given
    Chosen --> Open : task calls wimp_create_menu() again
    Chosen --> Closed : next poll sends an empty tree
    Open --> Closed : click outside, Escape or WIMP_CLOSE_MENU
```

`wimp_get_menu_state()` copies the selection path only when the mirror says this task owns the open menu. With flag bit 0, it gives the path to the item at a window and icon. A dialogue-box level is matched by comparing the window's visible area with the level's.

### 8.9 Messages

`wimp_send_message()` sets the sender to the task's handle and makes `my_ref` as `(task << 20) | (next_ref++ & 0xFFFFF)`. Messages, of reasons 17, 18 and 19, go to wimpd as `WD_SEND_MESSAGE`. Other reasons from 2 to 16, sent to the task itself by its task handle or one of its windows, are queued locally and given at the next poll. A message to window -2 with an icon goes to the owner of that icon bar icon, found in the mirror. A message to a menu handle is checked against the mirror's open levels.

A recorded message (reason 18) given to the task is reported in `WD_POLLED` at its next poll. wimpd then bounces it to the sender as an acknowledgement (reason 19) if the task did not answer it.

### 8.10 Memory data transfer

```mermaid
sequenceDiagram
    participant R as Receiver library
    participant W as wimpd
    participant S as Sender library
    R->>R: wimp_ram_fetch: record buffer b, ptr, len
    R->>W: RAMFetch b, len, recorded
    W->>S: RAMFetch
    S->>W: WD_TRANSFER_BLOCK in chunks
    S->>W: RAMTransmit b, n
    W->>R: RAMTransmit
    R->>W: WD_TRANSFER_TAKE until all bytes are in
    R->>R: data word 1 = bytes received
```

1. The receiver calls `wimp_ram_fetch()`. The library records a buffer number from `next_buf` with the buffer's address and length, and sends a recorded RAMFetch (message 6) naming the number and the length, in reply to the sender's message.
2. The sender calls `wimp_ram_transmit()`. The library clamps the count to the length asked, calls `wimp_transfer_block()`, which sends `WD_TRANSFER_BLOCK` in chunks of `WD_MAX_PACKET - 1024` bytes, and then sends RAMTransmit (message 7). The RAMTransmit is recorded when the data filled the buffer, because more may follow.
3. Before the receiver sees the RAMTransmit, the library copies the bytes in with `WD_TRANSFER_TAKE`, and sets data word 1 to the smaller of the count that was sent and the bytes taken.

### 8.10a The clipboard (`riscos_clip.h`)

`riscos_clip.h` (`libriscos/clip.c`, `libriscos/clipfmt.c`) does both halves of the clipboard protocol for a task, for any format (`docs/CLIPBOARD.md` 9). A task makes one `ro_clip` with its handle and gives it every message first (`ro_clip_message()`); it takes only messages that are its own: a DataRequest while it holds the clipboard, and the DataSave, RAMFetch, RAMTransmit, DataSaveAck and DataLoad whose references are its transfers'. Its sends go through `ro_clip_ops`, `wimp_send_message()`, `wimp_ram_fetch()` and `wimp_ram_transmit()` by default, so that `tests/cliptest.c` can give a message bus of its own.

**Holding.** `ro_clip_offer()` (types made by a provider when asked), `ro_clip_offer_items()` (data copied) and `ro_clip_offer_text()` (UTF-8 text, offered as UTF8, Text, HTML, and CSV when it holds a tab) broadcast Message_ClaimEntity with flags 4 and Message_ClipboardOffer. Another task's ClaimEntity with bit 2 drops the offer. A DataRequest with flag bit 2 is answered by a DataSave named `Clipboard`, with the chosen type and the data's true length, in the first type of the request it holds or can convert to (`ro_clip_can_convert()`), else in its first type. The data is made then and kept in one of eight outgoing transfers, the oldest giving way; each RAMFetch is answered by `wimp_ram_transmit()` with the next part, and a part that does not fill the buffer is the last. A DataSaveAck has the data written to the path it names and is answered by a recorded DataLoad. A secret offer (`RO_CLIP_SECRET`) older than its life is dropped when a request comes, and the request is not answered.

**Requesting.** `ro_clip_request()` broadcasts a recorded DataRequest with flags 4 and the types, best first, ended by -1. If the task holds the clipboard itself, the data is made at once instead. The DataSave that answers starts a RAMFetch into a buffer of the estimate plus one byte, or 4 KB without one; a RAMTransmit that fills it doubles the buffer, up to 256 MB, asking at most 16 MB at a time. If the first RAMFetch comes back, the library answers the DataSave with a DataSaveAck naming `$TMPDIR/roslin-clip-PID-N`, then reads and removes that file (and only that) on the DataLoad, which it acknowledges. A request that comes back, a later RAMFetch that comes back, or data too large, ends the paste with `ok` 0. The data is given to the `done` function in the first type of the request it can be made into.

**Conversions.** `ro_clip_convert()` makes text of one kind from another through UTF-8: RISC OS Latin-1 (with &80-&9F as RISC OS has them) and UTF-8 both ways, line ends made LF; HTML, RTF, Markdown and a list of files to text; text to HTML; CSV to tab-separated text or an HTML table; tab-separated text to CSV. The result is malloc'd with a zero after it.

### 8.11 The error box, and work that is not saved

`wimp_ask_unsaved()` (`riscos_unsaved.h`) shows the question about work that is not saved in the same box: `"Letter" has changes that are not saved. Do you want to save them?`, or how many documents have. Its buttons from the right are Save (answer 3, the default), Cancel (2) and Discard (1); with `UNSAVED_NO_SAVE` there is no Save and Cancel is the default. Escape is Cancel, and so is a failed poll. A recorded Message_PreQuit that comes while it is up is acknowledged at once, where any other box keeps it: kept, it would go back unanswered and the Message_Quit after it would end the program.

`libriscos/unsaved.c` has the rest of a quit, the `unsaved_quit` structure: the question, then the program's `save` for the first document not saved, again and again until its `count` is 0, then its `end`. A save may be done at once, be the engine's to report, or be waiting for a name in a Declaritive save box. `unsaved_check()`, called for each event, sees a save box that was put away, and gives the quit up. At the desktop's shutdown `end` is not called. `wimp_answer_shutdown(1)` notes that this task agrees and broadcasts MSG_SHUTDOWN_GO_ON (&53D44), and the Task Manager sends the PreQuit again. With 2 it broadcasts the same and agrees to nothing: all is saved, or the task is to be asked again. (RISC OS's Ctrl-Shift-F12 goes first to windows that want hot keys, which may use it.) A task that has agreed (`wimp_shutdown_agreed()`) does not object, and ends at Message_Quit. `wimp_answer_shutdown(0)`, for Cancel, broadcasts MSG_SHUTDOWN_STOPPED (&53D43): every agreement ends, a question that the shutdown raised goes as Cancel, and the Task Manager gives the shutdown up. An agreement also ends when the user clicks or types in the task, and after two minutes. Any other error box acknowledges the shutdown's PreQuit too, and broadcasts MSG_SHUTDOWN_GO_ON when it is answered. `WIMP_RE_ESC_CANCEL` makes Escape choose an extra button called Cancel: Tk's message boxes use it.

`wimp_report_error_ex()` shows the Wimp's error box as a window of the task itself.

1. With neither of flag bits 0 and 1 set and no extra buttons, OK is assumed. Flag bit 8 selects the new style of error box, which RISC OS has offered since version 3.5. The new style uses Continue and a category sprite chosen by bits 9 to 11: error, information, warning, program, question, user 1, user 2, program. In the new style the application sprite defaults to `!` followed by the task's name in lower case.
2. The buttons, from right to left, are OK or Continue (answer 1), Cancel or Quit (answer 2), Describe (answer 99), and then the extra buttons (answers 3, 4 and so on). When `flags & 7` is 7, Cancel is the default.
3. The library writes `error box (TITLE): MESSAGE` to standard error. It builds a window with flags `0x84000042` and title flags `0x13D`, 260 OS units high with sprites or 220 without, and between 600 and the screen width less 64 wide. Each button is at least 168 OS units wide. The default button has validation `R6,3` and the others `R5,3`. It opens the window at the centre of the screen with the caret in it.
4. With `$ROSLIN_REPORTS` set, it appends lines that describe the box and the screen centres of its buttons to that file, and later the answer.
5. It closes the task's menus before the box opens. It polls with nulls and poll words masked. Redraws, opens, closes and messages for other windows are kept and given after the box closes. Clicks and keys aimed at other windows are lost. Return chooses the default button, and Escape chooses Cancel, or the default when there is no Cancel. A failed poll answers 2.
6. It closes and deletes the box, puts the caret back where it was and returns the answer. If the box's window cannot be created, the call returns that error number in place of an answer.

### 8.12 Pointer zones and sprites

A text icon whose validation string has a `P` command names a pointer shape for the pointer while it is over the icon. The command's form is `P<sprite>[,x,y]`, where x and y are the active point. The library parses these commands from each live icon and sends them to wimpd as `WD_POINTER_ZONES`, at most 64 per window, only when they change. wimpd then changes the pointer's shape without asking the task.

When an icon names a sprite, or a program calls `wimp_sprite_size()`, `pool_sync()` asks wimpd for the list of icon sprite files with `WD_ICONSPRITE_FILES` and loads the new files. It asks again, from the last name, while a reply is nearly a full packet. It does this at most every 500 ms, or at once after `wimp_pool_changed()`. `wimp_area_sprites()` adds an area to the task's own look only. `wimp_pool_area()` also sends the area to wimpd's pool, in one of the slots 0 to 7, as unnamed shared memory with `WD_AREA_SPRITES`. A slot outside 0 to 7, or an area shorter than 12 bytes or longer than `WD_AREA_MAX`, is refused, although the area is still added to the task's own look.

### 8.13 When wimpd goes

The library finds that wimpd has gone when a send or receive fails, when `poll()` reports a hang-up or error on the socket, or when `desktop_check()` peeks at the socket and reads end of file. `desktop_gone()` then acts:

1. If the task is closing, or wimpd has already gone, it returns `WE_NO_TASK`.
2. Otherwise it sets `gone`.
3. If the program registered a function with `wimp_on_desktop_gone()`, the library calls it once, and returns `WE_NO_TASK` from then on.
4. Otherwise it prints `NAME: wimpd has gone, and the desktop with it: the task ends`. A program written for RISC OS (`swix_clean32` set) ends with `_exit(71)`, which skips `atexit` handlers. Other programs end with `exit(71)`.

### 8.14 Variables before the task

`var_request()` uses the task's socket when it is open. Otherwise it uses a private connection, opened on first use, with its own sequence number. If that first connection fails, the library does not try again, and every such request returns `WE_NO_TASK`. It skips kicks while it waits.

- `os_set_var()` sends the name and the value, each ended by a zero byte. A missing value unsets the variable.
- `os_read_var()` gives `""` and `WE_BAD_PATH` for a variable that is not set, but for the five that `os_kernel_var()` works out.
- `Obey$Dir` is the process's own. A process that obeys a file reads what `os_obey_dir()` gave it, and a program it starts reads what it was started with.
- `os_enum_vars()` asks for pages, each after the last name received, until a page comes back empty.

The `WD_ICONSPRITES` and `WD_ENUM_TASKS` requests go the same way, so that a `!Run` file in a task window or a language shell can use them without being a task.

### 8.15 The control connection

`connect()` opens a socket of its own to `wire::socket_path()`. `req()` sends a request with its own sequence number and waits for one reply. If the send or the receive fails, it closes the socket, connects again, and tries once more, so that a restarted wimpd is found. A second failure returns `WE_NO_TASK`. A text reply is the reply's body up to its first zero byte. `windows()` returns empty text and sets its error argument when the request fails.

## 9. Concurrency and resources

The library is single-threaded in each process. All its state is in the global `C` and file statics, with no locks. Every call must come from the thread that called `wimp_initialise()`.

The library shares memory with wimpd without locks:

1. **The mirror.** A reader loads the sequence count with acquire ordering, retries while it is odd, copies what it needs, fences, and accepts the copy if the count has not changed. It tries up to 100,000 times. `mirror_backoff()` yields the processor after 64 tries and sleeps 50 us after 1000, and every 2000 tries past 1000 it checks whether wimpd has gone.
2. **The event ring.** The task reads `head` with acquire ordering and writes `tail` with release ordering. Before it sleeps it stores `sleeping = 1` with sequential consistency, then reads `head` and `redraw_seq` again, so that a write made just before the store is not missed. wimpd kicks only a task whose `sleeping` is set. The task publishes `entry_tail` at each poll entry, so that wimpd gives keys one at a time.
3. **Surfaces.** A compare-and-swap on the state word hands buffers over, and neither side waits. The task takes back a pending buffer, or draws into the old front when wimpd took the pending one first.
4. **Requests.** wimpd handles a task's requests in order, so queued requests are carried out before a later request that waits for a reply. `WD_SYNC` is a barrier.
5. **The busy flag.** `wimp_request_busy` counts the `flush()` and `request()` calls in progress, for the fault handler.

Poll-word callbacks run inside `wimp_poll()`. Filters and the error handler are guarded against re-entry by `in_filter` and `in_error_fn`. The error box runs a poll loop of its own inside the call.

Each window holds one mapping of its surface for the life of the window. The task holds one socket to wimpd, the mapped mirror, the mapped ring, and the private variable connection if it was used. The socket is close-on-exec.

## 10. Errors and failure

Every call returns 0 or a `WE_` number. The library's texts for them, from `wimp_error_message()`, are these:

| Number | Name | Text |
|---|---|---|
| 0 | `WE_OK` | No error |
| 1 | `WE_BAD_REQUEST` | Bad request to the Wimp |
| 2 | `WE_NO_TASK` | Not a Wimp task |
| 3 | `WE_BAD_HANDLE` | Illegal window handle |
| 4 | `WE_NO_ROOM` | Not enough memory |
| 5 | `WE_NOT_OWNER` | Access to window denied |
| 6 | `WE_BAD_PATH` | Not found |
| 7 | `WE_BAD_PARENT` | Bad parent window |
| 8 | `WE_BAD_TASK` | Illegal task handle |
| 9 | `WE_NO_CONTROL` | wimpd was not started with --control |
| 10 | `WE_NO_GPU` | Unknown Wimp error |
| 11 | `WE_NO_CAPTURE` | Only Capture can take pictures of the screen |
| 12 | `WE_LOCKED` | The screen is locked |
| 13 | `WE_PRIVATE` | A password is being asked for |
| 14 | `WE_CANCELLED` | Cancelled |
| 15 | `WE_NOT_DRAWN` | The screen is not being drawn at the moment |
| 16 | `WE_NO_SOUND` | The machine's sound cannot be recorded |
| 20 | `WE_TRANSFER_RANGE` | Wimp transfer out of range |
| 21 | `WE_AMBIGUOUS` | Unknown Wimp error |

Errors reach the program in two ways:

- **Immediate errors** come from the call itself. A replied request returns wimpd's error. A request sent without waiting is checked locally first, as [section 8.2](#82-requests) describes.
- **Late errors** are errors that wimpd finds in a request sent without waiting. wimpd records each in one of the ring's 16 late-error slots. At each pass of the poll loop, and in `wimp_sync()`, the library gives each new one once to the program's error handler, with the request type and handle. With no handler, it prints `libriscos: NAME: MSG (request T, handle &H), sent without waiting`. If more than 16 arrive between two reads, the older ones are lost.

Other failures:

- A reply with the wrong sequence number or type gives `WE_BAD_REQUEST`.
- A theme that fails to load prints `libriscos: theme X: ERR`.
- When wimpd goes, the task ends with status 71 (`WIMP_EXIT_DESKTOP_GONE`), or calls the program's handler, as [section 8.13](#813-when-wimpd-goes) describes.
- On the control connection, every transport failure is `WE_NO_TASK` after one attempt to reconnect.

## 11. Configuration

| Setting | Effect |
|---|---|
| `$ROSLIN_WIMPD` | The path of wimpd's socket, for the task and for the control connection. The default is `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) |
| `$ROSLIN_START_TOKEN` | A decimal token sent in `WD_INITIALISE` (0 if unset). wimpd uses it to match the child of a Wimp_StartTask |
| `$ROSLIN_DESKTOP_CPU` | The processor to pin the Wimp thread to, on Linux only |
| `$ROSLIN_RES` | The resource root holding `Themes`, `Wimp` and `Fonts`. When it is unset or empty, the compile-time macro `ROSLIN_DEFAULT_RES` is used. The source's fallback is `res`, and the host build sets the macro to the checkout's `res` directory |
| `$ROSLIN_KEY_TRACE` | When set to anything other than `wimpd`, prints each key event as the task takes it |
| `$ROSLIN_SWI_TRACE` | Traces the rewriting of file names in messages, and variable requests made before the task exists |
| `$ROSLIN_REPORTS` | A file to which error boxes, their button centres and their answers are appended, for tests |
| `Wimp$NullPace` | The null pacing interval, as [section 8.4](#84-null-pacing) describes |
| `Wimp$SolidDrags` | `0` turns solid sprite drags off |
| wimpd's `--control` | Required for every control request |

`Wimp$NullPace` and `Wimp$SolidDrags` are system variables, held in wimpd (see [the OS layer](K04-libriscos-os.md)). The others are Linux environment variables.

## 12. Security

- The mirror is mapped read-only, so a task cannot change what other tasks see. Only the task's ring and its own surfaces are writable to it.
- Messages that change the task's view of the whole desktop are trusted only from sender 0, which is wimpd: the theme change (`0x53D00`) and Message_ModeChange (`0x400C1`). A mode change's size is accepted only within the surface size.
- Memory transfers name buffers by number, not by address. wimpd lets only the task to which a RAMFetch was sent write into the buffer, and the receiver clamps the data to the length it recorded.
- A message's `my_ref` carries the sending task's handle in its top bits, so references from different tasks cannot collide.
- Sprite areas go to wimpd in unnamed shared memory, never in files. Pool slots are 0 to 7, and each area is at most `WD_AREA_MAX` (16 MiB). Icon sprite files are held to `ICON_FILE_PIXELS` (32M pixels) in total.
- The socket is close-on-exec, so a child does not keep its parent's task alive. `SIGPIPE` is suppressed on sends.
- Control requests need wimpd's `--control`. wimpd lets only the Display Manager set the screen mode unless `--control` is given.
- The fault handler reads `wimp_request_busy`, so that it never writes an error box's requests into a half-sent stream.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Wire version | `WD_VERSION` 8 |
| Packet size | 65536 bytes (`WD_MAX_PACKET`) |
| Transfer chunk | `WD_MAX_PACKET - 1024` bytes |
| Sprite sent with a drag | Inline only if the area, the request and 1024 bytes fit in 65536 bytes |
| Outbox flush | More than 32768 bytes |
| Event ring | 256 KiB of data, 16 late-error slots |
| Mirror | 256 windows, 64 icon bar icons, 8 menu levels |
| Menu state | `sel[10]`, with at most 9 levels |
| Menu tree | The search for submenus stops once 64 nodes are listed when a tree is created, and once 128 are listed after additions |
| Menu item text, menu title | 64 bytes, 16 bytes |
| Icon text, icon validation | 256 bytes, 128 bytes |
| Title buffer | 127 bytes by default |
| Pointer zones | 64 per window, active point clamped to 0 to 63 |
| Pointer shape | Sprite name shorter than 16 bytes, active point 0 to 63 |
| Icon bar sprite name | 32 bytes in `wd_iconbar_icon`, so at most 31 characters |
| Icon bar animation | 1 to 16 frames (`WD_ANIM_FRAMES`), 1 to 5000 ms (`WD_ANIM_MAX_MS`), frame names shorter than 32 bytes |
| Pool slots | 0 to 7 (`WD_AREA_SLOTS`), each area 12 bytes to 16 MiB |
| Icon sprite files | 32M pixels in total (`ICON_FILE_PIXELS`) |
| Screen modes | 48 (`WD_MAX_MODES`) |
| Mirror retry | 100,000 tries |
| Poll-word rounds | 64 per poll |
| Pacing | 5000 us by default, 500 us quick, a streak of 4, re-read every 500 ms |
| Check for wimpd gone | At most every 100 ms before a null |
| Sprite pool sync | At most every 500 ms |
| Error box | 600 OS units wide at least, the screen width less 64 at most, 260 or 220 high, buttons at least 168 wide (text width plus 48), gaps of 24 |

A null poll that finds nothing to do makes no system call, because the null is made in the task and the ring is read in shared memory. The exception is the check for wimpd having gone, which costs one `poll()` call at most every 100 ms. `tests/wimptest.cpp` prints the message round-trip time and the mean null-poll time from `wimp_bench_null_polls()`.

## 14. Verification

The suites are named in `tests/suites.tab` (see [build, packaging and test](K20-build-test.md)).

| Test | What it checks | Requirements |
|---|---|---|
| `tests/wimptest.cpp` (suites `wimptest`, `wimptest-pinned`) | Two tasks. Wimp_StartTask returns at the child's first poll. Both windows are drawn. A title-bar click gives Open_Window_Request. Recorded messages bounce as reason 19 when unanswered, also when broadcast. The close icon, a theme change redraw, writable icon caret and editing, a nested window following its parent, a title drag, and 2,000 message round trips | K03-R01, K03-R05, K03-R06, K03-R13, K03-R16, K03-R29 |
| `tests/surftest.cpp` (`surftest`) | No torn frames during a slow redraw. Partial redraws keep earlier drawing in either buffer. The caret is drawn and removed. Immediate errors for bad handles and other tasks' windows. A late error delivered exactly once | K03-R05, K03-R10, K03-R11 |
| `tests/nullpacetest.cpp` (`nullpacetest`, and `arm32-nulls` under runarm32) | A ROSLIN program polling flat out is not held. A Wimp_Poll spinner is paced at low processor use. With `Wimp$NullPace` 250, a message or redraw from another task arrives at once. Wimp_PollIdle's time is kept. A task working 1 ms per null is not held. A pace of 0 turns pacing off | K03-R08, K03-R23, K03-R24 |
| `tests/twinstest.cpp` (`twinstest`) | The same window through the typed calls and through the register layer gives the same events and state: indirected titles, writable and click icons, auto-redraw, icon bar positions -5 and -3 with the `S` command, the caret, keys, buffer changes, WhichIcon, GetWindowInfo, ReadPalette, a self-sent event, a nested open with no parent | K03-R04, K03-R12, K03-R14, K03-R17, K03-R19 |
| `tests/keytest.cpp` (`keytest`) | A writable icon uses keys, Wimp_ProcessKey reaches hot-key windows front to back, writable menu items | K03-R13, K03-R14 |
| `tests/menutest.cpp` (`menutest`) | Icon bar clicks, menus above the bar, submenus by arrow, SELECT chooses and closes, MenuWarning, ADJUST keeps the tree when the task opens the menu again, shaded items, a dialogue box as a submenu, a click outside or Escape gives MenusDeleted | K03-R15 |
| `tests/dragtest.cpp` (`dragtest`) | DragASprite, RAMFetch and RAMTransmit, `Wimp$Scrap`, the clipboard across processes | K03-R18, K03-R20 |
| `tests/robusttest.cpp` (`robusttest`) | Tasks killed in drags, moves, menus, with the caret or holding recorded messages. Tasks that lose wimpd, with exit status 71 and with a handler. A fake server with a mirror caught mid-change | K03-R03, K03-R25, K03-R26 |
| `tests/wirefuzz.cpp` (`wirefuzz`) | Bad packets to wimpd on raw connections, with an honest task beside them that keeps working | K03-R09 |
| Application suites such as `decltest`, `filertest`, `helptest`, `taskmgrtest` and the `rosappstest` suites | Drive the desktop through `riscos::ctl` and read `$ROSLIN_REPORTS` | K03-R21, K03-R28 |

K03-R34 to K03-R36 are covered by `cliptest` (`tests/cliptest.c`, and `tests/clip-check.sh` for its hostile input) and by `dragtest`'s clipboard part. K03-R30 to K03-R33 are covered by the suite `rosapps-unsaved`, which asks every application to quit with work not saved. K03-R02, K03-R07, K03-R22 and K03-R27 are covered by the suites above as a whole rather than by a check of their own.

## 15. Known limitations

- Icons are invisible to wimpd and to other tasks. `wimp_get_pointer_info()` over another task's work area always gives icon -1. For a HelpRequest, the receiving task fills in the icon.
- Icon bar priorities are ignored. Icons on one side are in the order they were created. Positions -3 and -4 only choose the side of the icon named by `beside`.
- A task can send a non-message event only to itself. wimpd carries messages only.
- `wimp_create_window()` does not take auto-redraw from window flag bit 4. The program must call `wimp_set_auto_redraw()`.
- Only 16 late errors are buffered between reads.
- The error box loses clicks and keys aimed at other windows while it is up.
- `wimp_read_palette()` returns a fixed table of 16 Wimp colours plus the border and pointer colours, not the live theme's colours.
- `wimp_get_furniture()` is estimated from the outline and the visible area, assuming square icons as wide as the bar. Its reserved and gap words are 0.
- `wimp_error_message()` has no text for `WE_NO_GPU` or `WE_AMBIGUOUS`.
- Surfaces are sized for the largest mode and are not shrunk. Scrolling redraws pixels rather than moving them.
- The Task Manager calls never set the module-task or draggable-slot flags. The memory they report is the resident set size.
- `taskmanager_shutdown()` needs a task named exactly `Task Manager`, and otherwise returns `WE_NO_TASK`.
- `wimp_get_window_state()` reads the handle of the window in front from the mirror outside the sequence count.
- Writable icon editing covers only the keys listed in [section 8.6](#86-writable-icon-editing). There is no selection and no clipboard inside an icon.
- The library holds one task per process.

## 16. Related documents

- [High-level design](../01-high-level-design.md), especially [how a program becomes a task](../01-high-level-design.md#71-how-a-program-becomes-a-task) and [how a window reaches the screen](../01-high-level-design.md#72-how-a-window-reaches-the-screen)
- [Glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md)
- [The Wimp protocol, the mirror and event rings](K02-wimp-protocol.md)
- [libriscos: the OS layer](K04-libriscos-os.md)
- [The SWI layer and the 32-bit-clean process](K05-swi-layer.md)
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md)
- [Graphics: the look](K10-gfx-look.md)
- [The presenter and the displays](K11-presenter-display.md)
- [Declaritive: declared windows](K13-declaritive.md)
- [ROSAPPS: the application shell and engines](K14-rosapps.md)
- [The Filer and Filer_Action](K18-filer.md)
- [Printing](K19-printing.md)
- [Build, packaging and test system](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md)
- [Help, StrongHelp and the manuals](../minor/M04-help.md)
- [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md)
- [runarm32](../minor/M14-runarm32.md)
- [Shared libraries](../minor/M16-shared-libraries.md)

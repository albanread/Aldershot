# K13 Declaritive: declared windows

Declaritive is ROSLIN's widget library. A program describes a window in JSON, as a tree of containers and controls, and Declaritive lays the window out to the RISC OS Style Guide, makes ordinary Wimp icons for it, draws what icons cannot show, and turns each Wimp_Poll event into a named, high-level event such as a click on `ok` or a change of `volume` to 40. Declaritive is linked into every ROSLIN program, and it is reached both through a C API and through RISC OS's Declaritive SWIs. See also [the glossary entry](../glossary.md#d).

## 1. Purpose

Declaritive exists so that a desktop program can have a correct RISC OS window without placing icons by hand. It serves:

- ROSLIN's own desktop programs, such as `!Appearance`, `!Network`, `!Display`, `!Free`, `!Help`, `!Keyring`, `!Printers`, the Task Manager and the desktop gadgets;
- the ROSAPPS shell, whose document windows are Declaritive windows with an engine's page shown in a surface (see [ROSAPPS](K14-rosapps.md));
- language runtimes that build windows from scripts: Tcl, Lua, Lisp, Scheme, Smalltalk, BCPL and Mojo (see [the language runtimes](../minor/M08-languages.md));
- BBC BASIC programs and RISC OS C programs, which call the Declaritive SWIs (see [BBC BASIC](K15-bbc-basic.md) and [the SWI layer](K05-swi-layer.md)).

The same JSON gives the same window on BOX, where Declaritive is a RISC OS module, and on ROSLIN, where it is part of each program.

## 2. Scope and context

### 2.1 What the component covers

| File | Contents |
|---|---|
| `declaritive/declaritive.h` | The public C API: the `decl_*` calls, `decl_result`, the event kinds, the painter type and the script message numbers |
| `declaritive/decl_api.c` | The C API over `decl_wimp.c`, the poll mask and idle time, `decl_poll()`, and the script message handler |
| `declaritive/decl_wimp.c` | The Wimp half: tasks, windows, icons, layout passes, panes, surfaces, redraw, menus, events, save boxes, the clipboard, memory transfers, help, wheel scrolling and `ds_dispatch()` |
| `declaritive/decl_pic.cpp`, `declaritive/decl_pic.h` | Picture widgets: their translation into canvases, the painter registry, their drawing, clicks, properties and help |
| `declaritive/decl_tree.cpp`, `declaritive/decl_tree.h` | The tree widget |
| `declaritive/decl_picker.c` | The ColourPicker dialogue, built as a Declaritive window |
| `declaritive/kernel.h` | The error block type `_kernel_oserror` for BOX's headers |
| `declaritive/examples/Tree,fd1` | A BBC BASIC example of the tree widget |

Declaritive's portable half is BOX's own code, compiled unchanged from BOX's Declaritive checkout: the JSON reader `json.c`, the spec reader `spec.c` and the layout `layout.c` in `module/c`, with the headers `decl.h`, `json.h` and `wimpside.h` in `module/h`. The build variable `DECL` names the checkout. These files define the node and window structures, the Style Guide sizes and the spec format. This document describes how ROSLIN uses them, and does not repeat their internals.

The Declaritive SWIs are answered in `libriscos/swix.c`, which belongs to [the SWI layer](K05-swi-layer.md). The ColourPicker's interface is declared in `libriscos/riscos_colourpicker.h`.

### 2.2 Context

```mermaid
flowchart TD
    Prog["ROSLIN program (C, C++)"]
    Lang["Tcl, Lua, Lisp, Mojo, BCPL"]
    Basic["BBC BASIC and RISC OS C programs"]
    Swix["libriscos/swix.c: Declaritive SWIs"]
    Api["decl_api.c: declaritive.h"]
    Wimp["decl_wimp.c: windows, icons, events"]
    Portable["BOX json.c, spec.c, layout.c"]
    Pic["decl_pic.cpp and decl_tree.cpp"]
    Picker["decl_picker.c: ColourPicker"]
    Lib["libriscos Wimp client"]
    Look["gfx look and Skia"]
    Rosapps["ROSAPPS engine link"]
    Wimpd["wimpd"]
    Prog --> Api
    Lang --> Api
    Basic --> Swix --> Api
    Api --> Wimp
    Picker --> Wimp
    Wimp --> Portable
    Wimp --> Pic
    Pic --> Look
    Wimp --> Lib
    Wimp --> Rosapps
    Lib --> Wimpd
```

Declaritive runs entirely inside the calling program's process. It has no server of its own. It talks to [wimpd](K01-wimpd.md) only through [the Wimp client](K03-libriscos-wimp.md), and it reads [the mirror](../glossary.md#m) for window outlines, modifier keys and the icon bar.

### 2.3 Terms

These terms appear throughout this document.

| Term | Meaning |
|---|---|
| [Wimp](../glossary.md#w) | The RISC OS window manager. On ROSLIN, wimpd plays its part. |
| [Task](../glossary.md#t) | A program that has registered with the Wimp. On ROSLIN, one process is one task. |
| Wimp_Poll | The call with which a task waits for its next event. The poll mask is a bit set of event reasons that the task does not want. Wimp_PollIdle is the same call with a time before which no [null event](../glossary.md#n) is delivered. |
| [Icon](../glossary.md#i) | A rectangle in a window that the Wimp draws and reports clicks in, such as a button or a writable field. |
| [Furniture](../glossary.md#f) | A window's title bar, scroll bars, close icon and size icon. |
| [Work area](../glossary.md#w) | The scrollable content of a window, whose size is its extent. |
| [OS unit](../glossary.md#o) | RISC OS's unit of screen distance, normally half a pixel. |
| cs | A centisecond, one hundredth of a second, RISC OS's unit of time. |
| SELECT, MENU, ADJUST | The left, middle and right mouse buttons. MENU always opens a menu. ADJUST usually does the reverse of SELECT or leaves a menu open. |
| Style Guide | The RISC OS Style Guide, Acorn's rules for the sizes and spacing of window parts. |
| Pane | A window that is kept attached to another window, its owner, such as a toolbar. |
| Surface | In Declaritive, a node shown as a child window that the program draws in or an engine fills. It differs from the shared-memory [surface](../glossary.md#s) of a Wimp window. |
| [Engine](../glossary.md#e) | A separate process that owns a document and draws its page into shared memory. |
| [Message](../glossary.md#m), [recorded message](../glossary.md#r) | Data sent between tasks through the Wimp. A recorded message comes back to its sender if no task acknowledges it. |
| [RAMFetch](../glossary.md#r) | The message pair Message_RAMFetch and Message_RAMTransmit, by which one task copies data straight into another's buffer. |
| [SWI](../glossary.md#s) | A RISC OS system call, made with registers R0 to R9. |
| [Sprite](../glossary.md#s) | A RISC OS bitmap image with a name. |
| [Poll word](../glossary.md#p) | A word in a task's memory whose becoming non-zero wakes the task from Wimp_Poll. |
| [BOX](../glossary.md#b) | The sister project from which Declaritive's portable code and its spec format come. |

## 3. Responsibilities

Declaritive:

1. reads a window spec (the JSON description of a window) into a tree of nodes, after it has translated ROSLIN's own node types into nodes that BOX's reader knows;
2. lays the window out with BOX's layout, measuring text with libriscos;
3. makes one Wimp window for each Declaritive window, and one icon for each visible part of each node, with fixed flags and validation strings;
4. moves the icons when a new layout wants the same set, and remakes them when it does not;
5. draws, in the window's redraw, what icons cannot show: slider and progress fills, colour swatches, canvas commands, scroll bars inside lists, card grounds, picture widgets and tree rows;
6. turns each Wimp_Poll event into one `decl_result`, and gives the poll mask and idle time to poll with next;
7. keeps each node's run-time properties, settable and readable by node id;
8. places panes (toolbars and side panes) against their owner window;
9. shows surfaces as nested child windows that the program draws in or that an engine's page fills;
10. opens window menus, icon bar menus, pop-up menus and dialogue submenus;
11. runs save boxes by the RISC OS data transfer protocol, by file or by memory;
12. receives dropped files and other tasks' saves, and runs the clipboard;
13. answers interactive help requests from the help text in the spec;
14. carries out press, get and set requests sent by other tasks as script messages;
15. scrolls the innermost scrolling view under the pointer for the mouse wheel and for keys;
16. provides the ColourPicker dialogue to every program;
17. measures and lays out every window again when the theme changes.

## 4. Requirements

- **K13-R01** Declaritive shall make every window, icon and drawing of a declared window in the calling program's own process, through libriscos (HLD-R08).
- **K13-R02** Declaritive shall read a spec with BOX's unchanged `json.c`, `spec.c` and `layout.c`, so that one spec gives the same layout on BOX and on ROSLIN.
- **K13-R03** Each `decl_*` call shall return either NULL or an error block whose number is `0xC0380` plus a reason code.
- **K13-R04** `decl_create()` shall fail with error `0xC0383` when the process has not started Declaritive as a Wimp task.
- **K13-R05** A spec that the reader rejects shall give error `0xC0382` with the reader's message, and shall leave no Wimp window or icon behind.
- **K13-R06** `decl_dispatch()` shall give `DECL_EV_NOTOURS` for every event that does not concern one of Declaritive's windows, menus, transfers or messages.
- **K13-R07** Every event that `decl_dispatch()` gives shall carry the poll mask and the idle time that Declaritive needs for its next poll.
- **K13-R08** A relayout that wants the same icons in the same roles shall move and resize the existing icons rather than delete and recreate them.
- **K13-R09** The Declaritive SWIs `0xC0380` to `0xC038C` shall be veneers over the `decl_*` calls and shall hold no window state of their own (HLD-R14).
- **K13-R10** On Linux, Declaritive_Dispatch shall return its block and its three strings in memory below 2 GB (HLD-R15).
- **K13-R11** A script message `0x53D10` shall be answered with a reply `0x53D11` whose `your_ref` is the request's `my_ref`.
- **K13-R12** Declaritive shall refuse incoming data by memory once its buffer reaches 256 MB.
- **K13-R13** Declaritive shall trust a sender's size estimate for its first buffer only when the estimate is above 0 and below 16 MB.
- **K13-R14** On the scrap-file path, Declaritive shall read and remove only the scrap file that it named itself, never a path named in the incoming message.
- **K13-R15** A save box shall refuse a save to a name that holds no `/`, `.` or `:`, unless the window allows a leaf name.
- **K13-R16** A wheel event that comes less than 40 cs after the previous one shall scroll only the view that the gesture already scrolls.
- **K13-R17** A surface bound to an engine shall show the engine's page, and the engine shall keep its document while the program keeps the window (HLD-R17).
- **K13-R18** Declaritive shall lay out every window again when it receives the theme-changed message `0x53D00`.
- **K13-R19** A help reply shall carry at most 235 characters of text.
- **K13-R20** Deleting a window shall clear every reference to it held by a save, a paste, a menu, a drag, the input focus or the ColourPicker.
- **K13-R21** The ColourPicker shall be usable by any Wimp task, including one that did not call `decl_initialise()`.
- **K13-R22** Every Declaritive test suite shall be named in `tests/suites.tab` (HLD-R28).

## 5. Interfaces provided

### 5.1 The C API

`declaritive/declaritive.h` declares the calls below. Each returns NULL on success or a pointer to an error block (see [errors](#10-errors-and-failure)). A handle is Declaritive's own window number, which counts up from 1 and is not a Wimp window handle.

| Call | What it does |
|---|---|
| `decl_initialise(flags, name, *task)` | Calls `wimp_initialise()` with `name`, or `"Declaritive"` when `name` is NULL, and starts Declaritive for the task. `flags` is ignored. |
| `decl_closedown()` | Deletes the task's windows, icon bar icons and menus, then calls `wimp_close_down()`. |
| `decl_create(flags, spec, *handle, *wimp)` | Makes a window from a spec and gives its handle and its Wimp window handle. It opens the window centred when the spec says `open: true`, unless `flags` bit 0 is set. |
| `decl_delete(handle)` | Deletes a window, its panes, its surfaces and its icon bar icon. |
| `decl_open(handle, flags)` | Opens a window. Bit 0 centres it. Bit 1 opens it at the pointer. Bit 2 asks for it as a menu, which on ROSLIN opens it at the pointer with the caret in a save box's name field. |
| `decl_close(handle)` | Closes a window and its panes and surfaces. |
| `decl_dispatch(ev, *out)` | Takes every event from `wimp_poll()` and gives back a result (see [section 5.2](#52-the-result)). |
| `decl_poll(*raw, *out)` | Polls with the mask and idle time that the last dispatch asked for, then dispatches. `raw` receives the event as it came. |
| `decl_set(handle, id, prop, value)` | Sets a property of a node, a menu item or the window. The id `""` means the window. |
| `decl_get(handle, id, prop, *value, *num)` | Reads a property as text and as a number. On an error it gives `""` and 0. |
| `decl_patch(handle, json)` | Sets many properties at once from an object of the form `{id: {prop: value}}`. |
| `decl_update(handle, spec)` | Replaces the window's body, menu and tick from a new spec, and keeps the new spec text. |
| `decl_validate(spec)` | Reads a spec and reports whether it is valid, without making a window. |
| `decl_handles(handle, id, *wimp, *icon)` | Gives the Wimp window (the pane's, for a node in a pane) and the first control icon of a node: the second icon when the node has a label. For a surface it gives the surface's child window. With the id `""` it gives the window and icon -1. |
| `decl_press(handle, id, value, *out)` | Does what a user's click on a node or menu item would do, at once, and gives the event it makes. |
| `decl_find_window(name, *handle)` | Finds a window by its spec id, or by a decimal handle. When several windows share an id, the lowest handle wins. |
| `decl_register_painter(name, fn, ctx)` | Registers a painter for picture widgets (see [section 5.5](#55-picture-painters)). |

### 5.2 The result

`decl_result` is what the program receives from each dispatch.

| Field | Meaning |
|---|---|
| `kind` | The event kind (table below) |
| `window` | The Declaritive handle of the window |
| `name` | The event's name: the node's `event` key if it has one, otherwise the default name of the kind |
| `id` | The node's id |
| `value` | The event's text: a button's text, `1` or `0`, the option chosen, the text typed, a path, or the data itself |
| `number` | A number: the buttons, the index chosen, the value, a file type or a length |
| `x`, `y` | Coordinates, or for a drop, the length and the drop's sort |
| `mask` | The Wimp_Poll mask to poll with next |
| `idle_ms` | When the mask allows null events, the time to wait for one, in milliseconds; 0 means do not wait |

The strings are valid until the next Declaritive call.

| Kind | Number | Default name | Meaning |
|---|---|---|---|
| `DECL_EV_NOTOURS` | -1 | | The event is the program's own |
| `DECL_EV_NONE` | 0 | | Declaritive handled the event, and there is nothing for the program |
| `DECL_EV_CLICK` | 1 | `click` | A button, link, image, tile or list row was activated |
| `DECL_EV_CHANGE` | 2 | `change` | A control's value changed |
| `DECL_EV_SUBMIT` | 3 | `submit` | Return was pressed in a field |
| `DECL_EV_MENU` | 4 | the item's id | A menu item was chosen |
| `DECL_EV_CLOSE` | 5 | `close` | The window's close icon was clicked |
| `DECL_EV_ICONBAR` | 6 | the spec's icon bar event name | The icon bar icon was clicked with SELECT or ADJUST. The value is `select` or `adjust`, and the number is the buttons. |
| `DECL_EV_QUIT` | 7 | `quit` | Message_Quit arrived, or a menu item with id `quit` was chosen |
| `DECL_EV_DROP` | 8 | `drop` | A file or another task's data arrived |
| `DECL_EV_TICK` | 9 | `tick` | The window's tick fell due. The value and the number are the monotonic time in centiseconds. |
| `DECL_EV_KEY` | 10 | `key` | A key in a window that takes keys, or in a surface. The number is the key code. |
| `DECL_EV_CANVAS` | 11 | `canvas` | A click on a canvas |
| `DECL_EV_POINTER` | 12 | `pointer` | Pointer activity in a surface |
| `DECL_EV_RESIZE` | 13 | `resize` | A surface changed size |
| `DECL_EV_SAVE` | 14 | the save box's event name | A save box's save is to be written |
| `DECL_EV_PASTE` | 15 | `paste` | Pasted text has arrived. The number is its length. |

### 5.3 The Declaritive SWIs

`libriscos/swix.c` answers thirteen SWIs for BBC BASIC and RISC OS C programs. Each calls one `decl_*` function. The SWI layer specification describes [the dispatch block](K05-swi-layer.md#74-the-declaritive_dispatch-block).

| SWI | Number | Registers in | Registers out |
|---|---|---|---|
| Declaritive_Initialise | `0xC0380` | R0 flags, R1 name | R0 task, R1 0, R2 poll word 0 |
| Declaritive_CloseDown | `0xC0381` | | |
| Declaritive_Create | `0xC0382` | R0 flags, R1 spec | R0 handle, R1 Wimp window |
| Declaritive_Delete | `0xC0383` | R0 handle | |
| Declaritive_Open | `0xC0384` | R0 handle, R1 flags | |
| Declaritive_Close | `0xC0385` | R0 handle | |
| Declaritive_Dispatch | `0xC0386` | R0 reason, R1 block | R0 kind, R1 block, R2 name, R3 id, R4 value, R5 number, R6 window, R7 mask, R8 when to poll again |
| Declaritive_Set | `0xC0387` | R0 handle, R1 id, R2 property, R3 value | |
| Declaritive_Get | `0xC0388` | R0 handle, R1 id, R2 property | R0 value, R1 number |
| Declaritive_Update | `0xC0389` | R0 handle, R1 spec | |
| Declaritive_Patch | `0xC038A` | R0 handle, R1 patch | |
| Declaritive_Validate | `0xC038B` | R0 spec | |
| Declaritive_Handles | `0xC038C` | R0 handle, R1 id | R0 Wimp window, R1 icon |

Declaritive_Dispatch dispatches the event that the last Wimp_Poll kept, with its reason replaced by R0. Its block is ten 32-bit words: kind, window, the addresses of name, id and value, number, x, y, mask, and the time to poll again. The time is a monotonic time in centiseconds with bit 0 set, or 0 when the program should call Wimp_Poll rather than Wimp_PollIdle. The three strings follow the block in the same allocation, below 2 GB.

[Mojo](../minor/M09-dev-tools.md) has its own SWI table in `apps/mojo/mojo_os.c`, which also answers Declaritive_Find (`0xC038E`).

### 5.4 The spec format

A spec is a JSON object of type `window`. Its main keys are `title`, `body` (the node tree), `menu` or `menuBar`, `iconbar`, the panes `toolbar`, `left`, `right` and `bottom`, `tick` (in centiseconds), `resizable`, `closable`, `keys`, `open`, `width`, `height` and `padding`. A spec of type `save-as` makes a save box.

BOX's reader knows these node types:

- containers: `stack`, `row`, `grid`, `form`, `card`, `toolbar`, `tabs`, `properties`, `cards`;
- furniture: `divider`, `spacer`, `text`, `heading`, `link`, `badge`, `image`;
- controls: `button`, `checkbox` (also `switch` and `option`), `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `table`, `tool-button`, `colour`, `tile`;
- drawn areas: `canvas` and `surface`.

ROSLIN adds node types of its own, which are translated before BOX's reader sees the spec (see [section 8.1](#81-creating-a-window)):

- the picture widgets `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `lamp`, `icon-button` and `parts-bar`;
- `fold`, a heading that shows or hides its content;
- `sprite-row`, a row of a sprite, a text and further children;
- `tree`, a tree of rows with columns.

ROSLIN also reads these extra keys:

| Key | On | Meaning |
|---|---|---|
| `fit` | window | The window is as tall as its contents and has no size icon |
| `scrollbar: false` | window | The window has no vertical scroll bar |
| `menuTitle` | window | The title of the window's menu |
| `scrolls` | surface | The surface's page scrolls with the window |
| `fixed` | surface | The surface stays in place while the window scrolls |
| `input: "keys"` | surface | A bound surface passes only keys and the pointer to its engine |
| `ground: "#RRGGBB"` | card or group with an id | The colour drawn behind the card |

`docs/ui/WIDGETS.md` and `docs/ui/TREE.md` describe the picture widgets and the tree for program authors.

### 5.5 Picture painters

A picture in a spec may be `{"painter": NAME, "arg": TEXT}`. `decl_register_painter()` registers a function of type `decl_painter_fn`, which is called in the window's redraw with the picture's box in paint coordinates (OS units with y going up) and draws with the `wimp_paint_*` calls. Registering a name again replaces the painter. A NULL function removes it. An empty name gives error `0xC0385` with the text "a painter needs a name". This error is a fixed block of `decl_pic.cpp`, not the shared error block. One painter, `gear`, is built in. A picture that names an unknown painter is drawn as a grey box.

### 5.6 Script messages

Another task can drive a Declaritive window with the message `DECL_MSG_SCRIPT` (`0x53D10`). Its data is text fields separated by NUL bytes:

| Verb | Fields after the verb | Reply on success |
|---|---|---|
| `press` | window, id, value | `ok`, the event's name, the event's value |
| `get` | window, id, property | `ok`, the value |
| `set` | window, id, property, value | `ok` |

The window field is a window id or a decimal handle. A `get` with no property reads `value`. The reply is the message `DECL_MSG_SCRIPT_REPLY` (`0x53D11`), sent to the requester with `your_ref` set to the request's `my_ref`. A failure, including a window that cannot be found, gives `error` and the error's text. Fewer than three fields give `error`, `too few fields`. An unknown verb gives `error`, `not known` and the verb. A `set` with fewer than five fields is treated as an unknown verb.

A press also reaches the program as the event it makes, as a real click would. Tests and automation drive the desktop's panels in this way.

### 5.7 The ColourPicker

`libriscos/riscos_colourpicker.h` declares the RISC OS ColourPicker calls, and `declaritive/decl_picker.c` implements them:

| Call | What it does |
|---|---|
| `colourpicker_open_dialogue()` | Opens a dialogue of type 0 (normal), 1 (menu), 2 (toolbox) or 3 (submenu) and gives its handle |
| `colourpicker_close_dialogue()` | Closes a dialogue |
| `colourpicker_update_dialogue()` | Changes a dialogue's colour, model, title or flags, as its flag bits say |
| `colourpicker_read_dialogue()` | Reads a dialogue's state |

The dialogue sends these messages to the task that opened it, which is the task it runs in:

| Message | Number | When |
|---|---|---|
| ColourPicker_ColourChoice | `0x47700` | OK is clicked with SELECT or ADJUST |
| ColourPicker_ColourChanged | `0x47701` | The colour changes, as the button type in the dialogue's flags asks (see [the dialogue](#813-the-colourpicker-dialogue)) |
| ColourPicker_CloseDialogueRequest | `0x47702` | A normal or toolbox dialogue is to close: OK or Cancel was clicked with SELECT, or its close icon was clicked |
| ColourPicker_ResetColourRequest | `0x47704` | Cancel is clicked with ADJUST |

A menu or submenu dialogue sends no CloseDialogueRequest. It closes itself and forgets its state instead.

Each dialogue is a Declaritive window with the id `colourpicker`, `colourpicker2` and so on, so script messages can drive it.

## 6. Interfaces required

| From | What Declaritive uses |
|---|---|
| [The Wimp client](K03-libriscos-wimp.md) | Task calls (`wimp_initialise()`, `wimp_close_down()`, `wimp_poll()`, `wimp_poll_idle()`); window and icon calls (create, open, open nested, close, delete, state, extent, title, force redraw, `wimp_redraw()` with a paint function); menus, sub-windows and menu windows; the icon bar; the caret and the pointer; `wimp_send_message()`, `wimp_ram_fetch()` and `wimp_ram_transmit()`; drags, solid drags and DragASprite; text and font measurement; the `wimp_paint_*` calls; `wimp_register_pre_filter()` and `wimp_register_post_filter()` |
| [The Wimp protocol](K02-wimp-protocol.md) | The mirror (window outlines, modifier keys, the icon bar's task map) and the event layout, including the extended Scroll_Request |
| [wimpd](K01-wimpd.md) | Clicks reported as the buttons pressed (4, 2 or 1) whatever the icon's button type; the wheel sent as Scroll_Request in lines times 4; icons drawn in the theme; the theme-changed broadcast `0x53D00` |
| [The OS layer](K04-libriscos-os.md) | `ro_leaf_name()` for a save's leaf name |
| [ROSAPPS](K14-rosapps.md) | `rosapps_bind()`, `rosapps_session_of()`, `rosapps_info()` and `rosapps_send()`, to show an engine's page in a surface and pass it input |
| [The look](K10-gfx-look.md) | `riscos::paint_look()` for the theme's highlight colour and scroll bar width in the tree; Skia for picture-widget pixels and PNG pictures, which are painted with `wimp_paint_pixels()`; `riscos::paint_canvas()` for the tree's scaled icons |
| [The SWI layer](K05-swi-layer.md) | The SWI table, its low memory ring below 2 GB, and the event kept by Wimp_Poll |
| BOX's Declaritive checkout | `json.c`, `spec.c`, `layout.c` and their headers, compiled unchanged |
| [Build and test](K20-build-test.md) | The Makefile rules, `tests/suites.tab` and the runners |
| Linux and libc | `clock_gettime(CLOCK_MONOTONIC)`, `getpid()`, `getenv("TMPDIR")` for the scrap and memory-transfer files, `sched_yield()`, `nanosleep()` and standard files |

## 7. Data structures

### 7.1 Nodes and windows

The node and window structures are BOX's, from `decl.h`.

A **node** (`decl_node`) is one element of the spec tree. It holds its type, its flags, its id, its event name, its text, label, value, help, sprite and options, and its children. Layout fills in its boxes: the node's box, its label's box and its control's box, in OS units from the top left of the work area with y going down. Declaritive records the node's icons in `icon[]`, with each icon's role in `irole[]` and an argument in `iarg[]`. A role says what the icon shows, such as a label, a field, a list row, a tab or a scroll track. The argument is the option, line, row or column, and a table cell uses row times 64 plus column. A surface node also holds its child window, its bound engine session and its last size.

A **window** (`decl_window`) holds its Declaritive handle, its Wimp handle, its task, its id and title, its flags, its sizes, its tick, its save-box fields, its body and menu, its icon bar icon and menu, a map from icon to node, its four panes, and, for a pane, its owner and side. Panes share their owner's handle.

ROSLIN adds two side records, kept in lists by node and by window:

| Record | Fields |
|---|---|
| `surface_extra` | `scrolls`, `fixed`, `keys_only`, the page size and pixels per millimetre, the program's caret, the extent, the viewport, `drawn`, `whole`, `outer` and the card ground colour |
| `window_extra` | the menu title, the `at` position, `menufirst` and its position, `fit` and whether it scrolls, the `size` and `nobars`, `leafok`, and `no_scroll` |

### 7.2 The task record

A `decl_task` holds all per-task state:

- the list of windows;
- the open menu: its kind (`MK_NONE`, `MK_WINDOW`, `MK_ICONBAR` or `MK_SELECT`), window, node and the chain of menu blocks;
- a slider or thumb drag, a surface drag and pointer tracking for bound surfaces;
- the save box transfer: references, the acknowledged path, the memory-transfer state and the kept temporary file;
- the outgoing transfers for a save and for the clipboard, and one incoming transfer;
- the clipboard text and the paste state;
- the window and node that opened a ColourPicker;
- the wheel gesture's owner and the time of the last wheel event;
- the field that has the caret, when it reports each change;
- buffers for event strings and for `decl_get()`;
- the queue of operations and the poll word.

One process is one task, so the list normally holds one record.

### 7.3 Transfers

| Structure | Fields |
|---|---|
| `ram_out` | The data, the offset reached and the reference of the last RAMTransmit |
| `ram_in` | The kind (`IN_DROP` or `IN_PASTE`), the kept DataSave message, the buffer, its length and capacity, the amount asked, the fetch reference, whether anything was fetched, the acknowledgement reference, and the window, node id and file type the data is for |

### 7.4 Kept text

- `spec_copy` keeps the spec text of each window by handle, so that help can be read from it later.
- `menu_help` keeps menu-item help set at run time, by handle and item id. The id `\001iconbar` holds the icon bar menu's help.

### 7.5 Widget state

| Structure | Where | Contents |
|---|---|---|
| `Pic` | `decl_pic.cpp` | A picture widget's kind, a copy of its spec, its items (value, title, help, shows, picture), the selection, the grid's parameters, card fields, swatches, a lamp's or fold's state, and parts |
| `Tree` | `decl_tree.cpp` | Columns, header, multiple selection and menu flags, row height, indent, visible rows, the rows by id, the roots, the list of rows shown, the cursor and anchor, the sort key and direction, the vertical scroll, the child window and its size, and the text typed so far |
| `Row` | `decl_tree.cpp` | Id, cells, a number (a bar's fraction or a sort value), icon, help, colour, open, lazy, bold, shaded and selected flags, parent, children, depth and index in the shown list |
| `Col` | `decl_tree.cpp` | Key, title, width, alignment, kind, whether it sorts, and its place |
| `picker` | `decl_picker.c` | A dialogue's handle, Declaritive window, Wimp window, type, flags, id, title, model, component values, RGB colour, the None state and whether a drag is under way |

### 7.6 The operations queue

A `decl_op` is one queued operation: `OP_SET`, `OP_PATCH`, `OP_UPDATE` or `OP_PRESS`, with a window and three strings. The queue runs on the next null or poll-word event. It is filled only by `ds_press()`, which neither `declaritive.h` nor the SWI table calls, so a ROSLIN program's queue stays empty.

## 8. Behaviour

### 8.1 Creating a window

1. `ds_create()` finds the task record for the current task, and makes one if the task has none. When the process has no current task, because neither `decl_initialise()` nor `ds_adopt()` has run, it fails with error `0xC0383`.
2. `pic_translate()` parses the spec and rewrites ROSLIN's node types. A widget without an id is given the id `pic-N`.
   - Each picture widget becomes a `canvas` of its natural size that carries a `pic` object, and keeps the keys `event`, `hidden`, `enabled`, `disabled`, `grow`, `help` and `visible`. A picture grid, a `sections` list and a parts bar without a width are aligned to fill unless the spec gives an alignment.
   - A `fold` becomes a stack (`ID/fold`) of a canvas (`ID`) and its content. The content keeps its own id, or is given `ID/content`.
   - A `sprite-row` becomes a row of an image (`ID/sprite`), a text (`ID/text`) and the children.
   - A `tree` becomes a `surface` that carries a `tree` object, aligned to fill unless the spec says otherwise.
   - A window with `fit: true` loses any `resizable` key and has `resizable` set to false.
3. BOX's `decl_read_window()` reads the translated text, or the original text when the spec is not JSON. If it fails, the call fails with error `0xC0382` and the reader's message.
4. `note_extras()` reads ROSLIN's extra keys. The picture widgets and trees attach their state to their nodes by id. Nodes named by sections and folds are shown or hidden.
5. `create_wimp_window()` lays the window out (see [section 8.2](#82-layout-and-window-size)), works out its size and creates the Wimp window. It then calls `make_icons()`, which walks the node tree in order and makes the icons, so that a box lies under what it holds. Last, it creates each pane's window and icons.
6. Declaritive makes the icon bar icon if the spec asks for one.
7. If step 5 or step 6 fails, Declaritive deletes the main window's icons and Wimp window, frees the window and returns the error.
8. The window gets the next handle, its tick is scheduled, and the spec text as given is kept.
9. If the spec says `open: true` and `flags` bit 0 is clear, the window opens centred. If this open fails, the call returns the error and the window stays made but closed.

```mermaid
sequenceDiagram
    participant P as Program
    participant A as decl_api.c
    participant W as decl_wimp.c
    participant T as pic_translate
    participant R as BOX spec.c and layout.c
    participant L as libriscos
    P->>A: decl_create(flags, spec)
    A->>W: ds_create
    W->>T: translate ROSLIN node types
    T-->>W: spec of BOX node types
    W->>R: decl_read_window
    R-->>W: node tree
    W->>R: layout and arrange
    W->>L: wimp_create_window
    W->>L: wimp_create_icon for each part
    W->>L: pane windows and their icons
    W-->>A: handle, Wimp handle
    A-->>P: NULL or error
```

### 8.2 Layout and window size

Layout uses BOX's `decl_layout_window()` and `decl_arrange_window()`, with the Style Guide sizes from `decl.h`. Text is measured with `wimp_text_width()`. Headings use Homerton.Bold at 14 points, found with `wimp_font_find()`.

1. Panes are laid out first.
2. A grid shows at most its columns times 256 children. The columns are clamped to 1 to 32. Further children are hidden.
3. Arrangement repeats up to three passes, because a picture grid's height depends on its width.
4. The window's visible width is the larger of its width and its least width.
5. The visible height depends on the window's kind:
   - a fit window is as tall as its contents, unless the contents are taller than the screen less 200 OS units, in which case the window is that tall and has a scroll bar and a size icon;
   - a resizable window whose spec gives a height takes that height, but no less than its least height, and is otherwise as tall as its contents;
   - a resizable window's height is then capped at the screen height less 128 OS units;
   - other windows take the larger of the spec's height and their contents' height.
6. A new window is centred on the screen.

A fit window with a pane is laid out as an ordinary window.

The window flags are `0x80000000`, `0x02` and `0x04000000`, with `0x01000000` unless the window is a save box. A closable window adds `0x02000000`. A resizable window adds `0x20000000`, `0x10000000` and `0xC000`. A window that scrolls a document page adds `0x40000000` and `0x08000000`. A window given a `size` that fits on the screen drops `0x40000000`, `0x20000000`, `0x10000000` and `0x08000000`. A window with `scrollbar: false` drops `0x10000000` (the vertical scroll bar) and adds `0x40000000`, a horizontal scroll bar that carries the size icon. Declaritive sets `0x10` (auto-redraw) unless some node needs drawing, and `0x1000` when the window takes keys. The colour bytes are `{7, 2, 7, 1, 3, 1, 12, 0x82}`. The last byte is the extra flags: bit 1 asks for RISC OS 5's extended scroll requests, and bit 7 asks for the wheel in lines.

A pane's window has the flags `0x80000000` and `0x20`, with `0x10` unless a node needs drawing, the same colour bytes, no title, and an extent of the screen's size. The toolbar is opened nested across the top of its owner. The side and bottom panes are opened beside the owner's outline when the screen has room, and inside its visible area when it has not.

A **relayout** lays the window out again after a change. A non-structural relayout only moves and resizes icons and refreshes their texts and states. It falls back to a structural relayout, which deletes and recreates every icon, when the icons wanted differ in number, role or argument from those that exist, or when a new text does not fit in the icon's 256-byte buffer. The caret is put back after a structural relayout.

A window whose furniture must change, such as a fit window that gains or loses a scroll bar, or a sized window that gains or loses its bars, is remade. Its Wimp handle then changes, and `get wimp` gives the new one.

### 8.3 Dispatching an event

`decl_dispatch()` first checks for a script message (section 8.10). Otherwise it copies the event's words into a block of 64 `int`s, because dispatch writes replies into the block, and calls `ds_dispatch()`. It then records the next mask and time, fills the result, and offers the result to the ColourPicker's hook, which may take it.

`ds_dispatch()` handles each reason as follows:

| Reason | Handling |
|---|---|
| Null and poll word | A pasted text that is ready is given as `DECL_EV_PASTE`. Queued operations run. A poll word event that is not Declaritive's own gives `DECL_EV_NOTOURS`. On a null event Declaritive then gives an owed resize event, follows a surface drag, reports the pointer to bound surfaces when no surface drag is under way, follows a slider drag or thumb drag, checks every 10 cs a field that reports each change, and gives the first window tick that is due as `DECL_EV_TICK`. Each step that makes an event ends the handling. |
| Redraw | Its own window is drawn with `wimp_redraw()` and Declaritive's paint function. A tree's child window is drawn by `tree_paint()`. Another surface draws its canvas commands and the program's caret, or is cleared. |
| Open request | A pane places all panes of its owner. A window is clamped to its least size, arranged again, given its extent and reopened, with its surfaces and panes placed. Its icons are rebuilt if its size changed. A tree's child window updates the tree's scroll. |
| Close request | The panes and surfaces close, and the result is `DECL_EV_CLOSE`. |
| Mouse click | An icon bar click opens the icon bar menu (MENU) or gives `DECL_EV_ICONBAR` with `select` or `adjust`. A click in a window goes to `click()` (section 8.4). A tree or surface click goes to the tree or the surface. |
| User drag box | A save drag ends with a drop, or a surface drag ends. |
| Key pressed | The key goes to `key()`, the tree or the surface (section 8.5). |
| Menu selection | The menu's chosen item is turned into an event. |
| Scroll request | The wheel is handled (see [section 8.11](#811-wheel-scrolling)). |
| Gain and lose caret | A surface redraws its caret, and a field that reports changes gains or loses the focus. |
| Messages | Memory transfers are handled first, then the clipboard, then Quit, DataSaveAck, ColourChoice, theme changed, MenuWarning, MenusDeleted, DataLoad and HelpRequest. A message that comes back unanswered goes only to the memory transfers and the clipboard. |

`ds_poll_wants()` then works out the next poll mask. Null events are enabled when operations are queued, a drag is under way, a resize is owed, a paste is ready, or a window's tick, a field that reports changes, or a bound surface wants one. Bound surfaces are polled every 5 cs, which is 20 times a second. The mask always excludes pointer entering and leaving.

`decl_api.c` works the mask and the next time out again after each event, and also after a window is made, after `decl_open()`, and after `decl_set()` of a `tick`, so that a window's tick made before the program's first poll gets its null events. It turns the next time into `idle_ms` as the difference from the present time times 10, capped at 2,000,000,000 ms. `decl_poll()` calls `wimp_poll()` when the mask excludes null events or `idle_ms` is 0, and `wimp_poll_idle()` otherwise.

```mermaid
flowchart TD
    Poll["wimp_poll event"]
    Script{"script message 0x53D10?"}
    Reply["carry out, reply 0x53D11"]
    Copy["copy to int blk[64]"]
    Disp["ds_dispatch"]
    Ours{"Declaritive's?"}
    Not["DECL_EV_NOTOURS"]
    Hook{"picker hook takes it?"}
    None["DECL_EV_NONE"]
    Ev["named event, mask, idle_ms"]
    Poll --> Script
    Script -- yes --> Reply
    Script -- no --> Copy --> Disp --> Ours
    Ours -- no --> Not
    Ours -- yes --> Hook
    Hook -- yes --> None
    Hook -- no --> Ev
```

### 8.4 A click on an icon

wimpd reports a click as the buttons pressed, whatever the icon's button type (see [wimpd](K01-wimpd.md)). `wimp_buttons()` converts SELECT and ADJUST on icons of button types 5 to 11 into RISC OS's single-click code, the buttons times 256. A MENU click opens the window's menu, or the menu of a pane's owner, at the pointer's x less 64, when there is a menu.

Otherwise Declaritive finds the node from the icon, and ignores the click if the node or an ancestor is disabled. It then acts by the icon's role:

| Role | Result |
|---|---|
| Button, link, image | `DECL_EV_CLICK` with the text (a link gives its value) |
| Tool button | In a group, selects it and releases the others, with `DECL_EV_CHANGE` and the id. A toggle button flips, with `DECL_EV_CHANGE` 1 or 0, and shows or hides the node it names. Any other tool button gives `DECL_EV_CLICK` with its text or id. |
| Colour swatch, hex or pick | Opens the ColourPicker as a menu |
| Checkbox | Toggles, `DECL_EV_CHANGE` |
| Radio | `DECL_EV_CHANGE` with the option's value and its index. A click on the option already chosen gives no event. |
| Number arrows | Steps the value, with ADJUST stepping the other way, `DECL_EV_CHANGE` |
| Slider well | Starts a drag that null events follow, with `DECL_EV_CHANGE` whenever the value moves |
| Select display or pop-up | Opens a pop-up menu to the right of the control |
| List or table row | A double click gives `DECL_EV_CLICK`. A single click selects, `DECL_EV_CHANGE` with the row's value or id and its index. A drag gives nothing. |
| Tree column title | Sorts the tree by that column |
| Scroll arrows and track | Scroll by a line or a page, or start a thumb drag |
| Tile | `DECL_EV_CLICK` with the tile's value or id |
| Tab | Selects the tab and lays the window out again, `DECL_EV_CHANGE` |
| Canvas | A picture widget's click, or `DECL_EV_CANVAS` with value `"x,y"`, the coordinates in `x` and `y` and the button in `number` |
| Save box icon, OK, Cancel | Starts a save drag, saves, or closes the box |

### 8.5 Keys

`key()` handles a key press in one of Declaritive's windows:

1. In a save box, Return means OK and Escape means Cancel.
2. Return in a colour field reads `#RRGGBB` and gives `DECL_EV_CHANGE`.
3. Return gives `DECL_EV_CLICK` on the default button, with `number` 4, if there is one. Otherwise it gives `DECL_EV_SUBMIT` for the field.
4. Escape gives `DECL_EV_CLICK` on the cancel button, with `number` 4, if there is one.
5. With the caret in a field, Tab (`0x18A`, or 9) and Down (`0x18E`) move the caret to the next writable field, and Shift-Tab (`0x19A`) and Up (`0x18F`) move it to the previous one. The fields wrap round. At most 64 fields take part, and the move needs at least two.
6. Page Up (`0x19F`) and Page Down (`0x19E`) scroll by a page, and Ctrl-Up (`0x1AF`) and Ctrl-Down (`0x1AE`) scroll to an end. The first view around the caret that can move does, and then the window.
7. In a window with `keys: true`, any other key gives `DECL_EV_KEY` with the code in `number` and the node's id, or the window's id when the caret is in no node. In other windows it is passed on with `wimp_process_key()`.

A key in a surface goes to the surface's engine and gives `DECL_EV_KEY`, except F12 alone or with Shift or Ctrl (`0x1CC`, `0x1DC`, `0x1EC` and `0x1FC`), which are passed on with `wimp_process_key()`.

### 8.6 Setting a property

`ds_set()` reads the value as JSON for the properties that take structures (`options`, `rows`, `columns`, `items`, `parts`, `colours`, `picture`, `update`, `children:*` and `add*`), and as text for the rest. Then:

1. If the id is `""`, or is the window's own id and no node has that id, the property is a window property: `title`, `clipboard`, `paste`, `saved` (on a save box only), `iconhelp`, `tick`, `menutitle`, `menufirst`, `openmenu` (`"X Y"` on the screen, or `""` for where MENU was last clicked over a surface), `leafok`, `at "X Y"`, `size "W H"` or `scroll "SCX SCY"`. Any other name gives error `0xC0385`.
2. Otherwise Declaritive looks for the node in the body and the panes. If there is none, it looks for a menu item in the window menu and then the icon bar menu. A menu item's properties are `checked`, `enabled`, `disabled`, `text`, `items` and `help`, and any other name on a menu item is accepted and ignored. If there is neither a node nor an item, the call fails with error `0xC0386`, "no node ID in window WID".
3. A properties pane's `rows` update the values in place when the rows have the same shape, skipping the field being typed in, and rebuild the rows when they do not.
4. A surface's `page`, `caret`, `commands`, `input`, `extent`, `drawn` and `whole` go to the surface. `bind` binds an engine (section 8.9).
5. A tree's properties go to the tree, and a picture widget's to the picture widget.
6. Any other property goes to BOX's `decl_set_prop()`. A positive result asks for a relayout, 0 for a redraw, and a negative result gives error `0xC0385`, "ID has no property P".
7. A tool button checked in a group releases the others. A list or table selection is scrolled into view.
8. When a step asked for a relayout, the pane or window that holds the node is laid out again, by moving icons where it can (see [section 8.2](#82-layout-and-window-size)).

`size "W H"` that fits within the screen width less 16 and the screen height less 200 OS units removes the window's scroll bars and size icon. A size that does not fit keeps the bars, and each dimension that exceeds the room less 40 is cut to the room less 40. The window is remade when the presence of the bars changes.

`decl_patch()` sets each property of each id in turn, in the same way. A string value is passed as text, `true` and `false` as `1` and `0`, and any other value as its JSON. The first error stops the patch.

`ds_get()` reads properties as follows:

- With the id `""`, a window gives `title`, `open`, `id`, `scroll "SCX SCY"`, `menutitle` and `wimp`. Any other name gives error `0xC0385`.
- A menu item gives `help`, `checked`, `enabled` and `text`.
- A surface gives `caret "X Y H"`, `page "W H PPMM"` and `extent "W H PP"`.
- A tree gives its own properties, and `title:N` gives the box of column N's title as `"X Y W H"`.
- A picture widget gives its own properties, and any other node gives BOX's `decl_get_prop()` properties.

### 8.7 Save boxes

A save box is a window of type `save-as`, with an icon to drag, a name field, OK and Cancel.

1. OK or Return checks the name. A name with no `/`, `.` or `:` is refused with the error box "To save, drag the icon to a directory display.", unless `leafok` is set and the name is not empty. Otherwise the result is `DECL_EV_SAVE` with the path as value.
2. Dragging the icon starts DragASprite when solid drags are on and the icon has a sprite, and a box drag of type 5 otherwise. Cancel or Escape closes the box.
3. At the drop, Declaritive sends Message_DataSave to the window or icon under the pointer, with the leaf name of the typed name (`Untitled` when it has none), the save's file type, and an estimated size of 0. A drop on the box itself or on no window sends nothing. A drop on an icon bar icon sends the message to the task that owns the icon, found in the mirror's icon bar map. The leaf is converted with `ro_leaf_name()` to the form the desktop shows.
4. On Message_DataSaveAck, Declaritive puts the path in the name field, unless the receiver marked it unsafe with a size of -1, and gives `DECL_EV_SAVE` with the path as value and the acknowledged size as number. The program writes the file and sets `saved`.
5. If the receiver asks by Message_RAMFetch instead, Declaritive gives `DECL_EV_SAVE` with a temporary file `$TMPDIR/roslin-ram-PID-N` as the value and -1 as the number. When the program sets `saved`, Declaritive reads that file, removes it and sends the data in parts by Message_RAMTransmit, one part to each RAMFetch. It keeps a copy in case a late DataSaveAck asks for a file instead, and then writes the copy to the acknowledged path and sends Message_DataLoad.
6. When `saved` follows an acknowledged save, Declaritive sends Message_DataLoad to the receiver as a recorded message.
7. Setting `saved` always closes the box, or the menu that holds it.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Dragging : drag the icon
    Dragging --> Sent : drop#58; DataSave sent
    Idle --> Writing : OK with a full path
    Sent --> Acked : DataSaveAck
    Sent --> ByMemory : RAMFetch
    Acked --> Writing
    ByMemory --> Writing
    Writing --> Closed : program sets saved#58; DataLoad or first RAMTransmit sent
    Closed --> [*]
```

The later parts of a memory transfer go out after the box has closed, each in answer to the receiver's next RAMFetch. A part that does not fill the receiver's buffer is the last.

### 8.8 Data arriving

**A dropped file.** Message_DataLoad on a window, an icon bar icon or a surface gives `DECL_EV_DROP` with the pathname as value, the file type as number and `y` 0. The event's id is the node under the pointer, or the window's id. Declaritive sends Message_DataLoadAck.

**Another task's save.** Message_DataSave with `your_ref` 0 to a window that is not a save box, to an icon bar icon or to a surface starts a memory transfer:

1. Declaritive sends Message_RAMFetch into a buffer of the estimated size plus 1 byte, when the estimate is above 0 and below 16 MB, and of 4096 bytes otherwise.
2. Each Message_RAMTransmit that fills the buffer doubles the buffer and fetches again. When the buffer has reached 256 MB, Declaritive stops, frees the data and shows "Not enough memory for the data."
3. If the first RAMFetch comes back unanswered, Declaritive replies with Message_DataSaveAck naming its own scrap file, `$TMPDIR/roslin-scrap-PID`, with size -1. On the following DataLoad it sends Message_DataLoadAck, reads that file and removes it. A later RAMFetch that comes back unanswered ends the transfer with no event.
4. When the data is complete, the result is `DECL_EV_DROP` with the data as value, its length in `x`, `y` 1 and the file type as number. The window and node are looked up again by handle and id, and the data is dropped if the window has gone.

`TMPDIR` defaults to `/tmp` when it is unset or empty.

**Paste.** Setting `paste` on a window takes Declaritive's own clipboard text if the task holds the clipboard. Otherwise Declaritive broadcasts Message_DataRequest with flags 4 for type `0xFFF`, as a recorded message. The holder's DataSave starts a memory transfer as above. The text, or an empty text when the request comes back unanswered, is given as `DECL_EV_PASTE` on the next null or poll-word event, with the text as value and its length as number.

```mermaid
stateDiagram-v2
    [*] --> None
    None --> Fetching : DataSave#58; RAMFetch sent
    Fetching --> Fetching : RAMTransmit filled buffer#58; double and fetch
    Fetching --> Done : short RAMTransmit
    Fetching --> Refused : buffer at 256 MB
    Fetching --> Scrap : first RAMFetch bounced#58; DataSaveAck with scrap path
    Fetching --> Refused : later RAMFetch bounced
    Scrap --> Done : DataLoad#58; read and remove scrap
    Done --> [*] : drop or paste event
    Refused --> [*]
```

**The clipboard.** Setting `clipboard` keeps the text and broadcasts Message_ClaimEntity with flags 4. Another task's ClaimEntity with bit 2 set drops the text. A DataRequest from another task with flag bit 2 set, while the task holds text, is answered with a DataSave of the text's length, type `0xFFF` and name `Clipboard`. The text then goes by file after a DataSaveAck, followed by a recorded DataLoad, or by memory after a RAMFetch.

### 8.9 Surfaces and engines

A **surface** is a node shown as a nested child window. The program draws in it, or binds it to a ROSAPPS engine's page.

1. Each shown surface gets a child window with flags `0x80000000`, no frame (title foreground colour 255), an extent of 8192 by 8192 OS units and work-area button type 10. Icon 0 covers it. A tree's surface adds a vertical scroll bar (`0x10000000`) and extra flags `0x82`.
2. `place_surfaces()` opens it nested in its parent window. Fixed and scrolling surfaces are linked to the parent's visible area. A surface that is hidden, has no size, or whose window is closed has its child window closed.
3. A scrolling surface makes the parent window's extent include the page, at 2 OS units to a pixel, and its child window scrolls with the window.
4. A bound surface calls `rosapps_bind()` at the surface's size in pixels, with `18000/25.4/2` pixels per millimetre unless the program gives a page size and resolution with `page`, or a viewport resolution with `extent`. A surface smaller than 8 by 8 pixels is not bound. The engine draws its page into shared memory, and wimpd shows it in the child window (see [ROSAPPS](K14-rosapps.md)).
5. A bound surface passes input to the engine as text lines, in page pixels: `press`, `dclick`, `drag` or `release X Y MODS` (Shift 1, Ctrl 2, Alt 4, ADJUST 8), `key CODE MODS`, and `pointer X Y`, or `pointer -1 -1` when the pointer leaves. A Latin-1 key from `0xA0` to `0xFF` is sent with `0x200000` added. With `input: "keys"` only keys and the pointer go to the engine.
6. The program also receives `DECL_EV_POINTER` with the value `press X,Y`, `move X,Y`, `release X,Y` or `menu X,Y`, in OS units from the surface's top left, `DECL_EV_KEY`, and `DECL_EV_RESIZE` with `size W,H` in OS units and the child window in `number`. The resize event comes on the next null event after the size changes, and the surface is bound again at that moment. A tree's surface gives no resize event.
7. MENU over a surface opens the window's menu. With `menufirst` set, or when the window has no menu, MENU gives a pointer `menu` event with number 2 instead, and the program can open the menu later by setting `openmenu`.

```mermaid
sequenceDiagram
    participant P as Program
    participant D as Declaritive
    participant E as ROSAPPS engine
    participant W as wimpd
    P->>D: set surface bind
    D->>E: rosapps_bind at surface size
    E-->>W: page drawn in shared memory
    W->>D: click in child window
    D->>E: press X Y MODS
    D->>P: DECL_EV_POINTER press X,Y
    W->>D: open request: new size
    W->>D: null event
    D->>E: bind again at new size
    D->>P: DECL_EV_RESIZE size W,H
```

### 8.10 Script messages

1. `script()` takes a message or recorded message whose action is `0x53D10`.
2. It splits the data, of the message size less 20 bytes, at NUL bytes into at most five fields.
3. It finds the window with `decl_find_window()`.
4. A `press` calls `decl_press()`, which acts at once. A `get` calls `decl_get()`. A `set` with five fields calls `decl_set()`.
5. It builds a reply of up to three NUL-terminated parts, cut to fit the message, rounds its size up to a multiple of 4, and sends it to the requester as an ordinary message.
6. It gives `DECL_EV_NONE`, with the poll mask and idle time worked out afresh, because a `set` of `paste` needs a null event.

`press()` acts by the node's type:

| Type | Press |
|---|---|
| Button, link, image | A click |
| Tile | A click with the tile's value or id |
| Tool button | As a click. A value first sets a toggle button's state, outside a group. |
| Colour | No value opens the ColourPicker. A value sets the colour and gives a change. |
| Checkbox | A toggle, or the value given |
| Radio group, select, list, tabs, table | Chooses the option given. With no value, a list or table gives a click with its current value, and the others do nothing. |
| Input, textarea | A submit, after setting the value given |
| Number input, slider | A change, after setting the value given |
| Canvas | A picture widget's press, or `DECL_EV_CANVAS` at `"x,y"` |
| Tree | A row id, `open ID`, `close ID` or `sort KEY` |

When no node has the id, menu item ids, `close` and `iconbar` can also be pressed. A menu item gives `DECL_EV_MENU`, or `DECL_EV_QUIT` for the id `quit`. `close` closes the window with `DECL_EV_CLOSE`. `iconbar` gives `DECL_EV_ICONBAR` with the value given, or `select`. A press that does nothing on an existing node gives `DECL_EV_NONE`.

### 8.11 Wheel scrolling

1. A Scroll_Request in which either direction has a low bit set comes from the Wimp's own scroll bars: 1 is a line and 2 is a page, and only the vertical direction has pages. Otherwise the directions are wheel lines times 4, and are divided by 4. With Shift held, vertical scrolling becomes horizontal.
2. Declaritive collects at most 12 candidate views: up to 10 scrolling nodes under the pointer, innermost first (list, table, textarea, scrolling picture grid, tree), then the window, then a pane's owner. Over a surface, the candidates are the surface's scrolling ancestors.
3. If a gesture has an owner and the previous wheel event came less than 40 cs before, only the gesture's owner scrolls, even if it cannot move.
4. Otherwise the first candidate that moves scrolls and becomes the gesture's owner.

A window's line is 32 OS units, and its page is its visible height less 32 OS units. A node's line is one of its rows, and its page is the rows it shows less one. Nodes do not scroll sideways.

### 8.12 Interactive help

Message_HelpRequest is answered with Message_HelpReply (`0x503`), with the help text found first in this order:

1. over a pop-up menu, the field's help or an ancestor's;
2. over another menu, the item's help set at run time, then the item's help in the kept spec;
3. over a tree's child window, the row's help, then the tree's and its ancestors';
4. over a picture widget, the help of the part under the pointer, then the node's or an ancestor's;
5. over another icon of a window, the node's help or the nearest ancestor's;
6. over the icon bar icon, `iconhelp` set at run time, then the spec's `iconbar.help`;
7. last, the window's own `help` from the kept spec.

When no text is found, Declaritive sends no reply.

### 8.13 The ColourPicker dialogue

1. `colourpicker_open_dialogue()` needs a current task, and fails with `WE_NO_TASK` without one. If the task did not call `decl_initialise()`, `ds_adopt()` starts Declaritive in it. The first use installs the result hook and Wimp_Poll pre- and post-filters.
2. The picker builds a spec: a slice canvas of 256 by 256 OS units in 16 by 16 cells, a model radio group of RGB, CMYK and HSV, a grid of a slider and a number field for each component (0 to 100 %, hue 0 to 359 degrees), a patch canvas of 200 by 56 OS units, a None checkbox shown only when the block asks for it, and Cancel and OK. The title defaults to `Colour picker`.
3. The dialogue is created closed and then opened. A menu dialogue opens with `wimp_create_menu_window()`. A submenu dialogue opens with `wimp_create_sub_window()`, or with `wimp_create_menu_window()` if that fails. A normal or toolbox dialogue is placed with its top left at the block's position, kept at least 8 OS units from the screen's sides, at most 48 below its top, and with its foot at least 140 above its bottom.
4. The post-filter sends events for the dialogue's window, and script messages that name it, into `decl_dispatch()`. The result hook takes every result of a dialogue's window and turns it into the picker's actions: a model change, a component change, a slice click, OK, Cancel and close (see [the messages](#57-the-colourpicker)). OK first takes any value typed in a field without Return.
5. ColourChanged follows the button type in bits 2 and 3 of the dialogue's flags. Type 1 sends it at each change outside a drag, and once when a slider drag ends, which the pre-filter detects. Type 2 sends it at every change, with flag bit 1 set during a drag, and again when the drag ends. Type 0 never sends it.
6. The pre-filter also forgets a menu or submenu dialogue whose window has closed, and asks for null events while a slider is dragged in a task that Declaritive was started in by `ds_adopt()`.
7. When a Declaritive colour node or swatch strip opened the picker, ColourChoice without the None flag updates it and gives `DECL_EV_CHANGE` with `#RRGGBB` and the colour as `&BBGGRR00` in `number`.

### 8.14 Theme changes

When the message `0x53D00` arrives, libriscos holds the new look. Declaritive measures and lays out every window again, then gives `DECL_EV_NOTOURS` so that the program can also act on the message.

### 8.15 Lifecycles

```mermaid
stateDiagram-v2
    [*] --> Read : decl_create
    Read --> Made : Wimp window and icons made
    Made --> Open : decl_open or open#58; true
    Open --> Closed : decl_close or close icon
    Closed --> Open : decl_open
    Open --> Open : relayout, update, remade with a new Wimp handle
    Made --> Deleted : decl_delete
    Open --> Deleted : decl_delete
    Closed --> Deleted : decl_delete
    Deleted --> [*]
```

A task starts with `ds_initialise()` or `ds_adopt()`, and ends with `ds_closedown()`, which frees the windows and calls `wimp_close_down()`. `ds_task_gone()` frees the records without Wimp calls.

A tree whose node is freed becomes an orphan. The next tree made with the same id inherits its open rows, selection, sort, scroll and cursor. At most 16 orphans are kept.

## 9. Concurrency and resources

Declaritive is single-threaded and works within one process. One process is one Wimp task. All state lives in file-level static variables in `decl_wimp.c`, `decl_pic.cpp`, `decl_tree.cpp`, `decl_picker.c` and `decl_api.c`, and none of it is locked. A program must call Declaritive from one thread.

The only state shared with another process is wimpd's mirror, which Declaritive reads and never writes (HLD-R02). The mirror is guarded by a [seqlock](../glossary.md#s). Declaritive retries a read up to 100,000 times. After 64 tries it yields the processor, and after 1000 tries it sleeps 50 µs between tries. It reads window outlines, the modifier keys and the icon bar's task map in this way.

A flag stops `place_panes()` from recursing when a pane's relayout places panes again. The event block given to `ds_dispatch()` is a copy, because dispatch writes replies into it.

Strings given in a `decl_result` or by `decl_get()` are valid until the next Declaritive call. The error block is one static block, valid until the next call.

Declaritive holds these resources for each window: one Wimp window, its icons, a child window for each shown surface, a window for each pane, an icon bar icon if asked for, and the kept spec text. It holds temporary files only during a transfer.

## 10. Errors and failure

Each call returns NULL or a pointer to one static error block, which `ds_error()` fills. Its number is `0xC0380` plus a reason, and its text is made with `vsnprintf()` into 252 bytes. The painter registry's error is a separate fixed block with the same layout.

| Reason | Number | Texts |
|---|---|---|
| 1 | `0xC0381` | "Declaritive has no room for a task", "Declaritive has no room for a window's icons", "Declaritive has no room" |
| 2 | `0xC0382` | The spec reader's message; "the patch is not JSON: ..."; "a patch is an object of ids"; "a properties pane's rows are a JSON list"; "a properties row: ..."; "the commands are not JSON" |
| 3 | `0xC0383` | "Declaritive_Create is for a Wimp task: call decl_initialise first" |
| 4 | `0xC0384` | "Declaritive window N not known"; "no Declaritive window called X"; "Declaritive window N has no Wimp window" |
| 5 | `0xC0385` | "no property named"; "a window has no property P"; "ID has no property P"; "ID cannot have its P set to that"; "size is W H"; "scroll is SCX SCY"; "page is W H PPMM"; "extent is W H [PPMM]"; "a painter needs a name" |
| 6 | `0xC0386` | "no node ID in window WID"; "press what? Give a node's or a menu item's id"; "no node or menu item ID in window WID" |
| 9 | `0xC0389` | "WHAT: libriscos error N", for a failed libriscos call, including "Wimp_Poll: libriscos error N" from `decl_poll()` |

The SWI layer copies the error into its own block before it returns it.

Failure handling:

- A create that fails while making the window, its icons, its panes or its icon bar icon deletes the main Wimp window and its icons and frees the window. A create whose final open fails returns the error and keeps the window.
- A failed icon rebuild during dispatch is not reported. A relayout's error is returned only from `decl_set()`, `decl_patch()` and `decl_update()`.
- A late or unmatched DataSaveAck, RAMFetch or RAMTransmit is ignored, because each transfer checks the message's reference against the one it recorded.
- Deleting a window clears every reference to it held by a save, a paste, a menu, a drag, the focus or the ColourPicker.
- A drop whose data completes after its window changed looks the window and node up again by handle and id.

The user sees two error boxes: "To save, drag the icon to a directory display." and "Not enough memory for the data."

The ColourPicker calls return libriscos's codes `WE_BAD_REQUEST`, `WE_NO_TASK`, `WE_NO_ROOM` and `WE_BAD_HANDLE`. A failure to make the dialogue's window is printed to standard error as `colourpicker: TEXT`.

## 11. Configuration

### 11.1 Build

- The build variable `DECL` names BOX's Declaritive checkout, `/Volumes/xc/BOX/src/declaritive` by default. `json.c`, `spec.c` and `layout.c` are compiled from `$(DECL)/module/c`, with `$(DECL)/module/h` on the include path.
- `declaritive/decl_pic.cpp` and `declaritive/decl_tree.cpp` are in `LIB_SRC` and are compiled as C++20 with Skia.
- `declaritive/decl_wimp.c`, `declaritive/decl_api.c` and `declaritive/decl_picker.c` are compiled as C11.
- All of them go into `out/<target>/lib.a`, which every program links.
- The C examples `!Find` and `hello` are built from the checkout. The BBC BASIC examples from `$(DECL)/examples/basic` and `declaritive/examples` are staged into `!BASIC.Examples`.

### 11.2 Spec switches

A spec configures each window with the keys in [section 5.4](#54-the-spec-format). A program can change these window settings at run time with `decl_set()`: `menufirst`, `leafok`, `at`, `size`, `scroll`, `tick`, `menutitle` and `iconhelp`.

### 11.3 Environment

| Variable | Use |
|---|---|
| `TMPDIR` | The directory of the scrap file and the memory-transfer files, `/tmp` when unset |
| `ROSLIN_SWI_TRACE` | Makes the SWI layer print its SWI calls, each Wimp_Poll event and each Wimp_ReportError to standard error |

## 12. Security

- Incoming data by memory is held in a buffer that grows to at most 256 MB. The sender's size estimate sets the first buffer only when it is below 16 MB (K13-R12, K13-R13).
- On the scrap-file path Declaritive reads and removes only `$TMPDIR/roslin-scrap-PID`, the file it named, never the path in the DataLoad message. A sender therefore cannot make Declaritive delete an arbitrary file (K13-R14).
- A save box writes to the path in the receiver's DataSaveAck. This trust is part of RISC OS's data transfer protocol.
- Any task can press, get and set any Declaritive window of a process with script messages. The messages are not authenticated. This is how panels are tested and automated.
- Message fields are read with `strnlen()` bounded by the message's size less 20 bytes. The ColourPicker's filter matches window ids exactly.
- The SWI layer's dispatch block lies in a ring below 2 GB, valid until the ring wraps.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Icon text | 256 bytes |
| Icon validation string | 128 bytes |
| Event name, id, value | 64, 160 and 1024 bytes |
| `decl_get()` buffer | 1024 bytes |
| Help reply | 236 bytes, 235 characters |
| Menu title | 12 characters; `Menu` when empty; a pop-up is titled by its label or `Choose` |
| Menu item | text width plus 48 wide, 44 OS units high |
| Grid | columns clamped to 1 to 32; at most columns times 256 children shown |
| Table | 16 columns |
| Icon argument (option, row, tab index) | 32767 |
| Fields cycled by Tab | 64 |
| Wheel candidate views | 12 |
| Incoming data | first buffer from the estimate below 16 MB, otherwise 4096 bytes; refused at 256 MB |
| Picture pixel cache | cleared above 400 entries; a rendered side from 1 to 4096 pixels |
| Tree orphans | 16 |
| Mirror read retries | 100,000 |

| Time | Value |
|---|---|
| Wheel gesture | 40 cs |
| Field change check | every 10 cs |
| Bound surface pointer | every 5 cs |
| Tree type-to-find | 1000 ms |
| Idle wait cap | 2,000,000,000 ms |

The Style Guide sizes come from BOX's `decl.h`. Among them are a gap of 8, padding of 16, a label of 44, a button of 52, a field of 52 by 200, an option of 44, a list row of 44, a tab of 52 and a scroll bar of 40 OS units. A resizable window can be made no shorter than 240 OS units, or than its contents when they are shorter. A resizable window with a toolbar or `scrollbar: false`, and a pane, can be made no shorter than its contents. A list shows (height - 8)/44 rows, a table one fewer for its header, and a textarea (height - 12)/40 lines.

The tree keeps its rows by id in a hash map and paints only the visible rows. Its row height is at least 24 (default 44), its indent 32, and its visible rows 8 by default. A tree's surface defaults to a width of 2 × 4 + 40 plus each column's width (280 when unset), and a height of 8, plus 44 for a header, plus the visible rows times the row height. Rows changed by id with `update` are drawn again only when they are in view.

## 14. Verification

| Suite | Program | Covers |
|---|---|---|
| `decltest` | `tests/decltest.cpp` | The widgets of `gfx/scenes/widgets.json` laid out and drawn in each theme, compared with pictures from BOX; events from the pointer and keys for a button, checkbox, radio group, field with Return, select pop-up, list box, tab, slider, toolbar, window menu and close icon; `decl_set()` and `decl_get()`; the picture widgets; refusal of an oversized HVIF icon and sprite; a grid of 400 rows. K13-R01, R02, R06, R07, R08, R18 |
| `decltest` | `tests/decltest_wheel.inc` | The wheel over a list, table, textarea, picture grid and tree on a page taller than its window; a scrolling surface larger than its window; gesture ownership; Shift and sideways scrolling; no scrolling of a view the pointer is not over. K13-R16 |
| `decltest` | `tests/decltest_tree.inc` | Two trees, with columns, sorting, a bar column, a lazy parent and multiple selection, driven by pointer, keys, wheel and properties; a timing with 10,000 rows |
| `pickertest` | `tests/pickertest.cpp` | The ColourPicker for a plain task (sliders, a slider drag, a typed value, a slice click, ColourChoice and ColourChanged), then for `!Appearance` driven by script messages. K13-R11, R21 |
| `tcl-decl` | `tests/rosappstest.cpp`, `tests/rosappstest_tclshell.inc` | Declaritive windows from Tcl: a script's window clicked, its menu chosen, typed into and closed, and a save box's icon dragged to a viewer. K13-R15 |
| `rosapps-examples` | `tests/rosappstest.cpp` | Declaritive's unchanged C examples `!Find` and `hello` through the SWIs on the boxes. K13-R09, R10 |
| `rosapps-sysinfo` | `tests/rosappstest.cpp` | Declaritive's unchanged Mojo example `!SysInfo`. |

`tests/suites.tab` names `decltest` (120 s on the host, 600 s on a box), `pickertest` (300 s and 300 s), `rosapps-examples` (300 s on a box), `rosapps-sysinfo` (300 s on a box) and `tcl-decl` (600 s on a box) (K13-R22). `tests/run-host.sh`, `tests/run-box.sh` and `tests/gate.sh` run them (see [build and test](K20-build-test.md)).

No suite checks the memory transfer limits (K13-R12, K13-R13) or the scrap-file rule (K13-R14) on their own.

## 15. Known limitations

- ROSLIN's Declaritive lacks three features of BOX's module: `*IconSprites` of the tool sprites, opening a window as a true menu (Open flag bit 2 opens it at the pointer), and the scrap file's type.
- The SWI table stops at Declaritive_Handles (`0xC038C`). Declaritive_Press, Declaritive_Find and Declaritive_Enumerate (`0xC038D` to `0xC038F`) are not answered, except Find in Mojo's own table.
- Declaritive_Validate reads its spec from R0 on ROSLIN, where BOX's module reads R1.
- Declaritive_Initialise gives its poll word as 0. There is no work queued from other tasks, and `decl_press()` acts at once.
- C examples that keep addresses in `int`s need memory below 2 GB, which the Mac host cannot give, so they run only on Linux.
- The tree's rows are all one height. Its cells are one line, cut with an ellipsis. Its columns cannot be resized. It has no row drag and no editing in place. Its sort mark is `^` or `v` in the title text.
- A picture grid's scroll bar is Declaritive's, scrolling by rows, not the window's. File pictures are sprite files or PNG only. Painters draw in screen pixels. A properties pane's rows cannot be picture widgets.
- A field whose text exceeds 256 bytes forces a structural relayout. An option, row or tab whose index exceeds 32767 gets no icon.
- `ds_dispatch()` ignores most layout errors raised while it handles an event.
- A fit or sized window whose furniture must change is recreated, and its Wimp handle changes.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), and its [layers](../01-high-level-design.md#5-architecture-in-layers) and [kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [The glossary](../glossary.md)
- [wimpd](K01-wimpd.md), which draws the icons and sends the events
- [The Wimp protocol](K02-wimp-protocol.md), for the mirror and the event layout
- [The Wimp client](K03-libriscos-wimp.md), through which Declaritive makes every window and icon
- [The OS layer](K04-libriscos-os.md), for leaf names and `$TMPDIR`
- [The SWI layer](K05-swi-layer.md), which answers the Declaritive SWIs
- [The look](K10-gfx-look.md), for the theme and Skia drawing
- [ROSAPPS](K14-rosapps.md), whose shell uses Declaritive and binds engines to surfaces
- [BBC BASIC](K15-bbc-basic.md), which calls the Declaritive SWIs through `SYS`
- [Build and test](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md), [Appearance and Display](../minor/M02-appearance-display.md), [Network settings and the Keyring](../minor/M03-network-keyring.md), [Help](../minor/M04-help.md), [Music](../minor/M12-music.md) and [the desktop gadgets](../minor/M13-gadgets.md), which are Declaritive programs
- [The language runtimes](../minor/M08-languages.md) and [the development tools](../minor/M09-dev-tools.md), which give Declaritive to scripts
- `docs/ui/WIDGETS.md` and `docs/ui/TREE.md`, the program authors' guides to the picture widgets and the tree

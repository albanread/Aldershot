# Declaritive

## Introduction and Overview

Declaritive is ROSLIN's library of declared windows. A program describes a window in JSON, as a tree of containers and controls, and Declaritive lays it out to the RISC OS Style Guide, creates ordinary Wimp icons for it, draws what icons cannot show, and turns each Wimp event into a named event, such as a click on `ok` or a change of `volume` to 40. The program polls as any task does and passes each event to Declaritive.

Declaritive runs inside the program's own process and has no server. It talks to `wimpd` only through libriscos. Most of ROSLIN's desktop programs are written with it: !Appearance, !Network, !Display, !Free, !Help, !Keyring, !Printers, the Task Manager and the gadgets. The languages (BCPL, Beef, Dylan, Forth, Lisp, Logo, Lua, Modula-2, Mojo, Oberon, Python, Scheme, Smalltalk and Tcl) build their windows with it, and BBC BASIC and RISC OS C programs reach it through the Declaritive SWIs.

The spec format and the layout are BOX's, compiled unchanged, so the same JSON produces the same window on BOX, where Declaritive is a module, and on ROSLIN. The C interface is `declaritive/declaritive.h`.

Windows can be drawn in !Glazier, the layout editor, which stores them in files of type Glazier (&A8B) and generates a program's files from them. The book *Declaritive and !Glazier*, among ROSLIN's language manuals, describes every control with examples, and how to use !Glazier. This chapter is the reference for the C calls and the SWIs.

## Overview

A program:

1. calls `decl_initialise()`, which makes it a task;
2. creates each window from a spec with `decl_create()`, or from a file of layouts with `decl_load()`;
3. polls with `decl_poll()`, or with `wimp_poll_idle()` and then `decl_dispatch()`, and acts on each `decl_result`;
4. changes what a window shows with `decl_set()` and reads it with `decl_get()`;
5. ends with `decl_closedown()`.

Declaritive handles redraws, opens and closes of its own windows, menus, save boxes, dropped files, the clipboard, interactive help, the mouse wheel and keyboard focus. Anything left for the program is returned as an event.

Unlike the module, one process is one task. There is no poll word and no work queued from other tasks, and `decl_press()` acts immediately and returns the event it generates.

## Technical details

### The spec

A spec is a JSON object of type `window`. Its main keys are:

| Key | Meaning |
|---|---|
| `id` | The window's name, for `decl_find_window()` and script messages |
| `title` | The title bar's text |
| `body` | The tree of nodes |
| `menu`, `menuBar` | The window's menu |
| `iconbar` | An icon bar icon: its sprite, text, event, menu, help and side (`right`, or `left` among the discs) |
| `toolbar`, `left`, `right`, `bottom` | Panes kept against the window. A `left` or `right` with `"resizable": true` can be widened by dragging its inner edge, between its `minWidth` and `maxWidth` |
| `models`, `links` | Named values that nodes share, and what one node's change does to another: see below |
| `tick` | A tick event every so many centiseconds |
| `unsaved` | The number of documents that are not saved, set and read as the program runs. While it is above 0, Declaritive objects to a Message_PreQuit and the program receives a quit event with the id `prequit`. The event's number is 1 for the desktop's shutdown, and 0 where this program alone was asked. 0 lets a shutdown continue, `agree` lets it continue with the work unchanged, and -1 cancels it |
| `resizable`, `closable`, `keys`, `open` | The furniture, whether the window takes keys, whether it opens immediately |
| `width`, `height`, `padding` | The size |
| `help` | The window's help text |

A spec of type `save-as` creates a save box.

A menu's item is an object with an `id`, `text`, `event`, `checked`, `enabled`, `items` and `dialog`, or a string, or `"-"` for a line. Its event is named by its `event`, or by its `id` if it has none.

Every node has a `type` and an `id`, by which the program names it. A node may have `event`, the name of the event it generates, and `help`, its help text. The node types BOX's reader knows are:

| Kind | Types |
|---|---|
| Containers | `stack`, `row`, `grid`, `form`, `card`, `split`, `toolbar`, `tabs`, `properties`, `cards` |
| Furniture | `divider`, `spacer`, `text`, `heading`, `link`, `badge`, `image` |
| Controls | `button`, `checkbox` (also `switch` and `option`), `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `table`, `tool-button`, `colour`, `tile` |
| Drawn areas | `canvas`, `surface` |

ROSLIN adds its own node types, which are translated before BOX's reader sees the spec: the picture widgets `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `lamp`, `icon-button` and `parts-bar`; `fold`, a heading that shows or hides its content; `sprite-row`; `view3d`, a view of things with depth (volume 3, *3D scenes*); and the eight controls below. It also reads these keys:

| Key | On | Meaning |
|---|---|---|
| `fit` | window | The window is as tall as its contents and has no size icon |
| `scrollbar: false` | window | No vertical scroll bar |
| `toggleSize: true` | window | The toggle-size icon, for a window whose content does not scroll with it. One click enlarges the window to the whole screen, and another restores it. There is no horizontal scroll bar and no size icon, so a `size-grip` in its content acts as its size icon |
| `minWidth: n` | window | The least width, in OS units, that the window can be given, though its toolbar or foot pane is wider and is then cut off at the window's edge. For a program that hides some of its buttons in a narrow window: it hears of the new size only after the window has it |
| `plain: true` | window | The work area is drawn in its colour alone, without the theme's tile. This is for a window whose pictures are redrawn often, because the tile under them costs more than they do |
| `menuTitle` | window | The title of the window's menu |
| `scrolls` | surface | The surface's page scrolls with the window |
| `fixed` | surface | The surface stays in place while the window scrolls |
| `painter: NAME` | surface | The program draws it, with the function registered for the name by `decl_register_painter()` |
| `input: "keys"` | surface | A bound surface passes only keys and the pointer to its engine |
| `wheel: true` | surface | The wheel over the surface is a pointer event, `wheel LX LY`, and does not scroll the window |
| `f12: true` | surface | F12, alone or with Shift or Ctrl, is a key event of the program's |
| `drops: "text"` | surface | Text dragged over the surface from another program is a drop event |
| `history: true` | surface | Ctrl-Shift-V is passed on to the desktop, which opens the clipboard's history |
| `ground: "#RRGGBB"` | card, or a group with an id | The colour drawn behind it |

The eight controls are windows inside the program's window, and those whose contents can be longer than they are have their own scroll bars:

| Type | What it is | Its own properties |
|---|---|---|
| `tree` | Rows in rows, with columns, which can be dragged and sorted | `rows`, `columns`, `header`, `value`, `multiple`, `visibleRows`, `rowHeight`, `indent`, `sort`, `menu`, `drag`, `reorder`, `into`, `drop` |
| `rich-text` | Text with styles, typed in and undone, with line numbers, a language's colours, notes and a margin for marks where they are asked for | `text`, `content`, `styles`, `font`, `size`, `visibleLines`, `readOnly`, `undo`, `selectEvents`, `lineNumbers`, `firstLine`, `tabWidth`, `indents`, `brackets`, `wrapIndent`, `syntax`, `notes`, `margin` |
| `code` | The text of a program, in one font of one width. It has `rich-text`'s properties, presses and positions, and remains fast with a long file. Without `wrap` it does not wrap, it has no styles of its own, and its change event has the length in the number and an empty value. With `syntax` set to `markdown` its keys are Markdown's: Return in a list item, Tab and Return in a table's rows, Tab in a diagram | as `rich-text` but for `apply`, `remove` and `typing`; and `replace` may say `select`, what is selected after it |
| `document` | A page of Markdown to read, with links, tables, pictures and diagrams. A click on a link generates the event with `.link` after its name, with the address as its value. The user cannot change anything in it | `text`, `file`, `base`, `size`, `visibleLines` |
| `drawing` | Lines, boxes, ovals, polygons, text and sprites, which are clicked and dragged | `items`, `extent`, `background`, `actions` |
| `tiles` | Pictures with names, as many to a row as fit | `items`, `tileWidth`, `pictureSize`, `noteLines`, `columns`, `visibleRows`, `drag`, `scrolls` |
| `gradient` | The colours of a gradient in a strip, with a marker under it for each stop. A click chooses a stop, a drag moves it, a double click in the strip adds one, and a stop dragged off the strip is removed. Its value is `CHOSEN;PLACE RRGGBBAA;...`, with places from 0 to 100. A change event says what was done: `pick N`, `move N PLACE`, `add PLACE`, `remove N`, and `done` when a drag ends | `value` |
| `size-grip` | A window's size icon in the window's own content, for a window with `toggleSize`. A drag with Select resizes the window as the size icon's drag does. It has no value and generates no event | `size` |

They are changed as the program runs by setting properties that say what to do, such as a tree's `add`, `update` and `remove`, a text's `insert` and `apply`, and a drawing's `move`. K13 in ROSLINSPEC describes the design.

### Arranging

A child of a `grid` may name its cell with `row` and `column`, counting from 1, and span more than one with `rowSpan` and `columnSpan`. The others take the free cells in order.

A `split` lays its children side by side with a bar between each two. The user drags a bar, and the program receives a change event with the widths as its value when the bar is released. `sizes` sets and returns the widths.

`tabs` with `"wrap": true` continue on another row when they do not fit across the window. A `table`'s columns may each have a `width`, a `grow` and an `align`. `"wrap": true` on a `text` or a `heading` wraps its words on to further lines, and `"more": true` on an `input` adds a button that asks the program for a chooser.

### Links and models

A model is a named value. Each node with `"model": NAME` shows it. When the user changes one of them, the others follow, and the program receives a model event. The window's `models` gives each model its initial value. A model whose name begins `task.` is shared by all the program's windows.

A link is one entry of the window's `links`:

```
{ "when": "soundon.checked", "set": "volume.enabled" }
{ "when": "volume", "set": "said.text", "to": "{}%" }
{ "when": "@chosen", "set": "delete.enabled", "to": { "": "0", "*": "1" } }
{ "when": "reset!click", "press": "defaults" }
```

`when` is `ID.PROPERTY`, `ID` for its value, `ID!EVENT`, or `@MODEL`. `is` and `isnot` limit it to a value. The action is `set`, `press` or `report`, which sends the program a click event of that name. `to` is the value set: the same value if it is absent, `"!"` for the opposite, text with `{}` where the value is inserted, or a table of values. A link from a model that sets something is followed once when the window is created, so its effect holds from the start. Within one chain of changes a link fires at most once.

The events that links cause are returned by the polls after the one that began them, with `DECL_RF_LINKED` set in `flags`.

### Events

`decl_dispatch()` fills in a `decl_result`. Its `kind` is one of these:

| Kind | Value | Default name | Meaning |
|---|---|---|---|
| `DECL_EV_NOTOURS` | -1 | | The event is the program's own |
| `DECL_EV_NONE` | 0 | | Declaritive handled it; nothing for the program |
| `DECL_EV_CLICK` | 1 | `click` | A button, link, image, tile or list row was activated |
| `DECL_EV_CHANGE` | 2 | `change` | A control's value changed |
| `DECL_EV_SUBMIT` | 3 | `submit` | Return was pressed in a field |
| `DECL_EV_MENU` | 4 | the item's id | A menu item was chosen |
| `DECL_EV_CLOSE` | 5 | `close` | The close icon was clicked |
| `DECL_EV_ICONBAR` | 6 | the icon's event | The icon bar icon was clicked; the value is `select` or `adjust` |
| `DECL_EV_QUIT` | 7 | `quit` | Message_Quit arrived (the id is empty), a menu item with id `quit` was chosen, or the program has work not saved and was asked to leave (the id is `prequit`) |
| `DECL_EV_DROP` | 8 | `drop` | A file or another task's data arrived |
| `DECL_EV_TICK` | 9 | `tick` | The window's tick fell due; the number is the time in centiseconds |
| `DECL_EV_KEY` | 10 | `key` | A key in a window that takes keys, or in a surface |
| `DECL_EV_CANVAS` | 11 | `canvas` | A click on a canvas |
| `DECL_EV_POINTER` | 12 | `pointer` | Pointer activity in a surface |
| `DECL_EV_RESIZE` | 13 | `resize` | A surface changed size |
| `DECL_EV_SAVE` | 14 | the save box's event | A save box's data is to be written |
| `DECL_EV_PASTE` | 15 | `paste` | Pasted text has arrived; the number is its length |
| `DECL_EV_MODEL` | 16 | the model's name | A model has a new value, which is `value` |
| `DECL_EV_FRAME` | 17 | `start`, `draw` or `stopped` | A 3D view that was opened with no functions is to start, to draw a frame, or has stopped |

An event about part of a node, and not its value, has `DECL_RF_PART` set in `flags`, and a name with a word after the node's own. For example, a tree whose event is `files` generates `files.open` when a row is opened and `files.move` when rows are dragged, a drawing generates `.moved`, and a side pane made wider generates `ID.width`.

The `name` is the node's `event` key if it has one, otherwise the default name. The strings in a result are valid until the next Declaritive call.

### Data arriving

Data from other tasks arrives as `DECL_EV_DROP`, with the file type in `number`:

| Case | `value` | `x` | `y` |
|---|---|---|---|
| A file dropped (Message_DataLoad) | its path | | 0 |
| Another task's save to the window (Message_DataSave) | the data itself | its length | 1 |

Another task's save is fetched by memory transfer, into a buffer that grows as it fills, up to 256 MB, or through a scrap file if the sender cannot transfer by memory.

### Save boxes

A save box is a window of type `save-as`, with an icon to drag, a name field, OK and Cancel. When the icon is dropped on another task's window or icon, Declaritive sends Message_DataSave. When the receiver answers, the program receives `DECL_EV_SAVE` with the path to write as `value`. It writes the file and sets the box's `saved` property. Declaritive then sends Message_DataLoad and closes the box. OK with a full path in the name field generates `DECL_EV_SAVE` with that path. A name with no `/`, `.` or `:` is refused with "To save, drag the icon to a directory display."

When the receiver asks for the data by memory, `value` is one of Declaritive's own files and `number` is -1. The program writes that file and sets `saved` as for any save, and Declaritive sends what was written by RAMTransmit.

### Errors

Each call returns NULL, or a pointer to an error block that is valid until the next call. The number is &C0380 plus a reason:

| Number | Reason |
|---|---|
| &C0381 | No room for a task, a window's icons or another structure |
| &C0382 | The spec, a patch or a command is not valid JSON or not a valid spec |
| &C0383 | `decl_create()` before `decl_initialise()` |
| &C0384 | The window is not known, or has no Wimp window |
| &C0385 | A property that does not exist or cannot take that value |
| &C0386 | No such node or menu item |
| &C0389 | A libriscos call failed; the text names it |
| &C038A | A link could not be carried out, such as one that sets a property its control does not have; the text names it |

### The Declaritive SWIs

BBC BASIC and RISC OS C programs call Declaritive with SWIs, each of which calls one `decl_` function:

| SWI | Number | Call |
|---|---|---|
| Declaritive_Initialise | &C0380 | `decl_initialise()`; R2 on exit, the poll word, is 0 |
| Declaritive_CloseDown | &C0381 | `decl_closedown()` |
| Declaritive_Create | &C0382 | `decl_create()` |
| Declaritive_Delete | &C0383 | `decl_delete()` |
| Declaritive_Open | &C0384 | `decl_open()` |
| Declaritive_Close | &C0385 | `decl_close()` |
| Declaritive_Dispatch | &C0386 | `decl_dispatch()` of the last Wimp_Poll's event, with its reason replaced by R0 |
| Declaritive_Set | &C0387 | `decl_set()` |
| Declaritive_Get | &C0388 | `decl_get()` |
| Declaritive_Update | &C0389 | `decl_update()` |
| Declaritive_Patch | &C038A | `decl_patch()` |
| Declaritive_Validate | &C038B | `decl_validate()`; the spec is in R0 on ROSLIN |
| Declaritive_Handles | &C038C | `decl_handles()` |
| Declaritive_ModelSet | &C0390 | `decl_model_set()` |
| Declaritive_ModelGet | &C0391 | `decl_model_get()` |
| Declaritive_Load | &C0392 | `decl_load()` |

Declaritive_Dispatch's block is ten words: kind, window, the addresses of name, id and value, number, x, y, mask, and the time to poll again. The time is a monotonic time in centiseconds with bit 0 set, or 0 when the program should call Wimp_Poll rather than Wimp_PollIdle. Declaritive_Press, Find and Enumerate (&C038D to &C038F) are not answered.

## The calls

### `decl_result`

**Definition**

```
typedef struct decl_result {
    int kind;
    int window;                 /* Declaritive's handle */
    const char *name;           /* the event's name: the node's "event", else "click", "change", ... */
    const char *id;             /* the node's id */
    const char *value;          /* its value: a button's text, "1"/"0", the option chosen, the text typed */
    int number;                 /* a number: buttons, the index chosen, the value */
    int x, y;
    uint32_t mask;              /* poll with this mask next */
    int32_t idle_ms;            /* if the mask allows null events, wait this long for one (0: no wait) */
    unsigned flags;             /* DECL_RF_LINKED 1: made by a link; DECL_RF_PART 2: about part of the node */
} decl_result;
```

**Use**

The result of each dispatch. A window's handle is Declaritive's own number, counting up from 1, and is not a Wimp window handle.

### `decl_error`

**Definition**

```
typedef struct _kernel_oserror {
    int errnum;
    char errmess[252];
} _kernel_oserror;
typedef _kernel_oserror decl_error;
```

### `decl_initialise()`

**Prototype**

```
decl_error *decl_initialise(int flags, const char *name, int32_t *task);
```

**Use**

Calls `wimp_initialise()` with `name`, or "Declaritive" when `name` is NULL, and starts Declaritive for the task. `flags` is not used.

**Related calls**

`decl_closedown()`

### `decl_closedown()`

**Prototype**

```
decl_error *decl_closedown(void);
```

**Use**

Deletes the task's windows, icon bar icons and menus, then calls `wimp_close_down()`.

### `decl_create()`

**Prototype**

```
decl_error *decl_create(int flags, const char *spec, int *handle, int32_t *wimp);
```

**On entry**

`spec` is the JSON text. `flags` bit 0 creates the window closed, even if the spec has `open`. Bit 1 creates it in design mode (see `decl_design_at()`).

**On exit**

`*handle` is Declaritive's handle and `*wimp` the Wimp window's.

**Use**

Creates a window from a spec. It opens centred when the spec has `open: true`, unless flags bit 0 is set. If creating the window, its icons, its panes or its icon bar icon fails, nothing is left behind.

### `decl_delete()`

**Prototype**

```
decl_error *decl_delete(int handle);
```

**Use**

Deletes a window, its panes, its surfaces and its icon bar icon.

### `decl_load()`

**Prototype**

```
decl_error *decl_load(int flags, const char *file, const char *id, int *handle, int32_t *wimp);
decl_error *decl_load_spec(const char *file, const char *id, const char **spec);
```

**On entry**

`file` is a file of layouts (type Glazier, &A8B), a RISC OS name or a Linux one. `id` names the window wanted in it. NULL or "" selects the only window, or the first. `flags` are those of `decl_create()`.

**On exit**

As for `decl_create()`. `decl_load_spec()` returns the window's spec as text, valid until the next call of either.

**Use**

Creates a window from a file, which contains the JSON of one window, or of several as `{"windows": [...]}`.

### `decl_open()`

**Prototype**

```
decl_error *decl_open(int handle, int flags);
decl_error *decl_close(int handle);
```

**On entry**

For `decl_open()`, flags bit 0 centres the window, bit 1 opens it at the pointer, and bit 2 asks for it as a menu, which on ROSLIN opens it at the pointer, with the caret in a save box's name field. Bit 3 leaves the caret where it is, for a window that opens by itself. Without it, a window that has a field takes the caret there.

**Use**

Open and close a window with its panes and surfaces. Setting the window's `focus` to 1 gives the caret to its first field or rich text, or to the window if it has none.

### `decl_dispatch()`

**Prototype**

```
decl_error *decl_dispatch(const wimp_event *ev, decl_result *out);
```

**Use**

Pass every event from `wimp_poll()` here first. Redraws, opens and closes of Declaritive's windows are handled here. Anything left is returned in `out`, and an event that is not Declaritive's is returned as `DECL_EV_NOTOURS`, for the program to handle itself. `out->mask` and `out->idle_ms` tell the program how to poll next.

### `decl_poll()`

**Prototype**

```
decl_error *decl_poll(wimp_event *raw, decl_result *out);
```

**Use**

Calls `wimp_poll_idle()` with the mask and time the last dispatch asked for, then `decl_dispatch()`. `raw`, if not NULL, receives the original event.

### `decl_set()`

**Prototype**

```
decl_error *decl_set(int handle, const char *id, const char *prop, const char *value);
```

**Use**

Sets a property of a node, a menu item or the window, by its id, where "" is the window. Values are text, for example "1" and "0" for a check box, and the text for a field. A change that alters the layout lays the window out again.

### `decl_set_ex()`

**Prototype**

```
decl_error *decl_set_ex(int handle, const char *id, const char *prop, const char *value, unsigned flags);
```

**Use**

As `decl_set()`. With `flags` `DECL_SET_QUIET` (1) the change fires no links.

### `decl_model_set()`

**Prototype**

```
decl_error *decl_model_set(int handle, const char *name, const char *value, unsigned flags);
decl_error *decl_model_get(int handle, const char *name, const char **value);
```

**On entry**

`name` is the model's name. `handle` may be 0 for one of the task's models, whose name begins `task.`.

**Use**

Set and read a model. Every node that shares it follows, and its links fire. The program receives a model event for a Set, unless `flags` has `DECL_SET_QUIET`.

### `decl_links()`

**Prototype**

```
decl_error *decl_links(int handle, const char **text);
```

**Use**

Returns the window's links and models as text, one line for each, valid until the next call. It is for finding out why something does not follow.

### `decl_get()`

**Prototype**

```
decl_error *decl_get(int handle, const char *id, const char *prop, const char **value, int *num);
```

**Use**

Reads a property as text and as a number. On an error it returns "" and 0.

### `decl_patch()`

**Prototype**

```
decl_error *decl_patch(int handle, const char *json);
```

**Use**

Sets many properties at once, from an object of the form `{id: {prop: value}}`.

### `decl_update()`

**Prototype**

```
decl_error *decl_update(int handle, const char *spec);
```

**Use**

Replaces the window's body, menu and tick from a new spec.

### `decl_validate()`

**Prototype**

```
decl_error *decl_validate(const char *spec);
```

**Use**

Reads a spec and reports whether it is valid, without creating a window.

### `decl_handles()`

**Prototype**

```
decl_error *decl_handles(int handle, const char *id, int32_t *wimp, int32_t *icon);
```

**Use**

Returns the libriscos window (the pane's, for a node in a pane) and the first control icon of a node, or the second icon when the node has a label. For a surface it returns the surface's child window. With the id "" it returns the window and icon -1.

### `decl_press()`

**Prototype**

```
decl_error *decl_press(int handle, const char *id, const char *value, decl_result *out);
```

**Use**

Does immediately what a click on a node or menu item would do, and returns the event it generates. It is for tests and automation.

### `decl_find_window()`

**Prototype**

```
decl_error *decl_find_window(const char *name, int *handle);
```

**Use**

Finds a window by its spec's id, or by a decimal handle. When several windows share an id, the lowest handle is returned.

### `decl_register_painter()`

**Prototype**

```
typedef void (*decl_painter_fn)(void *ctx, const char *arg, int32_t x0, int32_t y0, int32_t x1, int32_t y1);
decl_error *decl_register_painter(const char *name, decl_painter_fn fn, void *ctx);
```

**Use**

A picture in a spec may be `{"painter": NAME, "arg": TEXT}`, drawn by the program. The painter is called in the window's redraw with the picture's box in paint coordinates (OS units, y upwards, as for a `wimp_paint_fn`) and draws with the `wimp_paint_` calls. Registering a name again replaces the painter, and `fn` NULL removes it. An empty name returns error &C0385. A picture that names an unknown painter is drawn as a grey box.

A surface may be drawn in the same way, with `"painter": NAME` in its spec. The painter receives the surface's id as `arg`, and the box of the whole surface. Set the surface's `redraw` to `""` to have it redrawn, or to `"X Y W H"` for a part of it, in OS units from its top left with y going down.

### `decl_design_at()`

**Prototype**

```
decl_error *decl_design_at(int handle, int x, int y, decl_spot *spot);
decl_error *decl_design_mark(int handle, const char *path, const decl_spot *bar);
decl_error *decl_design_cut(int handle, char *out, int max);
```

**On entry**

`x` and `y` are a place on the screen. `path` is a node's place in the spec, such as `WINDOW/body/2/0`, or several, one to a line.

**Use**

These calls are for layout editors. A window created with bit 1 of `decl_create()`'s flags looks normal, but its controls do nothing. A click in it generates a pointer event called `design`, whose value is `press`, `drag`, `double` or `menu`. `decl_design_at()` reports which node is at a place, and where something dropped there would be inserted. `decl_design_mark()` draws a frame round a node and shows that place. `decl_design_cut()` works on any window. It returns a line for each control whose words do not fit, and is also useful in tests.

### `decl_paint()`

**Prototype**

```
int decl_paint(const wimp_event *ev);
```

**On exit**

0 if the window is not Declaritive's.

**Use**

Handles a redraw only, for use with `wimp_draw_due()`, so that a program with long work to do before its next poll can have its windows painted first. It makes no event, and a `decl_result` already received stays valid.

### `decl_menu_over()`

**Prototype**

```
int decl_menu_over(int *handle, char *id, int max);
```

**Use**

Finds the item of this task's open menu that the pointer is over. `id` receives the item's name, as `DECL_EV_MENU` gives it, and `*handle` the window whose menu it is. Returns 0 if no menu of the task's is open or no item is highlighted.

### `decl_clip()`

**Prototype**

```
struct ro_clip *decl_clip(void);
```

**Use**

Returns the task's clipboard, for the calls of `riscos_clip.h`: to offer several formats, or data made only when it is asked for, and to paste in the types the program chooses. NULL before `decl_initialise()`.

### `decl_document_pictures()`

**Prototype**

```
typedef unsigned char *(*decl_picture_reader)(const unsigned char *data, size_t len, int *w, int *h);
void decl_document_pictures(decl_picture_reader read);
```

**Use**

Gives the `document` control a reader for pictures other than PNG, which it reads itself. The reader receives a whole file and returns its pixels, four bytes each (red, green, blue, 255), in memory from `malloc()`, or NULL if it does not know the format.

## The messages

### `DECL_MSG_SCRIPT` (&53D10)

**Message block**

Text fields separated by zero bytes, from +20, one of:

| Verb | Fields after the verb |
|---|---|
| `press` | window, id, value |
| `get` | window, id, property |
| `set` | window, id, property, value |
| `mset` | window, model, value |
| `mget` | window, model |
| `links` | window, and an empty field |

**Use**

Drives a Declaritive window from another task, like BOX's *DeclaritivePress, Get and Set. The window field is a window's id or a decimal handle. A `get` with no property reads `value`. A press also reaches the program as the event it generates, as a real click would. Tests and automation drive the desktop's panels this way.

**Related messages**

DECL_MSG_SCRIPT_REPLY

### `DECL_MSG_SCRIPT_REPLY` (&53D11)

**Message block**

Text fields separated by zero bytes: `ok` and the value read (or the pressed event's name and value), or `error` and the error's text.

**Use**

`decl_dispatch()` answers a script message with it, and `your_ref` is the request's `my_ref`. Fewer than three fields return `error`, `too few fields`, and an unknown verb returns `error`, `not known` and the verb.

## Application notes

### A window with a button

```
#include <stdio.h>
#include <string.h>
#include "declaritive.h"

static const char *spec =
    "{\"type\":\"window\",\"id\":\"demo\",\"title\":\"Demo\",\"open\":true,"
    "\"body\":{\"type\":\"stack\",\"id\":\"main\",\"gap\":8,\"children\":["
    "{\"type\":\"checkbox\",\"id\":\"loud\",\"text\":\"Loud\"},"
    "{\"type\":\"button\",\"id\":\"go\",\"text\":\"Go\",\"default\":true}]}}";

int main(void)
{
    int32_t task, wimp;
    int win;
    if (decl_initialise(0, "Demo", &task)) return 1;
    if (decl_create(0, spec, &win, &wimp)) return 1;
    for (;;) {
        decl_result r;
        if (decl_poll(NULL, &r)) break;
        if (r.kind == DECL_EV_QUIT || r.kind == DECL_EV_CLOSE) break;
        if (r.kind == DECL_EV_CLICK && !strcmp(r.id, "go")) {
            const char *v; int n;
            decl_get(win, "loud", "checked", &v, &n);
            printf("go, loud %s\n", v);
        }
    }
    decl_closedown();
    return 0;
}
```

### Traps

- Pass every event to `decl_dispatch()`, even those for the program's own windows. It returns those that are not its own.
- Poll with the mask and wait that the last result asked for, or use `decl_poll()`. A tick or a field's change check needs null events.
- A window whose furniture must change (a `fit` window that grows a scroll bar) is created again, and its Wimp handle changes. Use `decl_handles()` again after such a change.
- After Message_WimpThemeChanged Declaritive lays every window out again.

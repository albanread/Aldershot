# Gadgets

## Introduction and Overview

This chapter describes the small pieces a program can borrow or put beside its own: the ColourPicker dialogue, the line editor of a task window's prompts, and the desktop gadgets on the icon bar (!Clock, !CPUMon, !Battery and !Lights) with the bar kit they are built on.

The ColourPicker is RISC OS's colour dialogue. On RISC OS it is a module, but on ROSLIN it is a Declaritive window belonging to the calling task, run by filters on the task's poll, so the dialogue needs no other process. Its interface is `libriscos/riscos_colourpicker.h`.

The line editor (`libriscos/riscos_lineedit.h`) lets a line typed at a prompt in a task window be edited at any point, and recalls earlier lines with Up and Down. One editor serves the `*` prompt, Tcl's prompt and OS_ReadLine.

The desktop gadgets are programs whose main presence is an icon on the icon bar that shows changing state. !Clock and !CPUMon draw their icons at run time with the bar kit, `apps/barkit/barkit.h`, whereas !Battery changes between drawn sprites and !Lights has one sprite.

## Technical details

### The ColourPicker

The calls, the blocks and the messages are the PRM's. The dialogue is not a task. It is a window of the calling task, run by a pre-filter and a post-filter on the task's poll (see `wimp_register_post_filter()`), which take its events before the program sees them. If the task has not started Declaritive, the first call starts it.

The dialogue has the RGB, CMYK and HSV models, a slice of the colour space to click in, a slider and a number field for each component, a patch of the colour, and None (when the block asks for it), Cancel and OK. Its Declaritive id is `colourpicker`, or `colourpicker2` and so on when more are open, so that another task can press its parts with Declaritive's script message.

The differences from RISC OS are:

- The dialogue block holds a title pointer, so its offsets are not the PRM's. The messages' offsets are the PRM's.
- A menu dialogue is opened with `wimp_create_menu_window()`. A submenu dialogue is opened with `wimp_create_sub_window()`, or as a menu dialogue if the task has no menu open.
- The Help calls and the colour models' own SWIs are not provided.

The dialogue sends its messages to the task that opened it:

| Event | Message |
|---|---|
| OK with SELECT or ADJUST | ColourChoice |
| The colour changes, as the dialogue's button type asks | ColourChanged |
| OK or Cancel with SELECT, or the close icon, on a normal or toolbox dialogue | CloseDialogueRequest |
| Cancel with ADJUST | ResetColourRequest |

A menu or submenu dialogue sends no CloseDialogueRequest. It closes itself and discards its state. The button type is bits 2 and 3 of the flags: `COLOURPICKER_CHANGED_ON_END` sends ColourChanged at each change, and for a slider drag only at its end; `COLOURPICKER_CHANGED_ALWAYS` sends it at every change, with flag bit 1 set during a drag; 0 never sends it.

A Declaritive `colour` node opens the dialogue itself and sends the program `DECL_EV_CHANGE` with `#RRGGBB` as the value and &BBGGRR00 as the number.

### The line editor

The editor works only on a task window's terminal, which means that both descriptors are terminals and `ROSLIN_TASKWINDOW` is set. Anywhere else (a pipe, an Obey file, another terminal) `lineedit_read()` returns `LINEEDIT_PLAIN` immediately, having read and written nothing, and the caller reads its line in its usual way.

| Kind | Terminal | What it can do |
|---|---|---|
| `LINEEDIT_FULL` | A full terminal, as !TaskWin gives (`TERM` is not `dumb`) | Edit anywhere in the line; it draws with ESC 7, ESC 8 and ESC [ J only, so wrapped lines and narrowed windows are drawn correctly |
| `LINEEDIT_DUMB` | An editor shows the text (Edit, StrongED) | Type and delete at the end only; Ctrl-U clears; Up and Down recall if the editor passes them on |

While a line is read, the terminal delivers each key as it is typed and does not echo. It is restored before `lineedit_read()` returns, and if a signal ends the program meanwhile. Escape is the terminal's interrupt (SIGINT). A character is a UTF-8 sequence where the bytes form one, otherwise one byte.

### The bar kit

A gadget draws its icon on a Skia canvas, a `barkit::Picture`, and `barkit::show()` passes it to the Wimp's pool as a 32-bit sprite with alpha, through `wimp_pool_area()` in pool slot 0. `wimpd` lays the icon bar out again from the pool's sprite sizes, so an icon that changes width moves its neighbours. The kit also provides the bar's colours from the theme, a Choices file reader and writer, the "Start with desktop" setting, and an answer to help requests for the icon bar icon. It is a header-only C++ library.

| Name | What it does |
|---|---|
| `json(s)`, `help(h)` | Build a JSON string, and a `help` member with the comma before it |
| `env_or(name, def)` | An environment variable, or a default |
| `home_dir()` | `$ROSLIN_HOME`, or `$HOME/.roslin` |
| `Choices` | A Choices file, with `get()`, `on()`, `set()` and `save()` |
| `starts(name)`, `set_starts(name, on)` | Read and write the task's line in `Choices/IconBar` |
| `Colours`, `bar_colours()` | The bar, text, accent and faint colours, and whether the bar is dark |
| `theme_changed(ev)` | Whether the event is message &53D00 from sender 0 |
| `ICON_H` | 34 pixels, the height of an application's icon on the bar |
| `Picture` | A Skia bitmap and canvas, with `text()`, `paint()` and `at()` |
| `show(slot, name, picture)` | Give a picture to the pool as a sprite |
| `answer_bar_help(ev, text)` | Answer a help request for the icon bar icon |

A Choices file consists of lines of a key and a value, split at the first space, in `$ROSLIN_HOME/Choices/`. Lines without a space, and lines starting with `#`, are ignored.

### The gadgets

| Application | Task name | Command | Choices |
|---|---|---|---|
| !Clock | `Clock` | `clock [--open]` | `Choices/Clock`: `hours 24` or `12`, `seconds`, `sweep`, `date`, `face digital` or `analogue`, `weeks` |
| !CPUMon | `CPU Monitor` | `cpumon [--open]` | `Choices/CPUMon`: `style history`, `bars` or `text`; `colour`; `rate 50`, `100`, `200` or `500` (centiseconds) |
| !Battery | `Battery` | `battery [--open]` | none |
| !Lights | `Lights` | `lights [--open]` | `Choices/Lights`: `panel LEVEL MAX`, `keyboard LEVEL MAX`, in the device's own units |

!Clock follows the machine's time zone, from `Choices/Time`. On Linux it holds a kernel timer that is cancelled whenever the clock is set, watched with `wimp_poll_word()`, so a change of the clock is shown immediately. !CPUMon's SELECT opens its Performance window, and ADJUST the Task Manager's task display. !Battery reads the battery record and the power supplies, and controls soundd's level and mute (see Volume 4, *Power*). !Lights sets the brightness of the screen and of the keyboard's light, by asking roslin-init. `Choices/IconBar` with the line `Clock off`, `CPUMon off` or `Lights off` prevents a gadget from starting with the desktop.

## The calls

### The ColourPicker

### `colourpicker_colour`

**Definition**

```
enum { COLOURPICKER_RGB = 0, COLOURPICKER_CMYK = 1, COLOURPICKER_HSV = 2 };
typedef struct {
    uint32_t rgb;
    int32_t size;
    int32_t model;
    int32_t data[4];            /* RGB: red, green, blue 0-&10000; CMYK: cyan, magenta, yellow, key 0-&10000;
                                   HSV: hue 0-&167FFFF (degrees), saturation, value 0-&10000 */
} colourpicker_colour;
```

**Fields**

`rgb` is the colour as &BBGGRR00. `size` is the size of the extension in bytes: 0, or 4 plus the model's data. The model's data is in 16.16 fixed point.

**Use**

A colour descriptor (PRM 5a-558).

### `colourpicker_dialogue`

**Definition**

```
enum {
    COLOURPICKER_HAS_NONE = 1,          /* the dialogue has a None button */
    COLOURPICKER_NONE_SELECTED = 2,     /* and None is chosen */
    COLOURPICKER_CHANGED_ON_END = 1 << 2,   /* send Message_ColourPickerColourChanged at each change; for a drag, only at its end */
    COLOURPICKER_CHANGED_ALWAYS = 2 << 2,   /* send it at each change, during a drag too */
    COLOURPICKER_IGNORE_HELP = 1 << 4,
    COLOURPICKER_IGNORE_KEYS = 1 << 5,
};
typedef struct {
    uint32_t flags;
    const char *title;          /* NULL gives "Colour picker" */
    wimp_box visible;           /* only x0 and y1, the top left, are used; y0 is &80000000 and x1 &7FFFFFFF (reserved) */
    int32_t scx, scy;           /* reserved, 0 */
    colourpicker_colour colour;
} colourpicker_dialogue;
```

**Use**

The colour picker block (PRM 5a-564), with a title pointer added.

### `colourpicker_open_dialogue()`

**Prototype**

```
enum { COLOURPICKER_NORMAL = 0, COLOURPICKER_MENU = 1, COLOURPICKER_TOOLBOX = 2, COLOURPICKER_SUBMENU = 3 };
int colourpicker_open_dialogue(uint32_t type, const colourpicker_dialogue *block, int32_t *handle, int32_t *window);
```

**On exit**

`*handle` receives the dialogue's handle and `*window` its window. `WE_NO_TASK` if the program is not a task.

**Use**

ColourPicker_OpenDialogue. A normal or toolbox dialogue is placed with its top left at the block's position, kept on the screen.

**Related calls**

`colourpicker_close_dialogue()`, `colourpicker_read_dialogue()`

### `colourpicker_close_dialogue()`

**Prototype**

```
int colourpicker_close_dialogue(uint32_t flags, int32_t handle);
```

**Use**

ColourPicker_CloseDialogue.

### `colourpicker_update_dialogue()`

**Prototype**

```
enum {
    COLOURPICKER_UPDATE_HAS_NONE = 1, COLOURPICKER_UPDATE_NONE_SELECTED = 2, COLOURPICKER_UPDATE_BUTTON_TYPE = 4,
    COLOURPICKER_UPDATE_VISIBLE = 8, COLOURPICKER_UPDATE_TITLE = 32, COLOURPICKER_UPDATE_COLOUR = 64,
    COLOURPICKER_UPDATE_MODEL = 128, COLOURPICKER_UPDATE_IGNORE_HELP = 256, COLOURPICKER_UPDATE_IGNORE_KEYS = 512,
};
int colourpicker_update_dialogue(uint32_t flags, int32_t handle, const colourpicker_dialogue *block);
```

**Use**

ColourPicker_UpdateDialogue. The flags select which fields are taken from the block.

### `colourpicker_read_dialogue()`

**Prototype**

```
int colourpicker_read_dialogue(uint32_t flags, int32_t handle, colourpicker_dialogue *block, int32_t *window);
```

**Use**

ColourPicker_ReadDialogue. Returns the dialogue's present state as a block, and its window. The title pointer points to the dialogue's own copy.

### `colourpicker_on_drag()`

**Prototype**

```
void colourpicker_on_drag(void (*hook)(void *ctx, uint32_t rgb), void *ctx);
```

**Use**

ROSLIN's own. The function is called when SELECT goes down on the patch that shows a dialogue's colour, with the colour as &BBGGRR00. The program then follows the pointer until the button is up, and gives the colour to what is there. The dialogue stays open. The function may be called twice for one drag. NULL takes it away.

### The line editor

### `lineedit`

**Definition**

```
typedef struct lineedit lineedit;

#define LINEEDIT_EOF (-1)      /* the end of the input (Ctrl-D at an empty line) */
#define LINEEDIT_ESCAPE (-2)   /* Escape: the line is given up. The cursor is left at its end. */
#define LINEEDIT_PLAIN (-3)    /* not a task window's terminal: nothing was read or written */

#define LINEEDIT_NONE 0
#define LINEEDIT_FULL 1
#define LINEEDIT_DUMB 2

#define LINEEDIT_TAB 1         /* Tab (9) is a character of the line; without it Tab is dropped */
#define LINEEDIT_UNKEPT 2      /* the line is not added to the history */
```

**Use**

An editor and its history. Keep one for each kind of prompt.

### `lineedit_new()`

**Prototype**

```
lineedit *lineedit_new(int keep);
void lineedit_free(lineedit *e);
```

**Use**

Creates an editor that keeps up to `keep` lines (0 for 200), or returns NULL; frees one.

### `lineedit_history_add()`

**Prototype**

```
void lineedit_history_add(lineedit *e, const char *line);
int lineedit_history_count(const lineedit *e);
const char *lineedit_history_get(const lineedit *e, int i);
```

**Use**

The history, oldest first. A line that is empty, or the same as the one before it, is not added.

### `lineedit_set_range()`

**Prototype**

```
void lineedit_set_range(lineedit *e, int lo, int hi);
void lineedit_set_mask(lineedit *e, int mask);
```

**Use**

OS_ReadLine's rules: only characters from `lo` to `hi` are accepted into the line (32 to 255 initially), and if `mask` is not 0 it is shown in place of each.

### `lineedit_terminal()`

**Prototype**

```
int lineedit_terminal(int in, int out);
```

**On exit**

`LINEEDIT_NONE`, `LINEEDIT_FULL` or `LINEEDIT_DUMB`. With `ROSLIN_LINEEDIT` set to 0 in the environment, it returns `LINEEDIT_NONE` for all.

### `lineedit_read()`

**Prototype**

```
int lineedit_read(lineedit *e, const char *prompt, char *buf, size_t size, unsigned flags);
```

**On exit**

The line's length, or `LINEEDIT_EOF`, `LINEEDIT_ESCAPE` or `LINEEDIT_PLAIN`.

**Use**

Reads one line from descriptor 0, drawn on descriptor 1, after `prompt`, which the editor writes. The line is stored in `buf`, at most `size - 1` bytes, with a zero byte and no newline. Anything written to standard output before must have been flushed. Bytes typed before the call are the line's first keys, and bytes typed after Return remain in the terminal for the next reader.

### `lineedit_restore()`

**Prototype**

```
void lineedit_restore(void);
```

**Use**

Restores the terminal to its state before the read in progress, if there is one. It may be called from a signal handler.

### `lineedit_set_wait()`

**Prototype**

```
typedef int (*lineedit_wait_fn)(void *ctx, int fd, int timeout_ms);
void lineedit_set_wait(lineedit *e, lineedit_wait_fn wait, void *ctx);
```

**Use**

For a program with its own event loop (Tcl's, while a script's windows are up), which runs that loop while the line is typed. `wait` receives the terminal's descriptor and a time of at most 100 ms, and returns 1 when the descriptor may be readable, 0 when the time is up. It may run any of the program's code that does not itself read the terminal. NULL selects the editor's own wait.

### `lineedit_read_io()`

**Prototype**

```
struct lineedit_io {
    int (*get)(void *ctx, int timeout_ms);
    void (*put)(void *ctx, const char *bytes, size_t n);
    void *ctx;
    int kind;                      /* LINEEDIT_FULL or LINEEDIT_DUMB */
};
int lineedit_read_io(lineedit *e, const struct lineedit_io *io, const char *prompt, char *buf, size_t size, unsigned flags);
```

**Use**

`lineedit_read()` on a terminal of the caller's, for tests. `get` returns the next byte typed, waiting `timeout_ms` (for ever if negative), or `LINEEDIT_IO_EOF`, `LINEEDIT_IO_ESCAPE`, `LINEEDIT_IO_TIMEOUT` or `LINEEDIT_IO_RESIZE`. `put` writes to the terminal, which turns LF into CR LF. It does not send the codes that ask for the editing keys, which the caller sends.

## The messages

The data at +20 is the dialogue's handle. In ColourChoice and ColourChanged, +24 is flags (bit 0 None, bit 1 a drag) and +28 the colour descriptor.

### `Message_ColourPickerColourChoice` (&47700)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The dialogue's handle |
| +24 | Flags: bit 0 None chosen |
| +28 | The colour descriptor |

**Use**

OK was clicked.

### `Message_ColourPickerColourChanged` (&47701)

**Message block**

As ColourChoice; flags bit 1 is set during a drag.

**Use**

The colour changed, as the dialogue's button type asks.

### `Message_ColourPickerCloseDialogueRequest` (&47702)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The dialogue's handle |

**Use**

A normal or toolbox dialogue asks to be closed. The program closes it with `colourpicker_close_dialogue()`.

### `Message_ColourPickerOpenParentRequest` (&47703)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The dialogue's handle |

**Use**

Defined with the others; the dialogue does not send it.

### `Message_ColourPickerResetColourRequest` (&47704)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The dialogue's handle |

**Use**

Cancel was clicked with ADJUST. The program restores the dialogue's colour with `colourpicker_update_dialogue()`.

## The SWIs

### `ColourPicker_OpenDialogue` (&47702)

**ROSLIN**

As `colourpicker_open_dialogue()`. ColourPicker_CloseDialogue (&47703), ColourPicker_UpdateDialogue (&47704) and ColourPicker_ReadDialogue (&47705) are answered likewise. ColourPicker_RegisterModel, DeregisterModel and SetColour (&47700, &47701, &47706) concern colour models of a program's own, and give the error &20D06 `Unknown colour model`, because the picker has its own models (RGB, CMYK and HSV). ColourPicker_HelpReply (&47707) does nothing.

## Application notes

### Choosing a colour

```
colourpicker_dialogue d;
memset(&d, 0, sizeof d);
d.flags = COLOURPICKER_CHANGED_ON_END;
d.visible.x0 = 400, d.visible.y1 = 900;
d.visible.y0 = (int32_t)0x80000000, d.visible.x1 = 0x7FFFFFFF;
d.colour.rgb = 0x0000FF00u;                 /* red */
int32_t handle, window;
colourpicker_open_dialogue(COLOURPICKER_NORMAL, &d, &handle, &window);
/* then, in the poll loop: Message_ColourPickerColourChoice (&47700)
   gives the colour at +28, and CloseDialogueRequest (&47702) asks the
   program to call colourpicker_close_dialogue(0, handle). */
```

### Traps

- The dialogue's events are taken by filters before the program sees them. A program that polls from inside a filter does not see the dialogue run.
- `lineedit_read()` returning `LINEEDIT_PLAIN` is not an error. Read the line in the ordinary way.
- Gadget icons are sent whole to the pool each time they change. Draw a new picture only when what it shows has changed.

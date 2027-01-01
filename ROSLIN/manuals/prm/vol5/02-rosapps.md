# ROSAPPS applications

## Introduction and Overview

A ROSAPPS application consists of two programs. The *engine*, a Linux program written in Rust, owns the document and draws its page. The *shell* owns the windows, the menus, the dialogue boxes and every desktop protocol. The two exchange lines of text over a Unix stream socket, and share one buffer of memory into which the engine draws the page.

One shell program, `apps/rosapp/rosapp`, serves every ROSAPPS application. It is the `!RunImage` of each application directory, and reads the application's `AppConfig` file to learn its name, file types, tools, menus and exports. The engines are the BOX engines, built unchanged from the BOX checkout that the `Makefile` names in `ROSAPPS`.

On BOX a module, ROSApps, stands between shell and engine and is called the *broker* in the engines' sources. ROSLIN has no modules. The library `libriscos/rosapps.cpp`, the *engine link*, does the broker's work inside the shell's own process. Its interface is `libriscos/riscos_rosapps.h`.

Other programs use the engine link without the shell: Declaritive's bound surfaces, the Lisp, Scheme and Smalltalk front ends in `apps/sexp`, the IDE in `apps/ide`, Tcl's `ROSApps_*` SWIs in `apps/tcl/roshost.cpp`, and `libriscos/pdriver.cpp`, which reads a page's pixels to print it.

This chapter describes the engine link's calls, the parts of the line protocol that every engine shares, the page buffer, and the files and file types of the applications. The chapter *ROSAPPS engines* gives each application's own lines. The chapter *Automation* describes how a script reaches an open document.

```mermaid
flowchart TD
    Wimpd[wimpd]
    Shell[Shell rosapp]
    Decl[Declaritive]
    Link[Engine link]
    Engine[Engine process]
    Tcl[Tcl scripts]
    Shell -->|Wimp| Wimpd
    Shell --> Decl
    Decl --> Link
    Shell --> Link
    Link -->|lines, page| Engine
    Tcl -.->|automation| Shell
```

*The shell, the engine link and the engine*

The toolbar, the tool palette, the properties pane on the right and the inspector under the window belong to the shell, which makes them from `AppConfig` and from the engine's lines. The page is the engine's picture.

## Technical details

### Sessions

Each engine the link starts is a *session*. A process has at most `ROSAPPS_SESSIONS` (8) sessions. Sessions are numbered from 1, as BOX's `ROSApps_Open` numbers them, so that a Declaritive surface's `"bind": {"session": S}` can name one.

A session is running (state 1) from `rosapps_open()` until the engine's socket reaches end of file or fails, when it is ended (state 2). The program receives the line `ended` once after the engine has ended. `rosapps_close()` frees the session.

An engine that exits or crashes ends only its own session. The shell reports it and closes the document.

### The engine's descriptors

The engine is started with these descriptors and no others:

| Descriptor | Contents |
|---|---|
| 0 | `/dev/null` |
| 1 | The program's standard output |
| 2 | A pipe to the link, which copies it to the program's standard error and keeps the last 8 lines |
| 3 | A Unix stream socket carrying lines of text each way |
| 4 | The page buffer: shared memory laid out as a RISC OS sprite area |

The signal mask is empty and every signal has its default action. The environment is the program's, without `ROSLIN_START_TOKEN`. An engine started in a cell (`rosapps_open_cell()`) receives the same four descriptors 1 to 4, and the cell's own root, binds and environment.

The engine's file is found in this order, where `<arch>` is `-macos`, `-aarch64` or `-x86_64`:

1. `<dir>/.engine/<leaf><arch>`, in the application's hidden `.engine` directory;
2. `<path><arch>`, beside the named file;
3. the path itself.

The file must be executable. A name that is not an absolute Linux path is converted with `ro_host_path()`.

### The page buffer

Each session has one buffer of shared memory. Only the memory that is touched uses real pages.

| Session kind | Buffer size |
|---|---|
| Ordinary | 96 MB |
| Slotted (`ROSAPPS_SLOTTED`) | 256 MB, as 16 slots of 16 MB |
| Scene (`ROSAPPS_SCENE`) | 160 MB |
| With a second picture (`ROSAPPS_SIDE`) | 96 MB, of which the last 32 MB is the second picture |

When a page is bound, the link writes at the binding's offset a sprite area holding one sprite named `page`. The room is the buffer's size, or 16 MB for a slot.

| Offset | Field | Value |
|---|---|---|
| +0 | Area size | The room |
| +4 | Number of sprites | 1 |
| +8 | Offset to first sprite | 16 |
| +12 | Offset to first free byte | 60 + w × h × 4 |
| +16 | Offset to next sprite | 44 + w × h × 4 |
| +20 | Name | `page`, padded with zeros to 12 bytes |
| +32 | Width in words, less one | w − 1 |
| +36 | Height in rows, less one | h − 1 |
| +40 | First bit used | 0 |
| +44 | Last bit used | 31 |
| +48 | Offset to image | 44 |
| +52 | Offset to mask | 44 (no mask) |
| +56 | Mode word | `(6<<27)\|(90<<14)\|(90<<1)\|1`: 32 bpp at 90 dpi |
| +60 | Pixels | R G B A bytes, top row first |

`ROSAPPS_PIXELS` (60) is the offset of the first pixel. Each pixel is a word `&AABBGGRR`, that is the bytes R, G, B, A in order. The link paints the page as opaque and ignores the alpha byte. A page is grey (every byte 0x70) until the engine draws it. When a page is bound again to the same window at the same width, the rows already drawn are kept.

A slotted session has `ROSAPPS_SLOTS` (16) pictures, for an engine with several windows. Slot `S` begins at `S` × 16 MB, and its pixels at `S` × 16 MB + 60.

A session opened with `ROSAPPS_SIDE` has its page as an ordinary session has, and a second picture for a window beside it. !Publish uses it for its text window. The second picture is bound with `ROSAPPS_SLOT` and the slot number `ROSAPPS_SIDE_SLOT` (1), and its `page`, `damage` and `shown` lines have that 1 at the end.

Engines and the shell place further blocks in the same buffer:

| Offset | Block |
|---|---|
| 16 MB | A tower's live block, or a scene's live block |
| 20 MB | A tower's art |
| 28 MB + i × 16 MB | A scene's asset page `i` |
| 32 MB | A tile map's block |
| 64 MB | The shell's copy of the tile block, for the GPU presenter |
| The engine's choice | A sound ring, named by the engine's `audio OFFSET` line |

A live block holds a 32-bit frame count at offset 8. The count is odd while the writer is writing.

### The damage handshake

The Wimp paints a bound window from the buffer at its own times, and must never find the page half written. The engine therefore draws into its own memory, and copies the changed rows into the buffer only when the link has reported that the last change was shown.

1. The engine copies the changed part into the buffer and sends `damage X0 Y0 X1 Y1`.
2. The link clips the box to the page and to the window's visible area, and forces a redraw of that part of the window.
3. When the redraw has painted the damaged area, the link sends `shown`.
4. Until `shown` arrives the engine does not write the buffer. Changes made meanwhile are kept and handed over together.

Damage that cannot be seen, because the window is closed or the box is out of view, is answered `shown` immediately. The library `libs/engine` provides engines with a `Handover` structure that keeps this state: `owe()` records changed rows, `hand_over()` copies them and returns the `damage` line, and `shown()` clears the wait.

```mermaid
sequenceDiagram
    participant P as Program
    participant L as Engine link
    participant E as Engine
    P->>L: rosapps_open
    L->>E: spawn with fds 0 to 4
    L-->>P: session number
    P->>L: rosapps_bind
    L->>E: page W H PPMM100 60
    E->>E: draw into its own frame
    E->>L: damage X0 Y0 X1 Y1
    L->>L: force redraw, paint from buffer
    L->>E: shown
    Note over E: may write the buffer again
```

*Binding a page and handing over its damage*

### Lines

Every line is UTF-8 text ended by a newline. A line from the engine has any trailing carriage return removed. The link truncates a line that the program sends at its first control character (a byte below 32). The engines' library assumes that a line is at most 1024 bytes, including the newline, and shortens the text of its job lines to fit. A partial line from the engine longer than 1 MB is discarded.

Text that may contain a newline is escaped: a newline is `\n`, a tab `\t` and a backslash `\\`, and other control characters are omitted. Clipboard text is sent in pieces of about 600 bytes, so that each fits a line and no escape is split.

An engine ignores a line that it does not recognise, and the shell ignores any line from an engine that it does not recognise.

The link handles `damage`, `gpu`, `dense` and `hostpage` lines from the engine itself. `dense NAME` asks for the density of the panel, and is answered `density N`, the panel's pixels to one of the desktop's in thousandths, and is told again when that changes. `hostpage N` asks for a page that the host draws, when ROSLIN runs in QEMU on a Mac, and is answered `hostpage on` or `hostpage off WHY`. It keeps the most recent `props`, `doc`, `title`, `modified` and `inspect` line of each session, for `rosapps_last()`. Every other line is queued for the program, and `wimp_poll()` returns Pollword_NonZero (`WR_POLLWORD`, 13) when one has arrived, unless mask bit 13 is set.

The link never blocks on reading an engine. A write that finds the socket full waits for at most 5 s at a time, reading the engine's output meanwhile. If 5 s pass with no progress the line is abandoned, and if part of it was already sent the socket is shut down, which ends the session.

### Coordinates

| Quantity | Units |
|---|---|
| Pointer and damage positions | Page pixels, origin at the top left, y down; boxes are half open |
| Page and document sizes in `doc` | Hundredths of a millimetre |
| Scale | `PPMM100`, hundredths of a pixel per millimetre; 354 is 100% |
| Margins given to `rosapps_bind()` | OS units: left, bottom, right, top |

The shell treats one pixel as 2 OS units.

### Files and file types

The shell gives a file the type of the save, carried in its Linux name as HostFS does. For example, a JPEG is `Photo,c85`. A `/` in a RISC OS leaf name is a `.` on the Linux side. Engines are given Linux paths. The engines' library `files` module splits a leaf into its name and its type.

An engine in a cell cannot see the home folder. For such an engine the shell grants the file's folder read-only and sends `open /granted/N/LEAF`, or sends a descriptor with `openfd LEAF`. Saves become `savefd LEAF` and exports `exportfd EXT LEAF`, each with a descriptor.

The applications that ROSLIN builds (`ROSAPPS_APPS` in the `Makefile`) own these file types. *Opens* are the types in `types`, which the generated `!Boot` makes the application run, and *saves* is the `save_type`.

| Application | Opens | Saves |
|---|---|---|
| `!Scribe` | &A7E (MSWordX), &AE6 (MSWord) | &A7E |
| `!Trace` | &AAD (SVG), &FF5 (PoScript), &DEA (DXF), &B2D (Illustrator); &D94 also on ROSLIN | &AAD |
| `!Palette` | &B60, &C85, &FF0, &695, &69C | &B60 (PNG) |
| `!Canvas` | imports &B60, and edits &B60 for others by OLE | &B60 |
| `!Folio` | &ADF (PDF) | &ADF |
| `!Ledger` | &A7F (ExcelX), &DFE (CSV) | &A7F |
| `!Present` | &A80 (PowerPtX) | &A80 |
| `!Draft` (a program of its own, not a shell) | &A8C (Markdown); text dropped on its icon | &A8C |
| `!Workflows` | &A6C (Workflow) | &A6C |
| `!FloorPlan` | &A9A | &A9A |
| `!Publish` | &A9B (Publish, `.designcraft`) | &A9B |
| `!Studio` | &A7D (a session, JSON) | &A7D |
| `!Movies` | &A9F (a project, JSON); with Shift held at the double-click, &A64 (MP4) and &A63 (MKV) | &A9F |
| `!DataExplorer` | &A70 (SQLiteDB), &A92 (DataApp) | |
| `!Code` | &A6E (Mojo), &A69 (Gleam), and imports many source types | &FFF |
| `!Antiquity` | &A9E (AntiqSav) | &A9E |

`!Publish`'s `!Boot` sets the run types of &B25 and &BC5 only when no run type is set for them already, and the shell does not claim Message_DataOpen for them.

### The application directory

The `Makefile`'s `rosappdir` rule builds `out/<target>/!Name/` from BOX's `shell/!Name` and the shell:

| File | Contents |
|---|---|
| `!RunImage` | The shell |
| `AppConfig` | The application's configuration, written by `tools/rosapp-config.py` from BOX's Mojo source |
| `!Boot,feb` | Sets `<Name>$Dir`, loads the sprites, sets `Alias$@RunType_XXX` for each type in `types` and the `OLEServer$Type_XXX` variables |
| `!Run,feb` | The same, then `WimpSlot -min 4000K` and `Run <Name$Dir>.!RunImage %*0` |
| `!Sprites,ff9`, `!SpritesV,a6f`, `Types,ff9` | Icons |
| `Engine-<arch>` | The engine for each processor, `-macos` on the Mac |

### AppConfig

`AppConfig` is a text file beside `!RunImage`. Each line is `FIELD VALUE`. A list is a line `FIELD[] N` followed by exactly `N` lines `FIELD VALUE`. Numbers may be written in hexadecimal with `0x`. Empty lines are skipped. The shell refuses to start, with an error box titled `ROSAPPS` and exit status 1, when `AppConfig` is missing or invalid.

The required fields are `name`, `purpose`, `version`, `icon`, `start`, `new_line`, `save_leaf`, `save_type`, `types`, `tools`, `actions`, `menu_names`, `menu_items`, `export_names`, `export_types` and `export_exts`.

These optional fields change what the shell does with the engine's lines:

| Field | Default | Meaning |
|---|---|---|
| `viewport` | 0 | The engine draws only the view, and the shell sends `view X Y` |
| `view_rulers` | 0 | The view has the engine's own rulers, and the shell sends `rulers on` or `rulers off` |
| `formula_bar` | 0 | A formula bar, fed by `cell` and `type` lines |
| `formula_entry` | 0 | The formula bar's field is the entry box, for an engine that writes formulas. The shell sends it `writes` at the start |
| `tabs` | 0 | A document holds several files, and `tab` lines name the front one |
| `readout` | 0 | The width in OS units of a toolbar readout fed by `readout` lines |
| `menu_context` | 0 | MENU on the page is sent to the engine as `menuat X Y` |
| `menu_app` | 0 | A `popup` menu opened at the pointer ends with App, which leads to the window's own menu |
| `dev_keys` | 0 | F3 and Ctrl-P are sent to the engine |
| `close_hides` | 0 | Close hides the window and sends `hidden` |
| `thumbs` | 0 | The engine makes page thumbnails, and the shell sends `scrap PATH PREFIX` |
| `urls` | 0 | The application takes Message_URL and keeps one copy running |
| `cell`, `cell_net`, `cell_env[]` | 0, 0, none | The engine runs in a cell, with a network, with this environment |
| `prints` | 1 | Print is offered |
| `tiles`, `tower`, `scene3d` | 0 | The shell draws a tile map, a tower or a scene from the buffer |
| `tunes` | 0 | A MIDI or ABC tune dropped on a document is converted to a WAV file first |
| `ole_types[]` | none | Further types the application edits for others by OLE |

The full list is in K14 of ROSLINSPEC, section 11.

### The command line

| Form | Effect |
|---|---|
| `!RunImage` | Opens a new document and sends it the `start` line |
| `!RunImage FILE` | Opens `FILE` when its type is one the application opens or imports, or is text |
| `!RunImage URL` | For an application with `urls 1`, opens an address containing `://` |
| `!RunImage -run PROGRAM [ARGS]` | Replaces itself with the engine, run as `Engine -run PROGRAM ...` with `PROGRAM` as a Linux path and no window (`!BASIC` uses this form) |

## The calls

The calls return 0, or a wimpd error number from `proto/wimpd_proto.h`:

| Error | Value | Usual cause |
|---|---|---|
| `WE_BAD_REQUEST` | 1 | A part of the page that is empty or outside it |
| `WE_BAD_HANDLE` | 3 | A session or slot that does not exist |
| `WE_NO_ROOM` | 4 | No free session, or a page that does not fit its room |
| `WE_BAD_PATH` | 6 | No executable engine found, or the spawn failed |

The shell is a single-threaded task, and the link's calls are made from the thread that polls the Wimp. The link's only other threads are its own readers of each engine's standard error.

Constants:

| Name | Value | Meaning |
|---|---|---|
| `ROSAPPS_SESSIONS` | 8 | Sessions per process |
| `ROSAPPS_SLOTS` | 16 | Pictures in a slotted session |
| `ROSAPPS_SIDE_SLOT` | 1 | The slot number of a `ROSAPPS_SIDE` session's second picture |
| `ROSAPPS_PIXELS` | 60 | Offset of the page's first pixel in the buffer |
| `ROSAPPS_SLOTTED` | 1u | Open flag: the session has 16 pictures |
| `ROSAPPS_SCENE` | 2u | Open flag: a 3D scene's or a tower's session, with a bigger buffer |
| `ROSAPPS_SIDE` | 4u | Open flag: the session has a page, and a second picture for another window |
| `ROSAPPS_PINNED` | 1u | Bind flag: the page stays at the window's visible top left and does not scroll |
| `ROSAPPS_SLOT` | 2u | Bind flag: bind the slot given, in a slotted session, or the second picture of a `ROSAPPS_SIDE` session |
| `ROSAPPS_DRAWN_HERE` | 4u | Bind flag: the program draws the page itself, so the engine is not sent `page` |

### `rosapps_open()`

**Prototype**

```
int rosapps_open(const char *engine, uint32_t flags, int32_t *session);
```

**On entry**

`engine` is the engine's Linux path or RISC OS name. `flags` is 0, `ROSAPPS_SLOTTED`, `ROSAPPS_SCENE` or `ROSAPPS_SIDE`.

**On exit**

Returns 0 and sets `*session` to a number from 1 to 8.

**Errors**

`WE_BAD_PATH` if the name is empty, no executable is found, or the spawn fails. `WE_NO_ROOM` if no session is free, or the socket, the shared memory or a descriptor cannot be created.

**Use**

This call starts an engine. The build for this processor is preferred, as described in *The engine's descriptors*. The engine is watched through `wimp_poll_word()`, so its lines are taken on poll word and null events. The first open in a process installs the window painter that draws bound pages, and registers an exit handler that closes every session.

**Related calls**

`rosapps_open_cell()`, `rosapps_bind()`, `rosapps_close()`

### `rosapps_open_cell()`

**Prototype**

```
struct riscos_cell;
int rosapps_open_cell(const char *engine, uint32_t flags, int32_t *session,
                      const struct riscos_cell *cell);
```

**On entry**

As `rosapps_open()`. `cell` gives the cell's flags, binds and environment (`libriscos/riscos_cell.h`).

**On exit**

As `rosapps_open()`.

**Errors**

As `rosapps_open()`.

**Use**

This call starts the engine in a cell. The link sets the cell's descriptors itself: 3 the socket, 4 the page, and 1 and 2 the program's own. An engine in a cell cannot see the home folder, so files reach it through `rosapps_grant()` or `rosapps_send_fd()`. The shell uses this call when `AppConfig` has `cell 1`.

**Related calls**

`rosapps_open()`, `rosapps_grant()`, `rosapps_send_fd()`

### `rosapps_bind()`

**Prototype**

```
int rosapps_bind(int32_t session, int32_t window, int32_t w, int32_t h, int32_t ppmm100,
                 const wimp_box *margins, uint32_t flags, int32_t slot);
```

**On entry**

`window` is a Wimp window handle. `w` and `h` are the page's size in pixels and `ppmm100` its scale in hundredths of a pixel per millimetre. `margins` is the space round the page in the work area, in OS units (left, bottom, right, top), or `NULL`. `flags` is a combination of `ROSAPPS_PINNED`, `ROSAPPS_SLOT` and `ROSAPPS_DRAWN_HERE`. `slot` is the slot, used with `ROSAPPS_SLOT` in a slotted session or one with a second picture.

**On exit**

Returns 0.

**Errors**

`WE_NO_ROOM` if `h` is 0 or less, or `w*h*4+60` exceeds the room. `WE_BAD_HANDLE` for a bad session or slot.

**Use**

This call binds the page, or a slot, to a window. It writes the sprite area's header, fills the rows not kept with grey, forces a redraw of the window and, unless `ROSAPPS_DRAWN_HERE` is given, sends the engine `page W H PPMM100 60` (or the slotted form). From then on the Wimp paints the window's work area from the page before the program's own painter is called. A pinned page is placed at its margins, and any other page at the work area's origin plus its margins.

A width of 0 or less unbinds the page or slot and redraws its window. Binding the page again removes any GPU layer, and forgets any `shown` still owed.

**Related calls**

`rosapps_session_of()`, `rosapps_drawn()`

### `rosapps_send()`

**Prototype**

```
int rosapps_send(int32_t session, const char *line);
```

**On entry**

`line` is one line, without its newline.

**On exit**

Returns 0.

**Errors**

`WE_BAD_HANDLE`

**Use**

This call sends a line to the engine. The line is truncated at its first control character and a newline is added. Every line sent with this call is also passed to the hook installed by `rosapps_on_send()`.

**Related calls**

`rosapps_send_fd()`, `rosapps_poll()`, `rosapps_on_send()`

### `rosapps_on_send()`

**Prototype**

```
void rosapps_on_send(void (*fn)(int32_t session, const char *line));
```

**On entry**

`fn` is the hook, or `NULL` to remove it.

**Use**

`fn` receives every line that any part of the program sends to any engine with `rosapps_send()` or `rosapps_send_fd()`, including the clicks and keys that Declaritive sends for a bound page. The link's own lines (`page`, `shown`, `quit`, `gpu`) do not reach it. The ROSAPPS shell passes them to scripts that record the document (see the chapter *Automation*).

**Related calls**

`rosapps_send()`

### `rosapps_grant()`

**Prototype**

```
int rosapps_grant(int32_t session, const char *folder, char *out, size_t n);
```

**On entry**

`folder` is a folder that was chosen for the document. `out` and `n` give a buffer.

**On exit**

Returns 0 and writes into `out` the folder's path inside the cell, `/granted/N`, where `N` counts the session's grants from 1. A folder the session has already granted keeps its path.

**Errors**

`WE_BAD_HANDLE` if the engine is not in a cell or has no process. `WE_BAD_PATH` if the grant fails.

**Use**

This call grants an engine in a cell read-only access to a folder (`riscos_cell_grant()`). Call it only for a folder that was chosen for the document.

**Related calls**

`rosapps_open_cell()`, `rosapps_send_fd()`

### `rosapps_send_fd()`

**Prototype**

```
int rosapps_send_fd(int32_t session, const char *line, int fd);
```

**On entry**

`line` is the line and `fd` a descriptor, such as a file opened for the engine.

**On exit**

Returns 0. The caller still owns `fd` and must close it.

**Errors**

`WE_BAD_HANDLE`

**Use**

This call sends a line with a descriptor, which arrives with the line's first byte. While the socket is full it retries 500 times at 10 ms intervals, and then drops the line.

**Related calls**

`rosapps_send()`, `rosapps_grant()`

### `rosapps_poll()`

**Prototype**

```
const char *rosapps_poll(int32_t session);
```

**On exit**

Returns the engine's next line for the program, without its newline, or `NULL`. The line is valid until the next call.

**Use**

This call returns the queued lines one at a time. When the queue is empty and the engine has ended, it returns `ended`, once.

**Related calls**

`rosapps_ended_well()`, `rosapps_last()`

### `rosapps_ended_well()`

**Prototype**

```
int rosapps_ended_well(int32_t session);
```

**On exit**

Returns 1 if the engine exited with status 0, as it does after `quit`, or 0 if it crashed, exited with an error, or has not ended.

**Use**

Call this after `ended`. It waits up to 10 s to reap the engine, and builds the end report.

**Related calls**

`rosapps_end_report()`

### `rosapps_end_report()`

**Prototype**

```
const char *rosapps_end_report(int32_t session);
```

**On exit**

Returns the report, or `NULL` if there is none.

**Use**

After `rosapps_ended_well()`, this call reports how the engine ended and the last lines of its standard error, in this form:

- `exit status N`, or `killed by signal N (NAME)` with `, core dumped` when there is a core;
- when the engine did not end well, `; PATH build ID` with the build ID read from the engine's file, or `; PATH (no build ID)`;
- `; its last lines: a | b | ...`.

**Related calls**

`rosapps_ended_well()`

### `rosapps_close()`

**Prototype**

```
int rosapps_close(int32_t session);
```

**On exit**

Returns 0.

**Errors**

`WE_BAD_HANDLE`

**Use**

This call sends `quit`, closes the socket and waits up to 0.5 s for the engine to end, then kills it with SIGKILL, so that no process is left. It forces a redraw of every window bound to the session, unmaps the buffer and frees the session.

**Related calls**

`rosapps_open()`

### `rosapps_info()`

**Prototype**

```
int rosapps_info(int32_t session, int *state, int32_t *w, int32_t *h, pid_t *pid);
```

**On exit**

Returns 0, with `*state` 1 (running) or 2 (ended), the page's size and the engine's process id. Any pointer may be `NULL`.

**Errors**

`WE_BAD_HANDLE`

**Use**

If a running engine's process has exited, this call reaps it and marks the session ended.

### `rosapps_last()`

**Prototype**

```
const char *rosapps_last(int32_t session, const char *kind);
```

**On entry**

`kind` is `props`, `doc`, `title`, `modified` or `inspect`.

**On exit**

Returns the engine's most recent line of that kind, or `NULL` if it has sent none.

**Use**

This call lets a program, or a script through the automation socket, read the state of a document without tapping every line.

### `rosapps_session_of()`

**Prototype**

```
int32_t rosapps_session_of(int32_t window, int32_t *slot);
```

**On exit**

Returns the session bound to `window`, or 0. `*slot` is set to its slot, or -1 for the page.

### `rosapps_pixels()`

**Prototype**

```
const uint8_t *rosapps_pixels(int32_t session, int32_t slot, int32_t *w, int32_t *h);
```

**On exit**

Returns the page's pixels, R G B A bytes, `*w` by `*h`, top row first.

**Use**

This call is for tests, and for printing a page.

### `rosapps_linux_path()`

**Prototype**

```
void rosapps_linux_path(const char *name, char *out, size_t n);
```

**Use**

This call converts a RISC OS name to the Linux path an engine can open, with `ro_host_path()`.

### `rosapps_buffer()`

**Prototype**

```
uint8_t *rosapps_buffer(int32_t session, size_t *size);
int rosapps_buffer_fd(int32_t session);
```

**On exit**

`rosapps_buffer()` returns the engine's whole buffer and sets `*size`. `rosapps_buffer_fd()` returns the buffer's descriptor, or -1 if there is none.

**Use**

These calls are for a program that draws the page itself (`ROSAPPS_DRAWN_HERE`), such as the shell drawing a tower from the blocks the engine writes, and for a presenter that is a separate program (`gfx/scene`).

**Related calls**

`rosapps_drawn()`

### `rosapps_drawn()`

**Prototype**

```
int rosapps_drawn(int32_t session, int32_t x0, int32_t y0, int32_t x1, int32_t y1);
```

**On entry**

A box of the page's pixels, y down, half open.

**On exit**

Returns 0.

**Errors**

`WE_BAD_HANDLE` if no page is bound.

**Use**

This call tells the Wimp that the program has drawn this box of the page, so that it is shown. The box is treated as damage.

### `rosapps_gpu()`

**Prototype**

```
int rosapps_gpu(int32_t session, unsigned n, int w, int h, unsigned fourcc, unsigned stride,
                unsigned offset, uint64_t modifier, const int *fds, int *block, int *wake);
int rosapps_gpu_part(int32_t session, int32_t x0, int32_t y0, int32_t x1, int32_t y1,
                     unsigned n, int w, int h, unsigned fourcc, unsigned stride,
                     unsigned offset, uint64_t modifier, const int *fds, int *block, int *wake);
int rosapps_gpu_on(int32_t session);
```

**On entry**

`n` DMA-BUFs (at most 4) of `w` by `h` pixels, with `fourcc`, `stride`, `offset` and `modifier` as GBM reports them, in `fds`. For `rosapps_gpu_part()`, `x0 y0 x1 y1` is the part of the page, in page pixels, y down, half open.

**On exit**

Returns 0, and sets `*block` and `*wake` to the layer's descriptors from `wimp_gpu_layer()`. The caller keeps `fds` and must close `block` and `wake`. `rosapps_gpu_on()` returns 1 while the layer exists.

**Errors**

`WE_BAD_HANDLE` for a bad session, `n` above 4, a `NULL` pointer, a slotted session or no page. `rosapps_gpu_part()` returns `WE_BAD_REQUEST` for a part that is empty or outside the page. Otherwise the calls return the error from `wimp_gpu_layer()`.

**Use**

These calls are for a program that draws the page with the GPU. The presenter shows the buffers over the page, or scaled to the part given. `rosapps_gpu()` with `n` of 0 removes the layer. Binding the page again also removes it.

### `rosapps_tiles()`

**Prototype**

```
int rosapps_tiles(int32_t session, int32_t window, int32_t icon);
int rosapps_tower(int32_t session, int32_t window, int32_t icon);
int rosapps_scene3d(int32_t session, int32_t window, int32_t icon);
```

**On exit**

Return 0.

**Use**

On BOX these calls pass a tile map, a tower or a 3D scene to a presenter. There is no presenter in libriscos, so they do nothing, and a program binds a page instead.

## The common lines

These lines are shared by every engine. The engine link itself speaks the first group (`page`, `shown`, `quit`, `damage`, `gpu`). The shell speaks the rest. In the syntax, words in capitals are fields, `[...]` is optional and `|` in a field list separates fields inside one line.

### `page`

**Syntax**

```
page W H PPMM100 60
page W H PPMM100 OFFSET SLOT
```

**Use**

To the engine. The page is `W` by `H` pixels at `PPMM100` hundredths of a pixel per millimetre, and its pixels start at byte 60 of the buffer (descriptor 4). In a slotted session the second form names the slot, and `OFFSET` is `SLOT` × 16 MB + 60. The engine maps the buffer again at each `page` line, because the link may have remade it, and treats none of the old page as shown.

### `shown`

**Syntax**

```
shown
shown SLOT
```

**Use**

To the engine. The damage last sent has been painted, and the engine may write the buffer again.

### `quit`

**Syntax**

```
quit
```

**Use**

To the engine. The engine stops its jobs and exits with status 0. The link kills it if it has not ended within 0.5 s.

### `damage`

**Syntax**

```
damage X0 Y0 X1 Y1
damage X0 Y0 X1 Y1 SLOT
```

**Use**

From the engine. These page pixels have changed, given as a box with y down, half open. The link forces a redraw of that part of the window, and answers `shown` when it has been painted. A slotted session needs the fifth field, a slot from 0 to 15. A malformed line is dropped.

**Example**

```
damage 0 120 1588 2245
```

### `gpu`

**Syntax**

```
gpu N W H FOURCC STRIDE OFFSET MODHI MODLO
gpu 0
gpu on
gpu off WHY
```

**Answer**

`gpu on`, with two descriptors (the layer's block and its wake descriptor); or `gpu off bad line`, `gpu off no page` or `gpu off refused N`.

**Use**

From the engine. It asks the link to show these `N` DMA-BUFs, sent as descriptors with the line, over the page. The modifier is given as two 32-bit halves. `gpu 0` removes the layer and has no answer.

### `hello`

**Syntax**

```
hello TEXT
```

**Use**

From the engine, once, at the start. It gives the engine's name and version, and the library it is built on. The shell shows the text in the Info box.

**Example**

```
hello scribe 0.2 wordcraft 0.7
```

### `open`

**Syntax**

```
open PATH
open PATH|RO|TYPE
new
sample
```

**Use**

To the engine. `open` names a document by its Linux path. A tabbed engine (`!Code`) takes the Linux path, the RISC OS name and the file type in hexadecimal. `new` asks for an empty document and `sample` for the library's sample, where the engine has one. Which of these starts a document is set by the `start` and `new_line` fields of `AppConfig`.

### `drop`

**Syntax**

```
drop PATH
drop X Y PATH
```

**Use**

To the engine. A file was dropped on the document, and is to be inserted into it. Engines with a timeline also take the pointer's position.

### `save`

**Syntax**

```
save PATH
save PATH|RO|TYPE
```

**Answer**

`saved PATH`, `error TEXT`, `saveheld`, or `job N` for a long job.

**Use**

To the engine. Write the document to `PATH` in the application's own format. The shell waits up to 10 s for an answer. On `saved` it sets the file's type if it is not already set. `saveheld` means the engine must ask a question first, and the save finishes at a later `saved`. `saveleft` ends it if the user chose to write nothing, and a close or a quit that was waiting for it is abandoned.

### `savecopy`

**Syntax**

```
savecopy
```

**Use**

To the engine, just before a `save`. The file that `save` makes is a copy on its way to another program (the save icon dropped on another window). The engine writes it and answers `saved`, but the document keeps the name it had and stays unsaved. An engine that does not know the line ignores it, and the shell then disbelieves the `modified 0` that follows.

### `keepcopy`

**Syntax**

```
keepcopy PATH
keepcopy
```

**Answer**

`kept`, `kept NAME`, `notkept WHY`, or `notkept`. The shell does not wait for it.

**Use**

To the engine, about once a minute while there are changes that are not saved. Write the document to `PATH` as `save` would, for the user's eyes alone (0600) and on the disc before the answer, and change nothing: not the modified state, the path, the title or the undo. Ask the user nothing. `NAME` is for a copy of several documents. `notkept` alone means not now, for no fault. It is also the answer to `keepcopy` alone, by which the shell learns that the engine knows the line: an engine that says nothing has no copies kept. `docs/UNSAVED.md` says when the shell offers a copy back. `rosapps_engine::keep` writes the file and answers.

### `recover`

**Syntax**

```
recover PATH
```

**Answer**

`recovered N`, the number of tabs, or `error TEXT`.

**Use**

To an engine of tabs (`!Code`). Put back what is in a copy that `keepcopy` made, each tab with changes that are not saved. The other engines are sent `open PATH`.

### `filenamed`

**Syntax**

```
filenamed OLD|NEW
```

**Use**

To an engine of tabs, after a `save`. The shell put the file's type in its name, so the file at `OLD` is now `NEW`.

### `export`

**Syntax**

```
export EXT PATH
```

**Answer**

As `save`.

**Use**

To the engine. Write the document as `EXT` (one of `export_exts` in `AppConfig`) to `PATH`. A long export answers `job N` and reports through the job lines.

### `savedto`

**Syntax**

```
savefor ID|TYPE|LEAF
savedto ID PATH
```

**Use**

`savefor` from the engine opens one of the shell's save boxes for a file the engine creates (a download or a part of the document). `TYPE` is hexadecimal and `LEAF` the name offered. The chosen location is returned as `savedto ID PATH`, and the engine writes the file. A bare leaf name is saved in the Downloads folder.

### `press`

**Syntax**

```
press X Y M
drag X Y M
release X Y M
dclick X Y M
pointer X Y
```

**Use**

To the engine. SELECT was pressed, the pointer moved with it held down, the button was released, or there was a double click, at `X Y` in page pixels (y down). `M` is the modifier mask: Shift 1, Ctrl 2, Alt 4, ADJUST 8. `pointer` gives the pointer's position with no button down, or `-1 -1` when it is not over the page. For a viewport the pixels are the view's.

### `key`

**Syntax**

```
key K M
```

**Use**

To the engine. A key was pressed, given as Wimp_ProcessKey's code `K` with the modifier mask `M`. A character from &80 upwards is sent as `0x200000` or'd with its code point, so that it is not mistaken for a function key (&100 to &1FF).

### `held`

**Syntax**

```
keys
held A B C D
wheel
wheel X Y DX DY
```

**Use**

An engine that sends `keys` is sent `held` with four words in hexadecimal whenever they change. Internal key `k` is bit `k & 31` of word `k >> 5`. The words are zero unless the caret is in the page's window or its parent. An engine that sends `wheel` is sent `wheel` with the wheel's movement over the page at the pointer, up the page positive. Otherwise the wheel scrolls the window.

### `action`

**Syntax**

```
action NAME
tool NAME
menu M I
menuat X Y
```

**Use**

To the engine. `action` is a toolbar or palette button, by its name (`rs_undo`, `rs_bold`). `tool` is the tool chosen in the palette. `menu M I` is item `I` of menu `M`, where menus 0, 1 and 2 are File, Edit and View, and 3 onwards are the application's own. `menuat X Y` is MENU on the page, for an application with `menu_context 1`.

### `prop`

**Syntax**

```
prop NAME VALUE
prop NAME on
prop NAME off
option NAME VALUE
geom X Y W H
colour RRGGBB
set TEXT
```

**Use**

To the engine. A change in the properties pane (`prop`), the inspector's tool options (`option`), its geometry fields (`geom`) and colour (`colour`), or the formula bar's text (`set`).

### `view`

**Syntax**

```
view X Y
scale PPMM
room H
hidden
visible
rulers on|off
grid on|off
guides on|off
```

**Use**

To the engine. `view` gives the view's position in the document in pixels, that is the window's scroll, and is sent to viewport engines. `scale` is the zoom, for a picture the shell draws. `room H` is the height the properties pane leaves. `hidden` and `visible` follow a window that `close_hides` hides. The last three follow the toolbar's buttons.

### `doc`

**Syntax**

```
doc PAGES PGW100 PGH100 DOCW100 DOCH100
extent W H
```

**Use**

From the engine. `doc` gives the number of pages, a page's width and height, and the whole picture's width and height, all in hundredths of a millimetre. The window opens when the first `doc` line arrives, and the shell binds the page at the zoom. A viewport engine also sends `extent`, the whole document's size in pixels, over which the window scrolls.

**Example**

```
doc 3 21000 29700 23000 93100
```

### `title`

**Syntax**

```
title T
modified 0|1
tabmodified 0|1
saved PATH
closewin
```

**Use**

From the engine. `title` names the document and marks it unmodified. `modified` reports whether it has unsaved changes. A tabbed engine also sends `tabmodified` for the tab shown. The title's `*` then follows that tab, and `modified`, which covers all the tabs, still decides whether closing the window asks first. `saved` answers a save. `closewin` closes the document without asking.

### `caret`

**Syntax**

```
caret X Y H
scrollto X Y
centre X Y
zoom Z
```

**Use**

From the engine. `caret` places the text caret at the top `X Y` in page pixels, `H` high. An `H` of 0 means no caret, as while a selection is shown. `scrollto` moves that pixel to the view's top left and `centre` to its middle. `zoom` asks for another zoom in per cent, which is not saved in Choices.

### `inspect`

**Syntax**

```
inspect PAGE|SEL|X|Y
inspect PAGE|SEL|X|Y|W|H
```

**Use**

From the engine. It sets the inspector's fields under the window: where the caret or selection is, what is selected, and its position and size. The shell keeps the most recent line for `rosapps_last()`.

### `props`

**Syntax**

```
props ROW|ROW|...
propsmore ROWS
pressed NAME=0|1 ...
shaded NAME=0|1 ...
usetool NAME
fg RRGGBB
options SPEC
```

**Use**

From the engine. `props` gives the properties pane's rows, and `propsmore` lines before it are joined to it. Each row takes one of the forms in the table below. `pressed` and `shaded` set toolbar or palette buttons in or out, or shaded. `usetool` chooses a tool. `fg` sets the inspector's colour.

| Row | Widget |
|---|---|
| `*NAME` | A button (`*=NAME` is shaded) |
| `^NAME@WxH` | A picture button showing sprite `NAME` (`^=NAME` is pressed in) |
| `#TEXT` | A heading |
| `NAME=VALUE` | A field |
| `>NAME=VALUE` | A field that is given the caret, once |
| `NAME:TEXT` | Text |
| `NAME!on` | A tick box |
| `NAME?NOW?A,B` | A choice |
| `NAME~COLOUR` | A colour |
| `NAME%V%LO%HI` | A slider |
| `TEXT` | A label |

### `menustate`

**Syntax**

```
menustate M.I ...
tick M I S
setmenu M ITEMS
```

**Use**

From the engine. `tick` sets item `I` of menu `M` unticked (`S` 0), ticked (1) or shaded (2). `setmenu` replaces the entries of one of the application's own menus. Items are separated by commas, `-` before an item puts a gap before it, `~` shades it, `!` ticks it and the character &1F stands for a comma.

### `question`

**Syntax**

```
question ID|TITLE|TEXT|ACTS
unquestion
ask ID|TITLE|PROMPT[|DEFAULT]
choose ID|TITLE|TEXT|SUGG|ACTS
unchoose
popup ID X Y|ITEMS
note T
error T
```

**Answer**

`answer ID TEXT` for `question`, `ask` and `choose`; `popupchose ID N` for `popup`.

**Use**

From the engine. `question` opens a box with buttons, which `ACTS` gives as a comma-separated list (OK when empty). The first is on the right, and Return presses it. Escape presses the last, or the first if that is `Cancel`. `TEXT` may contain several lines, escaped as the section Lines describes (`\n` a line's end, two a paragraph's end), and the box shows them one under another. `ask` asks for a line of text. `popup` opens a menu of the engine's at `X Y` in the view's pixels, or at the pointer for `-1 -1`. `note` and `error` report text.

### `claim`

**Syntax**

```
claim
wantpaste
clip TEXT
clipend
clipget
paste
pastechunk TEXT
pasteend
```

**Use**

These lines carry the clipboard. From the engine, `claim` follows Cut or Copy, and the shell claims the clipboard. `wantpaste` asks for a paste. If the shell's own document holds the clipboard it sends `paste`, and the engine pastes from its own clipboard. Text from another program is sent as `pastechunk` lines and `pasteend`. When another program asks for the clipboard, the shell sends `clipget` and the engine answers with `clip` lines and `clipend`. Text is escaped and sent in pieces.

### `job`

**Syntax**

```
job ID NAME
jobat ID PERCENT TEXT
jobdone ID PATH
jobfail ID TEXT
jobstop ID
```

**Use**

These lines report a long job, such as an export, which runs on one of the engine's own threads while the engine continues to answer. `job` reports that one has begun, and the shell opens a progress box. `jobat` reports its progress, at least once a second. `jobdone` reports that it created `PATH`, and the shell sets the file's type. The box of a job that took five seconds or more stays open to say so, with a button that opens the file. `jobfail` reports that it ended without creating anything. `jobstop` from the shell cancels it. The job stops at its next opportunity and answers `jobfail`. The engines' library `job` module manages these jobs, and stops and waits for them at `quit`.

### `printstart`

**Syntax**

```
printstart W H
printpages N
printpage N
printpage N DPI PATH
printpage N PAGES
printend
```

**Use**

These lines print the document. The shell sends `printstart` with the printable area in OS units, and waits 3 s. An engine that answers `printpages N` prints by vector lines. For each `printpage N` it sends the drawing lines `pr`, `pl`, `pt`, `pc`, `px` and `ps`, then `pagedone`. Otherwise the shell asks `printpage N 180 PATH` for a sprite file of the page at 180 dpi, and the engine answers `printpage N PAGES` with the page count. In the vector lines coordinates are OS units from the page's bottom left and colours are `&BBGGRR`. `ps FAMILY STYLE SIZE16 C X Y TEXT` draws text, where `FAMILY` is `sans`, `serif` or `mono`, `STYLE` 0 to 3 (plain, bold, italic, both) and `SIZE16` sixteenths of a point.

### `task`

**Syntax**

```
task N|CMD
ownedtask N|APP|CMD
taskstop N
taskin N|TEXT
taskout N|TEXT
taskend N
```

**Use**

From the engine, `task` runs a command in a task window whose parent is the shell, and `taskstop` ends it. `taskin` sends it input, with `\n` for Return. Its output is returned as `taskout` and its end as `taskend`.

### `throwback`

**Syntax**

```
throwback on
throwback start
throwback processing F
throwback file F
throwback error L S T
throwback end
```

**Use**

An engine that sends `throwback on` is an editor that accepts throwback. The shell relays the DDEUtils throwback messages (&42580 to &42586) to it as the other lines.

### `oleedit`

**Syntax**

```
oleedit TYPE|KIND|PROG
olewrite H PATH
oleopen H
oleread H PATH
oleshow H
oleclosed H
```

**Use**

Acorn OLE editing, described in the chapter *ROSAPPS engines*. From the engine, `oleedit` asks for part of its document to be edited by another program. `TYPE` is a hexadecimal file type and `PROG` optionally names the program. The shell answers `olewrite H PATH` with a handle and a scrap file. The engine writes the file and sends `oleopen H`. Each time the other program saves, the shell sends `oleread H PATH`, and `oleclosed H` when it ends the session.

### `sound`

**Syntax**

```
sound PATH
audio OFFSET
tuneengine gm|chip
```

**Use**

From the engine. `sound` plays a WAV file immediately. `audio` streams sound from a ring at that offset in the buffer until the document closes. `tuneengine` chooses the instruments for tunes the shell renders.

### `pointershape`

**Syntax**

```
pointershape SPR AX AY
hourglass on|off
```

**Use**

From the engine. `pointershape` sets the pointer's shape over the page to sprite `SPR` with its active point at `AX AY`. `ptr_default` is the Wimp's own. `hourglass` turns the hourglass on or off.

## Application notes

### Writing an engine

An engine reads lines on descriptor 3 and draws into descriptor 4. The crate `libs/engine` in the BOX ROSAPPS workspace provides every engine with the same parts:

| Module | What it provides |
|---|---|
| `link` | `Link::connect()`, the socket's writing half and a buffered reader of the shell's lines; `say()`, one whole line in one write |
| `buffer` | `Buffer::map()`, descriptor 4 mapped whole; copies checked against its length |
| `handover` | `Handover`, the damage handshake: `page()`, `owe()`, `hand_over()`, `shown()` |
| `frame` | The engine's own picture of `&AABBGGRR` words |
| `text` | RISC OS Latin-1, `escape()`, `unescape()`, `pieces()`, and `CHAR` (0x200000) for typed characters |
| `files` | A Linux leaf's name and its `,xxx` type |
| `job` | `Jobs`, long jobs and their lines |
| `chart` | A chart's data as CSV, for editing in `!Ledger` by OLE |

A minimal engine's loop is:

1. Send `hello`.
2. On `page W H PPMM100 OFFSET`, call `Handover::page()`, draw the document into its own frame, and owe every row.
3. On a pointer or key line, change the document, redraw the frame, owe the rows changed, and send `modified 1`.
4. After each line, call `hand_over()`. When it returns a `damage` line, send it.
5. On `shown`, call `shown()` and hand over anything owed since.
6. On `quit`, stop the jobs and exit with status 0.

The stub engine, `stub-engine` (the `!Shell` application), does this and nothing else. It draws a page, a millimetre grid and the pointer's position.

### Starting an engine from C

```
int32_t s;
if (rosapps_open(engine_path, 0, &s) == 0) {     /* the application's Engine */
    rosapps_bind(s, window, 800, 600, 354, NULL, 0, 0);
    rosapps_send(s, "new");
}
/* on WR_POLLWORD and on null events: */
for (const char *l; (l = rosapps_poll(s)) != NULL; ) {
    if (strcmp(l, "ended") == 0) { rosapps_ended_well(s); rosapps_close(s); break; }
    /* the engine's other lines */
}
```

See also: The chapter *ROSAPPS engines*; the chapter *Automation*; K14 of ROSLINSPEC.

# K14 ROSAPPS: the application shell and engines

ROSAPPS is the layer that runs BOX's ROSAPPS applications on ROSLIN. Each such application is two programs. The engine, a Rust program that began on BOX, owns the document and draws its page. The shell, `apps/rosapp/rosapp`, owns the windows, the menus and every desktop protocol. One shell program serves every ROSAPPS application. A small library in libriscos, the engine link, starts each engine, shares its page and carries its lines of text.

## 1. Purpose

This document specifies the engine link, the shell and the two build tools that make ROSAPPS application directories. It is written for a reader who must change the shell, write a new engine, add an application, or call the engine link from another program.

The component meets the high-level rule that an engine owns its document and draws its page while its shell owns its windows (HLD-R17 in [the design requirements](../01-high-level-design.md#3-design-requirements)). On BOX a module, ROSApps, stands between the shell and the engine. ROSLIN has no modules, so the engine link does the same work inside the shell's own process.

## 2. Scope and context

ROSAPPS has five parts.

| Part | Sources | What it does |
|---|---|---|
| The engine link | `libriscos/rosapps.cpp`, `libriscos/riscos_rosapps.h` | Starts engines, owns the page buffers, binds pages to windows, turns damage into redraws and passes lines |
| The shell | `apps/rosapp/rosapp.cpp`, `apps/rosapp/automate.inc` | The `!RunImage` of every ROSAPPS application: reads `AppConfig`, builds the windows and speaks the engine protocol |
| The media starter | `apps/rosapp/roslin-media.cpp` | Runs the media helper of `!Movies` and `!Reel` in a cell |
| The recovery copies | `apps/rosapp/keep.inc` | Keeps a copy of each document that is not saved, and offers it back after a fault |
| The configuration writer | `tools/rosapp-config.py` | Writes each application's `AppConfig`, `!Boot` and `!Run` from BOX's Mojo source |
| The engine copier | `tools/engines-from.sh` | Copies built engines from another ROSLIN checkout |

The engines themselves are Rust crates, built by ROSLIN's `Makefile` from the directory named by the variable `ROSAPPS`, by default `src/A7232ToolChain/rosgd/ports/rosapps` in the same tree. The Rust libraries they build are in `src/engines`. They are outside this specification except for the protocol they speak. The presenters that draw towers, tile maps, scenes and films belong to [games and scene presenters](../minor/M15-games-scenes.md) and [web and documents](../minor/M11-web-documents.md). The shell starts them and passes their pictures to the Wimp, and that part is in scope here.

Several other programs use the engine link without the shell: Declaritive's bound surfaces in `declaritive/decl_wimp.c` and its 3D view in `declaritive/decl_3d.c`, the Lisp, Scheme and Smalltalk front ends in `apps/sexp`, the BASIC editor in `apps/basicedit`, `!Cards`, `!NZap`, `!PageTurner`, `!PDF`, `!Postbag` and `!Reel`, Tcl's `ROSApps_*` SWIs in `apps/tcl/roshost.cpp`, and `libriscos/pdriver.cpp`, which reads a page's pixels with `rosapps_pixels()`. Some ROSLIN applications use the shell with hand-written `AppConfig` files: `!BASIC`, `!Browser`, `!Galaxigans`, `!GamePane`, `!GraphTask`, `!Logo`, `!Maps`, `!NetSurf`, `!TaskWin`, `!Terminal` and the games whose `AppConfig` is in `apps/<game>/app`.

The document uses these terms:

- The [Wimp](../glossary.md) is RISC OS's window manager. On ROSLIN wimpd plays its part, and each program that talks to it is a [task](../glossary.md). Tasks exchange [messages](../glossary.md), each named `Message_<Name>` and identified by a number.
- SELECT, MENU and ADJUST are the left, middle and right mouse buttons.
- Acorn OLE is a RISC OS protocol by which one application asks another to edit a piece of its document, such as a picture in a text, and receives the edited file back.
- Mojo is the language in which BOX's application shells are written. ROSLIN reads BOX's Mojo source only to generate configuration.
- `!RunImage` is the program file inside an [application directory](../glossary.md). The Info box is the small window that gives an application's name, purpose and version. Choices are an application's saved preferences.
- PDriver is the RISC OS printer driver interface, specified in [printing](K19-printing.md).
- [Cell](../glossary.md), [GPU layer](../glossary.md), [sprite](../glossary.md), [OS unit](../glossary.md), [poll word](../glossary.md), [null event](../glossary.md), [seqlock](../glossary.md), [task window](../glossary.md), [throwback](../glossary.md), [module](../glossary.md), [Mesa root](../glossary.md) and [system variable](../glossary.md) are defined in the glossary.

```mermaid
flowchart LR
    user["Desktop and other tasks"]
    wimpd["wimpd (K01)"]
    shell["Shell: apps/rosapp"]
    decl["Declaritive (K13)"]
    link["Engine link: libriscos/rosapps.cpp"]
    engine["Engine process"]
    pres["GPU and CPU presenters (M15)"]
    sound["soundd (K16)"]
    pdrv["PDriver (K19)"]
    tcl["Tcl rosapps package (M08)"]
    user -- "Wimp messages" --> wimpd
    shell -- "socket, ring, surfaces" --> wimpd
    shell --> decl
    decl --> link
    shell --> link
    link -- "fd 3 lines, fd 4 page" --> engine
    shell --> pres
    shell --> sound
    shell --> pdrv
    tcl -- "automation socket" --> shell
```

## 3. Responsibilities

The engine link:

- starts, supervises and ends engine processes, with or without a [cell](../glossary.md);
- creates and maps each engine's page buffer, and writes the sprite header that describes the page;
- binds the page, or one of sixteen slots, to a Wimp window and paints the window from the buffer when it is redrawn;
- reads the engine's lines without blocking, handles `damage` and `gpu` lines itself and queues the rest for the program;
- tells the engine `shown` once damaged pixels have been painted;
- passes an engine's DMA-BUF buffers to wimpd as a [GPU layer](../glossary.md);
- grants folders to an engine in a cell and sends it files as descriptors;
- reports how an engine ended, with the last lines of its standard error.

The shell:

- reads the application's `AppConfig` and builds each document's window from it as a Declaritive specification;
- creates, loads, saves, exports and closes documents, and asks before discarding changes;
- handles the clipboard, the caret, the rulers, the zoom and the shell's own tools;
- prints through PDriver, either by vector drawing lines or by sprite pages;
- takes part in Acorn OLE as client and as server, and in single-instance hand-over through Message_URL;
- runs task windows for engines and relays throwback;
- draws towers, tile maps and scenes itself, or hands them to GPU presenters;
- plays sounds and tunes for engines through soundd;
- keeps a copy of work that is not saved and offers it back after a fault;
- offers an automation socket through which Tcl scripts drive and watch its documents.

The build tools:

- generate `AppConfig`, `!Boot,feb` and `!Run,feb` from BOX's Mojo source, so that the two never differ;
- copy already-built engines from another checkout.

## 4. Requirements

Requirements trace to the [design requirements](../01-high-level-design.md#3-design-requirements) of the high-level design where one applies.

| Id | Requirement | Traces to |
|---|---|---|
| K14-R01 | Each engine shall run as a separate Linux process started by the engine link. | HLD-R01 |
| K14-R02 | The engine shall own its document and draw its page, and the shell shall own every window, menu and dialogue box. | HLD-R17 |
| K14-R03 | The only memory shared between a shell and its engine shall be the page buffer on descriptor 4. | HLD-R02 |
| K14-R04 | The engine link shall tell the engine `shown` only after the damaged area has been painted, or at once when the area cannot be seen. | HLD-R03 |
| K14-R05 | An engine that exits or crashes shall end only its own session, and the shell shall report it and close the document. | HLD-R04 |
| K14-R06 | The engine link shall never block on reading an engine's socket. | HLD-R06 |
| K14-R07 | The engine link shall give up a write to an engine after 5 s in which the engine neither reads nor writes, and shall shut the socket down if part of the line has already been sent. | HLD-R06 |
| K14-R08 | An engine started without a cell shall inherit only descriptors 0 to 4. | HLD-R23 |
| K14-R09 | The engine's environment shall not contain `ROSLIN_START_TOKEN`. | |
| K14-R10 | An application whose `AppConfig` sets `cell 1` shall have its engine run in a cell. | HLD-R23 |
| K14-R11 | A celled engine shall receive the user's files only as read-only granted folders or as descriptors opened by the shell. | HLD-R23 |
| K14-R12 | `rosapps_close()` shall leave no engine process running, killing the engine 0.5 s after `quit` if it has not ended. | HLD-R04 |
| K14-R13 | The engine link shall deliver `ended` to the program exactly once for each session. | |
| K14-R14 | A page shall be grey (byte 0x70) until the engine draws it, and rebinding at the same width shall keep the rows already drawn. | HLD-R08 |
| K14-R15 | The shell shall refuse to start, with an error box and exit status 1, when `AppConfig` is missing or invalid. | |
| K14-R16 | `tools/rosapp-config.py` shall fail on any statement in the application's `main()` that it does not understand. | |
| K14-R17 | A file saved by the shell shall be given the file type of the save, carried in its Linux name. | HLD-R26 |
| K14-R18 | A file saved for an engine's own save box with a bare leaf name shall go to the user's Downloads folder. | HLD-R24 |
| K14-R19 | The shell shall object to Message_PreQuit while any document has unsaved changes, and shall ask about them. In a window of tabs each changed tab is a document. | K03-R30 |
| K14-R20 | The automation socket shall accept only peers whose user id equals the shell's effective user id. | |
| K14-R21 | A GPU presenter shall run chrooted in the Mesa root, with no descriptor above 4 except the close-on-exec descriptor 5 that holds its program. | HLD-R23 |
| K14-R22 | The media helper of `!Movies` shall run in a cell without a network, whose only graphics device is the render node. | HLD-R23 |
| K14-R23 | The shell shall cap the page count that an engine reports for printing at 5000. | |
| K14-R24 | Every ROSAPPS test suite shall be named in `tests/suites.tab`. | HLD-R28 |
| K14-R25 | A file that the shell creates for a celled engine shall have no execute permission. | HLD-R24 |
| K14-R26 | Text shall go between an engine and the clipboard as UTF-8, never made Latin-1 by the shell, and an engine that names types in `claim` and `wantpaste` shall have its data in those types, binary data as base64. | `docs/CLIPBOARD.md` CB-R1, CB-R3 |
| K14-R27 | In a window of tabs whose engine sends `tabmodified`, the window's title shall mark only the tab shown as changed, and closing the window shall still ask while any tab is changed. | K14-R19 |
| K14-R28 | The shell shall keep a copy of a document's unsaved work, for an engine that knows `keepcopy`, and offer it back after its engine or itself has been killed. The copy shall be readable by the user alone, and shall never be written over the user's own file. | HLD-R04 |

## 5. Interfaces provided

### 5.1 The engine link's C interface

`libriscos/riscos_rosapps.h` declares the interface. Calls return 0 or a wimpd error number (`WE_*`, from `proto/wimpd_proto.h`). Sessions are numbered 1 to 8, as BOX's `ROSApps_Open` numbers them, so that a Declaritive surface's `"bind": {"session": S}` can name one.

| Constant | Value | Meaning |
|---|---|---|
| `ROSAPPS_SESSIONS` | 8 | Sessions per process |
| `ROSAPPS_SLOTS` | 16 | Pictures in a slotted session |
| `ROSAPPS_PIXELS` | 60 | Byte offset of the page's first pixel in the buffer |
| `ROSAPPS_SLOTTED` | 1 | Open flag: the session has 16 slots |
| `ROSAPPS_SCENE` | 2 | Open flag: a 3D scene's or a tower's session, with a larger buffer |
| `ROSAPPS_SIDE` | 4 | Open flag: the session has its page, and a second picture for a window beside it |
| `ROSAPPS_SIDE_SLOT` | 1 | The slot number of that second picture |
| `ROSAPPS_PINNED` | 1 | Bind flag: the page stays at the visible top left and does not scroll |
| `ROSAPPS_SLOT` | 2 | Bind flag: bind the slot given, or the second picture of a `ROSAPPS_SIDE` session |
| `ROSAPPS_DRAWN_HERE` | 4 | Bind flag: the program draws the page, so the engine is not sent `page` |

| Call | What it does | Errors |
|---|---|---|
| `rosapps_open(engine, flags, &session)` | Starts an engine. `engine` is a Linux or RISC OS path. | `WE_BAD_PATH` (6) if the name is empty, no executable is found, or the spawn fails. `WE_NO_ROOM` (4) if no session is free or a socket, shared memory or descriptor cannot be made. |
| `rosapps_open_cell(engine, flags, &session, cell)` | The same, with the engine in a cell described by `struct riscos_cell`. The link sets the cell's descriptors itself. | As `rosapps_open()` |
| `rosapps_bind(session, window, w, h, ppmm100, margins, flags, slot)` | Binds a page of `w` by `h` pixels at `ppmm100` hundredths of a pixel per millimetre to a window. `margins` is the space round the page in OS units, or `NULL`. `w` of 0 or less unbinds. `ROSAPPS_SLOT` takes effect only in a slotted session, or a `ROSAPPS_SIDE` one. | `WE_NO_ROOM` if `h` is 0 or less or `w*h*4+60` exceeds the room. `WE_BAD_HANDLE` (3) for a bad session or slot. |
| `rosapps_send(session, line)` | Sends one line. The line is cut at its first control character (a byte below 32) and a newline is added. | `WE_BAD_HANDLE` |
| `rosapps_send_fd(session, line, fd)` | Sends a line with one descriptor, which arrives with the line's first byte. The caller still closes `fd`. | `WE_BAD_HANDLE` |
| `rosapps_on_send(fn)` | Installs a hook that sees every line the program sends to any engine with `rosapps_send()` or `rosapps_send_fd()`. The link's own lines (`page`, `shown`, `quit`, `gpu`) do not reach it. `NULL` removes it. | |
| `rosapps_poll(session)` | Returns the engine's next line for the program, or `NULL`. The line is valid until the next call. | |
| `rosapps_ended_well(session)` | After `ended`, reaps the engine for up to 10 s and returns 1 if it exited with status 0. It returns 0 for a session that has not ended. | |
| `rosapps_end_report(session)` | Returns the text of how the engine ended, which `rosapps_ended_well()` builds, or `NULL`. | |
| `rosapps_close(session)` | Sends `quit`, ends the engine, unbinds and redraws its windows and unmaps its buffer. | `WE_BAD_HANDLE` |
| `rosapps_info(session, &state, &w, &h, &pid)` | Gives the state (1 running, 2 ended), the page size and the engine's process id. Any pointer may be `NULL`. If a running engine's process has exited, the call reaps it and marks the session ended. | `WE_BAD_HANDLE` |
| `rosapps_last(session, kind)` | Returns the most recent line of kind `props`, `doc`, `title`, `modified` or `inspect`. | |
| `rosapps_session_of(window, &slot)` | Returns the session bound to a window, or 0, and its slot (-1 for the page). | |
| `rosapps_pixels(session, slot, &w, &h)` | Returns the page's R G B A pixels, for tests and for printing. | |
| `rosapps_linux_path(name, out, n)` | Converts a RISC OS name to a Linux path with `ro_host_path()`. | |
| `rosapps_grant(session, folder, out, n)` | Grants a folder read-only to a celled engine with `riscos_cell_grant()`. `out` receives `/granted/N`, where `N` counts the session's grants from 1. A folder that the session has already granted keeps the path it was given. | `WE_BAD_HANDLE` if the engine is not in a cell or has no process, or, for one marked by `rosapps_own_cell()`, its program has not exactly one child. `WE_BAD_PATH` if the grant fails. |
| `rosapps_granted(session, n)` | The folder that `/granted/N` is in the session's cell. | `NULL` if there is none. |
| `rosapps_own_cell(session)` | Marks the session's engine as one whose program makes its own cell (`cell_own 1`: !Browser's hop). `rosapps_grant()` then grants to the program's one child, the cell. | None. |
| `rosapps_buffer(session, &size)` | Returns the whole buffer, for a program that draws the page itself. | |
| `rosapps_buffer_fd(session)` | Returns the buffer's descriptor, for a separate presenter, or -1. | |
| `rosapps_drawn(session, x0, y0, x1, y1)` | Treats a box of page pixels as damage, so that it is shown. | `WE_BAD_HANDLE` if no page is bound |
| `rosapps_gpu(session, n, w, h, fourcc, stride, offset, modifier, fds, &block, &wake)` | Puts `n` DMA-BUFs (at most 4) over the bound page as a GPU layer. `n` of 0 removes it. The caller keeps `fds` and must close `block` and `wake`. | `WE_BAD_HANDLE` for a bad session, `n` above 4, a `NULL` pointer, a slotted session or no page. Otherwise the error from `wimp_gpu_layer()`. |
| `rosapps_gpu_part(session, x0, y0, x1, y1, n, ...)` | The same over a part of the page, in page pixels with y down and the box half open. `n` must be 1 to 4; `rosapps_gpu()` with `n` of 0 removes the layer. | As `rosapps_gpu()`, and `WE_BAD_REQUEST` (1) for a part outside the page or empty |
| `rosapps_gpu_on(session)` | Returns 1 while the GPU layer is present. | |
| `rosapps_tiles()`, `rosapps_tower()`, `rosapps_scene3d()` | Return 0. No presenter lives in libriscos. | |
| `rosapps_gl_start(session, prog, args, name, fn, ctx)` | Starts a GPU presenter in the Mesa root ([section 8.15](#815-towers-tile-maps-and-scenes)). Its lines go to `fn`, except `gpu`, which the library answers. | `NULL` where there is no presenter to be had |
| `rosapps_gl_say()`, `rosapps_gl_part()`, `rosapps_gl_state()`, `rosapps_gl_layer()`, `rosapps_gl_layer_off()`, `rosapps_gl_stop()`, `rosapps_gl_free()` | Send the presenter a line, set the part of the page its next layer covers, ask how it stands, and end its layer or the presenter. | |
| `rosapps_film_start(session, prog, name)`, `rosapps_film_line()`, `rosapps_film_on()`, `rosapps_film_free()` | A film presenter and the engine's `film` lines ([section 8.16](#816-films)), used by the shell and by `!Reel` | `NULL` as for `rosapps_gl_start()` |
| `rosapps_density(name, &fixed)` | The panel's pixels to one of the desktop's, each way, in thousandths, from 1000 to 4000 | |

### 5.2 The engine link protocol

An engine receives two descriptors. Descriptor 3 is a Unix stream socket that carries lines of text in both directions. Descriptor 4 is the page buffer, shared memory laid out as a RISC OS [sprite](../glossary.md) area.

The link itself handles these lines:

| Direction | Line | Meaning |
|---|---|---|
| To engine | `page W H PPMM100 60` | The page is `W` by `H` pixels at this scale, and its pixels start at byte 60 |
| To engine | `page W H PPMM100 OFFSET SLOT` | The same for one slot of a slotted session. `OFFSET` is `SLOT` × 16 MB + 60. A `ROSAPPS_SIDE` session has this for slot 1 only, its side window's picture, which is the last 32 MB of the shared memory; slot 0 is its page, without a slot number. |
| To engine | `shown` or `shown SLOT` | The damage last sent has been painted |
| To engine | `quit` | End the engine |
| To engine | `gpu on` | The GPU layer exists. Two descriptors come with the line: the layer's block and its wake descriptor |
| To engine | `gpu off WHY` | The GPU layer was refused. `WHY` is `bad line`, `no page` or `refused N` |
| To engine | `density N` or `density N fixed` | The panel has `N` thousandths of a pixel to one of the page's, each way. Only to an engine that has said `dense`: at once, and before a `page` line when it has changed |
| From engine | `dense NAME` | Its GPU layer can have more pixels than the page (docs/GPU-LAYER.md). `NAME` is for the switch of a trial |
| From engine | `damage X0 Y0 X1 Y1 [SLOT]` | These page pixels changed. The box is in page pixels, y down, half open |
| From engine | `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO` | Show these `N` DMA-BUFs, sent with the line, over the page. `gpu 0` removes the layer |

Every other line from the engine goes to the program.

### 5.3 The shell's protocol

The shell adds its own lines on top of the link protocol. An engine that does not know a line ignores it, and the shell ignores any line it does not know.

The shell sends these lines, grouped by purpose:

| Purpose | Lines |
|---|---|
| Files | `open PATH[\|RO\|TYPE]`, `drop PATH` (`drop X Y PATH`, with the pointer's place as `press` gives it, when the pointer is over the page), `save PATH[\|RO\|TYPE]`, `export EXT PATH`, `savedto ID PATH`, and for celled engines `openfd LEAF`, `savefd LEAF`, `exportfd EXT LEAF`, `savedfd ID LEAF` with a descriptor |
| Commands | `action NAME`, `tool NAME`, `menu M I`, `menuover [mM.I]` (the item the pointer is over in the window's open menu, or none), `submenu M I J` (item J of the submenu an engine gave item I of menu M with `subitems`), `menuat X Y`, `prop NAME [VALUE\|on\|off]`, `propend NAME` (the slider or strip of that name has been let go: what came since it was taken is one step of undo), `option NAME -\|+\|VALUE`, `geom X Y W H`, `colour RRGGBB`, `set TEXT`, `run TW\|COMMAND`, `args TEXT` (a program's arguments, before its `open`), `filenamed OLD\|NEW` (a file just written has its type in its name) |
| Input | `press X Y M`, `drag X Y M`, `release X Y M`, `dclick X Y M`, `pointer X Y`, `key K M`, `held A B C D`, `focus 0\|1`, `wheel X Y DX DY` |
| View | `view X Y`, `rulers on\|off`, `grid on\|off`, `guides on\|off`, `scale PPMM`, `hidden`, `visible` |
| Presenters | `tiles OFFSET`, `tower LIVE ART`, `scene3d LIVE PAGES 3`, `shown` after a tile map's block is taken, `film gpu\|cpu\|shown\|check N` |
| Clipboard | `clipget [TYPE]`, `paste`, `pastetype TYPE`, `pastechunk TEXT`, `pasteb BASE64`, `pasteend`; `dropat X Y` before them when the text was dropped |
| Dialogues and jobs | `answer ID TEXT`, `popupchose ID N`, `jobstop N` |
| Printing | `printstart W H`, `printpage N [DPI PATH]`, `printend` |
| Recovery copies | `keepcopy [PATH]`, `recover PATH`, and `savecopy` before a `save` that is only a copy for another program |
| The entry box | `writes`, `entryat I SHIFT`, `entrydrag I`, `entrydbl I`, `entrypick N`, `entrymend`, `entryhelp` |
| Terminal | `connect NAME`, `noanswer ID`, `tabto N` and the Connections window's lines (`apps/rosapp/connections.inc`) |
| OLE | `olewrite H PATH`, `oleread H PATH`, `oleclosed H` |
| Side window | `side view X Y`, `side press\|drag\|release\|dclick X Y M`, `side key CODE M`, `side button`, `side front 0\|1` (the keys are in the page's window, or in this one), `side closed` |
| Task windows and throwback | `taskout N\|TEXT`, `taskend N`, `throwback start`, `throwback processing F`, `throwback file F`, `throwback error L S T`, `throwback end` |
| New project | Each has its number after `newproj`, 1 and on: `newproj #N check TYPE\|NAME\|TYPED`, `newproj #N create TYPE\|NAME\|TYPED` (TYPED is 1 if the user typed the name, 0 if it is the one offered), `newproj #N find TEXT` (the types or samples that have every word of it), `newproj #N samples` (the samples in place of the types), `newproj #N cancel` |
| Other | `scrap PATH PREFIX`, `debugreply TEXT` |

In the input lines `X Y` are page pixels and `M` is the modifier mask: Shift 1, Ctrl 2, Alt 4 and ADJUST 8. A character from &A0 to &FF is sent as `0x200000` or'd with its code point. `held` carries four words in hexadecimal. In it, internal key `k` is bit `k & 31` of word `k >> 5`. The four words are zero unless the caret is in the page's window or its parent. The shell sends `held` only to an engine that has said `keys`, and only when the words change. It sends `focus 1` or `focus 0`, for whether the document's window has the caret, only to an engine that has said `focus`. It sends `wheel` only to an engine that has said `wheel`, with the wheel's lines over the page at the pointer, up the page positive; otherwise the wheel scrolls the window. It sends `menuover` only to an engine that has said `menuover`: at its null events it asks Declaritive which item of the window's open menu the pointer is over (`decl_menu_over()`), and each time that changes it sends the item's name as a choice of it would be named, or `menuover` alone when there is none, the menu having closed or the pointer left it. !Terminal shows a theme while the pointer is over it. The `newproj` lines drive the shell's New project dialogue, whose content the engine decides ([new projects](../minor/M09-dev-tools.md#323-new-projects)). A `show` that answers a name the user has since changed is asked again. Declaritive's surface sends the pointer and key lines itself, as described in [Declaritive](K13-declaritive.md).

The shell handles these lines from the engine:

| Purpose | Lines |
|---|---|
| Document | `doc PAGES PGW100 PGH100 DOCW100 DOCH100`, `title T`, `modified 0\|1`, `extent W H`, `zoom Z`, `tab TITLE\|FILE\|TYPE`, `tabmodified 0\|1`, `closewin`, `ended`, `hello TEXT` |
| The entry box (`formula_entry`) | `etext PIECE`, `eruns RUNS`, `entry VIEW CARET ANCHOR MISSING FROM TO AT PARTNER`, `etip KIND ...`, `eitem KIND N TEXT`, `tip PICK AT X0 Y0 X1 Y1`, `erow WAY SHIFT`, `ehelp NAME`: described in `ledger-engine/src/writing.rs` |
| Caret and scrolling | `caret X Y H`, `scrollto X Y`, `centre X Y` |
| Bars and panes | `inspect PAGE\|SEL\|X\|Y[\|W\|H]`, `options SPEC`, `props ROWS`, `propsmore ROWS`, `showprops` (the properties pane shown, if the application has one and it is hidden), `hideprops` (hidden again), `pressed N=0\|1 ...`, `shaded N=0\|1 ...`, `usetool N`, `fg RRGGBB`, `readout T`, `cell REF\|TEXT`, `type TEXT` |
| Menus and help | `menustate M.I ...`, `tick M I S`, `setmenu M ITEMS`, `menutext M.I TEXT` (item I of menu M named anew), `subitems M.I ITEMS` (a submenu for item I of menu M), `menuhelp M.I\|T`, `prophelp N\|T`, `prophelps`, `helpzone X0 Y0 X1 Y1\|T`, `helpzones` |
| Dialogues | `question ID\|TITLE\|TEXT\|ACTS`, `unquestion`, `ask ID\|TITLE\|PROMPT[\|DEFAULT]`, `choose ID\|TITLE\|TEXT\|SUGG\|ACTS`, `unchoose`, `popup ID X Y\|ITEMS`, `note T`, `error T` |
| Saving and jobs | `saved`, `saveheld`, `saveleft`, `savefor ID\|TYPE\|LEAF`, `job N`, `jobat N PCT TEXT`, `jobdone N`, `jobfail N TEXT`, `load FILE` |
| Clipboard | `claim [secret] [TYPE ...]`, `wantpaste [TYPE ...]`, `clip TEXT`, `clipb BASE64`, `clipend` |
| Printing | `printpages N`, `pr`, `pl`, `pt`, `pc`, `px`, `ps`, `pagedone`, and `printpage N PAGES` for a sprite page |
| Recovery copies | `kept [NAME]`, `notkept [WHY]`, `opened`, `notopened`, `recovered N` |
| Terminal | `asksecret ID\|TITLE\|PROMPT` (as `ask`, for a password: what is typed is not shown), `unask`, `tabs ...`, `conns ...` |
| Sound | `sound PATH`, `audio OFFSET`, `tuneengine gm\|chip`, `bell` |
| Presenters | `tower`, `built X0 Y0 X1 Y1`, `tiles`, `scene3d`, `film ...`, `fullscreen on\|off`, `thumbs ...` |
| Side window | `side open NAME`, `side close`, `side extent W H`, `side scrollto X Y`, `side caret X Y H` (0 0 0 for none), `side foot TEXT`, `side button TEXT` (no TEXT: no button) |
| Tasks | `task N\|CMD`, `ownedtask N\|APP\|CMD`, `taskstop N`, `taskin N\|TEXT`, `throwback on` |
| OLE | `oleedit TYPE\|KIND\|PROG`, `oleshow H`, `oleopen H` |
| Pointer and keys | `pointershape SPR AX AY`, `hourglass on\|off`, `keys`, `focus`, `wheel`, `menuover` |
| New project | `newproj for N` (what follows answers request N; the shell takes the choice, the name and the folder only from the answers to its last request), `newproj type TYPE\|LANGUAGE\|SUMMARY`, `newproj open TYPE\|NAME\|LIST` (LIST is `templates` or `samples`), `newproj ask TYPE\|NAME\|SUMMARY` (the box that asks only for the name), `newproj found TYPE\|NAME` (after the `type` lines that Find has left), `newproj name NAME` (the name offered), `newproj show NAME\|FOLDER\|NOTE\|OK\|ERROR` (after `open` or `ask`, the box opens with it), `newproj close` |
| Other | `debug ...`, `openwindow ADDR` (for `urls` applications only), `apimore DB\|ID` (an entry of the API database opened in `!DataExplorer`) |

Some lines take effect only when `AppConfig` asks for them: `side` needs `side_window` (a second window on the document, `apps/rosapp/sidewin.inc`; !Publish's text window), `tab` needs `tabs`, `cell` and `type` need `formula_bar`, the entry box's lines need `formula_entry` (`apps/rosapp/entry.inc`; !Ledger's, `docs/LEDGER-FORMULA.md`), `readout` needs a `readout` width, and `tower`, `tiles` and `scene3d` need the shell to be drawing that kind of picture.

### 5.4 The `AppConfig` file

`AppConfig` is a text file beside `!RunImage`. Each line is `FIELD VALUE`. A list is a line `FIELD[] N` followed by exactly `N` lines `FIELD VALUE`, where `N` is decimal. Numbers in values may be written in hexadecimal with `0x`. Every field that is not a list has exactly one value. Empty lines are skipped.

These fields are required: `name`, `purpose`, `version`, `icon`, `start`, `new_line`, `save_leaf`, `save_type`, `types`, `tools`, `actions`, `menu_names`, `menu_items`, `export_names`, `export_types` and `export_exts`. The `name` must not be empty.

A Boolean field counts as true only when its value is `1`, except `props`, `view_toggles` and `print_button`, which count as true for any value but `0`.

The optional fields, with their values when absent, are listed in [section 11](#11-configuration).

The shell derives some settings from others:

- A viewport application without `view_rulers` has no rulers.
- A plain window has no rulers, no formula bar and no bars.
- The tool palette is hidden when there are no tools and no actions.
- `address_bar` counts only when `formula_bar` is also set.
- A `big_export` that names no export counts as -1.
- The application's id is its name in lower case.

### 5.5 The `!RunImage` command line

| Form | Effect |
|---|---|
| `!RunImage` | Opens a new document and sends it the `start` line |
| `!RunImage FILE` | Opens `FILE`, as `Alias$@RunType_XXX` asks, when its type is one the application opens or imports, or is text. With `run_quits 1` the application ends with that document's window. |
| `!RunImage URL` | For an application with `urls 1`, opens an address that contains `://` |
| `!RunImage -run PROGRAM [ARGS]` | Replaces itself with `<dir>/.engine/Engine<arch>`, or else `<dir>/Engine<arch>`, run as `Engine -run PROGRAM ...` with `PROGRAM` converted to a Linux path, and with no window. `!BASIC` uses this form. |
| `!TaskWin -session [-quit] [-name NAME] [-command COMMAND] [COMMAND]` | For an application with `session 1`, opens a document and sends `session COMMAND`, the command's words joined by spaces as they are given, with no quotes added (docs/TASKWINDOW.md 3.3). `-quit`, `-name` and `-command`, before any other word, are `*TaskWindow`'s (3.5): the task is named NAME and ends with its last window, the engine is told `sessionname NAME` and `sessionquit` first, and `-command` gives the command as one word |
| `!GraphTask -cmd COMMAND` | Opens a document and sends `run TASKWINDOW\|COMMAND`, where `TASKWINDOW` is `TaskWindow$RunImage` or `taskwindow` |
| `!Terminal -ssh NAME` | Opens a document and sends `connect NAME`: a kept connection, or an address (`*SSH`) |
| `!GraphTask -cmd BASIC ... FILE` | When `BASIC$Dir` is set, hands the program to `!BASIC` with `WimpTask Run <BASIC$Dir>.!Run FILE` and exits. `BASIC64` is taken as `BASIC`. If that fails, the command runs as any other. |

### 5.6 Wimp messages

| Message | Number | Shell's behaviour |
|---|---|---|
| Message_DataOpen | 5 | From another task, claimed with Message_DataLoadAck (4) for the types in the `types` field, and the file opened |
| Message_URL | &4AF80 | For `urls` applications, acknowledged and the address opened in the front document. The address `x-roslin:new-window`, which a second copy started without an address sends, opens a new document. The indirect form is ignored. Every application takes `x-roslin:open:FILE`, a file handed over by a second copy (section 8.12). |
| Message_PreQuit | 8 | While any document is modified, acknowledged, which objects to the quit. The shell then asks about the documents as for Quit (section 8.9). |
| Message_ClaimEntity | &F | With bit 2 set, the shell gives up the clipboard |
| Message_OLEFileChanged | &80E1E | Client: sends `oleread`. Server: sent after a write-back. |
| Message_OLEOpenSession | &80E21 | Client: broadcast to find a server. Server: answered for the shell's types. |
| Message_OLEOpenSessionAck | &80E22 | Records the server task of a session that has none |
| Message_OLECloseSession | &80E23 | Client: sends `oleclosed` and deletes the scrap file. Server: deletes the document. |
| DDEUtils throwback | &42580 to &42586 | Relayed to an engine that said `throwback on` |
| TaskWindow messages | | Decoded by `taskwindow_decode()` for the engine's task windows |

### 5.7 The automation socket

Each shell listens on a Unix stream socket named `<wimpd socket>.auto/<pid>.sock`. The wimpd socket is `$ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`). Tcl's `rosapps` package, described in [language runtimes](../minor/M08-languages.md), connects to it.

| Request | Reply |
|---|---|
| `list` | A line `doc K WINDOW STATE APP` for each document, where `K` is its number, `WINDOW` its Wimp handle and `STATE` 1 running or 2 ended, then `end` |
| `command K LINE` | Sends `LINE` to document `K`'s engine as the shell would, then `ok` |
| `tap K 1` or `tap K 2` | Starts or stops sending `tap K LINE` for each line the shell takes from document `K`'s engine, then `ok` |
| `record K 1` or `record K 2` | Starts or stops sending `rec K LINE` for each line the program sends document `K`'s engine, then `ok` |
| `last K KIND` | `last LINE`, the engine's most recent line of that kind, or `none` |

Lines sent with `command` are not recorded. A request for a document that does not exist, or whose engine has ended, is answered `error no such document`, or `none` for `last`. An unknown request is answered `error not a request`. A `tap` or `rec` line may arrive between a request and its answer. The naming rules and line format are in `libriscos/riscos_automate.h`.

### 5.8 Commands

| Command | Purpose |
|---|---|
| `tools/rosapp-config.py ROSAPP_MOJO APP_MOJO OUTDIR` | Writes `OUTDIR/AppConfig`, `OUTDIR/!Boot,feb` and `OUTDIR/!Run,feb` |
| `tools/engines-from.sh CHECKOUT [before\|after]` | Copies engine build products from another checkout in place of `make engines` |
| `roslin-media HELPER [ARGS]` | Runs a media helper in a cell on the render node and exits with the helper's status, or 128 plus the signal that ended it. It exits with status 127 when it cannot run the helper, silently unless `ROSLIN_MEDIA_LOG` is set, and with status 2 when given no helper. |

## 6. Interfaces required

| From | What ROSAPPS uses |
|---|---|
| [The Wimp client](K03-libriscos-wimp.md) | `wimp_poll()`, `wimp_poll_word()`, `wimp_force_redraw()`, `wimp_get_window_state()`, `riscos::set_window_painter()`, `riscos::paint_canvas()`, `wimp_gpu_layer()`, `wimp_send_message()`, `wimp_report_error()`, `wimp_set_pointer_shape()`, `wimp_hourglass()`, the mirror's modifiers and focus, and the paint calls for printing |
| [Declaritive](K13-declaritive.md) | `decl_initialise()`, `decl_create()`, `decl_update()`, `decl_open()`, `decl_close()`, `decl_delete()`, `decl_set()`, `decl_get()`, `decl_dispatch()`, and the window, toolbar, properties, surface, save-as and menu widgets |
| [The OS layer](K04-libriscos-os.md) | `ro_host_path()`, `ro_file_path()`, `ro_file_type()`, `ro_set_type()`, `ro_save_path()`, `os_read_var()`, `os_set_var()`, `os_gstrans()`, `os_cli()` |
| [The Wimp protocol](K02-wimp-protocol.md) | `wire::shm_make()` and `wire::shm_map()` for the buffer, the `WE_*` error codes and `WG_PINNED` from `proto/wimpd_proto.h`, and `WL_GPU_BUFS` (4) from `proto/wimpd_layers.h` |
| [wimpd](K01-wimpd.md) | Composition of the GPU layer, and the return of an unanswered recorded message |
| [The presenter](K11-presenter-display.md) | Showing DMA-BUF GPU layers over the page |
| [The look](K10-gfx-look.md) | Skia for painting the page, and `rosprite::read_file()` for sprite print pages |
| [Sound](K16-sound.md) | `sound_play()`, `sound_stream()`, `sound_unstream()`, and `Synth-<arch>` for tunes |
| [Printing](K19-printing.md) | The `pdriver_*` calls of `libriscos/riscos_pdriver.h` |
| [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md) | `taskwindow_start()`, `taskwindow_tell()`, `taskwindow_input()`, `taskwindow_decode()` |
| [Task Manager](../minor/M01-desktop-tasks.md) | `taskmanager_enumerate_tasks()`, for single-instance hand-over |
| [Shared libraries](../minor/M16-shared-libraries.md) | `riscos_cell_spawn()`, `riscos_cell_grant()`, `riscos_cell_net_binds()`, `riscos_cell_why()` |
| [Games and scene presenters](../minor/M15-games-scenes.md) | `gfx/tower` (`libroslin_tower.a`), `gfx/tiles`, the `roslin-scene` program, and the GPU presenters `Tower-gl`, `Tiles-gl` and `Scene-gl` |
| [Web and documents](../minor/M11-web-documents.md) | `Film-gl` for `!Movies` |
| [Build and test](K20-build-test.md) | The `Makefile` rules that build engines and application directories |
| BOX, read only | `shell/rosapp.mojo`, each application's `shell/!Name/Name.mojo`, its icons and its Rust engine crate |
| Linux and macOS | `posix_spawn()`, `socketpair()`, `SCM_RIGHTS`, shared memory, `mmap()`, `waitpid()`, and on Linux `fork()`, `chroot()` and `fexecve()` |

## 7. Data structures

### 7.1 The page buffer

Each session has one buffer of shared memory. Only the memory that is touched uses real pages.

| Session kind | Buffer size |
|---|---|
| Ordinary | 96 MB |
| Slotted | 256 MB, as 16 slots of 16 MB |
| With a side window (`ROSAPPS_SIDE`) | 96 MB, the last 32 MB for the second picture and 64 MB for the page |
| Scene (`ROSAPPS_SCENE`) | 160 MB |

At the binding's offset the link writes a RISC OS sprite area holding one sprite named `page`. The room is the buffer size, 16 MB for a slot, or 64 MB and 32 MB for the two pictures of a `ROSAPPS_SIDE` session.

| Offset | Field | Value |
|---|---|---|
| +0 | Area size | The room |
| +4 | Sprite count | 1 |
| +8 | First sprite | 16 |
| +12 | First free byte | 60 + w × h × 4 |
| +16 | Sprite size | 44 + w × h × 4 |
| +20 | Name | `page`, padded with zeros to 12 bytes |
| +32 | Width in words, less one | w − 1 |
| +36 | Height, less one | h − 1 |
| +40 | First bit used | 0 |
| +44 | Last bit used | 31 |
| +48 | Image offset | 44 |
| +52 | Mask offset | 44, meaning no mask |
| +56 | Mode word | `(6<<27)\|(90<<14)\|(90<<1)\|1`: 32 bpp at 90 dpi |
| +60 | Pixels | R G B A bytes, top row first |

The link paints the page as opaque and ignores the alpha byte, because some engines leave it at 0.

Engines and the shell place further blocks in the same buffer:

| Offset | Block |
|---|---|
| 16 MB | A tower's live block, or a scene's live block |
| 20 MB | A tower's art |
| 28 MB + i × 16 MB | A scene's asset page `i`, each at most 16 MB |
| 32 MB | A tile map's block |
| 64 MB | The shell's copy of the tile block for `Tiles-gl` |
| Engine's choice | An [ASND ring](../glossary.md) for `audio` |

A live block holds a 32-bit frame count at offset 8, used as a [seqlock](../glossary.md): it is odd while the writer writes.

### 7.2 The link's tables

| Structure | Where | Contents |
|---|---|---|
| `Binding` | `libriscos/rosapps.cpp` | The window, the size, the margins (left, bottom, right, top in OS units), the flags, whether it is bound, whether `shown` is owed, the pending damage in work-area OS units, and the sprite area's offset |
| `ErrTail` | `libriscos/rosapps.cpp` | A mutex, the last 8 lines of standard error, and the current partial line of at most 300 characters |
| `Session` | `libriscos/rosapps.cpp` | The error tail, the end report, the engine's path, whether live and slotted, the buffer size, the state, the process id, the wait status, the socket and buffer descriptors, whether celled, the granted folders, the mapped base, the poll word, partial input, queued lines, the last line of each of the five kinds, the page binding, 16 slot bindings, received descriptors and the GPU layer's window |

The link keeps a fixed array of 8 sessions per process.

### 7.3 The shell's tables

| Structure | Where | Contents |
|---|---|---|
| `Config C` | `apps/rosapp/rosapp.cpp` | The parsed `AppConfig`: the raw field map, the typed fields, the application's menus and the exports |
| `Doc` | `apps/rosapp/rosapp.cpp` | One document: its number `k`, its Declaritive handles, its Wimp window, its session, its title, path and modified flag, the page geometry, zoom, rulers, tool, caret, deferred lines, viewport, presenter state, OLE state, jobs and task windows |
| `App A` | `apps/rosapp/rosapp.cpp` | The task, the icon bar and Info windows, the documents, the clipboard owner, the engine path, the application's directory, the Choices path and its values, the document that takes throwback, whether the application was started for one program, and whether to quit |
| `Show S` | `apps/rosapp/rosapp.cpp` | The slide show: its document and its full-screen window |
| `Automate AU` | `apps/rosapp/automate.inc` | The listening socket, its path and poll word, and up to 8 clients |

### 7.4 Declaritive names

The shell names each document's window `<id><k>`. Its menus are `m0` File, `m1` Edit, `m2` View and `m3` onwards for the application's own. The toolbar's buttons are `tb_<name>`, for example `tb_rs_save`. The palette's buttons are `t_<tool>` and `a_<action>`. The properties pane is `props`, and the inspector's fields are `i_page`, `i_sel`, `i_x`, `i_y`, `i_w`, `i_h`, `i_colour` and `o0` to `o5`. The surfaces are `hruler`, `vruler` and `page`.

Menu items are separated by commas, and `-` before an item puts a gap before it. In the application's own menus, from `AppConfig` or from `setmenu`, `~` also shades an item, `!` ticks it, and the character &1F stands for a comma.

A properties row from the engine takes one of these forms:

| Form | Widget |
|---|---|
| `*NAME` | A button (`*=NAME` is shaded). A well-known action (`PROP_ICONS` in `props_rows.inc`: Delete, To front, Group, Row above and the like) is a picture with its name in its help, if the Wimp's pool has the sprite and it is not in a row of tabs. Its id and what the engine is sent are the same |
| `^NAME@WxH` | A picture button showing sprite `NAME`, `W` by `H` pixels, 56 by 80 by default (`^=NAME` is pressed in) |
| `#TEXT` | A heading |
| `NAME=VALUE` | A field |
| `NAME:TEXT` | Text |
| `NAME!on` | A tick box |
| `NAME?NOW?A,B` | A choice |
| `NAME~COLOUR` | A colour |
| `NAME@NOW?A,B` | A font: a field showing `NOW`, in which a name may be typed, and a "..." button that opens the shell's font chooser (`apps/rosapp/fontchooser.inc`) on the families `A`, `B` ... (the font set's, if none). The chooser shows each family and its styles in their own faces (the font set's `Catalogue` names them), and a sample. OK sends `prop NAME FAMILY`, as typing does, and a style chosen as `prop Style STYLE` where the pane has a Style choice offering it, else as `prop Bold on\|off` and `prop Italic on\|off` where it has those switches |
| `NAME%V%LO%HI` | A slider, whole numbers from `LO` to `HI`, with a field beside it for the number (`f:NAME`). Either sends `prop NAME VALUE`, and `propend NAME` when the drag, or the typing, has ended |
| `$NAME=N;PLACE RRGGBBAA;...` | A gradient's stops in a strip, `N` the one chosen (docs/DECL-CONTROLS.md, 12). It sends `prop NAME pick N`, `move N PLACE`, `add PLACE` or `remove N`, and `propend NAME` when a drag has ended |
| `TEXT` | A label |

A `NAME` with a `\` in it, as `Fill\Angle`, is shown as what follows the `\`, and everything else has it whole: so two fills in one pane can have rows of the same short names.

The rows' ids, for scripts, are `b:`, `f:` (a font's too, and a slider's number), `s:`, `c:`, `k:`, `l:` and `g:` (button, field, tick box, choice, colour, slider, gradient) with the NAME, a text's NAME alone, and `h:1`, `h:2` and so on for the headings.

### 7.5 Shell constants

| Name | Value |
|---|---|
| Palette width | 72 OS units |
| Inspector height | 100 OS units |
| Ruler height and width | 44 and 56 OS units |
| Properties pane width | Declaritive's for the desktop's font (about 500 OS units in Homerton 12), or the user's, `propswidth` in Choices (200 to 4000) |
| Page scale at 100% (`ACTUAL`) | 354 hundredths of a pixel per millimetre |
| Desk margin round a page | 10 mm |
| Largest page (`PAGE_BYTES`) | 90 MB; taller pages are cut |
| Tool option slots | 6 |
| Zoom range | 5% to 400%, or 800% for a tower, and for a viewport that is not a tile map or scene |
| Zoom in | z × 3/2 from 100% up, else z + 25 |
| Zoom out | z × 2/3 above 100%, else z − 25 |
| Caret scroll margin | 48 OS units |
| Window cascade | 48 OS units per document, modulo 8 |

The shell treats one pixel as 2 OS units throughout.

A viewport whose engine draws its own rulers (`view_rulers`) has them 28 pixels wide down the left and 20 pixels high along the top of the view, in every engine.

Unless `toolbar_items` lists other buttons, every application's toolbar holds the same buttons, in groups separated by gaps: `rs_info`, `rs_new`, `rs_save`, `rs_print`; `rs_cut`, `rs_copy`, `rs_paste`; `rs_undo`, `rs_redo`; `rs_rulers`, `rs_guides`, `rs_grid`; `rs_zoomout`, `rs_zoom100`, `rs_zoomin`; and `rs_props`. The hand tool `rs_pan` and the magnifier `rs_zoomtool` are the shell's own tools, and they send no pointer lines to the engine.

## 8. Behaviour

### 8.1 Starting an engine

`rosapps_open()` and `rosapps_open_cell()` share one implementation, `open_engine()`.

1. The link resolves the path. An absolute path is used as given. Any other is converted with `ro_host_path()`.
2. It prefers the build for this processor. It tries `<dir>/.engine/<leaf><arch>`, then `<path><arch>`, then the path itself. `<arch>` is `-macos`, `-aarch64` or `-x86_64`. The file must be executable.
3. It takes the first free session and chooses the buffer size from the flags.
4. It makes a Unix stream socket pair. The shell's end is close-on-exec, and on macOS it does not raise SIGPIPE.
5. It makes the shared memory and maps it for reading and writing.
6. It moves the child's socket and buffer above descriptor 100, so that neither is already 3 or 4.
7. It makes a pipe for the engine's standard error.
8. Without a cell, it calls `posix_spawn()` with `/dev/null` as descriptor 0, the socket as 3, the buffer as 4 and the pipe as 2. The signal mask is empty and every signal has its default action. On macOS `POSIX_SPAWN_CLOEXEC_DEFAULT` closes every descriptor but 0 to 4. On Linux the file actions close every descriptor from 5 upwards that is not close-on-exec, as listed in `/proc/self/fd`, or descriptors 5 to 1023 when `/proc` is missing. The environment is the shell's without `ROSLIN_START_TOKEN`.
9. With a cell, it calls `riscos_cell_spawn()` with exactly four descriptors: the socket as 3, the buffer as 4, the shell's 1, and the pipe as 2 (or the shell's 2 if the pipe could not be made).
10. If the spawn succeeded, a detached thread, `err_reader()`, copies what arrives on the pipe to the shell's own standard error and keeps the last 8 lines. If it failed, the link frees what it made and returns `WE_BAD_PATH`.
11. It marks the session running and watches the socket with `wimp_poll_word()`. The first time any session opens, it installs the window painter and registers `close_all()` with `atexit()`.

```mermaid
sequenceDiagram
    participant P as Program
    participant L as Engine link
    participant E as Engine
    P->>L: rosapps_open(engine)
    L->>L: socketpair, shared memory, stderr pipe
    L->>E: spawn with fds 0-4
    L-->>P: session number
    P->>L: rosapps_bind(window, w, h)
    L->>L: write sprite header, grey rows
    L->>E: page W H PPMM100 60
    E->>E: draw pixels
    E->>L: damage X0 Y0 X1 Y1
    L->>L: force redraw of that box
    L->>L: paint from buffer
    L->>E: shown
```

### 8.2 Binding a page

1. `rosapps_bind()` picks the binding, the page or a slot, and its room: the whole buffer for the page, or 16 MB for a slot.
2. For the page, if it was unbound or the window, the size, the flags or the margins change, any GPU layer is removed.
3. A width of 0 or less unbinds the page or slot, redraws its window and ends here. Otherwise the call checks that `w*h*4+60` fits the room.
4. It writes the sprite area header and the sprite header described in [the page buffer](#71-the-page-buffer).
5. If the page is bound again to the same window at the same width, the first `min(old h, h)` rows are kept. The rest are filled with byte 0x70.
6. It forces a redraw of the whole window, and of the old window if the page moved. Any `shown` still owed is forgotten.
7. Unless the flags include `ROSAPPS_DRAWN_HERE`, it sends the `page` line.

When wimpd asks for a redraw, the painter finds the window's binding and computes the page's origin. A pinned page sits at its margins. Any other page sits at the work area's origin plus its margins. The painter wraps the buffer as an opaque Skia image and draws it before the program's own painter runs.

After the redraw the link unites the rectangles that were drawn. If they cover the pending damage, or the damage cannot be seen, it sends `shown`.

```mermaid
stateDiagram-v2
    [*] --> Unbound
    Unbound --> Bound : bind with a positive width
    Bound --> Waiting : damage forces a redraw
    Waiting --> Bound : redraw covers damage, shown sent
    Bound --> Bound : invisible damage, shown sent at once
    Bound --> Unbound : bind with width 0 or less, or close
    Waiting --> Unbound : close
```

### 8.3 Reading the engine's lines

The poll word's callback calls `pump()` whenever the socket is readable.

1. `pump()` reads with `MSG_DONTWAIT` until no more bytes are waiting. Descriptors sent with the bytes are made close-on-exec and queued, up to 8 in the queue, and any more are closed.
2. End of file, or an error other than "would block" or an interrupted call, marks the session ended. The link then stops watching the socket, sets the poll word and reaps the engine if it has already exited.
3. It splits the input into lines and strips a trailing carriage return.
4. A `gpu` line goes to `gpu_line()`, described in [section 8.13](#813-gpu-layers).
5. A `damage` line is clipped to the page and to the visible area and becomes `wimp_force_redraw()`. A slotted session needs five fields with a slot from 0 to 15. Any other session needs at least four fields. Damage that cannot be seen, because the window is closed or the box is out of view, is answered `shown` at once. A malformed `damage` line is dropped.
6. Any other line is kept as the last of its kind if it is a `props`, `doc`, `title`, `modified` or `inspect` line, queued, and the poll word is set.
7. A partial line longer than 1 MB is dropped.

`rosapps_poll()` hands queued lines to the program one at a time. When the queue is empty and the session has ended, it returns `ended` once.

### 8.4 Writing to the engine

`say()` sends without blocking and with `MSG_NOSIGNAL` where the system has it. When the socket is full it waits with `poll()` for the socket to become readable or writable, for up to 5 s at a time. While it waits it reads the engine's output into the session's input, so that two full sockets cannot block each other. If a wait of 5 s passes with no change, the line is given up. If part of the line has already been sent, `say()` also shuts the socket down, so the session ends rather than carry a broken stream. An error other than "would block" also gives the line up, and `pump()` then sees the end.

`say_fds()` sends a line with up to 4 descriptors. It retries 500 times at 10 ms intervals while the socket is full, and sends any unsent remainder of the line with `say()`. After 500 tries the line is dropped.

### 8.5 The session lifecycle

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> Running : rosapps_open
    Running --> Ended : socket end of file or error
    Ended --> Reported : ended given to program
    Running --> Free : rosapps_close
    Reported --> Free : rosapps_close
```

`rosapps_close()` stops watching the socket, removes any GPU layer, closes any queued descriptors, sends `quit` and closes the socket. It waits up to 0.5 s, polling every 10 ms, for the engine to end, and then kills it with SIGKILL. It forces a full redraw of every bound window, unmaps the buffer and frees the session. At process exit `close_all()` does the same for every session, without the redraws.

`rosapps_ended_well()` waits up to 10 s to reap the engine. It returns 1 if the exit status was 0. It also builds the end report:

- `exit status N`, or `killed by signal N (NAME)`, with `, core dumped` when there is a core, or `not reaped (still running?)`, or otherwise `status 0xN`;
- when the engine did not end well, `; PATH build ID` with the engine's path and the build ID read from its file by `faultid_of_file()`, or `; PATH (no build ID)`, so that a fault can be traced to its build;
- `; its last lines: a | b | ...`, the last 8 lines of standard error and any unfinished line.

### 8.6 Starting the shell

1. The shell finds its directory from `argv[0]`.
2. If `ANTIQ_DATA` is unset and `$ROSLIN_HOME/0AD` (default `/home/0AD`) has a `mods` directory, it sets `ANTIQ_DATA` to that directory. Whether the data there is whole is the engine's to find out. If it is not, or if there is none, the engine offers to fetch it: [an application's data](../minor/M35-big-data.md).
3. A `-run PROGRAM` command line replaces the shell with the engine, as described in [the command line](#55-the-runimage-command-line).
4. It reads `AppConfig`. On any error it prints the error on standard error, shows it in an error box titled `ROSAPPS` and exits with status 1.
5. `!GraphTask -cmd BASIC` hands the program to `!BASIC` and ends.
6. It calls `decl_initialise()` with the application's name.
7. The engine is `<dir>/Engine`, which the engine link extends with the processor's suffix. On Linux, unless `ROSGD_WPERUN` is set already, `media_env()` looks for the graphics chip's film decoders. If `Media-x86_64` or `Media-aarch64` (for the processor) is executable beside `!RunImage`, it sets `ROSGD_WPERUN=roslin-media` and `ROSGD_MEDIA` to the helper's path. Otherwise, if `/run/roslin/media.sock` can be written to, it sets `ROSGD_MEDIA=mac`, for the Mac's own decoders ([the media starter](#819-the-media-starter)).
8. For `!Antiquity` it creates the write folder `<Choices$Write>/Antiquity`, or `$ROSLIN_HOME/Choices/Antiquity` when `Choices$Write` is unset, and exports `ANTIQ_WRITE` and `Antiquity$Write`.
9. It loads `!SpritesV,a6f` and `!Sprites,ff9`, where they exist, into the Wimp's sprite pool.
10. It loads the Choices from `$ROSLIN_HOME/Choices/<Name>/Choices`, with `$HOME` in place of `$ROSLIN_HOME` when that is unset.
11. For a `urls` application it hands over to a running copy if there is one, as described in [section 8.12](#812-single-instance-hand-over). A file name on the command line becomes a `file://` address first. Any other application started with a file hands the file over in the same way.
12. It creates the Info box and the icon bar icon, whose menu has Info, Help..., New, Documents and Quit. After New come Examples, for an application with `examples`, and Connections, for `!Terminal`. Every entry does something: the shell has no Choices window, so it has no entry for one.
13. It opens what the command line names, as described in [the command line](#55-the-runimage-command-line), or else a new document. It then starts the automation socket, except in an application with `terminal 1`, and offers any recovery copies.

### 8.7 The main loop

1. While any document exists, the shell asks for null events every 50 ms, or at once while Declaritive follows a held button. While a key is held in a document whose engine asked for the keys held (`keys`), it asks every 16 ms, since a key let go makes no event and is told at the next null. Poll words are served before null events, so the shell makes a null event itself when one is due.
2. While a slide show is on, the show's window is redrawn from the page, and its clicks and every key go to the show's engine as `key` lines. ADJUST sends `key 8 0`, SELECT `key 32 16` and MENU `key 27 0`. The 16, which no key has, tells the engine that it was a click: a slide of !Present's can be set not to go on at one.
3. A close request on a document window closes the document, asking first if it has unsaved changes.
4. Messages go to the shell's own message handler first, and then to `decl_dispatch()`.
5. After a key event the shell sends `held` to the documents that asked for keys. For viewports it sends `view` after every event except null and poll word events.
6. On a poll word or null event it serves the automation socket and drains each document's lines, at most 256 per document.
7. On a null event it does each open document's periodic work in `tick()`: the keys held, the view, the tile map's water, the hand tool's drag, and the pointer's place for the rulers and the help zones. It saves the properties pane's width half a second after the last `props.width` event. It then runs each document's OLE timer, `ole_tick()`.
8. Message_Quit ends the shell without asking.
9. At exit it stops the automation socket, deletes every document and closes Declaritive.

### 8.8 A new document

1. The shell takes the rulers, guides, grid, properties pane and zoom from Choices. A plain window is always at 100%.
2. It sizes the window for an A4 width plus the desk margin at the zoom, limited by the screen less the properties pane. Each document is cascaded 48 OS units from the last.
3. It creates the document window, the save box, an export box for each export, and the query, ask, choose, question and job boxes.
4. It opens the engine, with the `ROSAPPS_SCENE` flag when `scene3d` or `tower` is set, or `ROSAPPS_SIDE` when `side_window` is. With `cell 1` the cell is named after the application, takes grants, binds the application directory at `/app` and the system's font set (`$ROSLIN_RES/Fonts`, when it exists) read-only at `/res/Fonts`, adds network binds and the network flag when `cell_net 1`, and has the environment from `cell_env` plus `PATH=/bin`, `HOME=/tmp`, `TMPDIR=/tmp`, `ROSLIN_HOME=/tmp` and `ROSLIN_RES=/res`, with a 256 MB `/tmp`. If the engine cannot start, the shell reports it and deletes the window.
5. It sends `scrap PATH t<session>_` when the application has `thumbs`, where `PATH` is `PubThumbs<session>` in the OLE scrap folder. For a viewport with `view_rulers` it sends `rulers on` or `rulers off`. It then sends the `grid` and `guides` lines, and last the `new_line` or `open` line, if any.
6. The window opens when the first `doc` line arrives. The shell fits the zoom if `fit 1`, binds the page, places the window and gives it the caret. A plain window is centred.

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Open : first doc line
    Open --> Modified : modified 1
    Modified --> Open : modified 0 or saved
    Open --> Hidden : close with close_hides
    Hidden --> Open : icon bar or Documents
    Modified --> Asking : close
    Asking --> Modified : Cancel
    Asking --> Deleted : Discard, or Save then close
    Open --> Deleted : close
    Deleted --> [*]
```

Deleting a document ends its slide show, stops its GPU presenter and its scene presenter, tells its task windows to end, ends its OLE sessions and deletes their scrap files, stops its sound stream, closes its engine and deletes its boxes. When the application was started for one program with `run_quits 1`, deleting the last document ends the application.

A click on a document window's close icon closes the document, asking first about changes that are not saved, and ends its engine and its presenter. With `close_hides 1`, unless the application was started for one program, it hides the window and sends the engine `hidden`. The shell asks Declaritive for the window's handle and never keeps one: Declaritive makes the Wimp window again when its scroll bars come or go. The icon bar icon or the Documents menu shows a hidden window again and sends `visible`.

### 8.9 Saving and exporting

1. Save on a document with a path saves straight back. Otherwise the save box opens. F3 opens the save box, Ctrl-S saves and Ctrl-P prints, unless `dev_keys 1` leaves F3 and Ctrl-P to the engine.
2. The shell sends `save PATH`, or for tabbed documents `save PATH|PATH|TYPE`, or `export EXT PATH`.
3. It waits up to 10 s for `saved`, `error`, `saveheld` or `job`.
4. On `error` it reports the text.
5. On `job N`, for an export only, it opens a progress box and lets the export continue. `jobat`, `jobdone` and `jobfail` update it, and Cancel sends `jobstop N`.
6. On `saveheld`, or after 10 s while the engine still runs, the save is held until a later `saved`. On `saveleft` the user has given it up: nothing is held, and a close or a quit that waited for the save is given up too.
7. On `saved` it sets the file's type with `ro_set_type()` if the file does not have it already. The document takes the new name unless the save went to a scrap file or to memory.
8. Any other reply is reported as "The engine did not save the document."

Closing a modified document, Quit from the icon bar, Message_PreQuit, and a menu entry that replaces a modified document all ask the question of libriscos (K03, section 8.11): Discard, Cancel or Save. For a close it is about the one document, and for Quit and PreQuit about all that are modified. Save writes each to its file. One without a path has the save box, and its window is shown. The quit or the close goes on when the last is saved, and is given up if a save fails, a save box is put away, or the user saves or opens a save box for another reason. A save to another program (a scrap file or memory) is a copy, and does not count.

For a window of tabs (`tabs`) the engine is asked. `unsaved TAB` asks how many tabs are not saved (0 for all, else one tab's number) and is answered `unsaved N|TITLE`. `unsavedtab TAB` brings the first of them to the front and is answered `unsavedtab TITLE|FILE|TYPE`. `closetab TAB` closes a tab without asking. The engine says `closeask TAB` when a changed tab is to be closed. Such an engine sends `tabmodified 0|1` for the tab shown as well as `modified` for them all: the title's `*` follows the first, and the question on closing the second (K14-R27).

An entry that puts another document in place of the one in the window asks the question above before it is sent, while the document is modified. These are the entries of the menus listed in `replacing_menus`, and the single entries listed in `replacing_items`, each as `MENU ENTRY` with the numbers of the `menu` line. The document then has no file, so the next save opens the save box and does not write over the file of the document that was replaced.

When an engine opens its own save box with `savefor ID|TYPE|LEAF`, the box offers `LEAF` without leading dots, or `Download`. A bare leaf, one with no `/` and none of the characters `.:$<&@%^\`, goes to `Downloads` in `$ROSLIN_HOME`, else `$HOME`, else `/tmp`. Any other name is converted to a Linux path. The shell gives the name its type with `ro_save_path()` and sends `savedto ID PATH`.

### 8.9a Recovery copies

The shell keeps a copy of a document that has changes and is not saved, so that a fault in the engine or in the shell loses little work. UNSAVED.md, "The shell's copies", describes what the user sees and which applications have it.

1. Before the first copy the shell sends `keepcopy` with no path. An engine that knows the line answers `notkept`. One that says nothing is asked nothing more.
2. A copy is asked for 2 s after the last change, or 10 s after the first change if they go on, and then no more often than once a minute. A document that is slow to write is copied less often, so that at most a twentieth of the time goes on it. None is made while a mouse button is held or a save is held.
3. `keepcopy PATH` names a file in `Choices/<Name>/Recovery/<id>/1` or `2`, used in turn, and the shell does not wait for the answer. On `kept` it writes `Head`, which says what the copy is of, by a rename. So a fault at any moment leaves a whole copy.
4. A copy is removed when its document is saved, when its changes are given up and when it is closed.
5. When the engine stops, or when the application is next started or opens a file that has a copy, the window "Work that was not saved" offers what there is: Open, Open all, Later and Delete... The shell sends `open PATH`, or `recover PATH` to an application with tabs. The document comes back as not saved.
6. The shell holds a lock on each of its copies, so that a second copy of the application neither offers nor touches them.

No copy is kept for an application with no `save_type`, for an engine in a cell, for a terminal, or for a document edited for another program by OLE.

### 8.10 Files for a celled engine

A celled engine cannot see the user's files, so the shell changes each file line.

1. A path given as a `file:///` address is treated as the file. A line whose path does not start with `/` is sent unchanged.
2. For `open PATH` it finds the file's real path and the folder to show for it, grants that folder read-only with `rosapps_grant()` and sends `open /granted/N/PLACE`, PLACE being the page's path in it, keeping any `|` fields.
   - The folder is the page's own, except for the system's own pages (`cell_site()`), whose style sheets and pictures are in folders beside theirs. For a page in Home's `Documents.ROSLINLANG` or `Documents.ROSLINSPEC` it is that folder. For one in `/roslin` it is the folder above as long as that has an index page, and never one that holds an application. An index page elsewhere changes nothing. If the folder may not be shown, or the grant fails, it opens the file for reading and sends `openfd LEAF` with the descriptor.
   - If the folder may not be shown, the page goes alone. These folders are never shown: Home's top and any folder that holds Home; `Choices` and what is in it; a folder at Home's top whose name begins with a dot, and what is in it; any folder directly in the machine's root, such as `/tmp`; and `/proc`, `/sys`, `/dev`, `/run`, `/etc` and `/state`.
   - With `cell_own 1` the cell is not there until the engine says `hello`, so a file opened earlier waits for it.
3. `save PATH` becomes `savefd LEAF`, `export EXT PATH` becomes `exportfd EXT LEAF`, and `savedto ID PATH` becomes `savedfd ID LEAF`, each with a descriptor.
4. Files for writing are created with `O_NOFOLLOW` and truncated, with mode 0600 under the Downloads folder and 0644 elsewhere.
5. If the file for `savedfd` cannot be opened, the plain `savedto ID PATH` is sent, so that the engine fails at once. Any other file that cannot be opened is reported as one that could not be opened or written.

An engine in a cell reads what comes from anywhere, so the shell does no more for it than a browser needs.

- The shell acts only on the lines that !Browser's and !NetSurf's engines say (`cell_may_say()`). It logs the first word of any other line and drops it. So it starts no command, opens no file, plays no sound and begins no OLE session for such an engine.
- `openwindow ADDRESS` opens a file only if the address is in a folder already granted to that engine (`/granted/N/...`). The new engine is granted the same folder. Any other address is sent to the new engine unchanged, and can name only what that engine's own cell holds.
- What such an engine can still do to the desktop: name its window, put up a message, a menu, a question or a save box, open another window of its own application, take the clipboard, and ask for what is on it.

### 8.11 Printing

1. With `prints 0`, or no engine, the shell reports "There is no printer on ROSLIN yet." Otherwise it reads the printable area with `pdriver_page_size()`, converts it from millipoints to OS units and sends `printstart W H`.
2. It waits 3 s for `printpages N` or `error`. `printpages N` selects vector printing. Silence or an error selects sprite printing.
3. For vector printing it sends `printpage N` for each page and collects `pr`, `pl`, `pt`, `pc`, `px` and `ps` lines until `pagedone` or `error`, waiting up to 5 s for each line.
4. For sprite printing it sends `printpage N 180 PATH`, where `PATH` is the scrap file `.print-<pid>` in `$ROSLIN_HOME`, else `$HOME/.roslin`, else `/tmp`. It waits up to 10 s for `printpage N PAGES`, which also gives the page count, and reads the sprite file back with `rosprite::read_file()`.
5. It fetches page 1 before it opens the print job `printer:TITLE`.
6. For each page it gives PDriver a rectangle and draws the lines or the pixels in each band. Each `px` line is checked against the buffer's bounds. A sprite page is at 180 dpi, one pixel to an OS unit, and is shrunk to fit the printable area.
7. It ends the job, or aborts it on error, restores the previous job, and sends `printend` for vector printing.

In the vector lines, coordinates are OS units from the page's bottom left and colours are `&BBGGRR`. `px X Y W H OFF` draws `W` by `H` premultiplied `0xAARRGGBB` pixels from offset `OFF` of the engine's buffer. `ps FAMILY STYLE SIZE16 C X Y TEXT` draws text with its baseline at `X Y`, where `FAMILY` is `sans`, `serif` or `mono`, `STYLE` is 0 plain, 1 bold, 2 italic or 3 both, and `SIZE16` is the size in sixteenths of a point.

Print text uses Homerton for sans-serif, Trinity for serif and Corpus for monospace. A missing style falls back to the plain style, and then to font handle 0.

### 8.12 Single-instance hand-over

An application with `urls 1` keeps one copy running. Any other application started with a file, while a copy of it is running, gives the file to that copy, which opens it in a window of its own.

1. The starting copy looks for another task with the same name using `taskmanager_enumerate_tasks()`.
2. If it finds one, it sends Message_URL as a recorded message, with the address, `x-roslin:new-window`, or the file's name after `x-roslin:open:`.
3. If the message comes back unanswered, the running copy did not take it, and the new copy carries on. A reply or an acknowledgement means the message was taken. If nothing comes within 3.5 s, the message also counts as taken. When the message is taken, the new copy exits.

### 8.13 GPU layers

When an engine sends a `gpu` line, `gpu_line()` takes `N` descriptors from the queue. `gpu 0` removes the layer and needs no answer. If the line does not have all eight fields, or `N` exceeds 4, or fewer descriptors arrived, it answers `gpu off bad line`. Otherwise it calls `wimp_gpu_layer()` over the page. A slotted session or an unbound page is answered `gpu off no page`, and any other refusal `gpu off refused N` with the error number. The layer covers the page from its top left at (margins left, −margins top), 2 × w by 2 × h OS units, and is pinned when the page is pinned. On success the link sends `gpu on` with the layer's two descriptors.

### 8.14 OLE

As a client:

1. The engine sends `oleedit TYPE|KIND|PROG`, where `TYPE` is a hexadecimal file type and `PROG` optionally names the program wanted. The shell makes a handle from the low byte of its task handle and the time in centiseconds, and a scrap file under `<Wimp$ScrapDir>/ROSAppsOLE/`, or `Scrap/ROSAppsOLE` in the home folder when `Wimp$ScrapDir` is unset. It sends `olewrite H PATH`.
2. The engine writes the file and sends `oleopen H`. The shell sets the file's type and broadcasts Message_OLEOpenSession as a recorded message. Its first field holds the server's name: the program asked for, or else the `-N` name of `OLEServer$Type_XXX`. The file is named in its RISC OS form.
3. The shell offers the session again every 2 s until a server takes it. After the first unanswered offer it starts a server once. `OLEServer$Type_XXX` is `-N NAME -R COMMAND`, or a command alone. When the engine named no program, or the one that `-N` names, the shell obeys the command. For any other program it runs `Filer_Run <PROG$Dir>`, and when that variable is unset it reports that the program is not known and drops the session. With no program and no command it reports that no program is known to edit the data and drops the session. It gives up after 3 minutes, reporting "The program to edit the data did not start."
4. Message_OLEOpenSessionAck records the server, when the session has none yet. Message_OLEFileChanged from the server sends `oleread H PATH`. Message_OLECloseSession from the server sends `oleclosed H` and deletes the scrap file. An engine's `oleshow H` brings the server's window forward by sending it Message_OLEOpenSession again.

The size of the frame a drawing or a painting is in goes to its editor as the file's paper: the client's engine writes an SVG with the frame's `width`, `height` and `viewBox`, or a PNG with paper added to the frame's shape (`libs/picture/src/paper.rs`; `docs/OLE.md`, "The paper"). There is no message for it.

As a server, the shell answers Message_OLEOpenSession for a type it opens or lists in `ole_types`, when the message names it or, if the message names no program, when `OLEServer$Type_XXX` names it. The name is the server's alone, or the text after a `>`. Format 1 is a new offer, as format 0 is. An offer for a session it holds, of any format, brings that document's window forward. The client's file is found with the variables in its name expanded. It acknowledges with Message_OLEOpenSessionAck and opens the file in its untouched first window or a new window. The window's title is `<Kind> from <client>`, where the kind is Data, Drawing, Picture or Part by file type, and the client is named by its task's name. 0.8 s after the user's last action in the window, or after `modified 1`, it saves the document back to the file, with `save` or the export of the client's type, waits up to 10 s for `saved`, and sends Message_OLEFileChanged. Save in such a window does this at once, and so does closing it while it is modified. Message_OLECloseSession from the client deletes the document. Deleting a document ends each of its sessions with Message_OLECloseSession.

```mermaid
sequenceDiagram
    participant E as Client engine
    participant C as Client shell
    participant S as Server shell
    E->>C: oleedit TYPE|KIND|PROG
    C->>E: olewrite H PATH
    E->>C: oleopen H
    C->>S: Message_OLEOpenSession
    S->>C: Message_OLEOpenSessionAck
    S->>C: Message_OLEFileChanged
    C->>E: oleread H PATH
    S->>C: Message_OLECloseSession
    C->>E: oleclosed H
```

### 8.14a The clipboard

The shell's clipboard is Declaritive's (`decl_clip()`, libriscos's `riscos_clip.h`, K03 8.10a), which answers other programs and converts between formats (`docs/CLIPBOARD.md` 9). Types in these lines are names as `ro_clip_name()` gives them (`UTF8`, `Text`, `HTML`, `RTF`, `CSV`, `CSVUTF8`, `PNG`, `Sprite`, `DrawFile`, ...), MIME types, or file types in hexadecimal.

- `claim` alone: the shell sends `clipget`; the engine answers with `clip TEXT` lines (UTF-8, escaped as `pastechunk` is) and `clipend`. The text is offered as UTF8, `0xFFF`, HTML and, with a tab, CSV. It is no longer made Latin-1 first.
- `claim TYPE ...`: the engine offers these types, best first, and nothing is fetched yet. When a program asks, the shell sends `clipget TYPE` for the one chosen, and the engine answers with `clip TEXT` or `clipb BASE64` lines, then `clipend`. The shell gives up after 0.5 s without a line, 1,000,000 lines or 64 MB. `secret` among the types marks the offer secret; `transient` keeps it from the history.
- `wantpaste` alone: if this document holds the clipboard, `paste` (the engine's own). Otherwise the shell asks for UTF8, then `0xFFF`, and sends the text as UTF-8 in `pastechunk` lines and `pasteend`, or nothing when nobody holds the clipboard.
- `wantpaste TYPE ...`: the same, asking for these types; the answer is `pastetype TYPE`, the data in `pastechunk` lines when the type is UTF-8 text (UTF8, CSVUTF8, HTML, Markdown, a list of files) or `pasteb BASE64` lines otherwise (576 bytes a line), then `pasteend`; `pasteend` alone means nothing came.
- `dropat X Y`: text from another program was let go at `X Y` on the page, as `press` gives a place, and follows in `pastechunk` lines and `pasteend`. The engine moves its caret there first. An engine that does not know the line puts the text at its caret. It is not sent for text let go off the page, for a text file, or by !Terminal.

In a program that saves documents, Ctrl-Shift-V is not sent as a `key`: it opens !Clipboard's history (`docs/CLIPBOARD.md` 5). !Terminal, a plain window and a browser keep it.

### 8.15 Towers, tile maps and scenes

An application with `tiles 1` has its page drawn by the shell, not by the engine. The other two fields choose the kind of picture: `scene3d` as well gives a scene, `tower` without `scene3d` gives a tower, and neither gives a tile map. A `tower` or `scene3d` field without `tiles` has no effect on the drawing. On the first bind the shell marks the page surface as drawn here, and for a tower or a tile map as reporting clicks in the whole document's pixels. It then tells the engine where to put its blocks:

| Kind | Line sent |
|---|---|
| Scene | `scene3d 16777216 29360128 3` |
| Tower | `tower 16777216 20971520` |
| Tile map | `tiles 33554432` |

It sends `scale PPMM` whenever the zoom changes. For a tower or a tile map the window's extent is the whole document at the zoom. At a new zoom, what was in the middle of a tower's view stays there; but if the tower itself was in the view and would not be now, the view goes to the nearest part of it. The engine says where the tower stands with `built X0 Y0 X1 Y1`, in the tower's units.

- On `tower` the shell writes a frame count at the live block's offset 8 that rises by 2 on each frame, because the tower engine leaves it at 0. It asks `Tower-gl` for a frame, starting it on first use. Otherwise it draws the tower into the page with `roslin_tower_render()` and calls `rosapps_drawn()`.
- On `tiles` it takes the block at 32 MB with `roslin_tiles_take()`. When `Tiles-gl` may run, it copies the block to 64 MB, with the copy's frame count odd while it copies. It draws and sends `shown`. Water is redrawn at most 5 times a second and for no more than a sixth of the time.
- On `scene3d` it asks `Scene-gl` for a frame, starting it on first use. Otherwise it starts `Scene-<arch>` once, with pipes as its standard input and output, the buffer as descriptor 3 and the buffer's size as its first argument. It writes `draw W H 16777216 29360128 60` and reads one reply line: `drawn`, `busy` or `error ...`.

A GPU presenter starts only on Linux, and only when all of these hold:

- neither `ROSLIN_GPU_OFF` nor the switch file `/tmp/roslin-gpu-off` exists;
- the program is executable beside `!RunImage`;
- the Mesa root, `$ROSLIN_GL_ROOT` or `/roslin/gl`, has `usr/lib`;
- the root has a render node, `dev/dri/renderD128` to `renderD135` inside it, or the switch file `/tmp/roslin-gl-soft` names a software root, which needs no render node;
- the session has a buffer descriptor.

The shell forks. The child moves the socket to descriptor 3, the buffer to 4 and the program, opened for reading, to 5, which it makes close-on-exec. It closes descriptors 6 to 1023, empties its signal mask, enters the Mesa root with `rl_own_chroot()` (`chroot()`, in a user namespace of its own when the shell is not root) and runs the program with `fexecve()`. Between `fork()` and `fexecve()` it makes only system calls.

The presenter protocol has the shell send `page W H` (or `page W H X Y PW` for a film), `draw ARGS`, `check` and `quit`. Before the first `page`, and when the desktop's size or the panel's changes, libriscos sends `density N`, the panel's pixels to one of the desktop's in thousandths, so that the presenter can draw at the panel's own pixels (GPU-LAYER.md). The presenter replies `ready ...`, `nogpu WHY`, `gpu ...` with descriptors, `drawn`, `redrawn`, `posted` or `checked NOTE ARGS`. The shell answers a well-formed `gpu` line with `gpu on`, carrying the layer's two descriptors, or `gpu off refused N`. The program's arguments are its blocks' offsets: `16777216 20971520` for `Tower-gl`, `16777216 29360128` for `Scene-gl` and `67108864` for `Tiles-gl`. On `quit` the shell waits up to 0.5 s for the presenter to end and then kills it.

```mermaid
stateDiagram-v2
    [*] --> NotTried
    NotTried --> Started : program and render node found
    NotTried --> None : no GPU
    Started --> Ready : ready
    Started --> None : nogpu or end of file
    Ready --> None : end of file or failure
    None --> [*]
```

In the `None` state the processor draws.

If `/tmp/roslin-gl-check.<Name>`, or else `/tmp/roslin-gl-check`, exists, the shell removes it and has the next frame drawn by both the GPU presenter and the processor and compared. The file's path is the stem. The result is added to `<stem>.txt` and printed on standard error, and both pictures are written as `<stem>-gpu.ppm` and `<stem>-cpu.ppm`.

### 8.16 Films

1. After the first `doc` line, if `Film-gl` lies beside `!RunImage`, the shell starts it. If `Glass-gl` lies there instead, the shell starts it when the engine says `film want` (!Terminal, the first time a theme with glass is worn), and treats it as it treats `Film-gl`. An engine may name a helper of its own with `film want NAME`, where `NAME` is a plain name ending `-gl` (letters, digits, `-` and `_` only, no path) lying beside `!RunImage` (!Blightward's `Blightward-gl`); the shell starts it once in the same way, and a name of any other form is ignored. On `ready` it sends `film gpu` to the engine.
2. The engine sends `film OFFSET N X0 Y0 X1 Y1`. If the presenter is not ready the shell answers `film cpu`. If the box is invalid it answers `film shown`. When the viewer moves it sends the presenter `page W H X Y PW`, and then `draw OFF N`.
3. When the presenter sends `gpu`, the shell calls `rosapps_gpu_part()` over the viewer. On `drawn` it calls `rosapps_drawn()` for the viewer and sends `film shown`. On `posted` it sends `film shown`. `redrawn` is the last frame drawn again, so it only calls `rosapps_drawn()`.
4. `film off` removes the layer but keeps the presenter. `film failed` stops the presenter. If the presenter fails, the shell sends `film cpu`.
5. For a check, the presenter's `checked N` makes the shell keep the viewer's pixels and send the engine `film check N`. The engine's `film checked N` makes the shell compare the two pictures and send `film shown`.

### 8.17 Sound

On `sound PATH` the shell plays a WAV file with `sound_play()`. If soundd is missing, the shell notes it once on standard error. On `audio OFFSET` it streams the ASND ring at that offset of the buffer through soundd with `sound_stream()`, in place of any earlier stream, until the document closes.

An application with `tunes 1` turns a MIDI file (&FD4) or an ABC tune in a text file dropped on a document into a WAV file (&FB1) and drops that instead. It runs `Synth-<arch>` beside `!RunImage`, writing to a scrap file in the OLE scrap folder. The instruments are General MIDI, `-gm`, when the engine chose `gm` and a SoundFont is found in `SYNTH_SF2` or `$ROSLIN_RES/Synth/GeneralUser.sf2`. Otherwise they are the chip's, `-chip`. A tune that gives no WAV file larger than 44 bytes is reported as one that could not be played into sound.

### 8.18 Automation

1. `auto_start()` checks that the directory `<wimpd socket>.auto` belongs to the user, is a real directory and is closed to group and others, making it with mode 0700 if it is missing. If the check fails, or the socket's path would be 100 characters or more, the shell has no automation socket.
2. It makes the socket with mode 0600, listens with a backlog of 4, and installs `rosapps_on_send()` so that sent lines can be recorded.
3. `auto_service()` accepts a client only if its user id matches, and at most 8 clients at once. It reads lines of up to 1 MB and answers the requests in [the automation socket](#57-the-automation-socket). A client that sends more than 1 MB without a newline is dropped.
4. A client that does not read for about 200 ms, 200 tries 1 ms apart, is dropped.
5. `auto_stop()` closes every client and the socket and removes the socket's file.

### 8.19 The media starter

`roslin-media` starts the media helper of `!Movies` or `!Reel` in a cell named `media`. In our QEMU on a Mac the helper's name is `mac`: no program is started, and the engine's socket goes to roslin-init's media service (`roslin-media serve`, `apps/rosapp/mac_media.h`), which has the Mac's own video hardware do the work.

1. The cell has no network, and a forbidden system call ends it. Its root is the Mesa root, and it binds the render node as a device. The render node is the first of `/dev/dri/renderD128` to `renderD135` that exists.
2. It puts empty directories over `/run`, `/home`, `/root` and, where it exists, `/host`, and has a 64 MB `/tmp`.
3. The helper gets descriptors 0 and 2, and the environment `PATH=/usr/bin:/bin`, `HOME=/tmp`, `TMPDIR=/tmp`, `XDG_CACHE_HOME=/tmp/cache`, `XDG_RUNTIME_DIR=/tmp`, `GST_REGISTRY=/tmp/gst-registry.bin`, `GST_REGISTRY_FORK=no` and `LANG=C`.
4. Run as root, it makes a private device node with mode 0600, owned by the cell's user, in a temporary directory under `/run`, and removes it once the cell stands. Run as a user, the render node, or a node of the same device named by `ROSLIN_MEDIA_NODE`, must already be readable and writable by that user. The temporary directory is then under `$TMPDIR` or `/tmp`.
5. It polls every 100 ms and kills the helper 1 s after the engine's end of descriptor 0 closes.
6. It exits with status 127 when no helper can run: the system has no cells, the helper is not executable, the Mesa root has no `usr/lib`, there is no render node, or the cell cannot be made. The engine takes status 127 to mean that it must decode with its own decoders.
7. Otherwise it exits with the helper's exit status, or 128 plus the number of the signal that ended it.

When `ROSLIN_MEDIA_LOG` names a file, the starter appends the helper's standard error to it, with mode 0600 for a new file, and also writes there the reason for any status 127.

### 8.20 Generating `AppConfig`

`tools/rosapp-config.py` reads two Mojo files from BOX.

1. From `shell/rosapp.mojo` it reads the `AppConfig` structure: each field's type (`String`, `Int`, `Bool`, `List[Int]` or `List[String]`), the constructor's parameters and the defaults. It fails on any other type, on a field with no default, and if there are fewer than 40 fields.
2. It adds the ROSLIN fields (`ROSLIN_FIELDS`, in [section 11.2](#112-roslins-overrides-in-toolsrosapp-configpy)) that BOX lacks. A field of the same name in BOX's structure takes precedence.
3. It reads the application's `def main():` as Python, with Mojo's `var` dropped. It evaluates only the `AppConfig` constructor, `cfg.FIELD = v`, `cfg.FIELD.append(v)`, `for` loops over lists it can evaluate, local assignments, calls that hand `cfg` to the shell, and `try` bodies. Any other statement that names `cfg` is an error.
4. It applies ROSLIN's overrides, listed in [section 11](#11-configuration), and fails if `window` is not `normal` or `plain`.
5. It writes `AppConfig` in the structure's field order, with booleans as 1 or 0, integers of 0 or more in hexadecimal (`0x...`), negative integers in decimal, and list headers as `FIELD[] N`. A field left at its default is written too.
6. It writes `!Boot,feb`, which sets `<Name>$Dir`, loads `!Sprites` and, when `res/TypeSprites/<Name>,ff9` exists, `Types` with `IconSprites`, sets `Alias$@RunType_XXX` for each type in `types`, and copies the `OLEServer$Type_XXX` lines from BOX's `!Boot`. Each such line must have exactly the form `Set OLEServer$Type_XXX -N <Name> -R /<<Name>$Dir>`, or the tool fails. For each type in `ROSLIN_SECOND_TYPES`, `!Boot` sets the run type only when it is not already set. For each type in `ROSLIN_EDIT_TYPES`, `!Boot` and `!Run` do that and also set `Alias$@EditType_XXX`.
7. It writes `!Run,feb`, which sets the same variables, sprites, run types and OLE server lines, without the conditional run types, then runs `WimpSlot -min 4000K` and `Run <Name$Dir>.!RunImage %*0`.

The application's name must be a letter followed by letters and digits, so that it can be part of a system variable's name.

### 8.21 Building an application directory

The `Makefile`'s `rosappdir` rule builds `out/<target>/!Name/`.

1. `!RunImage` depends on the shell, `tools/rosapp-config.py`, `rosapp.mojo` and `Name.mojo`.
2. The rule runs `tools/rosapp-config.py`, copies `!SpritesV,a6f`, and copies `res/TypeSprites/Name,ff9` as `Types,ff9` when it exists.
3. It copies every other file of BOX's `shell/!Name`, except `!Boot,feb`, `!Run,feb`, `!Build,feb`, `Rebuild,fff`, Mojo files, `Engine-*`, `!RunImage` and `!SpritesV,a6f`.
4. It copies the shell as `!RunImage` and runs `tools/appicons.py`.
5. `make engines` builds the engines with cargo and adds `Engine-<arch>` to each application, with `-macos` for the Mac. It also adds `Scene-<arch>` to `!Antiquity` and `Synth-<arch>` to `!Studio`.
6. `tools/engines-from.sh CHECKOUT before` copies the tower libraries (`libroslin_tower.a`) that the shell links. `tools/engines-from.sh CHECKOUT after` copies each target's `engines` folder, `scene-probe`, `synthrender`, and each application's `Engine-*`, `Scene-*` and `Synth-*`. It skips `!GamePane`, `!GraphTask`, `!BASIC`, `!Logo`, `!Code` and `!NetSurf`, whose engines `make` builds. With no second word it does both. The script stops at the first command that fails. It then checks any NetSurf trees with `tools/ns-paths.sh`.

## 9. Concurrency and resources

The shell is a single-threaded, event-driven Wimp task. The only other thread is one detached `err_reader()` thread for each engine. It copies the engine's standard error and keeps the last lines under a mutex. `rosapps_ended_well()` waits up to 0.2 s for that thread to finish before it builds the report.

Engine sockets, GPU presenter sockets and automation sockets are all watched through `wimp_poll_word()`. Their lines are read on poll word events and null events.

Writes to engines and clients do not block:

- `say()` waits at most 5 s at a time and reads engine output while it waits.
- `say_fds()` retries 500 times at 10 ms intervals.
- A plain line to a GPU presenter is dropped rather than wait, and the shell notes it on standard error.
- An automation client that does not read is dropped after about 200 ms.

Two writes do block. `gpu on` with its descriptors goes to a GPU presenter with a blocking `sendmsg()`. The `draw` line to `Scene-<arch>` is a blocking write to its pipe, and the shell then blocks until it reads the reply line.

Some operations wait for a reply, polling every 2 ms, and hold up the shell while they wait. Lines that arrive meanwhile are kept and handled later by `drain()`.

| Wait | Limit |
|---|---|
| Save | 10 s |
| OLE write-back | 10 s |
| Clipboard fetch | 5 s per line |
| `menuat` | 0.2 s |
| `printstart` | 3 s |
| Vector print line | 5 s |
| Sprite print page | 10 s |
| `Scene-<arch>` reply | None |

The page buffer is the shared structure between a shell and its engine (see [the shared state](../01-high-level-design.md#8-the-shared-state)). The engine writes pixels, sends `damage`, and does not write those pixels again until `shown`. Tower, tile and scene blocks are guarded by a seqlock frame count at offset 8 of the live block, read and written with acquire and release order. A copy is good when the count was even and the same before and after.

GPU presenters and scene programs are separate processes. A presenter's buffers reach wimpd as descriptors, and wimpd composes them without copying.

## 10. Errors and failure

| Failure | Detection | Result |
|---|---|---|
| Engine not found or not executable | `executable()` in `open_engine()` | `WE_BAD_PATH`. The shell reports "!Name's engine could not be started (PATH, error N)." and deletes the document's window. |
| No free session, or no socket or memory | `open_engine()` | `WE_NO_ROOM` |
| Page too large for its room | `rosapps_bind()` | `WE_NO_ROOM` |
| Engine exits or crashes | End of file or error on the socket | `ended` is given once. The shell stops any GPU presenter and closes the session. If the engine did not end well, the shell prints `rosapp: the engine has stopped: REPORT` on standard error and shows "The engine has stopped." It then closes the document, asking first if it has unsaved changes. An engine that exits with status 0 closes its document quietly. |
| Engine stops reading | `say()` waits 5 s | The line is given up. The socket is shut down if part of the line was sent, and the session ends. |
| Malformed `gpu` line | `gpu_line()` | `gpu off bad line` |
| Unknown line | Shell's line handler | Ignored |
| Cell cannot be made, or a grant fails | `riscos_cell_spawn()`, `riscos_cell_grant()` | The reason from `riscos_cell_why()` is printed |
| `AppConfig` missing or wrong | `load_config()` | An error box and exit status 1 |
| Save not confirmed | 10 s wait | The save is held until a later `saved` |
| Printing fails | `pdriver_*` | The PDriver error text is reported. With no printable area the shell reports "The printer cannot be found." With `prints 0` it reports "There is no printer on ROSLIN yet." |
| GPU presenter cannot start | Start checks in `gl_start()` | The processor draws, and nothing is reported |
| GPU presenter fails | `nogpu`, end of file, or a film frame not shown in time | `rosapp: !NAME is drawn by the processor: WHY` on standard error, and the processor draws |

The shell's error boxes are titled `Message from <Name>`. They also cover a window that cannot be made, a file that cannot be opened or written, `Not found: P`, "The engine did not save the document.", an export's failure text, an unknown or failed OLE server, a tune that cannot be rendered, and a presenter that cannot be started.

`tools/rosapp-config.py` exits with status 1 and `rosapp-config: MESSAGE` for an unread statement, a wrong type, an unknown field, a bad override, a name that is not safe in a variable, a newline in a string, or a malformed `OLEServer` line. Given the wrong number of arguments, it prints its usage and exits with status 1. `tools/engines-from.sh` exits with status 2 on bad usage or when given its own checkout, and with status 1 when an application directory is not built. A target whose `out` folder is not built is skipped with a message.

`AppConfig` errors are reported with these texts: `no AppConfig at PATH`, and, each after `AppConfig: `, `FIELD[] twice`, `FIELD has N values`, `no FIELD`, `no name`, `menu_names and menu_items differ in number`, `the exports' lists differ`, and `window X (normal or plain)`.

## 11. Configuration

### 11.1 `AppConfig` fields

The optional fields and their values when absent:

| Field | Default | Meaning |
|---|---|---|
| `props` | on | The properties pane is shown (any value but `0`) |
| `view_toggles` | on | The toolbar has the rulers, guides and grid buttons (any value but `0`) |
| `print_button` | on | The toolbar has the Print button (any value but `0`) |
| `guides_on` | off | Guides start on |
| `pastes_text` | 1 | Text can be pasted |
| `places` | 1 | The window is placed by the shell |
| `geometry`, `colours` | 0 | The inspector shows editable geometry fields, and with both set a colour as well |
| `fit`, `refit` | 0 | The zoom fits the page when it opens, or again when it changes |
| `zoom_keys` | 0 | Ctrl with + and − zooms, and Ctrl-0 fits the page |
| `menu_context` | 0 | MENU on the page goes to the engine with `menuat` |
| `menu_app` | 0 | The engine's menu over the page ends with App, the window's own menu (`!Browser`) |
| `rulers` | 1 | Rulers are shown |
| `viewport`, `view_rulers` | 0 | The engine draws only the view, and the view has its own rulers |
| `formula_entry` | 0 | The formula bar's field is the entry box, for an engine that writes formulas. The shell says `writes` to it at the start |
| `side_window` | 0 | The engine may open a second window on its document |
| `scroll_down` | 1 | The window has a scroll bar down it. 0 is for a picture that always fits the window's height (`!Movies`) |
| `examples`, `example_groups[]` | none | A folder of the application's programs for the Examples menu on the icon bar, and the order of its groups |
| `formula_bar`, `address_bar` | 0 | A formula bar, or with both set an address field in the toolbar in its place |
| `opens_apart`, `imports_any` | 0 | Each file opens its own document, and any file type may be imported |
| `dev_keys` | 0 | F3 and Ctrl-P go to the engine |
| `tabs` | 0 | A document holds several files in tabs |
| `close_hides` | 0 | Close hides the window and sends `hidden` |
| `thumbs` | 0 | The engine makes page thumbnails |
| `run_quits` | 0 | An application started for one file ends when its last window closes |
| `terminal` | 0 | The page is a terminal: every key is the engine's, and scripts can neither hear the document nor send to it |
| `session` | 0 | With `terminal 1`: the window is the Task window's session (!TaskWin). `-session [COMMAND]` opens it; the engine is told `session COMMAND` and given `TASKWIN_PROGRAM` (`TaskWindow$RunImage`) and `TASKWIN_DUMP` (`TaskWindow$Dump`); there is no Connections menu |
| `again` | `open` | The line that reads the document's file again in place of the document, when another program has written it (docs/UNSAVED.md) |
| `urls` | 0 | The application takes Message_URL and keeps one copy |
| `cell`, `cell_net`, `cell_env[]` | 0, 0, none | The engine runs in a cell, with a network, and with this environment |
| `cell_own` | 0 | The engine's program makes its own cell (!Browser's hop): the shell starts it plainly, marks it with `rosapps_own_cell()`, and sends it files as it does to an engine in a cell (8.10) |
| `prints` | 1 | Print is offered |
| `tiles`, `tower`, `scene3d` | 0 | With `tiles` set, the shell draws a tile map, a tower or a scene, as described in [towers, tile maps and scenes](#815-towers-tile-maps-and-scenes) |
| `tunes` | 0 | The shell renders tunes |
| `readout` | 0 | The width in OS units of a toolbar readout, or 0 for none |
| `big_export` | -1 | The export behind the large toolbar button, or -1 to send `big_line` to the engine |
| `window` | `normal` | `normal`, or `plain` for the picture alone in Wimp furniture |
| `palette`, `toolbar`, `props_pane`, `inspector` | 1 | Each bar is shown |

The list fields are `types[]`, `imports[]`, `ole_types[]`, `tools[]`, `actions[]`, `tool_help[]`, `action_help[]`, `toolbar_items[]`, `toolbar_help[]` (each `rs_NAME|TEXT`), `replacing_menus[]`, `replacing_items[]`, `menu_names[]` and `menu_items[]` (of equal length), and `export_names[]`, `export_types[]` and `export_exts[]` (of equal length). Further text fields are `formula_help`, `view_items`, `readout_help`, `big_label`, `big_sprite`, `big_line` and `big_help`. The large toolbar button exists only when `big_label` is set.

### 11.2 ROSLIN's overrides in `tools/rosapp-config.py`

| Table | Content |
|---|---|
| `ROSLIN_FIELDS` | `window normal`; `palette`, `toolbar`, `props_pane`, `inspector` and `scroll_down` true; `side_window` and `formula_entry` false |
| `ROSLIN_LOOKS` | `!Antiquity` has `window plain`, `!Movies` has no scroll bar down its window, `!Publish` has `side_window` and `!Ledger` has `formula_entry` |
| `ROSLIN_TYPES` | `!Trace` also opens &D94, and `!Code` &A69, which must already be among their imports |
| `ROSLIN_IMPORTS` | The types of ROSLIN's own languages that `!Code` also reads |
| `ROSLIN_SECOND_TYPES` | `!Publish`'s `!Boot` sets the run types of &B25 and &BC5 only when no run type is already set for them, and the shell does not claim Message_DataOpen for them |
| `ROSLIN_EDIT_TYPES` | `!Movies` edits &A64 and &A63, which `!Reel` plays: its `!Boot` sets their run types only when none is set, and always their edit types |
| `ROSLIN_BOOT_MORE` | What `!DataExplorer`'s `!Boot` does for the API database |
| `ROSLIN_MENU_ITEMS`, `ROSLIN_MENU_AFTER`, `ROSLIN_MENU_FIRST` | The items that `!Code` adds at the end of its Code, Project, Debug and Git menus, after one of BOX's items, and at the start of a menu |

### 11.3 Files, variables and switches

- Choices are kept in `<ROSLIN_HOME or HOME>/Choices/<Name>/Choices` as lines `rulers N`, `guides N`, `grid N`, `zoom N`, `props N` and `propswidth N` (0 for the font's own). The shell saves them whenever a document's rulers, guides, grid, properties pane or zoom changes, except a plain window's zoom and a zoom the engine asks for. A pane made wider or narrower saves its width alone. It writes them to a `.new` file and renames it. The zoom is clamped to the zoom range on loading.
- Recovery copies are in `<ROSLIN_HOME or HOME>/Choices/<Name>/Recovery` ([section 8.9a](#89a-recovery-copies)). `ROSAPP_KEEP_SECONDS` in the environment is the time between them, for the tests.
- The styles and gradients that the user keeps are in `Choices.ROSAPPS.Styles`, a text file for each kind, a style a line; `Fills` is every application's. The engines read and write them (`libs/fill`, `Book`), not the shell. docs/FILLS-STYLES.md has the Style menu and the fill's rows.
- The `Makefile` names the BOX checkout in `ROSAPPS` and the applications with their engines in `ROSAPPS_APPS`.
- The shell reads these environment variables: `ROSLIN_HOME`, `HOME`, `ROSLIN_GL_ROOT` (default `/roslin/gl`), `ROSLIN_GPU_OFF`, `SYNTH_SF2`, `ROSLIN_RES`, `ROSGD_WPERUN`, `ANTIQ_DATA` and `ROSLIN_WIMPD`. It sets `ROSGD_WPERUN`, `ROSGD_MEDIA`, `ANTIQ_DATA` and `ANTIQ_WRITE` for its engine. `roslin-media` reads `ROSLIN_GL_ROOT`, `ROSLIN_MEDIA_LOG`, `ROSLIN_MEDIA_NODE` and `TMPDIR`.
- The shell reads these system variables: `Wimp$ScrapDir`, `OLEServer$Type_XXX`, `<Server>$Dir`, `Choices$Write`, `BASIC$Dir` and `TaskWindow$RunImage`. The generated `!Boot` sets `<Name>$Dir` and `Alias$@RunType_XXX`.
- Debug switches are files in `/tmp`: `rosapp-prof` (checked once a second; while it exists, processor time by event and by engine line is added to `/tmp/rosapp-prof.txt` each second), `roslin-gl-check[.Name]`, `roslin-gl-soft[.Name]`, `roslin-gl-density[.Name]` (a density to use in place of the panel's) and `roslin-gpu-off`.

## 12. Security

- An engine started without a cell inherits only descriptors 0 (`/dev/null`), 1, 2 (the standard error pipe), 3 and 4. The wimpd socket and every other descriptor are closed in the child. `ROSLIN_START_TOKEN`, which identifies the shell to wimpd, is removed from the engine's environment.
- An engine whose `AppConfig` sets `cell 1` runs in a cell. It sees its application directory at `/app` and the system's font set read-only at `/res/Fonts`, has no Home folder, has a fixed environment and a 256 MB `/tmp`, and has a network only with `cell_net 1`. Files reach it only as the folder of a file the user opened, granted read-only at `/granted/N`, or as descriptors that the shell opened. The shell takes only a browser's lines from it ([8.10](#810-files-for-a-celled-engine)).
- Files the shell creates for a celled engine are opened with `O_NOFOLLOW`, with mode 0600 under Downloads and 0644 elsewhere, and are never executable.
- GPU presenters run chrooted in the Mesa root. They inherit the shell's descriptors 0 to 2, the socket as 3 and the buffer as 4, and descriptor 5, which holds the program, closes on exec. Every descriptor from 6 to 1023 is closed.
- `roslin-media` confines the media helper, which reads untrusted film data, to a cell without a network whose only graphics device is the render node, with descriptors 0 and 2 alone. It makes a private device node rather than change `/dev`.
- The automation directory must belong to the user, be a directory and not a link, and give no access to group or others. The socket has mode 0600, and each peer's user id is checked against the shell's effective user id with `SO_PEERCRED` or `getpeereid()`.
- Debug switch files count only if they are regular files owned by the user, and their outputs are opened with `O_NOFOLLOW` and mode 0600.
- Lines from an engine are not trusted. Print `px` lines are checked against the buffer with arithmetic that cannot overflow. The page count is capped at 5000. A partial line that grows past 1 MB is dropped. At most 8 received descriptors are queued, and the rest are closed.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Sessions per process | 8 |
| Slots per slotted session | 16, of 16 MB each |
| Buffer | 96 MB, 256 MB slotted, 160 MB for a scene or a tower |
| Recovery copies | 2 s after the last change or 10 s after the first, then one a minute at most |
| Largest page in the shell | 90 MB |
| Close | `quit`, then up to 0.5 s before SIGKILL |
| Reaping in `rosapps_ended_well()` | Up to 10 s |
| Standard error kept | 8 lines of 300 characters |
| Write to an engine | 5 s without progress |
| Partial line | 1 MB, for engines and automation clients |
| Descriptors | 8 queued from an engine, 4 sent with a line, 4 GPU buffers |
| Null events | Every 50 ms; 16 ms while a key is held for an engine that asked for the keys held |
| Lines drained per document per event | 256 |
| OLE | Re-offer every 2 s, give up after 3 minutes, write back 0.8 s after the user's last action in the window, or after `modified 1` |
| Single-instance hand-over | 3.5 s |
| Ruler marks | At most about 12 updates a second |
| Tile water | At most 5 redraws a second, and at most a sixth of the time |
| GPU check | 3 s for tiles, 20 tries for towers and scenes |
| Automation | 8 clients, a backlog of 4, a socket path under 100 characters |
| `roslin-media` | Kill 1 s after hang-up, poll every 100 ms |
| Cell `/tmp` | 256 MB for engines, 64 MB for the media helper |
| Printed pages | 5000 |
| Tool options shown | 6 |
| Zoom | 5% to 400%, or 800% for viewports that are not a tile map, tower or scene |
| `WimpSlot` in the generated `!Run` | 4000K minimum |

## 14. Verification

The suites are named in `tests/suites.tab` (K14-R24) and run as described in [build and test](K20-build-test.md).

| Test | Suites | Requirements covered |
|---|---|---|
| `tests/enginetest.cpp`: opens, binds, polls and closes the real `rosapps-stub` and `rosapps-scribe` engines, and a Declaritive surface bound by its specification and by `decl_set()`. The screen's pixels must equal the engine's buffer, typing must modify the document, and no engine process may remain. | `enginetest` | K14-R01, R02, R04, R12, R13, R14 |
| `tests/rosappstest.cpp`, with a part for the shell (`Shell`) and one for each application by name: the shell honours every `AppConfig` setting and each application shows its icon, window and menus. Message_Quit leaves no engine. | `rosapps-apps1`, `rosapps-apps2`, `rosapps-apps3` | K14-R02, R12, R15 |
| `tests/scribetest.cpp`: `!Scribe` opened from the filer, typing, scrolling, saving by drag, the discard question, DataLoadAck, export as text, the clipboard, the PreQuit objection and Quit. | `scribetest` | K14-R17, R19 |
| `rosappstest` part `probe` with `tests/probeengine.cpp`, a fake engine that sends help, questions, debug, task, job, held-save, full-screen, sound, audio and viewport lines. | `rosapps-probe` | K14-R07, R13 |
| `rosappstest` part `ole`: `!Present` inserts a painting, which starts `!Canvas` by OLE. The edit is written back, and CloseSession closes `!Canvas`'s window. | `rosapps-ole` | K14-R02 |
| `rosappstest` part `oleforeign`: a Draw file and a sprite on `!Publish`, edited in `!Draw` and `!Paint`. Parts `oleovation` and `oleimpression`: other programs as the client, run with the private corpora. | `rosapps-oleforeign`, `ports-ole-ovation`, `ports-ole-impression` | K14-R02 |
| `rosappstest` parts `scenery`, `metropole`, `metropolegl` and `moviesgl`: the scene presenter, the tile map at each view, the tile shaders against the processor's twin, and film frames from `Film-gl`. | `rosapps-scenery`, `rosapps-metropole`, `rosapps-metropole-gl`, `rosapps-movies-gl` | K14-R21 |
| `rosappstest` part `bars`: each bar turned off by `AppConfig`. | `rosapps-bars` | K14-R15 |
| `rosappstest` parts `pubui`, `olefit`, `oleparts`, `pubstory` and `roslinsamples`: `!Publish` by the keys and the pointer, its pictures' frames, OLE from its frames, its linked frames and text window (a text in three frames edited as one column beside the pages, saved and read back: PUBLISH-STORY.md) and the sample documents opened and printed. | `rosapps-pubui`, `rosapps-olefit`, `rosapps-oleparts`, `rosapps-pubstory`, `roslin-samples` | K14-R02, R13 |
| `rosappstest` parts `graphtask`, `gamepane`, `basic` and `netsurf`: the applications with hand-written `AppConfig` files, including a celled engine with a network. | `rosapps-graphtask`, `rosapps-gamepane`, `rosapps-basic`, `rosapps-netsurf` | K14-R10, R11 |
| `rosappstest` part `codebeef`: `!Code` with Beef's tabs, one changed and one not, the window's title following the tab shown. | `rosapps-codebeef` | K14-R27 |
| `rosappstest` parts `keepa` to `keepd` and `keepmore` (`tests/rosappstest_keep.inc`): each application killed, then its engine, and the work opened again and saved. | `rosapps-keepa` to `rosapps-keepd`, `rosapps-keepmore` | K14-R05, R28 |

K14-R03, R06, R08, R09, R16, R18, R20, R22, R23 and R25 are met by construction in the code paths described in [behaviour](#8-behaviour), [errors and failure](#10-errors-and-failure) and [security](#12-security). No suite tests them directly. K14-R24 is met by `tests/suites.tab` itself.

## 15. Known limitations

- libriscos does none of BOX's broker presenter work. `rosapps_tiles()`, `rosapps_tower()` and `rosapps_scene3d()` return 0, and the shell draws these pictures itself.
- Of BOX's scripting calls, only Last is in libriscos. Enumerate, Command, Tap and Record are provided by each shell's automation socket and by Tcl's SWIs.
- A slotted session cannot have a GPU layer.
- Declaritive's surface does not release a held button when the pointer is held over another window.
- The `>` prefix in properties rows, which places the caret in a field, is ignored.
- The indirect form of Message_URL is not supported.
- An engine's `debug` line is answered `debugreply !ROSLIN has no box debugger`.
- GPU presenters run only on Linux with a Mesa root and a render node. Elsewhere the processor draws.
- A redraw that damage did not cause can briefly read pixels that the engine is still writing.
- `!Antiquity`'s drawn scene needs 0 A.D.'s data, so the suites test it only where that is staged. How the data is offered and fetched is tested with made-up data (`rosapps-antiqdata`).
- Only exports can run as long jobs. A document's own save cannot.

## 16. Related documents

- [The high-level design](../01-high-level-design.md) and [the glossary](../glossary.md)
- [wimpd](K01-wimpd.md), [the Wimp protocol](K02-wimp-protocol.md) and [the Wimp client](K03-libriscos-wimp.md)
- [The OS layer](K04-libriscos-os.md)
- [The look](K10-gfx-look.md) and [the presenter and the displays](K11-presenter-display.md)
- [Declaritive](K13-declaritive.md)
- [BBC BASIC](K15-bbc-basic.md), whose `!BASIC` runs on this shell
- [Sound](K16-sound.md) and [printing](K19-printing.md)
- [Build, packaging and test](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md)
- [TaskWindow and Throwback](../minor/M05-taskwindow-throwback.md)
- [The game pane](../minor/M07-gamepane.md)
- [Language runtimes](../minor/M08-languages.md), for Tcl's `rosapps` package
- [Development tools](../minor/M09-dev-tools.md), for `!Code`
- [Web and documents](../minor/M11-web-documents.md), for `!NetSurf`, `!Browser` and `Film-gl`
- [Games and scene presenters](../minor/M15-games-scenes.md), for the tower, tile and scene twins and their GPU presenters
- [Shared libraries](../minor/M16-shared-libraries.md), for cells

# M11 Web and documents: NetSurf, the Browser and PDF

This component is ROSLIN's three viewers for web pages and documents. `!NetSurf` is a web browser built on the core of NetSurf 3.11, with a small front end of ROSLIN's own. `!Browser` is a second web browser that uses WPE WebKit 2.54 purely as an engine. WPE WebKit is the edition of the WebKit browser engine that draws through a platform library supplied by its host instead of through a window system. `!PDF` shows PDF documents. Its window is ROSLIN's own, and its pages are drawn by hayro, a PDF renderer in Rust that [BOX](../glossary.md#b) carries. Each application wraps an outside engine and gives it a RISC OS desktop window.

## 1. Purpose

This document specifies the three applications, the processes they run, the lines they exchange with their shell, and the way each is built. It covers these sources:

| Source | What it holds |
|---|---|
| `apps/netsurf/frontend/main.c` | The NetSurf [engine](../glossary.md#e): the engine protocol, NetSurf's operation tables, the scheduler, the main loop, downloads, image saving, the context menu and start-up |
| `apps/netsurf/frontend/plot.c` | The plotters that draw NetSurf's pages into the page memory |
| `apps/netsurf/frontend/font.c` | Text measurement and painting with stb_truetype, and the glyph cache |
| `apps/netsurf/frontend/print.c` | Pagination of a page into the shell's drawing lines |
| `apps/netsurf/frontend/roslin.h` | The front end's shared types: the drawing target, bitmaps, the font and print entry points |
| `apps/netsurf/frontend/Makefile`, `Makefile.defaults`, `Makefile.tools` | NetSurf's build rules for the `roslin` front end and its feature switches |
| `apps/netsurf/stb_truetype.h` | The TrueType rasteriser, vendored |
| `apps/netsurf/AppConfig`, `Boot,feb`, `Run,feb`, `Types,ff9`, `mkicons.py` | `!NetSurf`'s shell configuration, its Obey files, its file-type icons and its toolbar icons |
| `apps/browser/hop.c` | `!Browser`'s launcher, installed as its `Engine-<cpu>` |
| `apps/browser/engine/wpe-engine.c` | `!Browser`'s engine: a WPE platform of ROSLIN's own over WebKit |
| `apps/browser/engine/roslinsink.c` | The GStreamer audio sink that plays web media through soundd, and the tracer that mends what a page is told of media that cannot play ([5.6](#56-roslinsink)) |
| `apps/browser/v4l2codecs` | GStreamer's V4L2 video decoders, with mends, for the Arm engine |
| `apps/browser/patches` | Two mends for Mesa, which the GL root does not have |
| `apps/browser/AppConfig`, `Boot,feb`, `Run,feb` | `!Browser`'s shell configuration and Obey files |
| `apps/pdf/pdf.mk` | The rules that build `!PDF`, and `roslin-ipp` with its renderer library |
| `apps/pdf/pdf.cpp`, `view.hpp`, `Layout,a8b` | `!PDF`'s front end, its arithmetic and its declared windows |
| `src/pdfview` | `!PDF`'s engine, a Rust program over hayro |
| `tools/pdf-parts.py` | The pictures of `!PDF`'s toolbar |
| `tools/build-netsurf.sh` | The build of NetSurf, its libraries and its dependencies |
| `tools/build-wpe-engine.sh` | The build of the WebKit engine, the audio sink and the launcher |
| `tools/rospdf-stage.py` | The staging of BOX's Rust PDF core as a Linux crate |

The component meets two requirements of the high-level design. Each engine owns its document and draws its page, while the shell owns the windows (HLD-R17). The NetSurf engine reads untrusted pages, and runs in a [cell](../glossary.md#c) because its application asks for one (HLD-R23). The [cells section of the high-level design](../01-high-level-design.md#103-cells) gives the model.

## 2. Context

`!NetSurf` and `!Browser` are ROSAPPS applications. Their `!RunImage` is the [ROSAPPS shell](../glossary.md#s) (`apps/rosapp`), which owns the window, the scroll bars, the toolbar, the address field, the status line, the menus, the save boxes and print jobs. The shell starts one engine process for each document window and talks to it by the [engine link protocol](../key/K14-rosapps.md#52-the-engine-link-protocol): text lines on descriptor 3 and the page's pixels in shared memory on descriptor 4.

An application is an [application directory](../glossary.md#a), whose name starts with `!`. `!PDF` has a front end of its own, declared with [Declaritive](../key/K13-declaritive.md), and talks to its engines by the same engine link.

```mermaid
flowchart TD
    Shell["ROSAPPS shell, !RunImage"]
    NS["NetSurf engine, Engine-cpu"]
    Cell["cell: /app, own /tmp, network"]
    Hop["hop, Engine-cpu of !Browser"]
    WPE["wpe-engine in the Mesa root"]
    WK["WebKit web and network processes"]
    Sink["roslinsink"]
    Soundd["soundd"]
    Wimpd["wimpd"]
    Pres["presenter"]
    PDF["!PDF front end"]
    PEng["!PDF engine, one a document"]
    Shell -- "lines on fd 3, page on fd 4" --> NS
    NS --- Cell
    Shell -- "lines on fd 3, page on fd 4" --> Hop
    Hop -- "chroot and fexecve" --> WPE
    WPE --> WK
    WK --> Sink
    Sink -- "ASND ring" --> Soundd
    WPE -- "DMA-BUF frames" --> Wimpd
    Wimpd --> Pres
    Shell --> Wimpd
    PDF --> Wimpd
    PDF -- "lines on fd 3, page on fd 4" --> PEng
    PEng --- Cell
```

The parts around the component are:

- **The shell** ([ROSAPPS](../key/K14-rosapps.md)). It starts the engines, binds the page, draws the window and turns the engine's lines into windows, menus, save boxes and print jobs.
- **wimpd** ([wimpd](../key/K01-wimpd.md)). It accepts a [GPU layer](../glossary.md#g) for `!Browser`'s window and makes the layer's shared block and wake pipe.
- **The presenter** ([the presenter and the displays](../key/K11-presenter-display.md)). It shows GPU layer frames and reports each frame it has shown.
- **The Mesa root** ([glossary](../glossary.md#m)). This is the Debian glibc root at `/roslin/gl` that holds WebKit, GStreamer and Mesa. On a QEMU box the same root is a disc labelled `boxwpe`, mounted at `/wpe`.
- **soundd** ([sound](../key/K16-sound.md)). It plays the web pages' sound from an [ASND ring](../glossary.md#a).
- **BOX**. It supplies NetSurf's source tree, the dependency tarballs, the ROSPDF port and its vendored Rust crates. They are read at build time only.

## 3. Behaviour

### 3.1 Starting the NetSurf engine

The shell starts the engine as described in [starting an engine](../key/K14-rosapps.md#81-starting-an-engine). Because `!NetSurf`'s `AppConfig` says `cell 1` and `cell_net 1`, the shell starts it in a cell (see [3.12](#312-netsurf-in-a-cell)). The engine then does the following.

1. It ignores `SIGPIPE`, finds the size of descriptor 4 with `fstat()`, and maps it shared as the page memory.
2. It finds its resources. The directory is `<exe dir>/Resources`, else `<exe dir>/../Resources`. The variable `NETSURF_RESOURCES` overrides both. In a cell, `AppConfig`'s `cell_env` sets it to `/app/Resources`.
3. It takes `Resources/welcome.html` as the home page, or `about:blank` if that file is missing.
4. It registers its operation tables with `netsurf_register()`: the miscellaneous, window, fetch, bitmap, layout, clipboard, download and search tables. Bitmaps are R8G8B8A8 and not premultiplied.
5. It sets NetSurf's option defaults in `set_defaults()`. The choices directory is `<ROSLIN_HOME or HOME or /tmp>/Choices/NetSurf`. The cookie file and cookie jar are its `Cookies` file, and the URL database is its `URLs` file. JavaScript is on. The certificate bundle is `Resources/ca-bundle.txt`.
6. It reads `Resources/Choices` and the command-line options, loads `Resources/Messages`, and loads the fonts with `ro_font_init()` from the system's font set, `Fonts` in `ROSLIN_RES`, or `/res/Fonts` when that is not set, as in a cell.
7. It calls `netsurf_init()`, loads the URL database and the cookies, and says `hello NetSurf 3.11 (NetSurf's core on ROSLIN; JavaScript by Duktape)`.

If `netsurf_register()` or `netsurf_init()` fails, the engine writes a message to standard error and exits with status 1. If `nsoption_init()` fails, the engine exits with status 1 and writes no message.

`!Postbag` shows its messages with the same engine. With `NETSURF_MAIL` set, JavaScript is off, no download is made, no cookie or address is kept, and a link that is clicked is given to the application and not followed.

### 3.2 The NetSurf main loop

The engine has one thread. Its loop runs until it reads `quit`.

1. It runs the scheduler's due callbacks. The scheduler is a singly linked list of timed callbacks, and `sched_run()` returns the milliseconds to the next one.
2. It calls `draw()` (see [3.3](#33-drawing-and-pacing-in-netsurf)).
3. It builds descriptor sets from `fetch_fdset()` and descriptor 3, and calls `select()` with a timeout that ends at the next callback or earlier.
4. When descriptor 3 is readable, it calls `recvmsg()` with room for up to 4 descriptors. Received descriptors are queued in a table of 16. Descriptors beyond that are closed.
5. It splits the input on newlines and hands each line to `line()`. The input buffer is 64 KB. A line longer than that is dropped.

A `recvmsg()` result of 0 or less ends the loop. A `select()` error other than `EINTR` also ends it. On exit the engine removes every `.part` file, saves the cookies and the URL database, destroys the window and calls `netsurf_exit()`.

### 3.3 Drawing and pacing in NetSurf

The [page](../glossary.md#p) is the view's pixels in the page memory, bound by the shell's `page W H K OFF` line. W and H are the view's size in pixels, OFF is its byte offset in the page memory, and K is the zoom in hundredths of a pixel per millimetre. A K of 354 is 100%.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Dirty : invalidate or scroll
    Dirty --> Waiting : draw, say damage
    Waiting --> Idle : shown or page
    Waiting --> Waiting : more invalidation
```

1. NetSurf's `invalidate` and `set_scroll` operations mark a dirty box in view coordinates. The box is the union of the rectangles, clipped to the view.
2. `draw()` runs only when the view is dirty, the engine is not waiting, the window exists, the page is bound and fits in the buffer, and `browser_window_redraw_ready()` is true.
3. `draw()` points the drawing target at the page, fills the dirty box with white, and calls `browser_window_redraw()` at the view's offset with the dirty box as the clip.
4. The engine says `damage X0 Y0 X1 Y1` and sets its waiting flag.
5. The shell's `shown`, or a new `page` line, clears the flag.

When K changes, the engine calls `browser_window_set_scale()` with K/354. A change of size or scale schedules a reformat. Every `page` line marks the whole view dirty. A `view X Y` line that moves the view also marks the whole view dirty.

The plotters in `plot.c` draw rectangles, lines, filled polygons, paths, discs, arcs, bitmaps and text. They are described in [text in NetSurf](#323-text-in-netsurf).

### 3.4 Navigation in NetSurf

`go()` turns the text of the address field, or of an `open` line, into an address.

1. A text that begins with `/` becomes a `file:` address.
2. A text with no `:` gets `http://` in front. So does a `host:port` text, whose first `:` comes after its first dot and which has no `://`.
3. If `nsurl_create()` fails, the engine says `note X is not an address NetSurf knows.`
4. With no window yet, the engine calls `browser_window_create()`. Otherwise it calls `browser_window_navigate()`. Both add the address to the history.
5. The first time, the engine says `title NetSurf`, `extent 1000 700` and `doc 1 28248 19774 28248 19774`. The `doc` line asks the shell to open a window of 1000 x 700 pixels. It is sent once.
6. The engine then says which of the Back, Forward, Stop and Reload buttons are shaded.

The History menu holds the 12 most recent pages, newest first. Each title is cut to 71 characters, with `,` and `|` made spaces. The engine sends it as `setmenu 4 ...` each time a title is set, and leaves out `about:` pages. `menu 4 N` goes to entry N.

### 3.5 Input in NetSurf

Keys arrive as `key K M`, where K is the Wimp's key code. A code with bit `0x200000` set is a Unicode character.

| Wimp code | Meaning to NetSurf |
|---|---|
| 32 to 126 | The character itself |
| 8 and 127 | Delete left |
| `0x18B` | Delete right |
| 9 | Tab |
| 13 | Return |
| `0x18C` to `0x18F` | The cursor keys |
| `0x19E`, `0x19F` | Page down, page up |
| `0x1E` | Start of text |

Escape clears the search and stops the fetch. Ctrl-A, Ctrl-C, Ctrl-X, Ctrl-V and Ctrl-F go to the editing and find operations. Ctrl-N says `openwindow` with the home page. A key that NetSurf does not use scrolls the view: 40 pixels for each arrow key, the view's height less 40 pixels for Space, Page Down and Page Up, and to the top for Home. A code 8 or 127 that NetSurf does not use goes back in the history.

Pointer lines are `press`, `release`, `drag` and `dclick X Y M`, in view pixels. M is a sum of flags: 1 is Shift, 2 is Ctrl and 8 is ADJUST.

1. A press sends NetSurf `PRESS_1`, or `PRESS_2` for ADJUST. It adds `DOUBLE_CLICK` or `TRIPLE_CLICK` when it falls within 8 pixels and 500 ms of the last press.
2. A drag starts after 5 pixels of movement. The engine sends `DRAG_1` or `DRAG_2` at the press point, then tracks with `HOLDING` and `DRAG_ON`.
3. A release with no drag is `CLICK_1` or `CLICK_2`. A release after a drag ends the track.
4. `pointer -1 -1` sends `BROWSER_MOUSE_LEAVE`.

After a double or triple click with SELECT, `select_by_look()` finds a word or a line by looking at the view's pixels. It takes the background to be the commonest colour in the row, sampled every 7 pixels. Ink is a colour that differs from the background by more than 120. The text height is found within 120 pixels. The gap that ends a word is a quarter of the text height, at least 4 pixels. The gap that ends a line is twice the text height, at least 40 pixels. The engine then selects the span by a simulated press, drag, hold and release.

### 3.6 New windows in NetSurf

The engine shows one window. When a page asks for another (`target=_blank` or `window.open`), NetSurf creates a second window, and the engine turns it into a request to the shell.

1. On the second window's first address, the engine applies `page_may_open()`. A page may open `http:`, `https:` and `about:blank` addresses. A page that is itself a `file:` page may also open `file:` addresses.
2. If the address is allowed, the engine says `openwindow URL`. Otherwise it says `readout The page may not open URL in a new window`.
3. The engine schedules the second window's destruction at 0 ms.
4. The shell makes a new document with an engine of its own and sends it `open URL`, as described in [a new document](../key/K14-rosapps.md#88-a-new-document).

### 3.7 Downloads in NetSurf

The engine holds a download in a file, never in memory.

```mermaid
stateDiagram-v2
    [*] --> Created : dl_create, savefor
    Created --> Placed : savedto or savedfd
    Created --> Fetched : all data written
    Placed --> Finished : all data written
    Fetched --> Finished : savedto or savedfd
    Created --> Failed : no answer in 5 min
    Fetched --> Failed : no answer in 5 min
    Created --> Failed : write or fetch fails
    Placed --> Failed : write or fetch fails
    Finished --> [*] : jobdone, reap
    Failed --> [*] : jobfail, reap
```

1. `dl_create()` takes the leaf name, or `download` when there is none, and replaces each `|`, `/` and control character in it with `_`. It makes `<ROSLIN_HOME or /tmp>/Downloads` with mode 0755, opens `.part-<pid>-<id>` there, and schedules `dl_unanswered()` at 300000 ms. If the `.part` file cannot be opened, the engine says `error The download cannot be held in DIR.` and refuses the download.
2. It says `savefor dl<id>|<type>|<leaf>`, which asks the shell for a save box, and `jobat <job> 0 Fetching <leaf>`, which opens a job box. The file type comes from the MIME type (see [5.5](#55-file-types-of-downloads)).
3. Each block of data is written to the `.part` file, and the engine says `jobat <job> <pct> <n> bytes of <leaf>`. The percentage is 50 when the total length is not known.
4. When the shell answers `savedto dl<id> PATH`, the engine renames the `.part` file to PATH. If the rename fails, as it does across discs, or if the shell handed a descriptor with `savedfd`, the engine copies the data in blocks of 64 KB and goes on writing to the copy.
5. When the download is fetched before it is placed, the engine says `readout LEAF fetched (N bytes): where is it to be saved?`.
6. When the download is both fetched and placed, `dl_finish()` closes the file and says `jobdone <job>` and `readout Saved PATH (N bytes)`. If the file cannot be closed, it says `jobfail <job> PATH could not be written.` instead. For 3 s afterwards the engine holds back NetSurf's own "Done" status messages, so that the download's message stays on the status line.
7. A download with no answer after 5 minutes ends with `jobfail <job> <leaf> was not downloaded: it was given no place.`

A write failure says `jobfail` and returns `NSERROR_SAVE_FAILED`, so that NetSurf's core stops the fetch. A fetch error from NetSurf says `jobfail <job>` with NetSurf's message. The download record and NetSurf's download context are always destroyed by `dl_reap()`, run from the scheduler, and never inside one of NetSurf's callbacks.

### 3.8 The context menu and saving images in NetSurf

1. `menuat X Y` asks NetSurf for the features at that point of the page.
2. With neither a link nor a picture there, the engine says `menustate`, and the shell shows its own menu.
3. Otherwise it says `popup ctx -1 -1|Open in new window,Copy link,Save link...,-Save image...,Save image as sprite...`. Items that do not apply start with `~`, which shades them.
4. `popupchose ctx N` acts on item N, as in this table.

| N | Action |
|---|---|
| 0 | `openwindow` with the link, if `page_may_open()` allows it |
| 1 | The link becomes the clipboard's text, and the engine says `claim` |
| 2 | The link is fetched as a download |
| 3 | The picture is saved as PNG (type &B60) |
| 4 | The picture is saved as a sprite file (type &FF9) |

`save_image()` copies the picture's RGBA pixels. It takes the leaf from the last segment of the picture's address, before any `?` or `#`, and removes its extension. The default leaf is `image`. It adds `.png` for a PNG, replaces `|`, `/` and control characters with `_`, and says `savefor img<n>|B60|leaf` or `savefor img<n>|FF9|leaf`. On `savedto img<n> PATH` the engine writes the file and says `readout Saved PATH (W x H)`. A PNG is written by libpng's `png_image_write_to_stdio()`. A sprite file has an area header of 1, 16 and 16 plus the sprite's size. It holds one sprite header of 11 words with mode word `&301680B5`, which is 32 bpp at 90 dpi. The sprite's name is the saved file's leaf in lower case, up to its first `,` or `.` and at most 12 characters. The pixel words are R, G, B and 0, and there is no mask.

A form's select list is shown the same way, as `popup select -1 -1|...` with up to 40 options.

### 3.9 The clipboard, find and saving in NetSurf

- **Copying.** NetSurf's clipboard operation stores the copied text, and the engine says `claim`. On `clipget` the engine sends the text as `clip` lines of about 600 bytes, never splitting a UTF-8 character, then `clipend`. A backslash, a newline and a tab are sent as two-character escapes: `\\`, `\n` and `\t`. Other control characters are left out.
- **Pasting.** A paste says `wantpaste`. The shell answers with `pastechunk` lines, with the same escapes, and then `pasteend`. The engine feeds the text to NetSurf as a paste key. A plain `paste` line pastes NetSurf's own clip.
- **Find.** The engine says `ask find|Find|Find in this page:|<last text>`. The answer `answer find TEXT` searches forwards and shows every match. The engine says `readout Found "T"` or `readout Not found: "T"`.
- **Saving.** `save PATH` writes the page's source data. `export txt PATH` writes the page as text. In a cell, `savefd` and `exportfd` write to the descriptor handed with the line, and the text export passes through a temporary file made by `mkstemp()` in `/tmp`. Success says `saved PATH`, or `saved LEAF` for the descriptor forms. With no page, the engine says `error There is no page to save.`

### 3.10 Printing in NetSurf

The shell prints through the [drawing lines](../key/K14-rosapps.md#811-printing) that [printing](../key/K19-printing.md) defines. NetSurf gives each printed page as vector drawing lines.

```mermaid
sequenceDiagram
    participant S as Shell
    participant E as NetSurf engine
    S->>E: printstart W H
    E->>E: reformat to W/2 pixels, paginate
    E->>S: printpages N
    loop each page
        S->>E: printpage K
        E->>S: pr, pl, pt, pc, px, ps lines
        E->>S: pagedone
    end
    S->>E: printend
```

1. `printstart W H` gives the paper's printable size in [OS units](../glossary.md#o). Pictures are placed in the page memory after the view's pixels, rounded up to 16 bytes, up to the end of the buffer.
2. `ro_print_start()` needs a page, and W and H of at least 100 OS units. It lays the content out at W/2 pixels wide and draws up to 500 pages of H/2 pixels each. It advances by the page height less any top that NetSurf cropped.
3. Each page is kept as text lines in OS units. The x coordinate is doubled. The y coordinate is the page's height in OS units less twice the pixel y, so that it counts from the bottom.
4. Trailing pages with no text and no picture are dropped, down to one page. The engine says `printpages N`, or `error There is no page to print.`, and schedules a reformat of the window.
5. `printpage N` sends that page's lines and then `pagedone`. `printend` frees the pages.

| Line | Meaning |
|---|---|
| `pr x0 y0 x1 y1 colour` | A filled rectangle |
| `pl x0 y0 x1 y1 colour` | A line. A rectangle's outline is four lines |
| `pt x0 y0 x1 y1 x2 y2 colour` | A filled triangle. Polygons and paths are sent as fans of triangles, with Bézier curves at 8 steps and at most 254 points |
| `pc x y r colour fill` | A circle, filled when `fill` is 1. An arc is sent as a whole unfilled circle |
| `px x y w h offset` | A picture of w x h premultiplied ARGB words at `offset` in the page memory, with (x, y) its bottom left. It is at most 4000 x 4000, scaled by nearest neighbour, and left out when there is no room |
| `ps family style size16 colour x y text` | Text at its baseline. The family is `sans`, `serif` or `mono`. Style is a sum of 1 for bold (weight 600 or more) and 2 for italic or oblique. `size16` is NetSurf's font size in sixteenths of a point, at least 16 |

Each colour is six hexadecimal digits in NetSurf's order, blue, green and red (`bbggrr`).

### 3.11 Page state lines

Both web engines keep the shell's window up to date with these lines.

| Line | Meaning |
|---|---|
| `title T` | The window's title |
| `extent W H` | The page's size in pixels. NetSurf sends at least 16 x 16 |
| `cell Address\|URL` | The address field's text |
| `readout TEXT` | The status line |
| `scrollto X Y` | The view's top left within the page |
| `shaded ns_back=0\|1 ...` | Which toolbar buttons are shaded |
| `caret X Y H` | The caret in page pixels. `caret 0 0 0` removes it. NetSurf only |
| `pointershape SPRITE AX AY` | The pointer: `ptr_hand 6 0` over a link, `ptr_write 4 4` over text, `ptr_default 0 0` elsewhere |
| `setmenu 4 ITEMS` | The History menu |

Each line is at most about 4200 bytes. A carriage return or line feed inside it is sent as a space.

### 3.12 NetSurf in a cell

The shell starts the engine with `rosapps_open_cell()`. The cell is set up as follows.

- The application directory is bound at `/app`, the system's fonts are bound read-only at `/res/Fonts`, and the network binds and name servers are added (see [netd and networking](../key/K17-netd.md)).
- The environment is `cell_env` plus `PATH=/bin`, `HOME=/tmp`, `TMPDIR=/tmp` and `ROSLIN_HOME=/tmp`.
- The cell has the network and cell grants, and a `/tmp` of 256 MB.

Files cross into the cell in two ways.

1. To open a file, the shell first asks `rosapps_grant()` to attach the file's folder read-only, and sends `open <granted path>/<leaf>`. The engine can then read that folder and every folder in it, until its window closes.
2. If the folder may not be shown (Home's top, for one) or the grant fails, the shell sends `openfd LEAF` with a descriptor. The engine copies the file to `/tmp/Opened/<n>/<leaf>` and opens that copy.

Saves and exports are files the shell creates, with `O_NOFOLLOW`, mode 0600 in Downloads and 0644 elsewhere. The shell hands them over with `savefd`, `exportfd` or `savedfd`. If the shell cannot create the file for `savedfd`, it sends a plain `savedto ID PATH`, so the engine fails and frees the download at once. Inside the cell, the cookies, the history and the `.part` files of downloads live in the cell's own `/tmp`, and are forgotten when the engine quits. The shell's side of this is described in [files for a celled engine](../key/K14-rosapps.md#810-files-for-a-celled-engine).

### 3.13 Starting the Browser engine

`!Browser`'s `Engine-<cpu>` is the hop (`apps/browser/hop.c`), a static musl launcher. It starts the real engine, `wpe-engine`, in a cell whose root is the Mesa root (`libriscos/cell.c`, `docs/PRIVILEGE.md` 7.3), and stays outside the cell as the sink's way to soundd. Its AppConfig says `cell_own 1`, so the shell treats the engine as one in a cell: files go to it as descriptors, and a page's folder is granted to the cell, which the shell finds as the hop's one child (`rosapps_own_cell`).

```mermaid
flowchart TD
    M{"wimpd's host channel answers?"}
    H["relay to the Mac's WebKit"]
    A["find own directory by /proc/self/exe"]
    B{"WebKit root found?"}
    C["mount boxwpe disc at /wpe"]
    D["set environment, open log files, the sound socket"]
    E["private mount namespace: /run hidden, /etc and /var shadowed"]
    F["make the cell"]
    G["answer the sink until the cell ends"]
    N["nothing: answer as an empty engine"]
    M -- "yes" --> H
    M -- "no" --> A
    A --> B
    B -- "ROSLIN_GL_ROOT or /roslin/gl" --> D
    B -- "neither" --> C
    C --> D
    C -- "no disc" --> N
    D --> E --> F --> G
    E -- "refused" --> N
    F -- "refused" --> N
```

In ROSLIN's QEMU on a Mac, the Mac's own WebKit is the engine, and none of the steps below is taken. The hop first connects to wimpd's `hostweb.sock`, unless `ROSLIN_HOSTWEB` is `off`. When there is such a socket, the hop says `hello Browser (the Mac's WebKit, through our QEMU)`, asks for a page, says `hostpage N` to the shell, and passes lines both ways until the end: addresses, Back, Forward, Reload, Stop, zoom, find and the scroll bars. The pointer and the keys over the page go to the Mac's view by themselves. It cannot open ROSLIN's files, and says so in the status line. It answers no line for printing, saving, the page's menu or Debug.

1. The hop finds its directory through `/proc/self/exe`. The engine is `<dir>/WPE/wpe-engine` and the sink is `<dir>/WPE/libgstroslinsink.so`; `<dir>/WPE` is the cell's `/app`.
2. It chooses the root: `ROSLIN_GL_ROOT` if set, else `/roslin/gl` if it holds `usr/lib/<arch>-linux-gnu/libWPEWebKit-2.0.so.1`, else `/wpe` after `boxwpe_up()`.
3. `boxwpe_up()` does nothing if `/wpe` is mounted. Otherwise it scans `/sys/class/block` for a device that is not on USB and whose ext4 superblock (magic `0xEF53`) has the label `boxwpe`. It mounts that read-only with `noatime`, `nosuid` and `nodev`. It binds `/dev`, mounts `proc` and `sys`, and puts tmpfs file systems at `dev/shm` (mode 1777), `dev/dri` (mode 0755, empty), `tmp`, `var/tmp`, `run` and `root` (mode 0700).
4. If there is no WebKit in the root, or no executable engine, the hop runs `nothing()`. It says `hello Browser (WPE WebKit is not here)`, then `title`, `extent` and `doc`, and `note The browser's engine could not be started: WHY.` It reads from descriptor 3 until it sees `quit` or the end of the input, and exits with status 0.
5. It makes the engine's whole environment: `PATH`, `HOME=/tmp/roslin-browser` with `XDG_DATA_HOME`, `XDG_CACHE_HOME` and `XDG_RUNTIME_DIR` under it, `TMPDIR=/tmp`, `ROSLIN_WPE_STAT` and `ROSLIN_GST_DIR=/app`, then any `ROSLIN_WPE_` variable of its own (but the log, error, playback, cookie, statistics and zone ones), `LANG`, `LC_ALL` and `GST_DEBUG`. `TZ` is the name of the time zone chosen in `!Network`, such as `Asia/Tokyo`, with the zone's rule in `ROSLIN_WPE_ZONE`. With no zone chosen, `TZ` is as the hop was given it. Nothing else of its environment reaches the cell. When `ROSLIN_WPE_TAG` is set (under 24 characters, no `/`), the directory is `/tmp/roslin-browser-TAG`. These are paths in the cell's own `/tmp`.
6. It opens the log file, in the machine's `/tmp`, if `/tmp/roslin-browser-log` exists, or for a tagged engine `/tmp/roslin-browser-TAG-log`, and hands it to the cell as descriptor 5 (`ROSLIN_WPE_LOG_FD=5`). It always opens the error file and hands it as descriptor 6 (`ROSLIN_WPE_ERR_FD=6`), truncated when it has passed 256 KB. If `/tmp/roslin-browser-playback` exists, it opens the playback record and hands it as descriptor 7 (`ROSLIN_WPE_PLAY_FD=7`), truncated when it has passed 1 MB.
7. Outside `/wpe`, it finds the first render node `/dev/dri/renderD128` to `renderD135` and its card node. The render node is bound as a node of the cell's own (`RISCOS_BIND_DEVICE | RISCOS_BIND_OWNED`), which the cell's user may open; the card node is bound as the machine's, which is root's, so that it can be named but not opened. A video decoder that Linux drives is bound as the cell's own too: an M4 Mac's video node and media node, or a Raspberry Pi 4's one node, and on a Raspberry Pi the heap `/dev/dma_heap/linux,cma`.
8. It listens on `/tmp/roslin-browser-sound-<pid>/s` (mode 0666, its folder 0755) and binds the folder into the cell at `/tmp/roslin-sound` (`ROSLIN_SOUNDD_BROKER`).
9. For an untagged engine, if `/home/Choices` exists, it makes `Choices/Browser` (mode 0700), creates `Cookies` (mode 0600, `O_NOFOLLOW`), binds the folder at `/profile` writable and as the cell's own (`RISCOS_BIND_RW | RISCOS_BIND_OWNED`), and sets `ROSLIN_WPE_COOKIES=/profile/Cookies`.
10. `own_mounts()` calls `unshare(CLONE_NEWNS)`, with a user namespace of its own (`CLONE_NEWUSER`) when the hop is not root, as on a machine whose desktop runs as an ordinary user. It makes `/` recursively private, so the machine sees none of the changes that follow. It covers `<root>/run`, which is the machine's `/run` with every service's socket, with an empty tmpfs. It covers `etc` with a tmpfs of symbolic links to the original entries (kept at `/run/roslin-etc0`), and copies the machine's `resolv.conf` there. It covers `var` the same way (`/run/roslin-var0`), with `var/tmp` a link to `/tmp`.
11. It makes the cell: the Mesa root, read-only, as its root, with empty folders over its `/host`, `/home` and `/root`; the binds above and `<dir>/WPE` at `/app`; descriptors 3 and 4 as the shell gave them, 1, 2, and the log and error files; the network (`RISCOS_CELL_NET`); grants (`RISCOS_CELL_GRANTS`); ended when the hop ends (`RISCOS_CELL_BOUND`); a `/tmp` and `/dev/shm` of 2 GB each. As root, the cell's user is 200, with no capability and the cells' system call filter. If the cell cannot be made with the cookies' bind (a Home that takes no idmapped mount), it is made again without it.
12. It closes its own copies of descriptors 3 and 4, the log and the error file, so that the shell sees the engine end with the cell. It waits on the cell's process descriptor and the sound socket. For each connection to the sound socket it connects to `ROSLIN_SOUNDD`, or `/tmp/roslin-soundd.sock`, and sends one byte, `y` with that connection attached or `n`. It reads nothing from either. When the cell ends it removes the sound socket and exits with the engine's status, or 128 plus the signal that ended it.

The engine itself then starts.

1. It sets up its log and error files from the hop's descriptors. Without them it uses `ROSLIN_WPE_LOG` or `/tmp/roslin-browser.log` for the log, and `/tmp/roslin-browser.err` for errors. It marks descriptors 3 and 4, the log and the error file close-on-exec, and unsets `ROSLIN_WPE_LOG_FD`. It sets `PR_SET_DUMPABLE` to 0, maps descriptor 4, and makes `HOME` and `XDG_RUNTIME_DIR`.
2. It makes the C library's zone file for `TZ` from `ROSLIN_WPE_ZONE`, in its own directory, and sets `TZDIR`. It sets WebKit's environment, listed in [6.3](#63-environment-variables).
3. It makes its done pipe and starts the waiter thread (see [3.15](#315-the-browser-frame-path)).
4. It creates its display (see [3.14](#314-the-browser-display)), connects it and makes it WPE's primary display. On failure it says `hello Browser (WPE WebKit, no display: ...)` and exits with status 1.
5. It sets WebKit's settings. Developer extras are off, but in a window that the Web Inspector looks at (see [3.19](#319-the-context-menu-history-find-saving-and-printing-in-the-browser)). WebGL, MediaSource, MediaCapabilities, `navigator.storage` and `screen.orientation` are on. Drawing only the changed parts of a frame is off (M11-R45). On a Raspberry Pi 4 WebKit is told that VP9 and AV1 are for hardware only, so that a site sends H.264, and the page before is not kept in memory. It adds `Version/18.0 Safari/605.1.15` to the user agent only when the agent has no Safari token.
6. It adds the user content: the `roslin` message handler, the scroll script `SYNC_JS` in the top frame, the error script `ERR_JS` in every frame, and a style sheet that hides the page's own scroll bars. Where the cell has a decoder's media node, `HWFAIL_JS` loads a plain video once more, from where it was, when the decoder has failed. The scripts run in a script world of their own (M11-R41). With no language set it asks sites for British English.
7. It creates the web view at 1000 x 700, maps it, makes it visible and active, and gives it the focus. If WebKit gives no view, it says `hello Browser (WPE WebKit: no view)` and exits with status 1. It keeps cookies in SQLite at `ROSLIN_WPE_COOKIES` if that file is writable.
8. It watches descriptor 3 and the done pipe, and writes the statistics file each second while logging.
9. It says `hello Browser (WPE WebKit X.Y.Z on ROSLIN, drawn by the GPU)`, or `drawn by the processor`, then `wheel`, which asks the shell for the wheel over the page, then the navigation state and the Debug menu. If `argv[2]` is given, it goes there. It runs the GLib main loop.

### 3.14 The Browser display

`wpe-engine.c` is a WPEPlatform of ROSLIN's own. Its GObject types `RoDisplay`, `RoView`, `RoToplevel` and `RoClipboard` stand in for a display server. There is no Wayland and no X.

1. Unless `ROSLIN_WPE_SHM` is set, the display tries the render nodes `/dev/dri/renderD128` to `renderD135`. Each must be readable and writable.
2. It finds the node's card from `/sys/class/drm/renderD<r>/device/drm/card0` to `card7`, and skips the node if there is none.
3. It opens the node, calls `gbm_create_device()`, and tries to create a 64 x 64 ABGR8888 buffer for rendering, then a linear one. If both fail, it tries the next node.
4. On success it makes a WPE DRM device from the card and the node. Its formats are the device's rendering formats, plus XR24 and then AR24, each with an invalid and a linear modifier.
5. The keymap is an XKB keymap. The EGL display is made on the GBM device.

With no usable node, WebKit draws on the processor into shared-memory buffers.

### 3.15 The Browser frame path

WebKit hands the display a buffer for each frame. The engine shows it in one of two ways: as a GPU layer, which the presenter shows with no copy, or as pixels copied into the page.

```mermaid
sequenceDiagram
    participant W as WebKit
    participant E as wpe-engine
    participant T as Waiter thread
    participant D as wimpd and presenter
    W->>E: render_buffer, DMA-BUF
    E->>E: draw flipped into own buffer k
    E->>D: posted = frame and k, futex wake, write f
    E->>T: wait for frame, 100 ms
    D->>D: show frame, set shown, wake
    T->>E: s on done pipe
    E->>W: buffer rendered
```

1. On `render_buffer`, the engine first finishes any pending frame, then keeps a reference to the new buffer as pending.
2. If the buffer is a DMA-BUF and `own_up()` can make a surfaceless GLES2 context with DMA-BUF import, the engine uses buffers of its own. When the size changes, `own_make()` makes 3 ABGR8888 buffers, on a Raspberry Pi from the heap of memory in one piece and elsewhere with GBM, each with a descriptor, an EGL image, a texture and a frame buffer. A buffer with more than one plane is made again as a linear buffer. All three must share stride, offset and modifier. The engine then asks for a layer, unless `ROSLIN_WPE_NOLAYER` is set. If `own_make()` fails, the GPU state becomes refused. If `own_up()` fails, the engine copies every frame into the page.
3. To ask for a layer, the engine says `gpu 3 W H 875708993 STRIDE OFFSET MODHI MODLO` with the three descriptors attached. 875708993 is the four-character code of ABGR8888. The shell's engine session, `gpu_line()` in `libriscos/rosapps.cpp`, asks wimpd for the layer. It answers `gpu on` with the block's and the wake pipe's descriptors. Otherwise it answers `gpu off bad line`, `gpu off no page` or `gpu off refused N`, where N is wimpd's error.
4. The engine counts its requests and the answers, and takes only the answer to the last request. On `gpu on`, if the engine has asked and has received two descriptors, it maps the 4096-byte block and checks its magic `0x55504C47`. The layer is then on, and the pending frame is posted, or else the last one shown. With a wrong magic the block is unmapped and the state stays asked. The engine closes the descriptors it received in every case.
5. To post a frame, `own_draw()` imports WebKit's buffer as a texture, once per buffer, and draws it flipped into buffer k, then calls `glFinish()`. WebKit's buffers are top-down and a GPU layer's rows go bottom-up, so the flip turns the frame the right way up. If the draw fails, the frame is copied into the page instead. The frame number is incremented within 28 bits and is never 0. The engine stores `(frame << 4) | k` in the block's `posted` word with release ordering, wakes the futex on it, and writes `f` to the wake pipe.
6. The waiter thread waits on the block's `shown` word until the frame is shown or the time runs out, and writes `s` or `t` to the done pipe. The time is 100 ms, or 16 ms while the engine is stalled. While stalled, the engine also copies each posted frame into the page.
7. On `s` the engine clears its stalled flag and, unless it waits for the shell's `shown`, tells WebKit the frame is rendered. On `t`, if it is not already stalled, it sets the stalled flag, copies the pending frame into the page as well, and finishes the frame unless it waits for the shell's `shown`.
8. When a frame is finished, the engine releases the buffer shown before it and keeps this one as the last shown. Releasing a buffer at once would make WebKit redraw in full.
9. The next buffer to draw into is one that is neither the one just posted nor the one shown.

Without a layer, or while stalled, `to_page()` copies a shared-memory buffer, or a read-back of a DMA-BUF, into the page. While the engine waits for `shown` it copies nothing, and the newer frame is copied when `shown` comes. It converts B G R A to R G B A with alpha 255 and says `damage 0 0 W H`. Without a layer, the frame is finished when the shell says `shown`, at once when there is no page to draw into, and otherwise after 250 ms if no `shown` comes back.

`gpu off WHY` sets the GPU state to refused and copies the pending frame into the page. A new `page` line copies the pending frame, or the last one shown, into the page whenever the layer is not on.

On a Raspberry Pi, the display's own layers are taken from a program when too much lies over it, as three menus do, and wimpd then draws the page's memory. So a page that has been still for a second is copied into the page once.

The layer's block is described in [a GPU layer's block](../key/K02-wimp-protocol.md#79-a-gpu-layers-block). The presenter's side is described in [GPU layers end to end](../key/K11-presenter-display.md#87-gpu-layers-end-to-end).

The GPU state of the engine moves as follows.

```mermaid
stateDiagram-v2
    [*] --> None
    None --> Asked : gpu line sent
    Asked --> On : gpu on
    Asked --> Refused : gpu off
    None --> Refused : own buffers fail
    On --> Asked : size change
    On --> Refused : own buffers fail
    Refused --> [*]
```

### 3.16 Page state, scrolling and navigation in the Browser

- **Title and address.** A change of title says `title T` and sends the History menu. A change of address says `cell Address|URI` and sends the navigation state.
- **Loading.** A load that starts says `readout Fetching...`. Progress says `readout Fetching... N%`. A load that finishes clears the status line. A load that fails, other than by cancellation or a policy change, says `readout URI could not be fetched: MSG`, and WebKit shows its own error page.
- **Links.** When the link under the pointer changes, the engine says `readout LINK`.
- **The main scroller.** The window's scroll bars stand for the page's main scroller. That is the document, unless the document cannot scroll and a panel at the view's centre, covering at least half the view, can. Then that panel is the main scroller, and its own scroll bar is hidden with the class `roslin-main`. Other scrollers in the page keep theirs. The choice is made again when the page's content changes, by a MutationObserver, and when its address changes without a load.
- **Scrolling.** `SYNC_JS` posts the main scroller's position and size once per animation frame, on scroll, resize and load and from a resize observer. The engine multiplies them by the zoom and says `extent`, never smaller than the view, and `scrollto` when they change. Values must lie from 0 to below 100000000. The shell's `view X Y` runs `window.scrollTo()` with X and Y divided by the zoom.
- **Shading.** The engine says `shaded ns_back=B ns_forward=F ns_stop=S ns_reload=R`, where B and F are 1 when there is no page to go to, S is 1 when nothing is loading, and R is 1 while loading.
- **Zoom.** The engine handles the zoom buttons itself. `rs_zoomin` multiplies the zoom by 5/4, `rs_zoomout` by 4/5, and `rs_zoom100` sets 354.

`go()` turns text into an address as follows.

1. Leading spaces are removed.
2. A path that starts with `/` becomes `file:///path`. It is a path in the cell: a page the user opened is under `/granted/N/` (the shell's grant), or under `/tmp/roslin-open-N/` (`openfd`).
3. Text that contains `://`, or starts `about:` or `data:`, is used as it is.
4. Text with a dot and no space gets `https://` in front.
5. Anything else becomes a search at `https://duckduckgo.com/html/?q=`, with the text escaped.
6. The first time, the engine says `title Browser`, `extent 1000 700` and `doc 1 28248 19774 28248 19774`.
7. Each time, it says `cell Address|U` and loads the address.

The home page, used by `new`, `ns_home`, Ctrl-N and Ctrl-L, is `https://www.riscosopen.org/`. A page's request for a new window with no address also opens the home page. `ns_reload` with no page loaded loads the address last asked for.

### 3.17 Input in the Browser

- **Wheel.** The shell's `wheel X Y DX DY` gives the wheel over the page at the pointer, in lines, up the page positive. WebKit scrolls the innermost thing under the point that can scroll that way. A line is 16 of the view's pixels, the distance a notch moves a window, given to WebKit as precise deltas divided by WebKit's own scale of 2.5.
- **Pointer.** The first `pointer` line sends an enter event, later ones send moves, and `pointer -1 -1` sends a leave. A drag is a move with the button held.
- **Buttons.** SELECT is WPE's primary button and ADJUST its middle button. A `dclick` has a press count of 2. Otherwise presses within 500 ms and 4 pixels of the last count up to 3, and the next starts again at 1. WebKit selects a word on 2 and a line on 3. A press gives the view the focus.
- **Keys.** The Wimp's codes are mapped to XKB key symbols, as in the table below. A keycode comes from the XKB keymap, with Shift added for capitals. The engine sends a key down and then a key up.
- **Shortcuts.** Ctrl-F asks for find. Ctrl-G finds again, and Shift-Ctrl-G finds backwards. Ctrl-C, Ctrl-X and Ctrl-V edit. Ctrl-N and Ctrl-L open a new window on the home page. Other control codes from 1 to 26 become Ctrl and a letter.

| Wimp code | Key |
|---|---|
| 32 to 126, 128 to 255 | The character |
| 8, 127 | BackSpace |
| 9, `0x18A` | Tab |
| `0x19A` | ISO_Left_Tab with Shift |
| 13 | Return |
| 27 | Escape |
| `0x18B` | Delete |
| `0x1AB` | End |
| `0x18C` to `0x18F` | The cursor keys |
| `0x19C`, `0x19D` | Shift-Left, Shift-Right |
| `0x19E`, `0x19F` | Page Down, Page Up |
| `0x1BE`, `0x1BF` | Page Down, Page Up with Ctrl |
| `0x1E` | Home |
| `0x1CD` | Insert |
| `0x181` to `0x189` | F1 to F9 |
| `0x1CA` to `0x1CC` | F10 to F12 |

### 3.18 Downloads in the Browser

1. When WebKit decides on a response, a MIME type that it cannot show becomes a download.
2. When the download asks for a destination, the engine cleans the suggested leaf, or `Download` when there is none (`/`, `|` and space become `_`), leaves the destination unset so that WebKit fetches nothing yet, starts a timer of 300 s, and says `savefor dl<id>|<type>|<leaf>`.
3. `savedfd dl<id> LEAF`, with the file the shell created, or `savedto dl<id> PATH` when the shell could not create it, sets the destination to `/tmp/roslin-browser-<pid>-<id>-<leaf>` in the cell's `/tmp`.
4. When the download finishes, `dl_copy()` writes the file to the shell's descriptor, or opens PATH, which in the cell fails, and copies the file. It says `readout Saved PATH (N bytes)`, or that the file could not be written. The temporary file is removed and the record freed.
5. A download with no answer within 300 s says `readout LEAF was not downloaded: it was given no place` and is cancelled.

A failed download that has a destination says `readout The download failed: MSG`. A download that is still waiting for its save box fails silently. `quit` removes any temporary files that remain.

### 3.19 The context menu, history, find, saving and printing in the Browser

- **Context menu.** `menuat` builds a `popup ctx -1 -1|...` menu from the last hit test. A link adds Open link in new window, Copy link and Save link as.... A picture adds Save image as... and Copy image address. The engine's items always end with Back, Forward, Reload, Copy, Select all and Find.... The shell adds App at the foot, which is the whole of the window's own menu, because `AppConfig` says `menu_app 1`. Separators follow the link group and the picture group, and come before Copy. `~` shades Back, Forward and Copy when they cannot be used. On `popupchose ctx N`, Open link in new window says `openwindow` with the link if `page_may_open()` allows it. Copy link and Copy image address put the address on the clipboard. Save link as... and Save image as... fetch the address as a download (see [3.18](#318-downloads-in-the-browser)). Find... asks the find question, and the other items do what their names say.
- **History.** The engine sends `setmenu 4` with up to 10 pages back, oldest first, then the current page marked `!`, then up to 6 pages forward, the first of them after a `-` gap. Titles are cut to 40 characters. A comma is sent as `0x1F`, a `|` or control character as a space, and a leading `-`, `~` or `!` as a space. With no pages the menu says `~No pages yet`. `menu 4 N` goes to entry N.
- **Debug.** The engine sends `setmenu 5` with the Debug menu, and `menu 5 N` chooses from it:

  | N | Item | What it does |
  |---|---|---|
  | 0 | Web Inspector | Opens the page again in a window that has a port on this machine for WebKit's Web Inspector, and the inspector in a second window. It needs the cookies' folder |
  | 1 | Reload without the cache | Fetches the page again, whole |
  | 2 to 5 | JavaScript, Pictures, WebGL, Corrections for sites | Switches of WebKit's for this window, which count from the next Reload and are not kept |
  | 6 | Outline the layers | WebKit draws the edges of its layers |
  | 7 | Playback record | Keeps the playback record (M11-R40) in this window's memory, the last megabyte or so |
  | 8 | Save console... | Saves what the pages wrote on their consoles as a text file, by `savefor dbg0` |
  | 9 | Save playback record... | Saves the record as a text file, by `savefor dbg1` |

- **Find.** Ctrl-F, Navigate > Find and the menu's Find... say `ask find|Find|Find what?|<last text>`. The search ignores case, wraps around and counts at most 1000 matches. The same text again finds the next match, or the previous one. The engine says `readout Found: "T" (n)` or `readout Not found: "T"`.
- **Saving.** `savefd LEAF` writes the main resource's data to the descriptor the shell handed; a plain `save PATH` opens PATH, which in the cell fails. It says `readout Saved PATH (N bytes)` or `note The page could not be saved as PATH.` With no page it says `note There is no page to save.`

Printing uses a snapshot of the whole document.

1. `printstart W H` needs W/2 and H/2 to be at least 64 pixels, and a bound page memory. Otherwise the engine says `error The printer's page is too small.`
2. The engine saves the view's size and zoom, sets the zoom to 1.0 and resizes the view to the paper.
3. After 250 ms it takes a snapshot of the whole document, cut to the paper's width, and copies it into the page memory after the view's pixels on a 4 KB boundary. When the whole snapshot does not fit, it copies whole sheets only, as many as fit. It says `printpages N`.
4. `printpage N` says `px 0 Y W ROWS OFFSET` and then `pagedone`. A short last sheet sits at the top of its page.
5. `printend` restores the view's size and zoom.

If there is no room, the engine says `error There is no room to print the page.` If the snapshot fails, it says `error The page could not be drawn for printing: MSG`.

### 3.20 The Browser clipboard

1. When WebKit changes the clipboard, `clip_check()` runs. It says `claim` when the change count is new and there is text. After Copy or Cut, it also runs after 150 ms.
2. `clipget` sends the text in `clip` lines of about 600 bytes, never splitting a UTF-8 character, then `clipend`. CR, LF and CRLF are sent as the newline escape `\n`, a tab as `\t` and a backslash as `\\`. Other control characters and 127 are left out.
3. A paste says `wantpaste`. `pastechunk` lines collect until `pasteend`, which inserts the text with WebKit's InsertText command. A plain `paste` runs WebKit's own Paste.

### 3.21 Sound in the Browser

All of WebKit's media sound goes through `roslinsink`, a GStreamer sink that is a soundd stream client.

```mermaid
stateDiagram-v2
    [*] --> Prepared : memfd ring made
    Prepared --> Streaming : stream 0 accepted
    Prepared --> Nobody : no soundd
    Streaming --> Deaf : ring full and unread for 500 ms
    Deaf --> Streaming : read index moves
    Streaming --> Nobody : soundd has gone
    Nobody --> [*] : unprepare
    Streaming --> [*] : unprepare
```

1. On prepare, the sink makes a memfd named `roslin-gst-ring` of 64 + 16384 x 4 bytes. It sets the header's version word to 1, the rate, the size of 16384 frames and the gain of 256, and writes the magic `ASND` last.
2. It gets a connection to soundd. With `ROSLIN_SOUNDD_BROKER` (in the browser's cell) it connects there and waits up to 2 s for one byte: `y` with the hop's connection to soundd attached, or `n`. Otherwise it connects to `ROSLIN_SOUNDD`, or to `/tmp/roslin-soundd.sock`. It sends `stream 0` with the memfd attached. If any of that fails, there is no soundd.
3. To write, it copies frames into the ring at the write index (header word 4), masked to the ring's size, and publishes the index with release ordering. When the ring is full, it sleeps 5 ms and checks whether soundd has closed the socket.
4. If the ring stays full while soundd's read index (header word 5) does not move for more than 500000 µs, the sink silences the ring and becomes deaf. It then discards frames at real-time pace, sleeping whenever it is more than 100 ms ahead. When the read index moves, it returns to the ring.
5. The delay it reports is the queued frames plus soundd's device-held frames (header word 9, at 48 kHz, ignored above 48000), scaled to the stream's rate. With no soundd, the pacing deadline stands in for it.
6. A reset sets the read index to the write index, which drops the queue. A deaf sink leaves the indexes alone.

When `/tmp/roslin-browser-log` exists, the sink appends a line to `/tmp/roslin-browser-sink.log` at each change of state. The line gives the rate, the state, the frames written and soundd's underrun count (header word 7).

The [sound specification](../key/K16-sound.md) defines the ring and the `stream` request.

### 3.22 Building and running !PDF

`!PDF` is a [Declaritive](../key/K13-declaritive.md) program with an engine process for each document. `docs/PDF.md` is its design.

```mermaid
flowchart LR
    View["apps/pdf: pdf.cpp, view.hpp, Layout"]
    Run["!PDF/!RunImage"]
    Eng["src/pdfview, Rust over hayro"]
    Bin["!PDF/Engine"]
    Core["BOX rospdf core"]
    Stage["tools/rospdf-stage.py"]
    Lib["librospdf_core.a"]
    IPP["roslin-ipp"]
    View --> Run
    Eng --> Bin
    Run -- "lines on fd 3, page on fd 4" --> Bin
    Core -- "text.rs" --> Eng
    Core --> Stage --> Lib --> IPP
```

1. The front end owns the windows, the toolbar, the menus, the keys, the save box and the print box. Its windows are declared in `apps/pdf/Layout,a8b`. What needs no window (which buttons there is room for, the steps of the scale, what a typed page or scale means) is in `apps/pdf/view.hpp`.
2. The engine reads one document and draws one page at a time. It is started in a [cell](../glossary.md#c), and is given the document as an open descriptor and not as a name. The lines are in [section 5.7](#57-pdfs-engine-link).
3. The page is drawn at two OS units to a pixel into the shared picture, with a grey ground round the paper. The front end shows it as a scrolling surface.
4. The toolbar shows the buttons that there is room for. Each button and field has a rank, and those of the least rank are left out first. Previous, Next, Smaller and Larger are never left out. Every button also has a menu entry, and a button and its entry are made grey and pressed or ticked together.
5. When Find is asked for and there is no room for its field, the field and its button have the bar to themselves until the keys go back to the page.
6. Fit the width and Fit the page are states. While one is on, the scale is worked out again when the window or the page's size changes.
7. A panic while a page is drawn leaves that page blank and the engine says `sorry`. An engine that ends closes its document's window, with a message. The other documents are not affected.
8. Print copies the document into the print queue with `pdriver_print_pdf()`. The print box says first what will be printed and where.

- It puts an icon on the icon bar, with the menu Info, Help..., Open... and Quit.
- It opens a window for each document, up to 8. A document that is already open is brought to the front.
- `Message_DataLoad`, `Message_DataOpen` for type &ADF, the command line and a second start of the program open files.
- The keys are listed in `!Help` and in the [guide](../../ROSLINLANG/rosapps/apps/pdf.md).

`tools/rospdf-stage.py BOXPORTS OUT` stages BOX's core as a static library for `roslin-ipp`. It copies `render.rs` and `text.rs`, replaces the module's allocator and SWI modules in `lib.rs` with `linux_alloc`, and replaces the end of the panic handler with a call to `abort()`. It fails if a marker is missing or a replacement does not match once.

### 3.23 Text in NetSurf

The fonts in `apps/netsurf/frontend/font.c` and the plotters in `apps/netsurf/frontend/plot.c` behave as follows.

- Text sizes are converted with NetSurf's DPI: the size in pixels times 16 is the size times the DPI times 16, divided by 72 and by NetSurf's style scale, clamped to 16 to 6400. A CSS size of 40 px is 37.5 screen pixels, because the desktop is 90 dpi and CSS assumes 96.
- Glyph advances are kept in 1/64 pixel. The pen is rounded to a quarter pixel, and the quarter is the glyph's phase in the cache.
- A face is chosen from the family and variant, then the bold bit alone, then regular, then sans with the variant, then sans regular. The desktop's faces are tried first and DejaVu second. A missing glyph falls back to DejaVu's face, then to U+FFFD.
- A line breaks at the last space that fits, else at the first space beyond. A text with no space is not broken.
- A dashed line is 3 widths on and 3 off. A dotted line is 1 pixel step on and 1 off. Fills use the even-odd rule at pixel centres, and paths draw Bézier curves at 16 steps. Discs are anti-aliased by distance. Arcs run anticlockwise from three o'clock, in degrees. Bitmaps are scaled by nearest neighbour and tiled when NetSurf asks for repeats.
- NetSurf's colours are `0xBBGGRR`. Page words are `0xFFBBGGRR`, so the bytes in memory are R, G, B and A.

## 4. Requirements

- **M11-R01** The NetSurf engine shall link no code of libriscos, Declaritive or the shell, and shall reach the shell only through descriptors 3 and 4.
- **M11-R02** Each web engine shall draw only into the page bound by the shell's latest `page` line, and shall draw nothing that does not fit in the page memory.
- **M11-R03** After it says `damage`, the NetSurf engine shall draw nothing more until the shell says `shown` or sends a new `page` line.
- **M11-R04** Each web engine shall send the `doc` line once only, on its first navigation.
- **M11-R05** When a page or the context menu asks for a new window, each web engine shall ask the shell for it only for an `http:`, `https:` or `about:blank` address, or for a `file:` address when the current page is itself a `file:` page.
- **M11-R06** The NetSurf engine shall show one window, and shall destroy any second window that NetSurf creates once it has asked the shell for it.
- **M11-R07** Each web engine shall hold a download's data in a file and not in memory.
- **M11-R08** Each web engine shall cancel a download whose save box is not answered within 300 s, and shall say so in the job box or the status line.
- **M11-R09** The NetSurf engine shall destroy a download's record only from a scheduled callback, never inside one of NetSurf's download callbacks.
- **M11-R10** The NetSurf engine shall remove every `.part` file it made when it quits, and when a download cannot be written.
- **M11-R11** When a download cannot be renamed to its chosen path, the NetSurf engine shall copy it there instead.
- **M11-R12** The NetSurf engine shall run in a cell with no view of Home, and shall read a user's file only through a granted read-only folder or a descriptor the shell opened.
- **M11-R13** In a cell, the NetSurf engine shall write a save, an export or a download only to the descriptor the shell handed with the line.
- **M11-R14** The NetSurf engine shall give each printed page as drawing lines in OS units measured from the page's bottom left, and shall drop trailing pages that hold no text and no picture.
- **M11-R15** The NetSurf engine shall leave out of a printed page any picture larger than 4000 x 4000 pixels or that does not fit in the page memory after the view.
- **M11-R16** Each web engine shall send clipboard text in `clip` lines that never split a UTF-8 character, followed by `clipend`.
- **M11-R17** The hop shall answer as an empty engine, with a `note` that gives the reason, whenever it cannot start the WebKit engine.
- **M11-R18** The hop shall never mount a `boxwpe` disc that lies on a USB device.
- **M11-R19** The hop shall make its mounts in a private mount namespace, so that the machine's mount table does not change.
- **M11-R20** The hop shall run the engine only in a cell whose root is the Mesa root with its `/run` covered, with no view of Home but the cookies' folder, and as the cell's own user with no capability.
- **M11-R21** The hop shall give the engine only the environment it makes, with no `LD_PRELOAD` or `LD_LIBRARY_PATH`.
- **M11-R22** The Browser engine shall make descriptors 3 and 4 and its log close-on-exec, and shall make itself not dumpable.
- **M11-R23** The Browser engine shall never write a `key`, `pastechunk`, `answer` or `set` line to its log.
- **M11-R24** The Browser engine shall write a user's save or download only to the descriptor the shell handed with the line.
- **M11-R25** The Browser engine shall show its frames as a GPU layer when the shell grants one, and shall otherwise copy them into the page.
- **M11-R26** The Browser engine shall copy a frame into the page as well when no frame has been shown for 100 ms.
- **M11-R27** Without a GPU layer, the Browser engine shall tell WebKit a frame is rendered within 250 ms of saying `damage`, whether or not the shell says `shown`.
- **M11-R28** The Browser engine shall release a WebKit buffer only after it has told WebKit that the next buffer is rendered.
- **M11-R29** The Browser engine shall set the ranks of WebKit's audio sinks so that only `roslinsink` can play sound.
- **M11-R30** `roslinsink` shall keep playing at the stream's real-time pace when soundd is absent, has gone, or has not read a full ring for 500 ms.
- **M11-R31** `!PDF` shall read each document in an engine of its own, in a cell, with the document given as an open descriptor.
- **M11-R32** Every button of `!PDF`'s toolbar shall have a menu entry, and the two shall be grey, and pressed or ticked, together.
- **M11-R33** A panic while `!PDF`'s engine draws a page shall leave that page blank and the document open. An engine that ends shall close its own document only. A panic in the core that is linked into `roslin-ipp` shall end that process with `abort()`.
- **M11-R34** `tools/rospdf-stage.py` shall fail when either of its asserted edits to BOX's `lib.rs` does not match exactly once, or when the panic handler's markers are missing.
- **M11-R46** `!PDF`'s toolbar shall show no button that is cut by the window's edge, at any width of the window.
- **M11-R35** When an MP4 media segment (`moof`) reaches a media source buffer's demuxer before an initialisation segment (`moov`), the Browser engine shall raise a stream error, so that the page's append fails as it does for WebM.
- **M11-R36** The Browser engine shall let a page start its media with sound, without a click on the page, when the user asked for that page: an address typed or handed over, a link clicked, Back, Forward or Reload, and any redirection that follows. A page that a script or a timer brings shall keep WebKit's own rule, which starts only silent media.
- **M11-R37** On a render node whose kernel driver is `gravity` or `asahi`, the Browser engine shall keep Mesa from offering GL_EXT_multisampled_render_to_texture to WebKit's processes, unless `MESA_EXTENSION_OVERRIDE` is already set.
- **M11-R38** When the process that runs a page ends by itself, the Browser engine shall say so in the status line, and that Reload loads the page again.
- **M11-R39** A page may paint each picture of a playing video into a canvas, whichever decoder is used: its process shall go on, and the canvas shall have the video's colours. On a render node whose kernel driver is `gravity` or `asahi` the engine shall therefore have the hardware decoder's pictures copied to ordinary memory, unless `ROSLIN_V4L2_SYSMEM` is already set.
- **M11-R40** When `/tmp/roslin-browser-playback` exists as the Browser starts, the engine shall write each second, for each video that plays or has changed, its state, place, seconds loaded ahead, frames and frames dropped to `/tmp/roslin-browser-playback.log`, with each video decoder made, each page process that ends, and counts of the page's requests by outcome, media apart from the rest, with the bytes the machine has received from the network. Without that file it shall write none. The record shall hold no address, title or site's name.
- **M11-R41** The Browser engine shall run its own page scripts in a script world of their own and register their message handler for that world alone: a page, and any frame in it, shall find neither, shall be able to send the engine no message, and shall have the console and history objects WebKit made. The engine shall write a page's console errors and uncaught script errors to the errors file from WebKit's console output.
- **M11-R42** A `<video>` or `<audio>` given a file in which GStreamer finds streams but no sound and no picture (a web page, subtitles, XML, a PDF, a gzip file) shall raise the element's error, as for any file it cannot play, and the page shall go on.
- **M11-R43** A video whose picture changes size inside one source buffer shall go on giving pictures at its own rate, whichever decoder is used.
- **M11-R44** A page shall be told the truth of the machine it is on: the size of the screen, not of the window; British English when no other language is set; and `navigator.storage` shall be there.
- **M11-R45** What a page has changed shall not go back to its old contents while a video plays in it. With WebKit 2.54 the engine shall have every frame drawn whole.

## 5. Interfaces

### 5.1 The applications provided

| Application | Contents |
|---|---|
| `out/<t>/!NetSurf` | `!RunImage` (the shell), `Engine-<t>` (the NetSurf engine), `AppConfig`, `!Boot`, `!Run`, `Types`, `!Sprites`, `!Sprites22`, `!SpritesV`, and `Resources` with `Messages`, the style sheets `default.css`, `adblock.css`, `quirks.css` and `internal.css`, `welcome.html`, `credits.html`, `licence.html`, `netsurf.png`, `favicon.png`, `ca-bundle.txt` and `COPYING` |
| `out/<t>/!Browser` | `!RunImage` (the shell), `Engine-<t>` (the hop), `WPE/wpe-engine` and `WPE/libgstroslinsink.so` when the root exists for that processor, `WPE/libgstv4l2codecs.so` on Arm, `AppConfig`, `!Boot`, `!Run`, `!Sprites` (drawn by BOX's `mkbrowsersprites.py`), and `!SpritesV` (drawn by `apps/netsurf/mkicons.py`) |
| `out/<t>/!PDF` | `!RunImage` (the front end), `Engine`, `Layout,a8b`, `PartsV,a6f` (the toolbar's pictures), `NOTICES` (the crates' licences), `!Boot,feb`, `!Run,feb`, `!Help,fff`, `!SpritesV`, and `!Sprites,ff9` drawn by BOX's `mksprites.py` |

The `Makefile` assembles `!NetSurf` in its `netsurfdir` rule and `!Browser` in its `browserdir` rule. `apps/pdf/pdf.mk` builds `!PDF`. The `!Browser` and `!PDF` rules finish by running `tools/appicons.py`, which puts the application's own vector icons into its `!SpritesV`.

### 5.2 System variables set

| Variable | Set by | Value |
|---|---|---|
| `NetSurf$Dir` | `!NetSurf`'s `!Boot` and `!Run` | The application directory |
| `File$Type_FAF` | `!NetSurf`'s `!Boot` and `!Run`, `!Browser`'s `!Boot` and `!Run` | `HTML` |
| `Alias$@RunType_FAF`, `Alias$URLOpen_http`, `Alias$URLOpen_https`, `Alias$URLOpen_file` | `!Browser`'s `!Boot` and `!Run`, `!NetSurf`'s `!Run` | Runs that application's `!Run` |
| `Browser$Dir` | `!Browser`'s `!Boot` and `!Run` | The application directory |

`!Browser` is the desktop's web browser: after the boot, HTML files and `http`, `https` and `file` addresses open in it. `!NetSurf`'s `!Boot` claims none of them, and running `!NetSurf` makes them its own until the next boot. `!Browser` reads a local file as HTML through the Mesa root's MIME database, which the build makes. The variables are described in [the OS layer](../key/K04-libriscos-os.md).

### 5.3 The engine protocol, from the shell

Both web engines take these lines. The protocol itself is defined in [the engine link protocol](../key/K14-rosapps.md#52-the-engine-link-protocol).

| Line | Meaning |
|---|---|
| `new` | Go to the home page |
| `open URL\|PATH` | Show an address or a file |
| `set TEXT` | The address field's Return |
| `action NAME` | A toolbar button or editing action: `ns_back`, `ns_forward`, `ns_reload`, `ns_stop`, `ns_home`, `rs_cut`, `rs_copy`, `rs_paste`, `rs_selectall`, and in the Browser `rs_zoomin`, `rs_zoomout`, `rs_zoom100` |
| `menu 1 I` | The Edit menu: 2 cut, 3 copy, 4 paste, 5 select all. The Browser also takes 0 undo and 1 redo |
| `menu 3 I` | The Navigate menu: 0 Back, 1 Forward, 2 Reload, 3 Stop, 4 Home, 5 Find |
| `menu 4 I` | The History menu's entry I |
| `menu 5 I` | The Debug menu's entry I, in the Browser |
| `page W H K OFF` | Bind the view |
| `view X Y` | The view's top left in the page |
| `shown` | The last damage is on the screen |
| `press`, `release`, `drag`, `dclick X Y M` | The pointer's buttons |
| `pointer X Y` | The pointer over the view, or `-1 -1` off it |
| `wheel X Y DX DY` | The wheel over the view, in lines, in the Browser |
| `screen W H` | The screen's size, which the Browser tells pages |
| `key K M` | A key |
| `menuat X Y` | MENU over the view |
| `popupchose ID N` | Item N of the engine's own menu: `ctx` in both engines, `select` in NetSurf only |
| `savedto ID PATH` | The save box was saved to PATH |
| `savedfd ID LEAF`, `savefd LEAF`, `openfd LEAF` | The same, Save, and a page opened, with the file as a descriptor (the Browser engine, in its cell, and NetSurf's) |
| `save PATH` | Save the page |
| `clipget` | Send the clipboard's text |
| `pastechunk TEXT`, `pasteend`, `paste` | A paste |
| `answer find TEXT` | The answer to the find question |
| `printstart W H`, `printpage N`, `printend` | Printing |
| `quit` | End |

The NetSurf engine also takes the cell's forms, each with a descriptor: `openfd LEAF`, `savefd LEAF`, `exportfd txt LEAF` and `savedfd ID LEAF`. It also takes `export txt PATH`.

The Browser engine also takes `gpu on`, with the block's and the wake pipe's descriptors, and `gpu off WHY`.

### 5.4 The engine protocol, to the shell

| Line | Meaning |
|---|---|
| `hello TEXT` | The engine has started |
| `title`, `extent`, `doc`, `cell`, `readout`, `scrollto`, `shaded`, `caret`, `pointershape`, `setmenu 4` | Page state (see [3.11](#311-page-state-lines)) |
| `damage X0 Y0 X1 Y1` | The view's pixels drawn |
| `openwindow URL` | Open a new document on URL |
| `note TEXT`, `error TEXT` | A message for the user |
| `saved LEAF` | A save succeeded |
| `savefor ID\|TYPE\|LEAF` | Open a save box |
| `jobat N PCT TEXT`, `jobdone N`, `jobfail N TEXT` | A job box for a download |
| `popup ID X Y\|ITEMS` | Show the engine's own menu |
| `menustate` | Show the shell's own menu |
| `wheel` | The Browser asks for `wheel` lines |
| `setmenu 5` | The Browser's Debug menu |
| `hostpage N` | The page is the Mac's view N, or with 0 none (see [3.13](#313-starting-the-browser-engine)) |
| `claim`, `clip TEXT`, `clipend`, `wantpaste` | The clipboard |
| `ask find\|Find\|PROMPT\|TEXT` | Ask the find question. PROMPT is `Find in this page:` in NetSurf and `Find what?` in the Browser |
| `printpages N`, the drawing lines, `pagedone` | Printing |
| `gpu 3 W H FOURCC STRIDE OFFSET MODHI MODLO` | The Browser asks for a GPU layer, with three DMA-BUF descriptors |

### 5.5 File types of downloads

| MIME type | NetSurf | Browser |
|---|---|---|
| HTML | &FAF | &FAF |
| plain text | &FFF | &FFF |
| CSS | &F79 | &F79 |
| PNG | &B60 | &B60 |
| JPEG | &C85 | &C85 |
| GIF | &695 | &695 |
| BMP | &69C | not mapped |
| SVG | &AAD | &AAD |
| Zip | &A91 | &A91 |
| PDF | &ADF | &ADF |
| JSON | &F83 | &F13 |
| JavaScript | &F81 | not mapped |
| Tar | not mapped | &C46 |
| anything else | &FFD | &FFD |

NetSurf matches each MIME type by its prefix. The Browser matches exactly, then looks for a `.zip` or `.pdf` extension. When NetSurf fetches a local file, it takes the MIME type from a RISC OS suffix (`,faf`, `,fff`, `,b60`, `,695`, `,c85`, `,f79`) or from the extensions `html`, `htm`, `css`, `txt`, `png`, `gif`, `jpg`, `jpeg`, `bmp`, `ico`, `svg` and `js`. Any other file is plain text.

### 5.6 roslinsink

| Property | Value |
|---|---|
| Element name | `roslinsink` |
| Plugin file | `libgstroslinsink.so`, loaded from `GST_PLUGIN_PATH=/tmp/roslin-gst` |
| Rank | `GST_RANK_PRIMARY + 100` |
| Caps | `audio/x-raw`, S16LE, interleaved, 2 channels, 8000 to 96000 Hz |

The same plugin holds the tracer `roslinmse`, which the engine starts through `GST_TRACERS`. It probes the sink pad of each `qtdemux` element. If the caps have `variant=mse-bytestream`, it walks the boxes that go by until it has seen a `moov`. A `moof` before that posts `GST_STREAM_ERROR_DEMUX` from the demuxer and returns `GST_FLOW_ERROR`, and WebKit runs the media source standard's append error. Without the tracer `qtdemux` discards the segment and reports success, and a page that appended in that order waits for ever for data it has already given. A `stream-start` event starts the watch again.

The tracer also looks at two messages of GStreamer's elements. A collection of streams with no sound and no picture becomes an error, `This file has no sound and no picture.` (M11-R42). After the first error of a V4L2 hardware decoder, that page's process ranks those decoders off and `av1dec` on, and its videos are decoded by the processor.

### 5.7 !PDF's engine link

The lines go over descriptor 3. A scale is in thousandths of a pixel for a point, and 1250 is 100%. A turn is the number of quarter turns to the right. Boxes are in thousandths of a point, from the top left of the page as it is stored.

| To the engine | Meaning |
|---|---|
| `openfd NAME` | Read the document on the descriptor that comes with the line |
| `page W H PPMM OFFSET` | The picture to draw in |
| `show PAGE SCALE TURN` | Draw this page |
| `find PAGE TEXT` | Look for the text, from this page on and round to it again |
| `unfind` | Take the mark away |
| `shown` | The picture has been shown |
| `quit` | End |

| From the engine | Meaning |
|---|---|
| `sizes W H N` | The next N pages are this size, in thousandths of a point |
| `open N` | The document has N pages |
| `refused locked` or `refused damaged` | It cannot be read |
| `drawn PAGE` | The page is in the picture |
| `sorry PAGE` | The page could not be drawn, and is blank |
| `hit PAGE X0 Y0 X1 Y1` | The text is there |
| `nohit` | The text is not in the document |
| `damage ...` | The part of the picture that has changed |

### 5.8 Artefacts for other components

- **The NetSurf sysroot.** `out/<t>/ns/sysroot` holds libcurl, libssl, libcrypto and libz. It is reused to build `roslin-keyring` ([Network settings and the Keyring](M03-network-keyring.md)), `roslin-fetch` and `roslin-tls` ([netd and networking](../key/K17-netd.md)) and the test server `nstlsd`. Each of them depends on `out/%/ns/Engine`.
- **`librospdf_core.a`.** `out/<t>/rospdf/librospdf_core.a` is linked into `roslin-ipp`, which makes PWG Raster from PDF for printers that do not take PDF ([PDF to PWG Raster](../key/K19-printing.md#810-pdf-to-pwg-raster)).

### 5.9 Interfaces used

| From | What is used |
|---|---|
| [ROSAPPS](../key/K14-rosapps.md) | The shell's window, toolbar, address field, status line, menus, save boxes, job box, print jobs, `Message_URL` and single-instance hand-over, and new documents. `libriscos/rosapps.cpp`'s engine sessions, `rosapps_open_cell()`, `rosapps_send_fd()`, `rosapps_grant()` and `rosapps_gpu()` |
| [wimpd](../key/K01-wimpd.md) | `WD_GPU_LAYER`, which checks the engine's DMA-BUFs and makes the layer's block and wake pipe |
| [The Wimp protocol](../key/K02-wimp-protocol.md) | `proto/wimpd_layers.h`: `struct wl_gpu_block`, `WL_GPU_MAGIC`, `WL_GPU_BLOCK`, `WL_GPU_FRAME()` and `WL_GPU_BUF()`; the messages `Message_URL`, `Message_DataLoad`, `Message_DataOpen` and `Message_ModeChange` |
| [The presenter](../key/K11-presenter-display.md) | Showing a layer's frame, then setting its `shown` word and waking its futex |
| [roslin-init](../key/K12-init.md) | The binds of `/dev`, `/proc`, `/sys` and `/tmp` into the Mesa root, so that the soundd socket is visible inside it |
| [Sound](../key/K16-sound.md) | soundd's `stream 0` request and the ASND ring |
| [netd and networking](../key/K17-netd.md) | A cell's network binds and name servers, and the machine's `/etc/resolv.conf` |
| [Printing](../key/K19-printing.md) | The shell's print path and its drawing lines |
| [Declaritive](../key/K13-declaritive.md) | Save boxes, question boxes and popup menus, through the shell; `!PDF`'s windows, toolbar and scrolling surface |
| [The look](../key/K10-gfx-look.md) | `tools/ro2ttf.cpp`, which turns the ROM fonts into 12 TrueType faces of the system's font set, and the vector icon tools for the toolbar |
| [The SWI layer](../key/K05-swi-layer.md) | `libriscos/lowmem.c`, for `roslin-ipp` |
| [The OS layer](../key/K04-libriscos-os.md) | File-name and type mapping for save boxes, and the cell function |
| [Build and test](../key/K20-build-test.md) | The `linux` targets, zig 0.15, `tools/ns-paths.sh`, `tests/run-box.sh` and `rosappstest` |
| BOX | NetSurf's sources and libraries, the dependency tarballs, OpenSSL built for musl, curl, the DejaVu fonts, and the ROSPDF port with its vendored crates |
| The Debian WPE root | WPE WebKit 2.54, GLib, libsoup 3, GStreamer 1.0 and its base and audio libraries, xkbcommon, Mesa's GBM, EGL and GLESv2, and libdrm |
| Linux | `unshare()`, `mount()`, `chroot()`, `fexecve()`, `prctl()`, `memfd_create()`, `SCM_RIGHTS`, futexes, the DRM render and card nodes, and `/sys` and `/proc` |

## 6. Configuration and files

### 6.1 AppConfig

The fields of `AppConfig` are described in [the `AppConfig` fields](../key/K14-rosapps.md#111-appconfig-fields). The two web browsers set them as follows.

| Field | `!NetSurf` | `!Browser` |
|---|---|---|
| `name`, `version` | NetSurf, 3.11 | Browser, 1.00 |
| `types` | &FAF | &FAF |
| `start` | `new` | `new` |
| `save_leaf`, `save_type` | Page, &FAF | Page, &FAF |
| `viewport`, `formula_bar`, `address_bar` | 1 | 1 |
| `readout` | 560 | 560 |
| `urls` | 1 | 1 |
| `toolbar_items` | `ns_back ns_forward \| ns_reload ns_stop ns_home \| rs_zoomout rs_zoom100 rs_zoomin` | the same |
| `menu_names` | Navigate, History | Navigate, History, Debug |
| `menu_items` | `Back,Forward,Reload,Stop,-Home,-Find...` and `None` | `Back,Forward,Reload,Stop,-Home,-Find...`, `~No pages yet` and `~Starting` |
| exports | Text, &FFF, `txt` | none |
| `cell`, `cell_net` | 1, 1 | not set |
| `cell_own` | not set | 1: the hop makes the cell |
| `cell_env` | `NETSURF_RESOURCES=/app/Resources` and `TZ=UTC0` | not set |
| `zoom_keys`, `menu_context` | 1 | 1 |
| `menu_app` | not set | 1 |
| `print_button` | 0 | 0 |

`urls 1` makes the application single-instance. A second start sends `Message_URL` to the running copy and exits. With `print_button 0`, the shell prints through File > Print and Ctrl-P.

### 6.2 Files

| File | Use |
|---|---|
| `<Home>/Choices/NetSurf/Cookies` | NetSurf's cookies, outside a cell. Home is `ROSLIN_HOME`, else `HOME`, else `/tmp` |
| `<Home>/Choices/NetSurf/URLs` | NetSurf's URL database, outside a cell |
| `Resources/Choices` | NetSurf's options, read if present |
| `<ROSLIN_HOME>/Downloads/.part-<pid>-<id>` | A NetSurf download being fetched. Without `ROSLIN_HOME` the directory is `/tmp/Downloads` |
| `/tmp/Opened/<n>/<leaf>` | A copy of a file handed to a celled NetSurf engine with `openfd`, inside the cell |
| `/home/Choices/Browser/Cookies` | The Browser's cookies, in SQLite, mode 0600, seen by the engine as `/profile/Cookies`, its folder bound into the cell as the cell's own. Deleting it forgets them all |
| `/tmp/roslin-browser-log` | When present, turns on the Browser's logging |
| `/tmp/roslin-browser.log` | The engine's log, written only while logging |
| `/tmp/roslin-browser.err` | The engine's errors, always written, truncated when it passes 256 KB |
| `/tmp/roslin-browser-playback`, `/tmp/roslin-browser-playback.log` | When the first is present as the Browser starts, the playback record is written to the second (M11-R40), at most 4 MB |
| `/profile/InspectNext` | In the cookies' folder, for a moment: the next window is the one to inspect |
| `/tmp/roslin-browser.stat` | Written each second while logging: frames a second, frames shown, frames read back, the size, the GPU layer's state, and DMA-BUF or shared memory |
| `/tmp/roslin-browser-sink.log` | The sink's notes, written only while `/tmp/roslin-browser-log` exists |
| `/app/libgstroslinsink.so`, `/app/libgstv4l2codecs.so` | The sink, and on Arm the video decoders, as the cell sees them: `WPE` in the application |
| `/tmp/roslin-browser-<pid>-<id>-<leaf>` | A Browser download being fetched, in the cell's `/tmp` |

With `ROSLIN_WPE_TAG` set, the Browser's files are named `/tmp/roslin-browser-TAG.*`. The log, error and cookie files are opened with `O_NOFOLLOW` and mode 0600.

### 6.3 Environment variables

| Variable | Read by | Meaning |
|---|---|---|
| `NETSURF_RESOURCES` | NetSurf engine | The resources directory |
| `NETSURF_DEJAVU` | NetSurf engine | Load only the DejaVu faces |
| `NETSURF_MAIL` | NetSurf engine | The page is a mail message (see [3.1](#31-starting-the-netsurf-engine)) |
| `ROSLIN_RES` | NetSurf engine | Where the system's font set is, else `/res` |
| `ROSLIN_HOME`, `HOME` | NetSurf engine | `Choices` lies in `ROSLIN_HOME`, else `HOME`, else `/tmp`. `Downloads` lies in `ROSLIN_HOME`, else `/tmp` |
| `ROSLIN_GL_ROOT` | hop | The root to use |
| `ROSLIN_HOSTWEB` | hop | `off`: do not use the Mac's WebKit in QEMU on a Mac |
| `ROSLIN_WPE_TAG` | hop | A tag for a test engine's files and home |
| `ROSLIN_SOUNDD` | hop | soundd's socket, which the hop connects to for the sink |
| `ROSLIN_WPE_LOG` | Browser engine | A log file to append to when the hop gave no log descriptor |
| `ROSLIN_WPE_COOKIES` | Browser engine | The cookie file. The hop sets it for an untagged engine, and a test may set it for a tagged one |
| `ROSLIN_WPE_SHM` | Browser engine | Use no render node: WebKit draws on the processor |
| `ROSLIN_WPE_NOLAYER` | Browser engine | Ask for no GPU layer |
| `ROSLIN_WPE_FEATURES` | Browser engine | `name=0` or `name=1` turns WebKit features off or on |
| `ROSLIN_WPE_UA` | Browser engine | The user agent |
| `ROSLIN_WPE_NOSYNC`, `ROSLIN_WPE_NOCSS` | Browser engine | Leave out the scroll script or the style sheet |
| `ROSLIN_WPE_SCREEN` | Browser engine | `WxH`, the screen's size when the shell says none |
| `ROSLIN_WPE_VIDEOSTATS` | Browser engine | Add a script that reports video statistics |
| `ROSLIN_WPE_USERJS` | Browser engine | A file of script to add to every page |
| `ROSLIN_SOUNDD_BROKER` | roslinsink | In the browser's cell: the hop's socket, which answers with a connection to soundd |
| `ROSLIN_SOUNDD` | roslinsink | soundd's socket, where there is no broker |

The hop sets `ROSLIN_GST_DIR`, `ROSLIN_SOUNDD_BROKER`, `PATH`, `TMPDIR`, `HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME`, `XDG_RUNTIME_DIR`, `TZ`, `ROSLIN_WPE_ZONE`, `ROSLIN_WPE_STAT`, `ROSLIN_WPE_COOKIES`, `ROSLIN_WPE_LOG_FD`, `ROSLIN_WPE_ERR_FD` and `ROSLIN_WPE_PLAY_FD`.

The Browser engine sets these for WebKit:

| Variable | Value |
|---|---|
| `WAYLAND_DISPLAY`, `DISPLAY` | unset |
| `WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS` | 1 |
| `GIO_USE_PROXY_RESOLVER` | `dummy` |
| `GSETTINGS_BACKEND` | `memory` |
| `GST_PLUGIN_PATH` | `ROSLIN_GST_DIR` |
| `GST_PLUGIN_FEATURE_RANK` | `roslinsink:MAX`, and `NONE` for `alsasink`, `pulsesink`, `pipewiresink`, `jackaudiosink`, `oss4sink`, `osssink`, `av1dec`, `dav1ddec`, `avdec_av1` and `svtav1dec` |
| `GST_TRACERS` | `roslinmse` (see [5.6](#56-roslinsink)) |
| `TZDIR` | Its own directory of one zone file, when a time zone is chosen |
| `MESA_EXTENSION_OVERRIDE`, `ROSLIN_V4L2_SYSMEM`, `WEBKIT_GST_DISABLE_GL_SINK` | Where the kernel's display driver is `gravity` or `asahi`: M11-R37, M11-R39, and WebKit's GL video sink off |
| `WEBKIT_INSPECTOR_HTTP_SERVER` | `127.0.0.1` and a port, in a window to be inspected only |
| `WEBKIT_GST_USE_PLAYBIN3` | 1 |
| `WEBKIT_GST_ALLOW_PLAYBACK_OF_INVISIBLE_VIDEOS` | 1 |

### 6.4 Building NetSurf

`tools/build-netsurf.sh aarch64|x86_64 [host|deps|libs|engine|all|auto]` builds the NetSurf engine.

1. **host** builds bison 3.8.2 and nsgenbind for the build machine, in `out/hostns`, when they are missing. The `Makefile` runs it once, for both targets. The **libs**, **all** and **auto** steps run it first as well.
2. **deps** builds zlib 1.3.2, libpng 1.6.50, libjpeg-turbo 3.2.0, expat 2.7.3 and utf8proc 2.12.0, copies OpenSSL 3.6.4 built for musl, and builds curl 8.22.0, whose SHA-256 must be `f7ef3ae8a22e521f289803fe93543eb64c329b58aa73a9e224dfd915a2a5f4f7`. curl is built with OpenSSL and zlib, and with most protocols and optional libraries off. Its cookie engine stays on, because NetSurf sets `CURLOPT_COOKIE` on every fetch.
3. **libs** builds NetSurf's eleven libraries as static libraries: libwapcaplet, libparserutils, libhubbub, libdom, libcss, libnsgif, libnsbmp, libnsutils, libnspsl, libnslog and libsvgtiny.
4. **engine** copies NetSurf's tree once, copies `apps/netsurf/frontend` to `frontends/roslin` each time with `stb_truetype.h`, and runs NetSurf's make with `TARGET=roslin`. It copies the result, `nsroslin`, to `out/<t>/ns/Engine`.
5. **auto** builds the dependencies if libcurl is missing, the libraries if libsvgtiny is missing, and then always the engine.

The script reads its inputs from BOX and never writes to them. These variables choose them.

| Variable | Default | Meaning |
|---|---|---|
| `BOX` | `BOX` | BOX's tree |
| `NETSURF` | `$BOX/src/third_party/NetSurf` | NetSurf's source clones |
| `SRC` | `$BOX/src/third_party/macos-deps/src` | The tarballs of zlib, libpng, libjpeg-turbo, expat, utf8proc and bison |
| `OSSL` | BOX's cache for the target, `openssl-musl` | OpenSSL 3.6.4, built static for `<t>-linux-musl` |
| `CURLTAR` | `$BOX/caches/shared/curl-8.22.0.tar.xz` | curl's tarball |
| `NS_JOBS` | the number of processors | The `-j` given to make for each tree |

The output is `out/<t>/ns`, which holds `sysroot/` (the libraries), `ws/` (the trees built) and `Engine` (the program). `out/hostns` holds the build machine's own tools. Before each step the script runs `tools/ns-paths.sh`, which rewrites paths left in pkg-config files and in bison by an `out` copied from another checkout.

The compilers are wrappers over `zig cc -target <t>-linux-musl`. The C compiler's wrapper drops NetSurf's `-Wl,--trace`, which zig's linker rejects. The front end's `Makefile` links the engine static and stripped. NetSurf's feature switches are as follows.

- On: Duktape (JavaScript), NetSurf's own SVG, curl, OpenSSL and the iconv plug.
- Off: RISC OS sprites, RSVG, Haru PDF, WebP, JPEG XL, video and the file-system backing store.

The built-in log filter is `level:ERROR`, so only errors are logged.

The `Makefile` assembles `!NetSurf` from NetSurf's RISC OS sprites, its GTK front end's resources and the built `Messages`. It carries no fonts. The engine finds its 24 faces by their names in the `Catalogue` of the system's font set: Homerton, Trinity and Corpus, which `ro2ttf` makes from the desktop's ROM fonts, and DejaVu Sans, Serif and Sans Mono, each in four styles.

### 6.5 Building the Browser

`tools/build-wpe-engine.sh [OUT [ARCH]]` builds the engine, its GStreamer plugins and the hop with zig 0.15 against a sysroot. OUT defaults to `out/x86_64/browser` and ARCH to `x86_64`. The sysroot is made once, in `out/wpe-sysroot` or `out/wpe-sysroot-aarch64`, from Debian `-dev` packages and from the shared libraries in the root's tarball. The script stops with an error when zig, a package or the root's tarball is missing.

| Output | Target |
|---|---|
| `wpe-engine` | `ARCH-linux-gnu.2.38`, linked against the root's shared libraries |
| `libgstroslinsink.so` | A shared GStreamer plugin for the same target |
| `libgstv4l2codecs.so` | For aarch64 only: GStreamer's V4L2 decoders with `apps/browser/v4l2codecs/patches`, which is taken before the root's own |
| `hop` | `ARCH-linux-musl`, static |

These variables choose the script's inputs.

| Variable | Default | Meaning |
|---|---|---|
| `ROSLIN_BOX_CACHES` | `BOX/caches` | BOX's caches, which hold the amd64 root's tarball `pc/wpe/wpe-root-amd64.tar` and the Debian packages in `pc/wpe/debs/<debian arch>` |
| `ROSLIN_GL_ROOT` | the amd64 tarball above | The x86-64 root's tarball |
| `ROSLIN_WPE_ARM64` | `out/wpe-arm64/wpe-root-arm64.tar` | The arm64 root's tarball, made by `tools/mkwpe-root.py --arch arm64` |
| `ZIG` | `$HOME/zig015/zig` | zig 0.15. The links go through `tools/zigwrap/zig`, which adds a build ID and splits off the debugging data |
| `GLIBC` | `2.38` | The glibc version the engine and the sink are linked for |
| `PSYS` | the presenter's sysroot in BOX's tool chain | Further headers for the engine |

At build time `ROSLIN_GL_ROOT` names the root's tarball. At run time the hop reads the same variable as the root's directory (see [6.3](#63-environment-variables)).

The sysroot is complete when it holds the file `.whole`. The libraries linked against are WPEWebKit-2.0, GLib, GObject, GIO, GModule, libsoup 3, GStreamer, its base and audio libraries, xkbcommon, GBM, EGL, GLESv2 and libdrm.

The x86-64 engine is always built. The aarch64 engine is built only when the arm64 root tarball exists. Without it, the Arm `!Browser` holds only the hop, which answers that WebKit is not here.

### 6.6 Building !PDF

`apps/pdf/pdf.mk`, included by the `Makefile`, builds the front end, runs `cargo build --release` in `src/pdfview` for the host and for `<t>-unknown-linux-musl`, and puts the application together. `tools/pdf-parts.py` draws the toolbar's pictures, `tools/crate-notices.py` writes `NOTICES`, BOX's `mksprites.py` draws the sprites, and `tools/appicons.py` adds the vector icon. The same file stages BOX's core into `out/gen/rospdf-core-<t>`, builds it as `out/<t>/rospdf/librospdf_core.a`, and links `roslin-ipp` with it, 32-bit clean.

## 7. Errors and limits

### 7.1 Errors

| Where | Condition | What happens |
|---|---|---|
| NetSurf | A navigation error | `note` with NetSurf's message |
| NetSurf | Text that is not an address | `note X is not an address NetSurf knows.` |
| NetSurf | A page asks to launch an address | `note NetSurf cannot open URL here.` |
| NetSurf | `openfd` cannot be copied | `note LEAF could not be opened.` |
| NetSurf | Nothing to save, or a save fails | `error There is no page to save.`, `error The page could not be saved to PATH.` |
| NetSurf | Nothing to print, or a paper under 100 OS units | `error There is no page to print.` |
| NetSurf | Downloads cannot be held | `error The download cannot be held in DIR.` |
| NetSurf | A download cannot be written or placed | `jobfail`, or `error PATH could not be written.`, and the record is reaped |
| hop | The Mac's WebKit does not answer | `note The Mac's WebKit did not answer: this machine's browser has no engine.` |
| NetSurf | No fonts | `netsurf: no fonts in DIR` on standard error, and the engine carries on |
| NetSurf | `netsurf_register()` or `netsurf_init()` fails | A message on standard error, and exit status 1 |
| hop | Cannot find itself, no WebKit, no `/dev` in the root, no engine, chroot refused, `fexecve()` fails | `nothing()`: an empty engine with a `note` |
| Browser | The display does not connect, or there is no view | A `hello` that gives the reason, and exit status 1 |
| Browser | A load fails | `readout URI could not be fetched: MSG`, and WebKit's error page |
| Browser | A download fails | `readout The download failed: MSG` |
| Browser | Nothing to save, or a save fails | `note There is no page to save.`, `note The page could not be saved as PATH.` |
| Browser | A download cannot be copied to its place | `readout PATH could not be written` |
| Browser | Printing fails | `error The printer's page is too small.`, `error There is no room to print the page.`, `error The page could not be drawn for printing: MSG` |
| Browser | A GPU step fails | Logged only, and frames are copied into the page |
| Browser | Hang-up or error on descriptor 3 | The engine quits |
| roslinsink | No soundd, or soundd has gone | It plays to nobody at real-time pace |
| roslinsink | The memfd, `ftruncate()` or `mmap()` fails | Prepare fails |
| roslinmse | MP4 media before its initialisation segment | The page's source buffer and video element get an error |

`!PDF` puts each of these in an error box titled "Message from PDF".

| When | What it says or does |
|---|---|
| The file is no PDF, or is damaged | It says so, and opens no window |
| The document is locked with a password | It says so, and opens no window |
| The file cannot be read | It gives the reason |
| 8 documents are open | It asks for one to be closed first |
| The engine ends | It says that something in the document could not be shown, and closes that window |

### 7.2 Limits

| Limit | Value |
|---|---|
| Page memory | 96 MB |
| NetSurf input line | 64 KB |
| NetSurf descriptors queued | 16, at most 4 a message |
| Browser input buffer | 64 KB |
| Browser descriptors kept | 2, the GPU layer's block and wake. Others are closed |
| Line to the shell | about 4200 bytes. The shell drops engine lines over 1 MB |
| Initial window | 1000 x 700 pixels |
| NetSurf printed pages | 500 |
| NetSurf printed picture | 4000 x 4000 pixels |
| Points in a printed path | 254 |
| Glyph cache | 8192 buckets |
| Glyph size | 1 to 400 pixels |
| NetSurf select list | 40 options |
| NetSurf History | 12 entries |
| Browser History | 10 back and 6 forward, titles of 40 characters |
| Browser find | 1000 matches |
| GPU buffers | 3 |
| GPU layer block | 4096 bytes |
| Frame counter | 28 bits |
| Wait for a shown frame | 100 ms, or 16 ms while stalled |
| Late `shown` | 250 ms |
| Unanswered download | 300 s in both engines |
| Download message held | 3 s (NetSurf) |
| Double click | 500 ms and 8 pixels (NetSurf), 500 ms and 4 pixels (Browser) |
| Drag threshold | 5 pixels (NetSurf) |
| Sink ring | 16384 frames, about a third of a second at 48 kHz |
| Sink stall | 500 ms |
| Error file | 40 lines a minute, 60 a frame from the page's scripts, 256 KB |
| `/var/tmp` in the root | 2 GB |
| Cell `/tmp` | 256 MB |
| `!PDF` documents open at once | 8 |
| `!PDF` scale | 10% to 400%, and less for a very large page |
| `!PDF` picture | 96 MB |
| `!Browser` playback record | 4 MB in its file, about 1 MB in the window |
| Tag | under 24 characters |

## 8. Verification

| Test | What it checks |
|---|---|
| `rosappstest`, suite `rosapps-netsurf` | On an Arm box, against the test's own web server: the application and its fonts; start from `!Run`; `Alias$URLOpen_http`; the home page; Back shaded; following a link; the link in the status line; the hand pointer; Back and Forward; the zoom buttons; `target=_blank` opening a second document that saves its own page; the context menu's shading over a link and a picture; Copy link; Save link; Open in new window; Save image as PNG and as a sprite; File > Save; Export Text; a word selected by double-click; Ctrl-F; a typed address; History; forms and the caret; printing; and the engine's cell, read through `/proc` |
| `tests/rosappstest_netsurf_review.inc` | A download saved to a directory that does not exist removes its `.part` file, and the engine then loads another page |
| `tests/nstlsd.c`, `tests/nstls-certs.sh` | An HTTPS server over the engine's OpenSSL. An unsigned certificate gives NetSurf's privacy error page |
| `rosappstest`, suite `ports-browser` | On an Arm box with the `boxwpe` disc attached: a page drawn by WebKit, the link's address in the status line, following a link, Back, Copy link read back, Ctrl-F, a long page printed to PDF as at least three A4 sheets that each hold WebKit's picture of its part, and `Message_Quit` |
| `tests/rosappstest_browser_review.inc` | A title of 60 three-byte CJK characters in History; the capabilities and status of the engine and WebKit's processes |
| `tests/rosappstest_browser_sound.inc` | A stand-in soundd that takes the ring and never reads. The page's sound must keep the clock's pace |
| `rosappstest`, suite `ports-browsermedia` (`tests/rosappstest_browser_media.inc`, `tests/browser-media/`) | A page that looks for the browser's own scripts, their handler and changed built-ins, in itself and in a frame, and finds none (M11-R41). Media source buffers fed by the test's own page, muted but for the first case, in VP9 and in H.264, each with an Opus track: a page opened by its address starts its film with sound (M11-R36); a segment before its initialisation segment is an error (M11-R35) and a film then plays; an advert and then a film of another size, five times; a stall and more data; a seek forward and back; every picture painted into a canvas, with the right colours (M11-R39); a web page, subtitles, XML, a PDF, plain text and an empty file each give an error, and a film then plays (M11-R42); 92 s of film loaded in small parts and played past a minute; five changes of size inside one source buffer, with the pictures counted (M11-R43) |
| `tests/pdftest.cpp`, suite `pdftest` | The toolbar's arithmetic; then `!PDF` used by the pointer and the keys: every button, its fields, the menus in step, finding, turning, windows from 600 to 2300 OS units wide, a copy saved, a print job, several documents, what is no PDF, an engine killed, and seven themes. It also runs on the Mac |
| `rosappstest`, suite `ports-pdf` | The program in a box, from the filer. Two PDFs of 3 and 2 pages, each page a band over a bar whose length depends on the page number. `!PDF` starts from the filer, opens a PDF in its own window, turns pages with `n` and `p` (checked by the bar's length), takes a second PDF dropped on its icon, and ends on `Message_Quit` |
| `tests/wpeprobe.c` | Runs the Browser engine with no shell or wimpd, binds a 1000 x 700 page, refuses the GPU layer, and writes the page to a PPM file |
| `tests/uitest.c` | Synthetic input through uinput, for machines whose wimpd has no `--control` |
| `tests/zonetest.c` | The names and rules of the time zones that the hop gives the engine |
| `tests/mailhtmltest`, suite `mail-html` | The engine as `!Postbag` runs it: a message's page that tries to reach out, with a listener that must hear nothing |
| `tests/browser-trial/` | Media trial pages: MSE clips in VP9 and a video-site trial |

The three `rosappstest` suites are listed in `tests/suites.tab`. They run the parts `netsurf`, `browser` and `pdf` of `tests/rosappstest.cpp`, and the `pdf` part is in `tests/rosappstest_pdf.inc`. The suites are run by the runners that [build and test](../key/K20-build-test.md) describes.

## 9. Known limitations

- NetSurf does not kern text. The TrueType faces carry no kerning, and the layout does not apply any.
- NetSurf has no file upload fields.
- In a cell, a NetSurf download lives in the cell's `/tmp` until a place is chosen.
- NetSurf prints by reformatting the live window's content to the paper width and then back, because HTML content cannot be cloned. Pictures are left out when the page memory has no room for them.
- WebKit's own sandbox is disabled. Its processes are confined by the engine's cell and share it: a page's process can reach what the engine's cell can, the cookies' folder among it.
- On a QEMU box, the hop hides `/dev/dri`, so WebKit draws on the processor into shared memory.
- The software AV1 decoders are ranked off. On a GPU without AV1 decoding, sites fall back to VP9 or H.264.
- Muted videos scrolled out of sight go on decoding, because invisible playback is allowed.
- The Arm `!Browser` has an engine only when the arm64 root tarball existed at build time.
- `!Browser` has no Export Text. It always shows the default pointer for a cursor that WebKit gives as an image.
- `!PDF` does not copy text, follow links, show a contents list, fill in forms or open a locked document. It prints whole documents only, and finds only text whose characters are in Latin-1. Its page is drawn at two OS units to a pixel, whatever the screen's density.
- The two web engines give JSON downloads different file types: &F83 in NetSurf and &F13 in the Browser.
- The two web browsers do not run on the Mac host build, because their engines are Linux programs. `!PDF` does.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), for the engine rule (HLD-R17) and cells (HLD-R23).
- [The glossary](../glossary.md).
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md), for the shell, the engine link and the page buffer.
- [wimpd, the window server](../key/K01-wimpd.md), for `WD_GPU_LAYER`.
- [The Wimp protocol](../key/K02-wimp-protocol.md), for the GPU layer's block.
- [The presenter and the displays](../key/K11-presenter-display.md), for GPU layers on the screen.
- [roslin-init and the machine](../key/K12-init.md), for the Mesa root's binds.
- [Sound](../key/K16-sound.md), for soundd and the ASND ring.
- [netd and networking](../key/K17-netd.md), for a cell's network and `roslin-fetch` and `roslin-tls`.
- [Printing](../key/K19-printing.md), for the print path and `roslin-ipp`.
- [Declaritive: declared windows](../key/K13-declaritive.md), for the save and question boxes.
- [Graphics: the look](../key/K10-gfx-look.md), for the ROM fonts and the vector icons.
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md), for `roslin-ipp`'s low memory.
- [Build, packaging and test system](../key/K20-build-test.md), for the build and the test runners.
- [Network settings and the Keyring](M03-network-keyring.md), which reuses the NetSurf sysroot.
- [The game pane](M07-gamepane.md) and [Games and scene presenters](M15-games-scenes.md), the other users of GPU layers and engines.
- [Shared libraries](M16-shared-libraries.md), for cells.

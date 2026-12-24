# Web and documents

## Introduction and Overview

ROSLIN has three viewers for web pages and documents:

- `!NetSurf`, a web browser built on the core of NetSurf 3.11, with ROSLIN's own small front end;
- `!Browser`, a second web browser that uses WPE WebKit 2.54 as an engine (WPE WebKit is the edition of WebKit that draws through a platform library supplied by its host);
- `!PDF`, BOX's ROSPDF viewer, a Wimp program built as a 32-bit-clean process with its PDF renderer linked in.

`!NetSurf` and `!Browser` are ROSAPPS applications. Their `!RunImage` is the ROSAPPS shell, which owns the window, the scroll bars, the toolbar, the address field, the status line, the menus, the save boxes and print jobs. The shell starts one engine process for each document window and speaks the engine protocol to it (see the chapter *ROSAPPS applications*). `!PDF` is an ordinary Wimp program that makes its calls through libriscos's register layer.

`!Browser` is the desktop's web browser. After the boot, HTML files and `http`, `https` and `file` addresses open in it.

```mermaid
flowchart TD
    Shell[ROSAPPS shell]
    NS[NetSurf engine in a cell]
    Hop[Browser hop]
    WPE[wpe-engine]
    WK[WebKit processes]
    Wimpd[wimpd]
    Shell -->|lines, page| NS
    Shell -->|lines, page| Hop
    Hop --> WPE
    WPE --> WK
    WPE -->|GPU frames| Wimpd
```

*The two web engines under the shell*

## Technical details

### !NetSurf

The NetSurf engine reads untrusted pages, so its application runs it in a cell (`cell 1` and `cell_net 1` in its `AppConfig`), with the application directory at `/app`, the system's font set read-only at `/res/Fonts`, its own `/tmp` and a network. Files reach it as descriptors: `openfd LEAF`, `savefd LEAF`, `exportfd txt LEAF` and `savedfd ID LEAF`. It draws its pages into the page memory itself, and measures and paints text with stb_truetype, in the font set's Homerton, Trinity and Corpus, found by their RISC OS names in its `Catalogue`, with DejaVu for characters they lack.

### !Browser

`!Browser`'s `Engine-<cpu>` is a launcher, the *hop*, which runs `WPE/wpe-engine` in a cell whose root is the Mesa root (the glibc root at `/roslin/gl` that holds WebKit, GStreamer and Mesa). The engine and every WebKit process run as the cell's user, with no capability, and cannot see Home. Instead, a page the user opens has its folder granted read-only at `/granted/N`, and a save or a download is a file the shell creates and hands over (`savefd`, `savedfd`), as for `!NetSurf`'s engine. Its AppConfig has `cell_own 1`, so the engine makes its own cell, and the shell finds it as the hop's one child to grant to it. The cookies are kept in Home's `Choices.Browser`, the only folder of Home the cell sees. `wpe-engine` is ROSLIN's own WPE platform over WebKit. It asks for a GPU layer with `gpu 3 W H FOURCC STRIDE OFFSET MODHI MODLO` and three DMA-BUF descriptors, and wimpd's presenter shows its frames over the page. Web media plays through `roslinsink`, a GStreamer audio sink that writes an ASND ring for soundd.

| `roslinsink` | Value |
|---|---|
| Element name | `roslinsink` |
| Plugin file | `libgstroslinsink.so`, from `GST_PLUGIN_PATH=/app` (the cell's view of `!Browser.WPE`) |
| soundd | A connection the hop makes and hands over, asked at `ROSLIN_SOUNDD_BROKER`; the cell sees no soundd socket |
| Rank | `GST_RANK_PRIMARY + 100` |
| Caps | `audio/x-raw`, S16LE, interleaved, 2 channels, 8000 to 96000 Hz |

### The web engines' lines

Both engines take these lines from the shell, in addition to the common ones:

| Line | Meaning |
|---|---|
| `new` | Go to the home page |
| `open URL\|PATH` | Show an address or a file |
| `set TEXT` | The address field's Return |
| `action NAME` | `ns_back`, `ns_forward`, `ns_reload`, `ns_stop`, `ns_home`, `rs_cut`, `rs_copy`, `rs_paste`, `rs_selectall`, and in the Browser `rs_zoomin`, `rs_zoomout`, `rs_zoom100` |
| `menu 1 I` | The Edit menu: 2 cut, 3 copy, 4 paste, 5 select all; the Browser also takes 0 undo and 1 redo |
| `menu 3 I` | The Navigate menu: 0 Back, 1 Forward, 2 Reload, 3 Stop, 4 Home, 5 Find |
| `menu 4 I` | The History menu's entry `I` |
| `menuat X Y` | MENU over the view |
| `popupchose ID N` | Item `N` of the engine's own menu |
| `answer find TEXT` | The answer to the find question |

They send `hello`, the page state (`title`, `extent`, `doc`, `cell`, `readout`, `scrollto`, `shaded`, `caret`, `pointershape`, `setmenu 4`), `damage`, `openwindow URL` (a new document on that address), `note`, `error`, `saved`, `savefor ID|TYPE|LEAF` for a download, the job lines for a download's progress, `popup` for the context menu, the clipboard lines, `ask find|Find|PROMPT|TEXT`, and the printing lines.

`!NetSurf` and `!Browser` have `urls 1`, so they accept Message_URL and keep one copy running. A second copy started without an address opens a new window in the first.

### File types of downloads

| MIME type | `!NetSurf` | `!Browser` |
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

NetSurf matches each MIME type by its prefix. The Browser matches exactly, then looks for a `.zip` or `.pdf` extension. A download with a bare leaf name is saved in the Downloads folder.

### !PDF

`!PDF` is BOX's viewer and BOX's ROSPDF module compiled together into one Linux program. The Rust PDF core over hayro is staged as a static library. A panic in it returns error &C8404, `ROSPDF failed: ` and the panic's text, and the document the call named is released.

The viewer puts an icon on the icon bar with a Quit menu, and opens a window for each document, up to 8 (a ninth gives error &C8415). Each window has a toolbar with Previous, Next, Back, the page number, a search field and Find.

| Key | Action |
|---|---|
| `j`, `k`, Down, Up | Scroll half a window |
| `n`, `p`, Page Down, Page Up | Turn the page |
| `+`, `-` | Zoom |
| `b`, Backspace | Back |
| `f`, Ctrl-F | Put the caret in the search field |
| Escape | Close the window |

Files are opened by Message_DataLoad, by Message_DataOpen for type &ADF, and from the command line.

## The SWIs

The ROSPDF SWIs are registered in `!PDF`'s own process at start-up, and no other program has them.

### `ROSPDF_Version` (&C8400)

**On exit**

| R0 | Version |
|---|---|

### `ROSPDF_Open` (&C8401)

**On entry**

| R0 | Pointer to the file's path |
|---|---|

**On exit**

| R0 | Handle |
|---|---|

### `ROSPDF_Close` (&C8402)

**On entry**

| R0 | Handle |
|---|---|

### `ROSPDF_Info` (&C8403)

**On entry**

| R0 | Handle |
|---|---|

**On exit**

| R1 | Number of pages |
|---|---|
| R2 | Current page |
| R3 | Page width in points |
| R4 | Page height in points |

### `ROSPDF_GotoPage` (&C8404)

**On entry**

| R0 | Handle |
|---|---|
| R1 | Page |

### `ROSPDF_RenderWindow` (&C8405)

**On entry**

| R0 | Handle |
|---|---|
| R1 | Pointer to a sprite area |
| R2 | Pointer to the sprite's name |
| R3 | Page |
| R4, R5 | x and y |
| R6, R7 | Width and height |
| R8 | Scale in thousandths |

**Use**

Draws the page into a 32 bpp sprite at the screen's resolution.

### `ROSPDF_Find` (&C8406)

**On entry**

| R0 | Handle |
|---|---|
| R1 | Pointer to the text |
| R2 | Page |
| R3 | Index |

**On exit**

| R0 | Page, or 0 if not found |
|---|---|
| R1 | Index |
| R2 to R5 | The box found, in millipoints, y downwards |

`!PDF` also answers OS_GetEnv (R0 the command line from `/proc/self/cmdline`, R1 &80000000, R2 a start time of zeros) and OS_Exit (R2 the exit status) itself.

## Variables

### `Alias$URLOpen_http`

**Value**

A command that runs `!Browser`'s or `!NetSurf`'s `!Run`, and the same for `Alias$URLOpen_https`, `Alias$URLOpen_file` and `Alias$@RunType_FAF`.

**Use**

Set by `!Browser`'s `!Boot` and `!Run`, so that addresses and HTML files open in `!Browser`. `!NetSurf`'s `!Boot` claims none of them, but running `!NetSurf` makes them its own until the next boot. Both applications set `File$Type_FAF` to `HTML`.

### `NetSurf$Dir`

**Value**

The `!NetSurf` application directory, and `Browser$Dir` likewise for `!Browser`.

**Use**

Set by each application's `!Boot` and `!Run`.

## Application notes

### Opening an address from a program

`!NetSurf` and `!Browser` accept Message_URL (&4AF80) with the address in the message. The indirect form is ignored. A ROSAPPS engine opens a page in a new window of its own application with `openwindow URL`, when its application has `urls 1`.

See also: M11 of ROSLINSPEC; the chapter *ROSAPPS applications*.

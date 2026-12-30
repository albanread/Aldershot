# Web and documents

## Introduction and Overview

ROSLIN has three viewers for web pages and documents:

- `!NetSurf`, a web browser built on the core of NetSurf 3.11, with ROSLIN's own small front end;
- `!Browser`, a second web browser that uses WPE WebKit 2.54 as an engine (WPE WebKit is the edition of WebKit that draws through a platform library supplied by its host);
- `!PDF`, a viewer for PDF documents, whose window is ROSLIN's own and whose pages are drawn by an engine process for each document.

`!NetSurf` and `!Browser` are ROSAPPS applications. Their `!RunImage` is the ROSAPPS shell, which owns the window, the scroll bars, the toolbar, the address field, the status line, the menus, the save boxes and print jobs. The shell starts one engine process for each document window and speaks the engine protocol to it (see the chapter *ROSAPPS applications*). `!PDF` is a Declaritive program that starts its engines itself, over the same engine link.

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

The menu that MENU opens over a page is the engine's own, and ends with App, which leads to the window's own menu (`menu_app 1` in the AppConfig). The Debug menu has WebKit's Web Inspector, a reload without the cache, switches for JavaScript, pictures and WebGL, and the console and the playback record to save. Pages are told the time zone chosen in !Network. `!NetSurf`'s engine is given UTC.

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
| `menu 5 I` | The Browser's Debug menu's entry `I` |
| `menuat X Y` | MENU over the view |
| `popupchose ID N` | Item `N` of the engine's own menu |
| `answer find TEXT` | The answer to the find question |

They send `hello`, the page state (`title`, `extent`, `doc`, `cell`, `readout`, `scrollto`, `shaded`, `caret`, `pointershape`, `setmenu 4`, and in the Browser `setmenu 5`), `damage`, `openwindow URL` (a new document on that address), `note`, `error`, `saved`, `savefor ID|TYPE|LEAF` for a download, the job lines for a download's progress, `popup` for the context menu, the clipboard lines, `ask find|Find|PROMPT|TEXT`, and the printing lines.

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

`!PDF` is a Declaritive program. Its front end owns the windows, the toolbar, the menus, the keys, the save box and the print box. For each document it starts an engine, `!PDF/Engine`, which reads the document and draws one page at a time with hayro, a PDF renderer in Rust. `docs/PDF.md` is its design.

The engine runs in a cell with no network, no Home and no files, and is given the document as an open descriptor and not as a name. A document that harms its engine therefore closes its own window, with a message, and the other documents stay open. A page that cannot be drawn is blank, and the foot of the window says so.

`!PDF` opens a window for each document, up to 8. A document that is already open is brought to the front. Files are opened by Message_DataLoad, by Message_DataOpen for type &ADF, from the command line and by a second start of the program.

The toolbar has open, save a copy and print; the first page, the page before, the page's number, the next page, the last page and back; smaller, the scale, larger, fit the width and fit the page; turn; and the words to find, with find next. In a narrow window it has fewer buttons, and the menu always has every action. The scale is from 10% to 400%, and less for a very large page. Printing sends the whole document to the print queue.

| Key | Action |
|---|---|
| Page Down, `n` | The next page |
| Page Up, `p` | The page before |
| Ctrl-Home, Ctrl-End | The first and the last page |
| Space | On by a window, then to the next page; with Shift, back |
| Down, `j`, and Up, `k` | Half a window down or up |
| Left, Right | Half a window across |
| Home, End | The top and the foot of the page |
| Backspace, `b` | Back to the place before |
| `+`, `-`, `0` | Larger, smaller, 100% |
| `w`, `a` | Fit the width, fit the page |
| `r`, `l` | Turn to the right, to the left |
| F4, Ctrl-F, `f` | Put the caret in the Find field |
| Ctrl-G | Find the next place |
| Ctrl-O | Open another document |
| F3 | Save a copy |
| Ctrl-P, Print | Print |
| F1 | The manual |
| Escape, Ctrl-F2 | Close the document; Escape in a field returns to the page |

### !PDF's engine lines

The lines are carried by the engine's descriptor 3 and the picture is on descriptor 4, as for a ROSAPPS engine. A scale is in thousandths of a pixel to a point, and 1250 is 100%. A turn is the number of quarter turns to the right. Boxes are in thousandths of a point, from the top left of the page as it is stored.

| To the engine | Meaning |
|---|---|
| `openfd NAME` | Read the document on the descriptor that comes with the line |
| `page W H PPMM OFFSET` | The picture to draw in |
| `show PAGE SCALE TURN` | Draw this page |
| `find PAGE TEXT` | Look for the text from this page on, and round to it again |
| `unfind` | Remove the mark round the place found |
| `shown`, `quit` | As for every engine |

| From the engine | Meaning |
|---|---|
| `sizes W H N` | The next N pages are this size, in thousandths of a point |
| `open N` | The document has N pages |
| `refused locked`, `refused damaged` | The document cannot be read |
| `drawn PAGE` | The page is in the picture |
| `sorry PAGE` | The page could not be drawn, and is blank |
| `hit PAGE X0 Y0 X1 Y1` | The text is here |
| `nohit` | The text is not in the document |
| `damage X0 Y0 X1 Y1` | The part of the picture that has changed |

## Variables

### `Alias$URLOpen_http`

**Value**

A command that runs `!Browser`'s or `!NetSurf`'s `!Run`, and the same for `Alias$URLOpen_https`, `Alias$URLOpen_file` and `Alias$@RunType_FAF`.

**Use**

Set by `!Browser`'s `!Boot` and `!Run`, so that addresses and HTML files open in `!Browser`. `!NetSurf`'s `!Boot` claims none of them, but running `!NetSurf` makes them its own until the next boot. Both applications set `File$Type_FAF` to `HTML`.

### `PDF$Dir`

**Value**

The `!PDF` application directory.

**Use**

Set by `!PDF`'s `!Boot` and `!Run`, which also set `File$Type_ADF` to `PDF` and `Alias$@RunType_ADF` to run `!PDF`.

### `NetSurf$Dir`

**Value**

The `!NetSurf` application directory, and `Browser$Dir` likewise for `!Browser`.

**Use**

Set by each application's `!Boot` and `!Run`.

## Application notes

### Opening an address from a program

`!NetSurf` and `!Browser` accept Message_URL (&4AF80) with the address in the message. The indirect form is ignored. A ROSAPPS engine opens a page in a new window of its own application with `openwindow URL`, when its application has `urls 1`.

See also: M11 of ROSLINSPEC; the chapter *ROSAPPS applications*.

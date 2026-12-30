# ROSAPPS engines

## Introduction and Overview

Each ROSAPPS application has its own engine, a Rust crate in the BOX ROSAPPS workspace. Every engine speaks the common lines given in the chapter *ROSAPPS applications*. This chapter describes, for each application, what its engine is built on, how its picture is drawn, and the lines it takes and sends beyond or in place of the common ones. It then explains Acorn OLE editing, by which one application's document holds a part that another application edits.

The lines here are those named in each engine's `main.rs` header comment. Those headers list the lines that matter to the engine, but an engine may also handle common lines that its header does not name.

## Technical details

### The applications

| Application | Engine crate | Built on | Picture |
|---|---|---|---|
| `!Scribe` | `scribe-engine` | WordCraft | Pages one under another |
| `!Trace` | `trace-engine` | VectorCraft | A viewport over the artboard, with rulers |
| `!Palette` | `palette-engine` | PhotoCraft | The picture on the desk |
| `!Canvas` | `canvas-engine` | PhotoCraft's brushes | The painting on the desk |
| `!Folio` | `folio-engine` | PDFCraft | Pages one under another |
| `!Ledger` | `ledger-engine` | gridcraft | A viewport pinned to the window |
| `!Present` | `present-engine` | DeckCraft | Slides one under another |
| `!Draft` | `draft-engine` | `rosdiagram` (selkie) | None: the window is ROSLIN's own program (`apps/draft`), which runs the engine for the diagrams it cannot draw and for exports |
| `!Workflows` | `draft-engine` | `rosdiagram` (selkie) | Pages, source, or both side by side |
| `!FloorPlan` | `floorplan-engine` | CADCraft | A sheet of paper |
| `!Publish` | `publish-engine` | DesignCraft | A viewport pinned to the window |
| `!Studio` | `studio-engine` | SoundCraft | A viewport over the timeline |
| `!Movies` | `movies-engine` | `libs/movie` | A viewport: the viewer and the lanes |
| `!Code` | `code-engine` | its own rope and language servers | A viewport with tabs |
| `!DataExplorer` | `dataexplorer-engine` | `rosapps_db` | Tables |
| `!Metropole` | `micropolis-engine` | the Micropolis simulation | A tile map |
| `!Tower` | `tower-engine` | the tower simulation | A tower drawn by the shell |
| `!Shell` | `stub-engine` | nothing | A page with a millimetre grid |

An engine whose picture is a *viewport* draws only what the window shows. The shell binds the page pinned to the window's visible area (`ROSAPPS_PINNED`), sends `view X Y` as the window scrolls, and scrolls the window over the size the engine gives with `extent W H`. Such an application has `viewport 1` in `AppConfig`.

The other engines draw the whole document, and the shell binds a page of that size at the zoom.

### Pointer coordinates

The pointer lines `press`, `drag`, `release`, `dclick` and `pointer` carry pixels of the picture the engine was bound to: the page's pixels for a page engine, and the view's pixels for a viewport engine. `M` is the modifier mask, Shift 1, Ctrl 2, Alt 4 and ADJUST 8, in every engine.

### Acorn OLE editing

Acorn OLE lets one application ask another to edit part of its document, such as a picture in a text, and receive the edited file back. The engine decides what is to be edited, and the shell carries out the protocol with the other task.

The ROSAPPS engines use it for these parts:

| Engine | Part | Line sent | Edited by |
|---|---|---|---|
| `!Scribe`, `!Present` | A chart's data | `oleedit DFE\|Chart data` | `!Ledger` |
| `!Scribe`, `!Present` | A picture | `oleedit B60\|Picture\|PROG` | `!Palette` or `!Canvas`, as `PROG` names |
| `!Scribe`, `!Present` | A drawing | `oleedit AAD\|Drawing` | `!Trace` |
| `!Publish` | A chart's data or a drawing | `oleedit TYPE\|KIND` | As above |

The servers are found through system variables that each application's `!Boot` sets:

```
Set OLEServer$Type_DFE -N Ledger -R /<Ledger$Dir>
Set OLEServer$Type_B60 -N Palette -R /<Palette$Dir>
Set OLEServer$Type_C85 -N Palette -R /<Palette$Dir>
Set OLEServer$Type_AAD -N Trace -R /<Trace$Dir>
```

`!Canvas` lists &B60 in `ole_types`, so that it answers for a picture when the client names it.

The client's side is as follows:

1. The engine sends `oleedit TYPE|KIND|PROG`. The shell makes a handle from the low byte of its task handle and the time in centiseconds, and a scrap file under `<Wimp$ScrapDir>/ROSAppsOLE/`, or `Scrap/ROSAppsOLE` in the home folder when `Wimp$ScrapDir` is unset. It sends `olewrite H PATH`.
2. The engine writes the part to the file and sends `oleopen H`. The shell sets the file's type and broadcasts Message_OLEOpenSession (&80E21) as a recorded message. Its first field holds the shell's name, followed by `>PROG` when a program was named.
3. The shell offers the session again every 2 s until a server takes it. After the first unanswered offer it starts a server once, with `Filer_Run <PROG$Dir>` when the engine named a program, or otherwise with the `-R` command of `OLEServer$Type_XXX`. It gives up after 3 minutes.
4. Message_OLEOpenSessionAck (&80E22) records the server. Each Message_OLEFileChanged (&80E1E) from the server makes the shell send `oleread H PATH`, and the engine reads the part back. Message_OLECloseSession (&80E23) makes it send `oleclosed H` and delete the scrap file.
5. An engine that is asked to edit a part already being edited sends `oleshow H`, and the shell brings the server's window forward by sending Message_OLEOpenSession again.

On the server's side, the shell answers Message_OLEOpenSession for a type it opens or lists in `ole_types`, when the message names it, or, if the message names no program, when `OLEServer$Type_XXX` names it. It acknowledges with Message_OLEOpenSessionAck and opens the file in its untouched first window or a new one, titled `<Kind> from <client>`. 0.8 s after the last change it saves the document back to the file, waits up to 10 s for `saved`, and sends Message_OLEFileChanged. Closing the window ends the session with Message_OLECloseSession.

```mermaid
sequenceDiagram
    participant E as Scribe engine
    participant C as Scribe shell
    participant S as Trace shell
    E->>C: oleedit AAD|Drawing
    C->>E: olewrite H PATH
    E->>C: oleopen H
    C->>S: Message_OLEOpenSession
    S->>C: Message_OLEOpenSessionAck
    Note over S: the drawing is edited
    S->>C: Message_OLEFileChanged
    C->>E: oleread H PATH
    S->>C: Message_OLECloseSession
    C->>E: oleclosed H
```

*A drawing in a !Scribe document edited in !Trace*

Chart data is sent over OLE as a CSV file laid out as in a spreadsheet. The first row holds the series' names after an empty cell, and a row follows for each category, with its name and a value for each series. The engines' library module `chart` writes and reads it.

## The engines' lines

Each subsection lists what the application's engine takes from the shell and sends to it. Lines described in full in the chapter *ROSAPPS applications* are named only.

### !Scribe

The document is WordCraft's. Its pages, laid out and drawn by WordCraft, lie one under another with the desk between them. A key runs the command that WordCraft's own keyboard would run, and a click places the caret at that position on the page. Documents are saved as `.docx`.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `sample`, `new`, `page`, `press`, `drag`, `release`, `dclick`, `key CODE`, `action NAME`, `menu ITEM SUB`, `save PATH`, `printpage N DPI PATH`, `paste`, `pastechunk TEXT`, `pasteend`, `clipget`, `pointer X Y`, `shown`, `quit` |
| To the shell | `hello`, `doc`, `title`, `caret X Y H`, `modified`, `inspect PAGE\|SELECTION\|X\|Y`, `saved`, `claim`, `wantpaste`, `clip`, `clipend`, `damage`, `error`, `pressed NAME=0\|1 ...`, `oleedit` |

`pressed` shows the palette's text-style, alignment and list buttons in or out for the text at the caret.

### !Trace

The picture is VectorCraft's first artboard with the desk round it, drawn as a viewport. Drawing, selecting and moving are VectorCraft's own tools. A Draw file (&AFF) is converted to SVG first, and documents are saved as SVG.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `sample`, `new`, `page`, `view X Y`, `rulers on\|off`, `press`, `drag`, `release`, `dclick`, `pointer X Y`, `tool NAME`, `key CODE MODS`, `action NAME`, `menu I S`, `save PATH`, `shown`, `quit` |
| To the shell | `hello`, `doc 1 PW PH W H`, `extent W H`, `title`, `modified`, `saved`, `error`, `inspect PAGE\|SELECTION\|X\|Y`, `damage` |

The rulers along the view's top and left are drawn by the engine into the picture.

### !Palette

The picture is shown on the desk. At 100% one pixel of the picture is one pixel of the screen. The tools are gestures. While the button is held the engine draws the gesture over the picture, and when it is released the gesture is applied to the picture. Pictures are saved as PNG.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `new`, `page`, `shown`, `quit`, `press`, `drag`, `release`, `dclick`, `tool NAME`, `key CODE MODS`, `action NAME`, `menu I S` (3 is the Picture menu), `colour RRGGBB`, `prop NAME VALUE`, `save PATH`, `printpage N DPI PATH` |
| To the shell | `hello`, `doc 1 PW PH W H`, `title`, `modified`, `saved`, `error`, `claim`, `wantpaste`, `inspect WHAT\|SELECTION\|X\|Y\|W\|H`, `fg RRGGBB`, `props ROW\|ROW...`, `damage` |

`fg` reports that the eyedropper has changed the colour to paint with.

### !Canvas

A painting application built on PhotoCraft's brush engine. Each painting tool keeps its own brush: the brush, the pencil, the airbrush, the wet brush and the eraser. The eyedropper takes a colour from the picture. As there is no tablet, the pointer's speed stands for pressure.

The engine takes `new`, `sample`, `open`, `save`, `export`, `page`, `press`, `drag`, `release`, `tool`, `option`, `colour`, `prop`, `action`, `printpage` and `shown`.

While the button is down this engine does not wait for `shown` before drawing further. It accumulates its damage, sends it and continues painting, and points that arrive together are painted together as one damage rectangle.

### !Folio

PDF documents, through PDFCraft's automation layer. Pages lie one under another. The read tool follows links, fills in forms and selects text, and the edit tool selects what is on a page to move, change or delete. Notes, highlights, shapes and ink are gestures applied when the button is released.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `new`, `page`, `shown`, `quit`, `press`, `drag`, `release`, `dclick`, `tool NAME`, `key CODE MODS`, `action NAME`, `menu I S` (3 the Pages menu, 4 the Document menu), `prop NAME VALUE`, `answer ID TEXT`, `drop PATH`, `save PATH`, `printpage N DPI PATH` |
| To the shell | `hello`, `doc PAGES PW PH W H`, `title`, `modified`, `saved`, `error`, `inspect PAGE\|WHAT\|X\|Y\|W\|H`, `props ROW\|ROW...`, `ask ID\|TITLE\|PROMPT\|TEXT`, `damage` |

When a PDF is dropped on a document, its pages are inserted after the page in view. A dropped picture is placed on the page.

### !Ledger

A spreadsheet. gridcraft provides the workbook, its calculation, number formats and files, and the grid is drawn by the engine. The picture is a viewport pinned to the window. Workbooks are saved as `.xlsx`, or as `.csv` when the name says so.

| Direction | Lines |
|---|---|
| From the shell | `new`, `sample NAME`, `open PATH`, `save PATH`, `page`, `view SX SY`, `press`, `drag`, `release`, `dclick`, `key CODE MODS`, `set TEXT`, `action NAME`, `menu I S`, `shown`, `quit`; and `writes`, `entryat`, `entrydrag`, `entrydbl`, `entrypick`, `entrymend`, `entryhelp` |
| To the shell | `hello`, `doc 1 W H W H`, `extent W H`, `scrollto SX SY`, `cell REF\|INPUT`, `type TEXT`, `title`, `modified`, `saved`, `error`, `inspect WHAT\|SELECTION\|X\|Y\|W\|H`, `damage`; and `etext`, `eruns`, `entry`, `etip`, `eitem`, `tip`, `erow`, `ehelp` |

In `page`, `PPMM100` divided by 3.54 is the zoom in per cent.

### `cell`

**Syntax**

```
cell REF|TEXT
```

**Use**

From the engine. It gives the current cell's reference and contents for the formula bar. The shell acts on it only when `AppConfig` has `formula_bar 1`.

### `type`

**Syntax**

```
type TEXT
```

**Use**

From the engine. Typing has begun in a cell. The shell moves the caret to the formula bar, after `TEXT`, which is what was typed or, for F2, the cell's contents. Text typed in the formula bar is returned with `set TEXT`. An engine that has been sent `writes` uses the lines of the entry box instead.

### `writes`

**Syntax**

```
writes
key CODE MODS
entryat I SHIFT
entrydrag I
entrydbl I
entrypick N
entrymend
entryhelp
```

**Use**

To the engine, from a shell whose `AppConfig` has `formula_entry 1`. The formula bar's field is then the *entry box*, which the shell draws and the engine controls. The same entry is shown in the cell. `writes` is sent once, at the start. Keys typed in the box are sent as `key`, as from the sheet. `entryat` is a press at character `I` of the text, `entrydrag` a drag to it and `entrydbl` a double click on it. `entrypick` is a click on row `N` of the list of functions and names, `entrymend` a click on the mend that is offered, and `entryhelp` one on the help.

### `entry`

**Syntax**

```
etext PIECE
eruns RUNS
entry VIEW CARET ANCHOR MISSING FROM TO AT PARTNER
```

**Use**

From the engine: what the entry box shows. `etext` lines carry the text, escaped, in pieces. `eruns` gives its parts, each a length and a letter for its kind, which choose the colours. `entry` then completes the change. `VIEW` is 0 at rest, 1 while the text is written in the box and 2 while it is written in the cell. `CARET` and `ANCHOR` are the ends of the selection, `MISSING` is the number of brackets that the end lacks, `FROM` and `TO` are the place of a mistake, and `AT` and `PARTNER` are the bracket at the caret and its partner. Places are in characters, and -1 means none.

### `tip`

**Syntax**

```
etip KIND ...
eitem KIND N TEXT
tip PICK AT X0 Y0 X1 Y1
erow WAY SHIFT
ehelp NAME
```

**Use**

From the engine: the help and the list beside the entry. `etip` lines are the help's lines and `eitem` lines the list's rows. `tip` then shows them, with the row picked, the character they hang under and the box of the cell being written, in the view. `erow` asks for the caret to go a row up or down in the entry box. `ehelp` opens the manual's page on a function.

### !Present

Presentations. The presentation is DeckCraft's, with its slides one under another. A click is sent to the slide it is on, which becomes the current slide. Presentations are saved as `.pptx`.

| Direction | Lines |
|---|---|
| From the shell | `new`, `sample`, `open PATH`, `save PATH`, `export EXT PATH`, `page`, `press`, `drag`, `release`, `dclick`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu M I`, `answer ID TEXT`, `option NAME VALUE`, `colour RRGGBB`, `paste`, `clipget`, `printpage N DPI PATH`, `shown`, `quit` |
| To the shell | `hello`, `doc SLIDES PW PH W H`, `title`, `modified`, `saved`, `error`, `note`, `caret X Y H`, `inspect SLIDE\|WHAT\|X\|Y\|W\|H`, `options`, `setmenu N ITEMS`, `ask`, `damage`, `oleedit`, `fullscreen on\|off` |

`colour` sets the selection's fill. A slide show is one of the shell's full-screen windows. While it is running, its clicks and keys are sent to the engine as `key` lines.

### !Draft and !Workflows

A Markdown document with Mermaid diagrams in it. The Markdown, the diagrams, the layout and the painting are handled by `rosdiagram`. A document has three views: the page, the source, and the two side by side. Everything is laid out once at 90 dots per inch and painted through a scale, so zooming makes the page larger without reflowing it. `!Workflows` uses the same engine for workflow files (&A6C). `!Draft` on ROSLIN is a Declaritive program with the engine beside it. It runs `Engine --diagram` for a diagram that Declaritive does not draw and `Engine --export` for an export, each as a process that exits, and uses none of the lines below.

The figures of this manual are made this way. Each is a !Draft document containing one Mermaid diagram. !Draft exports it as a Draw file, which !Draw and !Trace edit, and !Trace converts that to an SVG drawing, which !Publish places in the page. A double click on a figure in the !Publish document opens it in !Trace.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `new`, `page`, `shown`, `view X Y`, `quit`, `press`, `drag`, `release`, `dclick`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu I S`, `big`, `prop NAME VALUE`, `answer ID TEXT`, `drop PATH`, `paste`, `pastechunk`, `pasteend`, `clipget`, `save PATH`, `export FORMAT PATH`, `printpage N DPI PATH`, `text`, `replace FROM TO TEXT` (in letters, for a script) |
| To the shell | `hello`, `doc PAGES PW PH W H`, `title`, `modified`, `saved`, `error`, `note`, `inspect WHERE\|WHAT\|X\|Y\|W\|H`, `props`, `ask ID\|TITLE\|PROMPT\|DEFAULT`, `damage`, `scrollto X Y`, `claim`, `wantpaste`, `clip`, `clipend`, `printpage N TOTAL`, `zoom Z` |

### `big`

**Syntax**

```
big
```

**Use**

To the engine. The toolbar's large button was clicked, when `AppConfig` gives no export behind it (`big_export` -1). In `!Workflows` it swaps the page and the source.

`!Workflows`' engine runs a workflow through the shell. It sends `task N|Workflow run FILE name=file ...`, `Workflow test FILE` or `Workflow record FILE STOP ...`, and the shell runs the command in a task window and returns its output as `taskout` lines (see the chapter *ROSAPPS applications*).

### !FloorPlan

Plans of houses and small offices: walls, doors and windows, rooms with their areas, furniture, dimensions and labels, drawn to scale on a sheet. The drawing, the printing and the DXF, PDF and SVG files are CADCraft's.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `new`, `sample`, `page`, `shown`, `view X Y`, `press`, `drag`, `release`, `dclick`, `pointer X Y`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu I S`, `prop NAME VALUE`, `answer ID TEXT`, `paste`, `clipget`, `save PATH`, `export FORMAT PATH`, `printpage N DPI PATH`, `quit` |
| To the shell | `hello`, `doc PAGES PW PH W H`, `title`, `modified`, `saved`, `error`, `note`, `ask`, `inspect WHERE\|WHAT\|X\|Y\|W\|H`, `props`, `damage`, `claim`, `clip`, `clipend`, `printpage N TOTAL` |

### !Publish

Page layout. DesignCraft supplies the document (pages, frames, stories), its text composition, its renderer and its file formats. The picture is a viewport pinned to the window, over a canvas of the pages one under another. A layout is saved as a DesignCraft package (&A9B). The File menu exports PDF (&ADF), IDML or EPUB (both &A91), and the current page as PNG (&B60).

| Direction | Lines |
|---|---|
| From the shell | `new`, `newask`, `sample`, `open PATH`, `save PATH`, `export EXT PATH`, `drop PATH`, `page`, `view SX SY`, `press`, `drag`, `release`, `dclick`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu I S`, `geom X Y W H`, `prop NAME VALUE`, `answer ID TEXT`, `guides on\|off`, `grid on\|off`, `script PATH`, `shown`, `quit` |
| To the shell | `hello`, `scripted STEPS`, `extent W H`, `doc PAGES PW PH W H`, `title`, `modified`, `saved`, `error`, `note`, `caret X Y H`, `inspect PAGE\|SELECTION\|X\|Y\|W\|H`, `props`, `options`, `setmenu N ITEMS`, `ask ID\|TITLE\|PROMPT\|DEFAULT`, `damage`, `oleedit` |

### `newask`

**Syntax**

```
newask
```

**Use**

To the `!Publish` engine. A new document whose paper, number of pages, margin and number of columns are asked for in one line, for example `A4 8 15 2`.

### `script`

**Syntax**

```
script PATH
```

**Answer**

`scripted STEPS` when the script has run, or `error TEXT` naming the step that failed. A script that fails changes nothing.

**Use**

To the `!Publish` engine. Run a DesignCraft command script on the document, as a single undo step. This is for automation, through the automation socket's `command` request. The script is in DesignCraft's own format, with a command on each line, `command.id {json}`, where a later step can use an earlier one's result as `$N.path`. A script that makes a new document (`file.new`, `file.open`) leaves it as the window's.

The same engine runs a script with no shell and no desktop as `Engine-macos --script FILE` (or the processor's engine), for a build. The script's own steps save and export what it creates. This manual's volumes are made by such scripts (`docs/prm/tools/build.py`), sent to !Publish on a ROSLIN desktop.

**Example**

```
file.new {"preset": "A4", "pages": 1}
frame.create {"rect": [60, 60, 500, 200], "content": "text", "text": "Hello"}
file.exportPdf {"path": "/home/Hello.pdf"}
```

### !Studio

A multitrack arrangement. SoundCraft provides the session, its tracks, the clips and the sound files behind them. The window is a viewport over the timeline. During playback, the mix is written slightly ahead of the sound into a ring in the shared buffer, named by `audio OFFSET`, and the playhead follows what has been heard.

| Direction | Lines |
|---|---|
| From the shell | `open PATH`, `new`, `page`, `shown`, `quit`, `view X Y`, `press`, `drag`, `release`, `dclick`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu I S`, `save PATH`, `export FORMAT PATH`, `drop [X Y] PATH` |
| To the shell | `hello`, `audio OFFSET`, `pressed rs_play=0\|1`, `tuneengine gm\|chip`, `doc 1 PW PH W H`, `title`, `modified`, `saved`, `error`, `inspect WHERE\|WHAT\|X\|Y\|W\|H`, `damage` |

`open` takes a session (&A7D, JSON), or a sound file, which is inserted at the playhead. A dropped sound file becomes a clip on the track under the pointer, starting at the time there. A dropped tune is first converted to a sound file by the shell (`tunes 1`).

### !Movies

A film. `libs/movie` provides the project and its edits, reads films, composes frames and mixes sound. The window is a viewport in which the viewer stays in place and the lanes scroll sideways.

| Direction | Lines |
|---|---|
| From the shell | `new`, `open PATH`, `page`, `view X Y`, `shown`, `quit`, `drop [X Y] PATH`, `press`, `drag`, `release`, `dclick`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu M I`, `savecopy`, `save PATH`, `seek N`, `stats`, `export KIND PATH`, `jobstop ID`, `answer recover ACTION`, `printpage N DPI PATH`, `film gpu\|cpu\|shown\|check` |
| To the shell | `hello`, `doc 1 PW PH W H`, `extent W H`, `scrollto X Y`, `title`, `modified`, `saved`, `error`, `readout TEXT`, `inspect WHERE\|WHAT\|\|\|\|`, `audio OFFSET`, `pressed rs_play=0\|1`, `zoom PERCENT`, `damage`, `film ...`, `job`, `jobat`, `jobdone`, `jobfail`, `helpzones`, `helpzone`, `menuhelp`, `prophelps`, `prophelp` |

`open` takes a project (&A9F, JSON), or a film, picture or sound, which opens as a new project holding it. `printpage` is refused with an error.

### `seek`

**Syntax**

```
seek N
stats
```

**Answer**

`stats` is answered by one `stats` line reporting what playback has done.

**Use**

To the `!Movies` engine, for scripts and tests. `seek` moves the playhead to frame `N`.

### `film`

**Syntax**

```
film gpu
film cpu
film shown
film check N
film OFFSET N X0 Y0 X1 Y1
film off
film failed
film checked N
```

**Use**

These lines show the viewer's frames with the GPU while a film plays. If the presenter `Film-gl` is present beside `!RunImage` the shell starts it and, when it is ready, sends `film gpu`. The engine then sends `film OFFSET N X0 Y0 X1 Y1` for each frame in the buffer, and the shell has the presenter show it over the viewer (`rosapps_gpu_part()`) and answers `film shown`. Without a presenter the shell answers `film cpu` and the engine draws the frames into the page. `film off` removes the layer but keeps the presenter, and `film failed` stops it. `film check N` and `film checked N` compare a GPU frame with the processor's.

### `readout`

**Syntax**

```
readout TEXT
```

**Use**

From the engine. Text for the toolbar's readout, which exists when `AppConfig` gives `readout` a width. `!Movies` shows the time as `hh:mm:ss:ff / length`.

### `helpzone`

**Syntax**

```
helpzone X0 Y0 X1 Y1|TEXT
helpzones
menuhelp M.I|TEXT
prophelp NAME|TEXT
prophelps
```

**Use**

From the engine. These lines provide interactive help. `helpzone` gives help shown while the pointer is in that box of the picture (pixels, y down), and `helpzones` clears them. `menuhelp` gives help for an item of the application's menus. `prophelp` gives help for a row of the properties pane, and `prophelps` clears it.

### !Code

The programmer's editor. One window holds any number of documents as tabs. Each document's text is a rope, coloured as it is shown (Mojo, C and C++, BBC BASIC, Lua). A BBC BASIC program is listed to be edited and tokenised again when it is saved. Mojo, C and C++ files are backed by language servers (`mojo-lsp-server` and `clangd`). The window is a viewport. The chapter *Development tools* describes the application.

| Direction | Lines |
|---|---|
| From the shell | `new`, `open LPATH\|RPATH\|TYPE`, `save LPATH\|RPATH\|TYPE`, `export EXT PATH`, `page`, `view SX SY`, `shown`, `quit`, `press`, `drag X Y`, `release`, `dclick X Y`, `key CODE MODS`, `action NAME`, `menu I S`, `prop NAME VALUE`, `answer ID TEXT`, `paste`, `pastechunk`, `pasteend`, `clipget`, `printpage N DPI PATH`, `taskout N\|TEXT`, `taskend N` |
| To the shell | `hello`, `doc 1 W H W H`, `extent W H`, `scrollto SX SY`, `tab TITLE\|RPATH\|TYPE`, `title`, `modified`, `saved`, `error`, `note`, `ask`, `props`, `inspect A\|B\|\|\|\|`, `damage`, `claim`, `wantpaste`, `clip`, `clipend`, `printpage N TOTAL`, `task N\|COMMAND`, `taskstop N` |

### `tab`

**Syntax**

```
tab TITLE|FILE|TYPE
```

**Use**

From the engine. The front tab's title, its file (which may be empty) and its file type in hexadecimal. The shell uses them for the window's title and the save box. It acts on the line only when `AppConfig` has `tabs 1`. In the `open` and `save` lines of a tabbed engine, `LPATH` is the Linux path, `RPATH` the RISC OS name and `TYPE` the file type.

### !DataExplorer

This application examines, changes and queries a database, one tab at a time. The tabs show the schema, a table's rows, consoles, the history and forms. A form shows one record of a table on a page, is typed into through the formula bar, and may have sub-forms, which are grids of the rows of a detail table. The forms a database keeps are rows of its table `dx_form`, and are changed as any rows are. A form's code, in LuaJIT, runs in its own host beside the engine, confined by the kernel to no files, no network, 256 MB of memory and 10 s of processor time. `on_load` runs when the form's record is available, and a button's `<name>_press` when the button is pressed. Text that the code passes to `msg` appears as a note in the inspector, and an error is reported at its line. While the code runs the pane offers `*Stop the code`, and Escape also stops it. A form's code belongs to the database. Therefore, before the first form with code opens in a database whose design is not on the box's list (`$ROSLIN_HOME/Choices/DataExplorer/Trusted`: the SHA-256 of the design, one on each line), the shell's question box asks what to do. Run adds the design to the list and runs the code, Look inside first opens the form with its code stopped (Data > Run the code asks again), and Cancel opens nothing. The code's SQL calls (`run`, `one`, `each`, `rows`) each take one statement with bound values, and run inside the handler's transaction behind an authorizer that restricts them to the person's own tables of the open database. The code can also set a field, move the record, ask the person (the shell's question box, No first: `question codeask`), fill a grid with rows, and guard a save or a delete (`before_save`, `before_delete`): a message from the code keeps what was going to be done. The code is written in the form's own tab (`Edit the code` in its pane: Ctrl-Enter saves it into `dx_form`, and it is trusted on the box when it is saved). The engine keeps the database on its own worker thread, so that no query blocks the window, and counts a table's rows on another connection while scrolling continues (on its own connection while a transaction is open, which only it can see). A change is made in a transaction that stays open until Commit or Rollback. The shell's Save is the Commit, and a database is saved as its own type (&A70). The design and what has been built are described in `docs/DATAEXPLORER.md`.

Since 0.3 the palette's buttons are the AppConfig's actions `dx_sql` (a new console), `dx_browse` (a browse tab of the table in front), `dx_form` (its form), `dx_commit`, `dx_rollback` and `rs_stop`. The engine shades them with `shaded dx_sql=0|1 ...` as the database is opened, a form can be made, and a transaction is open. A browse tab is a form tab in its own mode. It shows the table's records as a list, the current record as a form under it, and beside it the rows of up to four tables whose foreign keys refer to it, with Back and Alt-Left to return the way it came. A console's band saves its result through the shell's save box. The engine sends `savefor resultcsv|DFE|Result/csv` or `savefor resultsql|FFF|Result/sql`, and writes the file when `savedto` is returned. Alt-Up and Alt-Down recall the history. The Data menu ends with New form, Run the code, Export the schema and Browse. After each change the engine sends only the rows of its picture that differ from the previous picture.

One window is one database. The tabs are the engine's own, drawn at the top of its picture. The AppConfig leaves `tabs` off, so a second database opens in its own window, and the `tab` line is not sent. The front tab's name appears in the window's title.

Besides the common lines (`page`, `view`, `shown`, `press`, `drag`, `release`, `dclick`, `key`, `action`, `menu`, `prop`, `answer`, `clipget`, `export`, `jobstop`, `save`, `quit`) the engine takes `welcome` and `open PATH`. The first 100 bytes of a file decide what happens, and its RISC OS type is not consulted.

### `welcome`

**Syntax**

```
welcome
```

**Use**

To the `!DataExplorer` engine. A window with nothing open yet.

**Lines used as an editor does**

| Line | Way | Use |
|---|---|---|
| `type TEXT` | engine to shell | a cell's text begins in the formula bar: what was typed, or (F2) the cell's text |
| `set TEXT` | shell to engine | the bar's text, returned: the current cell takes it (in a form: the field in hand, and the record is saved). Nothing typed is NULL |
| `wantpaste`, `pastechunk TEXT`, `pasteend` | both | a console's paste: the shell sends the desktop's clipboard in pieces |
| `question ID\|TITLE\|TEXT\|ACTIONS`, `answer ID ACTION` | both | asked before rows are removed, before Rollback, and before a statement that changes every row of a table or drops part of the database; in a form, before a record with fields not saved is left, and before a form with code opens in a database not trusted on the box (`trust`: Look inside first, Run, Cancel), before a record is deleted, and before a form is removed |
| `ask ID\|TITLE\|PROMPT\|TEXT` | both | Go to row |
| `modified 0\|1` | engine to shell | a transaction is open: the title is marked, and closing asks |
| `saved PATH` | engine to shell | the answer to `save PATH` when the Commit has happened |
| `setmenu 3 ITEMS` | engine to shell | the current Data menu: an entry that is unavailable is shaded (`~`), Autocommit is ticked (`!`) |
| `props`, `propsmore` | engine to shell | the database's tables, views, indexes, triggers and forms; the current column's sort and filter; Commit, Rollback and Autocommit; in a form, the field in hand (its type, and a choice's list as `NAME?NOW?A,B`), or, where a sub-form has the hand, its detail table and what it shows; in a form whose code runs, `*Stop the code` |

### !Metropole

The Micropolis city simulation. The engine keeps the simulation's clock, which runs while nothing is done, draws the map from 16 by 16 pixel tiles at the page's zoom, and copies into the page only the rows whose tiles changed.

| Direction | Lines |
|---|---|
| From the shell | `new`, `open PATH`, `save PATH`, `page`, `shown`, `view X Y`, `press`, `drag`, `release`, `dclick`, `pointer X Y`, `key CODE MODS`, `tool NAME`, `action NAME`, `menu I S`, `prop NAME VALUE`, `quit` |
| To the shell | `hello`, `doc 1 W H W H`, `title`, `modified`, `saved`, `error`, `props`, `inspect DATE\|FUNDS\|LINE\|NEWS`, `scrollto X Y`, `damage` |

### !Tower

The tower simulation. The engine writes a live block and an art block into the shared buffer (64 MB) at the offsets the shell gives, and the shell draws the tower from them, with the GPU presenter `Tower-gl` where it can run.

| Direction | Lines |
|---|---|
| From the shell | `new`, `open PATH`, `save PATH`, `tower LIVE ART`, `scale PPMM100`, `shown`, `press`, `drag`, `release`, `pointer X Y`, `key CODE MODS`, `tool NAME`, `menu M I`, `prop NAME VALUE`, `room H`, `hover NAME`, `answer ID ACTION`, `quit` |
| To the shell | `hello`, `doc 1 W H W H`, `title`, `modified`, `saved`, `error`, `note`, `props`, `inspect A\|B\|C\|D`, `tick M I S`, `question ID\|TITLE\|TEXT\|ACTIONS`, `centre X Y`, `tower` |

### `tower`

**Syntax**

```
tower LIVE ART
tower
```

**Use**

To the engine, `tower LIVE ART` gives the offsets of the live block and the art block in the buffer. The shell sends `tower 16777216 20971520`. From the engine, `tower` reports that a frame of the live block is complete, and the shell draws it. The shell writes a frame count at the live block's offset 8 that rises by 2 each frame.

A tile map's engine is sent `tiles 33554432` and a scene's `scene3d 16777216 29360128 3` in the same way, and each answers `tiles` or `scene3d` when a frame is ready.

### !Shell

The stub engine. It draws a page, a grid in millimetres and the pointer's position, and tests a page application's shell. It takes `page`, `pointer X Y`, `shown` and `quit`, and sends `hello stub 1`, `damage` and `say TEXT`, a line for the log.

## Application notes

### Driving an engine without a window

Any engine can be run without its shell, from C with `rosapps_open()` and `rosapps_send()`, or from Tcl's `rosapps` package (see the chapter *Automation*). A program that sends no `page` line has nothing drawn, and an engine that is only asked to open, export and quit does no drawing. For example, to make HTML from a `!Draft` document:

```
open /home/me/Report.md
export html /home/me/Report.html
quit
```

The engine answers the export with `saved PATH` or `error TEXT`.

See also: The chapter *ROSAPPS applications*; each engine's `src/main.rs` in the BOX ROSAPPS workspace.

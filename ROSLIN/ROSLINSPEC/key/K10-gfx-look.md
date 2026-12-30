# K10 Graphics: the look, themes, sprites, fonts and vector icons

The look is ROSLIN's drawing library. It reads RISC OS themes, sprites, outline fonts and vector icons, and it draws window [furniture](../glossary.md), icons, menus, the icon bar and text as the RISC OS Wimp draws them. It is written in C++ over Skia m157, using Skia's CPU raster back end only. wimpd uses it to measure and compose the screen, and every task uses its own copy to draw its own work areas. One loaded theme is called a [Look](../glossary.md).

## 1. Purpose

This document specifies the look library: its four parts, the files it reads, the calls it provides, and how it behaves. It is written for a reader who must change the library, call it from a new program, or add a theme.

The look exists so that one body of code decides what every pixel of the desktop looks like. wimpd and every task link the same code, so a window's furniture (drawn by wimpd) and its work area (drawn by its task) always agree. The library reproduces RISC OS 5.30's Wimp and SpriteExtend pixel for pixel where it can, and BOX's themes where RISC OS has no equivalent. BOX is defined in the [glossary](../glossary.md).

The document uses these terms:

- **Skia** is Google's open-source 2D graphics library. m157 is its milestone (release) number.
- The **Wimp** is RISC OS's window manager, and a [task](../glossary.md) is a program connected to it. Both are in the [glossary](../glossary.md).
- **SpriteExtend** is the RISC OS module that plots [sprites](../glossary.md), RISC OS's bitmap images, at any size.
- The **Font Manager** is the RISC OS module that draws outline fonts. A RISC OS outline font is a pair of files: `Outlines`, which holds the glyph shapes, and `IntMetrics`, which holds the advances and kerns.
- A **validation string** is the text attached to a Wimp icon that sets its sprite, border, colours and other options, one command letter at a time.
- A **Wimp colour** is one of the 16 numbered desktop colours, 0 to 15, that windows and icons name.
- **vicon** is BOX's own vector icon renderer, which hvif matches.
- **EOR** is exclusive-or. A shape drawn by EOR is removed by drawing it again.

## 2. Scope and context

The look has four parts. All four are compiled into `out/<target>/lib.a` by the top-level `Makefile` (the `LIB_SRC` list).

| Part | Namespace | Sources | What it does |
|---|---|---|---|
| rolook | `rolook` | `gfx/look/` | Reads themes and draws windows, icons, menus, the icon bar, the caret, textures, shadows and round corners |
| rosprite | `rosprite` | `gfx/sprite_skia.cpp`, `gfx/sprite_skia.h` | Reads every RISC OS sprite format into Skia images and plots them as SpriteExtend does |
| rofont | `rofont` | `gfx/rofont/` | Turns RISC OS outline fonts into Skia typefaces, and lays out and draws Latin-1 text |
| hvif | `hvif` and C functions `hvif_*` | `gfx/hvif/` | Reads and renders [HVIF](../glossary.md) vector icons, and reads [BXVI](../glossary.md) icon files |

The resources the look reads live under `res/`: themes in `res/Themes`, the Wimp's own sprites in `res/Wimp`, and fonts in `res/Fonts`.

The look is in scope here. The following parts of `gfx/` are not, and are specified elsewhere:

- `gfx/scene*`, `gfx/tiles*`, `gfx/tower*` and `gfx/film-gl*` belong to [games and scene presenters](../minor/M15-games-scenes.md) and [the game pane](../minor/M07-gamepane.md).
- `gfx/gpulayer/` and `gfx/planes/` belong to [the presenter and the displays](K11-presenter-display.md).
- `gfx/gl3d/` belongs to [the 3D view](../minor/M36-3d-view.md), `gfx/glass-gl/` draws `!Terminal`'s old screens with the GPU, and `gfx/water/` is the 3D games' water.

```mermaid
flowchart LR
    wimpd["wimpd Wimp thread"]
    compose["wimpd compose thread"]
    lib["libriscos in each task"]
    swi["Graphics SWIs"]
    print["Printing"]
    app["Appearance"]
    look["rolook"]
    spr["rosprite"]
    font["rofont"]
    hvif["hvif"]
    skia["Skia m157 raster"]
    res["res: Themes, Wimp, Fonts"]
    wimpd --> look
    compose --> look
    lib --> look
    swi --> font
    swi --> spr
    print --> look
    app --> look
    look --> spr
    look --> font
    look --> hvif
    look --> res
    spr --> skia
    font --> skia
    hvif --> skia
```

The callers are:

- [wimpd](K01-wimpd.md), whose Wimp thread measures and hit-tests windows with one Look, and whose [compose thread](../glossary.md) draws the screen with another ([the presenter and the displays](K11-presenter-display.md#2-scope-and-context)).
- [libriscos](K03-libriscos-wimp.md), which holds one Look in each task and draws that task's work areas and icons with it (HLD-R08).
- [the graphics SWIs](K07-swi-graphics.md), whose Font Manager and sprite calls use rofont and rosprite.
- [printing](K19-printing.md), which draws with a Look onto a PDF canvas.
- [Appearance](../minor/M02-appearance-display.md), which draws theme pictures through `gfx/look/look_preview.h`.

## 3. Responsibilities

The look:

- loads a theme by name, or a theme with its controls taken from a second theme, and applies the user's overrides;
- parses Theme files into a style of about 120 settings, with tint, accent ramps, finishes and textures;
- reads the tool sprites (the `Tools` file) and derives the furniture sizes from them;
- keeps the sprite [pool](../glossary.md) and its lookup order;
- draws whole windows or work areas alone;
- draws icons as the Wimp does, obeying their flags and validation strings;
- lays out menus and the icon bar, hit-tests window parts and computes scroll thumb travel;
- draws the Wimp caret and the Font Manager caret;
- reads every RISC OS sprite format and plots sprites with SpriteExtend's choice of pixels;
- lays backdrops tiled, centred or scaled;
- loads RISC OS outline fonts as Skia typefaces and lays out and draws Latin-1 text;
- parses and renders HVIF icons and reads BXVI files;
- generates procedural textures from integer arithmetic, so that every machine gets the same pixels;
- draws cached theme previews for Appearance;
- holds the process's 16 Wimp colours;
- provides developer tools that compare its output with BOX and with RISC OS.

## 4. Requirements

| Id | Requirement | Traces to |
|---|---|---|
| K10-R01 | The look shall be a library linked into each program that draws, so that a task draws its windows' work areas and icons in its own process. | HLD-R08 |
| K10-R02 | `Look::load()` shall fail, and set an error message, when the named theme's directory does not exist. | |
| K10-R03 | `Look::load()` shall fail when no desktop font can be loaded. | |
| K10-R04 | A Theme file's `Theme.Base` chain shall be followed to a depth of at most 4 levels. | |
| K10-R05 | An unknown theme key shall be logged and shall not fail the load. | |
| K10-R06 | The user's icon set, font and menu font names shall be refused when they contain `/` or start with `.`. | |
| K10-R07 | `Look::hit()` shall number window parts as Wimp_GetPointerInfo numbers them, from -1 (work area) to -14 (iconise), and return 0 outside the window. | |
| K10-R08 | `Look::build_menu()` shall lay out a menu as Wimp_CreateMenu does, with an item height of 44 OS units by default. | |
| K10-R09 | The sprite reader shall refuse a sprite of more than `MAX_SPRITE_PIXELS` (64 Mi) pixels and shall go on reading the other sprites of the file. | |
| K10-R10 | The sprite reader shall check that a sprite's image and mask lie inside the sprite before decoding it. | |
| K10-R11 | `rosprite::read_plain()` shall accept only regular files no larger than its limit, and shall never wait on a pipe, a device or a directory. | HLD-R05 |
| K10-R12 | A file named by `*IconSprites` shall be opened without following a symbolic link and shall be no larger than 8 MiB. | |
| K10-R13 | A BXVI file shall yield at most 4096 icons. | |
| K10-R14 | One HVIF render shall stop with an error past 500000 points or past 128 times the icon's area of coverage. | |
| K10-R15 | The rendered vector icons that one Look keeps shall total at most 64 Mi pixels. | |
| K10-R16 | The cache of made and turned sprites shall hold at most 512 entries. | |
| K10-R17 | No exception shall cross the HVIF C interface. | |
| K10-R18 | Procedural textures shall be computed with integer arithmetic, so that Arm and Intel produce the same pixels. | HLD-R27 |
| K10-R19 | The painter's state shall be per thread, so that two threads can draw with two Looks at once without a lock. | HLD-R03, HLD-R10 |
| K10-R20 | Font text widths shall be taken from the font's IntMetrics advances. | |
| K10-R21 | Every theme in `res/Themes` shall draw the reference scene of the suite themetest with no pixel differing from its reference by more than one level, and with at most 200 pixels differing by one level. | HLD-R28 |
| K10-R22 | The preview cache shall be cleared when it holds more than 150 pictures. | |

## 5. Interfaces provided

### 5.1 Coordinates and colours

The look works in OS units, the RISC OS coordinate unit described in the [glossary](../glossary.md). It always uses 2 OS units to a pixel, with y counting up from the bottom of the screen. A point (x, y) falls on pixel (x/2 + pxo, screen_h/2 - 1 - y/2 + pyo), where `pxo` and `pyo` are the pixel offsets given to `Look::begin()`.

Every colour inside the look is a word `&BBGGRR00`, as RISC OS writes palette entries. The value `0xFFFFFFFF` means "no colour". Theme files write colours as `&RRGGBB` or `#RRGGBB`, and the parser converts them.

### 5.2 The data model

`gfx/look/look_skia.h` declares the Wimp-shaped structures that callers fill in.

| Structure | Contents |
|---|---|
| `Box` | x0, y0, x1, y1 in OS units |
| `Icon` | box in work-area coordinates, flags (the `IF_*` bits), text (or a sprite name for a sprite-only icon), validation string, and whether the caret is in it and at which index |
| `Window` | kind (`WK_NORMAL`, `WK_MENU` or `WK_ICONBAR`), visible area, scroll offsets, extent, flags (the `WF_*` bits), 8 colour bytes, title flags and title, child flag and the parent clip of a child, the boxes of children that lie over the furniture (`border_children`), front flag, external work flag, icons, menu item height (44), gap and dotted flags |
| `Menu`, `MenuItem` | a title of up to 12 characters, a width, an item height (44) and a gap, and items, each with text, ticked, dotted, shaded, submenu, selected, writable and border flags, colours and a validation string |
| `Paths` | the themes, Wimp and fonts directories, the `wimp_nov3` flag, and the user's override lines |

The default window colours are {7, 2, 7, 1, 3, 1, 12, 0}. Each colour byte is a Wimp colour number, and 0xFF means "none".

### 5.3 The Look class

`rolook::Look` is one loaded theme with its sprite pool and fonts. Its calls fall into three groups.

Loading and measuring:

| Call | Purpose |
|---|---|
| `load(paths, spec, err)` | Loads a theme; returns false and sets `err` on failure |
| `describe()` | Returns the log of the last load |
| `title_h()`, `vscroll_w()`, `hscroll_h()` | Furniture sizes in OS units |
| `find_font(name, size16)` | A font handle of 1 or more, or 0 if the font is not found; the size is in sixteenths of a point. The same name and size give the same handle. |
| `textop_width(s)`, `font_width(h, s)` | Text widths in OS units |
| `outline(w)` | The window's outline, as the Wimp makes it from its visible area |
| `bounds(w)` | The outline plus the shadow: every pixel `draw_window()` touches |
| `build_menu(m, x, y)` | A menu window with its top left at (x, y) |
| `iconbar(screen_w)`, `iconbar_icon(sprite, text)`, `iconbar_layout(bar, left_count)` | The icon bar window and its icons |
| `hit(w, x, y, &where)` | The window part at a point |
| `scroll_travel(w, vertical)` | How far a scroll thumb can move, in OS units |
| `frame_moves()`, `focus_front()` | Two theme settings that wimpd's input handling needs |

Drawing:

| Call | Purpose |
|---|---|
| `begin(canvas, screen_h, pxo, pyo)` | Sets the canvas, the screen height in OS units and the pixel offset |
| `damage(region)` | Restricts per-pixel work (shadow, round corners) to a region |
| `set_print(on)` | Draws text as glyph blobs, for a PDF canvas |
| `fill(box, colour)` | Fills a box with a plain colour |
| `draw_window(w, task)` | Shadow, furniture, work area, the task's drawing, icons and corners |
| `draw_work(w, task)` | The work area alone, clipped to the visible area |
| `task_rect_fill()`, `task_line()`, `task_triangle()`, `task_circle()`, `task_text()`, `task_sprite()`, `task_pixels()` | Pieces of a task's own drawing |
| `caret(x, y, hf)` | The Wimp caret, drawn by exclusive-or (EOR) on the pixels |

The `task` argument of `draw_window()` and `draw_work()` is a function called with the screen origin of the work area, (vis.x0 - scx, vis.y1 - scy).

The sprite pool:

| Call | Purpose |
|---|---|
| `icon_sprites(path, err, max_pixels, &pixels)` | Adds a sprite or BXVI file to the pool, as `*IconSprites` does |
| `icon_sprites_bytes(data, len, err, max_pixels, &pixels)` | The same from bytes already read |
| `area_sprites(data, len, err, max_pixels)` | Adds a task's sprite area to the pool; a `max_pixels` of 0 means the sprite reader's own limit |
| `sprite_size(name, &w, &h)` | A pool sprite's size in OS units |
| `pool_sprite(name)` | A pool sprite, or null |

The constants `ICON_FILE_BYTES` (8 MiB) and `ICON_FILE_PIXELS` (32 Mi pixels) bound an `*IconSprites` file.

### 5.4 Window part codes

`Look::hit()` returns these codes.

| Code | Part | Code | Part |
|---|---|---|---|
| -1 | work area | -8 | down arrow |
| -2 | back | -9 | adjust size |
| -3 | close | -10 | left arrow |
| -4 | title bar | -11 | horizontal well |
| -5 | toggle size | -12 | right arrow |
| -6 | up arrow | -13 | frame |
| -7 | vertical well | -14 | iconise |
| 0 | outside the window | | |

For -7 and -11, `where` is -1 before the thumb, 0 on the thumb and 1 after it.

### 5.5 Theme specifications and overrides

- `theme_join()` and `theme_split()` make and split a theme specification. A specification is `THEME` or `THEME+CONTROLS`. The empty string, `Classic` and `none` all mean the ROM look.
- `look_over_lines()` filters a choices file down to the override lines the look understands, in order. It strips trailing spaces and CRs, keeps at most 480 bytes, and drops an `icons` line whose name contains `/` or `..`.

The override lines are:

| Line | Meaning |
|---|---|
| `wimpcolour N &BBGGRR00` | Sets Wimp colour N (0 to 15) |
| `accent N &BBGGRR00` | Sets [accent ramp](../glossary.md) entry N (0 to 6) |
| `highlight &BBGGRR00` | Sets the highlight colour |
| `icons NAME` | Uses the vector icons of theme NAME |
| `font NAME SIZE16` | Sets the desktop font |
| `menufont NAME SIZE16` | Sets the title and menu font |
| `shade on` or `shade off` | Turns window shading on or off: with it on, wimpd rolls a window up to its title bar on a double click on the title bar. The look parses this line but does not use it. |

A colour may also be written with `#` in place of `&`, and its low byte is ignored. Font sizes in these lines must be 64 to 640 sixteenths of a point. A font or menu font name that contains `/` or starts with `.`, or an icon set name that does, is ignored.

### 5.6 Previews

`gfx/look/look_preview.h` provides `preview_desktop()`, `preview_controls()`, `preview_icons()`, `preview_forget()` and `preview_counts()`. Each draws a picture of a theme with a private cached Look and returns a `PreviewImage` of premultiplied `0xAARRGGBB` pixels. A picture is 16 to 2048 pixels a side. The desktop is drawn at k times the size and scaled down, where k = clamp((640 + w/2) / w, 2, 4). These calls are not thread safe.

### 5.7 rosprite

`gfx/sprite_skia.h` provides:

| Call or item | Purpose |
|---|---|
| `Sprite` | name, size in pixels, xeig, yeig, log2bpp, palette and mask flags, mode word, and an unpremultiplied RGBA `SkImage` with row 0 at the top |
| `Area` | a list of sprites and an error string, with `find(name)` |
| `read_file(path, max_pixels)` | Reads a sprite file of at most 1 GiB; the error is `cannot open PATH` when the file cannot be read |
| `read_bytes(data, len, max_pixels)` | Reads sprite file bytes |
| `read_plain(path, max, follow)` | Reads a regular file safely (see [security](#12-security)) |
| `draw_at()` | Plots a sprite with SpriteExtend's pixel choices |
| `lay_backdrop()` | Lays a backdrop with `LAY_TILE` (0), `LAY_CENTRE` (1) or `LAY_SCALE` (2) |
| `wimp_palette[16]`, `wimp_palette_default[16]` | The process's Wimp colours |

The default limit for a whole area is 4 times `MAX_SPRITE_PIXELS`, which is 256 Mi pixels. `read_file()` and `read_bytes()` also take an optional pointer through which they return the number of pixels read.

### 5.8 rofont

`gfx/rofont/rofont_skia.h` provides `load()`, `list_fonts()`, `layout()`, `draw_text()` and the `Font` structure. `load()` takes a name such as `Homerton.Medium` and reads `Homerton/Medium/Outlines*` and `IntMetric*` under the fonts root. Glyph ids are the font's own character codes. Text goes in as Latin-1 through `Font::latin1`. Advances and kerns are in thousandths of an em. Glyph paths are in ems, with y down.

### 5.9 hvif

`gfx/hvif/hvif_skia.h` provides a C interface:

| Function | Purpose |
|---|---|
| `hvif_is_hvif()` | True when the data starts with the magic `ncif` |
| `hvif_render_rgba(data, len, w, h, rgba, mode)` | Renders an icon into RGBA pixels |
| `hvif_render()` | Renders in exact mode with the same call as BOX's vicon renderer: `&00BBGGRR` words and an optional alpha plane |
| `hvif_file_count()`, `hvif_file_entry()` | Count and read the entries of a BXVI file. `hvif_file_count()` returns -1 for data that is not a BXVI file. `hvif_file_entry()` returns 1 or 0. |

| Return code | Value |
|---|---|
| `HVIF_OK` | 0 |
| `HVIF_BAD_VALUE` | 1: no icon, no image, or a size of 0 or over `HVIF_MAX` (1024) |
| `HVIF_NOT_HVIF` | 2 |
| `HVIF_NO_MEMORY` | 3 |

The modes are `HVIF_MODE_EXACT` (0), which matches vicon, `HVIF_MODE_CANVAS` (1), which is plain Skia source-over drawing, and `HVIF_MODE_WRAP` (2), which is combined with the exact mode. With `HVIF_MODE_WRAP`, a part-covered pixel's colour channel that passes 255 keeps its low 8 bits, as vicon's does.

The C++ interface `hvif::parse()`, `hvif::draw(canvas, icon, rect)` and `hvif::render_rgba()` does the same work. `set_mask_scale()` (1 to 8, default 4), `set_overlap_sum()` (default on) and `set_skia_stroker()` are tuning switches for tests. `hvif::dump()` writes a parsed icon as text, for debugging.

The scale is taken from the width alone, and `hvif_render()` applies its stride to the alpha plane only. Styles, shapes and transformers of an unknown kind are passed over by their length. A gradient type above 5 is read as linear. An open path is closed unless its shape has a stroke.

### 5.10 File formats

**Theme file (`Theme,fff`).** Lines of the form `Key: value` under `[Section]` headers. `|` starts a comment, a CR ends a line as an LF does, and keys ignore case. The sections are listed in [the style](#71-style).

**BXVI file (type &A6F).** A 16-byte header holds the magic `BXVI`, a version word of 1, a count, and the offset of the first entry. Each entry has a 28-byte header: its total length, a 12-byte name, its width, its height and its HVIF length. The HVIF data follows, padded to a word. Finding entry N walks the entries from the first.

**Tools file.** A sprite file whose sprites are named `bicon`, `cicon`, `ticon`, `ticon1`, `sicon`, `iicon`, `uicon`, `dicon`, `ricon`, `licon`, the title bar pieces `tbarlcap`, `tbarmidt`, `tbarmidb`, `tbarrcap`, the vertical bar pieces `vwelltcap`, `vwellt`, `vbart`, `vbarmid`, `vbarb`, `vwellb`, `vwellbcap`, the horizontal bar pieces `hwelllcap`, `hwelll`, `hbarl`, `hbarmid`, `hbarr`, `hwellr`, `hwellrcap`, and `hblip`, `vblip` and `blicon`. Most have a pressed variant named `p` plus the name, and a name with the suffix `22` is tried first. Optional colour tables `table_0` to `table_15` hold 256 pixels each. If any table is present, `table_2` is required: without it no tool is taken from the file and the furniture sizes fall back to their defaults.

### 5.11 Tools

The developer programs are:

| Program | Source | Purpose |
|---|---|---|
| lookdemo | `gfx/look/lookdemo.cpp` | Lays out `gfx/scenes/widgets.json` and draws it in each theme to PNG, with timings |
| lookcmp | `gfx/look/lookcmp.cpp` | Compares a BOX screenshot with a lookdemo picture |
| spritesheet | `gfx/spritesheet.cpp` | Draws every sprite of a file on a chequered PNG |
| sprcompare | `gfx/sprcompare.cpp` | Compares rosprite's plotting with RISC OS's OS_SpriteOp 52 |
| pngdiff | `gfx/pngdiff.cpp` | Compares two PNGs pixel by pixel |
| rofont_test | `gfx/rofont/rofont_test.cpp` | Loads every font, writes sheets, checks advances |
| hvif_test | `gfx/hvif/hvif_test.cpp` | Compares, times and renders icons against vicon |
| ro2ttf | `tools/ro2ttf.cpp` | Converts a RISC OS font to TrueType through rofont |

## 6. Interfaces required

| From | What |
|---|---|
| Skia m157 | The raster `SkCanvas`, `SkSurface`, `SkImage`, `SkPath`, `SkRegion`, `SkFont`, `SkCustomTypefaceBuilder`, `SkRuntimeEffect` (HVIF gradients), `SkTextBlob`, and the PNG codec. The static libraries `libskia.a`, `libfreetype2.a`, `libpng.a`, `libzlib.a` and `libskcms.a` come from the shared cache named by the `SKIA` make variable. |
| BOX's `A7232ToolChain/rosgd` checkout | The resources behind the `res/` symbolic links, and `ports/vicon` for hvif_test only |
| [Declaritive](K13-declaritive.md) | `json.c`, `spec.c` and `layout.c`, for lookdemo only |
| Linux | `open()`, `fstat()` and `read()` with `O_NONBLOCK`, `O_NOFOLLOW` and `O_CLOEXEC`; `opendir()`; `std::filesystem` |
| zig 0.15 | `zig c++ -target {aarch64,x86_64}-linux-musl -static` for the box builds |
| [Build and test](K20-build-test.md) | The top-level `Makefile`, `tests/suites.tab`, and `gfx/skia/skpdf.mk` |

### 6.1 Skia

Skia is built by `gfx/skia/build-host.sh` for the Mac and by `gfx/skia/build-box.sh` for `aarch64` and `x86_64` static musl, through the zig wrappers in `gfx/skia/zigtc/`. `gfx/skia/fetch-deps.sh` fetches FreeType, HarfBuzz, libpng, zlib, Expat and gn into the Skia checkout. The box build is an official build with FreeType bundled, libpng and zlib on, and fontconfig, HarfBuzz, ICU, the shaper, PDF, GL, Vulkan, Ganesh, Graphite and SVG all off.

`gfx/skia/skpdf.mk` compiles Skia's `src/pdf`, `src/pathops` and `src/utils/SkClipStackUtils.cpp` into `out/<target>/skpdf.a`, which is linked before `libskia.a`. [Printing](K19-printing.md) uses it.

### 6.2 Resources

| Path | Contents |
|---|---|
| `res/Themes/` | 24 directories: AcornFlat, Agate, Archimedes, Cube, Facet, Granite, Graphite, Harbour, HighContrast, Icons, Iyonix, Lattice, Mica, Morris4, Nord, Paper, Pewter, PewterTeal, Pinstripe, Slab, Sovereign, Ursula, Weft and Win2K. A theme directory may hold `Theme,fff`, `Sprites,ff9` (also `SpritesA2`, `Sprites22` or `Sprites11`), `SpritesV,a6f` and `Tools,ff9`. The sprite themes Iyonix, Morris4, Sovereign and Ursula have no `Theme,fff`. `Icons` is not a theme but an icon set (`SpritesA2,ff9` and `SpritesV,a6f`) that other themes name in `Theme.Icons`. |
| `res/Wimp` | The Wimp's own `Sprites,ff9`, `SpritesV,a6f`, `Tools,ff9`, `Templates,fec` and `Messages` |
| `res/Fonts/` | Corpus, Homerton, Trinity, Pinpoint, WIMPSymbol, `Messages1` and `Encodings`, and ROSLIN's own `System/Pixel` |
| `res/AppIcons/SpritesV,a6f` | ROSLIN applications' vector icons |
| `res/TypeSprites/` | File-type sprites for the ROSAPPS applications |
| `res/Wallpapers` | Backdrop tiles |

Most of these are symbolic links into the BOX checkout. ROSLIN's own themes (AcornFlat, Agate, Archimedes, Facet, Harbour, Lattice, Mica, Pinstripe, Slab and Weft), the `System.Pixel` font, `res/AppIcons` and `res/TypeSprites` are real files, except that Pinstripe's `SpritesV,a6f` is a link to BOX's. `tools/mkacornlook.py` generates `System.Pixel` and the `Tools` and `Sprites` files of the Archimedes and AcornFlat themes. `tools/mktypesprites.py` (its `pick` form) generates the files in `res/TypeSprites`.

## 7. Data structures

### 7.1 Style

`Style` (`gfx/look/look_internal.h`) holds a theme's settings in about 120 fields. The Theme file sections fill it as follows.

| Section | Settings |
|---|---|
| `Chrome` | Style (`painted` makes a painted theme), TitleHeight, ScrollWidth, BorderWidth, Radius, Shadow, RoundBottom, Bevel, BevelLight, BevelDark, Focus |
| `Title`, `Title.Focus`, `Title.Unfocused` | fills, text colours, bevel, font, alignment |
| `Buttons` | Set (glyphs, dots, boxes, platinum, raised, outlined), Layout, Face, Colour, ColourUnfocused (the marks in a window without the input), HideUnfocused, PressedGlyph, Iconise |
| `Buttons.Action` | the shape (acorn, raised, flat, rounded, platinum, capsule), edge, ring, default button colours, pressed and border colours |
| `Scroll` | Style (classic, slim, channel, platinum, elevator, boxed), track, thumb, grip and arrow colours, ThumbUnfocused, ArrowUnfocused, HideUnfocused |
| `Window` | outline, frame, well, FrameMoves, ResizeBar, Tile, VisualFlags, Borders |
| `Menus` | background, text, highlight, separators, bevel, title colours, cells, font |
| `Iconbar` | background and text |
| `Fields` | Style (acorn, sunken, flat, outline, platinum), face, edge, focus, selection |
| `Controls` | Style (sprites, flat, sunken, raised, outline, platinum), mark (tick or cross), face, edge, accent, mark colour |
| `Theme` | Icons, Vectors, Accent, Highlight, Tint, Font, Base; any other key in this section (such as Name or Author) is accepted and ignored |
| `Texture NAME` | a procedural texture's kind and parameters |

The terms used in the table are:

- A **painted theme** draws its furniture by code from the style's colours and finishes. A **sprite theme** draws its furniture from a Tools sprite file, as RISC OS 5.30's own looks (Classic, Iyonix, Morris4, Sovereign and Ursula) do.
- The **controls** are the window furniture, buttons, writable fields and option, radio, adjuster and pop-up icons.
- A **fill** is a plain colour, `gradient A B`, `stripes A B`, `across A B`, `hatch A B` or `ridges A B LIGHT`, optionally followed by `texture NAME` and `profile ...` clauses.
- A **finish** is a texture name and a shading profile applied to one part (focused title, unfocused title, menu title, button, arrow, track, thumb, pressed thumb, frame, action button). A profile is a list of up to 8 stops, each a position in per cent and a light offset. The profile names are flat, raised, sunken, rod, groove, channel and halves.
- The **tint** (`Theme.Tint &RRGGBB [amount%]`, default 35%, or `Theme.Tint none`) pulls every listed colour towards one hue while keeping its light and shade.
- The **accent ramp** (`Theme.Accent`) is seven colours from light to dark, or one colour expanded to seven. Colours may name `accent0` to `accent6`, `accent` (which is `accent3`) and `highlight`.
- The **visual flags** are the `*WimpVisualFlags` bits. The default is 0x48. A `Window.VisualFlags` line starts from 0x40, so a theme that has one keeps RemoveIconBoxes (0x08) only if it names it.

A style holds up to 16 textures (`WIMP_TEXTURES`) and finishes of up to 8 stops (`WIMP_STOPS`).

### 7.2 State

`State` (`gfx/look/look_internal.h`) is a Look's whole state. It holds:

- the paths, the theme's name and directories, and the log of the last load;
- the style, the button colours `vf_theme[11]`, and the visual flags `threed`;
- a separate `State` for a controls theme, when one is loaded;
- the tool sprites and the furniture sizes;
- the user's icon set and the sprite areas `rom`, `own` and `ram`;
- the vector icons and the rendered ones;
- the caches of derived and made sprites, texture maps and tiles;
- the loaded fonts and their handles (handle 0 is reserved);
- the canvas, the damage region, the screen height and the pixel offsets.

### 7.3 Tools and Furn

`Tools` holds 53 tool slots (`TOOL_SLOTS`), each a sprite with its mask and 8 bpp flags, the colour tables `[16][256]`, the measures of the title and scroll bar sections, and an image cache keyed by slot, table and tint.

`Furn` holds the furniture sizes in OS units:

| Field | Size |
|---|---|
| T | title bar height |
| V | vertical scroll bar width |
| H | horizontal scroll bar height |
| B, C, I | back, close and iconise icon widths |
| L, R, U, D | left, right, up and down arrow sizes |

### 7.4 Draw

`Draw` (`gfx/look/look_draw.h`) is the painter's state for one thread. It holds the clip box, the window's shape as a region, the graphics colours, the current window and its title and work colours, eight true-colour slots, the border type and highlight, the line spacing, the font colours, the sprite name and validation string of the icon in hand, the caret flags, and the menu and title font handles. It is the `thread_local` variable `D`, beside the `thread_local` pointer `S_` to the current `State`.

### 7.5 Other structures

| Structure | Where | Contents |
|---|---|---|
| `Texture` | `gfx/look/look_internal.h` | a 16-character name, the kind and its parameters (contrast, scale, period, seed, relief, fine, width, thread, rings, cell, edge, veins, turbulence, angle, depth, grain, motif) |
| `LookOver` | `gfx/look/look_internal.h` | the parsed overrides: 16 Wimp colours and 7 accents, each with a set flag, the highlight, icons, font and menu font with sizes, shade |
| `rofont::Font` | `gfx/rofont/rofont_skia.h` | name, directory, typeface, fill rule, transform, advance and outline flag for each glyph, the Latin-1 map, kerns keyed by `(left << 16) \| right`, the IntMetrics flags and miscellaneous area |
| `hvif::Icon` | `gfx/hvif/hvif_skia.cpp` | styles (a colour, or a gradient with its matrix, stops and 256-entry lookup table), paths (points with in and out controls), shapes (style, paths, transform, transformers, level-of-detail range) |
| `PreviewScene`, `PreviewImage` | `gfx/look/look_preview.h` | the scene to draw (backdrop, tile, sprite files, drive, applications) and the result (size, pixels, load and draw times) |

### 7.6 The Wimp palette

`rosprite::wimp_palette` holds the 16 Wimp colours as `&BBGGRR00` words, one set for each process. The defaults (`wimp_palette_default`, in `gfx/sprite_skia.cpp`) are the RISC OS greys from white to black (FFFFFF, DDDDDD, BBBBBB, 999999, 777777, 555555, 333333, 000000) followed by dark blue, yellow, green, red, cream, dark green, orange and light blue.

## 8. Behaviour

### 8.1 The lifecycle of a Look

```mermaid
stateDiagram-v2
    [*] --> Empty : constructed
    Empty --> Ready : load succeeds
    Empty --> Broken : load fails
    Ready --> Ready : icon_sprites or area_sprites
    Ready --> Ready : load succeeds
    Ready --> Broken : load fails
    Broken --> Ready : load succeeds
    Ready --> Drawing : begin
    Drawing --> Ready : draw calls end
```

1. A new Look reserves font handle 0 and has nothing loaded.
2. `load()` rebuilds the state from scratch, but keeps the fonts it has loaded and their handles, so that a handle stays valid after a theme change. On success the Look is ready to measure and draw.
3. On failure the state may be partly reset. For this reason wimpd loads a theme into a probe Look first.
4. To draw, a caller calls `begin()`, optionally `damage()` and `set_print()`, and then the draw calls.
5. `icon_sprites()` and `area_sprites()` add to the RAM area at any time and clear the made and derived caches.
6. A later `load()` replaces everything except the RAM area. It also drops the vector icons that `icon_sprites()` took from BXVI files, because those are held with the theme's vector icons. wimpd and libriscos therefore apply their icon files and sprite areas again after each load.

### 8.2 Loading a look

`Look::load()` proceeds as follows.

1. It parses `paths.over` into a `LookOver` and installs it for the duration of the load.
2. It sets `wimp_palette` from the user's `wimpcolour` lines, and from `wimp_palette_default` elsewhere.
3. It splits the specification at `+` into a theme and controls. It drops the controls when they equal the theme, ignoring case, or when both name the ROM look.
4. When there are controls, it builds a separate state for them. It fails with `Theme 'X' (the controls) not found` when their directory is missing.
5. For a theme other than Classic, it checks that the theme's directory exists. It fails with `Theme 'X' not found` when it does not.
6. It sets the style to its defaults, clears the textures and caches, and reads the Theme file (see [8.3](#83-reading-a-theme-file)).
7. It chooses the Tools file: the theme's own, else the base theme's, else the Wimp's own.
8. It chooses the sprite areas and the vector layers (see [8.4](#84-choosing-the-sprite-areas)).
9. With controls, it copies the controls theme's whole style, then restores the desktop's menus, icon bar, work-area tile and background textures, accents and highlight, tint, textures, icon sets and desktop and menu fonts. Textures that the controls' finishes name are copied in under the name `~name`. The visual flags for menus and the icon bar (bits 1, 2, 4 and 9) stay the theme's, and the rest come from the controls theme. The Tools file becomes the controls theme's (or its base theme's), else the Wimp's own.
10. It reads the Tools file's colour tables and slots, and sets the furniture sizes. A missing size is 40 OS units. A painted theme's `Chrome.TitleHeight` sets the title bar height and the back, close and iconise widths, and its `Chrome.ScrollWidth` sets the scroll bar sizes and the arrow sizes. A sprite theme whose Tools file has a back icon but no iconise icon gets an iconise width of 0.
11. It loads the desktop font: the user's `font` if found, else `Theme.Font`, else Homerton.Medium at 12 pt. It fails with `no desktop font (Homerton.Medium) under DIR` when none loads.
12. It loads the title and menu font. The user's `menufont` overrides `Title.Font` and `Menus.Font`.

```mermaid
sequenceDiagram
    participant C as Caller
    participant L as Look
    participant T as Theme files
    participant R as Sprite and font files
    C->>L: load(paths, spec)
    L->>L: parse overrides, set palette
    L->>T: read controls theme
    L->>T: read Base chain, then theme
    L->>R: choose Tools, Sprites, SpritesV
    L->>R: load desktop and menu fonts
    L-->>C: true, or false with err
```

### 8.3 Reading a Theme file

`read_theme()` (`gfx/look/look_theme.cpp`) reads a theme directory in two passes.

1. The first pass looks only for `Theme.Base`. When it names a theme other than Classic and the depth is below 4, the base theme is read first, recursively.
2. The second pass applies every key with `style_key()`. An unknown key is logged as `unread setting S.K`.
3. Each setting is read with the current tint undone and then has the tint put back. A `Theme.Tint` line undoes the old tint and applies the new one.

A theme directory with no Theme file loads silently from its Sprites and Tools alone. The sprite themes Iyonix, Morris4, Sovereign and Ursula load this way.

When `Paths::wimp_nov3` is set, the reader ignores the keys that an earlier BOX Wimp does not read. lookdemo's `--wimp-nov3` option sets it, so that lookdemo's pictures can be compared with screenshots of that Wimp.

### 8.4 Choosing the sprite areas

1. The ROM area comes from a Sprites file, trying the suffixes `A2`, `22` and none in that order. The directory searched is that of `Theme.Icons` when the theme names an icon set. Otherwise it is the theme's own directory, or the base theme's when the theme's own has no Sprites file. When no file is found there, the ROM area is the Wimp's own Sprites file.
2. The own area is the Wimp's own Sprites file, read when the ROM area came from a theme and differs from it.
3. The vector layers are applied in order, each replacing names in the one before: the Wimp's `SpritesV` (left out for a theme other than Classic that is not painted), then the icon set's (`Theme.Vectors`, else `Theme.Icons`), then the theme's own `SpritesV`.
4. The user's `icons NAME` line replaces the last two layers with the `SpritesV` of theme NAME. When that file is missing, the log says so.

### 8.5 Looking up a pool sprite

`pool_find()` (`gfx/look/look_res.cpp`) looks a name up in this order.

1. It lower-cases the name and tries the made sprites.
2. A name of the form `name@N`, with N of up to 3 digits, is the base sprite turned N degrees clockwise about its centre, at the same size, with Mitchell sampling. N is taken modulo 360, and a turn of 0 returns the base sprite. A base sprite over 1024 pixels a side is not turned. The result is kept in the made cache.
3. When a controls theme is loaded and the name is a control sprite (`optoff`, `opton`, `radiooff`, `radioon`, `gright`, `pgright`, `gdown`, `pgdown`, `up`, `pup`, `down`, `pdown`, `left`, `pleft`, `right`, `pright`), it looks in the controls state.
4. It tries the vector icons. An icon is rendered at its stated size in exact mode and kept. When the kept icons would pass 64 Mi pixels, the lookup falls through to a bitmap of the same name.
5. For `!taskmanager` in a painted theme with a thumb colour, it recolours the grey cog from the bitmap areas towards the thumb colour, darkening a pale colour first. The result is kept in the made cache.
6. It tries the RAM area (`*IconSprites` files and tasks' areas), then the ROM area, then the Wimp's own area.

```mermaid
flowchart TD
    A["name"] --> B["made and turned sprites"]
    B --> C["controls theme"]
    C --> D["vector icons"]
    D --> E["tinted Task Manager cog"]
    E --> F["RAM area"]
    F --> G["ROM area"]
    G --> H["Wimp's own area"]
```

### 8.6 Drawing a window

`draw_window_impl()` (`gfx/look/look_furn.cpp`) draws one window.

1. It saves the canvas and maps the window's colour bytes through the Wimp palette.
2. For a painted theme with `Chrome.Shadow`, on a window with a title that is not a child, a pane, a backdrop or the icon bar, it darkens the pixels in place around the window's outline. The shadow is offset downwards by a third of its size and fades out over its size. Only the damage region is touched.
3. It computes the outline (the visible area grown by 2 OS units, or only on the sides with furniture when the title foreground colour is none, plus the title, the scroll bars, the frame and the resize bar) and the shape (the outline less the round-corner notches, clipped to the parent for a child window).
4. It draws the furniture, either from tool sprites (title bar caps and sections, arrows, wells and sliders) or painted (gradients, stripes, ridges, bevels, finishes, and the chosen scroll bar style).
5. Unless work colour 3 is none or the window's work is external, it fills the work area and lays the work-area tile. In a painted theme it then draws the outline's edges at the round corners.
6. It calls the task's drawing function with the work area's screen origin.
7. Unless the window's work is external, it draws the icons (see [8.7](#87-drawing-icons)). Icons that hold the caret, and writable icons (button types 14 and 15), are filled and clipped to their boxes, and the caret is drawn in the icon that holds it.
8. For a menu it draws the separators: the dotted lines under dotted items, and in a themed menu the bevel and the cell borders.
9. It restores the canvas and smooths the round corners by blending the outline colour into the notch pixels by coverage.

The active look of a window follows its `WF_FOCUS` flag. When the theme sets `Chrome.Focus front`, it follows `Window::front` instead. `Look::focus_front()` reports the setting only for a painted theme.

`draw_work()` draws the work-area fill and tile (unless work colour 3 is none), the task's drawing and the icons, clipped to the visible area. It draws no furniture, shadow or corners. It draws external work too, which is how a task draws the surface that `draw_window()` leaves out.

```mermaid
sequenceDiagram
    participant W as Caller
    participant L as Look
    participant K as Canvas
    participant T as Task drawing
    W->>L: draw_window(w, task)
    L->>K: darken shadow pixels
    L->>K: furniture
    L->>K: work area fill and tile
    L->>T: task(origin_x, origin_y)
    T->>K: task_* calls
    L->>K: icons, caret, separators
    L->>K: smooth corners
```

### 8.7 Drawing icons

For each icon that is not deleted, the look parses its validation string, decides its colours, and draws it.

The validation commands are:

| Command | Meaning |
|---|---|
| `L[n]` | Wrapped text, n OS units between lines (default 40) |
| `F` | Font colours: two hexadecimal digits, background then foreground |
| `R t,h` | Border type t and highlight h. A type of 8 or more, or `Window.Borders flat`, becomes 0 |
| `C` | True colours: up to 8 hexadecimal values separated by `/` |
| `S` | Sprite names; the second, after a comma, is used when selected |
| `D` | Password character |

The colour rules are:

1. The foreground and background come from flag bits 24 to 27 and 28 to 31, or from the `F` command for a font icon (default 7 on 0).
2. The theme may override them: menu text and background in themed menus, button colours, the field face, the default button fill, and the icon bar text and background.
3. A selected icon with border type 5 or 6 uses the second background. A selected filled or sprite icon swaps its foreground and background, or uses the menu highlight. Any other selected icon has its colours EORed against the work background. A selected icon that is shaded has its colours swapped as well. An icon that is not selected, not filled and neither a sprite nor a font icon has the work background.
4. A shaded icon has each colour moved to its luma grey, halfway towards white. The luma is ((77r + 150g + 28b + 127) * 257 + 256) >> 16, and the shaded value is 255 - ((255 - y) >> 1).
5. A selected sprite is drawn inverted in HSV, unless its `S` command gave a second name to show instead. A shaded sprite maps each grey y to 0xB0 + y * (0xFF - 0xB0) / 256.

A sprite icon that is not indirected and whose sprite is missing draws nothing, neither text nor border.

### 8.8 Painting text

`paint_text()` (`gfx/look/look_draw.cpp`) draws a string in a font.

1. The size in pixels is size16 * 5 / 64, which is 90 dots per inch.
2. The baseline lies on the top edge of the pixel row that holds y. A pixel font (Pinpoint at 16 pt) is moved down 1 pixel.
3. Pen positions come from the IntMetrics advances in millipoints (advance * size16 / 16), without kerning. A width in OS units is (millipoints / 800) * 2, which rounds down to whole pixels.
4. In print mode, the text is a Skia text blob with the Latin-1 characters as UTF-8 clusters, so that a PDF keeps the text.
5. In blend mode, the glyphs are drawn anti-aliased onto the canvas.
6. Without blending (the Font Manager without FontBlending), the coverage is drawn into an 8-bit surface, quantised to 16 levels, and the mix of foreground and background is drawn where the coverage is not 0.

Text is unblended when visual flag 0x40 is set or its icon is filled. Titles in a font and `task_text()` always blend. A character among &80, &84 and &88 to &8B that the font lacks is drawn from WIMPSymbol.

The UTF-8 calls (`textop_width_utf8()`, `font_width_utf8()`, `text_glyphs_utf8()` and `task_text_utf8()`) read a valid UTF-8 sequence as its character and any other byte as Latin-1. A character the font lacks comes from Sidney, then Selwyn, then the drawn lines and blocks, then the system's font set in a program that called `use_font_set()`, and else is a hollow box.

### 8.9 Laying out a menu

`Look::build_menu()` lays a menu out as Wimp_CreateMenu does.

1. The width is the widest item text in the menu font, compared with the title's first 12 characters in the desktop font, plus 18 OS units. A writable item keeps a wider given width. A sprite item counts by its sprite's width. A key at the end of an item, after a tab or spaces, is measured apart and drawn at the right.
2. The tick and arrow columns are 32 OS units wide with 3D borders (visual flags bit 0), and 24 otherwise. The border is 4 or 0. The item height is 44 by default, plus the gap.
3. Each item makes three icons: the tick sprite (character `\x80`), the text and the submenu arrow (character `\x89`). A dotted item adds 24 OS units below it.
4. The result is a `WK_MENU` window with extent {0, E, 0x0FFFFFFF, 0} and visible area {x + 2, y + E, x + W + 2A + 2, y}.

### 8.10 Laying out the icon bar

1. `iconbar(screen_w)` makes a window with colours {7, 2, 7, 1, 4, 2, 2, 0}, visible area {2, 2, screen_w - 2, 132}, extent {0, -24, screen_w, 108} and a vertical scroll of 108. Visual flags bit 9 (no icon bar border) drops the inset and the title colour.
2. `iconbar_icon()` makes an icon with its sprite above its text, flags 0x1700310B, validation `S` plus the sprite name, and box {0, -16, w, 20 + sprite height}. w is the sprite width, or the text width plus 4 when there is text and that is wider. A sprite that is not in the pool counts as 68 by 68 OS units.
3. `iconbar_layout()` places the first `left_count` icons from the left and the rest from the right, 16 OS units apart.

### 8.11 A theme change in wimpd

```mermaid
sequenceDiagram
    participant U as Appearance or *WimpTheme
    participant S as wimpd Wimp thread
    participant P as probe Look
    participant C as compose thread
    participant T as each task
    U->>S: WD_SET_THEME
    S->>P: load(theme)
    P-->>S: ok or error
    S->>S: load live Look, reapply pool
    S->>S: publish mirror
    S->>T: Message_WimpThemeChanged
    T->>T: reload own Look
    C->>C: sync_look from scene
```

1. `*WimpTheme`, the requests `WD_SET_THEME` and `WD_CTL_THEME`, or the `theme` and `controls` lines of `Choices/Appearance` ask for a theme. wimpd refuses with `WE_BAD_PATH` a requested name that is empty, longer than 63 characters, contains `/` or starts with `.`.
2. wimpd loads the theme into a probe Look with the user's override lines. A failure changes nothing and returns the error.
3. wimpd loads its live Look and applies every `*IconSprites` file and pool area again, within its pool limit.
4. wimpd publishes the [mirror](../glossary.md) and broadcasts Message_WimpThemeChanged (0x53D00) with the 64-byte theme name. Every open window is invalidated, and the mirror is published again.
5. Each task's libriscos reloads its own Look when the message arrives.
6. The compose thread's Look follows the scene's theme and override lines in `Composer::sync_look()` (`wimpd/compose.cpp`).

If `THEME+CONTROLS` fails while reading the choices file, wimpd falls back to the theme alone. `WD_SET_LOOK` passes new override lines through `look_over_lines()` and loads the current theme again in the same way. If that load fails, wimpd restores the previous lines. The requests and the mirror fields are specified in [the Wimp protocol](K02-wimp-protocol.md).

### 8.12 Adding sprites to the pool

`Look::icon_sprites()` adds a file named by `*IconSprites`.

1. It reads the file with `read_plain()`, a limit of 8 MiB and links not followed.
2. Data that starts with `BXVI` is read as vector icons. The sizes that its first 4096 entries state are added up, and when the total passes the pixel limit (32 Mi by default) nothing is taken from the file. An entry with a width or height of 0 or over 1024 pixels is skipped. Each icon taken replaces a vector icon of the same name, and the made and derived caches are cleared.
3. Other data is read as a sprite area with the same pixel limit. `add_area()` replaces RAM sprites of the same name (case ignored) or appends them, and clears the made and derived caches.

### 8.13 Decoding a sprite

`read_one()` (`gfx/sprite_skia.cpp`) decodes one sprite.

1. A mode word below 256 is a numbered mode from the 54-entry table, which gives the bits per colour, the bits per pixel and the eigen factors.
2. Otherwise bit 0 must be set. In the RISC OS 5 form bits 27 to 30 hold 15 and no bits of 0xF000E are set. The eigen factors are in bits 4 and 5 (x) and 6 and 7 (y), the flags in bits 8 to 15 and the type in bits 20 to 26, where a type of 0 means 6. A RISC OS 5 word with flags that its type cannot have, or a type over 18, is read in the older form. In the older form the type is in bits 27 to 30, and the horizontal and vertical resolutions are in bits 1 to 13 and 14 to 26, each 180, 90, 45, 22 or 23 dots per inch.
3. The types are given below. Flags bit 14 swaps red and blue, and flags bit 15 marks alpha. Mode bit 31 means an 8-bit alpha mask.
4. A sprite with its own palette uses it. An old 16-entry palette on an 8 bpp sprite means the default 256 colours. With no palette, 8 bpp uses the default 256 colours and fewer bits use the Wimp colours (1 bpp maps {0, 7}, 2 bpp maps {0, 2, 5, 7}).
5. An old-format mask has the image's bits per pixel. A new-format mask is 1 bpp. An alpha mask is 8 bpp.
6. An error stops that sprite only. A short header, bad geometry (a height or a row width over 16384, or offsets outside the sprite), no width, too many pixels, an unknown mode or type, or an image or mask beyond the sprite each leave the sprite out. The area's error then holds `NAME: reason`, and several such entries are joined by `; `.

| Type | Pixels |
|---|---|
| 1 to 4 | paletted at 1, 2, 4 and 8 bpp |
| 5 | RGB 5:5:5 |
| 6 | RGB 8:8:8 with a spare byte |
| 7 | CMYK |
| 8 | 24 bpp |
| 10 | RGB 5:6:5 |
| 16 | RGB 4:4:4:4 |

When a sprite is plotted at a different size, rosprite chooses source pixels by the SpriteExtend rule. When shrinking it takes source pixel (k + 1) * d / m - 1, and when enlarging it takes k * d / m, with rows counted from the bottom.

### 8.14 Loading a font

`rofont::load()` reads an outline font.

1. It reads the IntMetrics file (`IntMetrics<n>` or `IntMetric<n>`) for the advances, kerns and misc metrics.
2. It reads the Outlines file. A file that does not start with `FONT` must be of the `\M` kind, which redirects to another font's outlines through a matrix of six numbers. Obliques are made this way. A second redirection is refused as `not an outline file`.
3. The outline data must be at least 64 bytes, of version 4 to 8, with the magic `FONT`. A non-zero byte 4 marks a bitmap font, which is refused. The version 8 layout is detected from its four offsets and not from the version byte, and its fill flag bit 2 means non-zero fill.
4. The glyph count is the larger of 32 times the number of chunks and the IntMetrics map size, capped at 65536.
5. The encoding is the font's own `Encoding` file, else `Encodings/_Base<n>` (n from the name `IntMetrics<n>`), else `_Default`. Latin-1 is mapped by glyph name. When fewer than 10 of A to Z map, the font is a symbol font and Latin-1 maps to itself, as it does when the encoding has no names or `Latin1` is short. `Options` gives the encodings and the `\M` root. A Unicode map beyond Latin-1 is built too, for `glyph_of()`.
6. Bold is detected from `bold` or `black` in the name, and italic from `italic` or `oblique`.
7. The glyphs become an `SkTypeface` through `SkCustomTypefaceBuilder`.

### 8.15 Rendering an HVIF icon

HVIF draws on a 64 by 64 unit grid.

1. The reader parses the styles (colours, and gradients with lookup tables), the paths (points with in and out controls) and the shapes (a style, paths, a transform, transformers and a level-of-detail range). The transformers are affine, contour, perspective and stroke.
2. A shape is drawn when the scale is at least its minScale and is either at most its maxScale or its maxScale is 4 or more.
3. In exact mode each shape is flattened and stroked by HVIF's own rules into device-pixel pieces. Coverage is drawn at the mask scale times the size and averaged.
4. Colours are composited in linear light (8-bit gamma 2.2). Shapes are drawn in passes, and a new pass begins before each shape whose style has transparency. Within a pass the topmost shape takes its coverage of a pixel first, and the shapes below share what is left.
5. Past 500000 points or 128 times the icon's area of coverage, the render throws `TooBig`, which the C interface returns as `HVIF_NOT_HVIF`.

In canvas mode the shapes are drawn with plain Skia source-over drawing.

### 8.16 Textures

`gfx/look/look_texture.cpp` makes the procedural textures grain, granite, brushed, marble, paper, linen, wood, stripes, checks, tiles and emboss from integer arithmetic only. `texture_tile()` makes a texture's tile once for each surface. Its period is a power of 2 from 32 to 256. `finish_tile()` applies a finish's profile to it, for 1 to 512 pixels across. Fills and finishes refer to textures by name.

### 8.17 The caret

`wimp_caret()` (`gfx/look/look_draw.cpp`) draws the caret by EOR on the raster pixels. Its argument is Wimp_SetCaretPosition's R4.

| Bits of R4 | Meaning |
|---|---|
| 0 to 15 | height, a signed number |
| 16 to 23 | colour, of which the low 4 bits are used, when bit 26 is set |
| 24 | a VDU 5 caret |
| 25 | invisible |
| 27 | as bit 26: the colour is taken as a Wimp colour |

The colour is EORed against Wimp colour 0, and the default is Wimp colour 11. In an icon the caret is always colour 11 and is clipped to the icon. A height of 0 or less draws nothing. Without bit 24 the caret is drawn in the Font Manager's pattern, one pixel wide. A caret of 16 pixel rows or more gets small serifs at each end, and one of 24 rows or more gets wide serifs. A VDU 5 caret is a vertical line with a bar across each end from x - 2 to x + 2 OS units. The middle pixel of each bar is EORed twice and keeps its colour.

## 9. Concurrency and resources

The library has no locks. The painter's state (`D`) and the current state pointer (`S_`) are `thread_local` (`gfx/look/look_draw.h`), as are `plot_discs`, `scrollclip`, `pad_colour` and `pfocus`, and every Look entry point that measures or draws sets `S_` before it does anything. Different threads can therefore use different Looks at once (K10-R19). The theme reader's globals are `thread_local` too.

wimpd uses this. Its Wimp thread measures with one Look (`outline()`, `hit()`, menus, the icon bar), and its compose thread draws with another, which it brings up to date from the scene's theme, override lines, icon files and pool areas. The compose thread never opens a file named by a task. It uses the bytes that the Wimp thread read. [The presenter and the displays](K11-presenter-display.md) specifies the compose thread.

Some state is shared by the whole process:

- `rosprite::wimp_palette` is one global, written by every `Look::load()`. Two Looks loaded with different `wimpcolour` lines in one process share one palette, and the last load wins.
- The preview cache and its private Look are process globals and are not thread safe. The preview calls save and restore `D` and `S_`.
- hvif's point and coverage budgets are `thread_local`, but its mask scale, overlap and stroker switches are plain globals.
- `rofont::draw_text()` uses `thread_local` buffers.

Each Look owns its memory: the sprite areas, the rendered vectors, the made and derived sprites, the tiles and the fonts. The limits in [section 13](#13-limits-and-performance) bound them.

## 10. Errors and failure

`Look::load()` returns false and sets its error string in three cases.

| Message | Cause |
|---|---|
| `Theme 'X' not found` | The theme's directory is missing |
| `Theme 'X' (the controls) not found` | The controls theme's directory is missing |
| `no desktop font (Homerton.Medium) under DIR` | No desktop font can be loaded |

Other failures during a load are written to the state's log and do not fail it: unknown theme keys (`unread setting S.K`), fonts that fail to load, vector files past their pixel limit, and a user icon set with no `SpritesV`. `describe()` returns the log.

Sprite reading reports errors in `Area::error`:

- `read_bytes()` fails with `too short` or `bad first offset`, and stops at the first sprite whose size is bad or which runs past the data, with `sprite N beyond the file` or `sprite N bad size`.
- A sprite that fails to decode is left out and named in the error, and reading goes on.
- `read_file()` fails with `cannot open PATH`.
- `icon_sprites()` fails with `cannot read PATH` when `read_plain()` refuses the file. Otherwise it fails with `the icons are too big` or `no icons` for a BXVI file, and with the area's error or `no sprites` for a sprite file, each followed by ` in PATH`.
- `area_sprites()` fails with the area's error or `no sprites in the area`.

`rofont::load()` fails with `no Outlines or IntMetrics file`, or with one of the following after the font's name and `: `: `cannot read IntMetrics`, `IntMetrics too short`, `IntMetrics version N`, `IntMetrics map`, `IntMetrics arrays`, `cannot read outlines`, `not an outline file`, `a bitmap file, not outlines`, `outline file version N`, `design size 0`, `outline file is neither FONT nor \M`, `\M font X not found` and `no glyphs`.

The HVIF C functions return `HVIF_BAD_VALUE`, `HVIF_NOT_HVIF` or `HVIF_NO_MEMORY`. `TooBig` becomes `HVIF_NOT_HVIF`, and any other exception becomes `HVIF_NO_MEMORY` (K10-R17).

In wimpd a failed theme load leaves the desktop unchanged, because the theme is tried in a probe Look first.

## 11. Configuration

| Setting | Effect |
|---|---|
| `SKIA` make variable | The Skia build to link; default `BOX/caches/shared/skia-m157` |
| `ROSGD`, `DECL` make variables | The BOX and Declaritive checkouts for the tools in `gfx/look`, `gfx/rofont` and `gfx/hvif` |
| `FONTS`, `DISC`, `TTF`, `TTF2` | Font directories for `make check` in `gfx/rofont` |
| `HAIKU` | Haiku's icon sources for `make haiku` in `gfx/hvif` |
| wimpd `--res DIR`, `$ROSLIN_RES` | The resource directory. wimpd takes `--res DIR`, else `$ROSLIN_RES`, else the compiled-in `ROSLIN_DEFAULT_RES` (`$(CURDIR)/res`). |
| wimpd `--theme NAME` | The starting theme, `THEME` or `THEME+CONTROLS` |
| wimpd `--choices FILE` | `Choices/Appearance`: `theme`, `controls`, `backdrop`, `wallpaper`, `blank`, and the override lines |
| `WD_SET_LOOK` | Sends new override lines to wimpd |
| `Paths::wimp_nov3` | Reads Theme files as an earlier BOX Wimp reads them (see [reading a Theme file](#83-reading-a-theme-file)) |
| `THEMETEST_ONLY=A,B` | Limits the suite themetest to some themes |
| `PLATINUM_REF`, `ROSLIN_ROOT` | Reference and root directories for the suite platinumtest |

wimpd looks for `Themes`, `Wimp` and `Fonts` under the resource directory. Only when no resource directory is named at all, and no `ROSLIN_DEFAULT_RES` is compiled in, does it use the BOX checkout's `rosgd` tree at `../A7232ToolChain/rosgd`. A wimpd that cannot load its starting theme exits. libriscos uses a non-empty `$ROSLIN_RES`, else `ROSLIN_DEFAULT_RES`.

The top-level `Makefile` compiles the library with `-std=c++20 -O2 -DSK_RELEASE` and libc++'s extensive hardening, without `NDEBUG`, and adds `-DSK_R32_SHIFT=16` on Linux. The developer Makefiles in `gfx/look`, `gfx/rofont` and `gfx/hvif` build their own tools separately.

## 12. Security

The look reads files whose names other tasks may have chosen, such as `*IconSprites` files and backdrop tiles. It guards them as follows.

- `rosprite::read_plain()` opens a file once with `O_NONBLOCK` and `O_CLOEXEC`, and with `O_NOFOLLOW` for `*IconSprites`. It accepts only a regular file no larger than its limit, and reads no more than the size the file had when it was opened. It never waits on a pipe, a device or a directory (K10-R11).
- wimpd's compose thread never opens a file named by a task.
- Every allocation has a limit: pixels for each sprite and each area, pixels for icon files, the rendered vector cache, and points and coverage for each HVIF render. These stop a few bytes of hostile input from asking for gigabytes.
- The sprite decoder checks that the image and mask lie inside the sprite and that the wastage leaves at least one pixel.
- `hvif_file_entry()` checks each entry's length.
- The user's icon set, font and menu font names are refused when they contain `/` or start with `.`, and `look_over_lines()` also drops an `icons` name containing `..`. These names cannot leave the Themes or Fonts tree.

`Look::load()` does not check the theme name itself for `/` or `..`. The theme name comes from wimpd or from the user's choices file. wimpd refuses a requested theme name that contains `/` or starts with `.` before it calls `Look::load()`.

## 13. Limits and performance

| Item | Limit |
|---|---|
| One sprite | 64 Mi pixels (`MAX_SPRITE_PIXELS`); height and row width at most 16384 rows and 16384 words |
| One sprite area, by default | 256 Mi pixels |
| A sprite file read by `read_file()` | 1 GiB |
| An `*IconSprites` file | 8 MiB and 32 Mi pixels |
| wimpd's whole pool | 32 Mi pixels (`wcomp::MAX_POOL_PIXELS`) |
| Icons from one BXVI file | 4096 (`VEC_FILE_ICONS`) |
| One vector icon | 1 to 1024 pixels a side (`HVIF_MAX`) |
| Rendered vector icons kept | 64 Mi pixels (`VEC_MADE_PIXELS`) |
| One HVIF render | 500000 points and 128 times the icon's area of coverage |
| Made and turned sprites | 512 entries, then the cache is cleared |
| Preview pictures | more than 150 clears the cache; 16 to 2048 pixels a side |
| Theme `Base` chain | at most 4 base themes below the named theme |
| Override text | 480 bytes |
| Section names; `Section.Key` strings | under 48 and under 96 characters |
| Font names; texture names | under 40 and under 16 characters |
| Textures; profile stops | 16; 8 |
| Menu title; sprite names | 12 characters; 12 characters plus `@N` with N of up to 3 digits |
| TitleHeight, ScrollWidth | 16 to 160 OS units, rounded to 2; 0 means unset |
| Radius; Shadow | 0 to 64; 0 to 64 (shadow alpha 1 to 255, default 90) |
| Turned sprites (`name@N`) | base sprite at most 1024 pixels a side |
| Frame; ResizeBar | 0 to 8; 0 to 16 |
| BorderWidth; Bevel | 1 to 4; 0 to 4 |
| Tint amount | 1 to 100 per cent, default 35 |
| Glyphs in one font | 65536 |
| Point sizes in Theme files | 5 to 63, otherwise 12 |
| User font sizes | 64 to 640 sixteenths of a point |

The round-corner radius is also limited to half the outline, and is 0 below 4 OS units. The scroll thumb travel uses a margin of M = 2 + 32 + blip - 2 and an end of 4 OS units.

Load and redraw times on the Arm box are recorded in `gfx/look/timing-arm-box.txt`, and on the Intel box in `gfx/look/timing-intel-box.txt`. On the Arm box a theme loads in 12 to 33 ms, and the median full redraw of lookdemo's scene is 0.99 to 1.76 ms.

## 14. Verification

| Test | What it checks | Requirements |
|---|---|---|
| Suite themetest (`tests/themetest.cpp`) | Two windows with scroll bars, a dialogue's controls, a menu with its submenu and the icon bar, drawn under every theme in `res/Themes` and compared with `tests/themes/ref/<Theme>.png`. At most 200 pixels (`ONE_LEVEL_MOST`) may differ by one level, and none by more. It also drags Cube's size icon and resize bar. It also runs in the box. | K10-R01, K10-R04, K10-R07, K10-R08, K10-R18, K10-R20, K10-R21 |
| Suite platinumtest (`tests/platinumtest.cpp`) | The Pinstripe theme's furniture active and inactive, controls, menus, icon bar and shaded window on a 1280 by 800 screen, compared with the pictures in `tests/platinum/ref` (BOX's, with the parts ROSLIN draws differently replaced), and the accent in the active title's ridges | K10-R08, K10-R21 |
| Suite decltest (`tests/decltest.cpp`) | `preview_desktop()` and `preview_controls()` for every theme | K10-R22 |
| Suite robusttest (`tests/robusttest.cpp`) | `*IconSprites` of a file that becomes a pipe, of a symbolic link, and of a file past the size limit, each refused without wimpd waiting or failing; a theme change after the file has gone | K10-R11, K10-R12 |
| `gfx/look`: `make run`, `make compare` | lookdemo draws every theme with timings, and lookcmp compares the pictures with BOX's screenshots in `gfx/look/boxshots` | K10-R02, K10-R05 |
| `gfx/tests/sprites-in-box.sh` with `gfx/tests/SprProbe.bas` and sprcompare | Every BOX sprite file is plotted by OS_SpriteOp 52 in a box, onto black and onto white, and compared with rosprite's plotting | K10-R09, K10-R10 |
| `gfx/rofont`: `make check` | rofont_test loads the ROM and disc fonts, writes sheets, checks advances against IntMetrics and compares with TrueType references | K10-R20 |
| `gfx/hvif`: `make compare`, `synth`, `haiku`, `time` | Every icon of the Wimp's, the themes' and the disc's `SpritesV` files is drawn at 34 and 68 pixels and compared with vicon. Synthetic icons cover rarely used features, Haiku's own icons are drawn, and the renders are timed. | K10-R13, K10-R14, K10-R17 |
| Suites wirefuzz, wimptest, menutest, dragtest, filertest, taskmgrtest, displaytest, composebench | The look as wimpd and libriscos use it | K10-R01, K10-R07, K10-R19 |

Requirements K10-R03, K10-R06, K10-R15 and K10-R16 have no dedicated test. They are checked by review of `gfx/look/look_skia.cpp` and `gfx/look/look_res.cpp`.

Both themetest and platinumtest are named in `tests/suites.tab` with time limits of 120 s on the host and 300 s in the box, and the tag `quick`.

## 15. Known limitations

- `rosprite::wimp_palette` is one for each process, so Looks with different `wimpcolour` overrides cannot coexist in one process.
- Fonts are drawn without hinting, and scaffold lines are ignored.
- Text is Latin-1, through the font's own encoding, but for the UTF-8 calls. Look text measurement ignores kerning, as the Wimp does.
- The canvas must be raster. The no-blend text path, the shadow, the smoothed corners and the EOR caret read pixels back from the canvas. Print mode draws glyph blobs instead.
- `Look::load()` does not reject `/` or `..` in the theme name. Only wimpd's request handling does.
- `find_font()` does not limit handles to 255, the largest number an icon's font byte can hold.
- In exact mode, Intel rounds a few anti-aliased edge pixels of vector icons one level differently from Arm, which themetest allows for.
- A theme directory with no Theme file loads without any message.
- Skia has no GPU back end, no HarfBuzz and no shaper. PDF output comes only from `skpdf.a`.
- Many `res/` entries are symbolic links into the BOX checkout, so the resources exist only when that checkout sits beside ROSLIN's.
- The `compare` target of `gfx/look/Makefile` expects files named `<Theme>-desktop.png`, but `gfx/look/boxshots` holds only `<Theme>.png` and `<Theme>-menu.png`.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), and its section on [how a window reaches the screen](../01-high-level-design.md#72-how-a-window-reaches-the-screen)
- [The glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md)
- [The Wimp protocol, the mirror and event rings](K02-wimp-protocol.md), for `WD_SET_THEME`, `WD_SET_LOOK` and the theme in the mirror
- [libriscos: the Wimp client library](K03-libriscos-wimp.md), for each task's Look
- [Graphics SWIs](K07-swi-graphics.md), for the Font Manager and sprite calls over rofont and rosprite
- [The presenter and the displays](K11-presenter-display.md), for the compose thread
- [Declaritive: declared windows](K13-declaritive.md)
- [ROSAPPS: the application shell and engines](K14-rosapps.md), for the file-type sprites
- [The Filer and Filer_Action](K18-filer.md), which shows sprites from the pool
- [Printing](K19-printing.md), for drawing on PDF pages
- [Build, packaging and test system](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md), for backdrops
- [Appearance and Display](../minor/M02-appearance-display.md), for theme previews and the user's overrides

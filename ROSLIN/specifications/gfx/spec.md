# gfx, the desktop's look and its rendering libraries: specification

gfx is ROSLIN's drawing. Its centre is the look: a C++ library over Skia's
CPU raster back end that reads RISC OS themes, sprites, outline fonts and
vector icons, and draws window furniture, icons, menus, the icon bar and
text as the RISC OS Wimp draws them. wimpd and every task link the same
code, so a window's furniture and its work area always agree. Beside the
look, gfx holds the twins and GPU helpers that draw the pictures of
ROSAPPS engines (a tile map, a tower, a 3D scene, a film, `!Terminal`'s old
screens), and the frame loop those helpers share. This document states
what each part shall do, in EARS (section 3.1), one behaviour to a
requirement.

It sits under [K10, graphics: the look, themes, sprites, fonts and vector
icons](../../ROSLINSPEC/key/K10-gfx-look.md), which is the design of the look
and states its requirements at a higher level (K10-Rnn). The twins and
helpers are designed in [M15, games and scene
presenters](../../ROSLINSPEC/minor/M15-games-scenes.md) (M15-Rnn), and the
helpers' frame loop in [K11, the presenter and the
displays](../../ROSLINSPEC/key/K11-presenter-display.md) 5.10 (K11-Rnn).
docs/THEMES.md is the longer account of ROSLIN's own
themes. Every requirement here refines one of those, and says which, or
covers a behaviour they describe without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the Look class: loading, measuring, the pool, the task's drawing pieces | `gfx/look/look_skia.h`, `gfx/look/look_skia.cpp` |
| the style, the state, the tools and the painter's state | `gfx/look/look_internal.h`, `gfx/look/look_draw.h` |
| Theme files, overrides, tint, controls from another theme | `gfx/look/look_theme.cpp` |
| the sprite pool, the vector layers, the tool sprites and furniture sizes | `gfx/look/look_res.cpp` |
| icons, validation strings, colours, text, the caret | `gfx/look/look_draw.cpp` |
| windows, furniture, shadows, corners, hit-testing, scroll bars, menus' separators | `gfx/look/look_furn.cpp` |
| procedural textures and finishes | `gfx/look/look_texture.cpp` |
| theme previews | `gfx/look/look_preview.h`, `gfx/look/look_preview.cpp` |
| rosprite: sprite files read and plotted, backdrops, the Wimp palette | `gfx/sprite_skia.h`, `gfx/sprite_skia.cpp` |
| rofont: outline fonts as Skia typefaces, installed fonts, UTF-8 text | `gfx/rofont/rofont_skia.h`, `gfx/rofont/rofont_skia.cpp`, `gfx/rofont/rofont_installed.cpp`, `gfx/rofont/rofont_text.cpp` |
| hvif: HVIF icons and BXVI files | `gfx/hvif/hvif_skia.h`, `gfx/hvif/hvif_skia.cpp` |
| the tile map's processor twin | `gfx/tiles/tiles.h`, `gfx/tiles/tiles.cpp` |
| the tower's processor twin (a Rust static library over BOX's twin) | `gfx/tower/` |
| the scene presenter `roslin-scene`, and `scene-probe` and `scene-fixture` | `gfx/scene/` |
| the GPU helpers `roslin-tiles-gl`, `roslin-tower-gl`, `roslin-scene-gl`, `roslin-film-gl`, `roslin-glass-gl` | `gfx/tiles-gl/`, `gfx/tower-gl/`, `gfx/scene-gl/`, `gfx/film-gl/`, `gfx/glass-gl/` |
| the GPU helpers' frame loop, files and software stand-in | `gfx/gpulayer/` |
| the Skia build scripts and the PDF objects | `gfx/skia/` |
| the developer tools | `gfx/look/lookdemo.cpp`, `gfx/look/lookcmp.cpp`, `gfx/spritesheet.cpp`, `gfx/sprcompare.cpp`, `gfx/pngdiff.cpp`, `gfx/rofont/rofont_test.cpp`, `gfx/hvif/hvif_test.cpp`, `tools/ro2ttf.cpp` |

For the twins and helpers this document states their contracts: what they
take, check, return and say. The shaders and the drawing code they share
with BOX (`tower-surface`, `antiq-scene`, BOX's `rosgd-present.c` as
`tools/box-gl.py` stages it) are held only to those contracts. Skia itself
is held only to its build (section 5.30).

Out of scope, each specified elsewhere: wimpd's use of the look, its probe
Look, the compose thread and the pool limits it applies
([wimpd/spec.md](../wimpd/spec.md)); the presenter, which shows the GPU
helpers' buffers (the presenter's specification, under K11); the graphics
SWIs, whose Font Manager and OS_SpriteOp sit over rofont and rosprite
([libriscos/spec/swi-graphics.md](../libriscos/spec/swi-graphics.md)); the
shell's side of the twins and helpers in `apps/rosapp/rosapp.cpp`
(starting them, copying blocks, relaying `gpu on`, falling back), which
belongs to ROSAPPS ([K14](../../ROSLINSPEC/key/K14-rosapps.md), M15 3.6);
`gfx/gl3d/`, the 3D view ([M36](../../ROSLINSPEC/minor/M36-3d-view.md));
`gfx/planes/`, the display's own layers
(docs/SCREEN-LAYERS.md); `gfx/water/`, the 3D
games' water; and the resources under `res/` themselves.

## 2. Terms

K10 1 and 7 define Skia, Wimp, task, SpriteExtend, Font Manager,
validation string, Wimp colour, vicon, EOR, Look, painted theme, sprite
theme, controls, fill, finish, tint, accent ramp and visual flags. M15
defines twin, engine buffer and GPU helper. This document adds:

| term | meaning |
|---|---|
| the look | the library of `gfx/look`, with rosprite, rofont and hvif under it |
| a load | one call of `Look::load()` |
| the pool | a Look's sprites: made, vector, RAM, ROM and the Wimp's own areas (K10 8.5) |
| the RAM area | the sprites `icon_sprites()` and `area_sprites()` add |
| the made cache | the turned sprites and the tinted cog (`State::made`) |
| the derived cache | selected and shaded copies of sprites (`State::derived`) |
| OS unit | the RISC OS coordinate unit; the look uses 2 to a pixel |
| a block | a region of an engine buffer that an engine writes and a twin or helper reads |
| the seqlock count | a block's word that is odd while the engine writes it |
| the shell | the ROSAPPS shell that starts a twin's or helper's work |
| a helper | a program linked with `gfx/gpulayer`: the five `-gl` programs here, and those of the 3D games |
| the layer | a GPU layer: three or four buffers the presenter can show, with a 4096-byte block and a wake pipe |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the look, a Look, rosprite, rofont, hvif, the tile twin,
the tower twin, `roslin-scene`, a helper, the frame loop, or the program
or call a requirement names.

### 3.2 Numbers and traces

A requirement is numbered `GFX-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K10, M15, K11 or HLD requirement it refines, or "K10 n.n"
(or M15, K11) for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R03, HLD-R10 | the window server's threads draw without locks |
| HLD-R05 | no program waits on a file another task named |
| HLD-R07 | memory taken on another task's behalf is bounded |
| HLD-R08 | a task draws its own windows' work areas in its own process |
| HLD-R27 | the same pixels on Arm and Intel |
| HLD-R28 | every behaviour is checked by a suite of the gate |

## 5. Requirements

### 5.1 The library and its build

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R01 | U | The look, rosprite, rofont, hvif and the previews shall be compiled into `out/<target>/lib.a` from the top-level `Makefile`'s `LIB_SRC`, so that wimpd and every task link the same drawing code. | K10-R01, HLD-R08 |
| GFX-R02 | U | The look shall draw only through Skia's CPU raster back end, and shall need no GPU. | K10 2 |
| GFX-R03 | U | The library shall be compiled with `-std=c++20 -O2 -DSK_RELEASE` and libc++'s extensive hardening, without `NDEBUG`, and with `-DSK_R32_SHIFT=16` on Linux. | K10 11 |
| GFX-R04 | U | The look shall find its resources only under the three directories `Paths` names (themes, Wimp, fonts), and shall take no path from an environment variable of its own. | K10 6.2 |
| GFX-R05 | U | A drawing call shall need a raster canvas, because the shadow, the smoothed corners, the unblended text and the caret read pixels back from it. | K10 15 |

### 5.2 Coordinates, colours and the Wimp palette

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R10 | U | The look shall work in OS units at 2 to a pixel, with y up, and put the point (x, y) on pixel (x/2 + pxo, screen_h/2 - 1 - y/2 + pyo), where `pxo`, `pyo` and `screen_h` are those given to `begin()`. | K10 5.1 |
| GFX-R11 | U | Every colour the look takes or holds shall be a word `&BBGGRR00`, with `0xFFFFFFFF` meaning no colour. | K10 5.1 |
| GFX-R12 | U | rosprite shall hold one set of 16 Wimp colours for the process, `wimp_palette`, whose defaults are the RISC OS greys from white to black followed by dark blue, yellow, green, red, cream, dark green, orange and light blue. | K10 7.6 |
| GFX-R13 | E | When a load succeeds, the Look shall set each Wimp colour from the user's `wimpcolour` line for it, and the others from the defaults. | K10 8.2 |
| GFX-R14 | X | If a load fails, then the Look shall leave `wimp_palette` as it was before the load. | K10 10 |
| GFX-R15 | U | Every lookup of a Wimp colour by number shall use the number's low four bits, so that no colour byte reads outside the 16. | K10 12 |

### 5.3 Loading a look

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R20 | U | A new Look shall reserve font handle 0 and hold nothing loaded. | K10 8.1 |
| GFX-R21 | E | When `load()` is called, the Look shall parse `paths.over` into its overrides and make them visible to the theme reader until the load returns. | K10 8.2 |
| GFX-R22 | U | A load shall split the specification at the first `+` into a theme and controls, and shall drop the controls when they equal the theme, ignoring case, or when both name the ROM look. | K10 8.2 |
| GFX-R23 | U | The empty name, `Classic` and `none`, in any case, shall each mean the ROM look. | K10 5.5 |
| GFX-R24 | X | If the controls theme is not the ROM look and its directory does not exist, then the load shall fail with `Theme 'X' (the controls) not found`. | K10-R02 |
| GFX-R25 | X | If the theme is not the ROM look and its directory does not exist, then the load shall fail with `Theme 'X' not found`. | K10-R02 |
| GFX-R26 | E | When the theme's directory exists, the load shall set the style to its defaults, clear the texture maps, texture tiles, finish tiles and derived cache, and read the Theme file. | K10 8.2 |
| GFX-R27 | U | A load shall take the Tools file from the theme's directory, else its base theme's, else the Wimp's own; with controls, from the controls theme's (or its base's), else the Wimp's own. | K10 8.2 |
| GFX-R28 | E | When controls are loaded, the load shall take the controls theme's whole style and then put back the theme's menus, icon bar, work-area tile and background textures, accents and highlight, tint, textures, icon sets and desktop and menu fonts. | K10 8.2 |
| GFX-R29 | E | When controls are loaded, the load shall keep the theme's visual flags bits 1, 2, 4 and 9 and take the rest from the controls theme, and keep the theme's menu button colours. | K10 8.2 |
| GFX-R30 | E | When a controls theme's finish names a texture of that theme, the load shall copy the texture in as `~NAME`, and drop the texture from the finish when no texture slot is free. | K10 8.2 |
| GFX-R31 | U | A load shall take the desktop font from the user's `font` line if it loads, else from `Theme.Font`, else Homerton.Medium at 12 point. | K10 8.2 |
| GFX-R32 | X | If no desktop font loads, then the load shall fail with `no desktop font (Homerton.Medium) under DIR`. | K10-R03 |
| GFX-R33 | E | When the user's `menufont` line names a font that loads, the load shall use it for both the titles and the menus, in place of `Title.Font` and `Menus.Font`. | K10 8.2 |
| GFX-R34 | U | A load shall keep the RAM area, and shall drop the vector icons that earlier `icon_sprites()` calls took from BXVI files. | K10 8.1 |
| GFX-R35 | U | A load shall keep the fonts and handles of earlier loads, so that a handle a task holds names the same font and size after a theme change. | K10 7.2 |
| GFX-R36 | U | `describe()` shall return a line naming the theme, its controls, painted or tool sprites, the furniture sizes and the tools' state, followed by the log of the last load. | K10 5.3 |
| GFX-R37 | U | A load's other failures (an unknown key, a font that does not load, a vector file past its limit, a user icon set with no `SpritesV`) shall be written to the log and shall not fail the load. | K10-R05, K10 10 |

### 5.4 Theme files

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R40 | U | The theme reader shall read `Theme` (or `Theme,fff`, the leaf matched without case) as lines `Key: value` under `[Section]` headers, with `\|` beginning a comment and a CR ending a line as an LF does. | K10 5.10 |
| GFX-R41 | U | Keys and section names shall be matched without case. | K10 5.10 |
| GFX-R42 | U | The reader shall read a theme in two passes: the first finds `Theme.Base`, the second applies every key. | K10 8.3 |
| GFX-R43 | E | When `Theme.Base` names a theme other than Classic, the reader shall read that theme first, to at most 4 base themes below the named one. | K10-R04 |
| GFX-R44 | X | If a key is not one the reader knows, then the reader shall log `unread setting S.K` and go on. | K10-R05 |
| GFX-R45 | U | Any key of the `Theme` section that the reader does not use (such as `Name` or `Author`) shall be accepted and ignored. | K10 7.1 |
| GFX-R46 | U | The reader shall read each setting with the current tint undone and then put the tint back; a `Theme.Tint` line shall undo the old tint and apply the new one. | K10 8.3 |
| GFX-R47 | U | `Theme.Tint &RRGGBB [N%]` shall tint by N per cent, 1 to 100, 35 if N is not given or is 0, and `Theme.Tint none` shall take the tint off. | K10 13 |
| GFX-R48 | U | A theme colour shall be `&RRGGBB` or `#RRGGBB` with exactly six hexadecimal digits, or one of the role names `accent`, `accent0` to `accent6` and `highlight`, which take the role's value when the line is read. | K10 5.1, 7.1 |
| GFX-R49 | U | `Theme.Accent` shall take seven colours, or one colour expanded to seven from light to dark. | K10 7.1 |
| GFX-R50 | U | `Chrome.TitleHeight` and `Chrome.ScrollWidth` shall be held to 16 to 160 OS units and rounded down to 2, with 0 meaning unset. | K10 13 |
| GFX-R51 | U | The reader shall hold `Chrome.BorderWidth` to 1 to 4, `Chrome.Radius` and `Chrome.Shadow` to 0 to 64, `Window.Frame` to 0 to 8, `Window.ResizeBar` to 0 to 16, and a point size in a font setting to 5 to 63, else 12. | K10 13 |
| GFX-R52 | U | A theme with no Theme file shall load from its Sprites and Tools files alone. | K10 8.3 |
| GFX-R53 | O | Where `Paths::wimp_nov3` is set, the reader shall ignore the keys an earlier BOX Wimp did not read and read a fill's colour without its texture and profile clauses. | K10 8.3 |
| GFX-R54 | U | `Window.VisualFlags` shall take the switches of `*WimpVisualFlags` by name or abbreviation, starting from 0x40 (FontBlending off), and put the button colours back to their defaults. | K10 7.1 |
| GFX-R55 | X | If `Theme.Font` names a font with `/` in it or a leading `.`, then the reader shall refuse the line. | K10-R06 |
| GFX-R56 | U | The reader's state (the style being read, the overrides, the tint's base colours and the nov3 switch) shall be `thread_local`. | K10 9 |

### 5.5 Overrides and theme specifications

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R60 | U | `theme_join()` shall return the theme (Classic for an empty one) when the controls are empty or equal it without case, and `THEME+CONTROLS` otherwise; `theme_split()` shall split at the first `+`. | K10 5.5 |
| GFX-R61 | U | `look_over_lines()` shall keep, in order, only the lines that begin `wimpcolour `, `accent `, `highlight `, `icons `, `font `, `menufont ` or `shade `, each with trailing spaces and CRs removed and ended by a newline. | K10 5.5 |
| GFX-R62 | U | `look_over_lines()` shall keep no more than 480 bytes, and shall leave out a line that would pass that. | K10 13 |
| GFX-R63 | X | If an `icons` line's name contains `/` or `..`, then `look_over_lines()` shall drop it. | K10 12 |
| GFX-R64 | U | The override parser shall take `wimpcolour N C` for N of 0 to 15, `accent N C` for N of 0 to 6, and `highlight C`, where C is a hexadecimal colour with `&` or `#` and its low byte ignored. | K10 5.5 |
| GFX-R65 | X | If a `font`, `menufont` or `icons` line names a name with `/` in it or a leading `.`, or a font line's size is outside 64 to 640 sixteenths of a point, then the parser shall ignore the line. | K10-R06 |
| GFX-R66 | U | The parser shall read `shade on` and `shade off`, and the look shall not act on them. | K10 5.5 |
| GFX-R67 | E | When the user's overrides set accents or the highlight, the theme reader shall apply them over each value the theme sets, so that later role names take the user's value. | K10 7.1 |

### 5.6 Sprite areas and vector layers

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R80 | U | A load shall read the ROM area from a Sprites file, trying the suffixes `A2`, `22` and none in that order. | K10 8.4 |
| GFX-R81 | U | The ROM area's directory shall be that of `Theme.Icons` when the theme names an icon set, else the theme's own, else the base theme's when the theme's own has no Sprites file, and, when no file is found there, the ROM area shall be the Wimp's own Sprites file. | K10 8.4 |
| GFX-R82 | U | A load shall read the Wimp's own Sprites file as the own area when the ROM area came from a theme and is another file. | K10 8.4 |
| GFX-R83 | U | A load shall apply the vector layers in order, each replacing names in the ones before: the Wimp's `SpritesV` (left out for a sprite theme), the icon set's (`Theme.Vectors`, else `Theme.Icons`), then the theme's own. | K10 8.4 |
| GFX-R84 | E | When the user's `icons NAME` line is set, the load shall replace the last two layers with theme NAME's `SpritesV`, and log when there is none. | K10 8.4 |
| GFX-R85 | U | The look shall keep at most 4096 icons from one BXVI file, and leave out an entry whose width or height is 0 or over 1024 pixels. | K10-R13 |

### 5.7 Looking up a pool sprite

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R100 | U | `pool_find()` shall match names without case and look in this order: the made cache, a turned name, the controls theme for a control sprite, the vector icons, the tinted Task Manager cog, the RAM area, the ROM area, the Wimp's own area. | K10 8.5 |
| GFX-R101 | E | When a name is `name@N` with 1 to 3 digits, the pool shall return the base sprite turned N modulo 360 degrees clockwise about its centre at the same size with Mitchell sampling, and the base sprite itself for a turn of 0. | K10 8.5 |
| GFX-R102 | X | If a turned sprite's base is over 1024 pixels a side, then the pool shall not turn it. | K10 13 |
| GFX-R103 | E | When a controls theme is loaded and the name is one of the 16 control sprites, the pool shall look in the controls theme's pool first. | K10 8.5 |
| GFX-R104 | E | When a vector icon is first looked up, the pool shall render it at its stated size in exact mode and keep the picture. | K10 8.5 |
| GFX-R105 | X | If keeping a vector icon would take the kept pictures past 64 Mi pixels, or it does not render, then the pool shall fall through to a bitmap of the same name. | K10-R15 |
| GFX-R106 | E | When `!taskmanager` is looked up in a painted theme with a thumb colour, the pool shall recolour the bitmap cog towards the thumb colour, darkening a colour whose mean is over 176, and keep it in the made cache. | K10 8.5 |
| GFX-R107 | U | The made cache shall hold at most 512 entries, and shall be cleared, with the derived cache, before a 513th is kept. | K10-R16 |
| GFX-R108 | U | A background tile's sprite shall be found among the vector icons, then in the ROM area alone. | K10 8.5 |

### 5.8 Adding sprites to the pool

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R120 | U | `icon_sprites()` shall read its file with `read_plain()`, at most 8 MiB and without following a link. | K10-R12 |
| GFX-R121 | X | If `read_plain()` refuses the file, then `icon_sprites()` shall fail with `cannot read PATH`. | K10 10 |
| GFX-R122 | E | When the data begins `BXVI`, the Look shall add up the pixel sizes its entries state and take nothing from the file if the total passes the pixel limit (32 Mi by default), failing with `the icons are too big`. | K10 8.12 |
| GFX-R123 | E | When a BXVI file is taken, each icon shall replace a vector icon of the same name, and the made and derived caches shall be cleared. | K10 8.12 |
| GFX-R124 | E | When the data is not BXVI, the Look shall read it as a sprite area with the same pixel limit, and replace RAM sprites of the same name, ignoring case, or append them. | K10 8.12 |
| GFX-R125 | X | If a BXVI file gives no icons, or a sprite file no sprites, then `icon_sprites()` shall fail with `no icons`, or with the area's error or `no sprites`, followed by ` in PATH`. | K10 10 |
| GFX-R126 | U | `icon_sprites()` and `icon_sprites_bytes()` shall set `*pixels` to the pixels read, or for a BXVI file to the pixels stated. | K10 5.3 |
| GFX-R127 | U | `area_sprites()` shall read a task's area with its `max_pixels`, or with the sprite reader's own limit when that is 0, and fail with the area's error or `no sprites in the area`. | K10 5.3 |
| GFX-R128 | E | When sprites are added, the Look shall clear the made and derived caches. | K10 8.1 |
| GFX-R129 | U | `sprite_size()` shall give a pool sprite's size in OS units (pixels shifted by its eigen factors), and `pool_sprite()` the sprite or null. | K10 5.3 |

### 5.9 Tools and furniture sizes

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R140 | U | The look shall take the 53 tool slots from the Tools file by the names of K10 5.10, each with its `p` pressed variant where it has one, trying the name with `22` first. | K10 5.10 |
| GFX-R141 | U | The look shall read colour tables `table_0` to `table_15` of at least 256 pixels each. | K10 5.10 |
| GFX-R142 | X | If any colour table is present and `table_2` is not, then the look shall take no tool from the file and use the default sizes. | K10 5.10 |
| GFX-R143 | U | Each furniture size shall be the largest of the sizes, in OS units, of the tools that feed it, and 40 OS units when no tool does. | K10 8.2 |
| GFX-R144 | U | In a painted theme, `Chrome.TitleHeight` shall set the title bar height and the back, close and iconise widths, and `Chrome.ScrollWidth` the scroll bars and the arrows. | K10 8.2 |
| GFX-R145 | U | A sprite theme whose Tools file has a back icon and no iconise icon shall have an iconise width of 0. | K10 8.2 |
| GFX-R146 | U | With custom tables, a tool of 8 bpp without a palette shall be drawn through the table of the part's Wimp colour, else table 2. | K10 7.3 |
| GFX-R147 | U | Without custom tables, a title bar tool shall be tinted for the title's colours, as RISC OS 5.30's Wimp does, unless they are the standard black on light grey; only greys shall change. | K10 7.3 |
| GFX-R148 | U | A tool's mask shall be used only when some tool other than the unpressed title bar middles has one. | K10 7.3 |
| GFX-R149 | U | Tool images shall be cached by slot, table and tint, and the cache cleared when the Tools file is read again. | K10 7.3 |

### 5.10 Fonts in the look

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R160 | U | `find_font(name, size16)` shall return the same handle, 1 or more, for the same name and size, and 0 when the font cannot be loaded. | K10 5.3 |
| GFX-R161 | U | A font handle shall be at most 255, the largest number an icon's font byte can hold. | K10 15 |
| GFX-R162 | U | A handle's y bounds shall be the union of its glyphs' boxes at its size, rounded out to whole pixels, as Font_ReadInfo gives them. | K10 8.8 |
| GFX-R163 | U | A handle shall be a pixel font when every glyph is made of straight lines with every point on a whole pixel. | K10 8.8 |
| GFX-R164 | U | `textop_width()` shall measure in the desktop font and `font_width()` in a given handle, in OS units, from the IntMetrics advances without kerning. | K10-R20 |
| GFX-R165 | E | When a font fails to load, the Look shall write `font NAME: ERR` to its log. | K10 10 |
| GFX-R670 | U | `find_font()` shall look for a name among the outline fonts of the fonts directory, then the TrueType faces of the system's font set by their RISC OS names, then the installed fonts. | docs/FONT-LISTS.md |
| GFX-R671 | U | `textop_width_utf8()`, `font_width_utf8()`, `text_glyphs_utf8()` and `task_text_utf8()` shall read a valid UTF-8 sequence as its character and any other byte as its Latin-1 character. | K03 5.5 |
| GFX-R672 | U | For a character its font lacks, a UTF-8 call shall take the glyph from Sidney, then Selwyn, then the drawn lines and blocks (U+2500 to U+259F), then, in a program that called `use_font_set()`, the system's font set, and else a hollow box, two cells wide for a wide character; Greek letters shall come from the font set first where it is in use. | K03 5.5 |

### 5.11 Drawing a window

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R180 | U | `begin()` shall set the canvas, the screen height in OS units and the pixel offsets for the calls that follow. | K10 5.3 |
| GFX-R181 | U | `damage(region)` shall restrict the per-pixel work of the shadow and the round corners to the region, and null shall mean every pixel. | K10 5.3 |
| GFX-R182 | U | `draw_window()` shall draw the shadow, the furniture, the work area's fill and tile, the task's drawing, the icons, the menu separators and the smoothed corners, in that order. | K10 8.6 |
| GFX-R183 | U | A window's colour bytes shall be mapped through the Wimp palette, with 0xFF meaning none. | K10 8.6 |
| GFX-R184 | O | Where a painted theme sets `Chrome.Shadow`, `draw_window()` shall darken the pixels around a titled window that is not a child, a pane, a backdrop or the icon bar, offset down by a third of the shadow's size and fading over its size. | K10 8.6 |
| GFX-R185 | U | The outline shall be the visible area grown by 2 OS units (only on the sides with furniture when the title foreground colour is none), plus the title bar, the scroll bars, the frame and the resize bar. | K10 8.6 |
| GFX-R186 | U | A child window's shape shall be clipped to its parent clip. | K10 8.6 |
| GFX-R187 | U | The round-corner radius shall be at most 64, at most half the outline each way, and 0 below 4 OS units, and only a painted theme's titled non-child, non-pane, non-backdrop window shall have one. | K10 13 |
| GFX-R188 | U | `draw_window()` shall draw the furniture from the tool sprites in a sprite theme, and painted from the style's fills, bevels, finishes and scroll bar style in a painted theme. | K10 8.6 |
| GFX-R189 | E | When work colour 3 is not none and the work is not external, `draw_window()` shall fill the work area and lay the work-area tile anchored at the work area's origin. | K10 8.6 |
| GFX-R190 | U | `draw_window()` and `draw_work()` shall call the task's function with the work area's screen origin, (vis.x0 - scx, vis.y1 - scy). | K10 5.3 |
| GFX-R191 | E | When the work is not external, `draw_window()` shall draw the icons, filling and clipping to its box each icon that holds the caret or is writable (button types 14 and 15), and draw the caret in the icon that holds it. | K10 8.6 |
| GFX-R192 | U | For a menu, `draw_window()` shall draw a dotted line under each dotted item, and in a themed menu the bevel and the cell borders. | K10 8.6 |
| GFX-R193 | U | `draw_window()` shall smooth the round corners by blending the outline colour into the notch pixels by coverage, after the canvas is restored. | K10 8.6 |
| GFX-R194 | U | A window shall look active when its `WF_FOCUS` flag is set, or, when the theme sets `Chrome.Focus front`, when `Window::front` is set; this rule shall apply to every part, the title's colour included. | K10 8.6 |
| GFX-R195 | U | `focus_front()` and `frame_moves()` shall report their settings only for a painted theme. | K10 8.6 |
| GFX-R196 | U | `draw_work()` shall draw the work area's fill and tile (unless work colour 3 is none), the task's drawing and the icons, clipped to the visible area, and no furniture, shadow or corners; where `Window::covered` is set it shall leave out the fill and the tile. | K10 8.6 |
| GFX-R197 | U | `draw_work()` shall take the title and menu font handles from its own Look, not from an earlier draw on the thread. | K10-R19 |
| GFX-R198 | X | If a work-area tile sprite would be less than one pixel either way on the screen, then the look shall draw no tile. | K10 8.6 |
| GFX-R199 | U | `bounds()` shall hold every pixel `draw_window()` touches: the outline grown by the shadow's size and 2 OS units, and below by a third more. | K10 5.3 |
| GFX-R200 | U | `fill()` shall fill a box with a plain colour. | K10 5.3 |
| GFX-R201 | U | `task_rect_fill()`, `task_line()`, `task_triangle()`, `task_circle()` (filled, or 64 chords), `task_text()` (font 0 the desktop font), `task_sprite()` (a pool sprite by its bottom left) and `task_pixels()` (premultiplied 0xAARRGGBB, unscaled) shall draw the task's pieces at OS points. | K10 5.3 |
| GFX-R202 | X | If `task_pixels()` is given no pixels or a size of 0, then it shall draw nothing. | K10 5.3 |
| GFX-R203 | O | Where `set_print(true)` is in force, the look shall draw text as glyph runs that a PDF keeps, and never blend from the pixels under them. | K10 8.8 |
| GFX-R673 | U | `task_sprite_in()` shall draw a pool sprite in the middle of a box, as large as it can be there: a vector icon rendered at that size, and a bitmap scaled. | K10 5.3 |

### 5.12 Icons and validation strings

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R210 | U | The look shall skip a deleted icon, and draw every other icon whose box meets the clip. | K10 8.7 |
| GFX-R211 | U | A validation string shall be read only for an indirected text icon, as commands separated by `;`, each beginning with its letter in either case, with `\` escaping the next character and any character below 32 ending the string. | K10 8.7 |
| GFX-R212 | U | `L[n]` shall wrap the text with n OS units between lines, 40 when n is not given. | K10 8.7 |
| GFX-R213 | U | The line spacing of `L` shall be held to a range that cannot overflow when multiplied by the number of lines. | K10 12 |
| GFX-R214 | U | `F` shall set a font icon's colours from two hexadecimal digits, background then foreground. | K10 8.7 |
| GFX-R215 | U | `R t,h` shall set the border type and highlight, and a type of 8 or more, or `Window.Borders flat`, shall become 0. | K10 8.7 |
| GFX-R216 | U | `C` shall set up to 8 true colours, separated by `/`, a slot left empty keeping its colour. | K10 8.7 |
| GFX-R217 | U | `S` shall name the icon's sprite, up to 12 characters plus `@N`, and a second name after a comma shall be used when the icon is selected. | K10 8.7 |
| GFX-R218 | U | `D` shall set the password character that is shown in place of each character of the text. | K10 8.7 |
| GFX-R219 | U | A text icon that is not indirected shall show at most 12 characters, ending at the first below 32. | K10 8.7 |
| GFX-R220 | U | An icon's sprite shall be placed by its flags (right, centred either way, left, top, bottom) as the Wimp places it, and an icon with `IF_HALF` shall show it at half size. | K10 8.7 |
| GFX-R221 | U | In a painted theme whose controls are not sprites, the option and radio sprites shall be drawn by code in the theme's control style. | K10 7.1 |
| GFX-R222 | U | Wrapped text shall break at spaces to the icon's width less 16 OS units, or by characters when no word fits, with the lines centred. | K10 8.7 |
| GFX-R223 | U | The caret in a text icon shall stand after the caret index's characters of the shown text, and the text shall be scrolled the same way as the caret so that both stay in view. | K10 8.6 |

### 5.13 Icon colours

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R240 | U | An icon's foreground and background shall come from flag bits 24 to 27 and 28 to 31, or from `F` for a font icon (7 on 0 by default). | K10 8.7 |
| GFX-R241 | U | The theme shall override them for menu text and background in themed menus, button colours, the field face, the default button and the icon bar's text and background. | K10 8.7 |
| GFX-R242 | U | A selected icon with border type 5 or 6 shall use the second background. | K10 8.7 |
| GFX-R243 | U | A selected filled, sprite or shaded icon shall swap its foreground and background, or use the menu highlight in a themed menu. | K10 8.7 |
| GFX-R244 | U | Any other selected icon shall have its colours exclusive-ored against the work background. | K10 8.7 |
| GFX-R245 | U | A shaded icon shall have each colour moved to its luma grey halfway to white: y = ((77r + 150g + 28b + 127) * 257 + 256) >> 16, shaded 255 - ((255 - y) >> 1). | K10 8.7 |
| GFX-R246 | U | A selected sprite shall be drawn inverted in HSV, and a shaded sprite with each grey y mapped to 0xB0 + y * (0xFF - 0xB0) / 256. | K10 8.7 |
| GFX-R247 | U | Selected and shaded copies of sprites shall be kept in the derived cache. | K10 7.2 |

### 5.14 Painting text

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R260 | U | Text shall be drawn at size16 * 5 / 64 pixels, 90 dots per inch. | K10 8.8 |
| GFX-R261 | U | The baseline shall lie on the top edge of the pixel row that holds y, and a pixel font shall be moved down 1 pixel. | K10 8.8 |
| GFX-R262 | U | Pen positions shall come from the IntMetrics advances in millipoints (advance * size16 / 16), without kerning, and a width in OS units shall be (millipoints / 800) * 2. | K10-R20 |
| GFX-R263 | U | Characters the font lacks among &80, &84 and &88 to &8B shall be drawn from WIMPSymbol. | K10 8.8 |
| GFX-R264 | U | With blending, glyphs shall be drawn anti-aliased onto the canvas. | K10 8.8 |
| GFX-R265 | U | Without blending (an icon that is filled, or visual flag 0x40 set), coverage shall be quantised to 16 levels and the mix of foreground and background drawn where it is not 0. | K10 8.8 |
| GFX-R266 | U | The surface for unblended text shall be no larger than the part of the text that meets the clip. | K10 12 |
| GFX-R267 | U | Titles in a font and `task_text()` shall always blend. | K10 8.8 |

### 5.15 Hit-testing, scroll bars, menus and the icon bar

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R280 | U | `hit()` shall return 0 outside the outline, -1 in the visible area, and the part codes of K10 5.4 for the furniture, as Wimp_GetPointerInfo numbers them. | K10-R07 |
| GFX-R281 | U | For -7 and -11, `hit()` shall set `where` to -1 before the thumb, 0 on it and 1 after it. | K10 5.4 |
| GFX-R282 | U | `hit()` shall return -9 where a size icon is drawn, and on the whole of a resize bar. | K10 5.4 |
| GFX-R283 | U | An iconise icon shall exist only on a window with a close icon that is not a child. | K10 8.6 |
| GFX-R284 | U | A scroll thumb shall be the well's share that the visible area is of the extent, at least M = 2 + 32 + blip - 2 OS units, with an end of 4 OS units. | K10 13 |
| GFX-R285 | U | `scroll_travel()` shall return how far the thumb can move along its well, and 0 when it cannot move or the extent is not positive. | K10 5.3 |
| GFX-R286 | U | `build_menu()` shall make the width the widest item text in the menu font, compared with the title's first 12 characters in the desktop font, plus 18 OS units, a sprite item being as wide as its sprite; where items end in a key, the widest text without its key shall count, and four spaces and the widest key shall be added. It shall keep a wider given width for a menu with a writable item. | K10-R08 |
| GFX-R287 | U | The tick and arrow columns shall be 32 OS units wide with 3D borders (visual flags bit 0) and 24 otherwise, the border 4 or 0, and the item height 44 by default plus the gap. | K10-R08 |
| GFX-R288 | U | Each menu item shall make three icons, the tick (`\x80`), the text (or, for a sprite item, the pool sprite its text names) and the submenu arrow (`\x89`), and a dotted item shall add 24 OS units below it. | K10 8.9 |
| GFX-R289 | U | The menu shall be a `WK_MENU` window with extent {0, E, 0x0FFFFFFF, 0} and visible area {x + 2, y + E, x + W + 2A + 2, y}. | K10 8.9 |
| GFX-R290 | U | Menu separators and cells shall lie on the same rows as the items `build_menu()` made. | K10 8.9 |
| GFX-R291 | U | `iconbar(screen_w)` shall make a window with colours {7, 2, 7, 1, 4, 2, 2, 0}, visible area {2, 2, screen_w - 2, 132}, extent {0, -24, screen_w, 108} and a vertical scroll of 108; visual flags bit 9 shall drop the inset and the title colour. | K10 8.10 |
| GFX-R292 | U | `iconbar_icon()` shall put the sprite above the text with flags 0x1700310B, validation `S` and the name, and box {0, -16, w, 20 + h}, w the wider of the sprite and the text plus 4, a sprite not in the pool counting as 68 by 68. | K10 8.10 |
| GFX-R293 | U | `iconbar_layout()` shall place the first `left_count` icons from the left and the rest from the right, 16 OS units apart. | K10 8.10 |
| GFX-R674 | U | A menu item whose text ends in a key, after a tab or after spaces, shall have its key drawn at the right of the item, so that the keys line up in any font. | K10-R08 |

### 5.16 The caret

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R310 | U | `caret(x, y, hf)` shall draw the Wimp caret by EOR on the pixels, with hf as Wimp_SetCaretPosition's R4. | K10 8.17 |
| GFX-R311 | U | With bit 25 set, or a height (bits 0 to 15) of 0 or less, the caret shall draw nothing. | K10 8.17 |
| GFX-R312 | U | The caret's colour shall be Wimp colour 11, or the colour in bits 16 to 23 when bit 26 is set, EORed against Wimp colour 0. | K10 8.17 |
| GFX-R313 | U | Without bit 24 the caret shall be the Font Manager's, one pixel wide, with small serifs at 16 rows or more and wide serifs at 24 rows or more. | K10 8.17 |
| GFX-R314 | U | With bit 24 the caret shall be a vertical line with a bar across each end from x - 2 to x + 2 OS units, the bars' middle pixels keeping their colour. | K10 8.17 |
| GFX-R315 | U | The caret in an icon shall be clipped to the icon's inside. | K10 8.6 |

### 5.17 Textures

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R330 | U | The look shall make the textures grain, granite, brushed, marble, paper, linen, wood, stripes, checks, tiles and emboss with integer arithmetic only. | K10-R18, HLD-R27 |
| GFX-R331 | U | A texture's parameters shall be held to their ranges, its period to a power of 2 from 32 to 256. | K10 13 |
| GFX-R332 | U | A style shall hold at most 16 textures and finishes of at most 8 stops, with each stop's light held to ±255. | K10 13 |
| GFX-R333 | U | `texture_tile()` shall make one tile for each surface (window, menu, icon bar) from its base colour, keep it, and keep a null result too. | K10 8.16 |
| GFX-R334 | U | `finish_tile()` shall apply a finish's profile across a part of 1 to 512 pixels, and make nothing outside that. | K10 8.16 |
| GFX-R335 | U | An embossed texture's motif shall be read only from inside the theme's directory, with `read_plain()`. | K10 12 |

### 5.18 Threads and caches

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R350 | U | The painter's state `D` and the current state pointer `S_` shall be `thread_local`, and every Look entry point that measures or draws shall set `S_` first. | K10-R19, HLD-R03 |
| GFX-R351 | U | Two threads shall be able to draw with two Looks at once without a lock. | K10-R19, HLD-R10 |
| GFX-R352 | U | Each Look shall own its sprite areas, rendered vectors, made and derived sprites, tiles and fonts, each held to the limits of K10 13. | K10 9, HLD-R07 |
| GFX-R353 | U | The look shall have no lock. | K10 9 |

### 5.19 Previews

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R370 | U | `preview_desktop()`, `preview_controls()` and `preview_icons()` shall each draw with a private Look loaded with the named theme, and return a picture of premultiplied 0xAARRGGBB pixels, top row first. | K10 5.6 |
| GFX-R371 | X | If the size is under 16 or over 2048 pixels either way, the names for `preview_icons()` are empty, or the theme does not load, then the call shall return null, with the load's error in `err`. | K10 5.6 |
| GFX-R372 | U | The desktop preview shall be drawn at k times its size and scaled down, k = clamp((640 + w/2) / w, 2, 4). | K10 5.6 |
| GFX-R373 | E | When the same theme, size, overrides and scene are asked for again, the call shall return the cached picture without drawing. | K10 5.6 |
| GFX-R374 | U | The cache shall be cleared when it holds more than 150 pictures, and `preview_forget()` shall clear it and the private Look. | K10-R22 |
| GFX-R375 | U | The preview calls shall save and restore the caller's `D` and `S_`, and shall leave the caller's Wimp palette as it was. | K10 9 |
| GFX-R376 | U | `preview_counts()` shall give the pictures kept and the requests the cache answered. | K10 5.6 |

### 5.20 rosprite: reading sprites

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R390 | U | `read_plain()` shall open a file once with `O_NONBLOCK` and `O_CLOEXEC`, and with `O_NOFOLLOW` when `follow` is false. | K10-R11 |
| GFX-R391 | X | If what was opened is not a regular file, or is larger than the limit, then `read_plain()` shall refuse it without reading. | K10-R11, HLD-R05 |
| GFX-R392 | U | `read_plain()` shall read no more than the size the file had when it was opened, and retry a read cut by a signal. | K10 12 |
| GFX-R393 | U | `read_file()` shall read a file of at most 1 GiB, and fail with `cannot open PATH`. | K10 5.7 |
| GFX-R394 | X | If the data is under 12 bytes or its first offset is under 16, then `read_bytes()` shall fail with `too short` or `bad first offset`. | K10 10 |
| GFX-R395 | X | If a sprite's header lies past the data, or its size is under 44 or runs past the data, then `read_bytes()` shall stop with `sprite N beyond the file` or `sprite N bad size`, keeping the sprites read. | K10 10 |
| GFX-R396 | U | A mode word below 256 shall be a numbered mode of the 54-entry table, its low 7 bits giving the number. | K10 8.13 |
| GFX-R397 | U | A mode word of 256 or more shall have bit 0 set, and shall be read in RISC OS 5's form when bits 27 to 30 hold 15 and no bit of 0xF000E is set, unless its flags are ones its type cannot have or its type is over 18, and in the older form otherwise. | K10 8.13 |
| GFX-R398 | U | rosprite shall read the types 1 to 8, 10 and 16 of K10 8.13, with flags bit 14 swapping red and blue, flags bit 15 marking alpha, and mode bit 31 meaning an 8-bit alpha mask. | K10 8.13 |
| GFX-R399 | U | A paletted sprite shall use its own palette; an old 16-entry palette on 8 bpp, or none, shall mean the default 256 colours; fewer bits with no palette shall use the Wimp colours (1 bpp {0, 7}, 2 bpp {0, 2, 5, 7}). | K10 8.13 |
| GFX-R400 | U | An old-format mask shall have the image's bits per pixel, a new-format mask 1 bpp, and an alpha mask 8 bpp. | K10 8.13 |
| GFX-R401 | X | If a sprite's header is short, its geometry bad (height or row width over 16384, offsets outside the sprite), it has no width, too many pixels, an unknown mode or type, or its image or mask lies beyond it, then rosprite shall leave that sprite out, add `NAME: reason` to the error, joined by `; `, and read on. | K10-R10 |
| GFX-R402 | X | If a sprite holds more than 64 Mi pixels, or more than the area's limit leaves, then rosprite shall leave it out as `too big` and read on. | K10-R09 |
| GFX-R403 | U | The wastage of a row, left and right, shall leave at least one pixel. | K10 12 |
| GFX-R404 | U | An area's default limit shall be 256 Mi pixels, and `read_file()` and `read_bytes()` shall return the pixels read through their optional pointer. | K10 5.7 |
| GFX-R405 | U | A sprite's image shall be unpremultiplied RGBA with row 0 at the top, and `Area::find()` shall match names without case. | K10 5.7 |

### 5.21 rosprite: plotting and backdrops

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R420 | U | `draw_at()` shall plot a sprite at the desktop's size, choosing source pixels as SpriteExtend does: when shrinking pixel (k + 1) * d / m - 1, when enlarging k * d / m, rows counted from the bottom. | K10 8.13 |
| GFX-R421 | X | If a scaled sprite would be under one pixel either way, then `draw_at()` shall plot nothing. | K10 8.13 |
| GFX-R422 | U | `lay_backdrop()` shall tile from the top left (`LAY_TILE`), centre (`LAY_CENTRE`), or scale each way to the screen (`LAY_SCALE`). | K10 5.7 |
| GFX-R423 | O | Where a clip is given, `lay_backdrop()` shall draw only the tiles that meet it. | K10 5.7 |

### 5.22 rofont

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R440 | U | `rofont::load()` shall take a name such as `Homerton.Medium`, with `.` for `/`, and read the `Outlines*` and `IntMetric*` files in that directory under the root. | K10 5.8 |
| GFX-R441 | X | If either file is missing, then `load()` shall fail with `no Outlines or IntMetrics file`. | K10 10 |
| GFX-R442 | U | `load()` shall read the IntMetrics advances, kerns and miscellaneous metrics, accepting versions 0 and 2. | K10 8.14 |
| GFX-R443 | U | An Outlines file that does not begin `FONT` shall be of the `\M` kind, naming another font's outlines and a matrix of six numbers, and the redirection shall be followed once. | K10 8.14 |
| GFX-R444 | X | If a `\M` file names a font outside the fonts root (an absolute name, or one that begins with `.`), then `load()` shall refuse it. | K10 12 |
| GFX-R445 | X | If the outline data is under 64 bytes, lacks `FONT`, is a bitmap font, is not version 4 to 8, or has a design size of 0, then `load()` shall fail with the error of K10 10 for it. | K10 8.14 |
| GFX-R446 | U | The glyph count shall be the larger of 32 times the chunks and the IntMetrics map size, at most 65536. | K10 8.14 |
| GFX-R447 | U | The encoding shall be the font's own `Encoding` file, else `Encodings/_Base<n>`, else `_Default`, and Latin-1 shall be mapped by glyph name. | K10 8.14 |
| GFX-R448 | U | A font of which fewer than 10 of A to Z map, or with no names, shall be a symbol font in which Latin-1 maps to itself. | K10 8.14 |
| GFX-R449 | U | Bold shall be detected from `bold` or `black` in the name, and italic from `italic` or `oblique`, without case. | K10 8.14 |
| GFX-R450 | U | The glyphs shall become an `SkTypeface` through `SkCustomTypefaceBuilder`, with glyph paths in ems, y down, and advances and kerns in thousandths of an em. | K10 5.8 |
| GFX-R451 | U | Every error after the first shall begin with the font's name and `: `, and `load()` shall not report an error left in `err` by an earlier call. | K10 10 |
| GFX-R452 | U | No exception shall leave `load()` or `list_fonts()`. | K10-R17 |
| GFX-R453 | U | `layout()` shall place each Latin-1 byte at the pen and advance by advance * size / 1000, adding kerns when asked; `draw_text()` shall draw the run anti-aliased, unhinted, with subpixel positions, using `thread_local` buffers. | K10 5.8, 9 |
| GFX-R454 | U | `list_fonts()` shall list every directory under the root that holds an Outlines and an IntMetrics file, by its dotted name, sorted. | K10 5.8 |

### 5.23 hvif

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R470 | U | `hvif_is_hvif()` shall be true when the data is 4 bytes or more and begins `ncif`. | K10 5.9 |
| GFX-R471 | X | If `hvif_render_rgba()` is given no data or image, or a size of 0 or over 1024 either way, then it shall return `HVIF_BAD_VALUE`. | K10 5.9 |
| GFX-R472 | X | If the data does not parse as an icon, then `hvif_render_rgba()` shall return `HVIF_NOT_HVIF`. | K10 5.9 |
| GFX-R473 | U | `hvif_render_rgba()` shall write unpremultiplied RGBA, top row first, at a scale of width / 64 both ways. | K10 5.9 |
| GFX-R474 | U | `hvif_render()` shall render in exact mode with channels held to 255, writing `&00BBGGRR` words width to a row and an optional alpha plane `stride` bytes to a row. | K10 5.9 |
| GFX-R475 | U | The reader shall check every read against the data's end and refuse a float that is not finite. | K10 12 |
| GFX-R476 | X | If a shape names a style that does not exist or more paths than the icon has, then the parse shall fail. | K10 12 |
| GFX-R477 | U | A shape shall be drawn when the scale is at least its minScale and either at most its maxScale or its maxScale is 4 or more. | K10 8.15 |
| GFX-R478 | U | In exact mode each shape shall be flattened and stroked by HVIF's own rules, coverage drawn at the mask scale (1 to 8, default 4) times the size and averaged, and colours composited in linear light. | K10 8.15 |
| GFX-R479 | U | In exact mode a new pass shall begin before each shape whose style has transparency, and within a pass the topmost shape shall take its coverage first. | K10 8.15 |
| GFX-R480 | O | Where `HVIF_MODE_WRAP` is given with the exact mode, a part-covered pixel's channel that passes 255 shall keep its low 8 bits. | K10 5.9 |
| GFX-R481 | X | If a render passes 500000 points or 128 times the icon's area of coverage, then it shall stop and the render call shall return an error, in either mode. | K10-R14 |
| GFX-R482 | U | The point and coverage budgets shall be `thread_local`. | K10 9 |
| GFX-R483 | U | No exception shall cross the C interface: a budget's end shall return `HVIF_NOT_HVIF` and any other exception `HVIF_NO_MEMORY`. | K10-R17 |
| GFX-R484 | U | `hvif::draw()` shall draw nothing more of an icon once an exception is raised. | K10 5.9 |

### 5.24 BXVI files

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R500 | X | If the data is under 16 bytes, lacks `BXVI`, or its version word is not 1, then `hvif_file_count()` shall return -1. | K10 5.9 |
| GFX-R501 | U | `hvif_file_count()` shall return a count that is never negative for a BXVI file, and never more than its entries could fill. | K10 12 |
| GFX-R502 | U | `hvif_file_entry()` shall walk the entries from the first offset and check that each entry's 28-byte header, its length and its HVIF length lie inside the data and the entry. | K10 12 |
| GFX-R503 | U | `hvif_file_entry()` shall return 1 with the entry's 12-character name (ended by a NUL), width, height, HVIF data and length, and 0 for an entry it cannot reach. | K10 5.9 |

### 5.25 The tile twin

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R520 | U | `roslin_tiles_take()` shall return 2, and keep nothing, for no buffer, an offset past the buffer, or a block shorter than its atlas's start. | M15-R08 |
| GFX-R521 | X | If the magic is not `TLES` or the version not 4, or the geometry is bad (map 1 to 128 squares each way, tile edge 4 or more, columns 1 or more, atlas 1 to 1024 by 1 to 4096, columns times tile within the atlas's width, atlas at least a tile high, the atlas and materials inside the block), then `roslin_tiles_take()` shall return 2. | M15-R08 |
| GFX-R522 | U | The twin shall clamp the sprite count to 256 and the tile count to 1024, and draw a tile number at or above the tile count as tile 0. | M15-R09 |
| GFX-R523 | E | When the art number, atlas size or tile edge changes, the twin shall copy the pictures again and make the atlas's levels by halving while the edge stays even and 4 or more. | M15 3.4 |
| GFX-R524 | U | `roslin_tiles_take()` shall mark for drawing each changed square with its 8 neighbours, the squares of changed sprites and the old and new outline. | M15-R13 |
| GFX-R525 | U | `roslin_tiles_draw()` shall draw only the marked squares unless the view, the output or the block's look changed, and return the union of what it drew in `box`, or 1 when it drew nothing. | M15-R13 |
| GFX-R526 | X | If there is no block, no output, a size of 0 or less, or a stride under 4 times the width, then `roslin_tiles_draw()` shall return 2. | M15 5.1 |
| GFX-R527 | U | The twin shall draw from the largest level that is not shrunk past half its size. | M15-R14 |
| GFX-R528 | U | The twin shall use no more than 8 threads in one draw. | M15-R15 |
| GFX-R529 | U | Whether a tile has water shall be looked up by the tile's own number, the same way for drawing and for `roslin_tiles_water()`. | M15 3.4 |
| GFX-R530 | U | `roslin_tiles_moving()`, `roslin_tiles_water()`, `roslin_tiles_again()`, `roslin_tiles_info()` and `roslin_tiles_forget()` shall report movement, report water in view, force a whole redraw, give six facts of the block, and forget it, as M15 5.1 says. | M15 5.1 |
| GFX-R531 | U | No exception shall leave the twin's C functions. | M15 5.1 |

### 5.26 The tower twin

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R550 | X | If `roslin_tower_render()` is given no buffer or output, a size of 0, or blocks that do not fit the buffer, then it shall return 2. | M15-R08 |
| GFX-R551 | X | If the live block's seqlock count is odd or changes while it is read, then `roslin_tower_render()` shall return 1 and draw nothing. | M15-R11, M15-R12 |
| GFX-R552 | U | The twin shall make its textures again when the art's generation or size, or a live section's generation or the day flags, change. | M15 3.3 |
| GFX-R553 | U | The twin's textures shall belong to one tower document, so that two documents never draw with each other's. | M15 3.3 |
| GFX-R554 | U | `roslin_tower_render()` shall draw only the clip that lies inside the tower, return 0 with nothing drawn for an empty clip, and return 3 when the twin fails. | M15 5.1 |

### 5.27 The scene presenter

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R570 | U | `roslin-scene` shall run as a program of its own that takes the engine buffer only as descriptor 3, so that no MIT program links GPL code. | M15-R18 |
| GFX-R571 | X | If `roslin-scene` is given no size, or 0, then it shall print its usage and exit with 2; if the buffer cannot be mapped, exit with 1. | M15 5.1 |
| GFX-R572 | U | `roslin-scene` shall answer each `draw W H LIVE PAGES OUT` line with one line: `drawn`, `busy`, or `error ...`. | M15 5.1 |
| GFX-R573 | X | If the frame, computed without overflow, does not fit the buffer, or the live block lies past the pages, then `roslin-scene` shall answer `error the frame does not fit the buffer`. | M15-R08 |
| GFX-R574 | E | When the live block's frame count is odd, `roslin-scene` shall answer `busy` and draw nothing. | M15-R26 |
| GFX-R575 | U | `roslin-scene` shall use at most 8 asset pages, each at most 16 MB, and answer `error a page does not fit the buffer` for one that does not fit. | M15-R10 |
| GFX-R576 | U | `scene-probe` shall act as a test engine that writes the fixture scene, and `scene-fixture` shall write a buffer file holding it. | M15 5.1 |

### 5.28 The GPU helpers' frame loop

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R590 | U | `gpl_start()` shall map descriptor 4 as the engine buffer at its size, and fail with `no buffer on descriptor 4` when it has none. | K11 5.10 |
| GFX-R591 | U | `gpl_start()` shall take the render node from `ROSLIN_RENDER_NODE`, else that of the card with a connected panel or monitor, else `/dev/dri/renderD128`. | K11 11 |
| GFX-R592 | X | If the context needs extensions it lacks, or its renderer is `llvmpipe` or `softpipe`, then `gpl_start()` shall fail with the reason. | K11-R25 |
| GFX-R593 | U | `gpl_start()` shall set `MESA_SHADER_CACHE_DIR` to `/tmp/roslin-mesa-cache` unless it is set. | K11 11 |
| GFX-R594 | U | The loop shall keep a log and a statistics file named `/tmp/NAME.PID.log` and `.stat`, remove them when it ends or is signalled, and sweep those of ended processes at the start. | K11 5.10 |
| GFX-R595 | U | The loop shall open its log and statistics files without following a link. | M15-R24 |
| GFX-R596 | U | On a `page W H [X Y PW]` line with sizes from 1 to 8192, the loop shall make three buffers of that size, or of that size times the density in force (docs/GPU-LAYER.md), or four where frames may be early or in a chain, and say `gpu N W H FOURCC STRIDE OFFSET MODHI MODLO` with their descriptors, or `gpu 0` when it cannot. | K11 5.10 |
| GFX-R597 | U | The loop shall keep only the newest `draw` line, and draw once for it when a buffer is free. | K11 5.10 |
| GFX-R598 | U | The loop shall never draw into a buffer that is posted, shown or queued. | K11-R27 |
| GFX-R599 | E | When `gpu on` arrives with two descriptors, the loop shall map the first as the layer's block and take it only if its magic is right and it is as large as a block, and take the second as the wake pipe. | K11 5.10 |
| GFX-R600 | E | When a frame is drawn with the layer on, the loop shall post it (frame number and buffer, with release order) as soon as it is drawn, or in a chain as soon as the GPU has been told of it, wake the presenter, and say `posted` when it is shown or passed over. | K11 5.10 |
| GFX-R601 | X | If the oldest queued frame has not been shown for 100 ms, then the loop shall read its frames back into its page, at most one every 40 ms. | K11-R28 |
| GFX-R602 | S | While there is no layer, the loop shall read every frame back into the page and say `drawn`. | K11 5.10 |
| GFX-R603 | U | The loop shall say `drawn` or `checked` only when the frame was read back into the page. | K11 5.10 |
| GFX-R604 | E | When `check` arrives, the loop shall draw, read back and say `checked NOTE ARGS`. | K11 5.10 |
| GFX-R605 | E | When `gpu off` arrives, the loop shall read every frame back from then on. | K11 5.10 |
| GFX-R606 | U | The loop shall keep at most 4 received descriptors, close the rest, drop a line over its 8 KiB buffer, and end on `quit` or the socket's end. | K11 5.10 |
| GFX-R607 | O | Where built with `GPL_SOFT`, the loop shall use Mesa's software GL, and, when `/tmp/roslin-gl-soft-present` exists, a stand-in presenter that counts frames drawn into a held buffer. | K11 5.10 |
| GFX-R675 | E | When `density N` arrives, the loop shall take the panel as having N/1000 pixels to one of the page's, each way, and with `fixed` shall draw at that whatever a frame costs. | docs/GPU-LAYER.md 2 |
| GFX-R676 | E | When the buffers are to have another size and a frame has been drawn with the layer on, the loop shall read that frame back into the page and say `redrawn` before it makes the new buffers. | K11 5.10 |
| GFX-R677 | E | When `gpu on` arrives with the layer on already, the loop shall use the block and the wake pipe that came last. | K11 5.10 |
| GFX-R678 | O | Where a helper has called `gpl_early()` before `gpl_run()`, the loop shall prepare the next frame while the GPU draws this one once a fifth of 90 frames are late, and go back to frames in turn after ten seconds of frames that would fit. It shall not do so for a film, nor on a Raspberry Pi. | docs/GPU-LAYER.md 7 |
| GFX-R679 | O | Where the GPU is a Raspberry Pi's (V3D), its buffers come from the contiguous heap, EGL has native fences and the helper has called `gpl_early()`, the loop shall post frames in a chain, at most two on their way at once, unless `ROSLIN_GPL_CHAIN` is 0. | docs/GPU-LAYER.md 7.1 |
| GFX-R680 | O | Where frames are in a chain and the helper has called `gpl_steady()`, the loop shall show a new frame at every second refresh, and never sooner. | docs/GPU-LAYER.md 7.1 |
| GFX-R681 | O | Where the helper has called `gpl_dense_late()`, the loop shall lower the density by late frames and not by their mean time. | docs/GPU-LAYER.md 3 |
| GFX-R682 | O | Where the helper has called `gpl_dense_own()`, the loop shall leave the density to the helper. | docs/GPU-LAYER.md 3 |

### 5.29 The GPU helpers

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R630 | X | If a helper is started with the wrong arguments, then it shall print its usage and exit with 2. | M15 5.1 |
| GFX-R631 | X | If `gpl_start()` fails, or a helper's shaders do not build, then the helper shall say `nogpu WHY` and exit with 1, so that the shell draws with the twin. | M15-R22 |
| GFX-R632 | U | Each helper's draw function shall return 0, so that no frame is posted, when the draw line or the block is not valid or nothing was drawn. | M15 3.6 |
| GFX-R633 | U | Each helper shall check every size and offset in its blocks against the buffer before it reads the bytes they name. | M15-R08 |
| GFX-R634 | U | `roslin-film-gl` shall not draw a frame whose seqlock count is odd or changes while it is read, trying at most 8 times. | M15-R11 |
| GFX-R635 | U | `roslin-film-gl`'s pixels shall equal the engine's `rgb.rs` pixels byte for byte: each output pixel the rounded mean of the source pixels it covers, converted by BT.709 limited range in integers. | M15-R23 |
| GFX-R668 | O | Where the layer for a film drawn by the GPU is refused and the GPU is a Raspberry Pi's (V3D), `roslin-film-gl` shall say `nogpu` and end, so that the engine makes the film's pictures itself. | docs/PLAYER.md 10.4 |
| GFX-R669 | O | Where the GPU is a Raspberry Pi's (V3D) and its buffers come from the contiguous heap, `roslin-film-gl` shall copy the film's Y, Cb and Cr into a YU12 layer at the film's own size, and draw nothing, unless `ROSLIN_FILM_PLANES` is 0. | docs/SCREEN-LAYERS.md 9 |
| GFX-R636 | U | `roslin-film-gl` shall draw only the frame the draw line names, and say no frame drawn when the block holds another. | M15 5.1 |
| GFX-R637 | U | `roslin-tiles-gl` shall pick the level the tile twin picks, and keep at most 8 levels. | M15-R14 |
| GFX-R638 | U | `tools/box-gl.py` shall stop the build when any marker or substitution in BOX's presenter source is not found the expected number of times. | M15-R25 |
| GFX-R664 | U | A helper that has not called `gpl_dense()` shall be given buffers of the page's size, and every frame read back shall be of the page's size. | docs/GPU-LAYER.md 2 |
| GFX-R665 | S | While the mean time of 30 frames is over 11 ms, or of 8 frames over 33 ms, and the density is over 1, the loop shall lower the density, to no less than 1, unless the density line says `fixed` or the helper has called `gpl_dense_late()` or `gpl_dense_own()`. | docs/GPU-LAYER.md 3 |
| GFX-R666 | U | `roslin-glass-gl` shall take a picture of the text whose size is the page's or a whole number of times it, to 4, and draw the scan lines, the curve and the glow as large on the page whatever that number and the density are. | docs/GPU-LAYER.md 2.2 |
| GFX-R667 | S | While a traced picture is being made, the 3D view's loop shall not raise the density. | docs/GPU-LAYER.md 3 |
| GFX-R683 | X | If the display refuses the layer of a film's own planes, then `roslin-film-gl` shall make buffers of R, G, B and A and draw the film with the GPU. | docs/SCREEN-LAYERS.md 9 |

### 5.30 Skia and the developer tools

| id | pat. | requirement | trace |
|---|---|---|---|
| GFX-R660 | U | Skia m157 shall be built by `gfx/skia/build-host.sh` for the Mac and by `gfx/skia/build-box.sh` for `aarch64` and `x86_64` static musl through the zig wrappers, with FreeType bundled, libpng and zlib on, and fontconfig, HarfBuzz, ICU, the shaper, PDF, GL, Vulkan, Ganesh, Graphite and SVG off. | K10 6.1 |
| GFX-R661 | U | `gfx/skia/skpdf.mk` shall compile Skia's `src/pdf`, `src/pathops` and `SkClipStackUtils.cpp` into `out/<target>/skpdf.a`, linked before `libskia.a`. | K10 6.1 |
| GFX-R662 | U | lookdemo shall lay out a scene file and draw it in each named theme to PNG with timings; lookcmp, pngdiff and sprcompare shall compare pictures; spritesheet shall draw a file's sprites; rofont_test, hvif_test and ro2ttf shall do the work of K10 5.11. | K10 5.11 |
| GFX-R663 | X | If a tool is given too few arguments, then it shall print its usage and exit with a non-zero status. | K10 5.11 |

## 6. Interfaces

K10, M15 and K11 give them in full; this document does not repeat them.

| interface | where |
|---|---|
| coordinates, colours, the data model | K10 5.1, 5.2 |
| the Look class | K10 5.3 |
| window part codes | K10 5.4 |
| theme specifications and override lines | K10 5.5 |
| previews | K10 5.6 |
| rosprite, rofont, hvif | K10 5.7, 5.8, 5.9 |
| Theme, BXVI and Tools files | K10 5.10 |
| the developer tools | K10 5.11 |
| Skia and the resources | K10 6 |
| the style, state, tools and painter's state | K10 7 |
| the twins' C and Rust calls, the programs' command lines and lines | M15 5.1 |
| the engine buffer's offsets and the tile map block | M15 6.2, 6.3 |
| the GPU helper library and its line protocol | K11 5.10; `gfx/gpulayer/gpulayer.h` |
| the layer's block, as wimpd and the presenter see it | K11 5; `proto/wimpd_layers.h` |

## 7. Verification

The suites are rows of `tests/suites.tab` (HLD-R28, K10 14, M15 8).

| suite | requirements |
|---|---|
| `themetest` (`tests/themetest.cpp`) | GFX-R01, GFX-R10, GFX-R20 to GFX-R33, GFX-R40 to GFX-R52, GFX-R80 to GFX-R83, GFX-R100, GFX-R140 to GFX-R149, GFX-R180 to GFX-R196, GFX-R210 to GFX-R222, GFX-R240 to GFX-R247, GFX-R260 to GFX-R267, GFX-R280, GFX-R284, GFX-R286 to GFX-R293, GFX-R330 to GFX-R334 |
| `platinumtest` (`tests/platinumtest.cpp`) | GFX-R28 to GFX-R30, GFX-R184, GFX-R187, GFX-R188, GFX-R221, GFX-R245, GFX-R286 |
| `decltest` (`tests/decltest.cpp`) | GFX-R370 to GFX-R374 |
| `robusttest` (`tests/robusttest.cpp`) | GFX-R120, GFX-R121, GFX-R390, GFX-R391 |
| `wirefuzz`, `wimptest`, `menutest`, `dragtest`, `filertest`, `taskmgrtest`, `displaytest`, `composebench` | GFX-R01, GFX-R106, GFX-R122 to GFX-R128, GFX-R280, GFX-R281, GFX-R310 to GFX-R314, GFX-R350, GFX-R351 |
| `tk-look` | GFX-R13, GFX-R160, GFX-R285 |
| `rosapps-metropole` | GFX-R520 to GFX-R528 |
| `rosapps-metropole-gl` (`tests/tilesglsoft.c`) | GFX-R637, GFX-R638 (tiles) |
| `rosapps-movies-gl` (`tests/filmglsoft.c`) | GFX-R596 to GFX-R602, GFX-R607, GFX-R634, GFX-R635 |
| `rosapps-reel-gl` | GFX-R634, GFX-R635 |
| `rosapps-terminal-gl` (`tests/glassglsoft.c`) | GFX-R607, GFX-R666 |
| `rosapps-utf8` (`tests/utf8paint.cpp`) | GFX-R671, GFX-R672 |
| `rosapps-scenery` | GFX-R570, GFX-R572, GFX-R574 to GFX-R576 |
| `rosapps-apps3` | GFX-R550 to GFX-R552, GFX-R554 |
| `gplfilestest` (`tests/gplfilestest.c`) | GFX-R594 |
| `gpldensitytest` (`tests/gpldensitytest.c`) | GFX-R665, GFX-R678 to GFX-R681 |
| `filmplanestest` (`tests/filmplanestest.c`) | GFX-R669 |
| `gfx/look`: `make run`, `make compare` (not in the gate) | GFX-R36, GFX-R44, GFX-R53, GFX-R662 |
| `gfx/tests/sprites-in-box.sh` with `SprProbe.bas` and sprcompare (not in the gate) | GFX-R396 to GFX-R402, GFX-R420 |
| `gfx/rofont`: `make check` (not in the gate) | GFX-R440, GFX-R442, GFX-R446 to GFX-R450, GFX-R262 |
| `gfx/hvif`: `make compare`, `synth`, `haiku`, `time` (not in the gate) | GFX-R85, GFX-R470 to GFX-R480 |

Tests we want:

- a load that fails after `wimpcolour` lines, and a preview drawn with
  other `wimpcolour` lines, each leaving the palette as it was (GFX-R14,
  GFX-R375);
- a writable icon whose text is wider than it, with the caret at its end,
  the text and the caret checked against each other (GFX-R223);
- `Chrome.Focus front` in a sprite theme, the front window without the
  focus looking active (GFX-R194);
- a theme with a one-pixel `tile_1` sprite (GFX-R198);
- `L99999999999` and a long indirected string in a field, unblended
  (GFX-R213, GFX-R266);
- an icon rendered in canvas mode past the point budget (GFX-R481);
- a BXVI header with a count of &FFFFFFFF (GFX-R501);
- a font whose `\M` names `/x` or `.x`, an IntMetrics leaf with a long
  number, and a reused `err` string (GFX-R444, GFX-R451, GFX-R452);
- the tile twin with an atlas wider than its columns, water animating
  (GFX-R529); bad input that makes it allocate past memory (GFX-R531);
- two tower documents open at once (GFX-R553);
- `roslin-scene` asked for a frame of 2^31 by 2^31 (GFX-R573);
- `roslin-tower-gl` and `roslin-scene-gl` with shaders that do not build,
  and their pixels on Mesa's software GL against the twins (GFX-R631,
  GFX-R632);
- the frame loop with a page that does not fit its buffer, a short layer
  block, and a link at its log's name (GFX-R595, GFX-R599, GFX-R603);
- `roslin-film-gl` asked for a frame the block does not hold (GFX-R636);
- `menu_separators` against `build_menu()` with 3D borders (GFX-R290);
- each override and Theme file refusal of sections 5.4 and 5.5 one by
  one, which today only themetest's pictures cover.

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| GFX-R631, GFX-R632 | `roslin-scene-gl`'s and `roslin-tower-gl`'s draw functions return 1 after the magic check whatever BOX's `draw_scene3d()` or `draw_tower()` did (`gfx/scene-gl/roslin-scene-gl.c`, `gfx/tower-gl/roslin-tower-gl.c`). Those return early when the shaders did not build, there is no whole frame yet, or no art. A cleared frame is then posted, and a helper whose shaders never build never says `nogpu`, so the shell never falls back to the twin: the scene or tower stays black or background. Medium. The early returns are in BOX's code as staged, read in part; needs a run to confirm on real hardware. |
| GFX-R14, GFX-R375 | `Look::load()` writes `rosprite::wimp_palette` (`gfx/look/look_skia.cpp`) before any of its failures, so a failed load still changes the process's palette. The previews load their private Look through the same call (`gfx/look/look_preview.cpp`), so a preview with other `wimpcolour` lines recolours the calling task's own windows; `Keep` saves only `D` and `S_`. The palette is also written without synchronisation while another thread may draw with it. Medium; the visible effect needs a run to confirm. |
| GFX-R444 | `parse_redirect()` takes the `\M` target from the file (`gfx/rofont/rofont_skia.cpp`) and `font_dir()` joins it with `fs::path(root) / n` after turning `.` into `/`. A target of `/etc/x` or `.x` (which becomes `/x`) is absolute, so the root is discarded and an `Outlines*` file outside the fonts tree is read and parsed. Low to medium: it needs a font file placed under a fonts root. |
| GFX-R481 | In canvas mode `hvif::draw()` catches the budget's `TooBig` and every other exception and draws nothing more (`gfx/hvif/hvif_skia.cpp`); `render_canvas()` then returns `HVIF_OK` with a part-drawn icon. Only exact mode returns `HVIF_NOT_HVIF`. The look uses exact mode, so this reaches only canvas-mode callers. Low. |
| GFX-R452 | `base_number()` calls `std::stoi()` on the digits of an `IntMetrics` leaf (`gfx/rofont/rofont_skia.cpp`), which throws `std::out_of_range` for a long number, and `load()` has no handler. A font directory with `IntMetrics99999999999` ends the program that loads it. `::isdigit` is called on a plain `char`. Low. |
| GFX-R198 | `draw_tile()` makes a surface of the tile sprite's screen size, `(width << xeig) >> 1` (`gfx/look/look_furn.cpp`), and uses it without checking. A 1-pixel tile sprite of eig 0 gives a width of 0, a null surface and a crash. Tile sprites come from the theme's pool only (`tile_find()`). Low; the crash needs a run to confirm. |
| GFX-R223 | `draw_icons()` sets `D.scroll_caret` and then clears it before the icon is drawn (`gfx/look/look_draw.cpp`), so the text is placed without scrolling, while `icon_caret()` places the caret with scrolling. When the text is wider than the field, the caret and the text can disagree. Low to medium; needs a run to confirm. |
| GFX-R194 | `window_colours()` sets the title colour from `WF_FOCUS` alone (`gfx/look/look_draw.cpp`), while `window_active()` (`look_furn.cpp`) honours `Chrome.Focus front`. A sprite theme's title, and a painted window with its own title colours, follow the focus, not the front window. Low. |
| GFX-R553 | The tower twin keeps one cache for the process (`gfx/tower/src/lib.rs`), keyed by the art's generation and size and the live block's generations, not by the document. Two towers whose keys match draw with the first's textures; two that differ rebuild them at every frame. Low; whether two engines' keys can match needs a run. |
| GFX-R529 | `find_wet()` numbers tiles by their place in the atlas, row times the atlas's columns (`gfx/tiles/tiles.cpp`), but a tile is drawn from `(n % cols, n / cols)` with the block's columns. The draw's and `roslin_tiles_water()`'s lookups index the table by tile number. When the atlas is wider than columns times the tile, which `roslin_tiles_take()` allows, the wrong tiles count as wet: water stops moving or still squares are redrawn. `roslin_tiles_water()` also uses level 0's table and the draw the chosen level's. Low: the pixels are right. |
| GFX-R603 | `read_back()` returns without reading when the page's region does not fit the buffer (`gfx/gpulayer/gpulayer.c`), but the loop still says `drawn` or `checked`. Low. |
| GFX-R599 | `gpu on` maps the first descriptor for 4096 bytes with no `fstat()` (`gfx/gpulayer/gpulayer.c`); a shorter memory object raises SIGBUS at the magic check. Low: the descriptor comes from wimpd through the shell. |
| GFX-R595 | The log and statistics files are opened by path in `/tmp` with `fopen(..., "a")` and `fopen(..., "w")` (`gfx/gpulayer/gpulayer.c`), which follow a link, and the log has no size limit. Low: the names hold the process number, and the helper runs in the Mesa root. |
| GFX-R573 | `draw()` checks `at.checked_add(w * h * 4)` but computes `w * h * 4` itself unchecked (`gfx/scene/src/main.rs`), and again where it copies the picture; the release profile does not check overflow, so a huge W and H wrap and pass. The result is an allocation failure or a slice panic, and `panic = "abort"` ends the presenter. Low: the shell passes the page's size. |
| GFX-R636 | `fgl_draw()` reads N from the draw line and discards it (`gfx/film-gl/film_gl.h`), and `film_planes.h` does the same; the frame shown is whatever the block holds. Low. |
| GFX-R531 | `tiles.cpp` has no `try` at all; `std::bad_alloc` from the map of blocks or the vectors, or `std::system_error` from making a thread, leaves an `extern "C"` function and ends the shell. Low. |
| GFX-R501 | `hvif_file_count()` returns `(int)get32(f + 8)` unchecked (`gfx/hvif/hvif_skia.cpp`): a count of &FFFFFFFF reads as -1, "not a BXVI file", and a large count is never held to what the data can hold. Each `hvif_file_entry()` walks from the first entry, so the look's cap of 4096 (`look_res.cpp`) is what bounds the work. Low. |
| GFX-R451 | `load()` does not clear `err` on entry, and reports `err` if it is not empty when the IntMetrics file cannot be read (`gfx/rofont/rofont_skia.cpp`), so a caller that reuses its string gets the earlier message. Low. |
| GFX-R213 | `L` takes `atoi()` of whatever digits follow (`gfx/look/look_draw.cpp`), and the wrapped text's height is `(lines - 1) * ls + 32` in 32-bit signed arithmetic, which overflows for a large spacing. Low. |
| GFX-R266 | The unblended text path makes an 8-bit surface over the whole string's width (`paint_run()` in `gfx/look/look_draw.cpp`), not clipped to the canvas or the clip, so a long indirected string of which any part can be seen allocates its full width each time it is drawn. Low. |
| GFX-R335 | `motif_grid()` calls `rosprite::read_file()` with the `Motif` value as written (`gfx/look/look_texture.cpp`), not joined to the theme's directory and not through `read_plain()` without links. The path is relative to the process's directory or absolute. Low: no shipped theme names a motif. |
| GFX-R197 | `draw_work_impl()` does not set `D.title_font` or `D.menu_font` (`gfx/look/look_furn.cpp`); `draw_window_impl()` does. A menu item drawn by `draw_work()` after another Look's `draw_window()` on the thread takes that Look's handle, which `fontref()` bounds but may name another font. Low. |
| GFX-R161 | `font_find()` appends handles without a limit (`gfx/look/look_skia.cpp`), though the header says 1 to 255. Low. |
| GFX-R591 | The panel search tries only the connectors eDP-1, eDP-2, HDMI-A-1, HDMI-A-2, DP-1 to DP-4 and LVDS-1 (`gfx/gpulayer/gpulayer.c`); a card whose display is on another (DP-5, HDMI-A-3, DSI) falls to `renderD128`. Low. |
| GFX-R290 | `menu_separators()` starts from `vis.y1 - scy - G/2` (`gfx/look/look_furn.cpp`), while `build_menu()` starts the items at `-B - G/2` with B = 4 under 3D borders (`look_skia.cpp`, the first item's y1). The separators may sit 4 OS units above the items. Needs a run to confirm against a reference picture. |

### 8.1 A comment that is out of date

The comments of `gfx/tiles/tiles.h` say that a tile number past the count
is masked. It is drawn as tile 0, and `roslin_tiles_draw()` returns 2 for
bad arguments as well as for no block, as M15 5.1 says.

## 9. Known limitations

K10 15 and M15 9 list them. Those that bear on these requirements:

- One Wimp palette for each process: Looks with different `wimpcolour`
  lines cannot live in one process (GFX-R12).
- Fonts are drawn without hinting. The Wimp's own text (icons, titles and
  menus) is Latin-1; only the UTF-8 calls take other characters
  (GFX-R671). The look's measures ignore kerning, as the Wimp does
  (GFX-R262).
- rofont reads a font file whole, with no size or work limit; a glyph's
  path may have 100000 segments, and every glyph may name the same data.
  The fonts come from the system's fonts tree.
- `lay_backdrop()` scales a tile with eigen factors other than the
  screen's again for each tile it lays.
- A preview's pointer is good until the cache is next cleared (GFX-R374).
- hvif's exact mode at mask scale 8 and 1024 pixels makes a 64 MiB mask.
- The tile twin holds one lock over every document, so two maps are not
  drawn at once.
- `roslin-scene` reads the frame count once, so a frame the engine starts
  writing during a draw can be drawn torn; the shell waits for it with no
  time limit.
- No suite draws `roslin-tower-gl` or `roslin-scene-gl`, or exercises the
  frame loop's GBM and DMA-BUF path with a real presenter.
- Many `res/` entries are links into the BOX checkout.

## 10. Related documents

- [K10](../../ROSLINSPEC/key/K10-gfx-look.md): the look's design.
- docs/THEMES.md: ROSLIN's own themes.
- [M15](../../ROSLINSPEC/minor/M15-games-scenes.md): the twins, the scene presenter and the GPU helpers.
- [K11](../../ROSLINSPEC/key/K11-presenter-display.md): the presenter, and the GPU helper library (5.10).
- docs/MOVIES-GPU.md: the film helper and its pacing.
- [wimpd/spec.md](../wimpd/spec.md): wimpd, which measures and composes with the look.
- [libriscos/spec/swi-graphics.md](../libriscos/spec/swi-graphics.md): the Font Manager and OS_SpriteOp over rofont and rosprite.
- [K03](../../ROSLINSPEC/key/K03-libriscos-wimp.md): each task's Look.
- [K19](../../ROSLINSPEC/key/K19-printing.md): drawing on PDF pages.
- [M02](../../ROSLINSPEC/minor/M02-appearance-display.md): Appearance, the previews and the user's overrides.
- [K20](../../ROSLINSPEC/key/K20-build-test.md): the build and the suites.

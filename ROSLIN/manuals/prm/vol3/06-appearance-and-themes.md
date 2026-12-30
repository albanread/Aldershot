# Appearance and themes

## Introduction and Overview

The desktop's look is chosen by the user and kept outside the programs. A *theme* sets the whole desktop's look: the window furniture, the menus, the icon bar, the backdrop, the colours, the fonts and the icons. The *look lines* chosen in !Appearance then override the theme's Wimp colours, accents, highlight, icon set and fonts. The backdrop has a colour and, optionally, a tile laid over it.

Two of the desktop's own applications set these:

- !Appearance (`apps/appearance/`) chooses the theme, the controls, the backdrop and its tint, the colours, the icon set, the fonts, the sound and the screen blanker;
- !Display (`apps/display/`) chooses the screen's mode, its scale, the colour depth the desktop is shown in and the night light.

They keep their choices in `$ROSLIN_HOME/Choices/Appearance` and `$ROSLIN_HOME/Choices/Display`, which wimpd reads when it starts. Both send their changes to wimpd, which publishes them in the mirror and tells every task, so that every task reloads its look immediately.

This chapter describes the themes supplied with ROSLIN, the choices files, the rules for application icons, and the calls a program uses to read or change the look. Chapter *Sprites, fonts and the look* describes how the look is drawn.

## Technical details

### Themes

A theme is a directory under `$ROSLIN_RES/Themes`, holding a `Theme,fff` file and the theme's sprites, Tools file and vector icons. BOX's themes are links into the BOX checkout; ROSLIN's own are files in `res/Themes`. `res/Fonts` is arranged in the same way: BOX's fonts are links, and `System.Pixel` is ROSLIN's own.

| Theme | Whose | What it is |
|---|---|---|
| Classic, Iyonix, Morris4, Sovereign, Ursula | RISC OS 5.30's | Sprite themes: RISC OS's own tools |
| Cube, Granite, Graphite, HighContrast, Nord, Paper, Pewter, PewterTeal, Win2K | BOX's | Painted themes |
| Pinstripe | ROSLIN's, from BOX's | A painted theme; the accent in the title bar marks the active window |
| Archimedes | ROSLIN's | RISC OS 2's desktop |
| AcornFlat | ROSLIN's | RISC OS 3.1's flat desktop with Homerton |
| Slab, Mica, Agate, Lattice, Harbour, Facet, Weft | ROSLIN's | Theme files only, each with its inspiration written at its head |

`Classic` (and the empty name, and `none`) is the look that RISC OS's ROM provides.

A *sprite theme* draws its furniture from the sprites of its Tools file, as RISC OS does. A *painted theme* draws it from the settings of its Theme file: faces, bevels, finishes, textures, round corners. A theme may name a base theme, whose settings it builds on.

### Controls from another theme

The *controls* are the window furniture, buttons, writable fields, and option, radio, adjuster and pop-up icons. They may be taken from a second theme, written `THEME+CONTROLS`. The menus, the icon bar, the backgrounds and the icons then remain those of the first theme.

### Look lines

The *look lines* (also called override lines) override a theme's settings:

| Line | Meaning |
|---|---|
| `wimpcolour N &BBGGRR00` | Wimp colour N, 0 to 15 |
| `accent N &BBGGRR00` | Step N of the theme's accent ramp, 0 to 6, light to dark |
| `highlight &BBGGRR00` | The highlight, an eighth accent colour |
| `icons SET` | The vector icon set of theme SET |
| `font NAME SIZE16` | The desktop font, at SIZE16 sixteenths of a point (192 is 12 pt, the default) |
| `menufont NAME SIZE16` | The menu and title font |
| `shade on` | A double click on a title bar rolls the window up to its title bar |

wimpd keeps only lines that start with these words, up to 480 bytes in all, and discards an `icons` line whose name contains `/` or `..`.

### Choices/Appearance

!Appearance writes these lines, in this order:

| Line | Present | Meaning |
|---|---|---|
| `theme NAME` | Always | The theme |
| `controls NAME` | When set | The theme whose controls are used |
| `backdrop &BBGGRR00[ TILE]` | Always | The colour, and the tinted copy if there is one, otherwise the tile |
| `paper TILE` | When a tile is set | The original tile |
| `papertint off\|accent\|colour` | Always | The tint setting |
| `papertintcolour &BBGGRR00` | Always | The tint colour |
| `papertintstrength N` | Always | The tint strength, 10 to 100 |
| `wallpaper tiled\|centred\|scaled` | Always | The layout |
| `moving NAME` | While something moves | What moves over the backdrop: `snow`, `leaves`, `petals`, `seeds` or `fireflies` |
| `blank N` | Once chosen | The blanker's delay in minutes |
| The look lines | When set | As above |

wimpd reads this file when it starts (`--choices`), and takes the `theme`, `controls`, `backdrop`, `wallpaper`, `moving` and `blank` lines and the look lines. It reads lines of up to 512 bytes. The `controls` line is also read by `*WimpTheme` when it is given a theme name without a `+`. `roslin.theme=NAME` on the kernel command line is used only until the file names a theme.

### The backdrop and its tint

The backdrop is a colour, and optionally a sprite file laid over it: tiled from the top left (`WB_TILE`, 0), centred (`WB_CENTRE`, 1), or scaled to the screen (`WB_SCALE`, 2).

A tile may be *tinted*, which recolours it towards a colour while keeping its texture. The tint is off, follows step 3 of the theme's accent ramp, or uses a chosen colour. !Appearance makes the tinted copy and keeps only the copy in use in `$ROSLIN_HOME/Choices/Wallpaper`, named `LEAF-RRGGBB-STRENGTH,ff9` (the tile's leaf cut at its first comma, the tint colour, and the strength). The copy is a sprite file of one sprite named `wallpaper`, 32 bits a pixel. A tile that has any pixel that is not fully opaque is not tinted.

The tint keeps each pixel's distance from the tile's mean luma: for luma L = 299R + 587G + 114B and mean M, each component's target is the tint's component plus (L - M) / 1000, and the result is (original × (100 - s) + target × s + 50) / 100 at strength s.

### Choices/Display

The file contains up to three lines, each ended by a newline: `mode W H SCALE`, `colours WORD` and `night on N` or `night off N`. W and H are the display's resolution in pixels, and the desktop is W / SCALE by H / SCALE. WORD is `16M`, `64K`, `256`, `16`, `grey256` or `grey16`. N is the night light's strength, 1 to 100. !Display writes one line and keeps the others unchanged. wimpd reads the file when it starts, if `ROSLIN_HOME` is set, and uses the mode only if it is one of the screen's modes; otherwise it looks for the lines in the `--choices` file. It uses the first `colours` line whose word it recognises, and the first `night` line.

### Modes and the Display Manager

A mode is a display resolution W × H at a whole-number scale, and the desktop is W / scale × H / scale desktop pixels, each 2 OS units. Chapter *The presenter and the display* describes which modes each display offers.

Only a task called `Display Manager` may set the mode, or any task when wimpd runs with `--control`. !Display registers under that name, and wimpd also keeps its icon immediately to the left of the Task Manager's. When the mode changes, wimpd closes the menus, ends any drag, sets the new screen size, broadcasts Message_ModeChange, re-opens each open top-level window onto the screen (unless the window's flag bit 6 is set), and sends Open_Window_Request to the task of every open top-level window.

!Display asks before it keeps a mode. A box asks "Keep this mode?", and the old mode is restored after 10 seconds, on Escape, or on Go back. A mode that is not kept does not outlive the program.

### The colour depth

The display's mode is always 16 million colours, 32 bits a pixel, and so is every program's screen. The colour depth is a filter applied on the way to the panel, so that the desktop, as wimpd composes it, is shown reduced to one of RISC OS's palettes. Programs' mode variables, pixel formats, sprites and surfaces do not change, and a screen shot (`WD_CTL_SHOT`) is wimpd's frame, unfiltered.

| Depth | `WDEPTH_` | What the desktop is shown in |
|---|---|---|
| 16 million colours | `WDEPTH_16M` (0) | every pixel as programs draw it (the default) |
| 16 colours | `WDEPTH_16` (1) | the Wimp's 16 colours. A pixel that is already one of them is unchanged; any other is dithered (4 × 4 ordered) to the nearest by ColourTrans's weights |
| 256 colours | `WDEPTH_256` (2) | RISC OS's standard 256 colour palette, the nearest colour, no dither |
| 64K colours | `WDEPTH_64K` (3) | five bits of red and blue and six of green, each rounded |
| 16 shades of grey | `WDEPTH_GREY16` (4) | luminance (0.299, 0.587, 0.114) in 16 levels, dithered as 16 colours are |
| 256 shades of grey | `WDEPTH_GREY256` (5) | luminance in 256 levels |

Where a presenter shows the desktop, the reduction is a final pass on the GPU over each frame's damage. On wimpd's own displays (`drm` and `mem`) it is done as the changed rectangles are copied to the screen. The palettes and the reduction of a pixel are in `proto/wimpd_depth.h`, which both use.

!Display sets the depth immediately, without asking, because the screen can always be seen, and writes it to Choices/Display. The tasks that may set a mode may also set the depth.

### The night light

A second filter on the way to the panel, after the colour depth, shades the whole screen to a warm colour for use in the dark. Its strength is 0 (off) to 100. Each gun is multiplied by a number that depends only on the strength. At 100, red is multiplied by 230/256, green by 156/256 and blue by 66/256. The arithmetic is in `proto/wimpd_night.h`. The pointer is shaded too. Programs' pixels, screen shots and recordings are not.

The task named `Display Manager` sets it with `wimp_night_light()`, and any task may ask for its strength. !Display writes it to Choices/Display as `night on N` or `night off N`. A program whose user asks for it sends Message &53D47 to the task `Display Manager`, with one word, the strength wanted or 0. When it changes, wimpd broadcasts Message &53D46, with one word, the strength now. A program that shades its own window should stop while the screen is shaded.

### A change of look

When a program sets the theme or the look lines, wimpd reloads the theme into a second Look first. If the reload fails, wimpd keeps the old theme and lines and replies with `WE_BAD_PATH`. Otherwise it publishes the new theme and lines in the mirror and broadcasts Message_WimpThemeChanged (&53D00), and every task reloads its look. Each task redraws its windows in the new look, and need do nothing more unless it caches colours or sizes itself.

### Application icons

Every application a ROSLIN machine shows has its own icon, large and small, in the filer and on the icon bar. The rules are these:

1. RISC OS's own icons are unchanged in every theme and icon set: Edit, Draw, Paint, !Help, !Printers, the Task Manager's cog, and the directory, application, file-type and disc icons. A theme's vector set may carry a tracing of them.
2. Another program's own icon is kept: PipeDream, StrongED, StrongHelp, ChangeFSI, NetSurf.
3. ROSLIN's own icons are drawn by `tools/mkappicons.py`, on a 64-unit grid, light from the top left, a dark outline of one pixel, and a soft shadow. No outside art is used.
4. The icons are vector icons (HVIF), drawn at the screen's own pixel size. A sprite that an application already had remains in its `!Sprites` as the fallback.

`tools/mkappicons.py` draws every icon twice, whole for `!name` (34 pixels at 90 dpi) and with fine detail left out for `sm!name` (18 pixels), and writes `res/AppIcons/SpritesV,a6f`. `tools/appicons.py APPDIR`, the last step of each application's build rule, adds the application's two icons to its `!SpritesV`. A sprite name is at most twelve characters, so `!DataExplorer`'s icons are `!dataexplore` and `sm!dataexplo`.

The desktop's own programs in `/roslin/bin` are never booted by the filer, so they load their own icons with `ro_icon_sprites()` before they create an icon on the icon bar.

## The calls

These are declared in `libriscos/riscos_wimp.h`, with the structures of `proto/wimpd_proto.h`.

### `wimp_set_theme()`

**Prototype**

```
int wimp_set_theme(const char *name);
```

**On entry**

*name* is a theme specification, `THEME` or `THEME+CONTROLS`.

**On exit**

Returns 0, or a `WE_` error from wimpd.

**Use**

Changes the desktop's theme, as `*WimpTheme` does. The call does not save the theme, which !Appearance writes to `Choices/Appearance`.

**Related calls**

`wimp_set_look()`

### `wimp_set_look()`

**Prototype**

```
int wimp_set_look(const char *lines);
```

**On entry**

*lines* are look lines, one to a line. `""` selects the theme's own settings.

**On exit**

Returns 0, or `WE_BAD_PATH` if the look with these lines cannot be loaded, in which case the old lines are kept.

**Use**

Applies the chosen colours, icon set and fonts over the theme's. Every task reloads its look immediately.

### `wimp_set_backdrop()`

**Prototype**

```
int wimp_set_backdrop(uint32_t colour, const char *tile);
int wimp_set_backdrop_laid(uint32_t colour, const char *tile, int layout);
```

**On entry**

*colour* is &BBGGRR00. *tile* is a sprite file laid over it, or NULL. *layout* is `WB_TILE`, `WB_CENTRE` or `WB_SCALE`.

**Use**

Sets the backdrop. `wimp_set_backdrop()` tiles the sprite.

### `wimp_set_moving()`

**Prototype**

```
int wimp_set_moving(int what);
```

**Use**

Sets what moves over the backdrop: `WMOV_NONE`, or `WMOV_SNOW`, `WMOV_LEAVES`, `WMOV_PETALS`, `WMOV_SEEDS` or `WMOV_FIREFLIES`. Any other value is refused. The GPU's presenter draws it. On battery power, or with no presenter, the backdrop is still. The call does not save the setting, which !Appearance writes to the choices file, as `moving snow` for example.

### `wimp_set_blank()`

**Prototype**

```
int wimp_set_blank(int minutes);
```

**Use**

Blanks the screen after this many minutes with no input; 0 means never. The call does not save the delay, which !Appearance writes to the choices file as `blank N`.

### `wimp_screen_size()`

**Prototype**

```
int wimp_screen_size(int32_t *w, int32_t *h);
```

**On exit**

Returns 0 with the screen's size in OS units.

**Use**

After a mode change, this returns the new size.

### `wd_modes`

**Definition**

```
#define WD_MAX_MODES 48
enum { WM_READ = 0, WM_SET = 1, WM_DEPTH = 2, WM_NIGHT = 3 };
#define WMF_CURRENT 1u
#define WMF_NATIVE 2u
struct wd_mode { int32_t w, h, scale; uint32_t flags; };
struct wd_modes {
    int32_t n, current;
    int32_t panel_w, panel_h;
    struct wd_mode mode[WD_MAX_MODES];
    uint32_t depth;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `wd_mode.w`, `wd_mode.h` | The display resolution in pixels |
| `wd_mode.scale` | Display pixels per desktop pixel |
| `wd_mode.flags` | `WMF_CURRENT` the mode in use; `WMF_NATIVE` the display's preferred mode, at the scale it starts at |
| `n`, `current` | The modes in the list, and the index of the one in use |
| `panel_w`, `panel_h` | The display's own size in pixels |
| `depth` | The colour depth in use, a `WDEPTH_` value. It is last, so that an older reader's copy is complete |

### `wimp_screen_modes()`

**Prototype**

```
int wimp_screen_modes(int op, const struct wd_mode *m, struct wd_modes *out);
```

**On entry**

*op* is `WM_READ` or `WM_SET`. For `WM_SET`, *m* is the mode to use, one of the list's.

**On exit**

Returns 0 with the list in *out*, as it is after the call; or `WE_BAD_REQUEST` for a mode that is not listed or does not fit the surfaces, or when the task may not set the mode.

**Use**

`WM_READ` reads the screen's modes. `WM_SET` makes *m* the screen's mode immediately. Only the Display Manager may do so, or any task when wimpd runs with `--control`.

**Related calls**

`wimp_screen_size()`, `wimp_screen_depth()`

### `wimp_screen_depth()`

**Prototype**

```
int wimp_screen_depth(int depth, struct wd_modes *out);
```

**On entry**

*depth* is a `WDEPTH_` value (`proto/wimpd_depth.h`). *out* may be null.

**On exit**

Returns 0 with the list in *out*, if given, whose `depth` is the one now in use; `WE_BAD_REQUEST` for a depth that is not known; or `WE_NOT_OWNER` when the task may not set it.

**Use**

Shows the desktop in that colour depth from the next frame. The mode, the screen's size and every program's pixels are unchanged, and no Message_ModeChange is sent. Only the Display Manager may do so, or any task when wimpd runs with `--control`. The call makes the request `WD_MODE` with op `WM_DEPTH`.

**Related calls**

`wimp_screen_modes()`

### `wimp_night_light()`

**Prototype**

```
int wimp_night_light(int strength, int *now);
```

**On entry**

*strength* is 0 (off) to 100, or -1 to ask and change nothing. *now* may be null.

**On exit**

Returns 0 with the strength in use in `*now`, if given, or a `WE_` error.

**Use**

Sets the night light over the whole screen. The same tasks as for a mode may set it, and any task may ask. The call makes the request `WD_MODE` with op `WM_NIGHT`.

**Related calls**

`wimp_screen_depth()`

### `Message_ModeChange` (&400C1)

**Message block**

| Offset | Contents |
|---|---|
| R1+20 | The new screen's width in OS units |
| R1+24 | The new screen's height in OS units |

**Use**

Broadcast by wimpd after the screen's mode has changed. RISC OS's message has no data, but ROSLIN's carries the new size, which a RISC OS program ignores. The constant is `MSG_MODE_CHANGE`.

### `Message_WimpThemeChanged` (&53D00)

**Message block**

| Offset | Contents |
|---|---|
| R1+20 | The theme's name, 64 bytes |

**Use**

Broadcast by wimpd after the theme or the look lines have changed. libriscos reloads the task's look, and a task that keeps colours or sizes from the look reads them again.

## Application notes

### Following the look

A program that draws with the Wimp client's painting calls and the Wimp colours follows the theme without any further work. A program that measures the furniture (the title bar's height, the scroll bars' widths) or caches colours reads them again on Message_WimpThemeChanged.

### Choosing colours

The Wimp colours 0 to 15 are set in !Appearance. A program refers to them by number and receives the colours chosen there.

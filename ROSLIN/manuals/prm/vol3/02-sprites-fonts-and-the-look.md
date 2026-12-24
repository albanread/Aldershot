# Sprites, fonts and the look

## Introduction and Overview

The *look* is ROSLIN's drawing library. It reads RISC OS themes, sprites, outline fonts and vector icons, and it draws window furniture, icons, menus, the icon bar and text as the RISC OS Wimp draws them. It is written in C++ over Skia m157, using Skia's CPU raster back end only. One loaded theme is called a *Look*.

wimpd uses the look to measure windows and compose the screen, and every task uses its own copy to draw its own work areas and icons. Because wimpd and every task link the same code, a window's furniture (drawn by wimpd) and its work area (drawn by its task) always agree. The library follows RISC OS 5.30's Wimp and SpriteExtend pixel for pixel where it can, and BOX's themes where RISC OS has no equivalent.

The look has four parts, each in `gfx/`:

| Part | Files | What it does |
|---|---|---|
| rosprite | `gfx/sprite_skia.h`, `gfx/sprite_skia.cpp` | Reads RISC OS sprite files into Skia images, and plots them with SpriteExtend's pixel choices |
| rofont | `gfx/rofont/` | Reads RISC OS outline fonts (`Outlines` and `IntMetrics`) into Skia typefaces |
| hvif | `gfx/hvif/` | Renders vector icons (HVIF, in BXVI files of type &A6F) |
| look | `gfx/look/` | Themes, furniture, icons, menus, the icon bar, text, the caret |

A program written for RISC OS reaches this code through the SWIs of chapter *Graphics SWIs* and the Wimp SWIs. A ROSLIN program draws through the Wimp client's painter (Volume 2), which calls the look's task drawing calls. This chapter describes the formats the look reads, the rules it draws by, and its interfaces for a program that calls it directly.

## Technical details

### Coordinates and colours

The look works in OS units, always 2 OS units to a pixel, with y counting up from the bottom of the screen. A point (x, y) falls on pixel (x/2 + pxo, screen_h/2 - 1 - y/2 + pyo), where `pxo` and `pyo` are the pixel offsets given to `Look::begin()`.

Every colour inside the look is a word `&BBGGRR00`, as RISC OS writes palette entries. The value `0xFFFFFFFF` means "no colour". Theme files write colours as `&RRGGBB` or `#RRGGBB`.

The Wimp's 16 colours are `rosprite::wimp_palette`. There is one set in each process, as RISC OS has one palette, and a Look loaded with its own overrides sets them.

### Sprite files

A sprite file (type &FF9) is a RISC OS sprite area without its first word. rosprite reads every format:

- old and new mode words, and RISC OS 5's mode words;
- 1 to 32 bits a pixel, 16-bit 1:5:5:5, 5:6:5 and 4:4:4:4, 24-bit, and CMYK;
- their own palettes, or the default ones;
- old-format masks (the image's depth), 1-bit masks and 8-bit alpha masks.

A sprite of fewer than 8 bits a pixel with no palette is drawn in the Wimp's colours: 1 bpp maps to Wimp colours {0, 7}, and 2 bpp to {0, 2, 5, 7}. An 8 bpp sprite with no palette, or with an old 16-entry palette, uses the default 256 colours.

| Type | Pixels |
|---|---|
| 1 to 4 | Paletted, at 1, 2, 4 and 8 bpp |
| 5 | RGB 5:5:5 |
| 6 | RGB 8:8:8 with a spare byte |
| 7 | CMYK |
| 8 | 24 bpp |
| 10 | RGB 5:6:5 |
| 16 | RGB 4:4:4:4 |

In a RISC OS 5 mode word, flags bit 14 swaps red and blue and flags bit 15 marks alpha. Mode word bit 31 means an 8-bit alpha mask.

An error affects only the sprite that has it. A short header, a height or row width over 16384, offsets outside the sprite, an unknown mode or type, or too many pixels causes the sprite to be omitted, and the area's error contains `NAME: reason` (several joined by `; `). One sprite may contain at most `MAX_SPRITE_PIXELS` (64 Mi) pixels, and an area four times that by default.

When a sprite is plotted at another size, rosprite chooses source pixels by SpriteExtend's rule: when shrinking it takes source pixel (k + 1) * d / m - 1, and when enlarging k * d / m, with rows counted from the bottom.

### The sprite pool

The Wimp's sprite pool holds the theme's sprites and those that programs add with `*IconSprites` or by supplying a sprite area. Each task keeps its own copy of the pool in its Look, and wimpd keeps its own. A file passed to `*IconSprites` may be at most `ICON_FILE_BYTES` (8 MiB) and `ICON_FILE_PIXELS` (32 Mi pixels). `*IconSprites NAME` loads `NAME22` if it exists, otherwise `NAME`, and also loads the vector icons `NAMEV` beside it, which are drawn in place of the sprites of the same names.

### Outline fonts

A RISC OS outline font is a pair of files in a directory named after the font: `Outlines`, which contains the glyph shapes, and `IntMetrics`, which contains the advances and kerns. `Homerton.Medium` is `Homerton/Medium/` under a fonts root.

1. The IntMetrics file gives the advances, kerns and metrics.
2. The Outlines file must be version 4 to 8 with the magic `FONT`. A bitmap font is refused. A file that does not start with `FONT` must be of the `\M` kind, which takes another font's outlines through a matrix. Obliques are made this way.
3. The encoding is the font's own `Encoding` file, else `Encodings/_Base<n>` (n from the name `IntMetrics<n>`), else `_Default`. Latin-1 is mapped by glyph name. When fewer than 10 of A to Z map, the font is a symbol font and Latin-1 maps to itself.
4. The glyphs become a Skia typeface.

Text is painted at 90 dots per inch, so the size in pixels is size16 * 5 / 64, where size16 is the size in sixteenths of a point. Pen positions come from the IntMetrics advances, without kerning. A width in OS units is (millipoints / 800) * 2, rounded down to whole pixels. Without font blending, coverage is quantised to 16 levels and the mix of foreground and background is drawn opaque, as the Font Manager draws without FontBlending.

### Vector icons

A *vector icon* is an HVIF icon, drawn on a 64 by 64 unit grid at any size. Vector icons come in BXVI files (type &A6F), usually named `!SpritesV` or `NAMEV` beside a sprite file. A vector icon is drawn in place of a sprite of the same name.

A BXVI file is laid out as:

| Part | Contents |
|---|---|
| Header, 16 bytes | The magic `BXVI`, a version word of 1, a count, and the offset of the first entry |
| Each entry, 28 bytes then data | Its total length, a 12-byte name, its width, its height, the HVIF data's length; then the HVIF data, padded to a word |

An HVIF icon has styles (colours and gradients), paths, and shapes, each shape with a style, paths, a transform, transformers and a level-of-detail range. In exact mode (`HVIF_MODE_EXACT`) the icon is drawn as BOX's own renderer draws it: colours are composited in linear light, and within a pass the topmost shape takes its coverage of a pixel first. In canvas mode (`HVIF_MODE_CANVAS`) it is drawn with plain Skia source-over drawing. An icon larger than 500000 points, or with coverage over 128 times its area, is refused.

### Themes

A theme is a directory under the themes root, holding a `Theme,fff` file and the theme's sprites, Tools file and vector icons. A *theme specification* is `THEME` or `THEME+CONTROLS`, which is a desktop theme with another theme's controls. The empty string, `Classic` and `none` all mean the ROM look. Chapter *Appearance and themes* describes the themes and how they are chosen.

A Theme file consists of lines of the form `Key: value` under `[Section]` headers. `|` starts a comment, a CR ends a line as an LF does, and keys ignore case.

A *Tools file* is a sprite file of the furniture's pieces: `bicon`, `cicon`, `ticon`, `sicon`, `iicon`, the title bar pieces `tbarlcap`, `tbarmidt`, `tbarmidb`, `tbarrcap`, the scroll bar pieces, and the rest. Most have a pressed variant named `p` plus the name, and a name with the suffix `22` is tried first. Optional colour tables `table_0` to `table_15` hold 256 pixels each; if any is present, `table_2` is required.

### Overrides

The overrides are lines of `Choices/Appearance` that the look understands, applied over the theme:

| Line | Meaning |
|---|---|
| `wimpcolour N &BBGGRR00` | Sets Wimp colour N (0 to 15) |
| `accent N &BBGGRR00` | Sets accent ramp entry N (0 to 6) |
| `highlight &BBGGRR00` | Sets the highlight colour |
| `icons NAME` | Uses the vector icons of theme NAME |
| `font NAME SIZE16` | Sets the desktop font |
| `menufont NAME SIZE16` | Sets the title and menu font |
| `shade on` or `shade off` | Window shading, used by wimpd |

A colour may be written with `#` in place of `&`, and its low byte is ignored. Font sizes must be 64 to 640 sixteenths of a point. A font or icon set name that contains `/` or starts with `.` is ignored. At most 480 bytes of override lines are kept.

### Icons

For each icon that is not deleted, the look parses its validation string, decides its colours, and draws it. The validation commands it reads are:

| Command | Meaning |
|---|---|
| `L[n]` | Wrapped text, n OS units between lines (default 40) |
| `F` | Font colours: two hexadecimal digits, background then foreground |
| `R t,h` | Border type t and highlight h |
| `C` | True colours: up to 8 hexadecimal values separated by `/` |
| `S` | Sprite names; the second, after a comma, is used when selected |
| `D` | Password character |

A shaded icon has each colour moved to its luma grey, halfway towards white. A selected sprite is drawn inverted, and a shaded sprite is greyed.

### The caret

The caret is drawn by exclusive-or on the pixels, from Wimp_SetCaretPosition's R4:

| Bits of R4 | Meaning |
|---|---|
| 0 to 15 | Height |
| 16 to 23 | Colour, used when bit 26 is set |
| 24 | A VDU 5 caret |
| 25 | Invisible |
| 27 | Untranslated colour |

The default colour is Wimp colour 11, EORed against Wimp colour 0.

### Window part codes

`Look::hit()` returns the part of a window at a point:

| Code | Part | Code | Part |
|---|---|---|---|
| -1 | Work area | -8 | Down arrow |
| -2 | Back | -9 | Adjust size |
| -3 | Close | -10 | Left arrow |
| -4 | Title bar | -11 | Horizontal well |
| -5 | Toggle size | -12 | Right arrow |
| -6 | Up arrow | -13 | Frame |
| -7 | Vertical well | -14 | Iconise |
| 0 | Outside the window | | |

For -7 and -11, the well position is -1 before the thumb, 0 on it and 1 after it.

### Threads

The library has no locks. Its drawing state is kept for each thread, so different threads can use different Looks at the same time. For example, wimpd's Wimp thread measures with one Look and its compose thread draws with another. `rosprite::wimp_palette` is one global for the process, written by every `Look::load()`, so two Looks loaded with different `wimpcolour` lines share one palette and the last load wins. The preview calls (`gfx/look/look_preview.h`) are not thread safe.

## The calls

### rosprite

These are in the namespace `rosprite`, in `gfx/sprite_skia.h`.

### `rosprite::Sprite`

**Definition**

```
struct Sprite {
    std::string name;
    int width = 0, height = 0;
    int xeig = 1, yeig = 1;
    int log2bpp = 0;
    bool has_palette = false, has_mask = false, alpha_mask = false;
    uint32_t mode = 0;
    sk_sp<SkImage> image;
};

struct Area {
    std::vector<Sprite> sprites;
    std::string error;
    const Sprite *find(const std::string &name) const;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `width`, `height` | The size in pixels |
| `xeig`, `yeig` | OS units a pixel: 1 << eig |
| `log2bpp` | The depth |
| `has_palette`, `has_mask`, `alpha_mask` | What the sprite has |
| `mode` | The mode word |
| `image` | Unpremultiplied RGBA, row 0 the top |
| `Area::error` | Empty when the file was read whole |

### `rosprite::read_file()`

**Prototype**

```
Area read_file(const std::string &path, size_t max_pixels = MAX_SPRITE_PIXELS * 4, size_t *pixels = nullptr);
Area read_bytes(const uint8_t *data, size_t length, size_t max_pixels = MAX_SPRITE_PIXELS * 4, size_t *pixels = nullptr);
```

**On entry**

*path* is a sprite file of at most 1 GiB, or *data* and *length* its bytes. *max_pixels* is the largest number of pixels that all its sprites may contain together.

**On exit**

Returns the area. A sprite past *max_pixels*, or one that cannot be read, is omitted and reported in the area's error. `*pixels`, if given, is the number of pixels read. A file that cannot be read gives the error `cannot open PATH`.

**Related calls**

`read_plain()`, `draw_at()`

### `rosprite::read_plain()`

**Prototype**

```
bool read_plain(const std::string &path, size_t max, std::vector<uint8_t> &out, bool follow = true);
```

**Use**

Reads an ordinary file of at most *max* bytes into *out*. The file is opened once and what was opened is checked, so a pipe, a device or a directory is refused and never waited for. When *follow* is false, a name that is a link is also refused.

### `rosprite::draw_at()`

**Prototype**

```
void draw_at(SkCanvas *c, const Sprite &s, float x, float y, int eig = 1, const SkPaint *paint = nullptr);
```

**Use**

Draws a sprite with its top left at *x*, *y* (pixels) at the size the desktop shows it, where one destination pixel is 1 << *eig* OS units (1 for the usual desktop). The pixels kept or repeated are those SpriteExtend chooses.

### `rosprite::lay_backdrop()`

**Prototype**

```
enum { LAY_TILE = 0, LAY_CENTRE = 1, LAY_SCALE = 2 };
void lay_backdrop(SkCanvas *c, const Sprite &s, int w, int h, int layout, const SkIRect *clip = nullptr);
```

**Use**

Lays a backdrop sprite over a screen of *w* by *h* pixels, as the Pinboard lays it: tiled from the top left, centred, or scaled to the whole screen (each way by itself). With *clip*, only the tiles that meet it are drawn.

### rofont

These are in the namespace `rofont`, in `gfx/rofont/rofont_skia.h`.

### `rofont::load()`

**Prototype**

```
bool load(const std::string &root, const std::string &name, Font &out, std::string &err,
          const Options &opt = {});
std::vector<std::string> list_fonts(const std::string &root);
```

**On exit**

`load()` returns true with the font in *out*, or false with *err* set. `list_fonts()` returns every font under *root*, that is, each directory with an `Outlines` file and an `IntMetrics` file, named with dots and sorted.

**Use**

*name* is a font's name such as `Homerton.Medium`, and *root* a Fonts directory. Glyph ids are the font's own character codes. Advances and kerns are in thousandths of an em, and glyph paths in ems, with y down.

### `rofont::layout()`

**Prototype**

```
uint16_t glyph_of(const Font &f, uint32_t ch);
float layout(const Font &f, std::string_view latin1, float size, float x, float y,
             std::vector<uint16_t> &glyphs, std::vector<SkPoint> &pos, bool kern = true);
float draw_text(SkCanvas *c, const Font &f, std::string_view latin1, float x, float y, float size,
                const SkPaint &paint, bool kern = true);
```

**On exit**

`glyph_of()` returns a Unicode character's glyph id, or 0 if the font has none. `layout()` and `draw_text()` return the end x.

**Use**

`layout()` converts Latin-1 bytes into glyph ids and pen positions from (*x*, *y*), at *size* pixels to the em, with the IntMetrics advances and, if *kern* is set, its kern pairs. `draw_text()` lays out and draws. Text is given as Latin-1 (or glyph ids), never as UTF-8. For UTF-8, see `rofont::resolve()`.

### `rofont::resolve()`

**Prototype**

```
struct Char { uint32_t cp = 0; bool byte = false; };
Char next_utf8(std::string_view s, size_t &i);
int cells_of(uint32_t cp);
Resolved resolve(const Font &f, const Fallbacks &fb, Char c);
void make_lines_font(const Font &base, Font &out);
std::string lines_font_name(const std::string &base);
```

**On exit**

`next_utf8()` returns the character at *i* and moves *i* past it. `cells_of()` returns 0, 1 or 2. `resolve()` returns the character's `source` (`SRC_FONT`, `SRC_SYMBOL`, `SRC_DINGBATS`, `SRC_LINES`, `SRC_SET`, `SRC_BOX` or `SRC_NONE`), its `glyph` in that source's font, and its `cells`.

**Use**

These are in `gfx/rofont/rofont_text.cpp`. `next_utf8()` reads UTF-8 as the desktop's UTF-8 calls do. A valid sequence is its code point. Any other byte is the Latin-1 character of that byte, with `byte` set. An overlong form, a surrogate or a code point above U+10FFFF is U+FFFD. `cells_of()` returns 0 for a combining mark or a zero-width character, 2 for an East Asian Wide or Fullwidth character or an emoji, and otherwise 1. `resolve()` tries *f*, then `fb.symbol` (Sidney), then `fb.dingbats` (Selwyn), then the drawn glyphs for U+2500 to U+259F, then `fb.set` (the font set, DejaVu), and finally the box (`BOX_GLYPH`, or `WIDE_BOX_GLYPH` for two cells). For a Greek letter that *f* lacks, `fb.set` is tried first, so that the whole alphabet is from one font. A combining mark or a control character is `SRC_NONE`. A `byte` is *f*'s own Latin-1 glyph. `make_lines_font()` makes the drawn glyphs for a font, named by `lines_font_name()`. Box drawing and blocks are as wide as its digits, so that they join in a font of fixed pitch, and the box is 0.6 em wide (1.2 em for a wide one). `load()` maps a symbol font's glyph names to code points (Adobe's Symbol and Dingbats names), for `resolve()`, but `glyph_of()` is unchanged for such a font.

### hvif

These are C functions in `gfx/hvif/hvif_skia.h`. They return `HVIF_OK` (0), `HVIF_BAD_VALUE` (1: no icon, no image, or a size of 0 or over `HVIF_MAX`, 1024), `HVIF_NOT_HVIF` (2: not an HVIF icon, or a damaged one) or `HVIF_NO_MEMORY` (3).

### `hvif_is_hvif()`

**Prototype**

```
int hvif_is_hvif(const void *data, size_t length);
```

**On exit**

Returns non-zero when the bytes start with the HVIF magic, `ncif`.

### `hvif_render_rgba()`

**Prototype**

```
int hvif_render_rgba(const void *hvif, size_t length, uint32_t width, uint32_t height,
                     uint8_t *rgba, int mode);
```

**On entry**

*hvif* and *length* are one icon. *width* and *height* are the size to fill, in pixels. *mode* is `HVIF_MODE_EXACT` (0), `HVIF_MODE_CANVAS` (1), or `HVIF_MODE_EXACT | HVIF_MODE_WRAP` (2).

**On exit**

*rgba* receives 4 bytes a pixel, R G B A, not premultiplied, with row 0 at the top and *width* * 4 bytes a row.

**Use**

The icon is scaled by *width* / 64. With `HVIF_MODE_WRAP`, a part-covered pixel's colour channel that exceeds 255 keeps its low 8 bits, as BOX's renderer's does.

### `hvif_render()`

**Prototype**

```
int hvif_render(const void *hvif, size_t length, uint32_t width, uint32_t height,
                uint32_t *image, uint8_t *alpha, uint32_t stride);
```

**Use**

This is the same call as BOX's `vicon_render`. *image* words are &00BBGGRR, *alpha* (which may be NULL) is one byte a pixel, and *stride* is the bytes a row. The icon is drawn in exact mode, with channels limited to 255.

### `hvif_file_count()`

**Prototype**

```
struct hvif_entry {
    char name[13];
    uint32_t width, height;
    const uint8_t *hvif;
    uint32_t length;
};
int hvif_file_count(const void *file, size_t length);
int hvif_file_entry(const void *file, size_t length, uint32_t i, struct hvif_entry *entry);
```

**On exit**

`hvif_file_count()` returns the number of icons in a BXVI file, or -1 if the data is not one. `hvif_file_entry()` fills *entry* for icon *i*.

**Use**

Finding entry *i* walks the entries from the first. The entry's `hvif` points into the file's own bytes.

### The Look

`rolook::Look`, in `gfx/look/look_skia.h`, is one loaded theme with its sprite pool and fonts. The structures it draws (`Box`, `Icon`, `Window`, `Menu`, `MenuItem`) are shaped as the Wimp's; their full definitions are in the header.

### `rolook::Paths`

**Use**

This holds the places a Look loads from: the themes directory, the Wimp's sprites directory and the fonts directory, the `wimp_nov3` flag, and the override lines (`over`). A program normally takes them from `$ROSLIN_RES`, as libriscos does.

### `rolook::Look::load()`

**Prototype**

```
bool load(const Paths &paths, const std::string &theme, std::string &err);
```

**On exit**

Returns true, or false with *err* set: `Theme 'X' not found`, `Theme 'X' (the controls) not found`, or `no desktop font (Homerton.Medium) under DIR`.

**Use**

Loads a theme specification. The state is rebuilt from scratch, except the sprites added to the pool, which are kept. However, the vector icons that `icon_sprites()` took from BXVI files are discarded and must be added again. On failure the state may be partly reset, so wimpd loads a new theme into a second Look first.

**Related calls**

`theme_join()`, `look_over_lines()`

### `rolook::theme_join()`

**Prototype**

```
std::string theme_join(const std::string &theme, const std::string &controls);
void theme_split(const std::string &spec, std::string *theme, std::string *controls);
std::string look_over_lines(const std::string &text);
```

**Use**

`theme_join()` and `theme_split()` make and split a specification `THEME+CONTROLS`. `look_over_lines()` filters a choices file down to the override lines the look understands, in order.

### `rolook::Look::begin()`

**Prototype**

```
void begin(SkCanvas *c, int32_t screen_h, int px_offset_x = 0, int px_offset_y = 0);
```

**Use**

Sets the canvas, the screen height in OS units and the pixel offset, before the draw calls.

### `rolook::Look::draw_window()`

**Prototype**

```
void draw_window(const Window &w, const std::function<void(int32_t ox, int32_t oy)> &task = {});
void draw_work(const Window &w, const std::function<void(int32_t ox, int32_t oy)> &task = {});
```

**Use**

`draw_window()` draws the shadow, the furniture, the work area, the task's drawing, the icons and the corners. `draw_work()` draws the work area alone, clipped to the visible area. *task* is called with the screen origin of the work area, (vis.x0 - scx, vis.y1 - scy), to draw the task's own content.

### `rolook::Look::find_font()`

**Prototype**

```
int find_font(const std::string &name, int size16);
```

**On exit**

Returns a font handle of 1 or more, or 0 if the font is not found.

**Use**

The size is in sixteenths of a point. The same name and size return the same handle.

### `rolook::Look::hit()`

**Prototype**

```
int hit(const Window &w, int32_t x, int32_t y, int *well_where = nullptr);
```

**On exit**

Returns the window part code at the point (see *Window part codes*).

### `rolook::Look::caret()`

**Prototype**

```
void caret(int32_t x, int32_t y, uint32_t hf);
```

**Use**

Draws the Wimp caret by EOR on the pixels. *hf* is Wimp_SetCaretPosition's R4.

### `rolook::Look::icon_sprites()`

**Prototype**

```
bool icon_sprites(const std::string &path, std::string &err, size_t max_pixels = ICON_FILE_PIXELS, size_t *pixels = nullptr);
bool area_sprites(const uint8_t *data, size_t len, std::string &err, size_t max_pixels = 0);
bool sprite_size(const std::string &name, int32_t *w, int32_t *h);
const rosprite::Sprite *pool_sprite(const std::string &name);
```

**Use**

`icon_sprites()` adds a sprite or BXVI file to the pool, as `*IconSprites` does. `area_sprites()` adds a task's sprite area, and a *max_pixels* of 0 means the sprite reader's own limit. `sprite_size()` returns a pool sprite's size in OS units. `pool_sprite()` returns a pool sprite, or NULL.

## Application notes

### Giving an application its icons

An application's `!Boot` or `!Run` file loads its icons with `*IconSprites`:

```
IconSprites <Obey$Dir>.!Sprites
```

This loads `!Sprites22` if it exists, otherwise `!Sprites`, and the vector icons `!SpritesV` beside it. A vector icon is drawn in place of the sprite of the same name at every size, so an application with vector icons looks sharp on a display of any scale.

### Converting a font

`tools/ro2ttf` converts a RISC OS outline font to TrueType through rofont, for use outside ROSLIN. `gfx/spritesheet` draws every sprite of a file on a chequered PNG, which is a quick way to check a sprite file.

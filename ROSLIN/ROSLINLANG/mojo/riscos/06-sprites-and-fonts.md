# Sprites and fonts

Two modules of the riscos package draw images and text in the RISC OS way. `riscos.sprites` loads, creates and plots sprites, RISC OS's bitmap images, and can redirect drawing into a sprite. `riscos.fonts` finds outline fonts and paints and measures text in them. On ROSLIN both are answered by the RISC OS C libraries linked into every program that uses the package: OS_SpriteOp and ColourTrans from BOX's modules, and the Font Manager over ROSLIN's font renderer.

## riscos.sprites

A sprite is a named bitmap, with its own size, pixel format and an optional mask and palette. Sprites are held in a sprite area, a block of memory that starts with a 16-byte header and contains any number of sprites. A sprite file (type &FF9) is a sprite area without its first word.

```mojo
from riscos.sprites import SpriteArea


def main() raises:
    var area = SpriteArea.load("<Obey$Dir>.Sprites")
    print(area.count(), "sprites; the first is", area.name(1))
    area.plot("ship", 100, 200)
    area.plot_scaled("ship", 400, 200, 256, 256)     # to 256 x 256 OS units
```

The calls are OS_SpriteOp's, with each sprite given by its address (the &200 reasons), and ColourTrans_SelectTable for the colours of a sprite with 256 colours or fewer, so that it is displayed correctly in any screen mode.

### Constants

| Constant | Value | Meaning |
|---|---|---|
| `USE_MASK` | 8 | Plot action flag: plot through the sprite's mask, if it has one |
| `MODE_32BPP` | `(6 << 27) \| (90 << 14) \| (90 << 1) \| 1` | A sprite mode word: 32 bits a pixel (&00BBGGRR), 90 dpi each way, square pixels of two OS units, as on the desktop |
| `MODE_8BPP` | 28 | Mode 28: 256 colours, square pixels |

The module also defines `OS_SpriteOp` (&2E), `OS_ReadModeVariable` (&35), `ColourTrans_SelectTable` (&40740) and `Wimp_SpriteOp` (&400E9).

See also: [SpriteArea.addr](#spriteareaaddr).

### SpriteArea

```
SpriteArea(size: Int)
SpriteArea.load(name: String, extra: Int = 0) raises -> SpriteArea
```

A sprite area in the program's own memory, freed when the `SpriteArea` is destroyed. `SpriteArea(size)` creates an empty area of `size` bytes, plus its header (OS_SpriteOp 9). `SpriteArea.load(name)` loads a sprite file into a new area, with room for `extra` more bytes (OS_SpriteOp 10).

The fields `area` and `size` are the area's address and size in bytes.

#### SpriteArea.addr

```
a.addr() -> Int
```

The area's address, for a SWI the module does not wrap.

See also: [SpriteArea.count](#spriteareacount).

#### SpriteArea.count

```
a.count() -> Int
```

How many sprites the area contains.

See also: [SpriteArea.addr](#spriteareaaddr), [SpriteArea.name](#spriteareaname).

#### SpriteArea.name

```
a.name(n: Int) -> String
```

The name of sprite `n`, counting from 1 (OS_SpriteOp 13). It returns `""` for a number with no sprite.

See also: [SpriteArea.count](#spriteareacount), [SpriteArea.has](#spriteareahas).

#### SpriteArea.has

```
a.has(name: String) -> Bool
```

Whether the area has a sprite of this name.

See also: [SpriteArea.name](#spriteareaname), [SpriteArea.sprite](#spriteareasprite).

#### SpriteArea.sprite

```
a.sprite(name: String) raises -> Int
```

A sprite's address (OS_SpriteOp 24). It raises the SWI's error if there is no such sprite.

See also: [SpriteArea.has](#spriteareahas), [SpriteArea.info](#spriteareainfo).

#### SpriteArea.info

```
a.info(name: String) raises -> SpriteInfo
```

A sprite's width and height in pixels, whether it has a mask, and its mode (OS_SpriteOp 40).

See also: [SpriteArea.sprite](#spriteareasprite), [SpriteArea.create](#spriteareacreate).

#### SpriteArea.create

```
a.create(name: String, width: Int, height: Int, mode: Int = MODE_32BPP) raises -> Int
```

Creates a sprite with no palette, `width` by `height` pixels, and returns its address (OS_SpriteOp 15). The area must have room for it. For 32 bits a pixel, this is about `width * height * 4` bytes and a 44-byte header.

See also: [SpriteArea.info](#spriteareainfo), [SpriteArea.pixels](#spriteareapixels).

#### SpriteArea.pixels

```
a.pixels(name: String) raises -> Int
```

The address of a sprite's top row of pixels. Rows run down the screen, each a whole number of words. A program writes pixels there directly. For `MODE_32BPP` each pixel is one word, &00BBGGRR.

See also: [SpriteArea.create](#spriteareacreate), [SpriteArea.plot](#spriteareaplot).

#### SpriteArea.plot

```
a.plot(name: String, x: Int, y: Int) raises -> None
```

Plots a sprite with its bottom left at a point in OS units, through its mask and in the correct colours (OS_SpriteOp 52, PutSpriteScaled).

See also: [SpriteArea.pixels](#spriteareapixels), [SpriteArea.plot_scaled](#spriteareaplot_scaled).

#### SpriteArea.plot_scaled

```
a.plot_scaled(name: String, x: Int, y: Int, width: Int, height: Int) raises -> None
```

Plots a sprite scaled to a width and height in OS units (OS_SpriteOp 52 with a scale factor).

See also: [SpriteArea.plot](#spriteareaplot), [SpriteArea.save](#spriteareasave).

#### SpriteArea.save

```
a.save(name: String) raises -> None
```

Saves the area as a sprite file (OS_SpriteOp 12).

```mojo
from riscos.sprites import SpriteArea, MODE_32BPP
from riscos.swi import words


def main() raises:
    var w = 64
    var h = 64
    var area = SpriteArea(w * h * 4 + 256)
    _ = area.create("grad", w, h, MODE_32BPP)
    var px = area.pixels("grad")
    for y in range(h):
        for x in range(w):
            words(px + (y * w + x) * 4)[0] = Int32((x * 4) | ((y * 4) << 8))
    area.save("<Wimp$ScrapDir>.Gradient")
    var i = area.info("grad")
    print(i.width, i.height, i.mask)
```

See also: [SpriteArea.plot_scaled](#spriteareaplot_scaled), [SpriteInfo](#spriteinfo).

### SpriteInfo

```
struct SpriteInfo(Copyable, Movable)
```

A sprite's size and mode, from OS_SpriteOp 40.

| Field | Meaning |
|---|---|
| `width` | Width in pixels |
| `height` | Height in pixels |
| `mask` | Whether it has a mask |
| `mode` | Its mode number or mode word |

See also: [SpriteArea.save](#spriteareasave), [plot_wimp_sprite](#plot_wimp_sprite).

### plot_wimp_sprite

```
plot_wimp_sprite(name: String, x: Int, y: Int) raises -> None
```

Plots a sprite from the Wimp's pool, such as `file_fff` or `!edit`, with its bottom left at a point (Wimp_SpriteOp 52). The Wimp's pool holds the icons that the desktop shows for file types and applications.

See also: [SpriteInfo](#spriteinfo), [OutputToSprite.restore](#outputtospriterestore).

### OutputToSprite

```
OutputToSprite(area: SpriteArea, name: String) raises
```

Sends graphics output into a sprite instead of the screen (OS_SpriteOp 60), until `restore()` is called or the `OutputToSprite` is destroyed. Every drawing call of [riscos.vdu](05-vdu-graphics.md) then draws into the sprite, with the origin at its bottom left.

#### OutputToSprite.restore

```
out.restore() -> None
```

Restores output to its previous destination. A second call does nothing.

```mojo
from riscos.sprites import SpriteArea, OutputToSprite, MODE_32BPP
from riscos import vdu


def main() raises:
    var area = SpriteArea(200 * 200 * 4 + 256)
    _ = area.create("picture", 200, 200, MODE_32BPP)
    var out = OutputToSprite(area, "picture")
    vdu.gcol_rgb(255, 0, 0)
    vdu.circle_fill(200, 200, 100)
    out.restore()
    area.save("<Wimp$ScrapDir>.Circle")
```

See also: [plot_wimp_sprite](#plot_wimp_sprite).

## riscos.fonts

RISC OS's outline fonts are named with dots between the family and the style: `Trinity.Medium`, `Homerton.Bold`, `Corpus.Medium.Oblique`. A size is given in points. On ROSLIN the Font Manager linked into the program answers these calls, over ROSLIN's own font renderer, using the desktop's fonts.

```mojo
from riscos.fonts import Font


def main() raises:
    var f = Font("Trinity.Medium", 24)          # 24 point
    f.set_colours(0, 0, 160)                    # dark blue on white
    f.paint("Hello", 100, 500)                  # its baseline at y = 500
    print(f.width("Hello"), "OS units wide")
```

The calls are the Font Manager's Font_FindFont, Font_Paint, Font_ScanString, Font_ConverttoOS and Font_LoseFont, and ColourTrans_SetFontColours. Coordinates are OS units.

### Constants

| Constant | Value | Meaning |
|---|---|---|
| `PAINT_OS_UNITS` | 1 << 4 | Font_Paint flag: coordinates in OS units |
| `PAINT_USE_HANDLE` | 1 << 8 | Font_Paint flag: the font handle is in R0 |
| `PAINT_KERN` | 1 << 9 | Font_Paint flag: kern the text |

The module also defines `Font_FindFont` (&40081), `Font_LoseFont` (&40082), `Font_Paint` (&40086), `Font_ConverttoOS` (&40088), `Font_ScanString` (&400A1) and `ColourTrans_SetFontColours` (&4074F).

See also: [Font.set_colours](#fontset_colours).

### Font

```
Font(name: String, points: Int, height_points: Int = 0) raises
```

A font at a size. It is a Font Manager handle, which is lost when the `Font` is destroyed (Font_FindFont). `points` is the width, and `height_points`, if given, makes the font taller or shorter than it is wide. The resolution is the screen's. A font that cannot be found raises the Font Manager's error.

The field `handle` is the font handle.

#### Font.set_colours

```
f.set_colours(red: Int, green: Int, blue: Int, bg_red: Int = 255, bg_green: Int = 255, bg_blue: Int = 255) -> None
```

Sets the colour to paint in, and the colour of the background it is painted on, which anti-aliasing blends towards (ColourTrans_SetFontColours).

See also: [Font.paint](#fontpaint).

#### Font.paint

```
f.paint(text: String, x: Int, y: Int) raises -> None
```

Paints text with the start of its baseline at a point, in OS units, kerned (Font_Paint). In a redraw it draws into the window.

See also: [Font.set_colours](#fontset_colours), [Font.width](#fontwidth).

#### Font.width

```
f.width(text: String) -> Int
```

The width of the text, in OS units (Font_ScanString, then Font_ConverttoOS). It returns 0 if the font cannot measure the text.

```mojo
from riscos.fonts import Font


def centre(f: Font, text: String, cx: Int, y: Int) raises:
    f.paint(text, cx - f.width(text) // 2, y)


def main() raises:
    var title = Font("Homerton.Bold", 36)
    title.set_colours(0, 0, 0)
    centre(title, "Centred", 640, 800)
```

See also: [Font.paint](#fontpaint).

## See also

- [riscos.vdu](05-vdu-graphics.md)
- [Desktop applications](07-desktop-applications.md)
- [SWIs on ROSLIN: graphics](12-swis-on-roslin.md#graphics-and-fonts)

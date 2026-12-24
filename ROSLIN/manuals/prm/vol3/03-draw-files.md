# Draw files

## Introduction and Overview

A *Draw file* (type &AFF, `DrawFile`) is RISC OS's vector drawing format, a header followed by objects such as paths, text, sprites and groups. A *diagram* is the bytes of a Draw file in memory.

ROSLIN renders Draw files with RISC OS's own DrawFile module and BOX's translation of the Draw module, built in two ways:

- for a program written for RISC OS, as the DrawFile SWIs (`libriscos/swix_drawfile.c`), in a 32-bit-clean program;
- for a ROSLIN program, as two typed calls declared in `libriscos/riscos_drawfile.h` (`libriscos/drawfile_typed.c`), in an ordinary 64-bit program.

On ROSLIN DrawFile is a library linked into the program. Programs that make Draw files (RISC OS's !Draw, and ROSLIN's own tools such as `tools/mksamples.py`) write the format described here.

## Technical details

### Units

Coordinates in a Draw file are in *Draw units*, 1/256 of an OS unit. A point (for text sizes) is 640 Draw units. A transformation matrix is six words: a, b, c, d as fixed-point numbers with 16 bits after the point, and e, f as Draw units.

### The header

A Draw file starts with a 40-byte header:

| Offset | Size | Contents |
|---|---|---|
| 0 | 4 | `Draw` |
| 4 | 4 | Major format version: 201 |
| 8 | 4 | Minor format version: 0 |
| 12 | 12 | The program that made the file, padded with spaces |
| 24 | 16 | The bounding box of the whole diagram: x0, y0, x1, y1 |

A file that does not start with this header gives the error `Not a draw file`.

### Objects

The objects follow the header. Each begins with its type, its size in bytes (the whole object, header included) and, for all but a font table, its bounding box:

| Offset | Size | Contents |
|---|---|---|
| 0 | 4 | Object type |
| 4 | 4 | Object size, a multiple of 4 |
| 8 | 16 | Bounding box: x0, y0, x1, y1 |
| 24 | | The object's data |

The object types are RISC OS's:

| Type | Object |
|---|---|
| 0 | Font table (no bounding box: its data starts at offset 8) |
| 1 | Text |
| 2 | Path |
| 5 | Sprite |
| 6 | Group |
| 7 | Tagged object |
| 9 | Text area |
| 10 | Text column |
| 11 | Options |
| 12 | Transformed text |
| 13 | Transformed sprite |
| 16 | JPEG |

An object of type &100 or above is offered to the libraries linked into the program (Service_DrawObjectRender). None of ROSLIN's libraries claims it, so such an object is not drawn.

#### Font table

A font table is a list of entries, each a font number byte followed by the font's name terminated by a zero. The table is padded to a word at its end. Text objects name fonts by these numbers, and font 0 is the system font.

```
00000000  size  01 "Homerton.Medium" 00  02 "Trinity.Medium" 00  pad
```

#### Text

| Offset | Contents |
|---|---|
| 24 | Text colour, &BBGGRR00 |
| 28 | Background colour hint, &BBGGRR00 |
| 32 | Text style: the font number in the low byte |
| 36 | Font width, in 1/640 point |
| 40 | Font height, in 1/640 point |
| 44 | The x and y of the start of the baseline |
| 52 | The text, ended by a zero and padded to a word |

#### Path

| Offset | Contents |
|---|---|
| 24 | Fill colour, &BBGGRR00, or &FFFFFFFF for none |
| 28 | Outline colour, &BBGGRR00, or &FFFFFFFF for none |
| 32 | Outline width in Draw units; 0 is the thinnest line |
| 36 | Path style |
| 40 | A dash pattern, when style bit 7 is set: the offset into it, the number of elements, and the elements in Draw units |
| | The path's elements |

The style word's bits are RISC OS's:

| Bits | Meaning |
|---|---|
| 0 to 1 | Join: mitred, round or bevelled |
| 2 to 3 | End cap: butt, round, square or triangle |
| 4 to 5 | Start cap |
| 6 | Winding rule: 0 non-zero, 1 even-odd |
| 7 | A dash pattern follows |
| 16 to 23 | Triangle cap width, in sixteenths of the line width |
| 24 to 31 | Triangle cap length, in sixteenths of the line width |

Each element is a tag word followed by its points:

| Tag | Element | Points |
|---|---|---|
| 0 | End of path | 0 |
| 2 | Move to | 1 |
| 5 | Close the subpath | 0 |
| 6 | Bezier curve | 3: two control points and the end |
| 8 | Draw a line to | 1 |

#### Sprite

The object's data is one sprite, as in a sprite area: its 44-byte header (size, 12-byte name, width in words less one, height less one, first and last bits used, the offsets of the image and the mask, and the mode word), then its palette if any, its image and its mask.

#### Group

A group is a 12-byte name padded with spaces, followed by the objects of the group. The group's size includes them all.

### Rendering

DrawFile walks the diagram's objects and draws each by calling the SWIs a RISC OS program would: Draw_Fill and Draw_Stroke for paths, the ColourTrans SWIs, Font_Paint for text, OS_SpriteOp for sprites and JPEG_PlotTransformed for JPEG objects. An object that fails reports its error, and the rest of the diagram is still drawn. The module's messages are read from `$ROSLIN_RES/Resources/DrawFile`.

A text object's font must be found by the Font Manager (chapter *Graphics SWIs*). A font that is not found gives an error for that object.

### The typed calls

The DrawFile module and the Draw module keep addresses in 32-bit registers, which cannot hold a 64-bit program's pointers. For the typed calls they are built a second time, into one object with private names (`out/<target>/drawfile-typed.o`), in which:

- the SWIs the module makes are passed to libriscos's table through `swix_regs()`, which passes a pointer whole;
- Draw_Fill and Draw_Stroke go straight to the Draw module, built so that a 32-bit address is a handle for a region of the program's memory.

```mermaid
flowchart TD
    Call[drawfile_paint]
    Box[Measure the box]
    Pic[Scratch picture, key colour]
    Render[DrawFile renders]
    Key[Key colour made clear]
    Win[wimp_paint_pixels]
    Call --> Box
    Box --> Pic
    Pic --> Render
    Render --> Key
    Key --> Win
```

*How drawfile_paint() draws a diagram*

`drawfile_paint()` works in these steps:

1. It makes the matrix {scale × 65536, 0, 0, scale × 65536, x × 256, y × 256}.
2. It measures the transformed diagram. An empty box returns 0 with nothing drawn.
3. It rounds the box out to whole pixels, plus one pixel all round, and gives the VDU a scratch picture of that size, cleared to a key colour that no diagram is likely to use. If the picture cannot be made, the call fails with `the diagram is too big to draw`.
4. It renders the diagram into the picture.
5. It makes every pixel of the key colour transparent and composites the rest into the window with `wimp_paint_pixels()`.

The area that the diagram does not cover is therefore left unchanged. The cost of the call grows with the diagram's box as well as its content.

## The calls

### `drawfile_bbox()`

**Prototype**

```
int drawfile_bbox(const void *diagram, size_t size, int32_t box[4], char *err, size_t n);
```

**On entry**

*diagram* is a Draw file's bytes and *size* their number.

**On exit**

Returns 0 with the diagram's bounding box in *box* (x0, y0, x1, y1, in Draw units), or -1 with the error's text in *err*, up to *n* bytes.

**Errors**

`Not a draw file`.

**Use**

A program uses this to set a window's extent before it draws the diagram. The call may be made at any time, because it draws nothing.

**Related calls**

`drawfile_paint()`

### `drawfile_paint()`

**Prototype**

```
int drawfile_paint(const void *diagram, size_t size, int32_t x, int32_t y, double scale, char *err, size_t n);
```

**On entry**

*diagram* and *size* are the Draw file. (*x*, *y*) is the position of the diagram's origin, in the painter's OS units. *scale* is its size, where 1.0 is its own size, and a scale that is not greater than 0 is taken as 1.

**On exit**

Returns 0, or -1 with the error's text in *err*. What was drawn before an error is still shown.

**Errors**

`Not a draw file`; `the diagram is too big to draw`; an object's error, such as a font that is not found.

**Threads**

Only on the thread that polls, inside a paint function.

**Use**

Draws the diagram. Call it only inside a `wimp_paint_fn` (Volume 2), the Wimp client's painter for a window's work area.

**Example**

```
static void paint(void *ctx, int32_t ox, int32_t oy)
{
    const struct doc *d = ctx;
    char err[256];
    /* work area (x, y) is at (ox + x, oy + y); the work area runs down from 0 */
    if (drawfile_paint(d->data, d->size, ox, oy - d->height_os, d->zoom, err, sizeof err))
        log_error(err);
}

/* on a redraw event: */
wimp_redraw(&ev, paint, &doc);
```

**Related calls**

`drawfile_bbox()`

### `DrawFile_Render` (&45540)

**On entry**

| Register | Contents |
|---|---|
| R0 | Flags |
| R1 | The diagram |
| R2 | Its size |
| R3 | A matrix, or 0 for the identity |
| R4 | A clip box, or 0 |
| R5 | The flatness, or 0 for the default |

**ROSLIN**

This is RISC OS's DrawFile module, linked into the program. It is for a 32-bit-clean program, and in any other it returns &1E6 `DrawFile's SWIs are for a 32-bit-clean program`. The module is started at the first call. During a redraw the diagram is drawn into the window's picture, and inside a print rectangle its paths and text are recorded as vectors (chapter *Printing*).

**Related SWIs**

DrawFile_BBox, DrawFile_DeclareFonts

### `DrawFile_BBox` (&45541)

**On entry**

| Register | Contents |
|---|---|
| R0 | Flags |
| R1 | The diagram |
| R2 | Its size |
| R3 | A matrix, or 0 |
| R4 | A 16-byte block for the box |

**ROSLIN**

As DrawFile_Render.

### `DrawFile_DeclareFonts` (&45542)

**On entry**

R0 flags, R1 the diagram, R2 its size.

**ROSLIN**

Declares the diagram's fonts to the printer driver, as on RISC OS.

## Application notes

### Showing a Draw file in a window

A ROSLIN program that shows a Draw file:

1. reads the file into memory;
2. calls `drawfile_bbox()` to find its size, and sets the window's extent from it (dividing by 256 for OS units, and multiplying by the zoom);
3. calls `drawfile_paint()` from its painter for each redraw.

The diagram is drawn again at each redraw. Because a window's surface keeps its pixels, moving or uncovering the window does not cause a redraw.

### Making a Draw file

A program that writes a Draw file writes the header, then a font table if it has text, then its objects, each padded to a word with its size filled in, and finally sets the header's bounding box to cover every object. It saves the file with type &AFF, as chapter *The program environment* of Volume 1 describes. The suites build small Draw files this way (`tests/stage4test.cpp`) to check the renderer.

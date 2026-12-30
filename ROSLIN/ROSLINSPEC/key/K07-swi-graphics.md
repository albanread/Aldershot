# K07 Graphics SWIs: Draw, DrawFile, sprites, ColourTrans, fonts, JPEG

This component is the part of the [register layer](../glossary.md#r) that answers the graphics [SWIs](../glossary.md#s) of RISC OS: the Draw module, DrawFile, OS_SpriteOp, ColourTrans, the Font Manager and SpriteExtend's JPEG calls. It runs inside the calling program. Its core is [BOX](../glossary.md#b)'s C translation of each RISC OS [module](../glossary.md#m), copied into the build unchanged or with checked cuts. ROSLIN adds the glue that registers the SWIs, a small stand-in for BOX's runtime, and the code that puts sprites, glyphs and pictures into the picture of the current redraw.

## 1. Purpose

RISC OS programs draw by calling SWIs. Edit, Draw, Paint, StrongED, PipeDream and the other programs that ROSLIN carries from RISC OS call the Draw module to fill paths, DrawFile to render Draw files, OS_SpriteOp to plot sprites, ColourTrans to choose colours, the Font Manager to measure and paint text and SpriteExtend to plot JPEGs. On RISC OS these are modules in a shared memory area. ROSLIN has no modules (see [the SWI layer](K05-swi-layer.md)). This component gives each such program the same SWIs, with the same registers and the same results, as code linked into the program itself.

It also gives ROSLIN's own 64-bit programs two typed calls that render a Draw file with the same code.

## 2. Scope and context

The component covers:

- the Draw module's SWIs and three small OS SWIs that Draw calls;
- the DrawFile SWIs, and the typed calls `drawfile_bbox()` and `drawfile_paint()`;
- OS_SpriteOp, including output switched to a sprite, and the plotting of Wimp pool sprites for Wimp_SpriteOp;
- the 36 ColourTrans SWIs, OS_SetColour and OS_ReadPalette;
- the Font Manager, Font_ListFonts and Font_DecodeMenu;
- Wimp_PlotIcon, Wimp_TextOp and Wimp_SetFontColours, which draw text in the desktop font;
- the JPEG SWIs;
- the runtime shim that the copied modules are compiled against, and the scripts that copy them.

It does not cover the SWI dispatcher, which [the SWI layer](K05-swi-layer.md) describes, or the VDU and the redraw canvas, which [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) describes. Font files and sprite decoding belong to [the look](K10-gfx-look.md). Printing belongs to [printing](K19-printing.md).

Terms used throughout:

- A **32-bit-clean program** is a RISC OS C program built for ROSLIN whose image, heap and stack all lie below 2 GB, so that a 32-bit register or block word can hold any of its addresses. `libriscos/lowmem.c` arranges this and sets the flag `swix_clean32`. See [the SWI layer](K05-swi-layer.md).
- A **staged module** is a source file from BOX or from RISC OS Open (ROOL) that a script under `tools/` copies into `out/gen/`, unchanged or with cuts that the script checks.
- The **shim** is the set of headers under `rlib/drawshim` that stand in for BOX's runtime headers when the staged modules are compiled for ROSLIN.
- The **canvas** is the true-colour picture of the redraw in progress, or of the sprite that output is switched to. It is described in [section 7](#7-data-structures).
- **Draw units** are 1/256 of an [OS unit](../glossary.md#o). A **millipoint** is 1/72000 inch. There are 400 millipoints to an OS unit.
- A **Draw file** is RISC OS's vector drawing format: a header followed by objects such as paths, text, sprites and JPEGs. A **diagram** is the bytes of a Draw file in memory.
- A **sprite area** is a block of memory that holds a header and a list of [sprites](../glossary.md#s). A sprite may have a **mask**, a second bitmap that says which pixels are transparent.
- A **GCOL** is a graphics colour number of RISC OS's 256-colour palette. A **Wimp colour** is one of the 16 colours of the desktop's palette, numbered 0 to 15.
- A **translation table** maps each pixel value of a sprite with 256 colours or fewer to a colour of the destination. A narrow table has one byte for each entry. A wide table has one word for each entry.
- The **eigen factors** of a [mode](../glossary.md#m) say how many OS units make a pixel: a coordinate in OS units is shifted right by the eigen factor to give pixels.
- A **vector** is a RISC OS hook that modules claim so that a call passes through them first. A **service call** is a broadcast that every module may examine and may claim.
- The **FP form** of a Draw SWI takes floating-point numbers where the plain form takes fixed-point integers.
- A SWI reports an error by setting the processor's **V flag** and putting in R0 the address of an error block: a word with the error number, followed by the message text.

```mermaid
flowchart LR
    Prog["RISC OS C program"]
    Typed["ROSLIN 64-bit program"]
    Disp["SWI dispatcher, swix.c"]
    Glue["K07 glue files"]
    Mods["Staged modules: Draw, DrawFile, ColourTrans, sprite, SpriteExtend, jpeg"]
    Shim["Runtime shim, rlib/drawshim"]
    Canvas["Redraw canvas, swix_vdu.cpp"]
    Look["gfx/rofont and gfx/sprite_skia"]
    Page["Printed page, swix_pdriver.cpp"]
    Wimp["Wimp client, wimp_paint_pixels"]
    Prog --> Disp
    Disp --> Glue
    Typed -- "drawfile_paint" --> Glue
    Glue --> Mods
    Mods --> Shim
    Mods -- "nested SWIs" --> Disp
    Glue --> Canvas
    Glue --> Look
    Glue --> Page
    Glue --> Wimp
```

## 3. Responsibilities

The component:

1. registers the Draw module's twelve SWIs, &40700 to &4070B, and OS_ChangedBox (&5A), OS_RemoveCursors (&36) and OS_RestoreCursors (&37), and turns each Draw SWI into a call of the module's path processor;
2. sends Draw fills and strokes to the printed page as vector paths while a page is being printed;
3. registers DrawFile_Render (&45540), DrawFile_BBox (&45541) and DrawFile_DeclareFonts (&45542) over ROOL's DrawFile module, which it starts on first use;
4. provides `drawfile_bbox()` and `drawfile_paint()` to 64-bit programs over a second build of the same DrawFile and Draw code;
5. registers OS_SpriteOp (&2E), plots sprites into the canvas, and switches output to a sprite or its mask and writes the result back into the sprite;
6. plots sprites from the Wimp's [pool](../glossary.md#p) for Wimp_SpriteOp through a hook;
7. registers the 36 ColourTrans SWIs, &40740 to &40763, and OS_SetColour (&61) and OS_ReadPalette (&2F);
8. provides the Font Manager over `gfx/rofont`: finding and losing fonts, reading definitions and metrics, measuring, painting, output to a buffer as Draw paths, and font colours;
9. provides Font_ListFonts in every program, and Font_DecodeMenu in programs that link the Font Manager;
10. provides Wimp_PlotIcon, Wimp_TextOp and Wimp_SetFontColours, and wraps Wimp_RedrawWindow and Wimp_GetRectangle to learn the work-area origin;
11. registers SpriteExtend's JPEG SWIs, &49980 to &49986, over BOX's `jpeg.c` and libjpeg-turbo;
12. supplies the staged modules with BOX's runtime services: errors, nested SWIs, the RMA, vectors, service calls and the destination of VDU output;
13. stages the BOX and ROOL sources and checks every cut it makes.

## 4. Requirements

- **K07-R01** Each Draw SWI shall be executed by the staged BOX Draw module's own `draw_process_path()` ([HLD-R14](../01-high-level-design.md#33-programs)).
- **K07-R02** A Draw fill or stroke made while a page is printed shall be sent to the page as a path when the module can produce the path, and shall otherwise be plotted as spans.
- **K07-R03** The DrawFile, Draw, ColourTrans, sprite and JPEG SWIs shall be answered inside the calling process, with no other process involved ([HLD-R08](../01-high-level-design.md#32-the-window-server)).
- **K07-R04** A DrawFile SWI called by a program that is not 32-bit clean shall fail with error &1E6 ([HLD-R15](../01-high-level-design.md#33-programs)).
- **K07-R05** `drawfile_paint()` shall leave unchanged every pixel of the window that the diagram does not cover.
- **K07-R06** `drawfile_paint()` and DrawFile_Render shall still draw the other objects of a diagram when one object fails, and shall return the error.
- **K07-R07** The typed DrawFile build shall stop compiling if the staged DrawFile or oslcr code casts between a pointer and an integer ([HLD-R27](../01-high-level-design.md#37-build-and-test)).
- **K07-R08** A sprite plot made when no redraw is in progress and output is not switched to a sprite shall succeed and draw nothing.
- **K07-R09** A sprite plot of a sprite whose size word is below 44 bytes or above 64 MB shall be refused with error &700 "Bad sprite".
- **K07-R10** Output switched to a sprite shall be written back only into pixels that changed, and only when every row of the sprite lies inside the sprite and inside the area's used size.
- **K07-R11** An OS_SpriteOp reason that ROSLIN does not implement shall fail with error &1E6 and a message that names the operation.
- **K07-R12** Every ColourTrans SWI shall be answered by BOX's ColourTrans module ([HLD-R14](../01-high-level-design.md#33-programs)).
- **K07-R13** A switch of output to or from a sprite shall send Service_SwitchingOutputToSprite (&72) to the staged modules that `swix_shim_module()` recorded.
- **K07-R14** Font_FindFont shall return the existing handle for a font, size and resolution that is already in use, and shall increase its use count.
- **K07-R15** Font_FindFont shall fail with error &202 "Too many fonts in use" when all 255 handles are in use.
- **K07-R16** Font_Paint shall draw text on a printed page as selectable text, and on the screen as anti-aliased glyphs.
- **K07-R17** Font_Paint with a length in R7 shall read no byte of the string beyond that length, including inside a control sequence.
- **K07-R18** Font_ListFonts shall list every font installed, in sorted order: the outline fonts on `Font$Path`, in `Choices/Fonts` and under `$ROSLIN_RES/Fonts`, and the TrueType and OpenType faces of the set and of the user. At most 4096 are listed.
- **K07-R19** The SWIs of a link set that a program does not link shall be absent from that program, except Font_ListFonts, which every program shall have.
- **K07-R20** The JPEG decoder's large allocations shall not exceed 1 GB in total in one process.
- **K07-R21** A JPEG plot shall visit only the output rows and columns that lie inside the clip rectangle.
- **K07-R22** A staging script shall stop with an error when a text it expects to cut or replace is not found the expected number of times.
- **K07-R23** No state of this component shall be shared with another process ([HLD-R02](../01-high-level-design.md#31-processes-and-sharing)).

## 5. Interfaces provided

### 5.1 The Draw module

The glue is `libriscos/swix_draw.c`. A constructor, `draw_register()`, registers the table `draw_swis` with the dispatcher when the program starts.

| SWI | Number | Registers in | Out |
|---|---|---|---|
| Draw_ProcessPath, Draw_ProcessPathFP | &40700, &40701 | R0 to R7 as on RISC OS | R0 |
| Draw_Fill, Draw_FillFP | &40702, &40703 | R0 to R4 | R0 |
| Draw_Stroke, Draw_StrokeFP | &40704, &40705 | R0 to R6 | R0 |
| Draw_StrokePath, Draw_StrokePathFP | &40706, &40707 | R0 to R6 | R0 |
| Draw_FlattenPath, Draw_FlattenPathFP | &40708, &40709 | R0 to R2 | R0 |
| Draw_TransformPath, Draw_TransformPathFP | &4070A, &4070B | R0 to R3 | R0 |
| OS_ChangedBox | &5A | R0 | R0 = the state before, R1 = the box |
| OS_RemoveCursors | &36 | none | none |
| OS_RestoreCursors | &37 | none | none |

The offset of a Draw SWI from &40700 is its reason. An odd reason is the FP form, whose numbers are floating-point. OS_ChangedBox keeps RISC OS's state and box: R0 = 0 disables it, 1 enables it, 2 resets the box to null (&7FFFFFFF, &7FFFFFFF, &80000000, &80000000) and any other value only reads; R0 is returned as the state before. R1 points at the 5-word block: the state, then the box's left, bottom, right and top pixels, inclusive, from the bottom left of where output goes. While the box is enabled, the pixels of a sprite that output was switched to that differ from the sprite at the switch are merged into it, when output is switched away and when the box is read while output is still switched. RISC OS's Paint redraws that box after each dab of its brush (`swix_spriteplot.cpp`). Plots on the screen are not recorded. OS_RemoveCursors and OS_RestoreCursors do nothing.

### 5.2 DrawFile

The glue is `libriscos/swix_drawfile.c`. Each SWI calls the module's own handler, `main_swi()`, with its offset from &45540.

| SWI | Number | Registers in |
|---|---|---|
| DrawFile_Render | &45540 | R0 flags, R1 the diagram, R2 its size, R3 a matrix or 0, R4 a clip box or 0, R5 the flatness |
| DrawFile_BBox | &45541 | R0 flags, R1 the diagram, R2 its size, R3 a matrix, R4 a box to fill |
| DrawFile_DeclareFonts | &45542 | R0 flags, R1 the diagram, R2 its size |

### 5.3 The typed DrawFile calls

`libriscos/riscos_drawfile.h` declares two calls for ROSLIN's own LP64 programs. Their code is the object `out/<target>/drawfile-typed.o`, a member of `out/<target>/lib.a` (the SDK's `libroslin.a`), from which a program that uses them takes it. A diagram is the bytes of a Draw file in memory.

| Call | Meaning |
|---|---|
| `int drawfile_bbox(const void *diagram, size_t size, int32_t box[4], char *err, size_t n)` | Writes the diagram's box x0, y0, x1, y1 in Draw units. |
| `int drawfile_paint(const void *diagram, size_t size, int32_t x, int32_t y, double scale, char *err, size_t n)` | Draws the diagram with its origin at (x, y) in the painter's OS units, at the given scale. It may be called only inside a paint function of the Wimp client (see [the Wimp client](K03-libriscos-wimp.md)). |

Both return 0 on success. On failure they return -1 and copy the error's text into `err`, up to `n` bytes. A scale that is not greater than 0 is taken as 1.

### 5.4 OS_SpriteOp

The glue is `libriscos/swix_sprite.c`. OS_SpriteOp (&2E) takes and returns all ten registers. The low byte of R0 is the reason. Adding 256 means R1 is a user sprite area and R2 a sprite name. Adding 512 means R2 is the address of a sprite.

- Reason 36 (SetPointerShape) goes to `swix_pointer_shape()` in `libriscos/swix_misc.c`, described in [the system SWIs](K08-swi-system.md).
- The area operations (reading, creating, renaming, deleting and the rest) are done by the kernel's own sprite code and by SpriteExtend, both staged from BOX.
- The plotting reasons are 28, 34, 48, 49, 50, 52, 55 and 56. They are drawn by `libriscos/swix_spriteplot.cpp`.
- Reasons 60 and 61 switch output to a sprite and to its mask.
- GetSprite makes a sprite from a rectangle of the sprite that output is switched to. From the screen, or from a mask, it fails with error &1E6, as below.
- GetSprite from the screen, ScreenSave, ScreenLoad, PaintCharScaled and tiling fail with error &1E6 "OS_SpriteOp: *operation* is not on ROSLIN".

### 5.5 ColourTrans and the colour SWIs

The glue is `libriscos/swix_colourtrans.c`. The 36 ColourTrans SWIs are &40740 + *n* for *n* from 0 to 35, in RISC OS's order, from ColourTrans_SelectTable to ColourTrans_GenerateTable. Every register in and out goes to the module's thunks.

| SWI | Number | Behaviour |
|---|---|---|
| OS_SetColour | &61 | R0 bits 0 to 3 are the action, bit 4 selects the background, bit 5 a pattern, bit 6 the text colour and bit 7 a read. A read or a write with bit 4 is of the background. R1 is the colour number, &00BBGGRR at 16 million colours. It is a number of the mode that OS_ReadModeVariable gives for where output is going: on the screen always &00BBGGRR, under `!GraphTask` too, where the colour then goes to the VDU stream as the nearest of 256 (`libriscos/swix_setcolour.h`); in a sprite, one of the sprite's. A read returns R0 with bit 7 cleared and R1 = the current graphics colour (&BBGGRR00) shifted right by 8. A call with bit 5 or bit 6 set is ignored and returns success. Otherwise the graphics colour is set through the VDU, with the action taken from bits 0 to 2. |
| OS_ReadPalette | &2F | R0 is a logical colour. R2 and R3 both return &BBGGRR10. Above 8 bits per pixel the result is a grey ramp, *i* × &01010100. Otherwise it is the kernel's default palette for the current depth. |

### 5.6 The Font Manager

The Font Manager is `libriscos/swix_fontmgr.cpp`. Its table registers these SWIs.

| SWI | Number | Notes |
|---|---|---|
| Font_CacheAddr | &40080 | R0 = 341 (version 3.41), R2 = 512 KB, R3 = 0 |
| Font_FindFont | &40081 | Makes the font current. The font's files are looked for in each Linux directory of `Font$Path` in turn, then under `$ROSLIN_RES/Fonts`, and then among the other fonts that Font_ListFonts lists |
| Font_LoseFont | &40082 | |
| Font_ReadDefn | &40083 | |
| Font_ReadInfo | &40084 | |
| Font_StringWidth | &40085 | |
| Font_Paint | &40086 | |
| Font_ConverttoOS, Font_Converttopoints | &40088, &40089 | Divide or multiply by 400 |
| Font_SetFont | &4008A | |
| Font_CurrentFont, Font_FutureFont | &4008B, &4008C | The current font; the font after the last scan |
| Font_FindCaret, Font_FindCaretJ | &4008D, &40096 | One handler |
| Font_CharBBox | &4008E | |
| Font_ReadScaleFactor | &4008F | 400, 400 |
| Font_SetScaleFactor | &40090 | Does nothing |
| Font_SetFontColours, Font_SetPalette | &40092, &40093 | Set the logical colours and the offset. Font_SetPalette also takes the RGB colours from R4 and R5. |
| Font_ReadThresholds, Font_SetThresholds | &40094, &40095 | Do nothing |
| Font_StringBBox | &40097 | |
| Font_SetFontMax | &4009B | Does nothing |
| Font_ReadFontMax | &4009C | R0 = 512 KB, R1 to R5 = 0 |
| Font_SwitchOutputToBuffer | &4009E | |
| Font_ReadFontMetrics | &4009F | |
| Font_DecodeMenu | &400A0 | |
| Font_ScanString | &400A1 | |
| Font_SetColourTable | &400A2 | R0, when it is not 0, makes a font current. R2 and R3 are the background and foreground as &BBGGRR00, and R4 is the offset. |
| Font_CurrentRGB, Font_FutureRGB | &400A3, &400A4 | R0 is the font, R1 and R2 the background and foreground, and R3 the offset: the current ones, or those after the last scan. |

Font_ListFonts (&40091) is in `libriscos/swix_font.c`, which is part of the base libriscos, so every program has it. The low 16 bits of R2 are a counter. The counter is 0 for the first call, and the call sets it to -1 when there are no more names. The other bits of R2 are flags.

| R2 bit | Meaning |
|---|---|
| 16 | Put the identifier in the buffer at R1, whose size is in R3 |
| 17 | Put the name in the buffer at R4, whose size is in R5 |
| 18 | End each string with CR instead of 0 |
| 19 | Build a Wimp menu of families and styles instead of returning names |
| 20 | Put "System font" first in the menu |
| 22 | List encodings instead of fonts |

With neither bit 16 nor bit 17 set, the call uses the old form, which writes the identifier into 40 bytes at R1.

Font_Caret is not in this component. It is in `libriscos/swix_classic.c`, described in [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md).

### 5.7 The Wimp SWIs that draw text

`libriscos/swix_fontmgr.cpp` also registers these Wimp SWIs, but for Wimp_SetColour, which reaches it through a hook. A library's registration is searched before the base table, so in a program that links this file these entries replace the base ones (see [the SWI layer](K05-swi-layer.md)).

| SWI | Number | Behaviour |
|---|---|---|
| Wimp_RedrawWindow | &400C8 | Calls `wb_redraw_window()`, then records the work-area origin. |
| Wimp_GetRectangle | &400CA | Calls `wb_get_rectangle()`, then records the work-area origin. |
| Wimp_PlotIcon | &400E2 | Draws an icon block into the redraw. |
| Wimp_SetFontColours | &400F3 | R1 and R2 are the background and foreground Wimp colours. They become the Font Manager's colours, with offset 14. |
| Wimp_TextOp | &400F9 | The low byte of R0 is the reason. Reason 0 sets the foreground (R1) and background (R2) as &BBGGRR00. Reason 1 returns in R0 the width in OS units of the string at R1, counting R2 characters, or all of them when R2 is 0 or less. Reason 2 paints the string at R1 with the left end of its baseline at R4, R5. R0 bit 29 takes R4 and R5 from the work area's origin, and bit 31 right-justifies the text to R4. Bit 30 lowers it by half of what the desktop font's top has over 28 OS units, and bit 28 by half of that top. |
| Wimp_SetColour | &400E6 | Its colour is also Wimp_TextOp's foreground, or with bit 7 of R0 its background. |

The work-area origin is `work_x = b[1] - b[5]` and `work_y = b[4] - b[6]`, where `b` is the block's words.

### 5.8 JPEG

`libriscos/swix_jpeg.c` registers the JPEG SWIs. Each is a thunk to BOX's `jpeg.c`.

| SWI | Number | Registers in |
|---|---|---|
| JPEG_Info | &49980 | R0 flags, R1 the JPEG, R2 its length |
| JPEG_FileInfo | &49981 | R0 flags, R1 a file's name |
| JPEG_PlotScaled | &49982 | R0 the JPEG, R1 and R2 the position, R3 a scale block or 0, R4 its length, R5 flags |
| JPEG_PlotFileScaled | &49983 | R0 a file's name, R1 to R4 as for JPEG_PlotScaled |
| JPEG_PlotTransformed | &49984 | R0 the JPEG, R1 flags, R2 a matrix or four corners, R3 its length |
| JPEG_PlotFileTransformed | &49985 | R0 a file's name, R1 flags, R2 a matrix or four corners |
| JPEG_PDriverIntercept | &49986 | R0 flags |

The memory that the JPEG code claims from the [RMA](../glossary.md#r) on RISC OS comes from the program's heap, through `sx_jpeg_claim()` and `sx_jpeg_free()`.

### 5.9 Internal hooks

Other parts of libriscos call these functions.

| Function | Where | Use |
|---|---|---|
| `swix_pool_sprite_plot()` | `libriscos/swix_spriteplot.cpp` | Plots a Wimp pool sprite for Wimp_SpriteOp 28, 34, 52 and 48 to 50. Returns 0 on success, 1 if there is no such sprite and 2 if there is no redraw. `libriscos/swix_wimp.c` calls it through `swix_pool_sprite_plot_hook`. |
| `swix_font_icon` | Pointer in `libriscos/swix_wimp.c`, set to `font_icon()` in `libriscos/swix_fontmgr.cpp` | Maps a program's font handle to wimpd's handle with `wimp_font_find()`, for font icons. It gives 0 when there is no such font. |
| `swix_font_work_origin` | Pointer in `libriscos/swix_pdriver.cpp`, set to `work_origin()` in `libriscos/swix_fontmgr.cpp` | Sets the origin that Wimp_PlotIcon uses and returns the old one. `libriscos/swix_pdriver.cpp` sets it to 0, 0 while it draws a printed rectangle. |
| `swix_sprite_palette()` | `libriscos/swix_colourtrans.c` | Reads up to *n* palette words, &BBGGRR00, of a sprite through ColourTrans_ReadPalette with R4 = 1. |
| `swix_default_colour()` | `libriscos/swix_colourtrans.c` | Gives the kernel's default palette colour for a depth. |
| `swix_gcol_colour()` | `libriscos/swix_colourtrans.c` | Gives the colour of a GCOL of the 256-colour palette. |
| `swix_shim_module()` | `libriscos/swix_rosshim.c` | Starts a staged module and records it for service calls. |
| `swix_shim_output()` | `libriscos/swix_rosshim.c` | Records where VDU output goes and sends service &72. |

### 5.10 Link sets

A program has these SWIs only if it links the object sets that hold them. The [Makefile](K20-build-test.md) builds five sets for each target.

| Set | Holds |
|---|---|
| `out/<target>/drawmod/` | The staged Draw module and `swix_draw.c` |
| `out/<target>/rosc/` | ColourTrans, the kernel's sprite code, SpriteExtend, the Font Manager, the sprite plotter, the shim, and the other glue files listed in [section 11](#11-configuration) |
| `jpeg_objs` | `sx_jpeg.o`, `swix_jpeg.o` and libjpeg-turbo's `libjpeg.a` |
| `out/<target>/drawfile.o` | DrawFile's nine units and `muldiv.c`, fifteen oslcr units and `swix_drawfile.c`, as one object whose defined symbols are all made local |
| `out/<target>/drawfile-typed.o` | The LP64 build of DrawFile and Draw, exporting only `drawfile_bbox` and `drawfile_paint` |

!Edit, !Draw and !Paint link `drawmod`, `rosc` and `jpeg_objs`. !StrongHlp, !StrongED, !PipeDream and runarm32 link those three and `drawfile.o` as well. `!Clipboard` links `drawfile-typed.o`, for its pictures of Draw files, and so does the test program `tests/stage4test.cpp`.

## 6. Interfaces required

| From | What |
|---|---|
| [The SWI layer](K05-swi-layer.md) | `swix_register()` (up to 32 lists, searched before the base table), `swix_regs32()` (ten 32-bit registers), `swix_regs()` (typed, for the 64-bit build), `swix_clean32`, `swix_carry_now`, `swix_fail()`, `swix_part()`, `swix_add_service()`, OS_ServiceCall and `_kernel_swi()`. Also `libriscos/lowmem.c`, which places the heap at 0x20000000. |
| [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | `swix_vdu_canvas()`, `swix_vdu_hline()`, `swix_vdu_var()` (variables 128 to 131 for the graphics window, 136 and 137 for the origin), the GCOL and move calls, `swix_vdu_target_begin()`, `swix_vdu_target_end()` and `swix_vdu_target_format()` for output to a sprite, `swix_vdu_redirected()`, and `swix_vdu_begin_hook()` and `swix_vdu_end_hook()`. From `libriscos/swix_wimp.c`: `wb_redraw_window()`, `wb_get_rectangle()`, `swix_window_area()` and `swix_pointer_shape()`. |
| [The system SWIs](K08-swi-system.md) | `libriscos/swix_modes.c` (OS_ReadModeVariable, `vdu_mode_vars()`, `swix_modes_output()`), FileSwitch for the JPEG file SWIs, and MessageTrans for DrawFile's messages. |
| [The look](K10-gfx-look.md) | `gfx/rofont` (`rofont::load()` and `rofont::Font`), which reads RISC OS Outlines and IntMetrics files as Skia typefaces. `gfx/sprite_skia` (`rosprite::read_bytes()`, `rosprite::wimp_palette`). The fonts under `$ROSLIN_RES/Fonts`. |
| [Printing](K19-printing.md) | `swix_pdriver_vectors()`, `swix_pdriver_path()`, `swix_pdriver_text_canvas()` and PDriver_DeclareFont. |
| [The Wimp client](K03-libriscos-wimp.md) | `wimp_paint_pixels()`, `wimp_sprite_pixels()` and `wimp_font_find()`. |
| [Build and test](K20-build-test.md) | The Makefile rules, `tools/elf-localize.py`, `zig cc` and `zig c++` for each target, and `tests/suites.tab`. |
| BOX | `modules/draw`, `modules/colourtrans`, `runtime/vdu/sprite.c`, `modules/spriteextend` (`spriteextend.c` and `jpeg.c`), oslcr (BOX's OSLib-compatible library), `ports/drawfile` (a patch and `muldiv.c`), `modules/squash/fast.c` and DrawFile's `Messages` file. |
| RISC OS sources | `Sources/Video/Render/DrawFile`: the units bbox, callback, declare, main, render, riscos, textarea, trfm and verify. |
| Skia | SkCanvas, SkBitmap, SkImage, SkFont, SkPath, SkTextBlob and SkMatrix. |
| libjpeg-turbo | `libjpeg.a` and its headers, from BOX's `imagelibs-musl` caches. |
| Linux | `mincore()` and `sysconf(_SC_PAGESIZE)` for OS_ValidateAddress, `opendir()` and `stat()` for Font_ListFonts, and the environment variables in [section 11](#11-configuration). |

## 7. Data structures

### 7.1 The SWI entry

`struct swix_entry` (`libriscos/swix_internal.h`) is `{number, name, in, out, fn}`. `in` and `out` are 10-character signatures, one character to a register: `i` an integer, `p` a pointer and `-` unused.

### 7.2 The canvas

`struct swix_canvas` (`libriscos/swix_internal.h`) describes the picture that drawing goes into.

| Field | Meaning |
|---|---|
| `px` | Pixels, 0xFFRRGGBB, top row first |
| `w`, `h` | Size in pixels |
| `cx0`, `cy0`, `cx1`, `cy1` | The clip rectangle |
| `ox`, `oy` | The graphics origin in OS units |
| `xeig`, `yeig` | The eigen factors: an OS unit is shifted right by these to give pixels |
| `gx`, `gy` | The graphics cursor in OS units |

The OS point (x, y) is the pixel ((x + ox) >> xeig, h − 1 − ((y + oy) >> yeig)).

### 7.3 The shim's types

`rlib/drawshim/rosgd/shim.h` defines the types that the staged modules use.

| Type | Fields |
|---|---|
| `struct ros_cpu` | `r[16]` and the flags `n`, `z`, `c`, `v` |
| `os_error` | `errnum` and `errmess[252]` |
| `struct ros_module` | Title, help, init, final, service, bad_swi, start, the SWI chunk, count, thunks, names and prefix, commands and `private_word` |

In this shim a 32-bit address and a pointer are the same thing: `ros_ptr()` and the `ros_ld*()` and `ros_st*()` loads and stores are plain casts. The other headers under `rlib/drawshim/rosgd/` each include `shim.h`.

`rlib/drawshim/vduws.h` defines `struct vdu_state`, the VDU workspace that the kernel's sprite code reads. It holds the mode variables, the graphics window (`gwl`, `gwb`, `gwr`, `gwt`), the system sprite area (always 0, meaning none) and the destination of output (`dest_select`, `dest_area`, `dest_sprite`). `libriscos/swix_sprite.c` fills it before each OS_SpriteOp.

### 7.4 Handles in the 64-bit build

In the LP64 build, `rlib/drawshim64/rosgd/shim.h` makes a 32-bit address a handle. Its top 4 bits name one of 16 regions and its low 28 bits are an offset of up to 256 MB. Region 0 is NULL. `ros_handle()` gives a pointer a handle: a pointer that no earlier region covers starts a new region that spans 1 << 28 bytes. `ros_handles_reset()` empties the table before each Draw call.

### 7.5 Font state

`libriscos/swix_fontmgr.cpp` keeps these structures.

| Structure | Fields |
|---|---|
| Handle | The name, the loaded font, `xsize` and `ysize` in 1/16 point, `xres` and `yres` (default 90), and a use count. There are 256 slots, of which 1 to 255 are used. |
| Loaded | The `rofont::Font`, a success flag, and the boxes of the 256 characters in 1/1000 em. Every font file is loaded once into a `std::map` by name. Failures are kept too. |
| Walk | The state of a pass over a string: the font, the position in millipoints, the colours, the underline position and thickness, the space and letter extras, and kerning. |
| Measure | The result of a measuring pass: the end, the position, the split count, the box and whether anything was printed. |

The default colours are foreground &00000000 and background &FFFFFF00, with logical colours 7 and 0 and offset 14. A logical colour is taken as the Wimp colour `rosprite::wimp_palette[c & 15]`.

### 7.6 Sprite plotting state

`libriscos/swix_spriteplot.cpp` decodes a sprite into a `Pic`: width, height, eigen factors, a masked flag and pixels 0xAARRGGBB, unpremultiplied, top row first. A `Geo` holds a sprite's layout: bits per pixel, left bit, row length, image and mask offsets, and the mask's depth, row and left bit.

The sprite header's words are at these byte offsets: next 0, width in words minus 1 at 16, height at 20, left bit at 24, right bit at 28, image at 32, mask at 36 and mode at 40. For a new-format mode word (mode >> 27 not zero) the mask is 1 bit per pixel, or 8 if mode bit 31 is set. Its row is ceil(*w* × *bpp* / 32) × 4 bytes and its left bit is 0. An old-format mode's mask has the image's own layout.

The output state is `out_area`, `out_sprite`, `out_select`, `out_save` (starting at 1), `out_drawing`, the size, the palette `out_pal` (&BBGGRR00 words) and the copy of the pixels before drawing, `out_before`.

### 7.7 Font_ListFonts tables

`libriscos/swix_font.c` keeps `names[4096][64]`, sorted, and a flag saying whether they are fonts or encodings. For a menu it groups names into families. Each menu item is six words: flags (bit 7 last, bit 0 ticked), the submenu or -1, the icon flags &07000121, the text's address, -1 and the text's length plus 1.

### 7.8 Draw path buffers

A Draw path is a sequence of elements in Draw units: 0 end, 2 move, 3 move, 4 and 5 close, 6 curve, 7 gap and 8 line. A buffer ends with the marker {0, bytes free}. An object that Font_Paint writes to a buffer has the header {2, size, x0, y0, x1, y1, fill colour &BBGGRR00, outline -1, width 0, style 0}, then the path, then 0.

## 8. Behaviour

### 8.1 A Draw SWI

1. The program calls a Draw SWI, for example Draw_Fill. The dispatcher finds the entry that `draw_register()` registered.
2. `process()` copies R0 to R7 into eight 32-bit words.
3. For a reason of 2 or more, `draw_reason_regs()` rewrites the words into Draw_ProcessPath's registers, as BOX's module does.
4. `to_page()` is tried, as [section 8.2](#82-printing-a-draw-path) describes. If it sends the path to the page, the SWI returns.
5. Otherwise `draw_process_path()` runs. Each span of a fill calls `ros_vdu_hline()`, which calls `swix_vdu_hline()` in the graphics foreground colour.
6. SWIs that the module calls itself go through `ros_swi()`, which calls `swix_regs32()`. In the 32-bit build it answers OS_ReadVduVariables from `swix_vdu_var()` when the list has at most 64 variables, all of them known there, so that the spans are plotted in the picture's own terms. The V flag is set from the error and the C flag from `swix_carry_now`.
7. R0 is set and the SWI returns. An error is returned as the module's `os_error`.

```mermaid
sequenceDiagram
    participant P as Program
    participant D as swix.c
    participant G as swix_draw.c
    participant M as Draw module
    participant V as swix_vdu.cpp
    P->>D: Draw_Fill
    D->>G: d_fill
    G->>M: draw_reason_regs
    G->>G: to_page
    G->>M: draw_process_path
    M->>G: ros_vdu_hline for each span
    G->>V: swix_vdu_hline
    M-->>G: R0 or error
    G-->>P: R0 or error
```

### 8.2 Printing a Draw path

`to_page()` sends a fill or stroke to the PDF page while a page is printed. It acts only when R7 is SPEC_FILL (1) or SPEC_FILLBYSUBPATHS (2), the R1 flags 0x06000000 are clear, and `swix_pdriver_vectors()` reports that printing is in progress.

1. The fill rule is even-odd if (R1 & 3) is 2, and non-zero otherwise.
2. For a thickened stroke (flag 0x20000000) of zero thickness, the thicken and re-flatten flags are cleared and the page is asked for its thinnest line.
3. For an undashed fill, the flatten (0x10000000) and re-flatten (0x40000000) flags are cleared, so that curves are kept.
4. In the integer form, a flatness of 0 or more than 16 is set to 16, which is 1/16 OS unit.
5. The module is run with R7 = SPEC_COUNT (3) to learn the output size. A size below 8 bytes or above 64 MB gives up.
6. A buffer of that size plus 16 bytes is allocated, and its first two words are set to the end marker {0, size − 8}. A buffer at or above 2 GB is freed and the attempt gives up.
7. The module is run again into the buffer, and `swix_pdriver_path()` puts the path on the page. If either call fails, the attempt gives up.

When any step gives up, the path is plotted as spans instead.

### 8.3 DrawFile_Render

1. `started()` fails with error &1E6 if `swix_clean32` is 0. Otherwise it calls `main_initialise()`. It records success only, so a failed start is tried again at the next call.
2. R0 to R9 are copied into a `_kernel_swi_regs` block and `main_swi()` is called. The registers are copied back on success.
3. The module walks the diagram's objects. It draws them by calling SWIs through oslcr and `_kernel_swi()`: Draw_Fill, Draw_Stroke, the ColourTrans SWIs, Font_Paint, OS_SpriteOp and JPEG_PlotTransformed.
4. An object of type &100 or above is offered to the service handlers by OS_ServiceCall (Service_DrawObjectRender). The libraries that ROSLIN links do not claim it, so such an object is not drawn.
5. An object that fails gives its error, but the module goes on to draw the rest.

The module's messages are read from `Resources:$.Resources.DrawFile.Messages`, which is `$ROSLIN_RES/Resources/DrawFile`.

### 8.4 drawfile_paint

1. `started()` initialises the LP64 build once.
2. The matrix is {scale × 65536, 0, 0, scale × 65536, x × 256, y × 256}.
3. `main_swi(1)` (BBox) with the matrix gives the transformed box. An empty box returns 0 with nothing drawn.
4. The box is rounded out to whole pixels of 2 OS units, plus one pixel all round: x0 = ((box0 >> 8) − 2) & ~1, y0 = ((box1 >> 8) − 2) & ~1, x1 = (((box2 + 255) >> 8) + 3) & ~1 and y1 = (((box3 + 255) >> 8) + 3) & ~1.
5. `swix_vdu_begin_hook()` gives the VDU a scratch screen of that size, cleared to the key colour &02FE0300. If it fails, the call returns "the diagram is too big to draw".
6. `main_swi(0)` (Render) draws the diagram. The module's SWIs go to the file's own `_kernel_swi()`, as the list after these steps describes.
7. `swix_vdu_end_hook()` returns the picture. Every pixel equal to the key colour is made transparent, and `wimp_paint_pixels()` composites the rest into the window.
8. The call returns 0, or -1 with Render's error text.

In this build the module's SWIs are routed as follows:

- Draw_Fill and Draw_Stroke become Draw_ProcessPath. The handle table is reset, and R0, R2 and, for a stroke, R5 and R6 are given handles.
- OS_ServiceCall and PDriver_DeclareFont are ignored.
- The Draw module's own SWIs go to the file's own `ros_swi()`. It answers OS_ChangedBox, OS_ReadVduVariables, OS_RemoveCursors and OS_RestoreCursors. Any other SWI from the Draw module fails with error &1E6 "SWI &*X* is not on ROSLIN".
- Every other SWI goes to `swix_regs()` with whole pointers.

```mermaid
sequenceDiagram
    participant A as 64-bit program
    participant T as drawfile_typed.c
    participant F as DrawFile module
    participant V as VDU hooks
    participant W as Wimp client
    A->>T: drawfile_paint
    T->>F: main_swi BBox
    F-->>T: box
    T->>V: begin hook, cleared to key colour
    T->>F: main_swi Render
    F->>T: _kernel_swi for each drawing SWI
    T->>V: end hook
    V-->>T: ARGB picture
    T->>W: wimp_paint_pixels with key made transparent
    T-->>A: 0 or -1
```

### 8.5 OS_SpriteOp

1. Reason 36 goes to `swix_pointer_shape()`.
2. `vdu_mode_vars()` fills the mode variables of the current output. The graphics window comes from VDU variables 128 to 131, or 0, 0, XWIND, YWIND if they cannot be read.
3. R0 to R9 are copied into a `ros_cpu` and `ros_thunk_OS_SpriteOp()` runs the kernel's code.
4. The kernel's code passes the call through SpriteV, which SpriteExtend claims for its own reasons. SpriteExtend is started at program load by `swix_shim_module()`.
5. A plot reaches `spr_put()`, `spr_plot_mask()`, `sx_scaled()` or `sx_transformed()`, each of which calls `swix_sprite_plot()`. Reasons 60 and 61 reach `spr_switch_output()`, which calls `swix_sprite_output()`.
6. When the V flag is set, R0 is the error's address.

### 8.6 Plotting a sprite

1. If there is no canvas, the plot succeeds and draws nothing.
2. The plot action is R5 for reasons 28, 34, 49, 50, 52, 55 and 56, and R3 for reason 48. A translation table is taken from R7 for reasons 52 and 56 only. Action bit 5 means the table is wide.
3. `decode()` checks that the sprite's size word is from 44 bytes to 64 MB. It puts a 12-byte area header in front and reads the sprite with `rosprite::read_bytes()`. For a sprite of 8 bits per pixel or less, without a palette, with a table that is neither 0 nor -1, each pixel is looked up in the table. A sprite of 16 million colours with no mask and no alpha is read straight from its image for reasons 28, 34 and 52, and only where it falls inside the clip. A wide entry is a &BBGGRR word. A narrow entry is a GCOL, converted by `swix_gcol_colour()`. A failure gives error &700 "Bad sprite".
4. Unless the plot is a mask plot or action bit 3 is set, every pixel is made opaque. A mask plot (48, 49, 50 and 55) paints the mask's shape, or a solid rectangle if there is no mask, in the graphics background colour.
5. Reasons 28 and 48 plot at the graphics cursor. Reasons 34 and 49 plot at R3, R4. Reasons 50 and 52 plot at R3, R4, scaled by the block at R6, {xmul, ymul, xdiv, ydiv}. An R6 of 0 means 1:1, and a factor of 0 in the block means that nothing is drawn. These plots take the nearest source pixel, draw at least one pixel in each direction, and blend each pixel by its alpha.
6. Reasons 55 and 56 are transformed plots. R3 bit 1 selects a source rectangle in R4. R3 bit 0 means R6 holds four destination corners in 1/256 OS unit. Otherwise R6 is a Draw matrix. A source rectangle of zero area gives error &714 "SpriteExtend: Source rectangle area zero". The plot is drawn with Skia, mapping three corners, with nearest-pixel sampling, clipped to the graphics window.

### 8.7 Output switched to a sprite

```mermaid
stateDiagram-v2
    [*] --> Screen
    Screen --> Sprite : SpriteOp 60
    Screen --> Mask : SpriteOp 61
    Sprite --> Mask : SpriteOp 61, sprite written back
    Mask --> Sprite : SpriteOp 60, mask written back
    Sprite --> Screen : switch to the screen, written back
    Mask --> Screen : switch to the screen, written back
```

1. The old state is noted: the select value (&23C when output is on the screen, otherwise the current select value), the area and the sprite. The sprite that output is leaving is written back.
2. `out_select` becomes &200 plus the reason (&23C or &23D), and the sprite and its area are recorded. A sprite of 0 means the screen, and the area is then recorded as 0. They are copied into the VDU state. `swix_modes_output()` is given the sprite's mode, or 0 for the screen.
3. `swix_shim_output()` increases the output context id that `ros_vdu_context_id()` returns, so that ColourTrans can tell that output has changed. It then sends service &72, with R2 the select value, R3 the area and R4 the sprite, or all three 0 for the screen, to each recorded staged module until one claims it. A GetSprite that moves the sprite output goes to sends the service too.
4. The SWI returns R0 = the old select value, R1 = the old area, R2 = the old sprite and R3 = the previous save area. The save area's contents are not used.
5. For a sprite, the sprite is decoded and `writable()` checks it: its rows and pixels lie inside the sprite, the sprite lies inside the area's used size if it is in the area at all (one named by its address may be elsewhere), it is not a type-8 (24 bits packed) sprite, and a mask exists when reason 61 asks for one. A sprite that fails the check is not drawn into.
6. The palette is built: {0, &FFFFFF00} for a mask of one bit a pixel, a grey for each value for a mask of 2 to 8 bits a pixel, or the sprite's palette, read by `swix_sprite_palette()`, for 8 bits per pixel or less. The pixels are decoded again with that palette so that unchanged pixels compare equal, and a copy is kept in `out_before`.
7. `swix_vdu_target_begin()` makes the picture the drawing target, and `swix_vdu_target_format()` gives the VDU the sprite's colour count and flags.

While output is switched to a sprite's image whose rows have no left-hand wastage, OS_ReadVduVariables 148, 149, 6 and 7 give the image's address, row length and rows. While runarm32 runs an ARM program, the pixels changed so far are stored in the sprite after each SWI, and what the program has written there is taken into the picture before the next drawing.

At write-back, only pixels that differ from `out_before` are stored. Each is converted into the sprite's format:

| Target | Conversion |
|---|---|
| Mask, 1 bit per pixel | Any non-zero value is solid (all ones). |
| Mask, 2 to 8 bits per pixel | Black is 0, a grey between is its own value, and white or any colour is solid. |
| Palette, 8 bits per pixel or less | The nearest entry by 2·dr² + 4·dg² + db². The last answer is cached. |
| 16 bits per pixel | 4:4:4 when NColour is 4095, 5:6:5 when it is 65535 with the full-palette flag, otherwise 1:5:5:5. The RGB flag swaps the channels. |
| 32 bits per pixel | BGR, or RGB with the RGB flag. The alpha byte is set when the alpha flag is set. |

### 8.8 Plotting a Wimp pool sprite

`swix_pool_sprite_plot()` takes a name, a reason, a position, a scale block and an action. It gets the sprite's pixels from `wimp_sprite_pixels()` and draws them into the canvas in the same way as [section 8.6](#86-plotting-a-sprite).

### 8.9 Finding and losing fonts

1. `font_id()` reads `\F<name>\E...` or a bare name, up to a space or backslash.
2. `font_named()` loads the font once and keeps it. It tries `rofont::load()` with each Linux directory of `Font$Path`, then with `$ROSLIN_RES/Fonts`, and last `rofont::load_installed()` with the font of that name in the list of installed fonts.
3. If a handle with the same font, sizes and resolutions exists, its use count is increased and it is returned. A resolution of 0 or less is taken as 90, and a height of 0 or less as the width. Otherwise the first slot from 1 to 255 that was never used is taken, or failing that the first with no uses. R0 returns the handle, and R4 and R5 the resolutions used.
4. Font_FindFont makes the font current.
5. Font_LoseFont decreases the use count. A handle whose count is 0 stays defined, so drawing with it and finding the same font again still work, until a new font takes its slot.

An unknown font gives error &207 "Font '*name*' not found". An unknown handle gives &20D "Undefined font handle".

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> InUse : FindFont, count 1
    InUse --> InUse : FindFont of the same font, count up
    InUse --> InUse : LoseFont, count still above 0
    InUse --> Free : LoseFont, count 0
```

### 8.10 Font_Paint

The flags in R2 are read first.

| Bit | Meaning |
|---|---|
| 1 | Fill the rub-out box |
| 4 | Coordinates in OS units, multiplied by 400 to give millipoints |
| 5 | Coordinate block at R5: the space and letter extras in words 0 to 3 and the rub-out box in words 4 to 7 |
| 6 | Matrix at R6 |
| 7 | Length in R7 |
| 8 | Font handle in R0 |
| 9 | Kerning |

1. The destination is chosen. It is the buffer when Font_SwitchOutputToBuffer is active. Otherwise it is the printed page's canvas, from `swix_pdriver_text_canvas()`, when a page is being printed and output is not redirected. Otherwise it is a Skia canvas over the redraw's canvas, clipped to the graphics window, mapping millipoints with y upwards to pixels.
2. The matrix is applied, with its translation in the units of R3 and R4, and the rub-out box is painted in the background colour. Without a coordinate block that box is the one between the graphics cursor's last two points.
3. `walk()` goes through the string. A printable character advances by its IntMetrics width × xsize / 16 millipoints, plus any kern pair and the letter and space extras.
4. Glyphs are gathered into runs of one font and one colour. On the screen they are drawn anti-aliased, with subpixel positions and no hinting. On a printed page each run is an SkTextBlob with Latin-1 converted to UTF-8, so that the PDF's text can be selected. In a buffer each run becomes one Draw path object: the outlines are converted to Draw units (× 0.64, y flipped) and quadratic curves are raised to cubics. The R6 matrix is not applied to buffer output.
5. Underlines are drawn on the screen and on a printed page, under every character including spaces, in the foreground colour. They are not written to a buffer.
6. When the text went to the screen or to a page, the graphics cursor is moved to the end point, in OS units. When there is no buffer and no canvas, nothing is drawn and the cursor stays where it was.

The control codes in a string are these.

| Code | Meaning |
|---|---|
| 9, 11 | Move x or y by a 24-bit amount |
| 17 | A Wimp colour; bit 7 selects the background |
| 18 | Background and foreground |
| 19 | RGB background and foreground |
| 21 | A comment |
| 25 | Underline position and thickness, in 1/256 em |
| 26 | Change font |
| 27, 28 | A matrix, skipped: word-aligned, 16 or 24 bytes |

The walk stops at a byte 0, 10 or 13, or at the length.

### 8.11 Measuring strings

Font_ScanString reads flag bits 8 (font in R0), 9 (kerning), 5 (block), 7 (length in R7), 17 (caret mode), 18 (box into block words 5 to 8) and 20 (split count into R7). Font_StringWidth takes R5 as a length only when it lies from 0 to 0xFFFFFF, and a split character only from 0 to 255. When a limit stops the scan, `measure()` goes back to the last split character. Font_FindCaret puts the caret before the first character whose middle lies beyond x. It ignores y.

Font_SwitchOutputToBuffer takes R1 = 8 to count only, 0 to return to the screen, and -1 to leave the state alone. Any other R1 is the address of the buffer, and R0 gives the new flags. It returns the old flags in R0, and the old buffer or the size counted in R1. A write that would leave less than 8 bytes free after the end marker is dropped without an error.

```mermaid
stateDiagram-v2
    [*] --> Screen
    Screen --> Count : R1 = 8
    Screen --> Buffer : R1 = buffer
    Count --> Screen : R1 = 0
    Buffer --> Screen : R1 = 0
    Count --> Buffer : R1 = buffer
    Buffer --> Count : R1 = 8
```

### 8.12 Font_ListFonts menus and Font_DecodeMenu

1. The fonts are read again whenever a list starts (a counter of 0, or a menu), so a font installed since is in it. The encodings are read once. The fonts are those of `rofont::installed_fonts()` (`docs/FONT-LISTS.md`). An outline font is a directory that holds a file whose name starts with `IntMetric`, and its name is its path below the fonts' directory with `.` between levels. `Encodings`, `TrueType` and names starting with a dot are skipped there. A TrueType or OpenType face has its RISC OS name, such as `DejaVu.Sans.Mono.Bold`. An encoding is a file in `Fonts/Encodings`, named up to its first comma. At most 4096 names of up to 63 characters are kept, sorted.
2. With bit 19, names are grouped into families by the part before the first dot.
3. The sizes are computed. The menu block is 28 + 24 × items bytes, plus 28 + 24 × *n* for each family with a submenu. The data size is the text's length. If R1 or R4 is 0, the sizes are returned in R3 and R5. A buffer that is too small gives error &1E4 "Buffer overflow".
4. The menu header is written, with the title "Font" or "Encoding", colours 7, 2, 7, 0, width 200 and height 44. The items follow, then the submenus. A style is the part of the name after the family, or "(Regular)".
5. R6 names the font to tick. A value of 1 means the System font. Otherwise it is a name ended by CR, LF or a backslash.
6. With no fonts, one empty item is written.

Font_DecodeMenu reads the selected family from the root menu and the style from its submenu, or the first style if none is selected. A style of "(Regular)" adds nothing to the family's name. It returns `\F` followed by Family.Style, or `\E` and the name when R0 bit 0 is set. A selection of the System font, or no selection, gives an empty answer. R2 returns the selections left over and R4 the length plus 1, or 0 for an empty answer. With R3 = 0 nothing is written, and only the length is returned.

### 8.13 JPEG plots

1. On the first call, if SpriteExtend's private word is 0, it is set, and `sx_jpeg_start()` runs.
2. The thunk runs BOX's `jpeg.c`, which turns every plot into a scaled plot and calls `sx_scaled_jpeg()`.
3. With no canvas, nothing is drawn. A zero scale or a zero size returns at once. The output size is *w* × xmag / xdiv by *h* × ymag / ydiv, at most 0x7FFFFFFF.
4. The decoder is asked for a 32 bits per pixel &00BBGGRR picture. Any other format gives error &721 "JPEG format is not supported for this plot on ROSLIN".
5. Only the rows and columns inside the clip are visited. Each takes the nearest source pixel and is written opaque into the canvas, with blue and red swapped.

libjpeg's memory comes from `malloc()`. Large blocks are counted in an atomic total and refused once the total would pass 1 GB. A request for a backing store prints an error and ends the process. OS_ValidateAddress (`rlib/jpegshim.h`) reports a range invalid if `mincore()` returns ENOMEM for any of its pages. The reader of an in-memory JPEG uses it to stay inside mapped memory.

### 8.14 Wimp_PlotIcon

1. A canvas in OS units is made over the redraw's picture. With no picture, nothing is drawn.
2. The icon's box is offset by the work-area origin.
3. A filled icon (flag &20) is filled in its background colour, or its foreground colour if flag &200000 is set. A bordered icon (flag 4) gets a 2-unit line in the foreground colour. The colours are Wimp colours from flag bits 24 to 27 and 28 to 31.
4. A sprite is drawn for a sprite-only icon, or for a text and sprite icon whose indirected validation string has an `S` command. A sprite named by an `S` command comes from the window's sprite area (`swix_window_area()`), or from the Wimp pool if the window has none. An indirected sprite-only icon names its sprite and area in its data. A sprite-only icon that is not indirected names a sprite in the Wimp pool. Its size is read with SpriteOp 40 and its eigen factors with OS_ReadModeVariable. It is placed at the left, right or middle and at the bottom, top or middle that RISC OS 5.30's Wimp gives for the text, sprite, H (8), V (&10) and R (&200) flags, and plotted with SpriteOp 52 and R5 = 8, which uses its mask.
5. Text is drawn in Homerton.Medium at 12 point, which is 30 OS units. The same table places it: from x0 + 4, up to x1 − 4, centred, or 6 past the width of a sprite at x0, on a baseline 9 below the middle, at y0 + 6 or at y1 − 28. The text is in the foreground colour, or in the background colour when the icon is filled and flag &200000 is set.

### 8.15 Start-up

ColourTrans and SpriteExtend are started at program load by constructors that call `swix_shim_module()`. `sprite_register()` also calls `vdu_sprite_init()`. DrawFile (in both builds) and the JPEG code start on first use.

## 9. Concurrency and resources

All state is global to the process and has no lock. This includes the font handles, the font cache, the current font and colours, the output-to-buffer state, the sprite output state, the error ring, the shim's vectors and modules, the typed build's handle regions and DrawFile's started flag. The code assumes that the program's single Wimp thread makes every call. Drawing happens synchronously, inside the program's redraw loop.

The only atomic is libjpeg's count of large memory, updated with relaxed ordering. Nothing is shared between processes (K07-R23). Each process reads its own font files.

On x86-64 the dispatcher masks the floating-point divide-by-zero trap for the length of each SWI, so that drawing and font code do not trap (see [the SWI layer](K05-swi-layer.md)).

## 10. Errors and failure

A SWI that fails returns the address of an error block with the V flag set. Errors made by the staged modules, by the sprite plotter and by the JPEG plotter come from `ros_error()`, which formats into one of 4 static blocks used in turn. An error's address therefore stays valid until four more errors have been made. The typed build has its own `ros_error()` with its own 4 blocks. Errors made by the DrawFile glue, the Font Manager and Font_ListFonts come from `swix_fail()`.

| Number | Text | Raised by |
|---|---|---|
| &1E6 | "OS_SpriteOp: *operation* is not on ROSLIN" | OS_SpriteOp reasons that are not implemented |
| &1E6 | "DrawFile's SWIs are for a 32-bit-clean program" | DrawFile in a program that is not 32-bit clean |
| &1E6 | "SWI &*X* is not on ROSLIN" | A SWI that the Draw module makes in the typed build and that `ros_swi()` does not answer |
| &1E6 | "SWI &*X* not known" | The dispatcher, for a SWI that the program does not link |
| &1E6 | "No room for a vector's claim" | The shim, at more than 16 claims |
| &1A1 | "Bad vector release" | The shim |
| &700 | "Bad sprite" | Sprite decoding |
| &714 | "SpriteExtend: Source rectangle area zero" | Transformed sprite plots |
| &721 | "JPEG format is not supported for this plot on ROSLIN" | JPEG plots |
| &1E4 | "Buffer overflow" | Font_ListFonts |
| &202 | "Too many fonts in use" | Font_FindFont |
| &207 | "Font '*name*' not found" | Font_FindFont |
| &20D | "Undefined font handle" | Font SWIs |
| &20E | "Bad string" | Font SWIs |
| &219 | "Reserved field must be zero" | Font_ReadFontMetrics, R7 |

Some failures are silent by design:

- A printed Draw path that cannot be made falls back to spans.
- A sprite plot, JPEG plot or Font_Paint with nowhere to draw succeeds and draws nothing.
- DrawFile goes on past an object that fails and returns the error.
- `drawfile_paint()` returns -1 with the error's text, and what was drawn is still shown.

Some failures end the process:

- libjpeg's request for a backing store calls `abort()`.
- In the typed build, `ros_handle()` aborts if one call needs more than 15 regions. A call names at most six pointers, so this does not happen.

A staged module whose start fails prints `swix: <title> did not start: <message>` on standard error and stays registered.

## 11. Configuration

| Setting | Effect |
|---|---|
| `ROSLIN_RES` | The resource root, `res` when the variable is not set. Fonts are read from `$ROSLIN_RES/Fonts` and encodings from `$ROSLIN_RES/Fonts/Encodings`. DrawFile's messages are read from `$ROSLIN_RES/Resources/DrawFile`. |
| `ROSLIN_SWI_TRACE` | When set, the first 6 Draw spans are printed with the graphics window and origin, and sprite decoding failures, table lookups and font load failures are printed. |
| `ROSLIN_SPRITE_DUMP` | A directory. Each sprite plotted is also written there as a sprite file, for debugging. |
| Makefile variables | `DRAW_SRC`, `MOD_SRC`, `RISCOS_SRC`, `ROSGD`, `IMAGELIBS_aarch64` and `IMAGELIBS_x86_64` name the sources and libraries, and each has a default. `DF_GEN` is set to `out/gen/drawfile`. |

The main configuration is what a program links. A program that does not link a set does not have its SWIs, and a call gives the dispatcher's "SWI &*X* not known" error. Font_ListFonts is the exception: it is in the base libriscos.

The `rosc` set holds `libriscos/swix_rosshim.c`, `swix_modes.c`, `swix_colourtrans.c`, `swix_sprite.c`, `swix_misc.c`, `swix_ports.c`, `swix_dao.c`, `swix_fontmgr.cpp` and `swix_spriteplot.cpp`, with the staged ColourTrans files, `spr/sprite.c`, `sx/spriteextend.c` and BOX's `squash/fast.c`.

### 11.1 Staging

Three scripts copy the sources. Each rewrites a file only when its bytes change, and stops when an expected text is missing (K07-R22).

- `tools/draw-stage.py` copies BOX's `process.c`, `output.c`, `arith.c` and `draw.h` whole into `out/gen/draw`. It cuts `draw.c` down to the part before the comment that begins the Draw reasons, plus `style()` and the register section that contains `draw_reason_regs()`. The comment that marks the cut must appear exactly once.
- `tools/drawfile-stage.py` copies ROOL's DrawFile into `out/gen/drawfile`. It checks that the units are exactly the expected set, that the only patch is BOX's `callback-varargs.patch` and that it applies, and that the patched `callback.c` contains the expected call. It copies oslcr twice: once with pointer fields made `__ptr32 __uptr`, and once (oslcr64) with register casts made `intptr_t`. It checks that oslcr has more than 40 files, more than 20 pointer fields and more than 60 register casts, and that one alignment test in `wimp.c` appears exactly once.
- `tools/mod-stage.py` copies ColourTrans, the kernel's `sprite.c`, SpriteExtend and `jpeg.c` into `out/gen/mod`. It replaces one stack-pointer assignment in `sprite.c`, removes one include from `spriteextend.c`, and renames the RMA calls in `jpeg.c` (4 claims and 7 frees) to `sx_jpeg_claim()` and `sx_jpeg_free()`.

`rlib/jpegshim.h` is included before `jpeg.c`. It gives the SWI and error numbers, renames `sx_jpeg_init`, `sx_jpeg_final` and `sx_jpeg_bad_swi` to `sx_jpeg_start`, `sx_jpeg_stop` and `sx_jpeg_no_swi`, and supplies OS_ValidateAddress.

### 11.2 The two DrawFile objects

The DrawFile units, `muldiv.c`, fifteen oslcr units and the glue are linked with `zig cc -r` into one object. `tools/elf-localize.py`, given no names to keep, then makes every global symbol that the object defines local. The SWIs still register, because a constructor in `swix_drawfile.c` registers them and needs no global name. In the typed build, the DrawFile units and the oslcr64 units are compiled with `-Werror=pointer-to-int-cast` and `-Werror=int-to-pointer-cast` against `rlib/oslcr64` and `out/gen/drawfile/oslcr64/h` (K07-R07). The Draw module's units and `drawfile_typed.c` are compiled against `rlib/drawshim64`. On Linux targets `tools/elf-localize.py` keeps only `drawfile_bbox` and `drawfile_paint`. On the Mac host, `ld -r` exports only those two symbols.

## 12. Security

This code runs inside the calling program, with that program's privileges. It holds no shared state and has no IPC of its own. Its inputs are the program's data: Draw files, sprites, JPEGs and strings. These may come from untrusted files, so the bounds checks matter:

- A sprite's size must be from 44 bytes to 64 MB.
- `writable()` checks that a target sprite's rows and pixels lie inside the sprite and inside the area's used size before any write-back.
- JPEG large memory is capped at 1 GB, because a header can claim 65535 × 65535 pixels.
- JPEG plots visit only the clipped rows and columns, because the scale may be huge.
- OS_ValidateAddress uses `mincore()`, so the JPEG reader cannot run past mapped memory.
- Font_Paint with a length never reads past it.
- `swix_regs32()` refuses a pointer returned above 4 GB.

Pointers from the program are trusted as RISC OS trusts them: in the 32-bit shim `ros_ptr()` is a plain cast. `ros_call()` calls any program-supplied address of 0x10000 or more as a C function. A program can therefore damage only itself ([HLD-R04](../01-high-level-design.md#31-processes-and-sharing)).

## 13. Limits and performance

| Item | Limit |
|---|---|
| Sprite size | 44 bytes to 64 MB |
| Printed Draw path buffer | 64 MB |
| Printed flatness, integer form | 16, which is 1/16 OS unit |
| JPEG large allocations | 1 GB in all |
| JPEG output size | 0x7FFFFFFF pixels in each direction |
| Font handles | 1 to 255 |
| Font_ListFonts | 4096 names of up to 63 characters |
| Menu header, menu item | 28 bytes, 24 bytes |
| Shim vector claims | 16 |
| Shim modules | 8 that get service calls. A ninth is started but gets none |
| Dispatcher | 32 registered lists, 8 service handlers |
| Typed build regions | 16 regions of 256 MB |
| `ros_vdu_scratch()` block | 64 words (256 bytes) |
| Desktop font | Homerton.Medium, 12 point = 30 OS units, baseline offset 9 OS units |
| 32-bit-clean memory | Below 2 GB, heap at 0x20000000 |

Font files are read once per process and kept. The ColourTrans module keeps its own cache. The output context id changes at each switch of output, so that ColourTrans can tell which output its cached answers belong to. Sprites are decoded at each plot. The typed `drawfile_paint()` draws into a scratch picture and then composites it, so its cost grows with the diagram's box as well as its content.

## 14. Verification

The suites are named in `tests/suites.tab` ([HLD-R28](../01-high-level-design.md#37-build-and-test)).

| Suite | Program | What it checks | Requirements |
|---|---|---|---|
| rosapps-drawmod | `tests/drawtest.c` | A Draw_Fill triangle in red and a thick Draw_Stroke line in blue: pixels inside, beside and on the stroke, and on the work area | K07-R01, K07-R03 |
| stage4-drawfile, part drawfile | `tests/dftest.c` | Seven Draw files rendered through the SWIs. A made file's box is exactly 20, 20, 260, 264 OS units, with a red rectangle, a green triangle in a group and a blue unfilled outline. The other files must draw more than a set number of pixels. A missing SWI counts as a failure. | K07-R01, K07-R03, K07-R06 |
| stage4-drawfile, part drawfile-typed | `tests/stage4test.cpp` | `drawfile_bbox()`, the error "Not a draw file" for a corrupted file, and `drawfile_paint()` at scales 1 and 0.5, checked at seven points | K07-R05, K07-R06, K07-R07 |
| rosapps-ct | `tests/libtest.c` | ColourTrans results against RISC OS 5.30's, and pixels drawn with them | K07-R12 |
| rosapps-font | `tests/libtest.c` | Font_FindFont at 90 dots an inch, an unknown font, text pixels, red text, a letter through a matrix, a character's outline as a Draw path through Font_SwitchOutputToBuffer, and a code 25 underline under spaces | K07-R16, K07-R17 |
| rosapps-sprite | `tests/libtest.c` | Area operations, plots in Wimp colours, a wide table, a mask, a mask plot in the background colour, a scaled 16-million-colour sprite, a transformed plot and a narrow table. Output switched to a sprite and to its mask: ColourTrans sees the sprite's 16 colours, only changed pixels are written back, and a packed 24-bit sprite is left untouched past its rows. | K07-R10, K07-R13 |
| rosapps-tplfont | `tests/tplfont.c` | Font handles in Wimp_LoadTemplate's font array, and Font_ReadDefn | K07-R14 |
| rosapps-draw, rosapps-drawtools | RISC OS's !Draw | Outline text, underlines through Font_ReadFontMetrics, a dropped sprite and JPEG, and text to path through Font_SwitchOutputToBuffer | K07-R03, K07-R16 |
| rosapps-dao | `tests/daotest.c` | Wimp_PlotIcon as a DragAnObject renderer | K07-R03 |

`dftest` needs memory below 2 GB, so it is skipped on the Mac host. The typed part runs there too. The staging checks (K07-R22) are made by the scripts at every build. K07-R02, K07-R04, K07-R08, K07-R09, K07-R11, K07-R15, K07-R18, K07-R19, K07-R20, K07-R21 and K07-R23 have no test of their own.

## 15. Known limitations

- OS_SpriteOp has no system sprite area. GetSprite from the screen or a mask, ScreenSave, ScreenLoad, PaintCharScaled and tiling give errors.
- Sprite plots ignore the GCOL action and always store. Dithering (action bit 6) is not done. Scaling takes the nearest pixel.
- The save area of SpriteOp 60 and 61 is not used, so the VDU state in a sprite starts afresh at each switch. A type-8 (24 bits packed) sprite cannot be an output target.
- OS_SetColour ignores patterns and the text colour.
- OS_ChangedBox records only plots into a sprite that output is switched to, as the pixels that changed, which can be fewer than the rectangles plotted; plots on the screen are not recorded. The Draw module's own call of it during a fill is told it is disabled. OS_RemoveCursors and OS_RestoreCursors do nothing.
- `ros_vdu_hline()` ignores its colour argument and always uses the graphics foreground colour.
- The Font Manager has no Font_MakeBitmap, gives no kern pairs from Font_ReadFontMetrics, uses only each font's own encoding and has no right-to-left text.
- Font_FutureFont and Font_FutureRGB give the font and colours where the last measuring call (Font_StringWidth, Font_ScanString, Font_StringBBox) ended. Setting the current font sets the future one. After Font_FindCaret they are the current ones. The threshold SWIs, Font_SetScaleFactor and Font_SetFontMax do nothing.
- Font_FindCaret ignores y, and Font_FindCaretJ ignores the justification offsets.
- Font_SetPalette makes the logical colours stand for the RGB colours only with R6 = "True", and Font_SetColourTable ignores the table at R1.
- The R6 matrix is not applied to paths output to a buffer, and underlines are not written to a buffer.
- Font_ListFonts does not test bit 21: any non-zero R6 is treated as a font to tick.
- JPEG plots support only a 32 bits per pixel decoded picture into the true-colour canvas.
- Service_DrawObjectRender is not claimed, so objects of type &100 and above are not drawn. In the typed build OS_ServiceCall and PDriver_DeclareFont are ignored, and Draw fills are never printed as paths.
- The link sets that hold these SWIs are built only for the Linux targets, and DrawFile refuses a program that is not 32-bit clean. Font_ListFonts and the typed calls are the exceptions.
- Fonts, sprites and caches belong to one process and are not shared.

## 16. Related documents

- [The high-level design](../01-high-level-design.md) and the [glossary](../glossary.md)
- [The SWI layer and the 32-bit-clean process](K05-swi-layer.md): the dispatcher and `lowmem.c`
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md): the canvas, the VDU and Font_Caret
- [System SWIs](K08-swi-system.md): mode variables, the pointer shape, FileSwitch and MessageTrans
- [RISC_OSLib and RISC OS's own C programs](K09-risc-oslib.md): the programs that make these calls
- [Graphics: the look](K10-gfx-look.md): font files and sprite decoding
- [Printing](K19-printing.md): the printed page that paths and text go to
- [libriscos: the Wimp client library](K03-libriscos-wimp.md): paint functions and the pool
- [Build, packaging and test system](K20-build-test.md): the Makefile and the suites
- [RISC OS's applications](../minor/M10-riscos-apps.md): Edit, Draw, Paint, StrongED and PipeDream
- [Help, StrongHelp and the manuals](../minor/M04-help.md): StrongHelp, which links these sets
- [runarm32](../minor/M14-runarm32.md): ARM programs, which link these sets

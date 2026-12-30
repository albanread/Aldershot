# Graphics SWIs

## Introduction and Overview

A program written for RISC OS draws by calling SWIs. It writes VDU codes, plots with OS_Plot, chooses colours with ColourTrans, fills and strokes paths with the Draw module, plots sprites with OS_SpriteOp, paints text with the Font Manager and plots pictures with SpriteExtend's JPEG calls. On RISC OS these are the kernel and modules. On ROSLIN they are answered by libriscos inside the calling program, with RISC OS's registers and results.

The core of each module is BOX's C translation of the RISC OS module, copied into the build unchanged or with cuts that the staging scripts check. ROSLIN adds the glue that registers the SWIs, and the code that draws pixels, sprites, glyphs and pictures into the picture of the current redraw.

The biggest difference from RISC OS is where drawing goes. A program on ROSLIN has no screen to draw on. It draws into its own windows' surfaces, during a redraw, and into sprites when output is switched to one. Outside a redraw a plot has nowhere to go and draws nothing.

This chapter describes the VDU, OS_Plot and the mode variables, the colour SWIs, the Draw module, OS_SpriteOp, the Font Manager and JPEG. The Draw file SWIs are in chapter *Draw files*, the sprite and font formats in chapter *Sprites, fonts and the look*, and the Wimp SWIs in Volume 2.

The code is `libriscos/swix_vdu.cpp` (the VDU), `libriscos/swix_modes.c` (mode variables), `libriscos/swix_colourtrans.c`, `libriscos/swix_draw.c`, `libriscos/swix_sprite.c` and `libriscos/swix_spriteplot.cpp`, `libriscos/swix_fontmgr.cpp` and `libriscos/swix_font.c`, and `libriscos/swix_jpeg.c`. The VDU drivers are GraphTask's, in `apps/graphtask/vdu.cpp`.

## Technical details

### Where drawing goes

```mermaid
flowchart TD
    Prog[Program's SWIs]
    Vdu[VDU drivers]
    Screen[Screen: palette pixels]
    Layer[Layer: true colour]
    Surface[Window surface]
    Wimpd[wimpd composes]
    Prog -->|VDU and plots| Vdu
    Vdu --> Screen
    Prog -->|sprites, fonts, JPEG| Layer
    Screen -->|flatten| Layer
    Layer -->|end of redraw| Surface
    Surface --> Wimpd
```

*How a program's drawing reaches its window*

During a redraw (between Wimp_RedrawWindow or Wimp_UpdateWindow and the last Wimp_GetRectangle), VDU output is sent to a *picture* of the window's visible area. The picture has one pixel for every two OS units, whatever the display. It has two parts:

- the *screen*, one byte a pixel, each byte an entry of a 256-entry palette, drawn by the VDU drivers;
- the *layer*, true colour (0xFFRRGGBB), into which sprites, outline fonts and JPEG pictures are drawn.

When another SWI needs true colour (a sprite plot, Font_Paint, a JPEG), the screen is flattened into the layer first, and later VDU drawing goes into the screen above it. At the end of the redraw the picture is copied into the window's surface.

Palette entries are allocated as the program asks for colours. Entry 0 is the work area's colour, and entries 1 to 253 are allocated in order. When they run out, the picture is flattened and entries are allocated again. Entry 254 marks pixels plotted with GCOL action 3 (EOR) or 4 (invert), and at the next flatten the layer under them is EORed with the colour. Any other GCOL action is treated as action 0, store.

Inside a redraw, the mode variables describe the picture as 16 million colours: Log2BPP and Log2BPC are 5, NColour is -1 and ModeFlags is 0. While output is switched to a sprite, they describe the sprite.

### The VDU at the start of a redraw

At the start of each redraw the VDU is set up as RISC OS's Wimp leaves it:

1. The picture is cleared to the work area's colour.
2. VDU 29 sets the graphics origin to the negated bottom-left corner of the visible area, so that the program's screen coordinates fall on the picture.
3. VDU 5 sends text to the graphics cursor.
4. VDU 23,16,&40,&BF clips VDU 5 text at the edge without wrapping.
5. VDU 23,17,7,6,8,0,16,0 makes VDU 5 characters 8 by 16 pixels (16 by 32 OS units), as the Wimp sets them.
6. The foreground is black.

VDU 22, a mode change, is ignored during a redraw.

### VDU output outside a redraw

Outside a redraw, each byte is sent:

1. to the picture, if one is active (a redraw, or output switched to a sprite);
2. otherwise, if `ROSLIN_TARGET` is `graphtask`, to standard output unchanged, for !GraphTask, or the session of a Task window, to draw (chapter *GraphTask*);
3. otherwise printable bytes go to standard output, and LF, CR, LF CR or CR LF produce one newline. Other control codes are discarded.

A program that writes text with OS_WriteC outside the desktop therefore prints it on its standard output. A program run in a Task window has its whole stream shown there, as text or as a screen.

### VDU codes

The drivers act on these codes. Printable bytes are drawn as characters, at the text cursor or, after VDU 5, at the graphics cursor.

| Code | Bytes after it | Action |
|---|---|---|
| 4, 5 | 0 | Text at the text cursor, or at the graphics cursor |
| 7 | 0 | Rings the bell |
| 8 to 11 | 0 | Cursor left, right, down and up, scrolling the text window at its edges |
| 12, 16 | 0 | Clear the text window (the graphics window after VDU 5); clear the graphics window |
| 13, 30 | 0 | Cursor to the start of the line; to the top left |
| 17 | 1 | Text colour |
| 18 | 2 | Graphics colour and GCOL action |
| 19 | 5 | Sets a palette entry, to an RGB value (type 16) or one of the 16 standard colours |
| 20 | 0 | Restores the mode's default colours and palette |
| 22 | 1 | Selects a mode (ignored during a redraw) |
| 23 | 9 | Defines a character, sets the cursor, the patterns, the dot-dash pattern, tints, VDU 5's character size and spacing, or ROSLIN's bank control |
| 24 | 8 | Sets the graphics window |
| 25 | 5 | Plots |
| 26 | 0 | Restores the default windows, origin and cursors |
| 28 | 4 | Sets the text window |
| 29 | 4 | Sets the graphics origin |
| 31 | 2 | Cursor to a column and row |
| 127 | 0 | Deletes the character before the cursor |

A text window given with VDU 28 is ignored unless it is the right way round and fits the screen's 8 by 8 pixel character cells.

### Plotting

OS_Plot and VDU 25 take a plot code and a point. The plot code shifted right by 3 is its group:

| Group | Shape |
|---|---|
| 0 to 7 | Lines. Bit 4 is dotted, bit 5 omits the first point and bit 3 the last |
| 8 | Point |
| 9, 11, 13, 15 | Horizontal line fills |
| 10 | Triangle |
| 12 | Rectangle |
| 14 | Parallelogram |
| 16, 17 | Flood fills, over the background colour or up to the foreground colour |
| 18, 19 | Circle outline and fill |
| 20 | Arc |
| 21 | Segment |
| 22 | Sector |
| 23 | Block copy or move |
| 24, 25 | Ellipse outline and fill |

The low two bits of the plot code select no colour, the foreground, invert or the background. Bit 2 selects absolute coordinates. Without it the point is relative to the last.

The colour of GCOL number *c* with tint *t* is, for each of red, green and blue, `((bits of c) << 2 | t >> 6) * 17`, as a 256-colour mode gives it.

### Modes

The drivers support the numbered modes 0, 1, 2, 4, 5, 8, 9, 10, 12, 13, 15, 16, 18 to 21 and 24 to 32, each with at most 256 colours. Mode 28 is the default, with 640 by 480 pixels, eigen factors 1 and 1, and 256 colours. `libriscos/swix_modes.c` holds the kernel's table of mode variables for modes 0 to 53. A sprite mode word is read as RISC OS 5 reads it.

A program on the desktop cannot change the screen's mode, because the screen belongs to the desktop and its size is chosen with !Display (chapter *The presenter and the display*). Wimp_SetMode does nothing. Volume 1, *System SWIs*, describes OS_CheckModeValid and OS_ScreenMode.

### Screen banks

A program that animates draws each frame in a bank that is not shown and then shows it. When its VDU stream is sent to !GraphTask, OS_Byte 112 selects the bank drawn in, OS_Byte 113 the bank shown, and OS_Byte 19 waits for the next fiftieth of a second. Each is sent to GraphTask as ROSLIN's own VDU sequence:

```
VDU 23,31,"R","L",op,value,0,0,0,0
```

where *op* 1 selects the bank drawn in, 2 the bank shown, and 3 marks a wait. RISC OS leaves VDU 23,28 to 23,31 to programs, so the two letters mark the sequence as ROSLIN's. After a wait the caller sleeps until 20 ms after the previous wait, which gives at most 50 frames a second. During a redraw, or when the stream is not sent to GraphTask, these calls do nothing.

### Units

- An *OS unit* is the desktop's unit of length. A desktop pixel is 2 OS units.
- *Draw units* are 1/256 of an OS unit.
- A *millipoint* is 1/72000 inch. There are 400 millipoints to an OS unit.

### Fonts

The Font Manager reads RISC OS outline fonts, and TrueType and OpenType faces. Font_FindFont looks for an outline font's files in each Linux directory of `Font$Path` in turn, as RISC OS's Font Manager looks along its path, and then under `$ROSLIN_RES/Fonts`. If it finds none, it looks for the name among all the fonts that Font_ListFonts lists, which include the user's own in `$ROSLIN_HOME/Choices/Fonts` and the TrueType and OpenType faces. Encodings are read from `$ROSLIN_RES/Fonts/Encodings`. Font files are read once in each process and kept. Fonts, sprites and caches belong to one process and are not shared with others. Font handles are 1 to 255.

The desktop font is Homerton.Medium at 12 points, which is 30 OS units, with a baseline offset of 9 OS units.

### Which programs have which SWIs

The VDU, mode, colour (OS_SetColour, OS_ReadPalette, ColourTrans_SetGCOL) and Font_ListFonts SWIs are in every program. The Draw module, the rest of ColourTrans, OS_SpriteOp, the Font Manager and JPEG are in the link sets that RISC OS's own C programs, runarm32 and the tests built like them link, and are built only for the Linux targets. A 64-bit ROSLIN program draws through the Wimp client's painter (Volume 2) and the look (chapter *Sprites, fonts and the look*), and renders Draw files with the typed calls of chapter *Draw files*.

## The SWIs

### VDU and modes

### `OS_WriteC` (&00)

**On entry**

R0 is the byte to write.

**ROSLIN**

The byte is sent to the picture during a redraw, and otherwise as *VDU output outside a redraw* above describes.

**Related SWIs**

OS_Write0, OS_WriteN, OS_WriteI

### `OS_Write0` (&02)

**On entry**

R0 points to a string ended by 0.

**On exit**

R0 points after the string.

**ROSLIN**

In a 32-bit-clean program a string at or above &80000000 is ignored.

### `OS_NewLine` (&03)

**ROSLIN**

Writes LF then CR.

### `OS_WriteN` (&46)

**On entry**

R0 points to the bytes and R1 is how many.

### `OS_WriteI` (&100)

**ROSLIN**

OS_WriteI+n (&100 + n, for n from 0 to 255) writes the byte n. The dispatcher serves all 256 numbers through one entry.

### `OS_Plot` (&45)

**On entry**

R0 is the plot code, R1 and R2 the point.

**ROSLIN**

Writes VDU 25 with the code and the point. It draws only into a picture, that is, a redraw or a sprite that output is switched to.

### `OS_ReadModeVariable` (&35)

**On entry**

R0 is the mode (-1 for the current output) and R1 the variable.

**On exit**

R2 is the value. C is set if the value is not known.

**ROSLIN**

With mode -1, a sprite that output is switched to is used. Failing that, the picture's variables are used during a redraw, and otherwise the desktop's. Modes 0 to 53 come from the kernel's table, with bit 7 ignored. An odd number of 256 or more is a sprite mode word. Any other mode leaves C set.

### `OS_ReadVduVariables` (&31)

**On entry**

R0 points to a list of variable numbers ended by -1; R1 points to a block for the values.

**ROSLIN**

Outside a redraw the variables describe the desktop's screen, and inside one the redraw's picture. At most 256 variables are read.

### Colours

### `OS_SetColour` (&61)

**On entry**

R0 bits 0 to 3 are the action, bit 4 selects the background, bit 5 a pattern, bit 6 the text colour and bit 7 a read. R1 is the colour number, &00BBGGRR at 16 million colours.

**On exit**

For a read, R0 has bit 7 cleared and R1 is the current graphics colour as &00BBGGRR.

**ROSLIN**

A call with bit 5 or bit 6 set is ignored and returns success, because patterns and the text colour are not set this way. Otherwise the graphics colour is set, with the action taken from bits 0 to 2.

### `OS_ReadPalette` (&2F)

**On entry**

R0 is a logical colour.

**On exit**

R2 and R3 are both &BBGGRR10.

**ROSLIN**

Above 8 bits per pixel the result is a grey ramp, *i* times &01010100. Otherwise it is the kernel's default palette for the current depth.

### `ColourTrans_SetGCOL` (&40743)

**On entry**

R0 is a colour &BBGGRR00. R3 bit 7 selects the background. The low 3 bits of R4 are the action.

**On exit**

Inside a redraw R0 is the colour shifted right by 8. Outside one R0 is the GCOL number in a program run by GraphTask, and 0 in any other. R2 is 3.

**ROSLIN**

This SWI is available in every program. Outside a redraw, a program run by GraphTask sets the nearest colour of the 256 on its screen, as OS_SetColour does too. In the programs that link the ColourTrans module, all 36 ColourTrans SWIs are answered by it.

### `ColourTrans_SelectTable` (&40740)

**ROSLIN**

The 36 ColourTrans SWIs are &40740 + *n* for *n* from 0 to 35, in RISC OS's order, from ColourTrans_SelectTable to ColourTrans_GenerateTable. They are BOX's translation of the module, with RISC OS's registers in and out. The module keeps its own cache. The output context changes at each switch of output, so that the module can tell which output its cached answers belong to.

### The Draw module

### `Draw_ProcessPath` (&40700)

**On entry**

R0 to R7 as on RISC OS: the path, the fill style, the matrix, the flatness, the line width, the join and cap block, the dash pattern, and the output.

**On exit**

R0 as on RISC OS.

**ROSLIN**

The Draw SWIs are numbered from &40700, and the offset is the reason. An odd reason is the floating-point form. Draw_ProcessPath (&40700, FP &40701), Draw_Fill (&40702, &40703), Draw_Stroke (&40704, &40705), Draw_StrokePath (&40706, &40707), Draw_FlattenPath (&40708, &40709) and Draw_TransformPath (&4070A, &4070B) are answered. A fill or stroke draws spans into the picture in the graphics colour. Inside a print rectangle a path is recorded as a vector path (chapter *Printing*).

**Related SWIs**

OS_ChangedBox

### `OS_ChangedBox` (&5A)

**On exit**

R0 is 0 and R1 points to a static box.

**ROSLIN**

Always reports that change recording is disabled. The box is never updated. OS_RemoveCursors (&36) and OS_RestoreCursors (&37) do nothing.

### Sprites

### `OS_SpriteOp` (&2E)

**On entry**

The low byte of R0 is the reason. Adding 256 means R1 is a user sprite area and R2 a sprite's name; adding 512 means R2 is the address of a sprite. The other registers are as the reason needs.

**On exit**

All ten registers as the reason gives them.

**Use**

The area operations (reading, creating, renaming, deleting sprites and the rest) are the kernel's own sprite code and SpriteExtend's, translated from RISC OS. The plotting reasons are 28, 34, 48, 49, 50, 52, 55 and 56:

| Reason | Plot |
|---|---|
| 28 | At the graphics cursor |
| 34 | At R3, R4 |
| 48, 49 | The mask, at the graphics cursor or at R3, R4 |
| 50 | The mask, scaled |
| 52 | Scaled, by the block at R6 (xmul, ymul, xdiv, ydiv) and the table at R7 |
| 55 | The mask, transformed |
| 56 | Transformed: R6 a Draw matrix, or four corners in 1/256 OS unit when R3 bit 0 is set; R3 bit 1 selects a source rectangle in R4 |

Reasons 60 and 61 switch output to a sprite and to its mask. Reason 36 sets the pointer shape.

**ROSLIN**

A plot with no picture succeeds and draws nothing. Plots ignore the GCOL action and always store. Dithering is not done, and scaling takes the nearest pixel. A mask plot paints the mask's shape, or a solid rectangle if there is no mask, in the graphics background colour. A translation table is used for reasons 52 and 56 only, and action bit 5 means it is wide. A sprite's size must be from 44 bytes to 64 MB, or the error is &700 `Bad sprite`. A transformed plot with a source rectangle of zero area returns &714. GetSprite (reasons 14 and 16) works while output is switched to a sprite, and copies its pixels as they are stored; the new sprite has no mask. There is no system sprite area, and GetSprite from the screen or from a mask, ScreenSave, ScreenLoad, PaintCharScaled and tiling return &1E6 `OS_SpriteOp: <operation> is not on ROSLIN`. The save area of reasons 60 and 61 is not used, so the VDU state in a sprite starts afresh at each switch, and a sprite of 24 bits packed cannot be an output target. Only one level of switched output is allowed.

**Related SWIs**

Wimp_SpriteOp (Volume 2)

### JPEG

### `JPEG_PlotScaled` (&49982)

**On entry**

R0 is the JPEG, R1 and R2 the position, R3 a scale block or 0, R4 the JPEG's length, R5 flags.

**ROSLIN**

The JPEG SWIs are BOX's translation of SpriteExtend's: JPEG_Info (&49980), JPEG_FileInfo (&49981), JPEG_PlotScaled (&49982), JPEG_PlotFileScaled (&49983), JPEG_PlotTransformed (&49984), JPEG_PlotFileTransformed (&49985) and JPEG_PDriverIntercept (&49986). The memory the JPEG code would claim from the RMA comes from the program's heap. A plot draws into the picture's true-colour layer. A format that cannot be plotted that way gives &721 `JPEG format is not supported for this plot on ROSLIN`. A plot with no picture succeeds and draws nothing.

### The Font Manager

### `Font_FindFont` (&40081)

**On entry**

R1 is the font's name, R2 and R3 its size in sixteenths of a point, R4 and R5 the resolution (0 for the default).

**On exit**

R0 is the font handle.

**ROSLIN**

The font's files are searched for along `Font$Path`, then under `$ROSLIN_RES/Fonts`, and then among the other fonts that Font_ListFonts lists. The font is made current. Errors are &202 `Too many fonts in use` and &207 `Font '<name>' not found`.

**Related SWIs**

Font_LoseFont (&40082), Font_SetFont (&4008A)

### `Font_Paint` (&40086)

**On entry**

R0 is the font handle (or 0 for the current font), R1 the string, R2 the plot type, R3 and R4 the start, and further registers as R2's bits select (a coordinate block, a matrix, a length).

**ROSLIN**

Paints the string into the picture's true-colour layer. With nowhere to draw it succeeds and draws nothing. Inside a print rectangle the text is recorded as text (chapter *Printing*). Font_SwitchOutputToBuffer (&4009E) sends the characters' outlines to a buffer as a Draw path instead. The R6 matrix is not applied to such paths, and underlines are not written to the buffer.

### `Font_ListFonts` (&40091)

**On entry**

R1 a buffer, R2 a counter in bits 0 to 15 (0 for the first call) and flags in bits 16 to 31, R3 the buffer's size, R4 and R5 a second buffer and its size, R6 a font to tick in a menu.

**On exit**

R2's counter is set to -1 when there are no more names.

**Use**

Lists the fonts that can be found, one for each call, or builds a menu of them.

| R2 bit | Meaning |
|---|---|
| 16 | Write the identifier to the buffer at R1, of size R3 |
| 17 | Write the name to the buffer at R4, of size R5 |
| 18 | End each string with CR instead of 0 |
| 19 | Build a Wimp menu of families and styles instead of returning names |
| 20 | Put "System font" first in the menu |
| 22 | List encodings instead of fonts |

With neither bit 16 nor bit 17 set, the old form writes the identifier into 40 bytes at R1.

**ROSLIN**

This SWI is available in every program. It lists at most 256 names of up to 63 characters. Bit 21 is not tested, so any non-zero R6 is taken as a font to tick. A buffer that is too small gives &1E4. Font_DecodeMenu (&400A0) reads a choice from such a menu.

### `Font_CacheAddr` (&40080)

**On exit**

R0 is 341 (version 3.41), R2 512 KB and R3 0.

**ROSLIN**

These Font SWIs are answered as on RISC OS: Font_ReadDefn (&40083), Font_ReadInfo (&40084), Font_StringWidth (&40085), Font_ConverttoOS and Font_Converttopoints (&40088, &40089, dividing or multiplying by 400), Font_CurrentFont and Font_FutureFont (&4008B, &4008C), Font_FindCaret and Font_FindCaretJ (&4008D, &40096), Font_CharBBox (&4008E), Font_ReadScaleFactor (&4008F, 400 and 400), Font_SetFontColours and Font_SetPalette (&40092, &40093), Font_StringBBox (&40097), Font_ReadFontMax (&4009C), Font_ReadFontMetrics (&4009F), Font_ScanString (&400A1), Font_SetColourTable (&400A2), Font_CurrentRGB and Font_FutureRGB (&400A3, &400A4). Font_SetScaleFactor, the threshold SWIs and Font_SetFontMax do nothing. Font_FutureFont and Font_FutureRGB give the font and colours after the string measured last, at the place where the scan ended, or the current font if one has been set since. There is no Font_MakeBitmap, no kern pairs from Font_ReadFontMetrics, only each font's own encoding, and no right-to-left text. Font_FindCaret ignores y, and Font_FindCaretJ the justification offsets. Font_SetPalette with R6 `True` gives the two logical colours those colours until they are set again. Font_SetColourTable ignores the table at R1. An unknown handle gives &20D, a bad string &20E, and a non-zero R7 to Font_ReadFontMetrics &219.

### Text in the desktop font

### `Wimp_TextOp` (&400F9)

**On entry**

The low byte of R0 is the reason.

**Use**

Writes and measures text in the desktop font, according to the reason.

| Reason | Action |
|---|---|
| 0 | Sets the foreground (R1) and background (R2) as &BBGGRR00 |
| 1 | Returns in R0 the width in OS units of the string at R1, counting R2 characters, or all of them when R2 is 0 or less |
| 2 | Paints the string at R1 with the left end of its baseline at R4, R5. R0 bit 31 right-justifies it to R4, and bit 30 lowers it by 9 OS units to centre it about R5 |

**ROSLIN**

The background colour is stored but not used. Wimp_SetFontColours (&400F3) makes the Wimp colours in R1 and R2 the Font Manager's colours. Wimp_PlotIcon (&400E2) draws an icon block into the redraw. Volume 2 describes the other Wimp SWIs.

## Application notes

### Drawing in a redraw loop

A RISC OS program's redraw loop works unchanged. The SWI names are the program's own definitions, as RISC OS's `swis.h` defines them, because ROSLIN's `riscosc/swis.h` defines only a few:

```
_swix(Wimp_RedrawWindow, _IN(1) | _OUT(0), block, &more);
while (more) {
    _swix(ColourTrans_SetGCOL, _IN(0) | _INR(3, 4), 0x0000FF00, 0, 0);
    _swix(OS_Plot, _INR(0, 2), 4, x0, y0);        /* move */
    _swix(OS_Plot, _INR(0, 2), 101, x1, y1);      /* rectangle fill */
    _swix(Wimp_GetRectangle, _IN(1) | _OUT(0), block, &more);
}
```

The plot falls on the window's picture, because the graphics origin is set for each redraw. A plot made after the loop has ended draws nothing.

### Drawing outside a redraw

On RISC OS a program may plot on the screen at any time, for a drag box or a quick update. On ROSLIN the screen belongs to wimpd. A program instead updates its window with Wimp_UpdateWindow and draws in the loop that follows, or requests a redraw with Wimp_ForceRedraw. A drag is drawn by wimpd (Wimp_DragBox, DragASprite).

### Colours that are not in the palette

Inside a redraw the picture is true colour. A program that asks how many colours there are is told 16 million, and ColourTrans gives it the exact colour it asks for. A program that sets VDU 19 palette entries sees them used for its own VDU drawing.

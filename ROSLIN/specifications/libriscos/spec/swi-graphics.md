# libriscos graphics SWIs: specification

The graphics SWIs are the part of libriscos's register layer that answers
the drawing calls of RISC OS: the Draw module, DrawFile, OS_SpriteOp,
ColourTrans, the Font Manager, Font_ListFonts and Font_DecodeMenu, the
Wimp SWIs that draw text in the desktop font, and SpriteExtend's JPEG
calls. They run inside the calling program. Most of the work is done by
BOX's C translations of the RISC OS modules and by ROOL's DrawFile, staged
into the build; libriscos adds the glue that registers the SWIs, a small
stand-in for BOX's runtime, and the code that puts sprites, glyphs and
pictures into the picture of the current redraw. It also gives ROSLIN's
own 64-bit programs two typed calls that render a Draw file. This
document states what that code shall do, in EARS (section 3.1), one
behaviour to a requirement.

It sits under [K07, the graphics SWIs](../../../ROSLINSPEC/key/K07-swi-graphics.md),
which is the design and states the requirements at a higher level
(K07-Rnn). Every requirement here refines one of K07's, and says which,
or covers a behaviour K07 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the Draw module's SWIs, OS_ChangedBox, OS_RemoveCursors, OS_RestoreCursors, printed Draw paths | `libriscos/swix_draw.c` |
| the DrawFile SWIs | `libriscos/swix_drawfile.c` |
| the typed DrawFile calls and their build's shim | `libriscos/drawfile_typed.c`, `libriscos/riscos_drawfile.h`, `rlib/drawshim64` |
| OS_SpriteOp's entry, the VDU state the sprite code reads, the reasons that are not done | `libriscos/swix_sprite.c`, `rlib/drawshim/vduws.h` |
| sprite plots, output switched to a sprite, Wimp pool sprite plots | `libriscos/swix_spriteplot.cpp` |
| ColourTrans, OS_SetColour, OS_ReadPalette, the palette helpers | `libriscos/swix_colourtrans.c` |
| the Font Manager, Font_DecodeMenu, Wimp_PlotIcon, Wimp_TextOp, Wimp_SetFontColours, the wrapped Wimp_RedrawWindow and Wimp_GetRectangle | `libriscos/swix_fontmgr.cpp` |
| Font_ListFonts | `libriscos/swix_font.c` |
| the JPEG SWIs, libjpeg's memory, the JPEG plot | `libriscos/swix_jpeg.c`, `rlib/jpegshim.h` |
| the runtime shim: the RMA, vectors, service calls, call-backs, output's destination | `libriscos/swix_rosshim.c`, `rlib/drawshim` |
| the staged modules (built as staged, and held to what K07 says of them) | `out/gen/draw`, `out/gen/drawfile`, `out/gen/mod` |
| the staging scripts | `tools/draw-stage.py`, `tools/drawfile-stage.py`, `tools/mod-stage.py` |
| the link sets and the two DrawFile objects | `Makefile` |

Out of scope: the SWI dispatcher, `swix_register()`, `swix_regs32()` and
the 32-bit-clean process
([K05](../../../ROSLINSPEC/key/K05-swi-layer.md)); the VDU, the redraw
canvas, the hooks for output to a sprite and Font_Caret
([K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md)); mode variables, the
pointer shape (OS_SpriteOp 36), FileSwitch and MessageTrans
([K08](../../../ROSLINSPEC/key/K08-swi-system.md)); the reading of font
files and sprite files (`gfx/rofont`, `gfx/sprite_skia`,
[K10](../../../ROSLINSPEC/key/K10-gfx-look.md)); the printed page
([K19](../../../ROSLINSPEC/key/K19-printing.md)); and the inner workings of
the staged Draw, DrawFile, ColourTrans, sprite and SpriteExtend code,
beyond the requirements below.

## 2. Terms

K07 2 defines 32-bit-clean program, staged module, shim, canvas, Draw
unit, millipoint, Draw file, diagram, sprite area, mask, GCOL, Wimp
colour, translation table (narrow and wide), eigen factors, vector,
service call, FP form and V flag. This document adds:

| term | meaning |
|---|---|
| the Draw glue | `swix_draw.c` |
| the sprite plotter | `swix_spriteplot.cpp` |
| the Font Manager | `swix_fontmgr.cpp`, with `swix_font.c` for Font_ListFonts |
| the typed build | the LP64 build of DrawFile and Draw in `drawfile-typed.o` |
| a plot reason | OS_SpriteOp 28, 34, 48, 49, 50, 52, 55 or 56 |
| the target | the sprite, or its mask, that output is switched to |
| the key colour | &02FE0300 (&BBGGRR00), the colour `drawfile_paint()` makes transparent |
| a walk | one pass of the Font Manager's `walk()` over a string and its control sequences |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is libriscos, or one of the parts named in section 1 and 2.

### 3.2 Numbers and traces

A requirement is numbered `LG-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K07 requirement it refines, or "K07 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R02 | no memory is writable by two processes outside the shared state |
| HLD-R04 | a fault ends that program and no other |
| HLD-R08 | a task draws its own windows' contents, in its own process |
| HLD-R14 | the register layer translates RISC OS blocks |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process |
| HLD-R27 | static musl builds for `aarch64` and `x86_64`, and the Mac host where memory below 2 GB is not needed |
| HLD-R28 | every suite is named in `tests/suites.tab` |

## 5. Requirements

### 5.1 Registration and link sets

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R01 | U | Each glue file shall register its SWIs with `swix_register()` from a constructor, when the program starts. | K07 5.1 |
| LG-R02 | O | Where a program does not link a set (`drawmod`, `rosc`, `jpeg_objs`, `drawfile.o`), it shall not have that set's SWIs, and a call shall get the dispatcher's "SWI &X not known". | K07-R19 |
| LG-R03 | U | Every program shall have Font_ListFonts (&40091), from the base table, whatever sets it links. | K07-R19 |
| LG-R04 | O | Where a program links `swix_fontmgr.cpp`, its Wimp_RedrawWindow, Wimp_GetRectangle, Wimp_PlotIcon, Wimp_SetFontColours and Wimp_TextOp shall be this file's, in place of the base table's. | K07 5.7 |
| LG-R05 | U | The DrawFile, Draw, ColourTrans, sprite, font and JPEG SWIs shall be answered inside the calling process, with no request to wimpd or any other process. | K07-R03 |
| LG-R06 | U | No state of these SWIs (font handles and cache, colours, output state, the shim's vectors and modules, the typed build's regions) shall be shared with another process. | K07-R23 |
| LG-R289 | S | While OS_ChangedBox is enabled, the sprite plotter shall take into its box the pixels of a sprite that output is switched to that differ from the sprite at the switch, when output leaves the sprite and when the box is read while output is still switched to it. A plot on the screen shall not change the box. | K07 5.1 |

### 5.2 The Draw module

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R10 | U | The Draw glue shall register Draw_ProcessPath to Draw_TransformPathFP (&40700 to &4070B), taking a SWI's offset from &40700 as its reason and an odd reason as the FP form. | K07 5.1 |
| LG-R11 | U | The Draw glue shall carry out every Draw SWI with the staged module's `draw_process_path()`, first turning the registers of a reason of 2 or more into Draw_ProcessPath's with the module's `draw_reason_regs()`. | K07-R01 |
| LG-R12 | E | When the module returns, the Draw glue shall set R0 to the module's R0, or return the module's error block. | K07 8.1 |
| LG-R13 | U | The Draw glue shall plot each span of a fill with `swix_vdu_hline()` in the graphics foreground colour. | K07 8.1 |
| LG-R14 | E | When the module makes a SWI, the Draw glue shall pass it to `swix_regs32()` and set the V flag from the error and the C flag from `swix_carry_now`. | K07 8.1 |
| LG-R15 | E | When the module calls OS_ReadVduVariables with a list of at most 64 variables that `swix_vdu_var()` all knows, the Draw glue shall answer it from `swix_vdu_var()`, in the picture's own terms. | K07 8.1 |
| LG-R16 | E | When OS_ChangedBox is called, the Draw glue shall disable the box with R0 = 0, enable it with 1, reset it to null (&7FFFFFFF, &7FFFFFFF, &80000000, &80000000) with 2 and only read it with any other value, and return in R0 the state before (disabled at first) and in R1 a block of five words: the state, then the box's left, bottom, right and top. | K07 5.1 |
| LG-R17 | E | When OS_RemoveCursors or OS_RestoreCursors is called, the Draw glue shall do nothing and return success. | K07 5.1 |
| LG-R18 | U | `ros_vdu_scratch()` shall give a static block of 64 words below 2 GB. | K07 13 |

### 5.3 Printing a Draw path

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R25 | S | While `swix_pdriver_vectors()` reports a page in progress, the Draw glue shall send a fill or stroke whose R7 is SPEC_FILL (1) or SPEC_FILLBYSUBPATHS (2), and whose R1 flags &06000000 are clear, to the page as a path. | K07-R02 |
| LG-R26 | U | The Draw glue shall give the page the even-odd rule when (R1 & 3) is 2, and the non-zero rule otherwise. | K07 8.2 |
| LG-R27 | E | When a printed stroke is thickened and its thickness is zero, the Draw glue shall clear the thicken and re-flatten flags and ask the page for its thinnest line. | K07 8.2 |
| LG-R28 | E | When a printed fill has no dash pattern, the Draw glue shall clear the flatten and re-flatten flags, so that its curves are kept. | K07 8.2 |
| LG-R29 | E | When a printed path is in the integer form and its flatness is 0 or more than 16, the Draw glue shall use 16. | K07 8.2 |
| LG-R30 | E | When a path is printed, the Draw glue shall first run the module with SPEC_COUNT to learn the size, and give up for a size below 8 bytes or above 64 MB. | K07 8.2 |
| LG-R31 | X | If the path's buffer cannot be allocated, or lies at or above 2 GB, then the Draw glue shall free it and give up. | K07 8.2 |
| LG-R32 | U | The Draw glue shall start the path's buffer, of the counted size plus 16 bytes, with the end marker {0, size − 8}. | K07 8.2 |
| LG-R33 | X | If any step of a printed path gives up or fails, then the Draw glue shall plot the path as spans instead. | K07-R02 |

### 5.4 DrawFile

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R40 | U | `swix_drawfile.c` shall register DrawFile_Render (&45540), DrawFile_BBox (&45541) and DrawFile_DeclareFonts (&45542), and call the module's `main_swi()` with the SWI's offset from &45540. | K07 5.2 |
| LG-R41 | X | If a DrawFile SWI is called while `swix_clean32` is 0, then it shall fail with error &1E6 "DrawFile's SWIs are for a 32-bit-clean program". | K07-R04 |
| LG-R42 | E | When a DrawFile SWI is first called in a 32-bit-clean program, `swix_drawfile.c` shall run `main_initialise()`, and shall run it again at the next call if it failed. | K07 8.3 |
| LG-R43 | E | When `main_swi()` succeeds, `swix_drawfile.c` shall copy all ten registers back; when it fails, it shall return its error with the registers unchanged. | K07 8.3 |
| LG-R44 | U | DrawFile_Render shall draw a diagram's objects with the program's own SWIs: Draw_Fill, Draw_Stroke, ColourTrans, Font_Paint, OS_SpriteOp and JPEG_PlotTransformed. | K07 8.3 |
| LG-R45 | E | When one object of a diagram fails, DrawFile_Render shall still draw the others and return the error. | K07-R06 |
| LG-R46 | E | When a diagram holds an object of type &100 or above, DrawFile shall offer it by Service_DrawObjectRender, and draw nothing for it when no handler claims it. | K07 8.3 |
| LG-R47 | U | DrawFile shall read its messages from `Resources:$.Resources.DrawFile.Messages`, which is `$ROSLIN_RES/Resources/DrawFile`. | K07 8.3 |
| LG-R48 | U | `drawfile.o` shall be one object whose defined symbols are all local, its SWIs registered by a constructor. | K07 11.2 |

### 5.5 The typed DrawFile calls

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R50 | E | When `drawfile_bbox()` is called, the typed build shall run DrawFile_BBox with no matrix and write the box x0, y0, x1, y1 in Draw units. | K07 5.3 |
| LG-R51 | U | The typed calls shall return 0 on success, and on failure -1 with the error's text copied into `err`, up to `n` bytes, when `err` is given and `n` is not 0. | K07 5.3 |
| LG-R52 | E | When `drawfile_paint()` is given a scale that is not greater than 0, it shall use 1. | K07 5.3 |
| LG-R53 | U | `drawfile_paint()` shall render with the matrix {scale × 65536, 0, 0, scale × 65536, x × 256, y × 256}. | K07 8.4 |
| LG-R54 | E | When the transformed box is empty, `drawfile_paint()` shall return 0 having drawn nothing. | K07 8.4 |
| LG-R55 | U | `drawfile_paint()` shall draw into a scratch screen of the box rounded out to pixels of 2 OS units plus one pixel all round, cleared to the key colour. | K07 8.4 |
| LG-R56 | X | If the VDU cannot give the scratch screen, then `drawfile_paint()` shall return -1 with "the diagram is too big to draw". | K07 8.4 |
| LG-R57 | U | `drawfile_paint()` shall make every pixel of the key colour transparent and composite the rest into the window with `wimp_paint_pixels()`, so that pixels the diagram does not cover are left unchanged. | K07-R05 |
| LG-R58 | E | When an object fails, `drawfile_paint()` shall still show what was drawn and return -1 with Render's error text. | K07-R06 |
| LG-R59 | X | If the drawn picture cannot be taken from the VDU or made transparent, then `drawfile_paint()` shall return -1 with an error. | K07 10 |
| LG-R60 | U | In the typed build, Draw_Fill and Draw_Stroke shall go to the Draw module as Draw_ProcessPath, with the handle table reset and the path, the matrix and, for a stroke, the line style and dash pattern given handles. | K07 8.4 |
| LG-R61 | U | In the typed build, OS_ServiceCall and PDriver_DeclareFont shall be ignored with success, and every other SWI that DrawFile makes shall go to `swix_regs()` with whole pointers. | K07 8.4 |
| LG-R62 | U | In the typed build, the Draw module's own SWIs shall be answered by its `ros_swi()`: OS_ChangedBox, OS_ReadVduVariables, OS_RemoveCursors and OS_RestoreCursors, and any other with error &1E6 "SWI &X is not on ROSLIN". | K07 8.4 |
| LG-R63 | U | In the typed build, a handle's top 4 bits shall name one of 16 regions and its low 28 bits an offset, region 0 being NULL, and a pointer no earlier region covers shall start a new region. | K07 7.4 |
| LG-R64 | X | If one Draw call needs more than 15 regions, then `ros_handle()` shall end the process. | K07 10 |
| LG-R65 | U | The typed build's DrawFile and oslcr64 units shall be compiled with `-Werror=pointer-to-int-cast` and `-Werror=int-to-pointer-cast`. | K07-R07 |
| LG-R66 | U | `drawfile-typed.o` shall export only `drawfile_bbox` and `drawfile_paint`. | K07 11.2 |

### 5.6 OS_SpriteOp

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R70 | E | When OS_SpriteOp is called with reason 36 in R0's low byte, `swix_sprite.c` shall pass it to `swix_pointer_shape()`. | K07 8.5 |
| LG-R71 | E | When OS_SpriteOp is called with any other reason, `swix_sprite.c` shall fill the VDU state with the current output's mode variables and the graphics window from VDU variables 128 to 131, or 0, 0, XWIND, YWIND for those it cannot read. | K07 8.5 |
| LG-R72 | U | `swix_sprite.c` shall run every other reason with the staged kernel's `ros_thunk_OS_SpriteOp()`, which passes it through SpriteV to SpriteExtend, and return all ten registers. | K07 8.5 |
| LG-R73 | E | When the kernel's code sets the V flag, OS_SpriteOp shall return the error block that R0 points to. | K07 8.5 |
| LG-R74a | E | When OS_SpriteOp is called with reason 14 or 16 while output is switched to a sprite's image, `swix_sprite_get()` shall make a sprite of that rectangle of it in the area at R1, replacing one of the same name, with the pixels as they are stored and the graphics background colour outside the graphics window. | K07 8.5 |
| LG-R74 | X | If OS_SpriteOp asks for GetSprite from the screen or a mask, ScreenSave, ScreenLoad, PaintCharScaled or tiling, then it shall fail with error &1E6 "OS_SpriteOp: operation is not on ROSLIN", naming the operation. | K07-R11 |
| LG-R75 | U | The VDU state shall give no system sprite area. | K07 7.3 |
| LG-R76 | E | When the program starts, `swix_sprite.c` shall call `vdu_sprite_init()` and start SpriteExtend with `swix_shim_module()`. | K07 8.15 |

### 5.7 Plotting a sprite

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R80 | S | While there is no canvas (no redraw and no target), the sprite plotter shall answer a plot reason with success and draw nothing. | K07-R08 |
| LG-R81 | X | If a plotted sprite's size word is below 44 bytes or above 64 MB, or the sprite reader refuses it, then the plot shall fail with error &700 "Bad sprite". | K07-R09 |
| LG-R82 | U | The sprite plotter shall take the action from R5 for reasons 28, 34, 49, 50, 52, 55 and 56 and from R3 for reason 48, and a translation table from R7 for reasons 52 and 56 only. | K07 8.6 |
| LG-R83 | E | When a sprite of 8 bits per pixel or less, with no palette, is plotted with a table that is neither 0 nor -1, the sprite plotter shall look each pixel up in the table, taking a wide entry (action bit 5) as &BBGGRR and a narrow one as a GCOL. | K07 8.6 |
| LG-R84 | U | When it reads a sprite's pixels from its header itself, the sprite plotter shall read only bytes inside the sprite, taking the left-hand wastage of a new-format sprite as 0. | K07 12 |
| LG-R85 | U | Unless the plot is a mask plot or action bit 3 is set, the sprite plotter shall make every pixel opaque. | K07 8.6 |
| LG-R86 | U | A mask plot (48, 49, 50, 55) shall paint the mask's shape, or a solid rectangle for a sprite with no mask, in the graphics background colour. | K07 8.6 |
| LG-R87 | U | Reasons 28 and 48 shall plot at the graphics cursor, 34 and 49 at R3, R4, and 50 and 52 at R3, R4 scaled by the block at R6 {xmul, ymul, xdiv, ydiv}, an R6 of 0 meaning 1:1. | K07 8.6 |
| LG-R88 | E | When a scale factor or divisor is 0, the sprite plotter shall draw nothing. | K07 8.6 |
| LG-R89 | U | An untransformed plot shall take the nearest source pixel, draw at least one pixel each way, blend each pixel by its alpha, and visit only pixels inside the clip. | K07 8.6 |
| LG-R90 | U | Reasons 55 and 56 shall take R6 as four destination corners in 1/256 OS unit when R3 bit 0 is set, and otherwise as a Draw matrix, and a source rectangle from R4 when R3 bit 1 is set and R4 is not 0. | K07 8.6 |
| LG-R91 | X | If a transformed plot's source rectangle has zero width or height, then it shall fail with error &714 "SpriteExtend: Source rectangle area zero". | K07 8.6 |
| LG-R92 | U | A transformed plot shall be drawn with Skia, mapping three corners, with nearest-pixel sampling, clipped to the graphics window. | K07 8.6 |
| LG-R93 | U | The sprite plotter shall always store: it shall ignore the GCOL action and dithering. | K07 15 |
| LG-R290 | U | Reasons 28, 34 and 52 shall plot a sprite of 16 million colours that has no mask and no alpha straight from its image, reading only the pixels that fall inside the clip. | K07 8.6 |

### 5.8 Output switched to a sprite

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R100 | E | When OS_SpriteOp 60 or 61 is called, the sprite plotter shall write back the target that output is leaving before it switches. | K07 8.7 |
| LG-R101 | E | When output is switched, the sprite plotter shall record the select value &200 plus the reason, the sprite and its area (0 for the screen), copy them into the VDU state and give `swix_modes_output()` the sprite's mode, or 0 for the screen. | K07 8.7 |
| LG-R102 | E | When output is switched, the sprite plotter shall return R0 the old select value (&23C when output was on the screen), R1 the old area, R2 the old sprite and R3 the previous save area. | K07 8.7 |
| LG-R103 | E | When output is switched, or GetSprite moves the sprite that output goes to, `swix_shim_output()` shall raise the output context id and send service &72, with R2 the select value, R3 the area and R4 the sprite (all 0 for the screen), to each recorded staged module until one claims it. | K07-R13 |
| LG-R104 | E | When output is switched to a sprite, the sprite plotter shall make it the target only if its rows and pixels lie inside the sprite, it lies inside the area's used size when it lies inside the area, it is not a type-8 sprite, and it has a mask when reason 61 asks for one. | K07-R10 |
| LG-R105 | X | If a sprite fails that check, or cannot be decoded, or the VDU refuses its picture, then nothing shall be drawn into it and nothing written back. | K07 8.7 |
| LG-R106 | E | When a sprite becomes the target, the sprite plotter shall build its palette ({0, &FFFFFF00} for a mask of one bit a pixel, a grey for each value for a mask of 2 to 8 bits a pixel, or the sprite's own for 8 bits per pixel or less), decode it again with that palette, and keep the copy. | K07 8.7 |
| LG-R107 | E | When a target is written back, the sprite plotter shall store only the pixels that differ from the copy kept at the switch. | K07-R10 |
| LG-R108 | U | At write-back the sprite plotter shall write no byte outside the target's rows as they were checked at the switch. | K07-R10 |
| LG-R109 | U | At write-back the sprite plotter shall store a mask pixel as solid for any non-zero value (in a mask of 2 to 8 bits a pixel, black as 0, a grey between as its own value, and white or any colour as solid), a palette pixel as the nearest entry by 2·dr² + 4·dg² + db², and a deep pixel in its mode's 4:4:4, 5:6:5, 1:5:5:5 or 32-bit form, with the RGB and alpha flags. | K07 8.7 |
| LG-R110 | S | While output is switched to a sprite's image whose rows have no left-hand wastage, OS_ReadVduVariables 148, 149, 6 and 7 shall give the image's address, row length and rows, through `swix_sprite_target_memory()`. | K07 8.7 |
| LG-R111 | U | The sprite plotter shall not use the save area's contents. | K07 15 |
| LG-R291 | S | While runarm32 runs an ARM program and output is switched to a sprite's image, the sprite plotter shall store the pixels changed so far in the sprite after each SWI (`swix_sprite_after_swi()`), and take what the program has written there into the picture before the next drawing. | K07 8.7 |
| LG-R292 | U | `swix_sprite_output_now()` shall give the select value (&23C for the screen), the area, the sprite and the save area of the present output. | K07 8.7 |

### 5.9 Wimp pool sprites

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R115 | U | `swix_pool_sprite_plot()` shall plot a pool sprite's pixels from `wimp_sprite_pixels()` for Wimp_SpriteOp 28, 34, 48, 49, 50 and 52 as section 5.7 says. | K07 8.8 |
| LG-R116 | U | `swix_pool_sprite_plot()` shall return 0 when it plots, 1 when there is no such sprite and 2 when there is no redraw. | K07 5.9 |
| LG-R117 | E | When the program loads, the sprite plotter shall set `swix_pool_sprite_plot_hook` to `swix_pool_sprite_plot()`. | K07 5.9 |

### 5.10 ColourTrans and the colour SWIs

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R120 | U | `swix_colourtrans.c` shall register the 36 ColourTrans SWIs at &40740 + n, in RISC OS's order, and answer each with BOX's module, passing all ten registers in and out. | K07-R12 |
| LG-R121 | E | When the program starts, `swix_colourtrans.c` shall start ColourTrans with `swix_shim_module()`. | K07 8.15 |
| LG-R122 | E | When OS_SetColour is called with R0 bit 7 set, it shall return R0 with bit 7 cleared and R1 the graphics foreground, or with bit 4 the background, as &BBGGRR00 shifted right by 8. | K07 5.5 |
| LG-R123 | E | When OS_SetColour is called with R0 bit 5 or 6 set, it shall do nothing and return success. | K07 5.5 |
| LG-R124 | E | When OS_SetColour is called otherwise, it shall set the graphics foreground, or with bit 4 the background, to colour number R1 with the action R0 bits 0 to 2. | K07 5.5 |
| LG-R125 | E | When OS_ReadPalette is called, it shall return in R2 and R3 &BBGGRR10 for logical colour R0 & 255: a grey ramp i × &01010100 above 8 bits per pixel, and the kernel's default palette otherwise. | K07 5.5 |
| LG-R126 | U | `swix_sprite_palette()` shall read up to n palette words of a sprite with ColourTrans_ReadPalette and R4 = 1, and return the count, or 0 when there is none. | K07 5.9 |
| LG-R127 | U | `swix_gcol_colour()` shall give the colour of a GCOL of the 256-colour palette, and `swix_default_colour()` the kernel's default palette colour for a depth. | K07 5.9 |

### 5.11 Font handles

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R135 | E | When Font_FindFont is called, the Font Manager shall read the font's name from `\F<name>` in the identifier, or from a bare name up to a space or backslash. | K07 8.9 |
| LG-R136 | U | The Font Manager shall look for a font's files in each absolute Linux directory of `Font$Path` in turn, then under `$ROSLIN_RES/Fonts`, and then among every other font that Font_ListFonts lists. | K07 5.6 |
| LG-R137 | U | The Font Manager shall load each font once per process, and keep a failure as well as a success. | K07 7.5 |
| LG-R138 | X | If a font is not found, then Font_FindFont shall fail with error &207 "Font 'name' not found". | K07 8.9 |
| LG-R139 | U | Font_FindFont shall take a resolution of 0 or less as 90 and a height of 0 or less as the width, and return R0 the handle and R4, R5 the resolutions used. | K07 8.9 |
| LG-R140 | E | When Font_FindFont names a font, sizes and resolutions that a handle already has, it shall return that handle and raise its use count. | K07-R14 |
| LG-R141 | E | When Font_FindFont makes a new handle, it shall take the first slot from 1 to 255 never used, failing that the first with no uses, and set its count to 1. | K07 8.9 |
| LG-R142 | X | If all 255 handles are in use, then Font_FindFont shall fail with error &202 "Too many fonts in use". | K07-R15 |
| LG-R143 | U | Font_FindFont shall make the font current. | K07 8.9 |
| LG-R144 | E | When Font_LoseFont is called, the Font Manager shall lower the handle's count, failing with &20D "Undefined font handle" if the handle has no uses. | K07 8.9 |
| LG-R145 | U | A handle whose count falls to 0 shall stay defined, so that drawing with it and finding the same font again still work, until a new font takes its slot. | K07 8.9 |
| LG-R146 | X | If a font SWI is given a handle that is not defined, then it shall fail with error &20D "Undefined font handle". | K07 10 |

### 5.12 Font definitions, metrics and colours

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R150 | E | When Font_ReadDefn is called, the Font Manager shall write the name ended by CR at R1 when R1 is not 0, and return R2 to R5 the sizes and resolutions, R6 = 0 and R7 the use count. | K07 5.6 |
| LG-R151 | U | Font_ReadInfo shall give the union of the characters' boxes, and Font_CharBBox one character's box, in OS units rounded outwards with R2 bit 4, otherwise in millipoints. | K07 5.6 |
| LG-R152 | X | If Font_ReadFontMetrics is given R7 not 0, then it shall fail with error &219 "Reserved field must be zero". | K07 10 |
| LG-R153 | U | Font_ReadFontMetrics shall write into each buffer only what the size it returns for that buffer covers, and return 0 for a table it does not write. | K07 5.6 |
| LG-R154 | U | Font_ReadFontMetrics shall give no kern pairs, returning R5 = 0. | K07 15 |
| LG-R155 | U | Font_CacheAddr shall return R0 = 341, R2 = 512 KB and R3 = 0; Font_ReadFontMax R0 = 512 KB and R1 to R5 = 0; Font_ReadScaleFactor 400, 400. | K07 5.6 |
| LG-R156 | U | Font_SetScaleFactor, Font_ReadThresholds, Font_SetThresholds and Font_SetFontMax shall do nothing and return success. | K07 5.6 |
| LG-R157 | U | Font_ConverttoOS shall divide R1 and R2 by 400, and Font_Converttopoints multiply them by 400. | K07 5.6 |
| LG-R158 | E | When Font_SetFontColours is called, the Font Manager shall make R0 current when it is a defined handle, and take R1 and R2 as logical colours, as Wimp colours, with R3 the offset. | K07 5.6 |
| LG-R159 | E | When Font_SetPalette is called, the Font Manager shall take R1 to R3 as Font_SetFontColours does and R4, R5 as the RGB colours, and with R6 = "True" (&65757254) make those logical colours stand for those RGB colours from then on. | K07 5.6 |
| LG-R160 | E | When Font_SetColourTable is called, the Font Manager shall make R0 current when it is a defined handle, and take R2 and R3 as the background and foreground and R4 as the offset, ignoring R1's table. | K07 5.6 |
| LG-R161 | U | Font_CurrentFont shall return the current font, logical colours and offset, and Font_CurrentRGB the current font, RGB colours and offset. | K07 5.6 |
| LG-R162 | U | The Font Manager shall start with foreground &00000000, background &FFFFFF00, logical colours 7 and 0 and offset 14. | K07 7.5 |
| LG-R293 | U | Font_FutureFont and Font_FutureRGB shall return the font, colours and offset that held where the last Font_StringWidth, Font_StringBBox or Font_ScanString ended. After Font_FindCaret, or a Font_ScanString that finds a caret, they shall be the current ones, and a call that makes a font current shall make it the future one too. | K07 15 |

### 5.13 Measuring strings

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R165 | U | A walk shall end at a byte 0, 10 or 13, or at the length when one is given. | K07 8.10 |
| LG-R166 | U | With a length, a walk shall read no byte past it, ending at the first byte of a control sequence that the length cuts short. | K07-R17 |
| LG-R167 | U | A walk shall advance a printable character by its IntMetrics width × xsize / 16 millipoints, plus a kern pair when kerning is asked for, plus the letter extras and, for a space, the space extras. | K07 8.10 |
| LG-R168 | U | A walk shall obey control codes 9 and 11 (move by 24 bits), 17 (a Wimp colour, bit 7 the background), 18, 19, 21 (a comment), 25 (underline), 26 (font), and skip 27 and 28 (word-aligned matrices of 16 and 24 bytes). | K07 8.10 |
| LG-R169 | E | When Font_StringWidth is called, the Font Manager shall take R5 as a length only from 0 to &FFFFFF and R4 as a split character only from 0 to 255. | K07 8.11 |
| LG-R170 | E | When a limit stops a measure and a split character was passed, the Font Manager shall return the state at the last split character, with R1 its address in the string. | K07 8.11 |
| LG-R171 | U | Font_FindCaret and Font_FindCaretJ shall put the caret before the first character whose middle lies beyond x, ignoring y and the justification offsets. | K07 8.11 |
| LG-R172 | U | Font_ScanString shall obey flag bits 5 (block), 7 (length in R7), 8 (font in R0), 9 (kerning), 17 (caret), 18 (box into block words 5 to 8) and 20 (split count into R7). | K07 8.11 |
| LG-R173 | U | Font_StringBBox shall return the union of the printed characters' boxes in millipoints. | K07 5.6 |
| LG-R174 | X | If a string pointer is 0, then Font_StringWidth, Font_StringBBox, Font_FindCaret, Font_ScanString and Font_Paint shall fail with error &20E "Bad string". | K07 10 |

### 5.14 Font_Paint

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R180 | U | Font_Paint shall obey R2 bits 1 (rub-out), 4 (OS units, × 400), 5 (block at R5), 6 (matrix at R6), 7 (length in R7), 8 (font in R0) and 9 (kerning). | K07 8.10 |
| LG-R181 | U | Font_Paint shall draw into the buffer while Font_SwitchOutputToBuffer is active, otherwise into the printed page's canvas while a page is printed and output is not redirected, otherwise into the redraw's canvas, clipped to the graphics window. | K07 8.10 |
| LG-R182 | S | While drawing on the screen, Font_Paint shall draw glyphs anti-aliased, at subpixel positions, with no hinting. | K07-R16 |
| LG-R183 | S | While drawing on a printed page, Font_Paint shall draw each run as text, with Latin-1 given as UTF-8, so that the PDF's text can be selected. | K07-R16 |
| LG-R184 | U | Font_Paint shall apply the matrix at R6 to screen and page output, with its translation in the units of R3 and R4. | K07 8.10 |
| LG-R185 | E | When R2 bit 1 is set, Font_Paint shall fill the rub-out box in the background colour: the block's words 4 to 7 with bit 5, otherwise the box between the graphics cursor's last two points. | K07 8.10 |
| LG-R186 | U | Font_Paint shall draw a code 25 underline under every character, spaces included, in the foreground colour, on the screen and on a page. | K07 8.10 |
| LG-R187 | E | When the text went to the screen or a page, Font_Paint shall move the graphics cursor to its end point in OS units. | K07 8.10 |
| LG-R188 | S | While there is no buffer and no canvas, Font_Paint shall draw nothing, leave the cursor alone and return success. | K07 10 |

### 5.15 Output to a buffer

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R200 | E | When Font_SwitchOutputToBuffer is called with R1 not -1, the Font Manager shall take R1 = 8 to count only, 0 to return to the screen and any other value as the buffer, with R0 the new flags. | K07 8.11 |
| LG-R201 | U | Font_SwitchOutputToBuffer shall return R0 the old flags and R1 the old buffer, or the size counted. | K07 8.11 |
| LG-R202 | U | In a buffer, each run of one font and colour shall be one Draw path object {2, size, box, fill &BBGGRR00, outline -1, width 0, style 0}, then the path, then 0. | K07 7.8 |
| LG-R203 | U | The Font Manager shall convert outlines to Draw units (× 0.64, y up) and raise quadratic curves to cubics. | K07 8.10 |
| LG-R204 | X | If a write would leave less than 8 bytes free after the buffer's end marker, then the Font Manager shall drop it without an error. | K07 8.11 |
| LG-R205 | U | The Font Manager shall not apply the R6 matrix, nor write underlines, to a buffer. | K07 15 |

### 5.16 Font_ListFonts and Font_DecodeMenu

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R215 | U | Font_ListFonts shall list every installed font once by its RISC OS name: the outline fonts, and the TrueType and OpenType faces, of `Font$Path`, `ROSAPPS_FONTS`, `Choices/Fonts` in Home and `$ROSLIN_RES/Fonts` (docs/FONT-LISTS.md). | K07-R18 |
| LG-R216 | U | Font_ListFonts with R2 bit 22 shall list the files in `Fonts/Encodings`, each named up to its first comma. | K07 8.12 |
| LG-R217 | U | Font_ListFonts shall keep at most 4096 names of up to 63 characters, sorted; it shall read the fonts again when a list or a menu starts, and the encodings only when fonts were listed last. | K07-R18 |
| LG-R218 | E | When Font_ListFonts lists names, it shall take the low 16 bits of R2 as the counter, return it raised by one with the flags, and -1 when there are no more. | K07 5.6 |
| LG-R219 | E | When neither R2 bit 16 nor 17 is set, Font_ListFonts shall write the identifier into 40 bytes at R1, ended by 0 or, with bit 18, CR. | K07 5.6 |
| LG-R220 | E | When R2 bit 16 or 17 is set, Font_ListFonts shall write the identifier at R1 within R3 bytes, or the name at R4 within R5 bytes. | K07 5.6 |
| LG-R221 | E | When R2 bit 19 is set and R1 or R4 is 0, Font_ListFonts shall return in R3 and R5 the sizes the menu and its text need. | K07 8.12 |
| LG-R222 | X | If R3 or R5 is smaller than the menu or its text needs, then Font_ListFonts shall write nothing and fail with error &1E4 "Buffer overflow". | K07 8.12 |
| LG-R223 | U | Font_ListFonts shall write no byte past the sizes it returns in R3 and R5. | K07 12 |
| LG-R224 | E | When it makes a menu, Font_ListFonts shall write a root of families, each with a submenu of its styles ("(Regular)" for none) when it has one, titled "Font" or "Encoding", with "System font" first under bit 20, and one empty item when there are no names. | K07 8.12 |
| LG-R225 | U | Font_ListFonts shall tick the font that R6 names, ended by CR, LF or a backslash, or the System font when R6 is 1. | K07 8.12 |
| LG-R226 | E | When Font_DecodeMenu is called, the Font Manager shall return `\F` (or `\E` with R0 bit 0) and Family.Style, taking the submenu's first style when none is chosen and adding nothing for "(Regular)". | K07 8.12 |
| LG-R227 | U | Font_DecodeMenu shall return an empty answer for the System font or no selection, R2 the selections left over and R4 the answer's length plus 1, or 0 when it is empty. | K07 8.12 |
| LG-R228 | E | When R3 is 0, Font_DecodeMenu shall write nothing and only return the length. | K07 8.12 |

### 5.17 The Wimp SWIs that draw text

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R235 | E | When Wimp_RedrawWindow or Wimp_GetRectangle succeeds, the Font Manager shall record the work-area origin x = b[1] − b[5] and y = b[4] − b[6] from the block. | K07 5.7 |
| LG-R236 | S | While there is no redraw picture, Wimp_PlotIcon and Wimp_TextOp 2 shall draw nothing and return success. | K07 8.14 |
| LG-R237 | U | Wimp_PlotIcon shall offset the icon's box by the work-area origin, fill a filled icon in its background colour (its foreground with flag &200000), and border a bordered icon with a 2-unit line in its foreground colour. | K07 8.14 |
| LG-R238 | U | Wimp_PlotIcon shall plot a sprite-only icon's sprite, or the sprite named by an `S` command in a text and sprite icon's indirected validation string, with SpriteOp 52 and R5 = 8, at the left, right or middle and the bottom, top or middle that RISC OS 5.30's Wimp gives for the text, sprite, H (8), V (&10) and R (&200) flags. | K07 8.14 |
| LG-R239 | U | Wimp_PlotIcon shall take an `S` command's sprite from the window's sprite area, or the Wimp pool when the window has none; an indirected sprite-only icon's from its data; and another's by name from the pool. | K07 8.14 |
| LG-R240 | U | Wimp_PlotIcon shall read at most 255 bytes of indirected text, 12 of direct text, 12 of a sprite name, and look for an `S` command only in a validation string's first 200 bytes. | K07 12 |
| LG-R241 | U | Wimp_PlotIcon shall draw text in Homerton.Medium at 12 point, placed by the same table: from x0 + 4, up to x1 − 4, centred, or 6 past the width of a sprite at x0; on a baseline 9 below the middle, at y0 + 6 or at y1 − 28; in its foreground colour, or in its background colour when it is filled and has flag &200000. | K07 8.14 |
| LG-R242 | E | When Wimp_SetFontColours is called, the Font Manager shall take R1 and R2 as background and foreground Wimp colours, with offset 14. | K07 5.7 |
| LG-R243 | U | Wimp_TextOp shall set the colours with reason 0, return the width in OS units of R2 characters (all when R2 ≤ 0) with reason 1, and paint with reason 2 at R4, R5, taken from the work area's origin with R0 bit 29, right-justified to R4 with bit 31, lowered by half of what the desktop font's top has over 28 OS units with bit 30, and by half of that top with bit 28. | K07 5.7 |
| LG-R244 | U | `font_icon()` shall map a program's font handle to wimpd's with `wimp_font_find()`, or give 0 when there is none. | K07 5.9 |
| LG-R245 | U | `work_origin()` shall set the origin that Wimp_PlotIcon uses and return the old one. | K07 5.9 |
| LG-R294 | E | When Wimp_SetColour is called, the Font Manager shall take its colour as Wimp_TextOp's foreground, or as its background with R0 bit 7. | K07 5.7 |

### 5.18 JPEG

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R255 | U | `swix_jpeg.c` shall register JPEG_Info to JPEG_PDriverIntercept (&49980 to &49986), each a thunk to the staged `jpeg.c`. | K07 5.8 |
| LG-R256 | E | When a JPEG SWI is first called, `swix_jpeg.c` shall set SpriteExtend's private word if it is 0 and run `sx_jpeg_start()`, and run it again at the next call if it failed. | K07 8.13 |
| LG-R257 | U | The JPEG code's RMA claims shall come from the program's heap through `sx_jpeg_claim()` and `sx_jpeg_free()`. | K07 5.8 |
| LG-R258 | S | While there is no canvas, a JPEG plot shall draw nothing and return success. | K07 8.13 |
| LG-R259 | E | When a scale factor or the JPEG's size is 0, or the output size is not from 1 to &7FFFFFFF each way, a JPEG plot shall return at once with success. | K07 8.13 |
| LG-R260 | X | If the decoder does not give a 32 bits per pixel picture, then the plot shall fail with error &721 "JPEG format is not supported for this plot on ROSLIN". | K07 8.13 |
| LG-R261 | U | A JPEG plot shall visit only the output rows and columns inside the clip, take the nearest source pixel, and write it opaque with blue and red swapped. | K07-R21 |
| LG-R262 | U | The memory that decoding one JPEG claims shall not exceed 1 GB in all in one process, whatever size its header gives. | K07-R20 |
| LG-R263 | X | If libjpeg's large blocks would pass 1 GB in all, then it shall be told there is no memory. | K07-R20 |
| LG-R264 | X | If libjpeg asks for a backing store, then the process shall print an error and end. | K07 8.13 |
| LG-R265 | U | OS_ValidateAddress shall report a range invalid when `mincore()` gives ENOMEM for any of its pages, so that the reader of an in-memory JPEG stays inside mapped memory. | K07 8.13 |

### 5.19 The shim and errors

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R270 | U | `ros_error()` shall format an error into the next of 4 static blocks, used in turn, and the typed build shall have 4 of its own. | K07 10 |
| LG-R271 | U | The shim's RMA shall be the program's heap, each claim zeroed and 8 bytes longer than asked. | K07 5.9 |
| LG-R272 | X | If a staged module makes a 17th vector claim, then the shim shall fail it with error &1E6 "No room for a vector's claim". | K07 10 |
| LG-R273 | X | If a vector release names no claim, then the shim shall fail it with error &1A1 "Bad vector release". | K07 10 |
| LG-R274 | U | The shim shall call a vector's claims newest first, stopping at the first that claims the call. | K07 5.9 |
| LG-R275 | U | `swix_shim_module()` shall record up to 8 modules for service calls and call the module's init. | K07 13 |
| LG-R276 | X | If a staged module's start fails, then the shim shall print `swix: <title> did not start: <message>` on standard error and leave it registered. | K07 10 |
| LG-R277 | U | `ros_call()` shall call a program's address of &10000 or more as a C function with a block of R0 to R15 and the PSR, and ignore a lower one. | K07 12 |

### 5.20 Staging and build

| id | pat. | requirement | trace |
|---|---|---|---|
| LG-R285 | X | If a staging script does not find a text it cuts or replaces exactly the expected number of times, then it shall stop with an error. | K07-R22 |
| LG-R286 | U | A staging script shall rewrite a file only when its bytes change. | K07 11.1 |
| LG-R287 | X | If ROOL's DrawFile units are not exactly the expected set, BOX's only patch is not `callback-varargs.patch` or does not apply, or oslcr has too few files, pointer fields or register casts, then `tools/drawfile-stage.py` shall stop. | K07 11.1 |
| LG-R288 | U | `tools/mod-stage.py` shall rename exactly 4 RMA claims and 7 frees in `jpeg.c` to `sx_jpeg_claim()` and `sx_jpeg_free()`. | K07 11.1 |

## 6. Interfaces

K07 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| the Draw SWIs and the three OS SWIs | K07 5.1 |
| the DrawFile SWIs | K07 5.2 |
| `drawfile_bbox()`, `drawfile_paint()` | K07 5.3, `libriscos/riscos_drawfile.h` |
| OS_SpriteOp | K07 5.4 |
| ColourTrans, OS_SetColour, OS_ReadPalette | K07 5.5 |
| the Font Manager and Font_ListFonts | K07 5.6 |
| the Wimp SWIs that draw text | K07 5.7 |
| the JPEG SWIs | K07 5.8 |
| the hooks other parts of libriscos call | K07 5.9 |
| the link sets | K07 5.10, 11 |
| what it needs: the dispatcher, the canvas, mode variables, font and sprite readers, the printed page, the Wimp client | K07 6 |
| the canvas, the shim's types, font, sprite and list state, path buffers | K07 7 |
| errors | K07 10 |

## 7. Verification

The suites are in `tests/suites.tab` (K07 14).

| test | requirements |
|---|---|
| `rosapps-drawmod` (`tests/drawtest.c`) | LG-R05, LG-R10, LG-R11, LG-R13 |
| `stage4-drawfile`, part drawfile (`tests/dftest.c`) | LG-R05, LG-R11, LG-R40, LG-R44, LG-R45 |
| `stage4-drawfile`, part drawfile-typed (`tests/stage4test.cpp`) | LG-R50, LG-R51, LG-R53, LG-R57, LG-R58, LG-R65 |
| `rosapps-ct` (`tests/libtest.c`) | LG-R120, LG-R124 |
| `rosapps-font` (`tests/libtest.c`) | LG-R138, LG-R139, LG-R166, LG-R182, LG-R184, LG-R186, LG-R200, LG-R202, LG-R203 |
| `rosapps-sprite` (`tests/libtest.c`) | LG-R72, LG-R83, LG-R86, LG-R87, LG-R92, LG-R103, LG-R104, LG-R106, LG-R107 |
| `rosapps-tplfont` (`tests/tplfont.c`) | LG-R140, LG-R150, LG-R244 |
| `rosapps-draw`, `rosapps-drawtools` (RISC OS's !Draw) | LG-R05, LG-R152, LG-R182, LG-R186, LG-R202, LG-R261 |
| `rosapps-dao` (`tests/daotest.c`) | LG-R236 to LG-R241 |
| the staging scripts, at every build | LG-R285 to LG-R288 |

`dftest` needs memory below 2 GB, so it is skipped on the Mac host; the
typed part runs there too.

Tests we want:

- a DrawFile SWI in a program that is not 32-bit clean (LG-R41);
- a Draw fill and a zero-thickness stroke while a page is printed, and
  one that falls back to spans (LG-R25 to LG-R33);
- a plot outside a redraw, a sprite whose size word is 40 and one of
  65 MB, and each of the five reasons that are not done (LG-R74, LG-R80,
  LG-R81);
- output switched to a sprite that is then deleted or moved before the
  switch back (LG-R108);
- a new-format sprite whose left-bit word is not 0, plotted through a
  table (LG-R84);
- the 256th Font_FindFont, and a lost handle used again (LG-R142,
  LG-R145);
- Font_ReadFontMetrics on fonts with and without x and y offset tables
  (LG-R153);
- Font_StringWidth with a split character inside a comment or matrix
  (LG-R170);
- Font_ListFonts with no fonts, and with buffers one byte short
  (LG-R222, LG-R223);
- a JPEG whose header claims 65535 by 65535 pixels (LG-R262);
- a JPEG plot at a huge scale, timed (LG-R261);
- `drawfile_paint()` of a diagram too big for the scratch screen
  (LG-R56).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| LG-R262 | The 1 GB cap is only on libjpeg's own large pool (`jpeg_get_large()` in `swix_jpeg.c`). The staged `jpeg.c` (BOX's `modules/spriteextend/jpeg.c`, which `tools/mod-stage.py` does not change here) claims its own planes with plain `calloc()`: `decode()` one plane of about width × height bytes per component, and `build()` its output rows of about width × height × 4 bytes. A JPEG of a few hundred bytes whose header says 65535 by 65535, dropped into !Draw or held in a Draw file, asks for about 12 GB of planes and 17 GB of rows; with overcommit the claims succeed and the decode then touches them, so the process is killed for want of memory rather than refused. |
| LG-R108 | `write_back()` in `swix_spriteplot.cpp` reads the target's header again at the switch back (`geometry()`) and writes with it, but `writable()` is checked only at the switch to the sprite. If the program deletes or moves the target meanwhile (OS_SpriteOp 25 on it, or a flex block moving), another sprite's header, or free space, now lies at that address, and the changed pixels of a picture of the old sprite's size are written with that header's image offset and row length, which can lie past the area. |
| LG-R84 | `decode()` in `swix_spriteplot.cpp`, on the path that looks pixels up in a table, takes the left-bit word from the header as it is, where the sprite reader takes it as 0 for a new-format sprite. A new-format sprite of 8 bits per pixel or less with a non-zero left-bit word, plotted with a table, gets its pixels shifted, and the last pixel of the last row reads up to a word past the image, which may be past the sprite. |
| LG-R153 | `f_readfontmetrics()` in `swix_fontmgr.cpp` writes 1024 bytes of x offsets into R2's buffer whenever R2 is not 0, but returns R2 = 0 when the font has no x offsets (flags bit 1); and it zeroes 1024 bytes at R3 when the file has y offsets (flags bit 2 clear), yet always returns R3 = 0. A program that sizes its buffers from a first call (R1 to R5 = 0) and passes a buffer of the size returned, such as `malloc(0)`, has 1 KB written past it. |
| LG-R170 | `measure()` in `swix_fontmgr.cpp` finds the last split character's address by counting split bytes from the string's start, skipping the parameters of codes 9, 11, 17, 18, 19, 25 and 26 but not those of 21 (a comment), 27 or 28 (matrices). A string with a space inside a comment or a matrix's bytes, measured with split character 32 and a limit, returns in R1 an address before the true split. |
| LG-R223 | `menu_sizes()` in `swix_font.c` counts 0 bytes of text when there are no fonts and no "System font", but `ft_list_fonts()` then writes the empty item's terminating 0 at R4: one byte past a text buffer of the size returned. |
| LG-R59 | `drawfile_paint()` in `drawfile_typed.c` returns 0 (or Render's error) having shown nothing when `swix_vdu_end_hook()` fails or the transparent copy cannot be allocated: a diagram the VDU accepted but whose copy (width × height × 4 bytes) does not fit is reported as drawn. |

## 9. Known limitations

K07 15 lists them. Those that bear on these requirements:

- OS_SpriteOp has no system sprite area, and five reasons give errors
  (LG-R74, LG-R75).
- Sprite plots ignore the GCOL action and dithering, and scale by the
  nearest pixel (LG-R89, LG-R93).
- The save area of SpriteOp 60 and 61 is not used, and a type-8 sprite
  cannot be a target (LG-R104, LG-R111).
- OS_SetColour ignores patterns and the text colour (LG-R123).
- OS_ChangedBox does not record plots on the screen; the cursor SWIs do
  nothing (LG-R17, LG-R289).
- The Font Manager has no Font_MakeBitmap, no kern pairs from
  Font_ReadFontMetrics, only each font's own encoding and no right-to-left
  text (LG-R154).
- Font_FindCaret ignores y and Font_FindCaretJ the justification offsets
  (LG-R171).
- The R6 matrix and underlines do not reach a buffer (LG-R205).
- Font_ListFonts does not test R2 bit 21 (LG-R225).
- Wimp_TextOp stores its background colour but does not use it
  (LG-R243).
- JPEG plots support only a 32 bits per pixel decoded picture (LG-R260).
- Objects of type &100 and above are not drawn; in the typed build
  OS_ServiceCall and PDriver_DeclareFont are ignored and Draw fills are
  never printed as paths (LG-R46, LG-R61).
- A diagram pixel that is exactly the key colour is shown as transparent
  by `drawfile_paint()` (LG-R57).
- Pointers from the program are trusted as RISC OS trusts them, so a bad
  pointer, sprite area or buffer damages only the program itself
  (HLD-R04).

## 10. Related documents

- [K07](../../../ROSLINSPEC/key/K07-swi-graphics.md): the design.
- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md): the dispatcher and the 32-bit-clean process.
- [K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md): the VDU, the canvas and Font_Caret.
- [K08](../../../ROSLINSPEC/key/K08-swi-system.md): mode variables, the pointer shape, FileSwitch and MessageTrans.
- [K10](../../../ROSLINSPEC/key/K10-gfx-look.md): font files and sprite decoding.
- [K19](../../../ROSLINSPEC/key/K19-printing.md): the printed page.
- [K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md): the Wimp client, paint functions and the pool.
- [K20](../../../ROSLINSPEC/key/K20-build-test.md): the Makefile and the suites.
- [The high-level design](../../../ROSLINSPEC/01-high-level-design.md): the HLD decisions.

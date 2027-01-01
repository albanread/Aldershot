# K06 The Wimp and VDU on RISC OS blocks

This component is the part of libriscos that lets a program written for RISC OS's Wimp run on ROSLIN unchanged. It answers the Wimp's SWIs with RISC OS's own register conventions and with memory [blocks](../glossary.md#b) at RISC OS's byte offsets. It turns each call into the [typed calls](../glossary.md#t) of the [Wimp client](K03-libriscos-wimp.md) and converts the results back. It also gives a program a [VDU](../glossary.md#v) to draw its own windows with, and it contains the VDU drivers that turn a VDU stream into pixels.

## 1. Purpose

This document specifies how ROSLIN accepts the Wimp and VDU calls of programs that were written for RISC OS. It describes the translation of window, icon, menu, template and message blocks, the redraw loop in which a program draws its work area, the VDU drivers that draw that work area, and the answers to the screen mode questions that such programs ask.

The reader is assumed to know Linux and C. Terms that come from RISC OS are explained where they first appear or are linked to the [glossary](../glossary.md).

## 2. Scope and context

The component has three parts:

- **The Wimp on blocks.** `libriscos/swix_wimp.c` holds the handlers, each named `wb_` and a Wimp SWI name, such as `wb_create_window()`. A handler reads a RISC OS block, calls the typed calls of `libriscos/riscos_wimp.h`, and writes the results back into the block and the registers.
- **The default VDU for redraws.** `libriscos/swix_vdu.cpp` collects a program's VDU output, `OS_Plot` calls and colour calls during a redraw into a private picture of the window's visible area. It paints the picture into the window when the redraw ends. Outside a redraw it sends VDU text to standard output.
- **The VDU drivers and the mode variables.** `apps/graphtask/vdu.h`, `apps/graphtask/vdu.cpp` and `apps/graphtask/vduplot.cpp` are the drivers. They follow the RISC OS 5 kernel's own drivers. `libriscos/swix_modes.c` answers `OS_ReadModeVariable` for numbered modes, for sprite mode words and for the current output.

The SWI dispatch itself, `Wimp_Poll`, the X bit and the 32-bit-clean process belong to [the SWI layer](K05-swi-layer.md). The drawing SWIs (Draw, sprites, fonts, ColourTrans and JPEG) belong to [the graphics SWIs](K07-swi-graphics.md). Those SWIs draw into the same picture through the interfaces in [section 5](#5-interfaces-provided).

```mermaid
flowchart TD
    Cprog["RISC OS C program"]
    Basic["BBC BASIC"]
    Mojo["Mojo program"]
    Swix["SWI dispatch, swix.c"]
    Wb["Wimp on blocks, swix_wimp.c"]
    Vdu["Default VDU, swix_vdu.cpp"]
    Drv["VDU drivers, apps/graphtask"]
    Modes["Mode variables, swix_modes.c"]
    Gfx["Graphics SWIs"]
    Typed["Typed Wimp calls, riscos_wimp.h"]
    Wimpd["wimpd"]
    Gt["GraphTask"]
    Cprog --> Swix
    Basic --> Swix
    Mojo --> Wb
    Swix --> Wb
    Swix --> Vdu
    Swix --> Modes
    Wb --> Typed
    Wb -- "redraw hooks" --> Vdu
    Gfx -- "canvas and target" --> Vdu
    Vdu --> Drv
    Typed --> Wimpd
    Vdu -- "raw VDU stream" --> Gt
    Gt --> Drv
```

Three kinds of program reach the handlers. RISC OS's own C programs call `_swix()` or `_kernel_swi()`, which reach `libriscos/swix.c`'s table. BBC BASIC reaches the same table through its SWI bridge (`apps/basic/swi_bridge.c`), described in [BBC BASIC](K15-bbc-basic.md). Mojo programs call the same `wb_*` functions from their own table in `apps/mojo/mojo_swis.c`.

## 3. Responsibilities

The component does these things:

- It answers the Wimp's window, icon, redraw, caret, pointer, message, menu and template SWIs on RISC OS blocks at RISC OS offsets.
- It turns the 32-bit addresses found in blocks (indirected text, validation strings, titles, sprite areas, menu blocks) into host pointers with `swix_bp()`, and turns host pointers back into 32-bit words with `swix_addr()`.
- It remembers each icon's flags and data words as the program gave them, and each window's first 88 bytes, so that `Wimp_GetIconState` and `Wimp_GetWindowInfo` return the program's own addresses.
- It gives indirected icon and title buffers to the typed layer, so that typing goes into the program's own memory and changes to those buffers are read again.
- It adjusts window flags as RISC OS 5.30's Wimp does.
- It filters delivered messages by the task's message list.
- It runs the program's redraw loop: it begins a picture at `Wimp_RedrawWindow`, gives one rectangle, and ends and paints the picture at `Wimp_GetRectangle` or at the next poll.
- It builds the typed layer's menu trees from RISC OS menu blocks, including submenus made late, dialogue boxes used as menus and writable items.
- It reads template files and relocates their indirected data into the program's workspace.
- It fixes up each poll block after `Wimp_Poll`: RAMFetch buffer addresses, file names and submenu addresses.
- It provides the default VDU for a C program's redraws, with a 256-entry palette of exact colours and a true-colour layer for sprites and fonts.
- It redirects VDU output into a sprite for `OS_SpriteOp` 60 and 61.
- It sends VDU output written outside a redraw to standard output, or passes the whole stream to [GraphTask](../minor/M06-graphtask.md).
- It answers `OS_ReadVduVariables`, `OS_ReadModeVariable` and `OS_Byte` 117 with the values of the picture being drawn.
- It implements the VDU drivers: numbered modes of up to 256 colours, text windows, the soft font, GCOL actions, colour patterns, every PLOT group from 0 to 25, VDU 5 text and two screen banks.

## 4. Requirements

| Id | Requirement | Traces to |
|---|---|---|
| K06-R01 | Each Wimp SWI handler shall read and write its block at RISC OS's byte offsets and shall perform the call through the typed Wimp calls. | HLD-R14 |
| K06-R02 | The register layer shall keep only the state that the typed layer cannot hold: icons' original flags and data words, windows' first 88 bytes, menu block addresses, RAMFetch buffer addresses, the windows whose last redraw the screen's edge cut, the open template file and the message list. | HLD-R14 |
| K06-R03 | `Wimp_GetIconState` and `Wimp_GetWindowInfo` shall return the icon data words and font handles that the program supplied, together with the live box and flags. | HLD-R14 |
| K06-R04 | Every 32-bit address read from a block shall be turned into a host pointer with `swix_bp()` before it is used. | HLD-R15 |
| K06-R05 | Window flags shall be adjusted by the rules of RISC OS 5.30's Wimp, so that old-style flags give the same furniture as on RISC OS. | HLD-R14 |
| K06-R06 | A task whose message list is not empty (R3 of Wimp_Initialise neither 0 nor -1) shall receive only the listed messages of reasons 17 and 18, and Message_Quit in every case. | HLD-R14 |
| K06-R07 | `Wimp_RedrawWindow` shall give the program exactly one rectangle, the visible area, when the last event was a redraw request for that window and the begin hook accepts it. | HLD-R08 |
| K06-R08 | A redraw that the program leaves open shall be ended and painted at the program's next `Wimp_Poll`. | HLD-R08 |
| K06-R09 | The default VDU shall clear the picture to the work area's colour before the program draws. | HLD-R08 |
| K06-R10 | The default VDU shall show each colour the program asks for exactly, until 253 colours are in use, and shall then flatten the picture and continue. | HLD-R08 |
| K06-R11 | Sprites, fonts and JPEG images drawn during a redraw shall appear over earlier VDU drawing and under later VDU drawing. | HLD-R08 |
| K06-R12 | GCOL actions 3 and 4 on the graphics foreground shall EOR or invert the true colours already in the picture. | HLD-R08 |
| K06-R13 | Output redirected to a sprite shall save the redraw's state and restore it when output returns to the screen. | HLD-R08 |
| K06-R14 | VDU output written outside a redraw shall go raw to standard output when `ROSLIN_TARGET` is `graphtask`, and shall otherwise go to standard output as printable text and newlines. | HLD-R01 |
| K06-R15 | Wimp_LoadTemplate shall reject a template whose offset, size or icon count does not fit the file. | HLD-R04 |
| K06-R16 | Wimp_LoadTemplate shall copy each indirected item into the workspace, store its new address, and replace font numbers with Font Manager handles when the program passes a reference count array. | HLD-R14 |
| K06-R17 | The menu builder shall follow at most 8 levels of submenu below the top menu and make at most 256 nodes, shall reuse the node of a block it has already seen, and shall not dereference a submenu word of &8000 or below. | HLD-R04 |
| K06-R18 | A Message_MenuWarning delivered to the program shall carry the program's own submenu block address at offset 20. | HLD-R14 |
| K06-R19 | A RAMTransmit, and a RAMFetch that comes back unanswered, shall carry the program's own buffer address at offset 20. | HLD-R14 |
| K06-R20 | A message that names a file shall reach the program with the name as a RISC OS name. | HLD-R26 |
| K06-R21 | `Wimp_TransferBlock` shall send only memory of the calling task. | HLD-R02 |
| K06-R22 | The VDU drivers shall produce the same screen memory as RISC OS 5.30 for the VDU stream cases of `tests/vdu-compare.py`. | HLD-R14 |
| K06-R23 | Drawing in the screen bank that is not shown shall not change what is shown until that bank is shown. | none |
| K06-R24 | `OS_ReadModeVariable` shall answer for modes 0 to 53, for sprite mode words and for mode -1, and shall set the C flag for a variable it does not know. | HLD-R14 |
| K06-R25 | Picture and sprite target sizes shall be limited to 8192 by 8192 pixels. | HLD-R04 |
| K06-R26 | The menu builder shall follow a submenu word, and read an indirected title or item text, only where the bytes are readable memory, as `swix_readable()` finds by writing them to a pipe. | HLD-R04 |

## 5. Interfaces provided

### 5.1 Wimp SWIs on blocks

SWI numbers are hexadecimal. "R1" means the value in register 1 on entry. Offsets are bytes from the start of the block.

| SWI | Number | Behaviour |
|---|---|---|
| Wimp_Initialise | &400C0 | R0 is the Wimp version the task knows. It is kept, and is 500 by default. R2 is the task name, ending at any control character, at most 63 characters, or "Task" if R2 is 0. R3 is the message list, and 0 or -1 means all messages. A task that knows version 300 or later and gives a non-empty list receives only the listed messages. On exit R0 is 500 and R1 is the task handle. |
| Wimp_CloseDown | &400DD | Closes the task and clears the remembered icons and window blocks. |
| Wimp_CreateWindow | &400C1 | Creates a window from the block at R1 (see [section 7.1](#71-the-window-block)). It creates and remembers at most 256 icons. Each icon has the number of its place in the block: one that the block has as deleted is made and then hidden, so that the icons after it keep their numbers. R0 is the new handle. |
| Wimp_CreateIcon | &400C2 | R1 is the window handle followed by a 32-byte icon. A window of -1 to -8 means the icon bar, and R0 is then the priority or the icon to place beside. R0 is the icon number. |
| Wimp_DeleteWindow, Wimp_DeleteIcon | &400C3, &400C4 | Forget the remembered data, then delete. An icon in a negative window is deleted from the icon bar. |
| Wimp_OpenWindow | &400C5 | R1 of 0 does nothing. If R2 is "TASK" (0x4B534154), the open is nested: R3 is the parent (-1 for the top level) and R4 the link flags. If R4 bit 0 is set, the word at R1+32 gives new window flags. When a window at the screen's edge is opened at its size but in another place, the visible area it was opened with is written back at R1+4. |
| Wimp_CloseWindow | &400C6 | Closes the window whose handle is at R1. |
| Wimp_RedrawWindow | &400C8 | Starts a redraw (see [section 8.1](#81-a-programs-redraw-loop)). |
| Wimp_UpdateWindow | &400C9 | Forces a redraw of the box, and gives one rectangle, the box within the visible area, whose drawing is not shown. R0 is 0 with no rectangle when the box is off the visible area. |
| Wimp_GetRectangle | &400CA | Ends the redraw, paints the picture and returns R0 = 0. |
| Wimp_GetWindowState | &400CB | Writes the visible area, scroll offsets, the handle behind, and the flags with bit 16 set if the window is open. |
| Wimp_GetWindowInfo | &400CC | Copies the stored 88-byte block and overwrites the state, flags, extent and icon count with live values. R1 bit 0 set means no icons. Each icon has its live box and flags, the program's own font handle in the top byte and the program's own data words. |
| Wimp_SetIconState, Wimp_GetIconState | &400CD, &400CE | Set passes the EOR word and clear word to the typed layer. For window -1 or -2 it rebuilds the icon bar icon from its remembered buffers. Get gives the live box and flags with the remembered data words, or up to 12 bytes of text for an icon that is not indirected. For an icon that one of the program's windows does not have it writes zeros. For window -1 or -2 it gives the icon bar icon's box, with its x0 and x1 where the icon bar has put it, and the flags and data words it was created with or last set to. An icon bar icon that is not the program's gives error &288. |
| Wimp_GetPointerInfo | &400CF | Copies the pointer state, which has RISC OS's layout, to R1. |
| Wimp_DragBox | &400D0 | R1 of 0 or -1 stops the drag. Otherwise the type is at +4, the box at +8 and the parent box at +24. |
| Wimp_ForceRedraw | &400D1 | R0 is the window and R1 to R4 the box. The form with R1 = "TASK" and R0 not -1 redraws the furniture, which reads the indirected titles again. |
| Wimp_SetCaretPosition, Wimp_GetCaretPosition | &400D2, &400D3 | Set passes window, icon, x, y, height and flags, and index. Get writes those six words. |
| Wimp_CreateMenu | &400D4 | R1 of 0 or less, tested over the whole register, closes menus. A window handle opens that window as a dialogue box. Otherwise a menu tree is built from the block and opened at R2, R3. |
| Wimp_DecodeMenu | &400D5 | Writes the texts of the items chosen, joined by "." and ended by CR (13), at most 254 characters. R2 gives at most 10 indices ending at -1. |
| Wimp_WhichIcon | &400D6 | Writes the numbers of the icons that match R3 under mask R2, followed by -1, at most 4097 words. |
| Wimp_SetExtent | &400D7 | R0 is the window and R1 a box of four words. |
| Wimp_SetPointerShape | &400D8 | Shape 0 is ignored. Shape data in R1 other than -1 gives error &1E6. Shape 1 with no data restores the Wimp's pointer. |
| Wimp_OpenTemplate, Wimp_CloseTemplate, Wimp_LoadTemplate | &400D9, &400DA, &400DB | See [section 8.5](#85-loading-a-template). |
| Wimp_ProcessKey | &400DC | Passes R0 to the typed layer. |
| Wimp_GetWindowOutline | &400E0 | Writes the visible area with the furniture after the handle. |
| Wimp_ReadPalette | &400E5 | Writes 20 words: the 16 Wimp colours, the border and three pointer colours, each &BBGGRRxx. |
| Wimp_SetColour | &400E6 | Sets the graphics colour to a Wimp colour. Bit 7 of R0 selects the background. Wimp_TextOp paints in this colour too. |
| Wimp_SendMessage | &400E7 | Sends a message. A RAMFetch of reason 17 or 18 sent to a task takes the path in [section 8.7](#87-ram-transfer). Other messages of reason 17, 18 or 19 are copied with their length clamped to 20 to 256 bytes, and the sender and reference that the Wimp fills in are written back to words 1 and 2 of the block. An event of reason 8 (a key) whose key is Ctrl-Shift-F12, sent to another task, calls `wimp_answer_shutdown(2)`: a RISC OS program that objected to the desktop's shutdown sends it to the Task Manager to begin the shutdown again. Any other event for another task is refused. |
| Wimp_CreateSubMenu | &400E8 | Opens a submenu or dialogue box at R2, R3. |
| Wimp_SpriteOp | &400E9 | Works on the Wimp's [pool](../glossary.md#p). R2 names the sprite, and a name that the pool does not hold gives error &86. Reason 24 (select) does nothing. Reason 36 makes the sprite the pointer, unless bit 4 of R3 is set. Reason 40 gives the size in R3 and R4, no mask in R5 and mode 28 in R6. The plots 28, 34, 48 to 50 and 52 go to `swix_pool_sprite_plot_hook`. A plot in a program that has no plot hook, and any other reason, gives error &1E6. |
| Wimp_BlockCopy | &400EB | Forces a redraw of the destination box. |
| Wimp_SlotSize | &400EC | Changes nothing. It returns the sizes asked for, or 0x400000, with R2 = 0x4000000. |
| Wimp_TransferBlock | &400F1 | R0 must be the calling task. Copies R4 bytes from R1 to task R2's address R3. A length below 0 gives error &1E6. |
| Wimp_SetFontColours | &400F3 | Passes R2 as the foreground and R1 as the background to the colour hook with `which` = 1. It does nothing while no colour hook is installed. The default colour hook is installed by the first Wimp_SetColour. |
| Wimp_GetMenuState | &400F4 | R0 = 0 gives the highlighted items. R0 = 1 gives the item at icon R3 of menu window R2. At most 10 indices ending at -1. |
| Wimp_AddMessages, Wimp_RemoveMessages | &400F6, &400F7 | Edit the message list, which holds at most 256 entries. Neither has an effect on a task that receives all messages. |
| Wimp_ResizeIcon | &400FC | R0 window, R1 icon, R2 to R5 the new box. |
| Wimp_AutoScroll | &400FD | R0 is the flags and R1 the block. Bit 7 reads the state. A null block when starting gives &286. |
| DragASprite_Start, DragASprite_Stop | &42400, &42401 | R1 of 0 or 1 means the pool. R4, the bound box, is read only when flags bits 4 and 5 are 2. |

Wimp_Poll (&400C7) and Wimp_PollIdle (&400E1) are answered by `swi_poll()` in `libriscos/swix.c`, which is part of [the SWI layer](K05-swi-layer.md). That function calls this component's poll hooks, listed in [section 5.4](#54-hooks-for-other-parts-of-libriscos).

### 5.2 VDU and mode SWIs

| SWI | Number | Behaviour |
|---|---|---|
| OS_WriteC | &00 | Writes the byte in R0 to the VDU. |
| OS_Write0 | &02 | Writes a string ending in 0. In a 32-bit-clean program a string at or above 0x80000000 is ignored. |
| OS_NewLine | &03 | Writes LF then CR. |
| OS_Plot | &45 | Writes VDU 25 with the plot code in R0 and the point in R1 and R2. |
| OS_WriteN | &46 | Writes R1 bytes from R0. |
| OS_WriteI | &100 + n | Writes the byte n. |
| OS_ReadModeVariable | &35 | R0 is the mode and R1 the variable. R2 is the value. The C flag is set if the value is not known. |
| ColourTrans_SetGCOL | &40743 | R0 is a colour &BBGGRR00, R3 bit 7 selects the background and the low 3 bits of R4 are the action. Inside a redraw it returns R0 = the colour shifted right by 8. Outside a redraw R0 is 0, unless the stream goes to GraphTask. Then ColourTrans_SetGCOL and OS_SetColour write VDU 18 and the tint of the nearest colour of a 256-colour mode, and SetGCOL returns that GCOL number, as RISC OS 5.30 does in such a mode. R2 is always 3. |

All VDU output passes through one function, `out()`, in `libriscos/swix_vdu.cpp`.

### 5.3 The C interface for runtimes

These functions are declared in `libriscos/riscosc/swis.h`. They let a runtime with its own VDU drivers take over the redraw.

| Function | Meaning |
|---|---|
| `swix_set_redraw(begin, end)` | Replaces the redraw hooks. `begin(window, x0, y0, x1, y1, bg)` returns 0 to accept a redraw. `end(&argb, &w, &h, &stride)` returns 0 when there is a picture, 0xAARRGGBB, top row first, two OS units to a pixel. |
| `swix_set_colour_hook(fn)` | Replaces the colour setter used by Wimp_SetColour (`which` = 0) and Wimp_SetFontColours (`which` = 1). |

When no runtime has set hooks, `default_hooks()` installs `swix_vdu_begin_hook`, `swix_vdu_end_hook` and `swix_vdu_colour_hook` from `libriscos/swix_vdu.cpp`. BBC BASIC sets its own hooks (`apps/basic/swi_bridge.c`).

### 5.4 Hooks for other parts of libriscos

| Function | User | Meaning |
|---|---|---|
| `swix_wimp_before_poll()` | `swi_poll()` | Ends a redraw that the program left open. |
| `swix_message_wanted(action)` | `swi_poll()` | Returns non-zero if the task wants a message of reason 17 or 18. |
| `swix_wimp_fix_event(block, ev)` | `swi_poll()` | Rewrites the poll block (see [section 8.8](#88-fixing-up-the-poll-block)). |
| `swix_window_area(win)` | `swix_fontmgr.cpp` | Returns a window's sprite area word as the program gave it. 1 means the pool and 0 means the window is not this program's. |
| `swix_font_icon` | set by `swix_fontmgr.cpp` | Maps a program's font handle in an icon to the look's font. |
| `swix_pool_sprite_plot_hook` | set by `swix_spriteplot.cpp` | Plots a pool sprite for Wimp_SpriteOp. |
| `swix_vdu_canvas(canvas)` | Font_Paint, JPEG, sprite plots | Gives the redraw's true-colour layer, the graphics window in pixels, the origin, the eigen factors and the graphics cursor. Returns 0 outside a redraw. |
| `swix_vdu_hline()` | the Draw module | Draws a span in the graphics colour, as the kernel's HLine. |
| `swix_vdu_var()`, `swix_vdu_status()` | `swix_os.c` | Read the redraw's VDU variables, and bit 5 of OS_Byte 117. |
| `swix_vdu_var_program()` | `swix_os.c` | Reads a VDU variable as OS_ReadVduVariables gives it, which in a redraw is in the screen's terms. |
| `swix_vdu_screen_cut()` | `swix_wimp.c` | Gives the part of the work area that the last redraw wrote to screen memory, when the screen's edge cut it. |
| `swix_vdu_gcol()`, `swix_vdu_set_gcol()`, `swix_vdu_move()` | graphics SWIs | Get and set the graphics colour, and move the graphics cursor after a plot done elsewhere. |
| `swix_vdu_text_colour()` | `swix_classic.c` | Sets the VDU 17 text colour for Wimp_TextColour. |
| `swix_vdu_number_colour()` | graphics SWIs | Maps a colour number to &BBGGRR00 for the current output. |
| `swix_vdu_target_begin()`, `swix_vdu_target_end()`, `swix_vdu_target_format()`, `swix_vdu_redirected()` | `swix_spriteplot.cpp` | Switch output to a sprite and back (see [section 8.4](#84-output-switched-to-a-sprite)). |
| `swix_vdu_target_pixels()`, `swix_vdu_target_drawn()` | `swix_spriteplot.cpp` | The pixels of the sprite that output is switched to, and whether anything may have been drawn there since the last call. |
| `swix_sprite_memory_hook` | set by `swix_spriteplot.cpp` | Gives the sprite's memory, for VDU variables 148, 149, 6 and 7 while output is switched to it. |
| `swix_vdu_take(clear, use, ctx)` | `swix_pdriver.cpp` | Hands over what has been drawn since the last take, then clears it. |
| `swix_vdu_stdout(b, n)` | `lowmem.c` | Draws a C program's standard output into the picture during a redraw. Returns 0 if there is no picture. |
| `swix_vdu_bank(op, value)` | `swix_os.c` | Sends screen bank and WAIT requests to GraphTask. |
| `swix_screen_memory(base, size)` | runarm32 | Gives memory to use as screen memory. |
| `swix_screen_start(w, h, xeig, yeig)` | `swix_os.c` | Returns the screen memory's address as ScreenStart if `w * h * 4` bytes fit, and records the screen's size. Returns 0 otherwise. |
| `vdu_mode_vars(mode, mv)` | `swix_colourtrans.c`, `swix_misc.c`, `swix_sprite.c`, `swix_spriteplot.cpp` | Fills every mode variable of a mode. |
| `swix_modes_output(sprite_mode)` | `swix_spriteplot.cpp` | Records the sprite mode that output is switched to. 0 means the screen. |

### 5.5 The VDU drivers

`struct Vdu` in `apps/graphtask/vdu.h` is the drivers' interface. It is used by this component, by GraphTask (`apps/graphtask/vduengine.cpp`), by `vduplay` (`apps/graphtask/vduplay.cpp`) and by `tests/vdubanktest.cpp`. The [game pane](../minor/M07-gamepane.md) does not hold a `Vdu`. It turns its own calls into VDU codes (`apps/gamepane/gpvdu.h`) for GraphTask's drivers to draw.

| Member | Meaning |
|---|---|
| `write(bytes, n)` | Feeds VDU bytes. A code is held until all its parameters arrive. |
| `set_mode(m)` | Selects a numbered mode. |
| `set_screen(w, h)` | Selects a screen of w by h pixels, otherwise as mode 28. |
| `hline(x0, y, x1)` | Draws a span in the graphics foreground colour and action. |
| `render(rgba, w, h, stride)` | Gives the displayed bank as RGBA, scaled to w by h. |
| `point_raw(x, y, colour, action)` | Plots one pixel, unclipped. |
| `colour_of(c, tint)`, `log2bpp()`, `ncolour_var()` | Colour and mode values. |
| `write_bank(n)`, `display_bank(n)` | Select the bank drawn in and the bank shown. |
| `shown()` | Returns the pixels of the bank shown: `px` when one bank is in use or the bank drawn in is the bank shown, and `spare` otherwise. |
| `px` | The screen, one byte a pixel, top row first. |
| `pal[256]` | The palette, &BBGGRR00 each. |
| `bell` | Called for VDU 7. |
| `changed` | Set when the shown screen changes. |

### 5.6 The bank control code

ROSLIN defines one VDU sequence of its own, `VDU 23,31,"R","L",op,value,0,0,0,0`. RISC OS leaves VDU 23,28 to 23,31 to programs, so the two letters mark the sequence as ROSLIN's. Op 1 selects the bank drawn in, op 2 the bank shown, and op 3 marks a WAIT, which the drivers ignore. Ops 4 and 5 give the window a title, which ROSBAS's `GRAPHTASK` sends ([the stream extension](../minor/M06-graphtask.md#54-provided-the-stream-extension)).

## 6. Interfaces required

| From | What is used |
|---|---|
| [The Wimp client](K03-libriscos-wimp.md) | The typed calls of `riscos_wimp.h`: `wimp_initialise()`, `wimp_create_window()`, `wimp_create_icon()`, the icon bar calls, `wimp_open_window_nested_flags()`, `wimp_redraw()`, `wimp_paint_pixels()`, `wimp_force_redraw()`, `wimp_icon_buffer()`, `wimp_title_buffer()`, `wimp_area_sprites()`, the menu calls, `wimp_ram_fetch()`, `wimp_transfer_block()`, `wimp_send_message_to()`, `wimp_message_names_file()`, `wimp_drag_box()`, `dragasprite_start()`, `wimp_auto_scroll()`, `wimp_which_icon()`, `wimp_error_message()` and others. |
| [The SWI layer](K05-swi-layer.md) | The SWI table, `swix_register()`, `swix_fail()`, `swix_bp()`, `swix_addr()`, `swix_out_now`, `swix_carry_now`, `swix_clean32`, `swi_poll()` and `swix_last_event()`, `swix_part()` for partly supported SWIs. |
| [The OS layer](K04-libriscos-os.md) | `ro_host_path()` for template file names. `ro_canonical_name()` and `ro_riscos_name()` for file names in messages. |
| [The graphics SWIs](K07-swi-graphics.md) | Font_FindFont (&40081) for template fonts. The Font Manager sets `swix_font_icon` and notes the work origin around Wimp_RedrawWindow and Wimp_GetRectangle. The sprite plotter sets `swix_pool_sprite_plot_hook`. |
| [The system SWIs](K08-swi-system.md) | `so_read_mode_variable()` and `so_read_vdu_variables()` for the desktop's values. OS_Byte 19, 112, 113 and 117, which call into this component. `swix_misc.c`'s Wimp_CreateWindow and Wimp_SpriteOp 36 wrappers. |
| [Sound](K16-sound.md) | `sound_beep()` for VDU 7. |
| [BBC BASIC](K15-bbc-basic.md) | Its own redraw and colour hooks and pointer translation. |
| [runarm32](../minor/M14-runarm32.md) | Screen memory through `swix_screen_memory()`. |
| [GraphTask](../minor/M06-graphtask.md) | Reads the raw VDU stream from standard output. |
| The C library | `malloc()`, `fopen()`, `fread()`, `getenv()`, `clock_gettime()` and `nanosleep()`. |

## 7. Data structures

### 7.1 The window block

Wimp_CreateWindow reads the block at R1. Its layout is RISC OS's.

| Offset | Size | Field |
|---|---|---|
| 0 | 16 | Visible area: x0, y0, x1, y1 in OS units |
| 16 | 8 | Scroll offsets x, y |
| 24 | 4 | Handle of the window behind |
| 28 | 4 | Window flags |
| 32 | 8 | Colours: title foreground and background, work area foreground and background, scroll bar outer and inner, title focus, extra flags |
| 40 | 16 | Work area extent |
| 56 | 4 | Title bar icon flags |
| 60 | 4 | Work area button type flags |
| 64 | 4 | Sprite area: 1 means the pool |
| 68 | 4 | Minimum width and height, two half-words |
| 72 | 12 | Title data: inline text, or three indirected data words |
| 84 | 4 | Number of icons |
| 88 | 32 each | Icons |

An icon is 32 bytes: its box (16 bytes), its flags (4 bytes) and three data words (12 bytes). An icon is [indirected](../glossary.md#i) when flag bit 8 is set. The data words then hold the address of the text, the address of the validation string or sprite area, and the buffer length.

### 7.2 Remembered state

All state lives in static variables of the task's own process.

| Variable | Size | Holds |
|---|---|---|
| `bgs[]` | 256 slots of 88 bytes | Each window's first 88 bytes, as given |
| `icons[]` | grows by doubling from 32 | Each icon's original flags and data words |
| `msgs[]` | 256 words | The message list, used when `msgs_all` is 0 |
| `fetches[]` | 16 records | A RAMFetch's reference and buffer address |
| `origin[]` | 256 entries | Each menu node's program block address |
| `cuts[]` | 8 windows | Windows whose last redraw wrote screen memory that the screen's edge cut. Wimp_OpenWindow forces a redraw of the part of one that comes onto the screen |
| `own_task` | one word | The task handle |
| `own_wimpver` | one word | The Wimp version the task knows, 500 by default |
| `in_redraw` | one word | The window being redrawn, or 0 |
| The template file | at most 64 MB | The whole file, read at Wimp_OpenTemplate |

### 7.3 The picture and the layer

The default VDU in `libriscos/swix_vdu.cpp` holds one `Vdu`, named `keep`, which every redraw reuses. A second `Vdu`, `target_vdu`, is used for sprite output.

- **The picture** is `pw` by `ph` pixels, where `pw = (x1 - x0) / 2` and `ph = (y1 - y0) / 2` for the visible area in OS units. One pixel is two [OS units](../glossary.md#o).
- **The screen** is the `Vdu`'s `px`, one byte a pixel, each byte a palette entry.
- **The layer** is a true-colour buffer, 0xFFRRGGBB, top row first, the same size as the picture.

The palette entries have fixed roles:

| Entry | Role |
|---|---|
| 0 | The work area's colour |
| 1 to 253 | Colours given out in the order the program asks for them |
| 254 (MARK) | A pixel plotted with GCOL action 3 or 4. At the next flatten the layer under it is EORed with `mark_rgb`. |
| 255 (LAYER) | The pixel shows the layer. |

**Flatten** copies the screen into the layer, applying the marks. Afterwards every screen pixel is LAYER and the palette can be reused.

### 7.4 VDU parameter counts

Both `feed()` in `libriscos/swix_vdu.cpp` and the drivers hold a control code until its parameters arrive.

| Codes | Parameter bytes |
|---|---|
| 1, 17, 22 | 1 |
| 18, 31 | 2 |
| 28, 29 | 4 |
| 19, 25 | 5 |
| 24 | 8 |
| 23 | 9 |

### 7.5 The drivers' modes

The drivers support these numbered modes, with at most 256 colours: 0, 1, 2, 4, 5, 8, 9, 10, 12, 13, 15, 16, 18 to 21, and 24 to 32. Mode 28 is the default: 640 by 480 pixels, eigen factors 1 and 1, 256 colours. An eigen factor is the base-2 logarithm of OS units per pixel on one axis. Text cells are 8 by 8 pixels.

`libriscos/swix_modes.c` holds the kernel's table of mode variables for modes 0 to 53, `vwstab[54][13]`.

### 7.6 The control codes the drivers act on

`Vdu::control()` in `apps/graphtask/vdu.cpp` acts on these codes. Printable bytes are drawn as characters from the font, at the text cursor or, after VDU 5, at the graphics cursor.

| Code | Action |
|---|---|
| 4, 5 | Text at the text cursor, or at the graphics cursor |
| 7 | Rings the bell through `bell` |
| 8 to 11 | Move the cursor left, right, down and up, scrolling the text window at its edges |
| 12, 16 | Clear the text window (the graphics window after VDU 5), and clear the graphics window |
| 13, 30, 31 | Cursor to the start of the line, to the top left, and to a column and row |
| 17, 18 | Text colour, and graphics colour with its GCOL action |
| 19 | Sets a palette entry, either to an RGB value (type 16) or to one of the 16 standard colours |
| 20 | Restores the mode's default colours and palette |
| 22 | Selects a mode |
| 23 | Defines a character (32 to 255), sets the cursor, the colour patterns, the dot-dash pattern, the cursor flags, the tints, VDU 5's character size and spacing, or the bank control code |
| 24, 28 | Set the graphics window and the text window |
| 25 | Plots (see [section 13](#13-limits-and-performance)) |
| 26 | Restores the default windows, origin and cursors |
| 29 | Sets the graphics origin |
| 127 | Deletes the character before the cursor |

A text window given with VDU 28 is ignored unless its left column is not beyond its right, its top row is not below its bottom, and it fits the screen's 8 by 8 pixel character cells. While a rectangle is printed, a graphics window given with VDU 24 is cut to the picture first.

## 8. Behaviour

### 8.1 A program's redraw loop

A RISC OS program draws a window's work area when it receives a Redraw_Window_Request (reason 1). It calls Wimp_RedrawWindow, draws each rectangle it is given, and calls Wimp_GetRectangle for the next rectangle until there are none. On ROSLIN there is one rectangle.

1. `swi_poll()` returns the redraw request and keeps it as the last event.
2. The program calls Wimp_RedrawWindow with the window handle at R1+0.
3. `wb_redraw_window()` checks that the last event is a redraw for this window. It installs the default hooks if no runtime has set its own.
4. It fills the block with the event's visible area and scroll offsets. The rectangle, at words 7 to 10, is the visible area.
5. It reads the work area's background colour. Colour 255 becomes &FFFFFF00. Any other colour is that Wimp colour from the palette.
6. It calls the begin hook. The default hook makes the picture, clears it to the background, and sets up the drivers as the Wimp sets them in a redraw (see [section 8.2](#82-the-default-vdu-during-a-redraw)).
7. If the hook accepts, R0 is 1 and `in_redraw` holds the window.
8. The program draws with VDU codes, OS_Plot, Wimp_SetColour and ColourTrans_SetGCOL, in screen OS units.
9. The program calls Wimp_GetRectangle. `wb_get_rectangle()` calls the end hook, which returns the finished picture.
10. `wimp_redraw()` clears the work area, calls `paint_drawn()`, which calls `wimp_paint_pixels()` at the work origin plus `(scx, scy - h * 2)`, and draws the icons over the picture.
11. R0 is 0 and `in_redraw` is cleared.

If the last event was not a redraw for this window, or the begin hook refuses, R0 is 0. If the redraw was due, `wimp_redraw()` then draws only the background and the icons.

```mermaid
sequenceDiagram
    participant P as Program
    participant S as swi_poll
    participant W as swix_wimp.c
    participant V as swix_vdu.cpp
    participant T as Typed calls
    P->>S: Wimp_Poll
    S-->>P: reason 1, redraw
    P->>W: Wimp_RedrawWindow
    W->>V: begin hook
    V-->>W: accepted
    W-->>P: R0 = 1, one rectangle
    P->>V: OS_Plot, OS_WriteC, Wimp_SetColour
    P->>W: Wimp_GetRectangle
    W->>V: end hook
    V-->>W: picture
    W->>T: wimp_redraw with paint_drawn
    W-->>P: R0 = 0
```

A redraw has a simple lifecycle in each task.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Drawing : Wimp_RedrawWindow accepted
    Drawing --> Sprite : OS_SpriteOp 60
    Sprite --> Drawing : OS_SpriteOp 61
    Drawing --> Idle : Wimp_GetRectangle or next Wimp_Poll
```

When a program polls without finishing the loop, `swix_wimp_before_poll()` calls `wb_get_rectangle()` for the open redraw, so the picture is painted.

Wimp_UpdateWindow and Wimp_BlockCopy force a redraw of their boxes. The program then redraws them through the loop above when it next polls. Wimp_UpdateWindow also gives one rectangle, so that the program's update loop runs, but what it draws there is not shown.

A program that calls `wimp_direct_updates(1)` (`libriscos/riscos_stroke.h`) is served differently, as !Paint is. Its Wimp_UpdateWindow gives one rectangle, the box within the visible area, cleared to the work area's colour. What it draws there is in the window's next frame when Wimp_GetRectangle ends the update, and no redraw event follows. If a redraw is already due, or the window has changed its size or scrolled since it was last drawn, the box is asked for as Wimp_ForceRedraw does and there is no rectangle. Its Wimp_RedrawWindow gives the box that needs drawing instead of the whole visible area. During either loop `wimp_get_picture()` gives the pixels, for a program that writes them itself.

### 8.2 The default VDU during a redraw

`vdu_begin()` prepares the picture in these steps:

1. If screen memory has been given and `swix_screen_start()` has set its size, the redraw's box in it is filled with the background colour.
2. The picture size is computed. A size of 0 or less, or above 8192, refuses the redraw.
3. The `Vdu` is given `set_screen(pw, ph)`. Entry 0 of its palette is the background, every pixel is entry 0 and the layer is cleared.
4. It is sent VDU 29 with the negated bottom-left corner (x0, y0) of the visible area, so that the program's screen coordinates land on the picture, and VDU 5, so that text is drawn at the graphics cursor.
5. It is sent VDU 23,16,&40,&BF, so that VDU 5 text is clipped at the edge and not wrapped.
6. It is sent VDU 23,17,7,6,8,0,16,0, so that VDU 5 characters are 8 by 16 pixels, which is 16 by 32 OS units, as the Wimp sets them.
7. The foreground is set to black.

Each byte the program writes passes through `feed()`, which holds a code until its parameters have arrived and then calls `command()`. `command()` does these things:

- It drops VDU 22, the mode change.
- It handles VDU 18 with an action from 0 to 7, and the tints of VDU 23,17,2 and 3, itself. It turns them into the colour a 256-colour mode would give, and sets that colour. VDU 18 with an action of 8 or more goes to the drivers.
- Once the layer exists, it performs PLOT 184 to 191, block copy and move, in the layer itself. It flattens the picture, fills the source with the background colour for a move, and copies the source's pixels to the destination, clipped to the graphics window. The drivers are then given only a move to the same point, so that their cursors end where the plot leaves them.
- While no EOR colour is in use and the layer exists, for line fills and flood fills (PLOT groups 9, 11, 13, 15, 16 and 17) it first maps layer pixels of the foreground or background colour back to their palette entries, so that a fill finds the boundaries the program sees.
- It passes everything else to `Vdu::write()`.

The colour of a GCOL number c with tint t is computed by `gcol_colour()`. Each of red, green and blue is `((bits of c) << 2 | t >> 6) * 17`.

### 8.3 Palette allocation and the layer

1. `entry_for(c)` returns the entry that already holds the exact colour c, or gives out the next entry.
2. When the next entry would be 254, the picture is flattened. Entries are given out again from 1, and the current foreground and background take entries 1 and 2.
3. When another SWI asks for the layer with `swix_vdu_canvas()`, the picture is flattened first if anything has changed. Sprites, fonts and JPEG images are then drawn into the layer. Later VDU drawing goes into the screen above it.
4. GCOL action 3 (EOR) or 4 (invert) on the foreground flattens the picture and turns marking on. `mark_rgb` is the colour, or &FFFFFF for invert, and plots write entry 254. The next flatten EORs the layer under the marked pixels.
5. Any other action on the foreground, and every action on the background, is treated as action 0, store.

During a redraw, `swix_vdu_var()` tells the program that the picture has 16 million colours: Log2BPP and Log2BPC are 5, NColour is -1 and ModeFlags is 0. While output goes to a sprite, these variables describe the sprite.

`vdu_end()` flattens if marking is on. It builds each output pixel from the layer if the screen pixel is 255, and from the palette otherwise. If screen memory is in use, every pixel in it that differs from the fill colour is copied over the picture.

### 8.4 Output switched to a sprite

`OS_SpriteOp` 60 and 61 switch VDU output into a sprite and back. They are implemented in `swix_spriteplot.cpp`, which calls this component.

1. `swix_vdu_target_begin(w, h, xeig, yeig, log2bpp, argb_in, pal, n)` saves the redraw's state and makes `target_vdu` the output. The layer starts as the sprite's pixels and every screen pixel is LAYER.
2. The foreground is the last palette entry, or white. The background is entry 0, or black.
3. `swix_vdu_target_format()` records the sprite's NColour value and mode flags. `swix_vdu_number_colour()` then maps a colour number to a palette entry, or to a 1:5:5:5, 5:6:5 or 4:4:4 colour at 16 bits per pixel, or to &BBGGRR at 32 bits per pixel. Mode flag bit 14 swaps red and blue.
4. `swix_vdu_target_end(argb_out)` flattens, copies the pixels out to the sprite and restores the saved state.

Only one level is allowed. A second `swix_vdu_target_begin()` while switched returns -1.

### 8.5 Loading a template

A template file holds window definitions by name. It has an index of 24-byte entries from offset 16, ending at a zero word, and a table of 48-byte font entries.

1. Wimp_OpenTemplate frees any open file and reads the new one whole, through `ro_host_path()`. If the name is not found, it tries the name with a `,fec` suffix. A missing file gives error &D6. A file larger than 64 MB, a file whose length cannot be found, or a short read gives the error "Template file '%s' could not be read", with number 0.
2. Wimp_LoadTemplate takes the name pattern from R5, at most 12 characters. It scans the index from R6, or from the start, for an entry of type 1 that matches. In the pattern `*` matches any run of characters and `#` any one character, and case is ignored.
3. It checks that the entry's offset lies inside the file, that the size fits the rest of the file, that the size is at least 88 bytes, and that the icon count fits the size. If any check fails it returns "Template '%s' is damaged".
4. If R1 is 0 or less, it returns the sizes: R1 the block size, R2 the indirected data size, and R6 the next index position.
5. Otherwise it copies the 88-byte header and the icons to R1.
6. `relocate()` copies each indirected item into the workspace at R2. Text gets its whole buffer size and is ended with CR. The item's new address, from `swix_addr()`, is stored in the icon (0 for an item whose offset is outside the window's data), and the workspace pointer advances by the size rounded up to 4 bytes. If the workspace is too small the call gives error &2A0. The sprite area word of a sprite-only icon becomes 1, the pool.
7. If R4 is a count array, each font icon's number (counted from 1, in the flags' top byte) names a font entry. `template_font()` calls Font_FindFont with the entry's name and sizes, puts the handle in the flags' top byte and increments the count for that handle, up to 255. If R4 is 0 or -1, the numbers in the file are kept.
8. When the pattern has a wildcard, the found name is written to R5, up to its terminator. R2 is set to the next free workspace byte and R6 to the next index position.

A name that is not found gives R6 = 0 and no error.

### 8.6 Menus and late submenus

A RISC OS menu block has a 12-byte title, colours, the width at +16, the height at +20 and the gap at +24, followed by 24-byte items from +28. The last item has flag bit 7 set. An item's second word is its submenu: a menu block, a window handle, or -1 for none.

1. Wimp_CreateMenu frees the previous tree and calls `from_block()` on R1.
2. `from_block()` builds a node for each block. It follows at most 8 levels of submenu below the top menu and makes at most 256 nodes. A block it has seen before returns its existing node, which handles shared submenus and loops. It reads at most 64 items in a menu. A height of 0 means 44.
3. A submenu word that is not 0 or -1 and is &8000 or below, or that is one of the program's windows, is kept as a dialogue box. RISC_OSLib uses 1 and the Toolbox uses &8000 as such marks. Any other word is followed as a block.
4. A writable item (flag bit 2) types into the program's own buffer.
5. When the pointer moves onto an item whose flag bit 3 is set, wimpd sends Message_MenuWarning (&400C0). `swix_wimp_fix_event()` replaces the node at +20 with the program's block address from `origin[]`.
6. The program calls Wimp_CreateSubMenu with that address. The node already built for that address is reused, or a new one is built. A window opens as a dialogue box.
7. A choice arrives as reason 9. Wimp_DecodeMenu walks the program's blocks to make text such as "More.Sub2", ended by CR.

```mermaid
sequenceDiagram
    participant P as Program
    participant W as swix_wimp.c
    participant D as wimpd
    P->>W: Wimp_CreateMenu, block
    W->>D: menu tree
    D-->>W: MenuWarning, node
    W-->>P: MenuWarning, block address at +20
    P->>W: Wimp_CreateSubMenu, block
    W->>D: submenu
    D-->>P: reason 9, choice
    P->>W: Wimp_DecodeMenu
    W-->>P: text ended by CR
```

### 8.7 RAM transfer

The [RAMFetch](../glossary.md#r) protocol moves data straight between two tasks' memory. The typed layer and wimpd carry the data. This component keeps the program's buffer addresses.

1. The program sends a RAMFetch (action 6) to a task with Wimp_SendMessage reason 17 or 18. The handle in R2 is greater than 0 and is not a window handle. `wimp_ram_fetch()` sends it with the buffer from `swix_bp()` of the word at +20 and the length at +24. A RAMFetch sent to a window goes as an ordinary message.
2. The new reference and the task handle are written back into the block. The reference and buffer address are stored in `fetches[]`. A free record is used first. When all 16 records are in use, the records are overwritten in turn, by a counter that advances by one at each overwrite.
3. When the RAMTransmit (action 7) arrives, `swix_wimp_fix_event()` puts the original address back at +20, matched by the message's `your_ref`.
4. If the RAMFetch comes back unanswered as reason 19, the address is put back at +20, matched by `my_ref`.
5. Wimp_TransferBlock refuses a call whose R0 is not the calling task, with error &1E6. wimpd lets only the task that received the RAMFetch write to its buffer, as described in [the Wimp protocol](K02-wimp-protocol.md).

### 8.8 Fixing up the poll block

After each poll, `swi_poll()` drops messages that `swix_message_wanted()` rejects and copies the event into the program's block. `swix_wimp_fix_event()` then rewrites the block:

- A RAMTransmit, or a RAMFetch returned as reason 19, gets the program's buffer address at +20.
- A Message_MenuWarning gets the program's submenu block address at +20.
- A message of reason 17 or 18 that names a file gets a RISC OS name at +44. The messages that name a file are DataSaveAck, DataLoad, DataLoadAck, DataOpen and PrintTypeOdd. The name is read from +44 up to its zero byte, within the 212 bytes that remain of a 256-byte message, and at most 211 characters are kept. It is converted with `ro_canonical_name()` for a Linux path, which gives a name such as `HostFS::Home.$.Documents.Note`, and with `ro_riscos_name()` otherwise. The size word becomes `(44 + len + 1 + 3) & ~3`. If the RISC OS name does not fit, the Linux path is left in place and a line is written to standard error.

### 8.9 VDU output outside a redraw

`out()` chooses where each byte goes:

1. If a picture is active, the bytes are fed to it.
2. Otherwise, if `ROSLIN_TARGET` is `graphtask`, the bytes are written unchanged to standard output and flushed. A Task window session's own shell, which `ROSLIN_OUTKIND_SHELL` names, writes text as in step 3.
3. Otherwise printable bytes (32 and above) go to standard output. LF, CR, LF CR or CR LF give one newline. Other control codes are dropped.

### 8.10 Screen banks under GraphTask

A program that animates draws each frame in a screen bank that is not shown and then shows that bank, so that a frame is never seen half drawn.

1. OS_Byte 112 calls `swix_vdu_bank(1, bank)`. OS_Byte 113 calls `swix_vdu_bank(2, bank)`. OS_Byte 19, which waits for the next frame, calls `swix_vdu_bank(3, 0)`.
2. These calls do nothing during a redraw or when the stream is not going to GraphTask.
3. Otherwise each writes `VDU 23,31,"R","L",op,value,0,0,0,0` to standard output.
4. In the drivers, `write_bank()` exchanges `px` with `spare`, and `display_bank()` sets the shown bank and `changed`. Drawing in the bank that is not shown leaves `changed` as it was. A mode change returns to one bank.
5. After a WAIT the caller sleeps, on `CLOCK_MONOTONIC`, until 20 ms after the time given to the previous WAIT. This gives at most 50 frames a second. If that time has already passed, the call returns at once and the next WAIT is timed from the present time.

### 8.11 Creating a window

1. In programs that link RISC OS's C library, `swix_misc.c` first registers the sprite area at +64 in the pool, then calls `wb_create_window()`.
2. The visible area, scroll offsets and handle behind are read. The flags are adjusted by `wimp_window_flags()` (see [section 8.12](#812-window-flag-rules)).
3. The colours, extent, title and work area flags and minimum size are read. The title text is read up to its first control character, at most 255 characters when indirected, whatever the buffer length, which limits only typing, and at most 12 bytes otherwise.
4. A sprite area greater than 1 and not -1 is checked and given to the typed layer.
5. The window is created. The first 88 bytes are stored in `bgs[]`. An indirected text title is registered with `wimp_title_buffer()`. Flag bit 4 makes the window auto-redraw: the Wimp draws it and the program receives no redraw requests for it.
6. Each icon is converted by `to_icon()`. A font icon's handle is mapped through `swix_font_icon`. Indirected text is read up to its control character, limited by the buffer length only for writable icons (button types 14 and 15). Validation strings are read up to 127 characters. A sprite-only icon with a program sprite area loads that area. The icon is created and remembered, and an indirected text buffer is registered with `wimp_icon_buffer()`, as is the name's buffer of a sprite-only icon that is named by a name.

### 8.12 Window flag rules

`wimp_window_flags()` follows RISC OS 5.30's Wimp. The old-style bits are bit 0 (title), bit 2 (vertical bar), bit 3 (horizontal bar) and bit 7 (no back or close icon). The new-style bits are 24 to 30.

1. If the title foreground colour is 255 and the task knows a Wimp version below 380, both the old and new furniture bits are cleared.
2. If bit 31 is clear, bits 24 to 30 are cleared. Otherwise the old bits are cleared.
3. Bit 0 adds the back, close and title bits (7 << 24).
4. Bit 7 removes the back and close bits.
5. Bit 2 adds the vertical bar and toggle-size bits (3 << 27).
6. Bit 2 or 3 adds the size bit (1 << 29).
7. Bit 3 adds the horizontal bar bit (1 << 30).
8. Without a title bar (bit 26), back and close are cleared. Without a title bar or vertical bar, toggle-size is cleared. Without either scroll bar, the size icon is cleared.

### 8.13 Reading a mode variable

`read_mode_variable()` in `libriscos/swix_modes.c` answers `OS_ReadModeVariable`.

1. The C flag is set by default.
2. Mode -1 means the current output. If output goes to a sprite, the sprite's mode is used. Otherwise, for a variable below `MV_COUNT`, `swix_vdu_var()` answers for the picture during a redraw. `so_read_mode_variable()` answers for the desktop when there is no picture, or when the picture does not keep that variable. A variable of `MV_COUNT` or more goes to `so_read_mode_variable()`.
3. For any other mode, a variable of `MV_COUNT` or more leaves the C flag set.
4. An odd mode of 256 or more is a sprite mode word, answered by `sprite_word_var()`. Its type is in bits 27 to 30, and type 0 is not known. Type 15 marks a RISC OS 5 word. Such a word with any of bits &F0000 or &E set is treated as type 6, and does not answer ModeFlags when those bits hold more than RGB order and alpha. Otherwise its real type is in bits 20 to 26 and must be 1 to 18, and its eigen factors are in bits 4 and 5 and bits 6 and 7. In an older word the eigen factors come from the dots per inch in bits 1 to 13 and 14 to 26: 180 gives 0, 90 gives 1, 45 gives 2, and 22 or 23 gives 3. The size variables are not known.
5. An even mode of 256 or more is not known.
6. Modes 0 to 53 come from `vwstab`, with bit 7 of the mode ignored. For mode 28, which OS_Byte 135 gives as the desktop's, the size variables are the desktop's.
7. Any other mode leaves the C flag set.

`swix_modes.c` registers this handler with a constructor that calls `swix_register()`. It is linked only into RISC OS C programs. Other programs use `swix.c`'s own handler.

## 9. Concurrency and resources

All of the component's state is static, belongs to one process and has no locks. Each RISC OS task is its own Linux process, so each task has its own copy (HLD-R01). The SWI calls are made from the task's one thread.

- The redraw protocol is sequential. `in_redraw` and the `Vdu` pointer `v` mark the one redraw in progress.
- A redraw left open is closed at the next Wimp_Poll.
- Sprite redirection has one level, marked by `saved.active`.
- The WAIT path blocks the calling thread in `nanosleep()` for up to 20 ms.
- The picture's pixels returned by the end hook stay valid until the next redraw ends.

## 10. Errors and failure

Handlers return a `_kernel_oserror` made by `swix_fail()`. When the program called the SWI without the [X bit](../glossary.md#x), the SWI layer raises the error as RISC OS would. Errors from the typed layer are passed on with their own number and the text from `wimp_error_message()`.

| Number | Text or cause |
|---|---|
| &288 | Illegal window handle. Also Wimp_WhichIcon with no block. |
| &286 | Bad pointer in R1, from Wimp_AutoScroll. |
| &D6 | Template file '%s' not found. |
| &2A0 | The template workspace is too small. |
| &86 | Sprite '%s' not found. |
| &1E6 | The case is not on ROSLIN: Wimp_SetPointerShape with shape data, Wimp_TransferBlock from another task or with a length below 0, DragASprite with no sprite or box, a Wimp_SpriteOp plot with no plot hook, or an unsupported Wimp_SpriteOp reason. |
| 0 | General failures, such as "The menu could not be made", "The submenu could not be made", "No template file is open", "Template '%s' is damaged" and "Template file '%s' could not be read". |
| &19, &1ED, &719 | From `vdu_mode_vars()`: Bad MODE, Screen mode not available, and Illegal XDPI or YDPI in sprite. |

Unsupported cases are recorded with `swix_part()` in the missing-SWI log, which [the SWI layer](K05-swi-layer.md) describes.

Some calls succeed and do nothing:

- Wimp_OpenWindow with R1 = 0.
- Wimp_SetPointerShape with shape 0.
- Wimp_RemoveMessages on a task that receives all messages.
- Wimp_SetIconState on an icon bar icon that is not known.
- Sprite plots and Wimp_SetColour outside a redraw.

OS_ReadModeVariable reports a value it does not know with the C flag, not with an error. The VDU drivers never fail. An unknown mode falls back to mode 28, and an unsupported mode or VDU 23 code is reported once on standard error with a line beginning `vdu:`.

## 11. Configuration

| Setting | Effect |
|---|---|
| `ROSLIN_TARGET=graphtask` | VDU output outside a redraw goes raw to standard output, and OS_Byte 19, 112 and 113 become the bank control code. GraphTask sets it for the programs it runs. It is read once. |
| `ROSLIN_OUTKIND_SHELL` | The process number of a Task window session's own shell, whose output outside a redraw is text and not the stream. |
| `ROSLIN_SWI_TRACE` (any value) | Writes Wimp_Poll results (from `swix.c`) and Wimp_CreateWindow icon words (from `swix_misc.c`) to standard error. |
| `swix_set_redraw()`, `swix_set_colour_hook()`, `swix_set_ptr()` | Hooks set by a runtime. BBC BASIC's bridge sets all three. |
| Wimp_Initialise R0 | A version below 380 changes the window flag rule for title colour 255. A version of 300 or more lets R3 give a message list. |

## 12. Security

Blocks come from the program's own memory in the program's own process, so a bad pointer can end only that task (HLD-R04). The code still checks data that may be corrupt:

- A sprite area must have a free offset of at least 16, no more than the area's size, and a size of at most 64 MB.
- A template must have an offset inside the file, a size that fits the rest of the file, a size of at least 88 bytes and an icon count that fits. A file whose length cannot be found, such as a pipe, is rejected.
- The menu walker is limited to 8 levels of submenu below the top menu and 256 nodes, reuses the node of a block it has seen, and does not dereference a mark of &8000 or below.
- Message copies are clamped to 20 to 256 bytes.
- Wimp_TransferBlock sends only the caller's own memory, and wimpd lets only the receiver of a RAMFetch write to the buffer it names.
- OS_Write0 in a 32-bit-clean program ignores addresses at or above 2 GB.
- DragASprite reads R4 only when the flags say that it holds a box.
- Pictures and sprite targets are limited to 8192 by 8192 pixels.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Picture and sprite target | 8192 by 8192 pixels |
| Picture scale | 2 OS units to a pixel |
| Palette colours before a flatten | 253 |
| Flood fill queue | 16384 slots, 16383 spans outstanding |
| WAIT pacing | 20 ms (50 Hz) |
| Template file, sprite area | 64 MB each |
| Window headers remembered | 256 |
| Icons created with a window | 256 |
| Message list | 256 entries |
| RAMFetch records | 16 |
| Menu nodes, depth, items | 256 nodes, 8 levels of submenu below the top menu, 64 items a menu |
| Wimp_WhichIcon output | 4097 words |
| Wimp_DecodeMenu | 10 levels, 254 characters |
| Wimp_GetMenuState | 10 entries |
| Message length | 20 to 256 bytes |
| Wimp_SlotSize | reports 0x400000 (4 MB) and R2 = 0x4000000 (64 MB) |
| Task name | 63 characters |
| Validation string | 127 characters |
| Numbered modes | 0 to 53 in `swix_modes.c`, 25 in the drivers |

The drivers' PLOT groups, selected by the plot code shifted right by 3, are these:

| Group | Shape |
|---|---|
| 0 to 7 | Lines. Bit 4 is dotted, bit 5 omits the first point and bit 3 the last. |
| 8 | Point |
| 9 | Horizontal line fill, left and right, over the background colour |
| 11 | Horizontal line fill, right only, up to the background colour |
| 13 | Horizontal line fill, left and right, up to the foreground colour |
| 15 | Horizontal line fill, right only, over the foreground colour |
| 10 | Triangle |
| 12 | Rectangle |
| 14 | Parallelogram |
| 16 | Flood fill over the background colour |
| 17 | Flood fill up to the foreground colour |
| 18, 19 | Circle outline and fill |
| 20 | Arc |
| 21 | Segment |
| 22 | Sector |
| 23 | Block copy or move |
| 24, 25 | Ellipse outline and fill |

The low two bits of the plot code select no colour, the foreground, invert or the background. Bit 2 means absolute coordinates.

## 14. Verification

The tests are named in `tests/suites.tab` and described in [the build and test system](K20-build-test.md).

| Test | What it checks | Requirements |
|---|---|---|
| `tests/twinstest.cpp` (suite `twinstest`) | The same steps through the typed calls and the register layer give the same events and state: an indirected title, a writable icon, an auto-redraw window, icon bar placement, the caret, Wimp_WhichIcon, Wimp_GetWindowInfo, Wimp_ReadPalette and a nested open. | K06-R01, R02, R03, R05 |
| `tests/vdubanktest.cpp` (suite `vdubanktest`) | Drawing in the bank not shown is not seen, WAIT changes nothing, showing the bank shows the drawing, and a mode change returns to one bank. | K06-R23 |
| `tests/vdu-compare.py` | The drivers' screen memory against RISC OS 5.30 on the [farm](../glossary.md#f), byte for byte, for 16 cases from `text28` to `worigin28`, using `vduplay`. | K06-R22 |
| rosappstest part `cdraw` (`tests/cdraw.c`) | A C program's own drawing: the picture's colours on a white work area, text, Wimp_TextColour and a Font_Caret EOR line. | K06-R07, R09, R10, R11, R12 |
| rosappstest part `tplfont` (`tests/tplfont.c`) | Wimp_LoadTemplate's font handles and counts, and that R4 = -1 keeps the file's numbers. | K06-R15, R16 |
| rosappstest BASIC parts (`tests/WimpTest,fd1`, `tests/WimpDraw,fd1`) | Windows from blocks, writable icons, menus, MenuWarning and Wimp_CreateSubMenu, Wimp_DecodeMenu giving "More.Sub2", templates, and BASIC's own drawing. | K06-R01, R16, R17, R18 |
| rosappstest parts for RISC OS's own programs (`lowmem`, `dao`, `drawdrag`, `edit`, `editkeys`, `editmenus`, `edittools`, `draw`, `drawtools`, `paint`, `libtest`) | Edit, Draw and Paint through this layer, including Paint's block copy and flood fill, Edit's text, Wimp_SpriteOp 36 and Wimp_AutoScroll. | K06-R04, R06, R08, R13, R19, R20 |
| `tests/swistest.cpp` | The missing-SWI log, including the entries from Wimp_SpriteOp. | K06-R01 |

## 15. Known limitations

- A redraw gives one rectangle, the visible area. Wimp_UpdateWindow and Wimp_BlockCopy become forced redraws, and what a program draws in Wimp_UpdateWindow's rectangle is not shown, except after `wimp_direct_updates(1)`.
- VDU 22, the mode change, is dropped inside a redraw.
- The drivers do not draw mode 7 (teletext), modes of 64 thousand or 16 million colours, or PLOT 208 and above. VDU 23 codes 7 and 8 and the direction bits of VDU 23,16 are not implemented.
- In the default VDU's colour path, GCOL actions 1, 2 and 5 to 7 store, and actions 3 and 4 on the background store. The drivers give zero patterns for GCOL actions of 96 and above.
- Wimp_SetPointerShape with shape data is refused. A program must name a pool sprite with Wimp_SpriteOp 36.
- Wimp_SpriteOp supports only reasons 24, 28, 34, 36, 40, 48 to 50 and 52, and its plots only in programs that link `swix_spriteplot.cpp`.
- Wimp_SlotSize changes nothing, because a task's memory is its process's.
- Output can be switched to a sprite one level deep only.
- Text written outside a redraw loses its control codes, except newlines, unless it goes to GraphTask.
- `bgs[]` holds 256 windows. Wimp_GetWindowInfo returns zeros for the words it does not know of any further window.
- When 16 RAMFetches are outstanding, a further RAMFetch overwrites one of the records in turn, and the answer to the overwritten RAMFetch does not get the program's buffer address put back at +20.
- Wimp_SetFontColours does nothing with the default hooks.
- Sprite mode words do not answer the size variables.

## 16. Related documents

- [The high-level design](../01-high-level-design.md#5-architecture-in-layers), which places the register layer among the layers.
- [The glossary](../glossary.md).
- [wimpd, the window server](K01-wimpd.md), which holds windows, menus and messages.
- [The Wimp protocol](K02-wimp-protocol.md), which carries redraws, RAMFetch grants and surfaces.
- [The Wimp client](K03-libriscos-wimp.md), whose typed calls this component calls.
- [The OS layer](K04-libriscos-os.md), for file names.
- [The SWI layer](K05-swi-layer.md), for dispatch, `Wimp_Poll` and the 32-bit-clean process.
- [The graphics SWIs](K07-swi-graphics.md), which draw into the picture.
- [The system SWIs](K08-swi-system.md), for OS_Byte and the VDU variables.
- [RISC_OSLib](K09-risc-oslib.md), whose programs use this layer.
- [The look](K10-gfx-look.md), which draws furniture and pool sprites.
- [BBC BASIC](K15-bbc-basic.md), which sets its own redraw hooks.
- [The build and test system](K20-build-test.md).
- [GraphTask](../minor/M06-graphtask.md), which reads the raw VDU stream.
- [The game pane](../minor/M07-gamepane.md), which sends VDU codes to the drivers.
- [RISC OS's applications](../minor/M10-riscos-apps.md), which run through this layer.
- [runarm32](../minor/M14-runarm32.md), which supplies screen memory.

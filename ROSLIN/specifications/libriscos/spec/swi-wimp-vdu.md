# The Wimp and VDU on RISC OS blocks: specification

This is the part of libriscos that lets a program written for RISC OS's
Wimp run on ROSLIN unchanged. It answers the Wimp's SWIs with RISC OS's
register conventions and with memory blocks at RISC OS's byte offsets,
turns each call into the typed calls of the Wimp client and back, gives a
program a VDU to draw its own work area with during a redraw, holds the
VDU drivers that turn a VDU stream into pixels, and answers
`OS_ReadModeVariable`. This document states what it shall do, in EARS
(section 3.1), one behaviour to a requirement.

It sits under [K06, the Wimp and VDU on RISC OS
blocks](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md), which is the design and
states the requirements at a higher level (K06-Rnn). Every requirement
here refines one of K06's, and says which, or covers a behaviour K06
describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the Wimp's SWIs on blocks: tasks, windows, icons, the redraw loop, the caret, the pointer, drags, menus, templates, messages, RAM transfer, the poll block's fix-up, Wimp_SpriteOp, DragASprite | `libriscos/swix_wimp.c` |
| the default VDU: the picture, the palette and the layer, GCOL, output to a sprite, output outside a redraw, the screen banks' code, screen memory, the VDU SWIs, ColourTrans_SetGCOL | `libriscos/swix_vdu.cpp` |
| the mode variables: the numbered modes' table, sprite mode words, `vdu_mode_vars()`, `OS_ReadModeVariable` | `libriscos/swix_modes.c` |
| the VDU drivers: modes, palettes, text, windows, the soft font, the screen banks | `apps/graphtask/vdu.h`, `apps/graphtask/vdu.cpp` |
| the VDU drivers: PLOT, GCOL actions, colour patterns, the graphics window and origin, VDU 5 text | `apps/graphtask/vduplot.cpp` |

Out of scope: the SWI table, its signatures, the X bit, `Wimp_Poll` and
the 32-bit-clean process ([K05](../../../ROSLINSPEC/key/K05-swi-layer.md)),
which turn a register that holds a pointer into a host pointer before a
handler here sees it; the typed calls these handlers make
([K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md)) and the window server
behind them ([wimpd/spec.md](../../wimpd/spec.md)); the drawing SWIs that
draw into the picture ([K07](../../../ROSLINSPEC/key/K07-swi-graphics.md));
`OS_Byte`, `OS_ReadVduVariables` and the desktop's own mode variables
([K08](../../../ROSLINSPEC/key/K08-swi-system.md)); BBC BASIC's own redraw
hooks ([K15](../../../ROSLINSPEC/key/K15-bbc-basic.md)); and GraphTask, which
reads the raw VDU stream ([M06](../../../ROSLINSPEC/minor/M06-graphtask.md)).

## 2. Terms

K06 2, 7 and 8 define block, indirected, typed calls, picture, screen,
layer, flatten, MARK, LAYER, RAMFetch, the bank control code and sprite
mode word. This document adds:

| term | meaning |
|---|---|
| the register layer | the `wb_*` handlers and the hooks of `swix_wimp.c` |
| the default VDU | `swix_vdu.cpp`'s redraw hooks, colour hook, VDU SWIs and the functions of K06 5.4 that it defines |
| the drivers | `struct Vdu` and its methods in `apps/graphtask` |
| a picture | an active `Vdu` of the default VDU: a redraw's, or a sprite's while output is switched to it |
| a due redraw | the last event `Wimp_Poll` gave is a redraw request (reason 1) for the window named |
| a block address | a 32-bit word in a block that names memory |
| a mark | a submenu word that is not 0 or -1 and is &8000 or below |
| a cut window | a window whose last redraw wrote screen memory that the screen's edge cut |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the register layer, the default VDU, the drivers or the
mode reader (`swix_modes.c`'s `OS_ReadModeVariable`).

### 3.2 Numbers and traces

A requirement is numbered `LV-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K06 requirement it refines, or "K06 n.n" for the section
that describes the behaviour. SWI numbers and other values in `&` are
hexadecimal. "R1" is the value of register 1 on entry; offsets are bytes
from the start of a block.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application is its own Linux process |
| HLD-R02 | no memory is writable by two processes outside the shared state |
| HLD-R04 | a fault ends one program and no other |
| HLD-R08 | a task draws its own windows' work areas |
| HLD-R14 | the register layer translates blocks and holds no window state that changes the Wimp's behaviour |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process |
| HLD-R26 | a file's type is carried in its Linux name |

## 5. Requirements

### 5.1 Blocks, addresses and kept state

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R01 | U | Each Wimp SWI handler of the register layer shall read and write its block at RISC OS's byte offsets and perform the call through the typed calls. | K06-R01 |
| LV-R02 | U | The register layer shall turn every block address into a host pointer with `swix_bp()` before it uses it. | K06-R04 |
| LV-R03 | U | The register layer shall turn a host pointer it writes into a block into a 32-bit word with `swix_addr()`. | K06 3 |
| LV-R04 | U | The register layer shall keep only icons' original flags and data words, icon bar icons' boxes, windows' first 88 bytes, menu block addresses, RAMFetch buffer addresses, cut windows, the open template file and the message list. | K06-R02 |
| LV-R05 | U | The register layer shall read text that a block names up to its first control character, as the Wimp does. | K06 8.11 |
| LV-R06 | U | When it reads text at a block address, the register layer shall check that each page the text enters is readable before it reads there. | K06-R26 |
| LV-R07 | X | If a sprite area named in a block has a free offset below 16 or above its size, or a size above 64 MB, then the register layer shall not give it to the typed layer. | K06 12 |
| LV-R08 | U | All of the register layer's and the default VDU's state shall be static in the task's own process, with no lock, and used from the task's one thread. | K06 9 |

### 5.2 The task and its messages

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R20 | E | When Wimp_Initialise is called, the register layer shall keep R0 as the Wimp version the task knows (500 until then). | K06 5.1 |
| LV-R21 | E | When Wimp_Initialise is called, the register layer shall take the task's name from R2 up to its first control character, at most 63 characters, or "Task" when R2 is 0. | K06 5.1 |
| LV-R22 | E | When Wimp_Initialise succeeds, the register layer shall return R0 = 500 and R1 = the task handle, and keep the handle as the task's own. | K06 5.1 |
| LV-R23 | E | When Wimp_Initialise is called with R0 of 300 or more and R3 a non-empty list (not 0 or -1), the register layer shall deliver only the messages listed. | K06-R06 |
| LV-R24 | U | The register layer shall deliver Message_Quit (action 0) to every task, whatever its list. | K06-R06 |
| LV-R25 | U | The message list shall hold at most 256 distinct actions, and further actions shall be left out. | K06 13 |
| LV-R26 | S | While a task receives all messages, Wimp_AddMessages and Wimp_RemoveMessages shall change nothing. | K06 5.1 |
| LV-R27 | U | Wimp_AddMessages shall add each action of the zero-ended list at R0 that the list does not hold, and Wimp_RemoveMessages shall remove each one it holds. | K06 5.1 |
| LV-R28 | U | A message list's address in a register above 0xFFFFFFFF shall be used as it is, and one at or below it shall go through `swix_bp()`. | K06-R04 |
| LV-R29 | U | `swix_message_wanted()` shall return non-zero for an action the task wants and 0 for any other. | K06 5.4 |
| LV-R30 | E | When Wimp_CloseDown is called, the register layer shall close the task and forget its remembered icons and window blocks. | K06 5.1 |

### 5.3 Windows

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R40 | E | When Wimp_CreateWindow is called, the register layer shall read the block at R1 as K06 7.1 lays it out and return the new handle in R0. | K06 5.1 |
| LV-R41 | U | Wimp_CreateWindow shall read the title's text up to 255 characters when indirected and 12 otherwise. | K06 8.11 |
| LV-R42 | U | Wimp_CreateWindow shall give a sprite area word greater than 1 and not -1 to the typed layer, after the checks of LV-R07. | K06 8.11 |
| LV-R43 | E | When a window is created, the register layer shall store the first 88 bytes of its block, for at most 256 windows. | K06 7.2 |
| LV-R44 | E | When a window with an indirected text title is created, the register layer shall give the title's buffer to the typed layer with `wimp_title_buffer()`. | K06 3 |
| LV-R45 | E | When a window with flag bit 4 is created, the register layer shall make it auto-redraw. | K06 8.11 |
| LV-R46 | E | When Wimp_CreateWindow is called, the register layer shall create and remember each of the block's icons, at most 256, each keeping the number of its place in the block, those marked as deleted too. | K06 5.1 |
| LV-R47 | U | The register layer shall adjust a new window's flags by RISC OS 5.30's rules, as K06 8.12 lists them. | K06-R05 |
| LV-R48 | S | While a task knows a Wimp version below 380, a window whose title foreground colour is 255 shall have no furniture. | K06 8.12 |
| LV-R49 | E | When Wimp_DeleteWindow is called, the register layer shall forget the window's icons and stored block before it deletes the window. | K06 5.1 |
| LV-R50 | E | When Wimp_OpenWindow is called with R1 = 0, the register layer shall do nothing and return no error. | K06 10 |
| LV-R51 | E | When Wimp_OpenWindow is called with R2 = "TASK" (0x4B534154), the register layer shall open the window nested, with R3 the parent and R4 the link flags. | K06 5.1 |
| LV-R353 | E | When Wimp_OpenWindow is asked for a window within 64 OS units of the screen's edge or past it, and it is opened at the size asked for but in another place, the register layer shall write the visible area it was opened with back into the block at R1+4 to R1+20, as RISC OS's Wimp does. | K06 5.1 |
| LV-R52 | E | When a nested open has R4 bit 0 set, the register layer shall give the word at R1+32 as the window's new flags. | K06 5.1 |
| LV-R53 | E | When a cut window is opened with more of it on the screen than its last redraw wrote, the register layer shall force a redraw of the part that came onto the screen. | K06 8.2 |
| LV-R54 | E | When Wimp_GetWindowState is called, the register layer shall write the visible area, scroll offsets, handle behind and flags, with bit 16 set if the window is open. | K06 5.1 |
| LV-R55 | E | When Wimp_GetWindowInfo is called, the register layer shall copy the stored 88 bytes after the handle and overwrite the state, flags, extent and icon count with live values. | K06-R03 |
| LV-R56 | E | When Wimp_GetWindowInfo is called for a window whose block is not stored, the register layer shall write zeros for the words it does not have live. | K06 15 |
| LV-R57 | E | When Wimp_GetWindowInfo is called with R1 bit 0 clear, the register layer shall write each icon's live box and flags, with the program's own font handle in a font icon's top byte and the program's own data words. | K06-R03 |
| LV-R58 | X | If Wimp_GetWindowInfo names a window the typed layer does not know, then the register layer shall return error &288. | K06 10 |
| LV-R59 | U | `swix_window_area()` shall return a window's sprite area word as its block gave it, or 0 for a window not stored. | K06 5.4 |

### 5.4 Icons

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R60 | E | When an icon is created, the register layer shall remember its flags and data words as the program gave them, replacing any entry for the same window and icon number. | K06-R02 |
| LV-R61 | E | When an indirected text icon is created in a window, the register layer shall give its buffer to the typed layer with `wimp_icon_buffer()`. | K06 3 |
| LV-R62 | E | When an indirected sprite-only icon whose third data word is not 0 is created, the register layer shall give its name's buffer to the typed layer, so that the name is read again. | K06 8.11 |
| LV-R63 | U | The register layer shall map a font icon's handle through `swix_font_icon` when that hook is set and gives 1 to 255. | K06 8.11 |
| LV-R64 | U | The register layer shall limit an indirected icon's text by its buffer length only for a writable icon (button types 14 and 15). | K06 8.11 |
| LV-R65 | U | The register layer shall read an indirected text icon's validation string up to 127 characters. | K06 8.11 |
| LV-R66 | E | When a sprite-only icon names a sprite area of the program's, the register layer shall give that area to the typed layer. | K06 8.11 |
| LV-R67 | E | When Wimp_CreateIcon names a window of -1 to -8, the register layer shall create an icon bar icon, with R0 the priority or the icon to go beside. | K06 5.1 |
| LV-R68 | E | When Wimp_DeleteIcon names a negative window, the register layer shall delete the icon from the icon bar. | K06 5.1 |
| LV-R69 | E | When Wimp_SetIconState names a window in the typed layer, the register layer shall pass the EOR word and the clear word to it. | K06 5.1 |
| LV-R70 | E | When Wimp_SetIconState names window -1 or -2, the register layer shall rebuild the icon bar icon from its remembered flags and buffers. | K06 5.1 |
| LV-R71 | X | If Wimp_SetIconState names an icon bar icon the register layer does not remember, then it shall do nothing and return no error. | K06 10 |
| LV-R72 | E | When Wimp_GetIconState is called, the register layer shall write the live box and flags, with the remembered data words for an indirected icon or up to 12 bytes of text otherwise. | K06-R03 |
| LV-R73 | X | If Wimp_GetIconState names an icon that one of the program's windows does not have, then the register layer shall write zeros after the icon number and return no error. | K06 5.1 |
| LV-R351 | E | When Wimp_GetIconState names window -1 or -2 (the icon bar, as Wimp_Poll's Mouse_Click gives it) and one of the program's icon bar icons, the register layer shall write the box it was created with, its x0 and x1 where the icon bar has put it, and the flags and data words it was created with or last set to. | K06 5.1 |
| LV-R352 | X | If Wimp_GetIconState names window -1 or -2 and an icon that is not one of the program's icon bar icons, then the register layer shall fail with "Illegal icon handle" (&288). | K06 5.1 |
| LV-R74 | E | When Wimp_WhichIcon is called, the register layer shall write the numbers of the icons whose flags match R3 under mask R2, then -1, in at most 4097 words. | K06 5.1 |
| LV-R75 | X | If Wimp_WhichIcon has no block in R1, then the register layer shall return error &288. | K06 10 |
| LV-R76 | E | When Wimp_ResizeIcon is called, the register layer shall give R0's window, R1's icon and the box in R2 to R5 to the typed layer. | K06 5.1 |

### 5.5 The redraw loop

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R80 | E | When Wimp_RedrawWindow is called and no runtime has set redraw hooks, the register layer shall install the default VDU's. | K06 5.3 |
| LV-R81 | E | When Wimp_RedrawWindow is called for a due redraw, the register layer shall fill the block with the event's visible area and scroll offsets, and the rectangle at words 7 to 10 with the visible area. | K06 8.1 |
| LV-R82 | E | When Wimp_RedrawWindow is called for a due redraw, the register layer shall give the begin hook the work area's colour, &FFFFFF00 for colour 255 and the Wimp colour from the palette otherwise. | K06 8.1 |
| LV-R83 | E | When the begin hook accepts a due redraw, the register layer shall return R0 = 1, so that the program has exactly one rectangle. | K06-R07 |
| LV-R84 | X | If the redraw is not due or the begin hook refuses it, then the register layer shall return R0 = 0, and for a due redraw draw only the background and icons. | K06 8.1 |
| LV-R85 | E | When Wimp_GetRectangle is called for the window being redrawn, the register layer shall call the end hook and paint its picture into the window at the work origin plus (scx, scy - 2h), with the icons over it. | K06 8.1 |
| LV-R86 | U | Wimp_GetRectangle shall return R0 = 0. | K06 5.1 |
| LV-R87 | E | When a program polls while a redraw is open, the register layer shall end and paint it as Wimp_GetRectangle would. | K06-R08 |
| LV-R88 | E | When Wimp_UpdateWindow is called, the register layer shall force a redraw of the box, and give the program one rectangle (the box on the screen, within the visible area; none if it is off it) to draw into a picture that is not shown, ended by Wimp_GetRectangle or the next poll. | K06 8.1 |
| LV-R356 | S | While `wimp_direct_updates(1)` is in force, Wimp_UpdateWindow shall give the box within the visible area as one rectangle, cleared to the work area's colour, and what is drawn there shall be in the window's next frame when the update ends, with no redraw event. | K06 8.1 |
| LV-R357 | S | While `wimp_direct_updates(1)` is in force and a redraw is due, another redraw or update is open, or the window's size or scroll offsets are not those it was last drawn at, Wimp_UpdateWindow shall force a redraw of the box and give no rectangle. | K06 8.1 |
| LV-R358 | S | While `wimp_direct_updates(1)` is in force, Wimp_RedrawWindow shall give the box round what needs drawing, in whole pixels, instead of the visible area. | K06 8.1 |
| LV-R359 | S | While a redraw or an update is open, `wimp_get_picture()` shall give its pixels, its graphics window and its place on the screen; otherwise it shall return 0. | K06 8.1 |
| LV-R89 | E | When Wimp_BlockCopy is called, the register layer shall force a redraw of the destination box. | K06 8.1 |
| LV-R90 | E | When Wimp_ForceRedraw is called with R1 = "TASK" and R0 not -1, the register layer shall read the task's indirected titles again and redraw them. | K06 5.1 |
| LV-R91 | E | When Wimp_ForceRedraw is called otherwise, the register layer shall force a redraw of R0's window over the box in R1 to R4. | K06 5.1 |

### 5.6 The caret, the pointer, drags and other window calls

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R100 | E | When Wimp_SetCaretPosition is called, the register layer shall pass R0 to R5 as window, icon, x, y, height and flags, and index. | K06 5.1 |
| LV-R101 | E | When Wimp_GetCaretPosition is called, the register layer shall write those six words to R1. | K06 5.1 |
| LV-R102 | E | When Wimp_GetPointerInfo is called, the register layer shall copy the pointer's state, in RISC OS's layout, to R1. | K06 5.1 |
| LV-R103 | E | When Wimp_DragBox is called with R1 of 0 or -1, the register layer shall stop the drag. | K06 5.1 |
| LV-R104 | E | When Wimp_DragBox is called with a block, the register layer shall take the type at +4, the box at +8 and the parent box at +24. | K06 5.1 |
| LV-R105 | E | When Wimp_SetExtent is called, the register layer shall give R0's window the box of four words at R1. | K06 5.1 |
| LV-R106 | E | When Wimp_GetWindowOutline is called, the register layer shall write the visible area with its furniture after the handle. | K06 5.1 |
| LV-R107 | E | When Wimp_ReadPalette is called with a block, the register layer shall write 20 words: the 16 Wimp colours, the border and three pointer colours, each &BBGGRRxx. | K06 5.1 |
| LV-R108 | E | When Wimp_ProcessKey is called, the register layer shall pass R0 to the typed layer. | K06 5.1 |
| LV-R109 | E | When Wimp_AutoScroll starts scrolling, the register layer shall read the block at R1, and when R0 bit 7 is set and scrolling is on, it shall fill that block. | K06 5.1 |
| LV-R110 | X | If Wimp_AutoScroll starts scrolling with no block, then the register layer shall return error &286. | K06 10 |
| LV-R111 | E | When Wimp_SlotSize is called, the register layer shall change nothing and return the sizes asked for, or 0x400000 for one not above 0, with R2 = 0x4000000. | K06 5.1 |

### 5.7 Menus

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R120 | E | When Wimp_CreateMenu is called with R1 of 0 or less, tested over the whole register, the register layer shall close the menus. | K06 5.1 |
| LV-R121 | E | When Wimp_CreateMenu is called with one of the program's window handles, the register layer shall open that window as a dialogue box at R2, R3. | K06 5.1 |
| LV-R122 | E | When Wimp_CreateMenu is called with a block, the register layer shall free the previous tree, build a new one from the block and open it at R2, R3. | K06 8.6 |
| LV-R123 | U | The menu builder shall follow at most 8 levels of submenu below the top menu and make at most 256 nodes. | K06-R17 |
| LV-R124 | E | When the menu builder meets a block it has already made a node for, it shall use that node. | K06-R17 |
| LV-R125 | U | The menu builder shall read at most 64 items in a menu, ending at the item with flag bit 7, and take a height of 0 as 44. | K06 8.6 |
| LV-R126 | U | The menu builder shall keep a mark, or a submenu word that is one of the program's windows, as a dialogue box and not dereference it. | K06-R17 |
| LV-R127 | U | The menu builder shall follow a submenu word, and read an indirected title, only where the bytes are readable as `swix_readable()` finds. | K06-R26 |
| LV-R128 | U | The menu builder shall limit an indirected item's text by its buffer length only for a writable item. | K06 8.6 |
| LV-R129 | U | The menu builder shall give the typed layer a writable item's buffer and validation string only where they are readable. | K06-R26 |
| LV-R360 | E | When a menu item's icon flags say sprite and not text, the menu builder shall give the sprite area that the item's indirected data names to the typed layer for the Wimp's pool (`wimp_area_sprites`), read the sprite's name into the item's text, and not read a validation string from the data's second word, which names that area. | K06 8.6 |
| LV-R130 | E | When Wimp_CreateMenu cannot make the tree, the register layer shall return error 0, "The menu could not be made". | K06 10 |
| LV-R131 | E | When Wimp_CreateSubMenu names a block that has a node, the register layer shall read the block again into that node and open it at R2, R3. | K06 8.6 |
| LV-R132 | E | When Wimp_CreateSubMenu names a block that has no node, the register layer shall build one and open it. | K06 8.6 |
| LV-R133 | E | When Wimp_CreateSubMenu names a mark or a window, the register layer shall open it as a dialogue box. | K06 8.6 |
| LV-R134 | E | When Wimp_DecodeMenu is called, the register layer shall write the texts of the chosen items, at most 10 levels, joined by "." and ended by CR, at most 254 characters. | K06 5.1 |
| LV-R135 | U | Wimp_DecodeMenu shall read each item's text as the menu builder does, limited by the buffer length only for a writable item. | K06 8.6 |
| LV-R136 | E | When Wimp_GetMenuState is called, the register layer shall write at most 10 indices, ending at -1, for R0 = 0 the highlighted items and for R0 = 1 the item at icon R3 of menu window R2. | K06 5.1 |

### 5.8 Templates

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R140 | E | When Wimp_OpenTemplate is called, the register layer shall free any open file and read the new one whole through `ro_host_path()`, trying the name with `,fec` if the name is not found. | K06 8.5 |
| LV-R141 | X | If the template file is not found, then Wimp_OpenTemplate shall return error &D6. | K06 8.5 |
| LV-R142 | X | If the file is larger than 64 MB, has no length that can be found, or reads short, then Wimp_OpenTemplate shall return error 0, "Template file '%s' could not be read". | K06 8.5 |
| LV-R143 | X | If no template file is open, then Wimp_LoadTemplate shall return error 0, "No template file is open". | K06 10 |
| LV-R144 | U | Wimp_LoadTemplate shall match the pattern at R5, at most 12 characters, against the index's window entries from R6 or the start, with `*` any run, `#` any one character and case ignored. | K06 8.5 |
| LV-R145 | X | If the entry's offset is outside the file, its size does not fit the rest of the file or is below 88 bytes, or its icon count does not fit its size, then Wimp_LoadTemplate shall return "Template '%s' is damaged". | K06-R15 |
| LV-R146 | E | When Wimp_LoadTemplate is called with R1 of 0 or less, the register layer shall return the block's size in R1, the indirected data's size in R2 and the next index position in R6. | K06 8.5 |
| LV-R147 | E | When Wimp_LoadTemplate loads a window, the register layer shall copy its 88-byte header and its icons to R1. | K06 8.5 |
| LV-R148 | E | When Wimp_LoadTemplate loads a window, the register layer shall copy each indirected item into the workspace from R2, a text at its whole buffer size and ended by CR, and store its new address from `swix_addr()`. | K06-R16 |
| LV-R149 | U | Wimp_LoadTemplate shall advance the workspace by each item's size rounded up to 4 bytes. | K06 8.5 |
| LV-R150 | X | If the workspace up to R3 is too small, then Wimp_LoadTemplate shall return error &2A0. | K06 8.5 |
| LV-R151 | U | Wimp_LoadTemplate shall set a loaded sprite-only icon's sprite area word to 1, the pool, unless it is 0 or -1. | K06 8.5 |
| LV-R152 | U | Wimp_LoadTemplate shall leave an item's address 0 when the file's offset for it lies outside the window. | K06-R15 |
| LV-R153 | E | When R4 is a count array, Wimp_LoadTemplate shall replace each font number with a Font Manager handle from Font_FindFont and count the handle, up to 255. | K06-R16 |
| LV-R154 | E | When R4 is 0 or -1, Wimp_LoadTemplate shall keep the file's font numbers. | K06-R16 |
| LV-R155 | E | When Wimp_LoadTemplate finds a window, it shall return R2 the next free workspace byte and R6 the next index position. | K06 8.5 |
| LV-R156 | E | When the pattern held a wildcard, Wimp_LoadTemplate shall write the found name, ended by CR, to R5. | K06 8.5 |
| LV-R157 | X | If no entry matches, then Wimp_LoadTemplate shall return R6 = 0 with the other registers as given and no error. | K06 8.5 |
| LV-R158 | E | When Wimp_CloseTemplate is called, the register layer shall free the open file. | K06 5.1 |

### 5.9 Messages, RAM transfer and the poll block

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R160 | E | When Wimp_SendMessage of reason 17, 18 or 19 is not a RAMFetch to a task, the register layer shall send a copy of the block's first 20 to 256 bytes, clamped, with the rest 0. | K06 5.1 |
| LV-R161 | E | When such a message is sent, the register layer shall write the sender and reference the Wimp fills in back to words 1 and 2 of the block. | K06 5.1 |
| LV-R162 | E | When a RAMFetch is sent with reason 17 or 18 to a handle above 0 that is not a window, the register layer shall send it with `wimp_ram_fetch()`, the buffer from `swix_bp()` of +20 and the length at +24. | K06 8.7 |
| LV-R163 | E | When a RAMFetch is sent so, the register layer shall write the task handle and the new reference into words 1 and 2 and keep the reference with the buffer address. | K06 8.7 |
| LV-R164 | U | The register layer shall keep 16 RAMFetch records, using a free one first and, when all are in use, overwriting them in turn. | K06 8.7 |
| LV-R165 | E | When a RAMTransmit arrives whose `your_ref` matches a record, the register layer shall put the program's buffer address at +20 of the poll block. | K06-R19 |
| LV-R166 | E | When the program's RAMFetch comes back unanswered as reason 19 with a matching `my_ref`, the register layer shall put the buffer address at +20. | K06-R19 |
| LV-R167 | X | If Wimp_TransferBlock's R0 is not the calling task, then the register layer shall return error &1E6. | K06-R21 |
| LV-R168 | X | If Wimp_TransferBlock's length in R4 is below 0, then the register layer shall return error &1E6. | K06 5.1 |
| LV-R169 | E | When Wimp_TransferBlock is accepted, the register layer shall send R4 bytes from R1 to task R2's address R3. | K06 5.1 |
| LV-R170 | E | When a Message_MenuWarning arrives for a node built from a block, the register layer shall put that block's address at +20. | K06-R18 |
| LV-R171 | E | When a message of reason 17 or 18 names a file, the register layer shall replace the name at +44 with its RISC OS name and set the size word to `(44 + len + 1 + 3) & ~3`. | K06-R20 |
| LV-R172 | U | The register layer shall read such a name from +44 up to its zero byte within the message's 256 bytes, keeping at most 211 characters. | K06 8.8 |
| LV-R173 | U | The register layer shall make a Linux path the canonical name with `ro_canonical_name()`, and any other name with `ro_riscos_name()`. | K06 8.8 |
| LV-R174 | X | If the RISC OS name does not fit, then the register layer shall leave the Linux path in place and write a line to standard error. | K06 8.8 |

### 5.10 Sprites, the pointer and colours

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R180 | X | If Wimp_SpriteOp names a sprite the pool does not hold, then the register layer shall return error &86. | K06 5.1 |
| LV-R181 | E | When Wimp_SpriteOp reason 24 is called, the register layer shall do nothing. | K06 5.1 |
| LV-R182 | E | When Wimp_SpriteOp reason 36 is called with R3 bit 4 clear, the register layer shall make the sprite the pointer with its active point at R4, R5. | K06 5.1 |
| LV-R183 | E | When Wimp_SpriteOp reason 40 is called, the register layer shall return the size in pixels in R3 and R4, R5 = 0 and R6 = 28. | K06 5.1 |
| LV-R184 | O | Where `swix_pool_sprite_plot_hook` is set, Wimp_SpriteOp plots 28, 34, 48 to 50 and 52 shall go to it, with the scale block at R6 for 50 and 52. | K06 5.1 |
| LV-R185 | X | If Wimp_SpriteOp is any other reason, or a plot with no plot hook, then the register layer shall record it with `swix_part()` and return error &1E6. | K06 10 |
| LV-R186 | E | When Wimp_SetPointerShape is called with shape 0, the register layer shall do nothing and return no error. | K06 10 |
| LV-R187 | X | If Wimp_SetPointerShape has shape data in R1 other than -1, then the register layer shall return error &1E6. | K06 5.1 |
| LV-R188 | E | When Wimp_SetPointerShape is called with shape 1 and no data, the register layer shall restore the Wimp's pointer. | K06 5.1 |
| LV-R189 | E | When DragASprite_Start is called, the register layer shall read R4's box only when flags bits 4 and 5 are 2. | K06 12 |
| LV-R190 | U | DragASprite_Start shall take R1 of 0 or 1 as the pool and pass a program's area, after the checks of LV-R07, as its bytes from its second word to its free offset. | K06 5.1 |
| LV-R191 | X | If DragASprite_Start has no sprite name or no start box, then the register layer shall return error &1E6. | K06 10 |
| LV-R192 | E | When Wimp_SetColour is called, the register layer shall set the graphics colour to the Wimp colour R0 & 15, as the background when R0 bit 7 is set. | K06 5.1 |
| LV-R193 | E | When Wimp_SetColour is called and no colour hook has been set, the register layer shall install the default VDU's. | K06 5.3 |
| LV-R194 | E | When Wimp_SetFontColours is called with a colour hook, the register layer shall pass R2 as the foreground and R1 as the background with `which` = 1. | K06 5.1 |
| LV-R361 | E | When Wimp_SetColour is called and `swix_textop_colour` is set, the register layer shall give it the colour too, so that Wimp_TextOp paints in it. | K06 5.1 |

### 5.11 The default VDU: the picture

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R200 | E | When a redraw begins, the default VDU shall make a picture of `(x1 - x0) / 2` by `(y1 - y0) / 2` pixels for the visible area. | K06 7.3 |
| LV-R201 | X | If the picture's size is 0 or less, or above 8192, either way, then the default VDU shall refuse the redraw. | K06-R25 |
| LV-R202 | E | When a redraw begins, the default VDU shall set palette entry 0 to the work area's colour and every pixel to entry 0, and clear the layer. | K06-R09 |
| LV-R203 | E | When a redraw begins, the default VDU shall send its drivers VDU 29 with the negated corner (x0, y0), then VDU 5. | K06 8.2 |
| LV-R204 | E | When a redraw begins, the default VDU shall send VDU 23,16,&40,&BF, so that VDU 5 text is clipped and not wrapped. | K06 8.2 |
| LV-R205 | E | When a redraw begins, the default VDU shall send VDU 23,17,7,6,8,0,16,0, so that VDU 5 characters are 8 by 16 pixels. | K06 8.2 |
| LV-R206 | E | When a redraw begins, the default VDU shall set the graphics foreground to black. | K06 8.2 |
| LV-R207 | O | Where screen memory has been given and sized, the default VDU shall fill the redraw's box in it with the background colour when the redraw begins. | K06 8.2 |
| LV-R208 | O | Where screen memory is in use, the default VDU shall copy over the picture every pixel of the box that differs from the fill colour when the redraw ends. | K06 8.3 |
| LV-R209 | O | Where screen memory is in use and the screen's edge cut the redraw's box, the default VDU shall report the part written through `swix_vdu_screen_cut()`. | K06 8.2 |
| LV-R210 | U | `swix_screen_start()` shall return the screen memory's address and record the size only when `w * h * 4` bytes fit, and 0 otherwise. | K06 5.4 |
| LV-R211 | U | The default VDU shall hold each control code until its parameters arrive, with the counts of K06 7.4. | K06 7.4 |
| LV-R212 | S | While a picture is active, the default VDU shall drop VDU 22. | K06 15 |
| LV-R213 | E | When a redraw ends, the default VDU shall return the picture as 0xAARRGGBB, top row first, each pixel from the layer where its entry is LAYER and from the palette otherwise. | K06 8.3 |
| LV-R214 | U | The picture's pixels shall stay valid until the next redraw ends. | K06 9 |
| LV-R215 | E | When a program's standard output is written during a picture, `swix_vdu_stdout()` shall draw it there with each newline as LF CR. | K06 5.4 |
| LV-R362 | E | When VDU 24 comes while a rectangle is being printed, the default VDU shall cut the graphics window to the picture before it gives it to the drivers, and ignore only one whose left is past its right or whose bottom is past its top. | K06 7.6 |

### 5.12 The default VDU: colours and the layer

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R220 | U | The default VDU shall give each colour the program asks for the palette entry that holds it exactly, or the next of entries 1 to 253. | K06-R10 |
| LV-R221 | E | When the next entry would be 254, the default VDU shall flatten the picture, give out entries again from 1, and give the current foreground and background entries 1 and 2. | K06-R10 |
| LV-R222 | E | When VDU 18 has an action from 0 to 7, the default VDU shall set the colour a 256-colour mode would give, `((bits of c) << 2 \| t >> 6) * 17` for each of red, green and blue. | K06 8.2 |
| LV-R223 | E | When VDU 23,17,2 or 3 sets a tint after a VDU 18, the default VDU shall set that colour again with the new tint. | K06 8.2 |
| LV-R224 | E | When VDU 18 has an action of 8 or more, the default VDU shall pass it to the drivers. | K06 8.2 |
| LV-R225 | E | When the foreground is set with GCOL action 3 or 4, the default VDU shall flatten and then plot MARK, with `mark_rgb` the colour for 3 and &FFFFFF for 4. | K06-R12 |
| LV-R226 | E | When the picture is flattened while marking, the default VDU shall EOR the layer under each MARK pixel with `mark_rgb`. | K06-R12 |
| LV-R227 | U | The default VDU shall treat any other action on the foreground, and every action on the background, as action 0. | K06 8.3 |
| LV-R228 | E | When `swix_vdu_canvas()` is called during a picture, the default VDU shall flatten if anything has changed and give the layer, the graphics window in pixels, the origin, the eigen factors and the graphics cursor. | K06-R11 |
| LV-R229 | U | Drawing into the layer shall lie over earlier VDU drawing and under later VDU drawing. | K06-R11 |
| LV-R230 | X | If `swix_vdu_canvas()` is called with no picture, then the default VDU shall return 0. | K06 5.4 |
| LV-R231 | E | When PLOT 185 to 187 or 189 to 191 comes with a layer, the default VDU shall flatten, fill a move's source with the background colour, and copy the source's pixels to the destination in the layer, clipped to the graphics window. | K06 8.2 |
| LV-R232 | E | When the default VDU has copied a block itself, it shall give the drivers only a move to the same point. | K06 8.2 |
| LV-R233 | E | When a line or flood fill (PLOT groups 9, 11, 13, 15, 16, 17) comes with a layer and no marking, the default VDU shall first give layer pixels of the foreground or background colour those colours' entries. | K06 8.2 |
| LV-R234 | S | While a picture is a redraw's, `swix_vdu_var()` shall give Log2BPP and Log2BPC 5, NColour -1 and ModeFlags 0. | K06 8.3 |
| LV-R235 | U | `swix_vdu_status()` shall give bit 5 while VDU 5 is on in a picture, and 0 otherwise. | K06 5.4 |
| LV-R236 | E | When `swix_vdu_take()` is called with something drawn since the last take, no marking and output not switched, the default VDU shall flatten, hand over the layer and set it to the clear colour. | K06 5.4 |
| LV-R237 | E | When ColourTrans_SetGCOL is called during a picture, the default VDU shall set the colour with R3 bit 7 choosing the background and action R4 & 7, and return R0 = the colour >> 8. | K06 5.2 |
| LV-R238 | E | When ColourTrans_SetGCOL is called with no picture and the stream going to GraphTask (LV-R261), the default VDU shall write VDU 18 with R4 & 7 and the GCOL, its bit 7 set for bit 7 of R3, then VDU 23,17,2 (3 for the background) with the tint, of the nearest of a 256-colour mode's colours to R0, as ColourTrans finds it with its default loadings, and return R0 = the GCOL number ColourTrans gives there, its bits 0 and 1 the tint and its bits 2 to 7 the GCOL, as RISC OS 5.30 does in such a mode. With no picture and no such stream, it shall write nothing and return R0 = 0. | K06 5.2 |
| LV-R239 | U | ColourTrans_SetGCOL shall return R2 = 3. | K06 5.2 |
| LV-R363 | E | When `swix_vdu_text_colour()` is called during a picture, the default VDU shall send VDU 17 and its tint for the palette entry that holds the colour. | K06 5.4 |

### 5.13 The default VDU: output to a sprite

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R240 | E | When `swix_vdu_target_begin()` is called, the default VDU shall save the redraw's state and make the sprite's picture the output, with the layer the sprite's pixels and every screen pixel LAYER. | K06-R13 |
| LV-R241 | X | If output is already switched to a sprite, or the size is 0 or less or above 8192 either way, then `swix_vdu_target_begin()` shall return -1. | K06-R25 |
| LV-R242 | E | When output is switched to a sprite, the default VDU shall set the foreground to the palette's last entry, or white, and the background to entry 0, or black. | K06 8.4 |
| LV-R243 | S | While output is switched to a sprite with a palette, a GCOL or colour number shall mean an entry of that palette. | K06 8.4 |
| LV-R244 | S | While output is switched to a sprite of 16 bits a pixel, `swix_vdu_number_colour()` shall read a number as 5:6:5 when NColour is 65535 and mode flag bit 7 is set, 4:4:4 when NColour is 4095, and 1:5:5:5 otherwise. | K06 8.4 |
| LV-R245 | S | While output is switched to a sprite of 32 bits a pixel, `swix_vdu_number_colour()` shall read a number as &BBGGRR. | K06 8.4 |
| LV-R246 | S | While output is switched to a deep sprite whose mode flags have bit 14, `swix_vdu_number_colour()` shall swap red and blue. | K06 8.4 |
| LV-R247 | E | When `swix_vdu_target_end()` is called, the default VDU shall flatten, copy the pixels out and restore the saved state. | K06-R13 |
| LV-R248 | S | While output goes to the screen, `swix_vdu_number_colour()` shall read a number as &00BBGGRR. | K06 5.4 |
| LV-R364 | S | While output is switched to a sprite, `swix_vdu_target_pixels()` shall flatten and give the picture so far, which the caller may write, and `swix_vdu_target_drawn()` shall say whether anything may have been drawn since it was last asked. With no switch they shall give 0. | K06 8.4 |

### 5.14 Output outside a picture, and the screen banks

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R260 | U | The default VDU shall send all VDU output through `out()`, which feeds it to the picture while one is active. | K06 8.9 |
| LV-R261 | S | While no picture is active and the stream goes to GraphTask (`ROSLIN_TARGET` is `graphtask`, and the program is not the shell of a Task window's session, which `ROSLIN_OUTKIND_SHELL` names by its process number), the default VDU shall write its output unchanged to standard output and flush it. | K06-R14 |
| LV-R262 | S | While no picture is active and the stream does not go to GraphTask, the default VDU shall write printable bytes to standard output, one newline for each LF, CR, LF CR or CR LF, and drop other control codes. | K06-R14 |
| LV-R263 | U | The default VDU shall read `ROSLIN_TARGET` and `ROSLIN_OUTKIND_SHELL` once. | K06 11 |
| LV-R365 | E | When the default VDU writes to GraphTask's stream, it shall first tell a Task window's session that the program writes VDU codes (`outkind_vdu()`), so that the session shows a screen. | K06 8.9 |
| LV-R264 | E | When `swix_vdu_bank()` is called with no picture and the stream going to GraphTask, the default VDU shall write `VDU 23,31,"R","L",op,value,0,0,0,0`. | K06 8.10 |
| LV-R265 | S | While a picture is active or the stream does not go to GraphTask, `swix_vdu_bank()` shall do nothing and return 0. | K06 8.10 |
| LV-R266 | E | When a WAIT is sent, the default VDU shall sleep on `CLOCK_MONOTONIC` until 20 ms after the time given to the previous WAIT. | K06 8.10 |
| LV-R267 | E | When that time has passed already, the default VDU shall return at once and time the next WAIT from the present. | K06 8.10 |
| LV-R354 | E | When `swix_vdu_set_gcol()` is called with no picture and the stream going to GraphTask, the default VDU shall write the VDU 18 and the tint of LV-R238 for its colour, its background and its action: OS_SetColour, and a SetGCOL that BOX's ColourTrans module answers, set the screen's colour wherever RISC OS 5.30 is asked for it. | K06-R14 |
| LV-R355 | E | When `swix_vdu_number_colour()` is called with no picture and the stream going to GraphTask, it shall give the colour of that entry of a 256-colour mode's default palette, as RISC OS 5.30 reads a colour number in such a mode. | K06-R14 |

### 5.15 The VDU SWIs

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R280 | E | When OS_WriteC is called, the default VDU shall write the byte in R0. | K06 5.2 |
| LV-R281 | E | When OS_Write0 is called, the default VDU shall write the string up to its zero byte and return R0 past the zero. | K06 5.2 |
| LV-R282 | X | If OS_Write0 in a 32-bit-clean program names a string at or above 0x80000000, then the default VDU shall write nothing. | K06 12 |
| LV-R283 | E | When OS_NewLine is called, the default VDU shall write LF then CR. | K06 5.2 |
| LV-R284 | E | When OS_WriteN is called with R1 above 0, the default VDU shall write R1 bytes from R0. | K06 5.2 |
| LV-R285 | E | When OS_WriteI+n is called, the default VDU shall write the byte n. | K06 5.2 |
| LV-R286 | E | When OS_Plot is called, the default VDU shall write VDU 25 with R0's plot code and R1 and R2 as 16-bit coordinates. | K06 5.2 |

### 5.16 Mode variables

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R300 | U | The mode reader shall set the C flag for a mode or variable it does not know, and not return an error. | K06-R24 |
| LV-R301 | S | While output is switched to a sprite, the mode reader shall answer mode -1 for the sprite's mode. | K06 8.13 |
| LV-R302 | E | When mode -1 is asked for a variable below `MV_COUNT` with output on the screen, the mode reader shall answer from the picture where it keeps the variable and from the desktop otherwise. | K06 8.13 |
| LV-R303 | E | When mode -1 is asked for a variable of `MV_COUNT` or more with output on the screen, the mode reader shall pass the call to `so_read_mode_variable()`. | K06 8.13 |
| LV-R304 | U | The mode reader shall answer modes 0 to 53, with bit 7 ignored, from the kernel's table `vwstab`, but for LV-R366. | K06-R24 |
| LV-R366 | E | When a size variable (the screen's size, the line length, the window limits or the text's columns and rows) is asked for the mode that OS_Byte 135 gives as the desktop's, 28, the mode reader shall give the desktop's, at 8 bits a pixel. | K06 8.13 |
| LV-R305 | U | The mode reader shall read an odd mode of 256 or more as a sprite mode word, with its type in bits 27 to 30 and type 0 not known. | K06 8.13 |
| LV-R306 | U | The mode reader shall read a type-15 word with none of bits &F0000 and &E as RISC OS 5's, its type in bits 20 to 26 (1 to 18) and its eigen factors in bits 4 and 5 and 6 and 7, and one with any of them as type 6. | K06 8.13 |
| LV-R307 | U | The mode reader shall take an older word's eigen factors from its dpi, 180 giving 0, 90 giving 1, 45 giving 2 and 22 or 23 giving 3, and any other dpi not known. | K06 8.13 |
| LV-R308 | U | The mode reader shall give a sprite mode word of 8 bits a pixel NColour 255, as the kernel does. | K06 8.13 |
| LV-R309 | U | The mode reader shall not answer a sprite mode word's size variables, or the ModeFlags of a RISC OS 5 word with flags other than RGB and alpha. | K06 8.13 |
| LV-R310 | U | The mode reader shall not answer an even mode of 256 or more, or a numbered mode above 53 after bit 7 is dropped. | K06 8.13 |
| LV-R311 | U | `vdu_mode_vars()` shall give every mode variable of a mode the value the mode reader gives for it, but the table's size variables for mode 28. | K06 5.4 |
| LV-R312 | X | If `vdu_mode_vars()` is given an even mode of 256 or more, a numbered mode it lacks, or an older sprite word with a bad dpi, then it shall return error &19, &1ED or &719 in turn. | K06 10 |
| LV-R313 | U | `swix_modes.c` shall register its handler with a constructor, so that it answers only in programs that link it. | K06 8.13 |

### 5.17 The drivers: modes, text and banks

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R320 | U | The drivers shall produce the same screen memory as RISC OS 5.30 for the VDU stream cases of `tests/vdu-compare.py`. | K06-R22 |
| LV-R321 | U | The drivers shall hold each control code until its parameters arrive, with the counts of K06 7.4. | K06 5.5 |
| LV-R322 | U | The drivers shall support the numbered modes of K06 7.5, with the kernel's sizes, eigen factors and default palettes. | K06 7.5 |
| LV-R323 | X | If a mode is not supported, then the drivers shall use mode 28 and report it once on standard error with a line beginning `vdu:`. | K06 10 |
| LV-R324 | U | `set_screen(w, h)` shall give a screen of w by h pixels, otherwise as mode 28. | K06 5.5 |
| LV-R325 | U | The drivers shall act on the control codes as K06 7.6 lists them, and draw a printable byte from the font at the text cursor, or at the graphics cursor after VDU 5. | K06 7.6 |
| LV-R326 | U | The drivers shall write text only inside the screen, whatever its size and the text window. | K06 12 |
| LV-R327 | X | If VDU 28 gives a window whose left is beyond its right, whose top is below its bottom, or that does not fit the screen's 8 by 8 pixel cells, then the drivers shall ignore it. | K06 7.6 |
| LV-R328 | E | When VDU 19 comes with type 16, the drivers shall set the entry to the RGB value, and with a type below 16 to that standard colour. | K06 7.6 |
| LV-R329 | E | When VDU 23 defines a character from 32 to 255, the drivers shall use the new shape. | K06 7.6 |
| LV-R330 | X | If a VDU 23 code is not one the drivers act on, then they shall report it once on standard error. | K06 10 |
| LV-R331 | E | When the bank control code comes, the drivers shall take op 1 as the bank drawn in, op 2 as the bank shown and op 3 as nothing. | K06 5.6 |
| LV-R332 | U | `write_bank()` shall exchange `px` with `spare`, and `display_bank()` shall set the bank shown and `changed`. | K06 8.10 |
| LV-R333 | S | While the bank drawn in is not the bank shown, drawing shall not set `changed`. | K06-R23 |
| LV-R334 | U | `shown()` and `render()` shall give the bank shown. | K06-R23 |
| LV-R335 | E | When the mode changes, the drivers shall return to one bank. | K06 8.10 |
| LV-R336 | E | When VDU 7 comes, the drivers shall call `bell` if it is set. | K06 5.5 |
| LV-R367 | E | When the bank control code comes with op 4, the drivers shall add its characters, up to a zero byte, to a title of at most 255 characters, and with op 5 they shall give the title to `title`, if it is set, and start again. | K06 5.6 |

### 5.18 The drivers: plotting and colours

| id | pat. | requirement | trace |
|---|---|---|---|
| LV-R340 | U | The drivers shall plot PLOT groups 0 to 25 as K06 13 lists them, with the low two bits choosing no colour, the foreground, invert or the background, and bit 2 absolute coordinates. | K06 13 |
| LV-R341 | X | If a plot is of group 26 or more, then the drivers shall report it once and draw nothing. | K06 15 |
| LV-R342 | U | The drivers shall write no pixel outside the screen. | K06 12 |
| LV-R343 | U | The drivers shall clip every plot to the graphics window. | K06 13 |
| LV-R344 | X | If VDU 24 gives a graphics window that is not on the screen, then the drivers shall ignore it. | K06 7.6 |
| LV-R345 | U | The drivers' flood fill shall queue at most 16383 spans, and stop when the queue is full. | K06 13 |
| LV-R346 | U | The drivers shall apply GCOL actions 0 to 7, with bit 3 transparent where the colour equals the other one, as the kernel's SetColour does. | K06 3 |
| LV-R347 | U | The drivers shall give zero patterns for GCOL actions of 96 and above. | K06 15 |
| LV-R348 | E | When VDU 23,2 to 5 or 23,12 to 15 defines a colour pattern, the drivers shall make it as the kernel makes it. | K06 3 |
| LV-R349 | E | When VDU 23,17,7 sets VDU 5's size or spacing, the drivers shall draw VDU 5 characters at that size, scaling the glyph when it is not 8 by 8 or 8 by 16. | K06 7.6 |
| LV-R350 | U | `hline()` shall draw a span in the graphics foreground colour and action, clipped to the graphics window. | K06 5.5 |

## 6. Interfaces

K06 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| the Wimp SWIs on blocks | K06 5.1 |
| the VDU and mode SWIs | K06 5.2 |
| the C interface for runtimes (`swix_set_redraw()`, `swix_set_colour_hook()`) | K06 5.3 |
| the hooks for other parts of libriscos | K06 5.4 |
| the drivers' interface, `struct Vdu` | K06 5.5 |
| the bank control code | K06 5.6 |
| what it uses | K06 6 |
| the window block, kept state, the picture and the layer, parameter counts, modes, control codes | K06 7 |
| errors | K06 10 |
| settings | K06 11 |

`swix_vdu_var_program()` (OS_ReadVduVariables during a redraw, in the
screen's terms) and `swix_sprite_memory_hook` are also defined in
`swix_vdu.cpp`; `swix_os.c` and `swix_spriteplot.cpp` are
their users (K06 5.4).

## 7. Verification

The suites are rows of `tests/suites.tab` (K06 14).

| test | requirements |
|---|---|
| `tests/twinstest.cpp` (`twinstest`) | LV-R01, LV-R40, LV-R44, LV-R45, LV-R47, LV-R51, LV-R55, LV-R57, LV-R61, LV-R67, LV-R74, LV-R100, LV-R101, LV-R107 |
| `tests/vdubanktest.cpp` (`vdubanktest`) | LV-R331 to LV-R335 |
| `tests/vdu-compare.py` (on the farm, through `vduplay`) | LV-R320, LV-R322, LV-R325, LV-R340, LV-R346, LV-R348 |
| rosappstest part `cdraw` (`tests/cdraw.c`) | LV-R81 to LV-R85, LV-R202, LV-R206, LV-R220, LV-R225, LV-R226, LV-R228, LV-R229 |
| rosappstest part `tplfont` (`tests/tplfont.c`) | LV-R145, LV-R153, LV-R154 |
| rosappstest BASIC parts (`tests/WimpTest,fd1`, `tests/WimpDraw,fd1`) | LV-R40, LV-R64, LV-R122, LV-R131, LV-R134, LV-R147, LV-R148, LV-R170 |
| rosappstest parts for RISC OS's own programs (`lowmem`, `dao`, `drawdrag`, `edit`, `editkeys`, `editmenus`, `edittools`, `draw`, `drawtools`, `paint`, `libtest`) | LV-R02, LV-R23, LV-R87, LV-R109, LV-R165, LV-R171, LV-R182, LV-R231, LV-R233, LV-R240, LV-R247, LV-R282, LV-R302 |
| `tests/swistest.cpp` (`swistest`) | LV-R185 |
| `tests/setgcoltest.c` (`setgcoltest`) | LV-R238, LV-R239, LV-R354, LV-R355 |

Tests we want:

- text with VDU 4 in a picture or a sprite smaller than one character
  cell either way (LV-R326);
- a menu whose writable item names memory that is not mapped, and
  Wimp_DecodeMenu of an item whose buffer length is shorter than its
  text (LV-R129, LV-R135);
- a damaged template of each kind, a workspace one byte short, and a
  name not found (LV-R145, LV-R150, LV-R157);
- a seventeenth RAMFetch outstanding, and an unanswered RAMFetch back as
  reason 19 (LV-R164, LV-R166);
- Wimp_TransferBlock from another task and with a negative length
  (LV-R167, LV-R168);
- a message list: an unlisted message dropped, Message_Quit kept,
  Wimp_AddMessages and Wimp_RemoveMessages (LV-R23 to LV-R27);
- the window flag rules for old- and new-style flags and for title
  colour 255 below Wimp 3.80 (LV-R47, LV-R48);
- OS_ReadModeVariable for numbered modes, both forms of sprite mode word,
  a bad dpi and an even mode above 255, and `vdu_mode_vars()` against it
  (LV-R304 to LV-R311);
- output outside a redraw with each newline pair, and WAIT's pacing
  (LV-R262, LV-R266, LV-R267);
- OS_Write0 at 0xFF000000 in a 32-bit-clean program (LV-R282).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| LV-R326 | `Vdu::default_windows()` (`apps/graphtask/vdu.cpp`) sets the text window to `width / 8 - 1` by `height / 8 - 1` cells, which is -1 for a screen narrower or shorter than 8 pixels. `newline()` and VDU 10 then set `cy = tw_b - tw_t`, which is -1, and VDU 8 at the left sets `cx = tw_r - tw_l`, also -1. `glyph_at_cursor()` checks only `xx < width && yy < height`, so the next character is written at row -8 or column -8, before `px`'s storage. Such screens come from `set_screen()` through the default VDU: a redraw of a visible area under 16 OS units either way, or output switched to a sprite under 8 pixels either way, where `set_mode(28)` leaves VDU 5 off. Scenario: OS_SpriteOp 60 into a sprite of 32 by 4 pixels, then `printf("A\nB")` through `swix_vdu_stdout()`: "B" is written 8 rows before the heap buffer. |
| LV-R129 | `from_block()` (`libriscos/swix_wimp.c`) checks a writable item's buffer with `readable_bytes()` only before its own `ctrl_text()`; it sets `e->buffer` to `swix_bp(d[0])` and `e->validation` to `swix_bp(d[1])` whether or not they are readable. `wimp_create_menu()` (`libriscos/wimp.cpp`, the menu nodes' loop) then reads both at once with `ctrl_len()`. A writable item in a submenu that a program fills at Message_MenuWarning, whose text word is still a placeholder, ends the task at Wimp_CreateMenu. |
| LV-R135 | `wb_decode_menu()` limits an indirected item's text by its buffer length (`it[5] ? it[5] : 63`) for every item, where `from_block()` uses the length only for a writable item. StrongED gives 4 for every item, so a choice of its item "Display" decodes as "Disp". |
| LV-R311 | `from_sprite_word()` (`libriscos/swix_modes.c`) gives a sprite mode word of 8 bits a pixel NColour 63 (`ncolour[3] = 63`), where `sprite_word_var()`, the mode reader, gives 255 (`ncolour[3] = 255`), as the kernel's `NSM_ncol` does. For the word `(4 << 27) \| (90 << 14) \| (90 << 1) \| 1`, OS_ReadModeVariable's NColour is 255 and `vdu_mode_vars()`'s, which ColourTrans and the sprite code read, is 63. |

## 9. Known limitations

K06 15 lists them. Those that bear on these requirements:

- A redraw gives one rectangle, the visible area; Wimp_UpdateWindow and
  Wimp_BlockCopy become forced redraws, and what an update draws in its
  one rectangle is not shown (LV-R83, LV-R88, LV-R89), unless the program
  has asked for direct updates (LV-R356 to LV-R358).
- VDU 22 is dropped inside a picture (LV-R212).
- The drivers do not draw mode 7, modes of 64 thousand or 16 million
  colours, or PLOT 208 and above; VDU 23,7 and 23,8 and VDU 23,16's
  direction bits are not done (LV-R323, LV-R330, LV-R341).
- In the default VDU, GCOL actions 1, 2 and 5 to 7, and 3 and 4 on the
  background, store (LV-R227).
- Wimp_SetPointerShape with shape data is refused (LV-R187).
- Wimp_SpriteOp has only the reasons of LV-R181 to LV-R184, and its plots
  only in programs that link `swix_spriteplot.cpp`.
- Wimp_SlotSize changes nothing (LV-R111).
- Output can be switched to a sprite one level deep only (LV-R241).
- `bgs[]` holds 256 windows; past them Wimp_GetWindowInfo gives zeros and
  `swix_window_area()` gives 0 (LV-R43, LV-R56, LV-R59).
- A seventeenth outstanding RAMFetch overwrites a record, and the answer
  to the one overwritten does not get its address back (LV-R164).
- Wimp_SetFontColours does nothing with the default hooks (LV-R194).
- Wimp_SetIconState on an icon bar icon rebuilds it from its remembered
  flags and ignores the EOR and clear words (LV-R70).
- An even mode of 256 or more, which RISC OS reads as a mode selector, is
  not known (LV-R310).
- A block's counts and lengths that the program gives (a window's icon
  count, a message's size, a menu choice's indices) are trusted as RISC OS
  trusts them; a bad one can end only the task (HLD-R04).

## 10. Related documents

- [K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md): the design.
- [K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md): the typed calls.
- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md): the SWI table, `Wimp_Poll` and the 32-bit-clean process.
- [K07](../../../ROSLINSPEC/key/K07-swi-graphics.md): the graphics SWIs that draw into the picture.
- [K08](../../../ROSLINSPEC/key/K08-swi-system.md): OS_Byte and the VDU variables.
- [K15](../../../ROSLINSPEC/key/K15-bbc-basic.md): BBC BASIC's own hooks.
- [M06](../../../ROSLINSPEC/minor/M06-graphtask.md): GraphTask, which reads the raw stream.
- [wimpd/spec.md](../../wimpd/spec.md): the window server.
- [apps/runarm32/spec.md](../../apps/runarm32/spec.md): runarm32, which gives screen memory.

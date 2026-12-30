# The Wimp SWIs and VDU

## Introduction and Overview

A program written for RISC OS calls the Wimp with SWIs: a number, registers R0 to R9 and blocks of memory at RISC OS's byte offsets. ROSLIN answers these SWIs inside the program's own process, in the SWI layer of libriscos. There is no Wimp module. Instead, each handler reads the program's block, calls the C calls of `riscos_wimp.h` (see the chapter *The Wimp calls*), and writes the results back into the block and the registers.

The programs that reach the handlers are RISC OS C programs compiled for ROSLIN, which call `_swix()` or `_kernel_swi()`; BBC BASIC programs, through the interpreter's SWI bridge; Mojo programs, through their own table; and ARM programs under runarm32. This chapter describes each Wimp SWI as ROSLIN answers it, and the VDU that a program draws with during a redraw. Volume 1 describes the SWI layer itself: how a SWI is found, the X bit and errors.

The Wimp SWIs are handled in `libriscos/swix_wimp.c`, `libriscos/swix.c`, `libriscos/swix_classic.c`, `libriscos/swix_misc.c`, `libriscos/swix_report.c` and `libriscos/swix_fontmgr.cpp`. The default VDU is `libriscos/swix_vdu.cpp`.

## Technical details

### What the SWI layer keeps

The C calls hold windows and icons as ROSLIN needs them. The SWI layer keeps, in addition, only what they cannot hold:

- each icon's flags and data words as the program gave them, so that Wimp_GetIconState returns the program's own addresses;
- each window's first 88 bytes, for Wimp_GetWindowInfo (for up to 256 windows);
- the addresses of the program's menu blocks, so that Message_MenuWarning carries the program's submenu address at +20;
- the program's RAMFetch buffer addresses (16 at a time), so that a RAMTransmit carries the program's own address at +20;
- the open template file and the task's message list.

Every 32-bit address read from a block is turned into a host pointer before it is used.

### Window flags

Wimp_CreateWindow adjusts the flags as RISC OS 5.30's Wimp does, so that old-style flags give the same furniture as on RISC OS:

1. If the title foreground colour is 255 and the task knows a Wimp version below 380, both old and new furniture bits are cleared.
2. If bit 31 is clear, bits 24 to 30 are cleared; otherwise the old bits are cleared.
3. Bit 0 adds the back, close and title bits; bit 7 removes back and close.
4. Bit 2 adds the vertical bar and toggle-size bits; bit 2 or 3 adds the size bit; bit 3 adds the horizontal bar bit.
5. Without a title bar, back and close are cleared. Without a title bar or vertical bar, toggle-size is cleared. Without either scroll bar, the size icon is cleared.

Flag bit 4 makes the window auto-redraw, so the program receives no redraw requests for it.

### The redraw loop

A RISC OS program redraws a window by calling Wimp_RedrawWindow, drawing each rectangle it is given, and calling Wimp_GetRectangle until there are none. On ROSLIN there is one rectangle, the visible area.

1. Wimp_Poll returns Redraw_Window_Request and keeps it.
2. Wimp_RedrawWindow checks that the last event was a redraw for this window. It fills the block with the visible area and scroll offsets, and the rectangle at words 7 to 10 is the visible area. It starts a picture of the visible area, cleared to the work area's colour, and returns R0 = 1.
3. The program draws with VDU codes, OS_Plot, Wimp_SetColour, ColourTrans_SetGCOL and the drawing SWIs, in screen OS units.
4. Wimp_GetRectangle ends the picture, paints it into the window with the icons over it, and returns R0 = 0.

If the last event was not a redraw for this window, Wimp_RedrawWindow returns R0 = 0. A program that polls again without finishing the loop has its picture ended and painted at that poll. Wimp_BlockCopy forces a redraw of its box, which the program draws at its next poll. Wimp_UpdateWindow does the same, and its loop runs too, but what the program draws in that loop is not shown.

### The default VDU during a redraw

While a redraw is open, VDU output, OS_Plot and the colour calls draw into a private picture of the window's visible area. When the redraw starts:

- the picture is cleared to the work area's background (Wimp colour 255 is white);
- VDU 29 moves the origin so that screen coordinates land on the picture, and VDU 5 puts text at the graphics cursor;
- VDU 23,16 clips VDU 5 text at the edge, and VDU 23,17,7 makes characters 8 by 16 pixels (16 by 32 OS units), as the Wimp sets them;
- the foreground is black.

Each colour the program asks for is shown exactly, until 253 colours are in use. The picture is then flattened and drawing continues. Sprites, fonts and JPEG images drawn during the redraw lie over earlier VDU drawing and under later drawing. GCOL actions 3 and 4 on the foreground EOR or invert the colours already there. VDU 22, the mode change, is ignored. The picture may be at most 8192 by 8192 pixels.

Output written outside a redraw is sent to standard output, as printable bytes and newlines only, with other control codes discarded. When `ROSLIN_TARGET` is `graphtask`, as GraphTask sets it for the programs it runs, the bytes are sent unchanged to standard output, for GraphTask's VDU drivers.

The drivers do not draw mode 7 (teletext), modes of more than 256 colours, or PLOT 208 and above.

### Messages and file names

A task whose message list (Wimp_Initialise's R3, for a task that knows Wimp 3.00 or later) is not empty receives only the listed messages of reasons 17 and 18, and Message_Quit always. A message that names a file (DataSaveAck, DataLoad, DataLoadAck, DataOpen and PrintTypeOdd) reaches the program with a RISC OS name at +44, such as `HostFS::Home.$.Documents.Note`, and its size word adjusted to fit.

### The bank control code

ROSLIN defines one VDU sequence of its own, for programs run by GraphTask: `VDU 23,31,"R","L",op,value,0,0,0,0`. Op 1 selects the screen bank drawn in, op 2 the bank shown, and op 3 marks a wait for the next frame. OS_Byte 112, OS_Byte 113 and OS_Byte 19 send it when output goes to GraphTask, and do nothing during a redraw. A wait returns 20 ms after the previous one, so a program shows at most 50 frames a second.

### Errors

A handler's error is raised as RISC OS raises it when the program called the SWI without the X bit. Errors from the C calls keep the text of `wimp_error_message()`.

| Number | Cause |
|---|---|
| &288 | Illegal window handle; also Wimp_WhichIcon with no block |
| &286 | A bad pointer in R1, from Wimp_AutoScroll |
| &29E | Wimp_ReadSysInfo with a reason that is the Wimp's own |
| &D6 | The template file is not found |
| &2A0 | The template workspace is too small |
| &86 | The sprite is not in the pool |
| &1E6 | A case ROSLIN does not support, such as Wimp_SetPointerShape with shape data |
| 0 | General failures, such as "No template file is open" and "Template '%s' is damaged" |

A case that is not supported is recorded in the missing-SWI log.

## The SWIs

### `Wimp_Initialise` (&400C0)

**On entry**

| R0 | The last Wimp version the task knows, times 100 |
|---|---|
| R1 | "TASK" |
| R2 | The task's name |
| R3 | The message list, or 0 |

**On exit**

| R0 | 500 |
|---|---|
| R1 | The task handle |

**ROSLIN**

Calls `wimp_initialise()`. The name ends at any control character and is at most 63 characters, or "Task" if R2 is 0. A list in R3 is used only if R0 is 300 or more, and 0, -1 or an empty list means all messages. A version below 380 changes the window flag rule for title colour 255.

**Related SWIs**

Wimp_CloseDown, Wimp_AddMessages

### `Wimp_CreateWindow` (&400C1)

**On entry**

| R1 | The window block |
|---|---|

**On exit**

| R0 | The window handle |
|---|---|

**ROSLIN**

The flags are adjusted (see *Window flags*). The sprite area at +64 is added to the program's pool. Up to 256 icons are created from the block and remembered. An icon that the block marks as deleted is hidden and keeps its number. An indirected title or icon text becomes the program's own buffer, so that typed text is written to its memory.

### `Wimp_CreateIcon` (&400C2)

**On entry**

| R0 | For the icon bar, the priority or the icon to place beside |
|---|---|
| R1 | The window handle, then a 32-byte icon block |

**On exit**

| R0 | The icon's number |
|---|---|

**ROSLIN**

A window of -1 to -8 means the icon bar, as for `wimp_iconbar_create_icon()`. Priorities are not used.

### `Wimp_DeleteWindow` (&400C3)

**On entry**

| R1 | The window handle at +0 |
|---|---|

**ROSLIN**

Discards the remembered block and icons, then calls `wimp_delete_window()`.

### `Wimp_DeleteIcon` (&400C4)

**On entry**

| R1 | The window handle, then the icon's number |
|---|---|

**ROSLIN**

An icon in a negative window is deleted from the icon bar.

### `Wimp_OpenWindow` (&400C5)

**On entry**

| R1 | The open block |
|---|---|
| R2 | "TASK" for a nested open |
| R3 | The parent, or -1 for the top level |
| R4 | The link flags |

**ROSLIN**

R1 of 0 does nothing. With R2 "TASK" (&4B534154) the open is nested, and if R4 bit 0 is set, the word at R1+32 gives new window flags. See `wimp_open_window_nested_flags()`. If `wimpd` moved a window that was asked for past the edge of the screen, its new visible area is written back to the block.

### `Wimp_CloseWindow` (&400C6)

**On entry**

| R1 | The window handle at +0 |
|---|---|

### `Wimp_Poll` (&400C7)

**On entry**

| R0 | The mask |
|---|---|
| R1 | A 256-byte block |
| R3 | The poll word, if R0 bit 22 is set |

**On exit**

| R0 | The reason |
|---|---|
| R1 | The block, filled |

**ROSLIN**

Calls `wimp_poll_given()`, so file names remain RISC OS names, and null events are paced. A redraw that the program left open is ended first. Messages that are not in the task's list are discarded. With R0 bit 22, only a poll word of the program's own Worker pool wakes the wait. After the poll, the RAMFetch buffer addresses, submenu addresses and file names in the block are corrected.

### `Wimp_RedrawWindow` (&400C8)

**On entry**

| R1 | The window handle at +0 |
|---|---|

**On exit**

| R0 | 1 if there is a rectangle to draw, else 0 |
|---|---|

**ROSLIN**

Returns one rectangle, the visible area (see *The redraw loop*).

### `Wimp_UpdateWindow` (&400C9)

**On entry**

| R1 | The window handle, then a box in work area coordinates |
|---|---|

**On exit**

| R0 | 1 if there is a rectangle to draw, else 0 |
|---|---|

**ROSLIN**

Forces a redraw of the box, which the program draws at its next poll. It also returns one rectangle, the part of the box that is in the visible area, so that a program's update loop runs as on RISC OS. What the program draws in that loop is not shown. There is no rectangle if the window is closed, if the box is outside the visible area, or during a redraw or another update. !Paint asks for updates drawn at once, by a call of ROSLIN's own (`wimp_direct_updates`, not in the SDK). What it draws in the loop is then shown, and no redraw follows.

### `Wimp_GetRectangle` (&400CA)

**On exit**

| R0 | 0 |
|---|---|

**ROSLIN**

Ends the redraw and paints the picture, with the icons over it. After Wimp_UpdateWindow it ends the update.

### `Wimp_GetWindowState` (&400CB)

**On entry**

| R1 | The window handle at +0 |
|---|---|

**ROSLIN**

Writes the visible area, scroll offsets, the handle behind and the flags, with bit 16 set if the window is open. These are read from the mirror.

### `Wimp_GetWindowInfo` (&400CC)

**On entry**

| R1 | The window handle at +0; bit 0 set means no icons |
|---|---|

**ROSLIN**

Copies the stored 88-byte block and writes the state, flags, extent and icon count as they are now. Each icon has its present box and flags, with the program's own font handle in the top byte and its own data words.

### `Wimp_SetIconState` (&400CD)

**On entry**

| R1 | The window handle, the icon, the EOR word and the clear word |
|---|---|

**ROSLIN**

For window -1 or -2 it rebuilds the icon bar icon from its remembered buffers. An unknown icon bar icon is ignored, without an error.

### `Wimp_GetIconState` (&400CE)

**On entry**

| R1 | The window handle and the icon |
|---|---|

**ROSLIN**

Returns the present box and flags with the remembered data words, or up to 12 bytes of text for an icon that is not indirected. For window -1 or -2 it returns the icon bar icon's block as it was created, with its present x coordinates. An icon that the window does not have gives a block of zeros, without an error.

### `Wimp_GetPointerInfo` (&400CF)

**On entry**

| R1 | A 20-byte block |
|---|---|

**ROSLIN**

As `wimp_get_pointer_info()`. Over another task's work area the icon is -1.

### `Wimp_DragBox` (&400D0)

**On entry**

| R1 | The drag block, or 0 or -1 to stop |
|---|---|

**ROSLIN**

The type is at +4, the box at +8 and the parent box at +24. Types 5, 6 and 7 are supported, and any other type cancels the drag.

### `Wimp_ForceRedraw` (&400D1)

**On entry**

| R0 | The window handle, or -1 |
|---|---|
| R1 to R4 | The box |

**ROSLIN**

The form with R1 = "TASK" and R0 not -1 redraws the furniture, which reads the indirected titles again.

### `Wimp_SetCaretPosition` (&400D2)

**On entry**

| R0 | The window handle |
|---|---|
| R1 | The icon |
| R2, R3 | The offset |
| R4 | The height and flags |
| R5 | The index |

**ROSLIN**

As `wimp_set_caret_position_at()`.

### `Wimp_GetCaretPosition` (&400D3)

**On entry**

| R1 | A 24-byte block |
|---|---|

**ROSLIN**

Writes window, icon, x, y, height and flags, and index.

### `Wimp_CreateMenu` (&400D4)

**On entry**

| R1 | The menu block, a window handle, or 0 or less to close |
|---|---|
| R2, R3 | The top left |

**ROSLIN**

The tree is built from the program's blocks: at most 8 levels of submenu below the top menu, 256 nodes and 64 items a menu. A block seen before is reused, which handles shared submenus and loops. A submenu word above 0 and at most &8000, or one of the program's windows, is a dialogue box. Text typed into writable items is written to the program's buffers. R1 is tested over the whole register.

### `Wimp_DecodeMenu` (&400D5)

**On entry**

| R1 | The menu block |
|---|---|
| R2 | The selections, ended by -1 |
| R3 | A buffer |

**ROSLIN**

Writes the chosen items' texts joined by "." and ended by CR, at most 254 characters, from at most 10 selections.

### `Wimp_WhichIcon` (&400D6)

**On entry**

| R0 | The window handle |
|---|---|
| R1 | The block |
| R2 | The mask |
| R3 | The settings |

**ROSLIN**

At most 4097 words, ended by -1.

### `Wimp_SetExtent` (&400D7)

**On entry**

| R0 | The window handle |
|---|---|
| R1 | A box of four words |

### `Wimp_SetPointerShape` (&400D8)

**On entry**

| R0 | The shape number |
|---|---|
| R1 | The shape data, or -1 |

**ROSLIN**

Shape 0 is ignored. Shape data other than -1 gives error &1E6. Shape 1 with no data restores the Wimp's pointer. A program names a pool sprite with Wimp_SpriteOp 36 instead.

### `Wimp_OpenTemplate` (&400D9)

**On entry**

| R1 | The template file's name |
|---|---|

**ROSLIN**

Reads the whole file, trying the name with a `,fec` suffix if it is not found. A missing file gives &D6. A file larger than 64 MB, or one that cannot be read, gives "Template file '%s' could not be read".

### `Wimp_CloseTemplate` (&400DA)

**ROSLIN**

Frees the open file.

### `Wimp_LoadTemplate` (&400DB)

**On entry**

| R1 | The buffer, or 0 or less to ask for the sizes |
|---|---|
| R2 | The workspace for indirected data |
| R3 | The end of the workspace |
| R4 | The font reference counts, or -1 |
| R5 | The name, which may have wildcards |
| R6 | The position in the index to start from |

**On exit**

| R2 | The next free byte of workspace |
|---|---|
| R5 | The name found, if the name given has wildcards |
| R6 | The next position, or 0 if not found |

**ROSLIN**

`*` matches any run of characters and `#` any one, without regard to case; the name is at most 12 characters. When R1 is 0 or less, R1 returns the size of the window block and R2 the size of its indirected data, and nothing is loaded. A template whose offset, size or icon count does not fit the file gives "Template '%s' is damaged". Each indirected item is copied into the workspace and its new address stored. With a reference count array, each font is found with Font_FindFont and its handle stored in the icon. A workspace that is too small gives &2A0.

### `Wimp_ProcessKey` (&400DC)

**On entry**

| R0 | The key code |
|---|---|

**ROSLIN**

As `wimp_process_key()`.

### `Wimp_CloseDown` (&400DD)

**ROSLIN**

Closes the task and discards the remembered icons and window blocks.

### `Wimp_StartTask` (&400DE)

**On entry**

| R0 | A * command |
|---|---|

**On exit**

| R0 | The child's task handle, or 0 |
|---|---|

**ROSLIN**

The command is run in a new process, as OS_CLI would run it. A failure to start gives error &1E6 with its reason. See `wimp_start_task()` for when the call returns.

### `Wimp_ReportError` (&400DF)

**On entry**

| R0 | The error block |
|---|---|
| R1 | The flags |
| R2 | The application's name |
| R3 | The sprite's name (new style) |
| R4 | The sprite area (new style) |
| R5 | The extra buttons (new style) |

**On exit**

| R1 | The button chosen |
|---|---|

**ROSLIN**

Behaves as RISC OS 5.30's Wimp does. The title is "Error" with no name, the name alone with R1 bit 4, and otherwise "Message from" and the name. R4 is ignored, because the Wimp's pool is always used. A program error (error number with bit 31 set, &1Bxxxxxx, or one of the Wimp's list of program errors) is first shown as "\<name> may have gone wrong" with Describe, Quit and Continue; Quit with no code given returns 2 if the program allowed Cancel (R1 bit 1), and otherwise ends the task, as the Wimp does.

### `Wimp_GetWindowOutline` (&400E0)

**On entry**

| R1 | The window handle at +0 |
|---|---|

**ROSLIN**

Writes the visible area with the furniture after the handle.

### `Wimp_PollIdle` (&400E1)

**On entry**

| R0 | The mask |
|---|---|
| R1 | A 256-byte block |
| R2 | The monotonic time, in centiseconds, before which no null event is given |

**ROSLIN**

As Wimp_Poll, with the time converted to a wait. It is never paced.

### `Wimp_PlotIcon` (&400E2)

**On entry**

| R1 | An icon block, with its box in work area coordinates |
|---|---|

**ROSLIN**

Draws the icon into the redraw's picture.

### `Wimp_SetMode` (&400E3)

**ROSLIN**

Does nothing. The desktop's mode is chosen by the Display Manager, and a program cannot set it.

### `Wimp_SetPalette` (&400E4)

**ROSLIN**

Does nothing, like Wimp_SetMode.

### `Wimp_ReadPalette` (&400E5)

**On entry**

| R1 | A 20-word block |
|---|---|

**ROSLIN**

Writes the 16 Wimp colours, the border and the three pointer colours, each &BBGGRRxx, from a fixed table.

### `Wimp_SetColour` (&400E6)

**On entry**

| R0 | The Wimp colour; bit 7 selects the background |
|---|---|

**ROSLIN**

Sets the graphics colour for the redraw's picture, and the colour in which Wimp_TextOp 2 paints where the Font Manager is linked. Outside a redraw a program run by GraphTask sets the colour of its screen, and in any other program the graphics colour is not set.

### `Wimp_SendMessage` (&400E7)

**On entry**

| R0 | The reason: 17, 18 or 19 |
|---|---|
| R1 | The message block |
| R2 | The task or window handle, or 0 |
| R3 | The icon, if R2 is -2 |

**ROSLIN**

The length is clamped to 20 to 256 bytes, and the sender and reference are written back to words 1 and 2 of the block. A RAMFetch sent to a task takes the memory transfer path, with the program's buffer address remembered.

### `Wimp_CreateSubMenu` (&400E8)

**On entry**

| R1 | The submenu block or window handle |
|---|---|
| R2, R3 | The top left |

**ROSLIN**

The node already built for that address is reused.

### `Wimp_SpriteOp` (&400E9)

**On entry**

| R0 | The reason |
|---|---|
| R2 | The sprite's name |

**ROSLIN**

Works on the Wimp's pool. Reason 24 (select) does nothing. Reason 36 makes the sprite the pointer. Reason 40 gives the size in R3 and R4, no mask in R5 and mode 28 in R6. Reasons 28, 34, 48 to 50 and 52 plot, in programs that link the sprite plotter. A sprite that is not in the pool gives &86, and any other reason gives &1E6.

### `Wimp_BaseOfSprites` (&400EA)

**On exit**

| R0 | The ROM sprite area |
|---|---|
| R1 | The RAM sprite area |

**ROSLIN**

Both areas are empty. The Wimp's sprites belong to `wimpd` and are not in the program's memory.

### `Wimp_BlockCopy` (&400EB)

**ROSLIN**

Forces a redraw of the destination box.

### `Wimp_SlotSize` (&400EC)

**On exit**

| R0 | The current slot |
|---|---|
| R1 | The next slot |
| R2 | The free memory, &4000000 |

**ROSLIN**

Changes nothing, because a task's memory is that of its process. It returns the sizes asked for, or &400000.

### `Wimp_ReadPixTrans` (&400ED)

**ROSLIN**

Returns the scale factors and a translation table for a sprite of 16 colours or fewer, in which each entry is the GCOL nearest the colour, from the sprite's palette or the Wimp's.

### `Wimp_ClaimFreeMemory` (&400EE)

**On exit**

| R1 | 0 |
|---|---|
| R2 | 0 |

**ROSLIN**

There is no free memory to claim, so R0 = 1 returns none.

### `Wimp_CommandWindow` (&400EF)

**ROSLIN**

Does nothing. ROSLIN has no command window, and a request to open one is logged.

### `Wimp_TextColour` (&400F0)

**On entry**

| R0 | The Wimp colour; bit 7 selects the background |
|---|---|

**ROSLIN**

Sets the VDU 4 text colour, for use in a redraw.

### `Wimp_TransferBlock` (&400F1)

**On entry**

| R0 | The source task, which must be the calling task |
|---|---|
| R1 | The source address |
| R2 | The destination task |
| R3 | The destination address |
| R4 | The length |

**ROSLIN**

R0 must be the calling task, otherwise error &1E6 is returned. The bytes are passed through `wimpd` to the buffer named by the RAMFetch the destination task sent; R3 is the program's own buffer address, which the receiving task's SWI layer recognises. A length below 0 gives &1E6.

### `Wimp_ReadSysInfo` (&400F2)

**On entry**

| R0 | The item |
|---|---|

**ROSLIN**

The values are those of RISC OS 5.30's Wimp with CMOS at its defaults:

| Item | Answer |
|---|---|
| 0 | The number of tasks |
| 1 | The Wimp's mode, 28 |
| 2 | The sprite suffix, "22" |
| 3 | 1: the desktop is running |
| 4 | 0: writing left to right |
| 5 | R0 the task handle, R1 380 |
| 7 | 380, the Wimp's version |
| 8 | 0, 0: the desktop font is the system's |
| 11 | The application space's size |
| 17 | 50, the autoscroll pause |
| 21 | -1, -1, &5B: the text selection's settings |
| 23 | 32, 50: a drag's distance and time |
| 24 | 32, 100: a double click's distance and time |
| 25 | 100, 100: the submenu delays |
| 26 | 200, 100: the icon bar's scrolling speed and its increase |
| 29 | 1: sprites with alpha are drawn |

Items 9, 10, 12 to 14, 16 and 28 give 0 and are logged; items 6, 15, 18 to 20, 22 and 27 give &29E.

### `Wimp_SetFontColours` (&400F3)

**On entry**

| R1 | The background |
|---|---|
| R2 | The foreground |

**ROSLIN**

In a program that links the Font Manager it sets the font colours. In any other it does nothing with the default VDU, but a runtime that sets its own colour hook receives it.

### `Wimp_GetMenuState` (&400F4)

**On entry**

| R0 | 0 for the highlighted items, 1 for the item at R2, R3 |
|---|---|
| R1 | A buffer for at most 10 indices, ended by -1 |
| R2 | The menu window |
| R3 | The icon |

### `Wimp_RegisterFilter` (&400F5)

**ROSLIN**

Does nothing. Filters are the task's own (see `wimp_register_pre_filter()`).

### `Wimp_AddMessages` (&400F6)

**On entry**

| R0 | A list of message numbers, ended by 0 |
|---|---|

**ROSLIN**

The list holds at most 256 entries. It has no effect on a task that receives all messages.

### `Wimp_RemoveMessages` (&400F7)

**On entry**

| R0 | A list of message numbers, ended by 0 |
|---|---|

**ROSLIN**

It has no effect on a task that receives all messages.

### `Wimp_SetColourMapping` (&400F8)

**ROSLIN**

Does nothing, like Wimp_SetMode.

### `Wimp_TextOp` (&400F9)

**On entry**

| R0 | The reason in the low byte, and flags |
|---|---|
| R1 | The string, or the foreground |
| R2 | The count, or the background |
| R4, R5 | The baseline's left end, for reason 2 |

**ROSLIN**

Writes and measures text in the desktop font. Reason 0 sets the colours (&BBGGRR00; the background is kept but not used). Reason 1 returns a string's width in OS units in the desktop font. Reason 2 paints a string: with R0 bit 29, R4 and R5 are in the work area of the window being redrawn; bit 30 puts the baseline where the system font's would be; bit 28 centres it on R5; bit 31 right-justifies it to R4.

### `Wimp_SetWatchdogState` (&400FA)

**ROSLIN**

Does nothing. A task that does not poll costs the others nothing.

### `Wimp_Extend` (&400FB)

**On entry**

| R0 | The reason |
|---|---|

**ROSLIN**

Reason 11 returns the furniture's sizes (as `wimp_get_furniture()`). Reason 13 finds a sprite file to load. Reason 15 returns the three values of Wimp_SlotSize in 4 KB pages. Reasons 1 to 10, 12 and 14, which give the Wimp's own memory, are logged and do nothing. An unknown reason is not an error.

### `Wimp_ResizeIcon` (&400FC)

**On entry**

| R0 | The window handle |
|---|---|
| R1 | The icon |
| R2 to R5 | The new box |

### `Wimp_AutoScroll` (&400FD)

**On entry**

| R0 | The flags |
|---|---|
| R1 | The block |

**On exit**

| R0 | The state |
|---|---|

**ROSLIN**

Bit 7 reads the state. A null block when starting gives &286. Bit 3 (an icon's autoscroll) is not supported.

### `DragASprite_Start` (&42400)

**On entry**

| R0 | The flags |
|---|---|
| R1 | The sprite area, or 0 or 1 for the pool |
| R2 | The sprite's name |
| R3 | The box |
| R4 | The bounding box |

**ROSLIN**

As `dragasprite_start()`. R4 is read only when flags bits 4 and 5 are 2.

### `DragASprite_Stop` (&42401)

**ROSLIN**

As `dragasprite_stop()`.

### `TaskManager_Shutdown` (&42682)

**ROSLIN**

Does nothing when a program written for RISC OS calls it; the request is logged. Shutting the desktop down is the Task Manager's job. A ROSLIN program calls `taskmanager_shutdown()` (see the chapter *Desktop tasks*).

## The VDU and mode SWIs

| SWI | Number | ROSLIN |
|---|---|---|
| OS_WriteC | &00 | Writes the byte in R0 to the VDU |
| OS_Write0 | &02 | Writes a string ending in 0 |
| OS_NewLine | &03 | Writes LF then CR |
| OS_Plot | &45 | Writes VDU 25 with the plot code in R0 and the point in R1 and R2 |
| OS_WriteN | &46 | Writes R1 bytes from R0 |
| OS_WriteI | &100 + n | Writes the byte n |
| OS_ReadModeVariable | &35 | Answers for modes 0 to 53, for sprite mode words and for mode -1 (the current output); sets C for a variable it does not know |
| OS_ReadVduVariables | &31 | Answers with the values of the picture being drawn, or the desktop's |
| ColourTrans_SetGCOL | &40743 | Sets the graphics colour from &BBGGRR00; bit 7 of R3 selects the background and the low 3 bits of R4 are the action |

Mode -1 is the picture being drawn during a redraw, the sprite being drawn into after OS_SpriteOp 60, or the desktop otherwise. Volume 1, *System SWIs*, describes OS_CheckModeValid (&3F) and OS_ScreenMode (&65).

## Application notes

### A RISC OS program on ROSLIN

- The program keeps its templates, menus and redraw loop. Its redraw loop runs once, with the visible area.
- It reads its own icons back with Wimp_GetIconState as before. It cannot read another task's icons.
- Memory transfer works with its own buffer addresses, and the SWI layer and `wimpd` carry the bytes.
- File names in messages are RISC OS names, under `HostFS::`.
- Calls that would change the desktop for everyone (Wimp_SetMode, Wimp_SetPalette, TaskManager_Shutdown) do nothing.

# Desktop programs

A desktop program, which RISC OS calls a Wimp task, has its own windows on the desktop, takes part in the desktop's menus and drags, and shares the machine with other tasks. A BBC BASIC program becomes one by calling the window manager's SWIs with `SYS`. On ROSLIN those SWIs reach the window server, `wimpd`, so a BASIC desktop program is a real ROSLIN task, alongside programs written in C and other languages. This chapter describes the structure of such a program, the poll loop, drawing in a window, and the points where ROSLIN differs from RISC OS. [Declaritive](05-declaritive.md) offers a simpler way to create windows from a description.

## The structure of a task

Every desktop program has the same outline:

1. Call `Wimp_Initialise` to become a task.
2. Create its windows, and an icon on the icon bar if it has one.
3. Loop, calling `Wimp_Poll` to wait for the next event and handling it.
4. When it is told to quit, call `Wimp_CloseDown` and end.

```mermaid
sequenceDiagram
    participant P as BASIC program
    participant W as Window server
    P->>W: Wimp_Initialise
    W-->>P: task handle
    P->>W: Wimp_CreateWindow, Wimp_OpenWindow
    loop until quit
        P->>W: Wimp_Poll
        W-->>P: reason code and block
        P->>W: handle it, such as Wimp_RedrawWindow
    end
    P->>W: Wimp_CloseDown
```

### Wimp_Initialise

```basic
SYS "Wimp_Initialise", 310, &4B534154, "My task" TO , task%
```

| Register | In | Out |
|---|---|---|
| R0 | The last Wimp version the program knows, times 100: 310 or more | The Wimp's version |
| R1 | &4B534154, the word `TASK` | The task handle |
| R2 | The task's name, shown in the task manager | |
| R3 | The address of a list of messages to receive, or 0 for all | |

See also: [Wimp_Poll](#wimp_poll), [Wimp_CloseDown](#wimp_closedown), [SYS](../library/12-system.md#sys).

### Wimp_Poll

```basic
SYS "Wimp_Poll", mask%, block% TO reason%
```

`Wimp_Poll` returns when there is something for the task to do. R0 is a mask of events the task does not want, R1 is the address of a block of 256 bytes that receives the event's details, and the reason code is returned in R0:

| Reason | Event |
|---|---|
| 0 | Nothing happened: a null event, sent only when bit 0 of the mask is clear |
| 1 | A window needs redrawing |
| 2 | A window is to be opened, moved or resized |
| 3 | A window's close icon was clicked |
| 4, 5 | The pointer left or entered a window |
| 6 | A mouse click |
| 7 | A drag ended |
| 8 | A key was pressed in a window with the caret |
| 9 | A menu choice was made |
| 10 | A scroll request |
| 11, 12 | The caret left or entered a window |
| 13 | The poll word changed |
| 17, 18 | A message from another task, 18 asking for a reply |
| 19 | A message was not answered |

Set bit 0 of the mask unless the program needs null events, so that it uses no processor time while it waits. `Wimp_PollIdle` waits for a given time as well, for programs that do something regularly.

See also: [Wimp_Initialise](#wimp_initialise), [Declaritive_Dispatch](05-declaritive.md#declaritive_dispatch).

### Wimp_CloseDown

```basic
SYS "Wimp_CloseDown", task%, &4B534154
```

`Wimp_CloseDown` ends the task. Call it before the program ends.

See also: [Wimp_Initialise](#wimp_initialise), [Declaritive_CloseDown](05-declaritive.md#declaritive_closedown).

## A complete program

This program opens a window and draws in it. It ends when its window is closed or when the desktop asks it to quit.

```basic
REM > Circles
DIM blk% 255, win% 127
SYS "Wimp_Initialise", 310, &4B534154, "Circles" TO , task%
REM the window: visible area, scroll offsets, flags and colours
win%!0 = 200 : win%!4 = 200 : win%!8 = 900 : win%!12 = 700
win%!16 = 0 : win%!20 = 0 : win%!24 = -1 : win%!28 = &FF000002
win%?32 = 7 : win%?33 = 2 : win%?34 = 7 : win%?35 = 0
win%?36 = 3 : win%?37 = 1 : win%?38 = 12 : win%?39 = 0
REM the work area: 700 by 500 OS units
win%!40 = 0 : win%!44 = -500 : win%!48 = 700 : win%!52 = 0
REM the title: text, centred, in the title bar
win%!56 = &19 : win%!60 = 0 : win%!64 = 1 : win%!68 = 0
$(win% + 72) = "Circles"
win%!84 = 0
SYS "Wimp_CreateWindow", , win% TO handle%
blk%!0 = handle%
SYS "Wimp_GetWindowState", , blk%
blk%!28 = -1
SYS "Wimp_OpenWindow", , blk%
quit% = FALSE
REPEAT
  SYS "Wimp_Poll", 1, blk% TO reason%
  CASE reason% OF
    WHEN 1 : PROCredraw
    WHEN 2 : SYS "Wimp_OpenWindow", , blk%
    WHEN 3 : quit% = TRUE
    WHEN 17, 18 : IF blk%!16 = 0 THEN quit% = TRUE
  ENDCASE
UNTIL quit%
SYS "Wimp_CloseDown", task%, &4B534154
END

DEF PROCredraw
LOCAL more%, x0%, y0%, i%
SYS "Wimp_RedrawWindow", , blk% TO more%
x0% = blk%!4 - blk%!20 : y0% = blk%!16 - blk%!24
WHILE more%
  FOR i% = 1 TO 5
    SYS "ColourTrans_SetGCOL", (i% * 50) << 8 OR &FF000000, , , 0, 0
    CIRCLE FILL x0% + i% * 110, y0% - 250, 50
  NEXT
  SYS "Wimp_GetRectangle", , blk% TO more%
ENDWHILE
ENDPROC
```

Message 0, which reason 17 or 18 carries at offset 16 of the block, is `Message_Quit`. The desktop sends it to ask every task to end, for example when the user shuts down.

## Drawing in a window

A program draws its window's contents when the window server asks, with reason 1. It calls `Wimp_RedrawWindow`, then draws and calls `Wimp_GetRectangle` until there are no more rectangles to draw, as `PROCredraw` above does.

During the redraw, BASIC's own graphics statements draw in the window: `GCOL`, `MOVE`, `DRAW`, `CIRCLE`, `RECTANGLE`, `PRINT` after `VDU 5`, sprite plotting, fonts and the `Draw_` SWIs. Coordinates are screen coordinates in OS units, so a program converts its work area's coordinates with the window's position and scroll offsets, which `Wimp_RedrawWindow` returns in the block:

| Offset | Contains |
|---|---|
| 4, 8, 12, 16 | The visible area on the screen: left, bottom, right, top |
| 20, 24 | The scroll offsets x and y |
| 28 to 40 | The rectangle to draw in this pass |

The work area's origin is at screen x `blk%!4 - blk%!20` and screen y `blk%!16 - blk%!24`, and work area y coordinates are negative, going down from the top.

On ROSLIN, the engine captures the drawing of each redraw into a 32-bit sprite of half the visible area's size in OS units, that is, its size in pixels, and passes the sprite's pixels to the window server for the window. The sprite is at most 4096 by 4096 pixels. During the redraw, text is drawn at the graphics cursor, as with `VDU 5`.

`Wimp_SetColour` and `Wimp_SetFontColours` set BASIC's colours through ColourTrans, so the desktop's standard colours can be used as on RISC OS.

To change the window's contents at another time, call `Wimp_ForceRedraw` for the area, and draw in the next redraw. `Wimp_UpdateWindow` with `Wimp_GetRectangle` draws immediately.

## Menus, icons and the icon bar

- `Wimp_CreateMenu` opens a menu from a menu block. A menu choice arrives as reason 9, and `Wimp_DecodeMenu` converts it to text. `Wimp_CreateMenu` with R1 = -1 closes the menus.
- `Wimp_CreateIcon` creates icons in a window. With window handle -1 or -2 in the block, it creates an icon on the right or left of the icon bar.
- Clicks arrive as reason 6, with the window and icon under the pointer and the buttons: 4 SELECT, 2 MENU, 1 ADJUST.
- `Wimp_LoadTemplate` loads windows designed in a template file, after `Wimp_OpenTemplate` opens the file. The template file's name may be a RISC OS name, such as `<MyApp$Dir>.Templates`.

## Files and messages

Tasks exchange files with messages. When the user drags a file onto a window, the task receives `Message_DataLoad` (3) with the file's name at offset 44. When the user double-clicks a file of a type the task has said it handles, it receives `Message_DataOpen` (5). A save by dragging uses `Message_DataSave` (1) and `Message_DataSaveAck` (2).

The engine converts file names in `DataSaveAck`, `DataLoad`, `DataLoadAck` and `DataOpen` messages in both directions, so a program receives a name on one of its HostFS discs, and other tasks receive a Linux path. A name may be at most 211 bytes long.

```basic
WHEN 17, 18
  CASE blk%!16 OF
    WHEN 0 : quit% = TRUE
    WHEN 3 : file$ = FNzstring(blk% + 44) : PROCload(file$)
  ENDCASE
```

A name in a message ends with a zero byte, at which `$` does not stop. `FNzstring`, shown in [memory and indirection](../language/10-memory-and-indirection.md#the-string-operator), reads it up to the zero.

## Memory

A desktop program run alone starts with 640 KB. `Wimp_SlotSize` asks for more:

```basic
SYS "Wimp_SlotSize", 4 * 1024 * 1024, -1 TO size%
```

On ROSLIN's Linux builds, the engine resizes BASIC's memory as asked. If the memory is not available, the size is unchanged and the SWI does not fail, so check the size it returns. On the Mac build of ROSLIN, `Wimp_SlotSize` reports the size without changing it.

## Differences from RISC OS

| Area | On ROSLIN |
|---|---|
| `Wimp_ReadSysInfo` | Fails with error &1E6, `SWI &400F2 not known` |
| `Wimp_ReadPixTrans` | Returns scale factors from eigen factors only. The colour table gives the nearest colours for sprites of up to 16 colours, and leaves the numbers as they are for 256 |
| Redraws | Drawing is captured into a sprite of at most 4096 by 4096 pixels |
| Returned strings | Only the last 8 strings that the Wimp, Declaritive and Synth SWIs return stay valid |
| File names in messages | Converted for `DataSaveAck`, `DataLoad`, `DataLoadAck` and `DataOpen`, and in the throwback messages that an editor receives |
| A SWI the window server does not provide | Fails with error &1E6 and is logged |

## See also

- [Declaritive](05-declaritive.md), for windows built from a description, with much less code.
- [SWIs](02-swis.md), for calling SWIs and building blocks.
- [Running programs](../guide/03-running-programs.md#writing-a-desktop-application-in-basic), for packaging a desktop program as an application.

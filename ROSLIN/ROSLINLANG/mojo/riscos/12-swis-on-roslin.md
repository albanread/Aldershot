# SWIs on ROSLIN

This chapter lists every SWI that a Mojo program on ROSLIN can call, names the part of ROSLIN that answers it, and describes the SWIs that behave differently from RISC OS. A SWI that is not listed returns the error &1E6, `SWI &<number> is not known on ROSLIN`, when it is called through [riscos.swi](02-swi.md), and ends the program when it is called through a [generated binding](11-generated-modules.md).

## How a SWI is answered

A Mojo program's SWI reaches `rmj_swi` in `apps/mojo/mojo_os.c`, with ten 64-bit registers. It is answered by the first of these that recognises it:

1. **`mojo_os.c`'s own table.** These SWIs are answered first, whatever else recognises them.
2. **The RISC OS C libraries linked into the program**, for a SWI above &05 other than OS_Byte (&06), OS_ReadModeVariable (&35), ColourTrans_SetGCOL (&40743) and ColourTrans_SetTextColour (&40761). Each library registers its SWIs when the program starts: BOX's ColourTrans module, the Font Manager over ROSLIN's font renderer, OS_SpriteOp from BOX's sprite code and SpriteExtend, the Draw module, SpriteExtend's JPEG calls, the Territory Manager, the Worker pool, and libriscos's own SWIs, with the printer driver's and those for 3D scenes among them.
3. **`mojo_swis.c`'s table**, which answers through libriscos's typed calls: the Wimp, the hourglass, the kernel's output, input, command line, environment and variables, FileSwitch, the Font Manager's basic calls, MessageTrans and the Task Manager. The numbers &100 to &1FF are OS_WriteI.

The "Answered by" column in the tables below names the part that answers each SWI. "libriscos" is ROSLIN's RISC OS library, "mojo_os.c" and "mojo_swis.c" are ROSLIN's files for Mojo programs, and the other names are the RISC OS modules that ROSLIN links into a program.

After a call, any register whose value is from &80000000 to &FFFFFFFF is sign-extended. The C flag a SWI sets is kept for [`carry_set`](02-swi.md#carry_set).

## Console mode

Until a program calls Wimp_Initialise, or while no redraw is open, it is in console mode. In console mode the VDU output SWIs write their bytes to standard output unchanged, so that `!GraphTask` can draw them:

| SWI | In console mode |
|---|---|
| OS_WriteC, OS_WriteI | The byte |
| OS_Write0 | The string's bytes, without its terminator |
| OS_NewLine | Line feed and carriage return (10, 13) |
| OS_WriteN | The given number of bytes; a count of 0 or less writes nothing |
| OS_Plot | VDU 25 and the plot code and coordinates, six bytes |
| ColourTrans_SetGCOL | The nearest GCOL and tint of a 256-colour mode, as VDU 18 and VDU 23,17 |
| ColourTrans_SetTextColour | The nearest COLOUR and tint, as VDU 17 and VDU 23,17 |
| OS_Byte 19 | Waits, under `!GraphTask` until its next fiftieth of a second and elsewhere for 20 ms |
| OS_Byte 112, 113 | Chooses the screen banks; under `!GraphTask` its VDU drivers do it |
| OS_Byte 129 with a time | Reads one key from standard input within the time, or returns R2 = 255 if there is none |

Outside console mode, these SWIs draw through libriscos, into the window being redrawn.

## The SWIs mojo_os.c answers

| SWI | Number | Behaviour on ROSLIN |
|---|---|---|
| OS_ReadModeVariable | &35 | Answers for the desktop's screen, whatever mode is asked about. It reports 32 bits a pixel and two OS units a pixel each way, so the screen in pixels is the desktop's size in OS units halved. An unknown variable sets the C flag |
| OS_SWINumberToString | &38 | The name of a SWI that `mojo_os.c` or `mojo_swis.c` answers, with `X` in front for the X bit. Any other number returns `User` |
| OS_SWINumberFromString | &39 | The number of a SWI that `mojo_os.c` or `mojo_swis.c` answers; `X` in front sets the X bit. Any other name returns &1E6 `SWI name not known` |
| OS_ReadMonotonicTime | &42 | Centiseconds from Linux's monotonic clock, as a 32-bit value, sign-extended |
| OS_ReadMemMapInfo | &51 | R0 the page size, R1 the number of pages of memory |
| OS_ReadDynamicArea | &5C | Area 6, the free pool, only: R0 0, R1 and R2 the free memory in bytes, from Linux's `MemAvailable`. Any other area returns &1E6 `Unknown dynamic area`, because tasks on ROSLIN share no module area, screen memory or system sprite area |
| Wimp_ReportError | &400DF | Shows the error through libriscos. R1 on exit is the button chosen: 1 OK, 2 Cancel |
| TaskManager_EnumerateTasks | &42681 | 16 bytes a task: its handle, a pointer to its name, its memory in bytes and its flags. At most 64 tasks a call. The names are copied below 2 GB, into a 256 KB pool that is reused when full. A buffer with no room returns `TaskManager_EnumerateTasks: no room in the buffer` |
| ROSApps_LinuxPath | &C0206 | R0 a RISC OS name, R1 a buffer, R2 its size: writes the name's Linux path into the buffer. No name or no room returns &1E6 `ROSApps_LinuxPath: no name or no room` |
| Declaritive_Open | &C0384 | R0 a Declaritive window, R1 flags: opens it |
| Declaritive_Find | &C038E | R1 a window's name: R0 its handle, or 0 |

## The kernel

| SWI | Number | Answered by |
|---|---|---|
| OS_WriteC | &0 | mojo_swis.c |
| OS_Write0 | &2 | mojo_swis.c |
| OS_NewLine | &3 | mojo_swis.c |
| OS_ReadC | &4 | mojo_swis.c |
| OS_CLI | &5 | mojo_swis.c |
| OS_Byte | &6 | mojo_swis.c |
| OS_Word | &7 | mojo_swis.c |
| OS_ReadLine | &E | libriscos |
| OS_GetEnv | &10 | mojo_swis.c |
| OS_Exit | &11 | mojo_swis.c |
| OS_Mouse | &1C | libriscos |
| OS_ReadUnsigned | &21 | libriscos |
| OS_ReadVarVal | &23 | mojo_swis.c |
| OS_SetVarVal | &24 | mojo_swis.c |
| OS_GSTrans | &27 | mojo_swis.c |
| OS_ChangeDynamicArea | &2A | libriscos |
| OS_GenerateError | &2B | mojo_swis.c |
| OS_ReadEscapeState | &2C | libriscos |
| OS_ReadVduVariables | &31 | mojo_swis.c |
| OS_ReadPoint | &32 | libriscos |
| OS_CallAVector | &34 | libriscos |
| OS_ReadModeVariable | &35 | mojo_os.c |
| OS_SWINumberToString | &38 | mojo_os.c |
| OS_SWINumberFromString | &39 | mojo_os.c |
| OS_ValidateAddress | &3A | libriscos |
| OS_CheckModeValid | &3F | libriscos |
| OS_ChangeEnvironment | &40 | libriscos |
| OS_ReadMonotonicTime | &42 | mojo_os.c |
| OS_Plot | &45 | mojo_swis.c |
| OS_WriteN | &46 | mojo_swis.c |
| OS_HeapSort | &4F | libriscos |
| OS_ReadMemMapInfo | &51 | mojo_os.c |
| OS_SetECFOrigin | &56 | libriscos |
| OS_ReadSysInfo | &58 | libriscos |
| OS_CRC | &5B | libriscos |
| OS_ReadDynamicArea | &5C | mojo_os.c |
| OS_ScreenMode | &65 | libriscos |
| OS_DynamicArea | &66 | libriscos |
| OS_Memory | &68 | libriscos |
| OS_PlatformFeatures | &6D | libriscos |
| OS_ReadLine32 | &7D | libriscos |
| OS_HeapSort32 | &7F | libriscos |
| OS_ConvertHex1 | &D0 | libriscos |
| OS_ConvertHex2 | &D1 | libriscos |
| OS_ConvertHex4 | &D2 | libriscos |
| OS_ConvertHex6 | &D3 | libriscos |
| OS_ConvertHex8 | &D4 | libriscos |
| OS_ConvertCardinal1 | &D5 | libriscos |
| OS_ConvertCardinal2 | &D6 | libriscos |
| OS_ConvertCardinal3 | &D7 | libriscos |
| OS_ConvertCardinal4 | &D8 | libriscos |
| OS_ConvertInteger1 | &D9 | libriscos |
| OS_ConvertInteger2 | &DA | libriscos |
| OS_ConvertInteger3 | &DB | libriscos |
| OS_ConvertInteger4 | &DC | libriscos |
| OS_ConvertBinary1 | &DD | libriscos |
| OS_ConvertBinary2 | &DE | libriscos |
| OS_ConvertBinary3 | &DF | libriscos |
| OS_ConvertBinary4 | &E0 | libriscos |
| OS_ConvertSpacedCardinal1 | &E1 | libriscos |
| OS_ConvertSpacedCardinal2 | &E2 | libriscos |
| OS_ConvertSpacedCardinal3 | &E3 | libriscos |
| OS_ConvertSpacedCardinal4 | &E4 | libriscos |
| OS_ConvertSpacedInteger1 | &E5 | libriscos |
| OS_ConvertSpacedInteger2 | &E6 | libriscos |
| OS_ConvertSpacedInteger3 | &E7 | libriscos |
| OS_ConvertSpacedInteger4 | &E8 | libriscos |
| OS_ConvertFixedFileSize | &EB | libriscos |
| OS_ConvertFileSize | &EC | libriscos |
| OS_WriteI | &100 to &1FF | mojo_swis.c |


These behave differently on ROSLIN:

- **OS_ReadC** reads a character from standard input. At the end of the input it returns 27 and sets the C flag, as for Escape.
- **OS_CLI** runs the command through libriscos's command line. A failure returns the command's error text, or `The command failed`.
- **OS_GetEnv** returns in R0 the command line, built from the process's own arguments joined with spaces; in R1 &FFFFFFFF, for no memory limit; and in R2 the address of the five-byte time the program started.
- **OS_Exit** flushes standard output and ends the process. Its exit status is R2 when R1 holds "ABEX" (&58454241), and 0 otherwise.
- **OS_Byte** in console mode behaves as [console mode](#console-mode) describes. Otherwise libriscos answers it. A key scan (OS_Byte 129 with R2 = &FF) is always answered by libriscos.
- **OS_ScreenMode** has reasons 1 and 2, which read the mode, and **OS_Memory** has reason 8, the amount of memory.
- **OS_ReadDynamicArea**, **OS_ReadMemMapInfo** and **OS_ReadModeVariable** are answered by `mojo_os.c`, as above, before libriscos's versions.

## FileSwitch

| SWI | Number | Answered by |
|---|---|---|
| OS_File | &8 | mojo_swis.c |
| OS_Args | &9 | mojo_swis.c |
| OS_BGet | &A | mojo_swis.c |
| OS_BPut | &B | mojo_swis.c |
| OS_GBPB | &C | mojo_swis.c |
| OS_Find | &D | mojo_swis.c |
| OS_FSControl | &29 | mojo_swis.c |


The names are RISC OS names, which ROSLIN converts to Linux paths, as [RISC OS names and Linux paths](03-files.md#risc-os-names-and-linux-paths) describes. These behave differently on ROSLIN:

- **OS_GBPB** reasons 1 to 4 read and write open files. Reasons 9 and 10 read a directory: 9 the names, 10 each name with its catalogue information, word aligned. Names that start with `.`, Linux's hidden files, are omitted, and a wildcard in R6 matches with `*` and `#` in either case. A directory that does not exist returns &D6 `Directory '<name>' not found`. Any other reason returns &1E6 `OS_GBPB <n> is not on ROSLIN`.
- **OS_FSControl** has five reasons. 18 returns a file type's name, in R2 and R3 as eight characters padded with spaces. 25 renames and 26 copies, with bit 0 of R3 to copy a directory's contents. Both keep the object's `,xxx` type suffix, and a missing source returns &D6 `File '<name>' not found`. 31 returns a file type's number from its name or from three hexadecimal digits, or &1E6 `File type '<name>' not known`. 37 translates the system variables in a name, and R5 on exit is the spare room, negative if the buffer was too small. Any other reason returns &1E6 `OS_FSControl <n> is not on ROSLIN`.

## The Wimp

| SWI | Number | Answered by |
|---|---|---|
| Wimp_Initialise | &400C0 | mojo_swis.c |
| Wimp_CreateWindow | &400C1 | libriscos |
| Wimp_CreateIcon | &400C2 | mojo_swis.c |
| Wimp_DeleteWindow | &400C3 | mojo_swis.c |
| Wimp_DeleteIcon | &400C4 | mojo_swis.c |
| Wimp_OpenWindow | &400C5 | mojo_swis.c |
| Wimp_CloseWindow | &400C6 | mojo_swis.c |
| Wimp_Poll | &400C7 | mojo_swis.c |
| Wimp_RedrawWindow | &400C8 | Font Manager |
| Wimp_UpdateWindow | &400C9 | mojo_swis.c |
| Wimp_GetRectangle | &400CA | Font Manager |
| Wimp_GetWindowState | &400CB | mojo_swis.c |
| Wimp_GetWindowInfo | &400CC | mojo_swis.c |
| Wimp_SetIconState | &400CD | mojo_swis.c |
| Wimp_GetIconState | &400CE | mojo_swis.c |
| Wimp_GetPointerInfo | &400CF | mojo_swis.c |
| Wimp_DragBox | &400D0 | mojo_swis.c |
| Wimp_ForceRedraw | &400D1 | mojo_swis.c |
| Wimp_SetCaretPosition | &400D2 | mojo_swis.c |
| Wimp_GetCaretPosition | &400D3 | mojo_swis.c |
| Wimp_CreateMenu | &400D4 | mojo_swis.c |
| Wimp_DecodeMenu | &400D5 | mojo_swis.c |
| Wimp_WhichIcon | &400D6 | mojo_swis.c |
| Wimp_SetExtent | &400D7 | mojo_swis.c |
| Wimp_OpenTemplate | &400D9 | mojo_swis.c |
| Wimp_CloseTemplate | &400DA | mojo_swis.c |
| Wimp_LoadTemplate | &400DB | mojo_swis.c |
| Wimp_ProcessKey | &400DC | mojo_swis.c |
| Wimp_CloseDown | &400DD | mojo_swis.c |
| Wimp_StartTask | &400DE | mojo_swis.c |
| Wimp_ReportError | &400DF | mojo_os.c |
| Wimp_GetWindowOutline | &400E0 | mojo_swis.c |
| Wimp_PollIdle | &400E1 | mojo_swis.c |
| Wimp_PlotIcon | &400E2 | Font Manager |
| Wimp_SetMode | &400E3 | libriscos |
| Wimp_SetPalette | &400E4 | libriscos |
| Wimp_ReadPalette | &400E5 | mojo_swis.c |
| Wimp_SetColour | &400E6 | mojo_swis.c |
| Wimp_SendMessage | &400E7 | mojo_swis.c |
| Wimp_CreateSubMenu | &400E8 | mojo_swis.c |
| Wimp_SpriteOp | &400E9 | libriscos |
| Wimp_BaseOfSprites | &400EA | libriscos |
| Wimp_BlockCopy | &400EB | mojo_swis.c |
| Wimp_SlotSize | &400EC | mojo_swis.c |
| Wimp_ReadPixTrans | &400ED | libriscos |
| Wimp_ClaimFreeMemory | &400EE | libriscos |
| Wimp_CommandWindow | &400EF | libriscos |
| Wimp_TextColour | &400F0 | libriscos |
| Wimp_ReadSysInfo | &400F2 | libriscos |
| Wimp_SetFontColours | &400F3 | Font Manager |
| Wimp_RegisterFilter | &400F5 | libriscos |
| Wimp_AddMessages | &400F6 | mojo_swis.c |
| Wimp_RemoveMessages | &400F7 | mojo_swis.c |
| Wimp_SetColourMapping | &400F8 | libriscos |
| Wimp_TextOp | &400F9 | Font Manager |
| Wimp_SetWatchdogState | &400FA | libriscos |
| Wimp_Extend | &400FB | libriscos |
| Wimp_ResizeIcon | &400FC | mojo_swis.c |
| Wimp_AutoScroll | &400FD | mojo_swis.c |


These behave differently on ROSLIN:

- **Wimp_Initialise** ends console mode when it succeeds.
- **Wimp_Poll** and **Wimp_PollIdle** keep the event for a Wimp_RedrawWindow that follows, and end any redraw the program left open.
- **Wimp_RedrawWindow** begins the redraw's picture and returns the visible area as the only rectangle, and **Wimp_GetRectangle** paints it. Between them VDU output, OS_Plot, ColourTrans, Font_Paint and OS_SpriteOp plots draw into the window.
- **Wimp_AddMessages** and **Wimp_RemoveMessages** do nothing, because every message is delivered anyway.
- **Wimp_StartTask** starts the command as a task, and returns its handle in R0 if it is one.

## Graphics and fonts

| SWI | Number | Answered by |
|---|---|---|
| OS_SpriteOp | &2E | OS_SpriteOp |
| OS_ReadPalette | &2F | ColourTrans module |
| OS_RemoveCursors | &36 | Draw module |
| OS_RestoreCursors | &37 | Draw module |
| OS_ChangedBox | &5A | Draw module |
| OS_SetColour | &61 | ColourTrans module |
| Font_CacheAddr | &40080 | Font Manager |
| Font_FindFont | &40081 | Font Manager |
| Font_LoseFont | &40082 | Font Manager |
| Font_ReadDefn | &40083 | Font Manager |
| Font_ReadInfo | &40084 | Font Manager |
| Font_StringWidth | &40085 | Font Manager |
| Font_Paint | &40086 | Font Manager |
| Font_Caret | &40087 | libriscos |
| Font_ConverttoOS | &40088 | Font Manager |
| Font_Converttopoints | &40089 | Font Manager |
| Font_SetFont | &4008A | Font Manager |
| Font_CurrentFont | &4008B | Font Manager |
| Font_FutureFont | &4008C | Font Manager |
| Font_FindCaret | &4008D | Font Manager |
| Font_CharBBox | &4008E | Font Manager |
| Font_ReadScaleFactor | &4008F | Font Manager |
| Font_SetScaleFactor | &40090 | Font Manager |
| Font_ListFonts | &40091 | mojo_swis.c |
| Font_SetFontColours | &40092 | Font Manager |
| Font_SetPalette | &40093 | Font Manager |
| Font_ReadThresholds | &40094 | Font Manager |
| Font_SetThresholds | &40095 | Font Manager |
| Font_FindCaretJ | &40096 | Font Manager |
| Font_StringBBox | &40097 | Font Manager |
| Font_SetFontMax | &4009B | Font Manager |
| Font_ReadFontMax | &4009C | Font Manager |
| Font_SwitchOutputToBuffer | &4009E | Font Manager |
| Font_ReadFontMetrics | &4009F | Font Manager |
| Font_DecodeMenu | &400A0 | Font Manager |
| Font_ScanString | &400A1 | Font Manager |
| Font_SetColourTable | &400A2 | Font Manager |
| Font_CurrentRGB | &400A3 | Font Manager |
| Font_FutureRGB | &400A4 | Font Manager |
| Draw_ProcessPath | &40700 | Draw module |
| Draw_ProcessPathFP | &40701 | Draw module |
| Draw_Fill | &40702 | Draw module |
| Draw_FillFP | &40703 | Draw module |
| Draw_Stroke | &40704 | Draw module |
| Draw_StrokeFP | &40705 | Draw module |
| Draw_StrokePath | &40706 | Draw module |
| Draw_StrokePathFP | &40707 | Draw module |
| Draw_FlattenPath | &40708 | Draw module |
| Draw_FlattenPathFP | &40709 | Draw module |
| Draw_TransformPath | &4070A | Draw module |
| Draw_TransformPathFP | &4070B | Draw module |
| ColourTrans_SelectTable | &40740 | ColourTrans module |
| ColourTrans_SelectGCOLTable | &40741 | ColourTrans module |
| ColourTrans_ReturnGCOL | &40742 | ColourTrans module |
| ColourTrans_SetGCOL | &40743 | mojo_swis.c |
| ColourTrans_ReturnColourNumber | &40744 | ColourTrans module |
| ColourTrans_ReturnGCOLForMode | &40745 | ColourTrans module |
| ColourTrans_ReturnColourNumberForMode | &40746 | ColourTrans module |
| ColourTrans_ReturnOppGCOL | &40747 | ColourTrans module |
| ColourTrans_SetOppGCOL | &40748 | ColourTrans module |
| ColourTrans_ReturnOppColourNumber | &40749 | ColourTrans module |
| ColourTrans_ReturnOppGCOLForMode | &4074A | ColourTrans module |
| ColourTrans_ReturnOppColourNumberForMode | &4074B | ColourTrans module |
| ColourTrans_GCOLToColourNumber | &4074C | ColourTrans module |
| ColourTrans_ColourNumberToGCOL | &4074D | ColourTrans module |
| ColourTrans_ReturnFontColours | &4074E | ColourTrans module |
| ColourTrans_SetFontColours | &4074F | ColourTrans module |
| ColourTrans_InvalidateCache | &40750 | ColourTrans module |
| ColourTrans_SetCalibration | &40751 | ColourTrans module |
| ColourTrans_ReadCalibration | &40752 | ColourTrans module |
| ColourTrans_ConvertDeviceColour | &40753 | ColourTrans module |
| ColourTrans_ConvertDevicePalette | &40754 | ColourTrans module |
| ColourTrans_ConvertRGBToCIE | &40755 | ColourTrans module |
| ColourTrans_ConvertCIEToRGB | &40756 | ColourTrans module |
| ColourTrans_WriteCalibrationToFile | &40757 | ColourTrans module |
| ColourTrans_ConvertRGBToHSV | &40758 | ColourTrans module |
| ColourTrans_ConvertHSVToRGB | &40759 | ColourTrans module |
| ColourTrans_ConvertRGBToCMYK | &4075A | ColourTrans module |
| ColourTrans_ConvertCMYKToRGB | &4075B | ColourTrans module |
| ColourTrans_ReadPalette | &4075C | ColourTrans module |
| ColourTrans_WritePalette | &4075D | ColourTrans module |
| ColourTrans_SetColour | &4075E | ColourTrans module |
| ColourTrans_MiscOp | &4075F | ColourTrans module |
| ColourTrans_WriteLoadingsToFile | &40760 | ColourTrans module |
| ColourTrans_SetTextColour | &40761 | mojo_swis.c |
| ColourTrans_SetOppTextColour | &40762 | ColourTrans module |
| ColourTrans_GenerateTable | &40763 | ColourTrans module |
| ColourPicker_RegisterModel | &47700 | libriscos |
| ColourPicker_DeregisterModel | &47701 | libriscos |
| ColourPicker_OpenDialogue | &47702 | libriscos |
| ColourPicker_CloseDialogue | &47703 | libriscos |
| ColourPicker_UpdateDialogue | &47704 | libriscos |
| ColourPicker_ReadDialogue | &47705 | libriscos |
| ColourPicker_SetColour | &47706 | libriscos |
| ColourPicker_HelpReply | &47707 | libriscos |
| ColourPicker_ModelSWI | &47708 | libriscos |
| JPEG_Info | &49980 | SpriteExtend JPEG |
| JPEG_FileInfo | &49981 | SpriteExtend JPEG |
| JPEG_PlotScaled | &49982 | SpriteExtend JPEG |
| JPEG_PlotFileScaled | &49983 | SpriteExtend JPEG |
| JPEG_PlotTransformed | &49984 | SpriteExtend JPEG |
| JPEG_PlotFileTransformed | &49985 | SpriteExtend JPEG |
| JPEG_PDriverIntercept | &49986 | SpriteExtend JPEG |
| DragAnObject_Start | &49C40 | libriscos |
| DragAnObject_Stop | &49C41 | libriscos |


The Font Manager's Font_FindFont, Font_LoseFont, Font_ConverttoOS, Font_Converttopoints and Font_ScanString have second versions in `mojo_swis.c`, over the desktop's fonts, which answer only if the Font Manager is not linked. A program that uses the riscos package always has it.

## Territory and time

| SWI | Number | Answered by |
|---|---|---|
| OS_Heap | &1D | Territory |
| OS_ConvertStandardDateAndTime | &C0 | Territory |
| OS_ConvertDateAndTime | &C1 | Territory |
| Territory_Number | &43040 | Territory |
| Territory_NumberToName | &43043 | Territory |
| Territory_ReadCurrentTimeZone | &43048 | Territory |
| Territory_ConvertTimeToUTCOrdinals | &43049 | Territory |
| Territory_ReadTimeZones | &4304A | Territory |
| Territory_ConvertDateAndTime | &4304B | Territory |
| Territory_ConvertStandardDateAndTime | &4304C | Territory |
| Territory_ConvertStandardDate | &4304D | Territory |
| Territory_ConvertStandardTime | &4304E | Territory |
| Territory_ConvertTimeToOrdinals | &4304F | Territory |
| Territory_ConvertOrdinalsToTime | &43051 | Territory |
| Territory_WriteDirection | &43055 | libriscos |
| Territory_CharacterPropertyTable | &43056 | libriscos |
| Territory_LowerCaseTable | &43057 | libriscos |
| Territory_UpperCaseTable | &43058 | libriscos |
| Territory_Collate | &4305D | Territory |
| Territory_ReadSymbols | &4305E | Territory |
| Territory_NameToNumber | &43060 | libriscos |


Territory_ConvertDateAndTime takes the `%` codes that [`system.date_text`](04-system.md#date_text) lists. The territory's standard forms are `%24:%MI:%SE %DY-%M3-%CE%YR` for the date and time, and `%W3,%DY %M3 %CE%YR` for the date. Times are local times.

## Other modules

| SWI | Number | Answered by |
|---|---|---|
| HostFS_WriteC | &40102 | libriscos |
| Hourglass_On | &406C0 | mojo_swis.c |
| Hourglass_Off | &406C1 | mojo_swis.c |
| Hourglass_Smash | &406C2 | mojo_swis.c |
| Hourglass_Start | &406C3 | mojo_swis.c |
| Hourglass_Percentage | &406C4 | mojo_swis.c |
| MessageTrans_FileInfo | &41500 | mojo_swis.c |
| MessageTrans_OpenFile | &41501 | mojo_swis.c |
| MessageTrans_Lookup | &41502 | mojo_swis.c |
| MessageTrans_CloseFile | &41504 | mojo_swis.c |
| MessageTrans_ErrorLookup | &41506 | mojo_swis.c |
| MessageTrans_GSLookup | &41507 | mojo_swis.c |
| TaskManager_TaskNameFromHandle | &42680 | mojo_swis.c |
| TaskManager_EnumerateTasks | &42681 | mojo_os.c |
| TaskManager_Shutdown | &42682 | libriscos |
| Squash_Decompress | &42701 | libriscos |
| Portable_Idle | &42FC6 | libriscos |
| PDriver_Info | &80140 | libriscos |
| PDriver_SetInfo | &80141 | libriscos |
| PDriver_CheckFeatures | &80142 | libriscos |
| PDriver_PageSize | &80143 | libriscos |
| PDriver_SetPageSize | &80144 | libriscos |
| PDriver_SelectJob | &80145 | libriscos |
| PDriver_CurrentJob | &80146 | libriscos |
| PDriver_FontSWI | &80147 | libriscos |
| PDriver_EndJob | &80148 | libriscos |
| PDriver_AbortJob | &80149 | libriscos |
| PDriver_Reset | &8014A | libriscos |
| PDriver_GiveRectangle | &8014B | libriscos |
| PDriver_DrawPage | &8014C | libriscos |
| PDriver_GetRectangle | &8014D | libriscos |
| PDriver_CancelJob | &8014E | libriscos |
| PDriver_ScreenDump | &8014F | libriscos |
| PDriver_EnumerateJobs | &80150 | libriscos |
| PDriver_SetPrinter | &80151 | libriscos |
| PDriver_CancelJobWithError | &80152 | libriscos |
| PDriver_SelectIllustration | &80153 | libriscos |
| PDriver_InsertIllustration | &80154 | libriscos |
| PDriver_DeclareFont | &80155 | libriscos |
| PDriver_SelectDriver | &80158 | libriscos |
| Worker_Submit | &C0180 | Worker pool |
| Worker_Status | &C0181 | Worker pool |
| Worker_Result | &C0182 | Worker pool |
| Worker_Cancel | &C0183 | Worker pool |
| Worker_Info | &C0184 | Worker pool |
| Worker_Completed | &C0185 | Worker pool |
| Worker_ShareMemory | &C0186 | Worker pool |
| Worker_LoadKernel | &C0187 | Worker pool |
| Worker_UnloadKernel | &C0188 | Worker pool |
| ROSApps_LinuxPath | &C0206 | mojo_os.c |
| Declaritive_Open | &C0384 | mojo_os.c |
| Declaritive_Find | &C038E | mojo_os.c |
| View3D_Open | &C0500 | libriscos |
| View3D_Close | &C0501 | libriscos |
| View3D_Do | &C0502 | libriscos |
| View3D_Mesh | &C0503 | libriscos |
| View3D_Picture | &C0504 | libriscos |


These behave differently on ROSLIN:

- **The Hourglass** calls show ROSLIN's busy pointer through libriscos.
- **MessageTrans_GSLookup** is the same as MessageTrans_Lookup.
- **Worker_ShareMemory** returns the address it was given, and **Worker_LoadKernel** returns `Application kernels are not on ROSLIN yet`, as [workers](10-workers-text-and-maths.md#workers) describes.
- **The PDriver** calls print through ROSLIN's own printing. A program opens `printer:` with OS_Find, selects the job, and draws each rectangle as it draws one in a redraw. PDriver_FontSWI, PDriver_ScreenDump, PDriver_SetPrinter and PDriver_InsertIllustration return `This printer driver cannot do that`.
- **The View3D** calls make and change a 3D scene, as [3D views](../../declaritive/controls/13-3d-views.md#a-scene-in-words) describes.

## SWIs that are not on ROSLIN

Some SWIs that a RISC OS program might expect are not answered, and return &1E6 `SWI &<number> is not known on ROSLIN`:

- the Sound SWIs, so `riscos.sound` cannot be used;
- DragASprite_Start and DragASprite_Stop, so [`start_save_drag`](07-desktop-applications.md#desktopstart_save_drag) drags a box instead;
- the GamePane SWIs, which ROSLIN's game pane answers for programs in other languages, whereas a Mojo program calls the same code through [`riscos.gamepane`](14-gamepane.md);
- the filing systems' own SWIs (ADFS, RamFS, NetFS, DOSFS and the rest), Econet, and hardware SWIs such as IIC, DMA and Podule;
- every SWI of the Font Manager, the kernel and the Wimp that the tables above do not list.

The "ROSLIN" column in [the generated modules](11-generated-modules.md) marks each generated binding whose SWI is answered.

## See also

- [The riscos package](01-the-riscos-package.md)
- [riscos.swi](02-swi.md)
- [Error messages](../appendix/01-error-messages.md)

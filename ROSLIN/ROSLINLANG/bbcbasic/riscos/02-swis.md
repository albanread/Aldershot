# SWIs

A SWI, short for software interrupt, is a call of an operating-system routine. Everything RISC OS does, from writing a character to opening a window, is reached through SWIs, and BASIC's `SYS` statement calls them by name or number. This chapter describes how to call a SWI from BASIC, how its registers and errors work, and which SWIs a BASIC program can reach on ROSLIN.

## Names, numbers and the X form

Each SWI has a number and a name. The name starts with the name of the module that provides it, then `_`, then the routine: `OS_WriteC`, `ColourTrans_SetGCOL`, `Wimp_Poll`.

Every SWI also has an X form, whose number has bit 17 (&20000) set and whose name starts with `X`: `XOS_WriteC`. The two differ only in how they report an error:

- A SWI called without the X raises its error as a BASIC error, which `ON ERROR` can catch.
- A SWI called with the X returns with the processor's V flag set, and R0 holding the address of an error block. The program tests the flag.

```basic
SYS "XOS_File", 17, name$ TO type% ; flags%
IF flags% AND 1 THEN PRINT "Error: "; FNerror_text(type%)
END

DEF FNerror_text(block%)
LOCAL s$, i%
i% = block% + 4
WHILE ?i% <> 0 : s$ += CHR$ ?i% : i% += 1 : ENDWHILE
= s$
```

An error block contains the error's number in its first word, and its message from offset 4, terminated by a zero byte.

`SYS("name")` returns a SWI's number and `SYS(number)` its name, as [system statements](../library/12-system.md#sys-1) describes.

## Registers

A SWI takes its arguments in the processor's registers R0 to R9 and returns results in the same registers. `SYS` fills them from its inputs and copies them to its outputs:

```basic
SYS "OS_ReadMonotonicTime" TO time%
SYS "OS_ReadVduVariables", block%, block%
SYS "OS_SpriteOp", 256 + 15, area%, "pic", 0, 100, 100, 28
```

| BASIC value | Register value |
|---|---|
| An integer | The integer |
| A real | The real truncated to an integer |
| A string | The address of a copy of the string, terminated by a zero byte |
| A missing value between commas | 0 |

Many SWIs take the address of a block of memory, in which they read or write data. Reserve the block with `DIM`, fill it with the indirection operators, and pass the address:

```basic
DIM blk% 19
blk%!0 = 150 : blk%!4 = 149 : blk%!8 = -1     : REM ask for two VDU variables
SYS "OS_ReadVduVariables", blk%, blk% + 12
PRINT "The screen is "; blk%!12; " bytes at &"; ~blk%!16
```

Addresses are 32-bit numbers. An address above &7FFFFFFF is negative in BASIC, which does no harm when it is passed back to a SWI.

### Outputs

After `TO`, each variable receives one register, from R0 onwards. A comma with no variable skips a register:

```basic
SYS "OS_File", 17, name$ TO type%, , load%, exec%, length%, attr%
```

A string variable receives the string whose address is in the register, up to the first zero byte, linefeed or carriage return. A variable after `;` receives the flags N, Z, C and V as a number from 0 to 15, where V is 1, C is 2, Z is 4 and N is 8.

## The SWIs a program can call

The BASIC engine carries RISC OS's own modules below the desktop, so the SWIs of these modules run inside the engine, exactly as on RISC OS 5:

| Module | SWIs | What they do |
|---|---|---|
| The kernel | `OS_` | Characters, the VDU, `OS_Byte` and `OS_Word`, system variables, memory, time, conversions |
| FileSwitch | `OS_File`, `OS_Find`, `OS_GBPB`, `OS_Args`, `OS_FSControl` | Files and directories |
| SpriteExtend | `OS_SpriteOp` | Sprites |
| ColourTrans | `ColourTrans_` | Choosing colours |
| Draw | `Draw_` | Paths, curves and thick lines |
| FontManager | `Font_` | Outline fonts |
| MessageTrans | `MessageTrans_` | Message files |
| The sound modules | `Sound_` | Sound channels, voices and the scheduler |
| SuperSample, SpriteUtils | their own | Sprite scaling and sprite commands |

The engine connects five more groups of SWIs to the rest of ROSLIN:

| Group | Chunk | Provides |
|---|---|---|
| `Wimp_` | &400C0 | The window manager, through ROSLIN's window server `wimpd`, as [desktop programs](04-wimp-programs.md) describes |
| `Hourglass_` | &406C0 | The busy pointer |
| `Declaritive_` | &C0380 | Windows from descriptions, as [Declaritive](05-declaritive.md) describes |
| `Synth_` | &C03C0 | ROSLIN's music service, as [music and the synthesiser](06-music-and-synth.md) describes |
| `GamePane_` | &C0280 | The game pane, for a program run in `!GamePane` by dropping it on `!GamePane`'s icon. `LIBRARY "<GamePane$Dir>.Lib.GamePane"`, then `PROCgp_attach`, provides the common calls by name. Samples' Examples.GamePane.BASIC contains Worm and Copper |

The `Wimp_` group answers all of RISC OS's Wimp SWI names. Some are handled specially:

- `Wimp_ReadSysInfo` fails with error &1E6. BASIC's own `*WimpSlot` uses this to detect that it must size the task's memory itself.
- `Wimp_SlotSize` resizes the engine's memory for the program, on the Linux builds of ROSLIN.
- `Wimp_ReadPixTrans` returns scale factors from the screen's eigen factors, and an identity colour table for modes of up to 256 colours.
- `Wimp_PollIdle` takes its time in the engine's own clock, which `OS_ReadMonotonicTime` reads, and converts it.

### SWIs that are not there

A SWI that neither the engine nor ROSLIN provides fails with error &1E6, `SWI &XXXXX not known`, giving the SWI's number. When the SWI belongs to one of the five groups above but ROSLIN does not answer it, ROSLIN also records it in its log of missing SWIs, a file named after the program in the directory `SWILogs` in ROSLIN's home directory, so that the gaps can be found.

SWIs that RISC OS provides through modules the engine does not carry, such as the printer drivers, Toolbox, network and USB modules, are not available.

### Strings returned by SWIs

When a `Wimp_`, `Declaritive_` or `Synth_` SWI returns the address of a string that ROSLIN keeps outside BASIC's memory, the engine copies the string into BASIC's memory and returns the copy's address. The engine keeps the last 8 such copies. Read a returned string immediately, or copy it into a BASIC string, before making many more calls.

## Examples

### Writing characters

```basic
SYS "OS_WriteC", 7                  : REM the bell
SYS "OS_Write0", "Hello"            : REM a zero-ended string
SYS "OS_NewLine"
```

### Reading a system variable

```basic
DIM buf% 255
SYS "XOS_ReadVarVal", "Sys$Year", buf%, 256, 0, 3 TO , , len% ; f%
IF (f% AND 1) = 0 THEN buf%?len% = 13 : PRINT $buf%
```

### Reading a file's details

```basic
SYS "OS_File", 17, name$ TO kind%, , load%, , length%
CASE kind% OF
  WHEN 0 : PRINT "Not found"
  WHEN 1 : PRINT "A file of "; length%; " bytes, type &"; ~(load% >>> 8 AND &FFF)
  WHEN 2 : PRINT "A directory"
ENDCASE
```

### Choosing a colour

```basic
SYS "ColourTrans_SetGCOL", &0080FF00, , , 0, 0     : REM orange, as &BBGGRR00
RECTANGLE FILL 100, 100, 300, 200
```

## Tracing SWIs

Setting the Linux environment variable `ROSLIN_SWI_TRACE` before `!BASIC` starts makes the engine print each SWI that is sent to the desktop on its standard error. Inside the engine, `*SWITrace` and `*SWIStats` trace and count the engine's own SWIs.

## See also

- [SYS](../library/12-system.md#sys), for the statement itself.
- [Memory and indirection](../language/10-memory-and-indirection.md), for building the blocks SWIs read and write.
- [Error messages](../appendix/01-error-messages.md#errors-from-the-operating-system), for the operating system's errors.

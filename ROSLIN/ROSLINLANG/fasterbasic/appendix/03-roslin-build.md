# What this build provides

FasterBASIC's compiler knows the whole FasterBASIC language, including the desktop, sound and sprite facilities of its macOS editions. ROSLIN's build combines the compiler with a runtime made for RISC OS, which omits some of the routines that those facilities call. This appendix lists, for every such facility, what happens in this build.

A facility falls into one of three groups.

| Group | What happens |
|---|---|
| **Provided** | It works as the rest of this manual describes. |
| **Does not compile** | The program does not compile. The compiler prints `Error: the box's runtime has no NAME`, naming the missing routine, and then `FasterBASIC: the program did not compile`. |
| **Does nothing** | The statement compiles and runs, and has no effect. A function of this group gives 0. |

The core language is provided in full except where the tables below say otherwise: variables and types, expressions, all the loops and choices, `GOTO` and `GOSUB`, procedures and functions, arrays, `MAT`, strings and their functions, user-defined types, classes, lists, hashmaps, `MATCH TYPE`, workers and their messages, `DATA`, `THROW` and `ASSERT`, `SYS` and memory, and the graphics statements described in [graphics statements](../riscos/03-graphics.md).

## The language

| Facility | Group | Notes |
|---|---|---|
| `TRY ... CATCH ... FINALLY ... END TRY` | Does not compile | Needs `_setjmp`. Use X SWIs and tests instead. See [TRY](../language/11-errors.md#try). |
| `OPTION ...` | Does not compile | Every `OPTION` is rejected. |
| `EXTERN FUNCTION`, `EXTERN SUB` | Does nothing | Calls of the routine do not compile. |
| `AFTER ... SEND`, `EVERY ... SEND`, `TIMER STOP` | Provided | At most 64 timers run at once. See [Timers](../language/12-workers.md#timers). |
| `RUN` | Does not compile | `RUN` is not a keyword of this compiler: it is read as the name of a variable, and the compiler stops with `Expected '=' in assignment`. |
| `ON ... CALL` | Does not compile | Only `ON ... GOTO` and `ON ... GOSUB` are accepted: `Expected GOTO or GOSUB after ON expression`. |

## Console and keyboard

| Facility | Group |
|---|---|
| `INKEY`, `KBHIT`, `KBGET`, `KBPEEK`, `KBCODE`, `KBSPECIAL`, `KBMOD`, `KBCOUNT` | Does not compile; use `GINKEY()` |
| `POS`, `ROW`, `CSRLIN`, `SCREENWIDTH`, `SCREENHEIGHT`, `TAB(n)`, `TIMER_MS`, `MOUSE_X`, `MOUSE_Y`, `MOUSE_BUTTONS`, `MOUSE_BUTTON`, `MOUSE_POLL` | Does not compile |
| `AT x, y` | Does not compile; use `LOCATE` |
| `BOLD`, `ITALIC`, `UNDERLINE`, `BLINK`, `INVERSE`, `NORMAL`, `CURSOR_ON`, `CURSOR_OFF` | Does not compile |
| `FLUSH`, `BEGINPAINT`, `ENDPAINT` | Does not compile |
| `WRCH`, `WRSTR` | Does nothing; use `SYS "OS_WriteC"` and `PRINT` |
| `CLS` | Provided, but writes nothing; use `PRINT CHR$(27); "[2J";` in a task window and `PRINT CHR$(12);` in `!GraphTask` |
| `COMMAND$`, `COMMANDCOUNT` | Does not compile |
| `ENVIRON$` | Does not compile; use `OS_ReadVarVal` |
| `APPNAME` | Does not compile |

## File statements

The file statements below are recognised, but this build provides no open files. Use the SWIs shown in [files, commands and system variables](../riscos/02-files-and-commands.md).

| Facility | Syntax | Group |
|---|---|---|
| `OPEN` | `OPEN file$ FOR mode AS #n`, with mode `INPUT`, `OUTPUT`, `APPEND`, `BINARY` or `RANDOM` | Does not compile |
| `CLOSE` | `CLOSE [#n]` | Does not compile |
| `PRINT #` | `PRINT #n, items` | Does not compile |
| `INPUT #`, `LINE INPUT #` | `INPUT #n, variables` | Does not compile |
| `SEEK` | `SEEK #n, position` | Does not compile |
| `EOF`, `LOF`, `LOC`, `FREEFILE` | `EOF(n)` and so on | Does not compile |
| `SLURP`, `SPIT` | `SLURP(file$)`, `SPIT file$, text$` | Does not compile |
| `MKI$`, `MKS$`, `MKD$`, `CVI`, `CVS`, `CVD` | `MKI$(n)`, `CVI(s$)` and so on | Does not compile |
| `OCT$`, `BIN$` | `OCT$(n)`, `BIN$(n)` | Does not compile |
| `FIELD`, `LSET`, `RSET`, `PUT`, `GET` | Record-file statements | Does nothing |

## Graphics beyond the basic statements

| Facility | Group |
|---|---|
| `LINEPALETTE` | Does not compile |
| `PALCYCLE`, `PALFADE`, `PALPULSE`, `PALGRADIENT`, `PALSTROBE`, `PALSTOP`, `PALSTOPALL`, `PALPAUSE`, `PALRESUME` | Does not compile |
| `SCREENSAVE`, `WAIT FRAMES` | Does not compile |
| `PALETTEGET`, `LINEPALETTEGET`, `GFENCE`, `GFENCEDONE`, `GCOLLIDE`, `GCOLLIDERESULT`, `POINT` | Does not compile |
| `DRAWTEXT` with a numeric item | Does not compile; convert with `STR$` |
| `GCOMMIT`, `GWAIT`, `GCOLLIDESETUP`, `GCOLLIDESRC`, `GCOLLIDETEST` | Does nothing |
| `SCREENMODE`, `GMOUSESCROLL` | Does nothing, or gives 0 |

## Sprites

The `SPRITE` statements are two- and three-word keywords such as `SPRITE DEF` and `SPRITE FX PARAM`. [Sprites](../riscos/03-graphics.md#sprites) describes those in the first row.

| Facility | Group |
|---|---|
| `SPRITE`, `SPRITE DEF`, `SPRITE DATA`, `SPRITE PALETTE`, `SPRITE FRAMES`, `SPRITE POS`, `SPRITE MOVE`, `SPRITE ROT`, `SPRITE SCALE`, `SPRITE ANCHOR`, `SPRITE FLIP`, `SPRITE SHOW`, `SPRITE HIDE`, `SPRITE ALPHA`, `SPRITE PRIORITY`, `SPRITE COLLIDE`, `SPRITE FRAME` (with one value inside a block, or with two), `SPRITE ANIMATE`, `SPRITE REMOVE`, `SPRITE REMOVE ALL`, `SPRITE SYNC`, `SPRITE BEGIN`, `SPRITE END`, `SPRITE ROW`, `SPRITE LOAD`, and the functions `SPRITEX`, `SPRITEY`, `SPRITEGETROT`, `SPRITEVISIBLE`, `SPRITEGETFRAME`, `SPRITEHIT`, `SPRITECOUNT`, `SPRITEOVERLAP` | Provided |
| `SPRITE COMMIT`, `SPRITE STD PAL` | Does nothing |
| `SPRITE BLEND`, `SPRITE GLOW`, `SPRITE OUTLINE`, `SPRITE SHADOW`, `SPRITE TINT`, `SPRITE FLASH`, `SPRITE FX`, `SPRITE FX PARAM`, `SPRITE FX COLOUR`, `SPRITE FX COLOR`, `SPRITE FX OFF`, `SPRITE PAL OVERRIDE`, `SPRITE PAL RESET` | Does not compile |

## Sound

The sound statements are two- and three-word keywords that start with `SOUND`, `MUSIC` or `VS`.

| Facility | Group |
|---|---|
| `SOUND PLAY`, `MUSIC PLAY`, `VS WAVEFORM`, `VS PULSE`, `VS VOLUME`, `VS RING`, `VS SYNC`, `VS DETUNE`, `VS RESET`, `VS RECORD START`, `VS RECORD TEMPO`, `VS RECORD WAIT`, `VS RECORD SAVE`, `VS RECORD PLAY`, `VS RECORD WAV` | Does nothing |
| `SOUND BEEP`, `SOUND ZAP`, `SOUND EXPLODE`, `SOUND BIGEXPLODE`, `SOUND SMALLEXPLODE`, `SOUND DISTANTEXPLODE`, `SOUND METALEXPLODE`, `SOUND BANG`, `SOUND COIN`, `SOUND JUMP`, `SOUND POWERUP`, `SOUND HURT`, `SOUND SHOOT`, `SOUND CLICK`, `SOUND BLIP`, `SOUND PICKUP`, `SOUND SWEEPUP`, `SOUND SWEEPDOWN`, `SOUND RANDOMBEEP` | Does not compile |
| `SOUND TONE`, `SOUND NOTE`, `SOUND NOISE`, `SOUND FM`, `SOUND FILTER TONE`, `SOUND FILTER NOTE`, `SOUND REVERB`, `SOUND DELAY`, `SOUND DISTORT`, `SOUND FREE`, `SOUND FREE ALL`, `SOUND VOLUME`, `SOUND STOP` | Does not compile |
| `MUSIC LOAD`, `MUSIC STOP`, `MUSIC PAUSE`, `MUSIC RESUME`, `MUSIC VOLUME`, `MUSIC FREE`, `MUSIC FREE ALL`, `MUSIC RENDER`, `MUSIC RENDER WAV`, `MUSIC EXPORT MIDI` | Does not compile |
| `VS FREQUENCY`, `VS NOTE`, `VS NOTENAME`, `VS ENVELOPE`, `VS GATE`, `VS PAN`, `VS MASTER`, `VS FILTER TYPE`, `VS FILTER CUTOFF`, `VS FILTER RESONANCE`, `VS FILTER ON`, `VS FILTER OFF`, `VS FILTER ROUTE`, `VS PORTAMENTO`, `VS DELAY`, `VS DELAY TIME`, `VS DELAY FEEDBACK`, `VS DELAY MIX`, `VS LFO WAVEFORM`, `VS LFO RATE`, `VS LFO RESET`, `VS LFO PITCH`, `VS LFO VOLUME`, `VS LFO FILTER`, `VS LFO PULSE`, `VS PHYSICAL`, `VS PHYSICAL DAMPING`, `VS PHYSICAL BRIGHTNESS`, `VS PHYSICAL EXCITATION`, `VS PHYSICAL RESONANCE`, `VS PHYSICAL TENSION`, `VS PHYSICAL PRESSURE`, `VS PHYSICAL TRIGGER`, `VS STOP` | Does not compile |
| `BEEP`, `SOUNDVOLUME`, `SOUNDCOUNT`, `SOUNDMEMORY`, `SOUNDEXISTS`, `SOUNDPLAYING`, `SOUNDLENGTH`, `NOTETOFREQ`, `FREQTONOTE`, `MUSICPLAYING`, `MUSICSTATE`, `MUSICVOLUME`, `MUSICTITLE$`, `MUSICCOMPOSER$`, `MUSICKEY$`, `MUSICTEMPO`, `MUSICBLOBINFO$`, `MUSICCOUNT`, `MUSICMEMORY`, `MUSICEXISTS`, `VSACTIVE`, `VSPLAYING`, `VSMASTER` | Does not compile |

To produce sound on ROSLIN, call RISC OS's sound SWIs with `SYS`.

## Desktop windows

| Facility | Group |
|---|---|
| `WINDOW` statements and the `WINDOW EVENT`, `WINDOW TEXT$`, `WINDOW CHECKED`, `WINDOW VALUE` and `WINDOW MATRIX` functions | Does not compile |
| `MENU` statements and `MENUEVENT` | Does not compile |
| `DIALOG` statements and `DIALOGSHOW`, `DIALOGTEXT`, `DIALOGCHECKED`, `DIALOGSELECTION` | Does not compile |
| `IMAGE` statements and the `CANVAS` drawing words | Does not compile |

Create desktop windows with [Declaritive](../riscos/04-desktop.md) instead.

## See also

- [Messages and error numbers](01-messages.md)
- [Keyword table](05-keywords.md)
- [Differences from other BASICs](04-differences.md)

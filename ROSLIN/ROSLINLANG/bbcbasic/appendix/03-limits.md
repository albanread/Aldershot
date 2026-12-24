# Limits

This appendix lists the sizes and limits of BBC BASIC on ROSLIN: those of the language, those of the engine that runs it, and those of the bridge to the desktop.

## The language

| Item | Limit |
|---|---|
| Line numbers | 0 to 65279 |
| A program line, tokenised | 251 bytes |
| A line typed at the prompt or read by `INPUT` | 238 characters |
| A string | 0 to 255 bytes |
| An integer | -2147483648 to 2147483647, 32 bits |
| A decimal constant held as an integer | Below 213909504; larger ones are held as reals |
| A real | An IEEE double: about 15 to 17 significant digits, magnitudes from about 4.9E-324 to 1.8E308 |
| The exponent of a real constant | At most three digits |
| A hexadecimal constant | At most eight significant digits |
| A variable name | As long as the line allows, every character significant |
| Array dimensions | As many as memory allows |
| Nesting of loops, subroutines and calls | As deep as BASIC's stack allows, which depends on memory |
| `SYS` inputs and outputs | Ten each, R0 to R9 |
| `INKEY` wait | 0 to 32767 centiseconds |
| `INKEY` key numbers | -1 to -255 |
| `@%` digits | Up to 17 meaningful |
| `TIME` | A 32-bit count of centiseconds |
| `RND(n)` | `n` up to 2147483647 |
| File channels | Numbers from 1 to 255, as the filing system allocates them |
| `AUTO` and `RENUMBER` | Stop before line numbers pass 65279 |

## Memory

| Item | Size |
|---|---|
| A program file run in a `!BASIC` window | 16 MB |
| A program in an application directory run in `!BASIC`, or BASIC at the prompt | 16 MB, the slot that `!BASIC` sets with `*WimpSlot 16M` when it starts |
| A program run alone | 640 KB, unless `BASENGINE_SLOT` or `Wimp_SlotSize` changes it |
| `!BASIC` itself | At least 4000 KB, from its `!Run` file |
| A `DIM` block | `size`+1 bytes, at an address that is a multiple of 4 |
| `END=` | Rounded up to a page of 4096 bytes |

## The screen

| Item | Limit |
|---|---|
| The largest screen | 1920 × 1200 pixels |
| The first screen | 640 × 480 pixels, 16 million colours |
| Numbered modes | 0 to 53 |
| Colour depths | 1, 2, 4, 8 and 32 bits for each pixel; 16 is not available |
| The window's refresh | 50 times a second |
| A redraw of a desktop window | Captured into a sprite of at most 4096 × 4096 pixels |

## Sound

| Item | Value |
|---|---|
| The output | 16-bit stereo at 44100 Hz |
| The engine's sound buffer | 65536 frames, about 1.49 seconds |
| Sound queued before the oldest is dropped | 8820 frames, 200 ms, leaving 50 ms |
| Sound channels | 1, 2, 4 or 8 |
| `SOUND` duration | 1 to 254 twentieths of a second, or 255 for ever |

## The bridge to ROSLIN

| Item | Limit |
|---|---|
| A file name in a desktop message | 211 bytes |
| Strings returned by `Wimp_`, `Declaritive_` and `Synth_` SWIs that stay valid | The last 8 |
| HostFS discs that the engine records for turning names back into Linux paths | 16 |
| A program's path, and its arguments, in alone mode | 4096 bytes each |
| Copies of opened text programs kept for removal | 32 |
| The delay before `QUIT` is typed into a program that must make way for another | 200 ms, after Escape |

## Compiled programs

| Item | Limit |
|---|---|
| A ROSBAS program's heap | 64 MB, or less down to 64 KB when memory is short |
| A ROSBAS program's stack | 128 MB, or less down to 4 MB, with a margin of 256 KB |

## See also

- [Error messages](01-error-messages.md), for the errors raised at these limits.
- [Memory and indirection](../language/10-memory-and-indirection.md), for how BASIC uses its memory.
- [Differences](04-differences.md), for limits that differ from RISC OS.

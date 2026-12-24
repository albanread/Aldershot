# Limits

This appendix gives the sizes and limits of FasterBASIC on ROSLIN, as set by the compiler, the runtime and the ROSLIN host.

## Numbers

| Item | Limit |
|---|---|
| Integers (`BYTE`, `SHORT`, `INTEGER`, `LONG`) | 64-bit signed: -9223372036854775808 to 9223372036854775807. Arithmetic wraps round on overflow. |
| Floating point (`SINGLE`, `DOUBLE`) | 64-bit IEEE double: about 15 significant digits, magnitudes up to about 1.8e308. |
| Digits written by `PRINT` for a double | 6 significant digits (`%g`) |
| Digits written by `STR$` for a double | 15 significant digits (`%.15g`) |
| Bits of the bit functions | 64 |

## Strings

| Item | Limit |
|---|---|
| Length of a string | Limited only by memory |
| A line read by `INPUT` or `LINE INPUT` | 1023 characters |
| A string read by `PEEK$`, or by `SYS ... TO s$` | 1023 bytes, ending at the first byte below 32 |
| Characters passed to a SWI or to `DRAWTEXT` | Codes 0 to 255; others become `?` |

## Arrays

| Item | Limit |
|---|---|
| Dimensions | 2 |
| Lowest subscript | 0 |
| Elements of `DIM a(n)` | n + 1 |
| Size of an element | 8 bytes |
| Fields of a `TYPE` | 8 bytes each |

## Program structure

| Item | Limit |
|---|---|
| Statements per line | Any number, separated by colons |
| Automatic line numbers | From 1000, in steps of 10, for lines without a number |
| `GOSUB`s waiting for their `RETURN` | 256 in the main program, and in each procedure |
| Keyword length | 32 characters; longer words are always names |
| Arguments to `SYS` | 8, for R0 to R7 |
| Results of `SYS` | 8, from R0 to R7 |

## Memory blocks

| Item | Limit |
|---|---|
| Size of one `BLOCK` | 1 to 16777216 bytes |
| `BLOCK`s in one run | 256 |

## Workers

| Item | Limit |
|---|---|
| Arguments to a worker | 8 |
| Messages waiting in each direction | 256 |
| `AWAIT`s of a future | 1 |
| Timers running at once | 64 |
| Wait at the program's end for workers still running | 0.2 seconds for all of them |

## Graphics

| Item | Limit |
|---|---|
| GraphTask screen | 640 by 480 pixels in screen mode 28, 256 colours; `SCREEN` sizes from 16 by 16 are scaled to it |
| Game pane screen | 320 by 240 at first; 16 by 16 to 640 by 480 with `SCREEN` |
| Palette entries | 256 |
| Entries kept for red, green and blue colours | 240, from 255 down to 16, then reused |
| Keys waiting on the game pane | 64 |
| Frame rate of `VSYNC` | About 60 a second (a 16 millisecond wait) |

## The command and bundles

| Item | Limit |
|---|---|
| Arguments passed to a program by `*FasterBASIC` | No fixed limit |
| Arguments passed to the program of a bundle | 63, after the bundle's own source file |
| A bundle's leaf name | 64 bytes |
| A bundle's source | Less than 1 GB |
| The fault handler's stack | 64 KB |

## The IDE

| Item | Limit |
|---|---|
| Output pane | 8 rows of 100 columns, keeping 500 lines |

## See also

- [Types and variables](../language/02-types-and-variables.md)
- [SWIs and memory](../riscos/01-sys.md)
- [Workers](../language/12-workers.md)

# Limits and sizes

This appendix lists the sizes of the types and the limits of the implementation.

## Sizes of the types

| Type | Bytes | Range |
|---|---|---|
| `BOOLEAN` | 1 | `FALSE`, `TRUE` |
| `CHAR`, `UCHAR` | 2 | 0 to 0FFFFH |
| `ACHAR` | 1 | 0 to 0FFH |
| `BYTE`, `SYSTEM.BYTE`, `SYSTEM.LOC`, `CARDINAL8` | 1 | 0 to 255 |
| `INTEGER8` | 1 | -128 to 127 |
| `WORD`, `CARDINAL16`, `SHORTCARD` | 2 | 0 to 65535 |
| `INTEGER16`, `SHORTINT` | 2 | -32768 to 32767 |
| `DWORD`, `CARDINAL32` | 4 | 0 to 4294967295 |
| `INTEGER32` | 4 | -2147483648 to 2147483647 |
| `INTEGER`, `LONGINT`, `INTEGER64`, `ADRINT` | 8 | -9223372036854775808 to 9223372036854775807 |
| `CARDINAL`, `LONGCARD`, `CARDINAL64`, `QWORD`, `ADDRESS`, `ADRCARD`, `SYSTEM.WORD` | 8 | 0 to 18446744073709551615 |
| `SYSTEM.REAL16` | 2 | IEEE half precision |
| `SHORTREAL`, `SYSTEM.REAL32` | 4 | IEEE single precision |
| `REAL`, `LONGREAL` | 8 | IEEE double precision, up to about 1.8E308 |
| `COMPLEX`, `LONGCOMPLEX` | 16 | Two double-precision parts |
| `BITSET` and every set type | 32 | Elements with ordinals 0 to 255 |
| `PROC` and procedure types | 8 | |
| Pointer and class types | 8 | |
| `REAL64X2`, `REAL32X4` | 16 | Two or four lanes |

## The compiler

| Limit | Value |
|---|---|
| Whole-number literals | 64 bits |
| Errors printed for one compilation | 50 |
| Optimisation levels | `-O0` to `-O3`; the default is `-O2` |
| Identifier length | No limit |
| Nesting of comments and `%IF` | No fixed limit |

## The command

| Limit | Value |
|---|---|
| Program arguments | 62 |
| Alternative stack for fault handling | 64 KB |
| The length of a file name | 1023 characters |

## The run-time system

| Limit | Value |
|---|---|
| Exception message | 256 bytes |
| Coroutine stack | The size requested, at least 64 KB |
| Line of input from the terminal | 1023 characters; the rest of a longer line is lost |
| Name kept by a file channel | 255 characters |
| `RndFile.FilePosSize` | 8 |
| Heap blocks from `Storage` | Aligned to 16 bytes |

## The RISC OS modules

| Limit | Value |
|---|---|
| `SWI.Regs` | Ten 64-bit registers |
| `Declaritive` description in hand | 65535 characters |
| `Declaritive.Set` and `Get` arguments | 1023 characters each, and 65535 for the value |
| `Declaritive.Text` | 256 characters |
| `GamePane.Text` string | 1023 characters |
| Game pane | 640 by 360 pixels, 256 colours, 60 frames a second |
| Game pane tunes | 64 |

## The library

| Limit | Value |
|---|---|
| `BigNum.BigInt` | 160 digits of 64 bits: 10240 bits |
| `Abc.MaxEvents` | 16384 |
| `Audio.MaxSamples` | 882000, 10 seconds of stereo at 44100 Hz |
| `FormatString.MaxArgs`, `MaxWidth` | 32, 256 |
| `Ptcl` | 64 variables, 48 commands, 24 procedures, 16 words to a command, 1023 characters to a value |
| `Terminal.Field` | 256 characters |
| `Money` | About plus or minus 922337203685477, with 4 decimal places |

## The IDE

| Limit | Value |
|---|---|
| Output kept | 500 lines |
| Pseudo-terminal | 100 columns by 8 rows |
| Bundle trailer | 94 bytes, with a leaf name of 64 bytes |

## See also

- [Types](../language/03-types.md)
- [Messages](01-messages.md)

# Limits

This appendix lists the sizes and counts that the compiler, the run-time system, the library and the IDE fix.

## The language

| Item | Limit |
|---|---|
| A word | 64 bits |
| Integers | -9223372036854775808 to 9223372036854775807 |
| Floats | 64-bit IEEE 754 doubles |
| Characters | 0 to 255, Latin-1 |
| Arguments to `WRITEF` after the format | 7 |
| `PAIR` lanes | 2 signed 32-bit integers |
| `QUAD` lanes | 4 signed 16-bit integers |
| `OCT` lanes | 8 signed 8-bit integers |
| `FPAIR`, `FQUAD`, `FOCT` lanes | 2, 4 and 8 32-bit floats |
| `VEC n` size | A number or a `MANIFEST` constant |
| `MANIFEST` values | Integer constants, with an optional minus sign, and `TRUE` and `FALSE` |
| `GLOBAL` first values | Integer constants, with an optional minus sign, and `TRUE` and `FALSE`; anything else starts at 0 |
| `GET` nesting | 32 files deep |

## The compiler

| Item | Limit |
|---|---|
| Errors listed | 50, then `(more errors not shown)` |
| Lexical and syntax errors | The first only |
| Optimisation levels | `-O0` to `-O3`; `-O2` by default |
| Program file name | 1023 bytes |

## Memory

| Item | Size |
|---|---|
| A vector's length word | 8 bytes, before its first element |
| A heap block's header | 16 bytes |
| A string's header | 16 bytes, before its first character, and a zero byte after the last |
| A string's length | Held in 32 bits |
| A list cell | 16 bytes: the value and the next cell's address |
| The pool of list cells | Grows by a block of 16 KB, 1013 cells, at a time |
| Freed vectors held back before their memory is used again | The last 64, and 1 MB in all while there is more than one |
| A scope's own memory | A first chunk of 1024 bytes, then chunks of 64 KB |
| Heap and scope memory alignment | 16 bytes |

## Input and output

| Item | Limit |
|---|---|
| A line from the console | 1023 characters; the rest of a longer line is lost |
| A file stream's buffer | 4096 bytes |
| A file name for `FINDINPUT` and the others | Less than 4096 bytes |
| `CSTR` | 65536 bytes, or the first byte below 32 |
| SWI registers | 10, R0 to R9, each 64 bits |

## The library

| Item | Limit |
|---|---|
| `riscos_getenv` | 255 characters |
| `riscos_inkey` time | 0 to 32767 centiseconds |
| `declaritive` description | 65535 bytes in all |
| `declaritive_poll` vector | 8 words, `VEC 7` |
| `declaritive` poll block | 64 words |
| Game pane | 640 by 360 pixels, 256 colours, 60 frames a second |
| Game pane tunes | 64 |
| Game pane text scale | 1 to 15 |

## Running

| Item | Limit |
|---|---|
| Exit status | 0 to 255; `START`'s result or `STOP`'s code is ANDed with 255 |
| Fault handler's stack | 64 KB |
| Bundle arguments | 65 in all |
| Bundle source and library | Less than 1 GiB together |
| Bundle leaf name | 64 bytes |
| Bundle trailer | 94 bytes |

## The IDE

| Item | Limit |
|---|---|
| Output pane | The last 500 lines |
| The program's terminal | 100 columns by 8 rows |
| Tab | Two spaces |

## See also

- [Messages](01-messages.md)
- [Vectors and memory](../language/07-vectors-and-memory.md)

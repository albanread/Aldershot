# Limits

This appendix lists the sizes and limits of Forth on ROSLIN. They are fixed when the Forth starts and cannot be changed by a program. They are the same on every processor.

## Numbers

| Item | Limit |
|---|---|
| Cell | 64 bits, 8 bytes |
| Signed single number | -9223372036854775808 to 9223372036854775807 |
| Unsigned single number | 0 to 18446744073709551615 |
| Double number | 128 bits, two cells |
| Floating-point number | IEEE 754 double: 64 bits, about 15 to 17 significant decimal digits |
| Digits printed by `fs.` and `fe.` | 1 to 17, initially 15 |
| Number base | 2 to 36 |
| Character | 8 bits, 0 to 255 |

## Memory

| Item | Size | When it is full |
|---|---|---|
| The block of code, data and stacks | 32 MB, below 2 GB | |
| Compiled code | 7 MB, some of it Forth's own | -8, `dictionary overflow` |
| Data space | 22 MB, for variables, `create`d data, objects and string literals | -8, `dictionary overflow` |
| Data stack | 49,152 cells | A fault, signal 11 |
| Return stack | 57,344 cells | A fault, signal 11 |
| Cells kept by `>r` at the prompt | 64 | -5, `return stack overflow` |
| Float stack | 16,384 numbers | A fault, signal 11 |
| Locals stack | 57,344 cells | A fault, signal 11 |
| `pad` | 3072 bytes | Not checked |
| Hold buffer for pictured numeric output | 256 bytes | -17 |
| The heap of `allocate` and the managed values | 256 MB, below 2 GB | An `ior` of -59 or -61, or -2059 |

Memory that is not used costs nothing. After a fault the Forth continues with empty stacks and its words intact; see [Cells and stacks](../language/02-cells-and-stacks.md#where-things-are-kept). After each word that it runs, the interpreter checks whether too many items were taken from a stack.

## Words and definitions

| Item | Limit |
|---|---|
| A word's name | Any length; `name>string` returns at most 255 characters |
| Local variables in a definition | 32 |
| Word lists in the search order | 64 |
| A small definition copied into its callers | At most 16 reduced tokens, with no control structures |
| `pick` and `roll` resolved at compile time | An index from 0 to 6 given as a literal |
| Counted string, and the text that `word` returns | 255 characters |
| Text of `s\"` | 57,344 bytes |
| Different message names for objects, in a session | 256 |
| New managed values between collections | 4 MB |
| The result of `$repeat` | 256 MB |

## Input

| Item | Limit |
|---|---|
| A line at the `*Forth` prompt | 1023 characters |
| A file run by `*Forth` or `include` | Any length; it is read whole, then run a line at a time |
| A file name given to the file words | 1023 bytes |
| A SWI name given to `swi"` or `swi#` | 127 characters |

## The Forth shell

| Item | Limit |
|---|---|
| Output | 1000 lines of up to 400 characters |
| Entry | 65,536 characters |
| Text in the program pane | Not limited by the shell |
| Changes undone in the entry | 40 |
| History | 64 entries |
| Recent files | 8 |
| Keys kept for `key` while a program runs | 31 |
| Stack items in the status line | 16 |
| Words the shell keeps | 16,384 bytes of built-in names |
| Indentation of a new entry line | 2 spaces by default, at most 32 |
| Window when it opens | 104 columns by 30 lines, less on a screen smaller than that plus 160 by 200 OS units |

## SWIs

| Item | Limit |
|---|---|
| Registers passed and read | R0 to R9 |
| Register width | 64 bits |
| Flags reported | V only, as 1 in `swi-flags` |

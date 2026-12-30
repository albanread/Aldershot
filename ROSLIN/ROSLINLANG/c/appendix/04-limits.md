# Limits

This appendix lists the sizes and limits that a C or C++ program on ROSLIN meets: those of the types, of a program, of ROSLIN's libraries and of the SDK.

## Types

| Type | Size | Notes |
|---|---|---|
| `char` | 1 byte | Unsigned on AArch64, signed on x86-64 |
| `short`, `int` | 2, 4 bytes | |
| `long`, `long long`, pointers, `size_t` | 8 bytes | |
| `__int128` | 16 bytes | |
| `float`, `double` | 4, 8 bytes | IEEE 754 |
| `long double` | 16 bytes | Quadruple precision in software on AArch64; 80-bit extended on x86-64 |
| `wchar_t` | 4 bytes | |
| `bool` | 1 byte | |
| `RAND_MAX` | 2147483647 | |
| `PATH_MAX` | 4096 | |

## A program

| Limit | Value |
|---|---|
| The main thread's stack | Set by the system, usually 8 MB |
| Another thread's stack | 128 KB unless set with `pthread_attr_setstacksize` |
| A 32-bit-clean program's (`lowmem.o`) stack and heap | 16 MB, and 1 GB |
| Addresses in a RISC OS block | Below 4 GB: static data. Below 2 GB for an address kept in an `int` |
| A Wimp poll block | 256 bytes |
| A Wimp message | 256 bytes, its header included |
| A sprite's name | 12 characters, so an application whose icons are found by name has 9 |
| A system variable's value read by the command line | 1024 bytes |
| An `OS_CLI` line | 1023 bytes |

## Declaritive

| Limit | Value |
|---|---|
| Event names with a handler (`dk_on`) | 64 |
| Windows the C binding tracks as open | 16 |
| `dk_setf`'s formatted text | 1023 characters |
| A chain of links | 8 deep |
| A field's text (`maxLength`) | 255 by default |

## The game pane

| Limit | Value |
|---|---|
| The canvas for `riscos_gamepane.h` | 640 by 360 pixels |
| The canvas through `gpcanvas.h` | Up to 640 by 480 |
| Colours | 256, each `&BBGGRR` |
| Frames | 60 a second with `gamepane_wait` |
| Tunes | 64 |

## The SDK

| What | Limit |
|---|---|
| Programs | Static unless [linked dynamically](../riscos/12-libroslin-and-linking.md#a-dynamically-linked-program); no `dlopen` of a library in a static program |
| The processor | A program built on AArch64 runs on AArch64 machines only, and one built on x86-64 on x86-64 machines |
| The SDK's make | No `define`, `undefine`, `vpath`, `call` or `eval`; recipes one at a time; a recipe that needs a shell needs `/bin/sh` |
| Sanitizers | `-fsanitize=undefined` in a static program; `address`, `leak`, `thread` and `memory` in a dynamically linked one |
| C++ library | libc++ 22: no `<generator>`, `<stacktrace>`, parallel algorithms, time zones, `views::enumerate`, `chunk`, `slide`, `stride`, `cartesian_product`, `move_only_function` |
| Locales | musl's: the C locale's rules for sorting and classifying |
| Time zones | No database. `TZ` specifies the zone, and ROSLIN sets it to the one chosen in `!Network` when the machine starts |
| `riscos_archive.h` | Links, without the archive formats, so it reads no archive |

## See also

- [Types](../language/02-types.md)
- [Differences](05-differences.md)

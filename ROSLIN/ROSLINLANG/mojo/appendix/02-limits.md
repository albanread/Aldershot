# Limits

This appendix lists the sizes and limits that apply to a Mojo program on ROSLIN: those of the language's types, of the riscos package's buffers and blocks, and of ROSLIN's back end. Each value is taken from the code.

## Numbers

| Limit | Value |
|---|---|
| `Int`, `Int64` | -9223372036854775808 to 9223372036854775807 (64 bits) |
| `UInt`, `UInt64` | 0 to 18446744073709551615 |
| `Int32` | -2147483648 to 2147483647 |
| `UInt8`, `Byte` | 0 to 255 |
| A pointer | 64 bits |
| `Float64` | IEEE double precision: about 15 to 17 significant decimal digits, magnitudes up to about 1.8 × 10³⁰⁸ |
| `Float32` | IEEE single precision: about 7 significant decimal digits |
| A RISC OS word in a block | 32 bits, whatever `Int` is |
| `riscos.text.fixed` | The value times 10 to the power of the places must fit in an `Int64` |
| OS_ReadMonotonicTime | A 32-bit count of centiseconds, which wraps after about 248 days |

Integer arithmetic wraps on overflow. An integer `//` or `%` by zero gives 0.

## The language

| Limit | Value |
|---|---|
| Registers in a `Regs` | 10 (R0 to R9) |
| Arguments to `riscos.swi.call` | The first 10 are used |
| Arguments to `swi_fast` | 5 (R0 to R4) |
| Global variables | None. A module contains only constants, functions, structs and traits |
| Exceptions in one `try` | One `except` part |
| Tuple index | A literal |

## The riscos package

| Limit | Value | Where |
|---|---|---|
| `riscos.swi.alloc` alignment | 16 bytes | `rmj_alloc` |
| A `Buffer`'s extra bytes | 4 more than requested | `Buffer.__init__` |
| Buffers kept after they go | 32, in a ring | `rmj_free_later` |
| `get_string`'s default limit | 4096 bytes | `riscos.swi` |
| An error's text read from a block | 252 bytes | `riscos.swi._raise_from` |
| `system.read_var`, `system.gstrans` | 1023 bytes | `riscos.system` |
| `files.canonicalise` | 1024 bytes | `riscos.files` |
| `files.read_dir` | 64 objects and 2048 bytes a call, repeated until the end | `riscos.files` |
| `desktop.report_error`, `declaritive.report` | 250 bytes of message | `riscos.desktop`, `riscos.declaritive` |
| A window title from `Window.create` | 128 bytes, terminator included | `riscos.desktop` |
| A template name | 11 characters | `Window.from_template` |
| A menu title before it is indirected | 11 characters | `Menu` |
| Interactive help text | 230 bytes | `Desktop` |
| A save drag's leaf name | 200 bytes | `Desktop.start_save_drag` |
| A poll block | 256 bytes | `Desktop`, `wimp.PollBlock` |
| A tool palette's radio group | 1 to 31 | `Window.tool_radio` |
| `wimp.simple_window` title and message | 64 bytes each | `riscos.wimp` |
| A job's arguments | 16 words | `workers.Args` |
| A job's results | 8 words | `workers.Result` |
| mandel_row's width | 1 to 16384 pixels | Worker pool |
| mandel_row's iterations | 1 to 1048576 | Worker pool |

## ROSLIN's back end

| Limit | Value |
|---|---|
| Addresses of a program on the riscos package | Below 2 GB: image, heap and stack |
| The pool for strings named by 32-bit block words | 256 KB, mapped at the first free address from &7C000000 down to &10000000 (in steps of &1000000), reused from its start when full |
| Tasks in one TaskManager_EnumerateTasks call | 64 |
| OS_GetEnv's command line | 1023 bytes |
| OS_GetEnv's memory limit | &FFFFFFFF: none |
| OS_ReadDynamicArea | Area 6 only |
| A Mojo program's size, on the riscos package | About 11 MB, statically linked |

## The tools

| Limit | Value |
|---|---|
| Sources a `*Mojo` compiles | One, with the modules beside it |
| Stack frames !Code's debugger shows | 32 |
| Members of a struct shown | 12, one level deep |
| The shared Mojo cache | `$TMPDIR/roslin-mojo-cache`, removed by the last engine to end |
| The wait for a debugged program to start | 60 s for the engine, 30 s for the program |

## See also

- [Types and values](../language/02-types-and-values.md)
- [riscos.swi](../riscos/02-swi.md)
- [SWIs on ROSLIN](../riscos/12-swis-on-roslin.md)

# Limits

These are the fixed limits of the language, the virtual machine and `!Smalltalk`, with the values set in the code.

## The language

| Limit | Value |
|---|---|
| Parameters of a method | 15 |
| Arguments of a method with a numbered primitive | 7 |
| Temporaries of a method, with its parameters and the temporaries of its inlined blocks | 255 |
| Variables of a method captured by its blocks | 255 |
| Primitive numbers | 1 to 65535 |
| FFI integer or address arguments of one function | 16 |
| FFI `Double` arguments of one function | 8 |
| Radix of an integer literal | 2 to 36 |
| Zeros an integer `e` exponent may add | 10000 |
| Scale of a scaled decimal | 0 to 65535 |
| Elements of a byte array literal | integers 0 to 255 |

## Numbers

| Limit | Value |
|---|---|
| `SmallInteger minVal` | -2305843009213693952, which is -(2 raised to 61) |
| `SmallInteger maxVal` | 2305843009213693951, which is 2 raised to 61, less 1 |
| `LargeInteger` | no fixed limit, as many bytes as memory allows |
| `Double` | IEEE 754 binary64 |
| `Float32x4` lanes | IEEE 754 binary32 |
| `Int32x4` lanes | -2147483648 to 2147483647, wrapping round |
| `Random` seeds | 1 to 2147483646 (modulus 2147483647, multiplier 16807) |

## Characters and strings

| Limit | Value |
|---|---|
| A `String` element | one byte, 0 to 255 |
| Shared `Character` objects | codes 0 to 255 |
| `Socket>>receiveUpTo:`, on macOS | at most 3072 bytes |
| `NativeBuffer`, on macOS | 4096 bytes |

## !Smalltalk

| Limit | Value |
|---|---|
| Pixel slots, and therefore panes open at once in one engine | 16 |
| Default pane size, without width and height | 320 by 180 pixels |
| Pixels to OS units | 1 to 2 |
| A line from the engine to the front end before it is sent in pieces | 1000 characters |
| A piece of a long line from the front end to the engine | 900 characters |
| Fields of a line from the engine that the front end reads | 16 |
| Fields `stpane` sends in its `start run` line | 36 |
| Time an `ask` waits for its answer | 40 times 250 milliseconds |
| Time the engine waits for its `session` line | 20 times 100 milliseconds |
| Time the engine waits for its `start` line | 30 times 100 milliseconds |
| The IDE's idle beat, when it ticks windows | 200 milliseconds without a line |
| A window's default tick period | 250 milliseconds |
| The compiler's threshold: sends before a method is compiled to machine code | 20, unless `MACVM_JIT` sets another value |
| Engine restarts before the IDE gives up | 3 within 6000 centiseconds of the first |
| Where `Run in:` is looked for | the first 2000 characters of the file |
| A task name taken from a file | 31 characters |
| `stpane`'s wait for the engine to exit | 100 steps of 10 milliseconds |
| Workspace variables found in one Do it | 20 new names |

## Panes

| Limit | Value |
|---|---|
| Size of a game pane or GraphTask window | 640 by 360 pixels |
| Size that `resizeTo:by:` gives a game pane | 8 by 8 to 640 by 480 pixels |
| Sprites in a game pane | 256, each at most 256 by 256 pixels and 1024 frames |
| Palette | 256 colours, 0 to 255 |
| Named colours of `GamePane new` | slots 16 to 31 |
| Frame period | 16667 microseconds, a sixtieth of a second, unless `frameRate:` sets 1 to 120 frames a second |
| A frame later than this is not caught up | 100000 microseconds |
| How long a typed key counts as held | 250000 microseconds |

# Limits

This appendix lists the numeric limits of Python on ROSLIN: those of the language and its types, those of the interpreter, and those of the places where a program runs. Every value applies to this 64-bit build, on both `aarch64` and `x86_64`.

## Numbers

| Limit | Value |
|---|---|
| Size of an `int` | No limit other than memory |
| Digits in a conversion between `int` and decimal text | 4300 by default. `sys.set_int_max_str_digits()` changes it, 0 removes it, and any other value must be at least 640 |
| Bits in each internal digit of an `int` | 30 |
| Largest `float` | `1.7976931348623157e+308` |
| Smallest normal positive `float` | `2.2250738585072014e-308` |
| Machine epsilon of `float` | `2.220446049250313e-16` |
| Precision of `float` | 53 bits, about 15 to 17 decimal digits |
| Range of a `float` exponent | -1021 to 1024, in powers of 2 |
| Precision of `decimal` by default | 28 significant digits |

## Sequences and strings

| Limit | Value |
|---|---|
| Largest length of a list, string, tuple or bytes, `sys.maxsize` | 9223372036854775807, which is `2**63 - 1` |
| Largest Unicode code point, `sys.maxunicode` | 1114111, which is `0x10FFFF` |
| Value of a byte | 0 to 255 |
| Width of a hash value | 64 bits |

In practice the memory of the process limits the size of every object first.

## The interpreter

| Limit | Value |
|---|---|
| Depth of Python calls, `sys.getrecursionlimit()` | 1000 by default |
| Thread switch interval, `sys.getswitchinterval()` | 0.005 s |
| Threads that run Python code at once | 1, because this build has the global interpreter lock |
| Extension modules that can be loaded from files | No limit other than memory. Their names end in `.cpython-314-aarch64-linux-musl.so` or `.cpython-314-x86_64-linux-musl.so`, `.abi3.so` or `.so` |
| Nesting of loops, `try` and `with` blocks in one function | 21. A 22nd level fails with `SyntaxError: too many statically nested blocks` |

## Task windows

| Limit | Value |
|---|---|
| Size of a new task window's terminal | 80 columns by 25 rows |
| Columns after resizing | 20 to 400 |
| Rows after resizing | 2 to 200 |
| Lines kept in a task window's own window | 2000 |
| Time a program has to end after its window is closed | 0.5 s after `SIGHUP`, then `SIGKILL` |
| Exit status kept in `Sys$ReturnCode` | 0 to 255. `Sys$RCLimit` is 256 by default |

## GraphTask

| Limit | Value |
|---|---|
| Screen mode at the start | MODE 28: 640 by 480 pixels, 256 colours |
| OS units in MODE 28 | 1280 by 960. One pixel is 2 OS units each way |
| Text cells | 8 by 8 pixels: 80 columns by 60 rows in MODE 28 |
| Keys passed to standard input | Codes 1 to 255 |
| Time a program has to end after GraphTask closes its pipes | About 1 s before `SIGTERM`, about 2 s before `SIGKILL` |

## The game pane

| Limit | Value |
|---|---|
| Pane size | 640 by 360 pixels |
| Colours | 256 palette entries, 0 to 255 |
| Frame rate of `Pane.wait()` | 60 a second |
| Lateness after which `Pane.wait()` restarts its schedule | 0.1 s |
| Text scale | 1 to 8 |
| Time a key counts as held, for `Pane.key()` | 0.25 s after it was typed |
| One call in the GP escape stream | 2047 bytes |
| Keys passed to standard input | Codes 1 to 255 |
| Position of the pane on GraphTask's screen | Rows 60 to 419 of 480 |

## See also

- [The sys module](../library/11-sys.md#limits-and-sizes)
- [The gamepane module](../riscos/04-gamepane.md#limits)
- [Numbers](../library/03-numbers.md)

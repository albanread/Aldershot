# Limits

This appendix lists the fixed limits of Lua in `!LuaJIT`, and the limits that ROSLIN's program and libraries add. `!LuaJIT` is built on NewLua, which does not have LuaJIT's limits on the locals, upvalues, registers and bytecode of a function. A program that must also run on LuaJIT itself should keep to 200 local variables and 60 upvalues in each function.

## The language

| Limit | Value |
|---|---|
| Captures in one pattern | 32 |
| Arguments to `riscos.sys` used | 8 |
| Characters in `short_src`, the shortened chunk name in messages | 60, including the terminating zero |

## Numbers

| Limit | Value |
|---|---|
| Exact whole numbers | -2^53 to 2^53 |
| Largest number | about 1.8e308 |
| Smallest positive normal number | about 2.2e-308 |
| Bitwise operators and `bit` | 32 bits, signed results from -2147483648 to 2147483647 |
| 64-bit integer cdata | -2^63 to 2^63 - 1, or 0 to 2^64 - 1 unsigned |

## Memory and sizes

| Limit | Value |
|---|---|
| Size of one string buffer | 2^31 - 256 bytes |
| Stack slots of one coroutine | 65536 |
| FFI callbacks at one time | 512 |
| Length of an `__index` or `__newindex` chain | 100 |

## The JIT compiler

These apply on both processors. LuaJIT's own parameters, which `jit.opt.start` accepts, [have no effect](../library/12-jit.md#jitoptstart).

| When code is compiled | Value |
|---|---|
| Calls of a function before it is compiled | 300 |
| Turns of a loop before it is compiled | 2000 |

## The luajit program and the prompt

| Limit | Value |
|---|---|
| Length of the script's path | 1024 bytes |
| Length of one line at the prompt | 4096 bytes |
| Text of an unfinished statement at the prompt | 65536 bytes. The text is discarded when it would grow beyond this |
| Lines kept in the prompt's history | 200 |

## The riscos library

| Limit | Value |
|---|---|
| Register values passed to a SWI | 8, R0 to R7 |
| Registers returned | 8, R0 to R7 |
| Length of one string argument | 255 bytes |
| Leaf name from `riscos.dir` | 231 bytes |

## The gamepane module

| Limit | Value |
|---|---|
| Pane size | 640 by 360 pixels |
| Colours | 256, numbered 0 to 255 |
| Colours that can be set for single lines | 0 to 15 |
| Frame rate | 60 frames a second |
| Text scale | 1 to 8 |
| Tunes | 64 |
| Sound effects | 5, numbered 0 to 4 |
| Keys waiting to be read | 64 |
| Scenes | 12, numbered 0 to 11 |

See also: [error messages](01-error-messages.md), [differences](03-differences.md).

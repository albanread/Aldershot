# Differences

The Mojo that ROSLIN compiles is one fixed version of the language, built from BOX's fork of Modular's compiler. It differs from what most published Mojo material describes, because the language changed quickly before this version; from BOX, where the same compiler targets a 32-bit ARM machine; and from Python, whose syntax Mojo follows. This appendix lists the differences a programmer coming from each is likely to meet.

## The compiler and its library

The compiler reports itself as `Mojo 1.1.0.dev0`. It is BOX's build of its fork of Modular's Mojo, at one pinned version, and ROSLIN's `tools/get-mojo-host.sh` and `tools/build-sdk.sh` check the compiler and the standard library against SHA-256 sums. The standard library, `std.mojoc`, is precompiled by the same compiler, and the two are a matched pair, so neither works with another version of the other.

The standard library is written in Mojo, in the folder `mojo/stdlib/std` of the fork's source. Where this manual and published Mojo documentation disagree, the standard library's source is the reference for what this compiler accepts.

## From earlier Mojo

Much published Mojo material uses forms that this compiler rejects or warns about. The compiler's own messages name the replacement:

| Earlier Mojo | This compiler | What to write |
|---|---|---|
| `fn` | Error: `'fn' has been removed; use 'def' instead` | `def`, with `raises` where the function raises |
| `alias NAME = value` | Warning: deprecated | `comptime NAME = value` |
| `@parameter if`, `@parameter for` | Warning: deprecated | `comptime if`, `comptime for` |
| `__comptime_assert` | Warning: deprecated | `comptime assert` |
| `read` argument convention | Warning: deprecated | `imm`, or nothing |
| `owned`, `inout`, `borrowed` | Error | `var`, `mut`, and nothing |
| `__del__` | Warning: deprecated | `__deinit__(deinit self)` |
| `__copyinit__`, `__moveinit__` | Not used | `__init__(out self, *, copy: Self)` and `__init__(out self, *, deinit move: Self)` |
| `@value` | Error: unknown | `@fieldwise_init`, and conform to `Copyable` |
| `@register_passable` | Error: not supported | Conform to `RegisterPassable` or `TrivialRegisterPassable` |
| `escaping` | Error: not supported | Leave it out |
| `where` inside a parameter list | Error: not supported | A `where` clause after the signature |
| `Stringable`, `__str__` | `Stringable` is unknown | Conform to `Writable` and write `write_to` |
| `InlineArray[T, n]` | Error: unknown | `Array[T, n]` |
| `List[T](a, b, c)` | Error | `[a, b, c]` |
| `len(s)` on a string | Error | `s.byte_length()` or `s.count_codepoints()` |
| `s[i]`, `s[a:b]` on a string | Error | `s[byte=i]`, `s[codepoint=a:b]` |
| `x = 1` with no `var` | Warning: deprecated | `var x = 1` |
| `lambda x: x + 1` | Error | `lambda (x: Int) -> Int: x + 1` |
| `memcpy`, `memset` | Renamed | `unsafe_memcpy`, `unsafe_memset` |
| `allocT` and `p.free()` | Warning: deprecated | `alloc(LayoutT)` and `dealloc`, or `unsafe_alloc` and `unsafe_free` |
| `@export("name", ABI="C")` | Warning: deprecated | `@export("name")` and `abi("C")` on the function |

### let

This compiler has `let`, which Modular's published Mojo does not. `let b = a` binds the name `b` to the value of `a` without copying it, and `b` cannot be assigned to. A change made through `a` is visible through `b`. Write `var b = a.copy()` for an independent copy. See [let](../language/03-variables-and-constants.md#let).

```mojo
def main():
    var a: List[Int] = [1, 2, 3]
    let b = a
    a.append(4)
    print(len(b))              # 4: b names the same list as a
```

### Windows additions

The fork also carries additions for Windows: `class` for COM classes, the `winkb_` compile-time queries of the Windows metadata, `ComPtr`, and `Win32Module`. None of them has a use on ROSLIN.

## From BOX

The riscos package is BOX's, and a program written for BOX builds on ROSLIN. The differences are:

| On BOX | On ROSLIN |
|---|---|
| A program is a 32-bit ARM RISC OS program | A program is a 64-bit Linux process, on AArch64 or x86-64 |
| `Int` and pointers are 32 bits | `Int` and pointers are 64 bits. A program that relied on 32-bit wrapping behaves differently |
| `riscos.swi` calls the box's SWI gate with 32-bit registers | It calls `rmj_swi` in `mojo_os.c` with 64-bit registers. `Regs.block()` returns `Int`s, not words |
| The heap is an OS_Heap in the application slot | The heap is `malloc`'s, below 2 GB |
| `riscos.declaritive` calls Declaritive's SWIs | It calls Declaritive's C directly |
| Every SWI of RISC OS 5 | The SWIs ROSLIN answers. See [SWIs on ROSLIN](../riscos/12-swis-on-roslin.md) |
| `*Mojo --kernel` makes a Worker kernel, and `workers.load_kernel` loads one | No `--kernel`; `load_kernel` raises an error |
| Workers run outside the program; memory is shared through a window | Workers are the program's own threads; `SharedMemory` returns the address it was given |
| The save drag's sprite follows the pointer (DragASprite) | A box follows the pointer (Wimp_DragBox) |
| `wimp.alloc` comes from one 32 KB arena | Each call is a new block from the heap |
| A program draws on the screen | A program that is not a Wimp task writes VDU codes to its standard output, for `!GraphTask` to draw |
| OS_ReadModeVariable describes the mode asked about | It describes the desktop's screen at 32 bits a pixel, whatever mode is asked about |
| `*Mojo` compiles on the box | `*Mojo` runs !Code's engine, which runs the SDK's compiler |

### Deprecations silenced for the riscos package

The riscos package uses six names that this standard library has deprecated: `UnsafePointer`, `Pointer.__getitem__` (`p[i]`), `Pointer.__setitem__` (`p[i] = v`), `Pointer.__add__` (`p + i`), `Pointer.bitcast` and `StringLiteral.unsafe_ptr`. A build would otherwise show several hundred of their warnings. When a program imports the riscos package, !Code and `*Mojo` pass `--ignore-deprecated` for each of the six, so that only the program's own warnings are shown. A program's own code should use the current forms: `p[unsafe_offset=i]`, `p.unsafe_offset(i)`, `p.unsafe_bitcast[T]()`.

## From Python

Mojo's syntax follows Python's, but it is a compiled language with static types. A Python programmer meets these differences first:

| Python | Mojo |
|---|---|
| Variables need no declaration | `var x = ...`; a bare `x = ...` is deprecated |
| Any value can be stored in any variable | Each variable has one type, fixed when the program is compiled |
| `class` with inheritance | `struct`, with no inheritance; traits for shared behaviour |
| Global variables | None; `comptime` constants only |
| `int` of any size | `Int` is 64 bits and wraps on overflow; `IntLiteral` is exact only at compile time |
| `len(s)` on a string | `s.byte_length()` or `s.count_codepoints()` |
| `f"..."` strings | `t"..."` template strings, or `String.format` |
| `match`, `del`, `yield`, `global`, `nonlocal`, `with ... as` closing at the block's end | No `match`, `del`, `yield`, `global` or `nonlocal`; a `with` value is closed when its life ends |
| Several `except` clauses | One `except` part |
| Exceptions of many classes | `Error`, or one declared type with `raises T` |
| Objects shared by reference | Values owned by one variable; `.copy()` to copy, `^` to move |
| `import math` | `import std.math`; the standard library is under `std.` |
| Interpreted, with a prompt | Compiled; ROSLIN has no Mojo prompt |

## See also

- [Error messages](01-error-messages.md)
- [The riscos package](../riscos/01-the-riscos-package.md)
- [Lexical structure](../language/01-lexical-structure.md)

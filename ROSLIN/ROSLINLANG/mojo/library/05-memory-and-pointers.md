# Memory and pointers

Most Mojo programs never handle memory directly, because `String`, `List` and the other collections allocate and free their own. A program that calls the operating system needs more. It passes addresses to C functions and SWIs, reads blocks that they fill, and allocates memory that must not move. This chapter covers the standard library's tools for that: `Pointer`, `Span`, allocation, the memory functions, and calls to C with `external_call`. The riscos package wraps most of this for SWIs, so see [riscos.swi](../riscos/02-swi.md) first.

## Pointers

### Pointer

```
Pointer[T, origin]
Pointer(to=value)
Pointer[T, origin](unsafe_from_address=address)
```

A pointer holds the address of one or more values of type `T`. Its `origin` identifies the memory it points at, so that the compiler can check its use. See [origins](../language/08-ownership-and-lifetimes.md#origins). These names are shorthands for common kinds:

| Name | Meaning |
|---|---|
| `MutPointer[T, origin]`, `ImmPointer[T, origin]` | A pointer to values it may, or may not, change |
| `OpaquePointer[origin]` | A pointer to no particular type: C's `void *` |
| `OptionalPointer[T, origin]` | A pointer that may be null |
| `UnsafePointer[T, origin]` | The older name of `Pointer`, kept for existing code with a deprecation warning |

A `Pointer` cannot be null. `Pointer(unsafe_from_address=0)` is a compile-time error: `Pointer is non-nullable. To construct a null pointer, use Optional[Pointer]`. Hold an address that may be 0 as an `Int`, and create a pointer only when it is not 0. The riscos package does this, so its functions take and return addresses as `Int`.

`Pointer(to=x)` takes the address of a variable, with the variable's own origin. A pointer made from an address, with `unsafe_from_address`, has the origin its type names. The riscos package uses `MutUntrackedOrigin`, which is for memory the compiler does not track.

| Operation | Result |
|---|---|
| `p[]` | The value it points at, as a reference, so `p[] = v` writes |
| `p[unsafe_offset=i]` | The value `i` places further on |
| `p.unsafe_offset(i)` | A pointer `i` places further on |
| `p + i`, `p - i` | The same, in the older form |
| `p - q` | The distance between two pointers, in elements |
| `Int(p)` | The address, as an `Int` |
| `p.unsafe_bitcast[U]()` | The same address as a pointer to `U` |
| `p.load[width=n]()`, `p.store(v)` | A SIMD vector read from, or written to, the address |
| `p.unsafe_free()` | Frees memory that `unsafe_alloc` allocated. `p.free()` is the older name |
| `p.unsafe_origin_cast[O]()` | The same pointer with another origin |
| `p.unsafe_mut_cast[True]()` | The same pointer, mutable |

The riscos package is written with the older spellings `p[i]`, `p + i` and `p.bitcast[U]()`, which this standard library marks deprecated. !Code and `*Mojo` turn those warnings off for a program that imports the package. See [deprecations](../appendix/03-differences.md#deprecations-silenced-for-the-riscos-package).

```mojo
def main():
    var n = 42
    var p = Pointer(to=n)
    p[] = 43
    print(n, Int(p) != 0)
```

## Allocating memory

### alloc

```
alloc(layout: Layout[T]) -> Allocation[T]
alloc[T](count: Int, *, alignment: Int = align_of[T]()) -> Pointer[T, MutUntrackedOrigin]
```

Allocates room for values of type `T` from the heap. The memory is not initialised.

The first form is the current one. A `LayoutT` describes the room required, and the result is an `Allocation[T]`, a handle that owns the memory and must be released with `dealloc(allocation^)` on every path. The compiler reports any path on which it is not released. `allocation.unsafe_ptr()` returns a pointer into it and `allocation.unsafe_span()` returns a span over it.

The second form, with a count, returns a bare pointer, which the program frees with `p.unsafe_free()`. This standard library marks it deprecated, with the warning `alloc without a Layout is deprecated`, and names `unsafe_allocT` as the same call without the warning. The older `p.free()` also produces a warning, which names `unsafe_free`.

On ROSLIN the heap is the C library's, `malloc`. For a program that uses the riscos package it is below 2 GB, as RISC OS's own C programs' heaps are, so every address fits in a 32-bit word of a RISC OS block.

For blocks to pass to SWIs, use the riscos package's [`riscos.swi.alloc`](../riscos/02-swi.md#alloc), which zeroes the memory and aligns it to 16 bytes, and its [`Buffer`](../riscos/02-swi.md#buffer), which frees itself safely.

```mojo
from std.memory import Layout, dealloc


def main():
    var a = alloc(Layout[Int32](count=4))
    var p = a.unsafe_ptr()
    for i in range(4):
        p[unsafe_offset=i] = Int32(i * 10)
    print(p[unsafe_offset=3])
    dealloc(a^)
```

See also: [unsafe_alloc](#unsafe_alloc).

### unsafe_alloc

```
unsafe_alloc[T](count: Int, *, alignment: Int = align_of[T]()) -> Pointer[T, MutUntrackedOrigin]
```

Allocates room for `count` values of type `T` and returns a bare pointer, which the program frees with `p.unsafe_free()`. Nothing checks that it is freed, or freed only once.

See also: [alloc](#alloc), [dealloc](#dealloc).

### dealloc

```
dealloc(var allocation: Allocation[T])
```

Releases the memory of an `Allocation`.

See also: [unsafe_alloc](#unsafe_alloc), [stack_allocation](#stack_allocation).

### stack_allocation

```
stack_allocation[count, dtype, alignment=...]() -> Pointer
```

Room for `count` values of a numeric type in the current function's stack frame. It is freed when the function returns, and costs nothing to free. A pointer to it must not be kept after the function returns. The riscos package's `wimp.initialise` documents a fault that was caused by returning such a pointer from a helper function.

```mojo
from std.memory import stack_allocation


def main():
    var buf = stack_allocation[16, DType.uint8]()
    buf[unsafe_offset=0] = 65
    print(buf[unsafe_offset=0])
```

See also: [dealloc](#dealloc).

## Memory functions

These are in `std.memory`. Each takes counts in elements of the pointer's type.

### unsafe_memcpy

```
unsafe_memcpy(*, dest: MutPointer[T], src: Pointer[T], count: Int)
```

Copies `count` values from `src` to `dest`. The two must not overlap.

See also: [unsafe_memmove](#unsafe_memmove).

### unsafe_memmove

```
unsafe_memmove(*, dest: MutPointer[T], src: ImmPointer[T], count: Int)
```

The same, for regions that may overlap.

See also: [unsafe_memcpy](#unsafe_memcpy), [unsafe_memset](#unsafe_memset).

### unsafe_memset

```
unsafe_memset(ptr: MutPointer, value: Byte, count: Int)
```

Sets `count` bytes to `value`.

See also: [unsafe_memmove](#unsafe_memmove), [unsafe_memset_zero](#unsafe_memset_zero).

### unsafe_memset_zero

```
unsafe_memset_zero(ptr: MutPointer, count: Int)
```

Sets `count` elements to zero.

See also: [unsafe_memset](#unsafe_memset), [unsafe_memcmp](#unsafe_memcmp).

### unsafe_memcmp

```
unsafe_memcmp(s1: ImmPointer[T], s2: ImmPointer[T], count: Int) -> Int
```

Compares `count` elements. The result is 0 when they are equal, and less than 0 or more than 0 when the first difference is smaller or larger in `s1`.

See also: [unsafe_memset_zero](#unsafe_memset_zero), [bitcast](#bitcast).

### bitcast

```
bitcast[dtype, width](value: SIMD) -> SIMD
```

The same bits seen as another numeric type: `bitcastDType.uint32)` is `0x3F800000`.

This standard library has no `memcpy`, `memset` or `memset_zero`. Their names here are `unsafe_memcpy`, `unsafe_memset` and `unsafe_memset_zero`.

See also: [unsafe_memcmp](#unsafe_memcmp).

## Span

### Span

```
Span[T, origin]
xs[a:b]
Span(list)
```

A view of values stored consecutively in memory, which may be part or all of a `List`, an `Array` or a `String`'s bytes. It does not own them. It has a length and can be indexed and looped over, and many standard library functions, such as `sort`, take one.

| Method | Effect |
|---|---|
| `len(s)`, `s[i]`, `for x in s` | Length, element, loop |
| `s.fill(v)` | Sets every element to `v` |
| `s.copy_from(other)` | Copies in the elements of another span of the same length |
| `s.reverse()` | Reverses the elements in place |
| `s.swap_elements(i, j)` | Exchanges two elements |
| `s.unsafe_ptr()` | A pointer to the first element |
| `s.unsafe_get(i)` | Element `i`, with no check that `i` is in range |
| `s.unsafe_subspan(offset=..., length=...)` | Part of the span |
| `s.binary_search_by[f]()` | Finds an element in a sorted span |

The riscos package makes a span over memory that RISC OS filled, to turn it into a `String`:

```
String(unsafe_from_utf8=Span[Byte, MutUntrackedOrigin](unsafe_ptr=p, length=n))
```

## Pointers that own

### OwnedPointer

```
OwnedPointer(value)
```

Holds one value on the heap and frees it when the `OwnedPointer` is destroyed. `p[]` accesses the value. It is useful for a large value that should not be copied or moved, or a struct that refers to itself.

See also: [ArcPointer](#arcpointer).

### ArcPointer

```
ArcPointer(value)
```

Holds one value on the heap, shared by every copy of the `ArcPointer`. The value is freed when the last copy is destroyed. The count of copies is kept with atomic operations, so copies may be used by several threads.

See also: [OwnedPointer](#ownedpointer).

## Calling C

### external_call

```
external_call["symbol", ReturnType](arguments...)
```

Calls a C function by its symbol name. The function must be linked into the program, because a missing symbol makes the whole link fail, not only the one call. Arguments are passed as C would pass them, with integers and pointers in registers, and `Int` as a 64-bit value. A function that returns nothing is called with `NoneType` as its return type, or with `Int32` and its result discarded.

Every SWI binding in the riscos package is an `external_call` to a C shim named after the SWI, such as `external_call["OS_ReadMonotonicTime", Int32]()`, and `riscos.swi` calls `rmj_swi` in ROSLIN's `mojo_os.c` this way. A program can call the C library (musl) the same way:

```mojo
from std.ffi import external_call, c_int


def main():
    var pid = external_call["getpid", c_int]()
    print("process", pid)
```

Spell every argument's type exactly. A call with the wrong types compiles, and corrupts the call at run time.

See also: [OwnedDLHandle](#owneddlhandle).

### C types

`std.ffi` names the C types for use with `external_call`:

| Mojo name | C type | On ROSLIN |
|---|---|---|
| `c_char` | `char` | `Int8` |
| `c_uchar` | `unsigned char` | `UInt8` |
| `c_short`, `c_ushort` | `short`, `unsigned short` | `Int16`, `UInt16` |
| `c_int`, `c_uint` | `int`, `unsigned int` | `Int32`, `UInt32` |
| `c_long`, `c_ulong` | `long`, `unsigned long` | 64 bits |
| `c_long_long`, `c_ulong_long` | `long long`, `unsigned long long` | 64 bits |
| `c_size_t`, `c_ssize_t` | `size_t`, `ssize_t` | `UInt`, `Int` |
| `c_float`, `c_double` | `float`, `double` | `Float32`, `Float64` |

`CStringSlice` is a view of a zero-terminated C string, which `String.as_c_string_slice()` returns.

### OwnedDLHandle

`std.ffi.OwnedDLHandle` loads a shared library at run time with `dlopen`. A ROSLIN Mojo program is linked statically, with every library it uses inside it, and `dlopen` always fails in a static program. The exception is a program that imports `std.python`, which is linked dynamically and loads Python's library this way.

See also: [external_call](#external_call).

## See also

- [Ownership and lifetimes](../language/08-ownership-and-lifetimes.md)
- [riscos.swi](../riscos/02-swi.md)
- [Registers, words and addresses](../riscos/01-the-riscos-package.md#registers-words-and-addresses)

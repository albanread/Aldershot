# Types

Every value in a C or C++ program has a type, which the compiler knows, and which determines how much memory the value occupies and what can be done with it. This chapter describes the arithmetic types and their sizes on ROSLIN, `bool` and `void`, how one type is converted to another, and what happens when arithmetic overflows. Pointers and arrays are in [Pointers, arrays and memory](07-pointers-arrays-and-memory.md), and structures in [Structures, unions and enumerations](08-structures-unions-and-enumerations.md).

## Sizes on ROSLIN

ROSLIN's programs are 64-bit Linux programs, which follow the model called LP64, in which `int` is 32 bits and `long` and pointers are 64. This is the same on AArch64 and on x86-64, with two exceptions in the last rows of the table.

| Type | Bytes | Range |
|---|---|---|
| `signed char` | 1 | -128 to 127 |
| `unsigned char` | 1 | 0 to 255 |
| `short` | 2 | -32768 to 32767 |
| `unsigned short` | 2 | 0 to 65535 |
| `int` | 4 | -2147483648 to 2147483647 |
| `unsigned int` | 4 | 0 to 4294967295 |
| `long`, `long long` | 8 | -9223372036854775808 to 9223372036854775807 |
| `unsigned long`, `unsigned long long` | 8 | 0 to 18446744073709551615 |
| `__int128`, `unsigned __int128` | 16 | about ±1.7 × 10^38, and 0 to 3.4 × 10^38 |
| `float` | 4 | IEEE 754 single: about 7 decimal digits, up to about 3.4 × 10^38 |
| `double` | 8 | IEEE 754 double: about 16 digits, up to about 1.8 × 10^308 |
| A pointer, `size_t`, `ptrdiff_t`, `intptr_t` | 8 | |
| `bool` (`_Bool`) | 1 | 0 or 1 |
| `wchar_t` | 4 | Unsigned on AArch64, signed on x86-64 |
| `char` | 1 | **Unsigned on AArch64** (0 to 255), **signed on x86-64** (-128 to 127) |
| `long double` | 16 | AArch64: IEEE quadruple, about 34 digits, in software. x86-64: the x87's 80-bit extended, about 19 digits |

`limits.h` defines the ranges as macros (`INT_MAX`, `LONG_MIN`, `CHAR_BIT` and the rest), and `float.h` defines those of the floating types (`DBL_EPSILON`, `FLT_MAX`).

`sizeof` gives a type's or a value's size in bytes: `sizeof(int)` is 4, and `sizeof x` is the size of `x`'s type.

### The sign of char

Plain `char` is a distinct type, with the range of either `signed char` or `unsigned char`. On ROSLIN's AArch64 machines it is unsigned, as on RISC OS, and on its x86-64 machines it is signed. A program that keeps a byte above 127 in a `char` and compares it with a negative number, or uses it as an array index, behaves differently on the two processors. Use `unsigned char` (or `uint8_t`) for bytes, and `char` for text only. `-funsigned-char` or `-fsigned-char` makes plain `char` one or the other on both.

### Exact widths

`stdint.h` names integers by their width, which is the same on every machine. Use them where a size matters, for example in a file's layout, a RISC OS block or a network message.

| Type | Is |
|---|---|
| `int8_t`, `int16_t`, `int32_t`, `int64_t` | Signed, exactly that many bits |
| `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | Unsigned, exactly that many bits |
| `intptr_t`, `uintptr_t` | Big enough to hold a pointer |
| `intmax_t`, `uintmax_t` | The widest |
| `int_least16_t`, `int_fast32_t` ... | At least that wide; the fastest at least that wide |

Their limits are `INT32_MAX`, `UINT8_MAX` and so on, and `INT64_C(5)` writes a constant of the type. `inttypes.h` defines their `printf` formats: `printf("%" PRId64 "\n", n)`. `size_t` (from `stddef.h`) is the type of sizes and of `sizeof`, and its format is `%zu`.

## Integers

Integer arithmetic is done in `int` or wider. Operands narrower than `int` (`char`, `short`, `bool`, bit-fields) are first *promoted* to `int`. Then, if the two operands differ, the narrower is converted to the wider, and if one is unsigned and the other is signed and of the same width, the signed one is converted to unsigned. The last rule can be surprising:

```c
#include <stdio.h>

int main(void)
{
    unsigned int u = 1;
    int i = -1;
    if (i < u) printf("as expected\n");
    else printf("-1 is not less than 1u: it was converted to 4294967295\n");
    return 0;
}
```

The compiler warns of such comparisons with `-Wall -Wextra` (`-Wsign-compare`).

Unsigned arithmetic wraps round, so `UINT_MAX + 1u` is 0. **Signed arithmetic that overflows is undefined behaviour**: the program may do anything, and the optimiser assumes it never happens. Check before an operation that may overflow, or use the checked built-ins:

```c
#include <stdbool.h>
#include <stdio.h>

int main(void)
{
    int a = 2000000000, b = 2000000000, sum;
    if (__builtin_add_overflow(a, b, &sum)) printf("too big\n");
    else printf("%d\n", sum);
    return 0;
}
```

`__builtin_sub_overflow` and `__builtin_mul_overflow` do the same for subtraction and multiplication. C23's `stdckdint.h` names them `ckd_add`, `ckd_sub` and `ckd_mul`.

Integer division truncates towards zero: `7 / 2` is 3 and `-7 / 2` is -3. `%` gives the remainder, with the sign of the dividend: `-7 % 2` is -1. Dividing by zero is undefined.

Shifting by a negative count, or by the operand's width or more, is undefined, and so is shifting a negative number left. Shift unsigned values instead.

## Floating point

`float`, `double` and `long double` are binary floating point, as IEEE 754 defines it. Most programs use `double`. A floating value has a limited precision, so `0.1 + 0.2 == 0.3` is false. Compare floating values with a tolerance, or keep money as integers of the smallest unit.

Floating operations do not trap. Dividing by zero produces an infinity (`INFINITY`), and an operation with no answer, such as `0.0 / 0.0` or `sqrt(-1)`, produces a NaN ("not a number"), which is unequal even to itself. `isnan()`, `isinf()` and `isfinite()` in `math.h` test for them. `fenv.h` reads and sets the rounding mode and the exception flags.

Converting a floating value to an integer truncates towards zero, and the result is undefined if the value is outside the integer's range. Converting a large integer to `float` or `double` may lose its lowest digits.

`complex.h` provides complex numbers: `double complex z = 1.0 + 2.0 * I;`.

## bool

`bool` (`_Bool`, with `stdbool.h` in C17; a keyword in C23 and C++) holds `true` (1) or `false` (0). Any scalar converted to `bool` is `false` if it is zero (or a null pointer) and `true` otherwise. Conditions in `if` and `while` treat any scalar in the same way.

## void

`void` is the type that has no value. A function that returns nothing returns `void`, and `(void)x;` discards a value, as the templates do to show that an argument is unused. `void *` is a pointer to anything, which C converts to and from any other object pointer without a cast (C++ needs `static_cast` from `void *`).

## Conversions

A value is converted to another type when it is assigned, passed to a function, returned, or used with a value of another type in arithmetic. Most conversions are made silently:

| From | To | Result |
|---|---|---|
| An integer | A wider integer | The same value |
| An integer | An unsigned integer too narrow | The value modulo 2 to the width: `(uint8_t)300` is 44 |
| An integer | A signed integer too narrow | Not defined by C; on ROSLIN, the low bits, as two's complement |
| A floating value | An integer | Truncated towards zero; undefined if out of range |
| An integer | A floating type | The nearest value the type holds |
| `double` | `float` | Rounded; an infinity if too large |
| Any scalar | `bool` | 0 if zero, else 1 |

A *cast* writes a conversion out explicitly: `(int)3.7` is 3, and `(double)n / 2` divides in floating point. C++ has its own casts, which state their purpose: `static_cast<int>(3.7)` for an ordinary conversion, `reinterpret_cast` for reading bits as another type, `const_cast` to remove `const`. See [C++ for C programmers](10-cpp-for-c-programmers.md#casts).

## typeof and _Generic

`typeof(x)` (C23, and in clang's C17 as `__typeof__`) is the type of an expression. `_Generic` chooses an expression according to a value's type, which lets a macro work for several types:

```c
#include <stdio.h>

#define type_name(x) _Generic((x), int: "int", double: "double", char *: "string", default: "other")

int main(void)
{
    printf("%s %s %s\n", type_name(1), type_name(2.0), type_name("three"));
    return 0;
}
```

## Atomic types

`_Atomic int` (or `atomic_int` from `stdatomic.h`) is an integer that several threads may read and change at the same time without a lock. See [Linux calls](../library/05-linux-calls.md#threads) and, for C++, [concurrency](../library/11-cpp-concurrency.md#atomics).

## See also

- [Declarations and storage](03-declarations-and-storage.md)
- [Expressions and operators](04-expressions-and-operators.md)
- [Limits](../appendix/04-limits.md)

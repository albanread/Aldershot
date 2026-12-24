# Numbers and mathematics

This chapter covers the numeric types' own operations, the SIMD vector type, and the standard library's modules of mathematical functions: `std.math`, `std.bit` and `std.utils.numerics`. The types themselves are introduced in [types and values](../language/02-types-and-values.md#integers).

## The numeric types

`Int`, `UInt`, `Int8` to `Int256`, `UInt8` to `UInt256`, `Float16`, `BFloat16`, `Float32` and `Float64` are all `SIMD` types with one element. Every operation of `SIMD` below works on them too, and the arithmetic, bitwise and comparison operators of [expressions and operators](../language/04-expressions-and-operators.md) are defined for each.

### Int

```
Int(value)
Int.MIN
Int.MAX
```

The integer type, which on ROSLIN is 64 bits and signed. `Int(x)` converts from any other number, from a `Bool`, or from a string. A conversion from a string raises an error if the string is not a decimal number. A conversion from a floating-point number discards the fraction, rounding towards zero. A floating-point literal must first be converted to a `Float64`. `Int(3.9)` fails to compile with `the SIMD type must be floating point`, so write `Int(Float64(3.9))` instead.

```mojo
def main() raises:
    var a = Int(Float64(3.9))     # 3
    var b = Int(Float64(-3.9))    # -3
    var c = Int("1234")
    print(a, b, c, Int.MAX)
```

See also: [Float64](#float64).

### Float64

```
Float64(value)
```

The double-precision floating-point type. `Float64(x)` converts from an integer, another float type, or a string, which raises an error if it is not a number. `Float64` has the methods of `SIMD`, such as `cast` and `clamp`, and the functions of `std.math` accept it.

See also: [Int](#int).

### Fixed-width types

```
Int8(x)  Int16(x)  Int32(x)  Int64(x)  Int128(x)  Int256(x)
UInt8(x) UInt16(x) UInt32(x) UInt64(x) UInt128(x) UInt256(x) UInt(x)
Float16(x)  BFloat16(x)  Float32(x)
```

Each converts a value to that type. A conversion to a narrower integer keeps the low bits, so `UInt8(300)` is 44. Each type has `MIN` and `MAX`.

The riscos package's generated SWI bindings take `Int32` arguments, the width of a RISC OS register on BOX. A program converts with `Int32(n)` when it calls them.

## SIMD

### SIMD

```
SIMD[dtype, width](value1, value2, ...)
SIMD[dtype, width](fill)
```

A vector of `width` elements of the element type `dtype`, which the processor operates on together. `width` is a power of two. A vector made from one value has that value in every element.

| Parameter | Meaning |
|---|---|
| `dtype` | The element type: `DType.float32`, `DType.int`, `DType.uint8` and so on |
| `width` | The number of elements |

Arithmetic, bitwise operators and the `std.math` functions work element by element. The comparison operators `==`, `<` and the rest return a single `Bool` for a one-element vector. For a vector, the methods `eq`, `ne`, `lt`, `le`, `gt` and `ge` return a mask, which is a vector of `Bool`s, one for each element. Elements are read and written with `v[i]`.

```mojo
def main():
    var a = SIMD[DType.float32, 4](1.0, 2.0, 3.0, 4.0)
    var b = SIMD[DType.float32, 4](10.0)
    var c = a * b + 1.0
    print(c)                           # [11.0, 21.0, 31.0, 41.0]
    print(c.reduce_add(), c[2])        # 104.0 31.0
    var mask = a.gt(2.0)
    print(mask.select(a, b))           # [10.0, 10.0, 3.0, 4.0]
```

The methods of `SIMD`:

| Method | Returns |
|---|---|
| `v.cast[DType.x]()` | The vector with its elements converted to another type |
| `v.eq(w)`, `ne`, `lt`, `le`, `gt`, `ge` | A mask of element-by-element comparisons |
| `mask.select(a, b)` | For each element, `a`'s where the mask is true and `b`'s where false |
| `v.clamp(lo, hi)` | Each element limited to the range from `lo` to `hi` |
| `v.fma(m, acc)` | `v * m + acc` in one rounding: a fused multiply-add |
| `v.reduce_add()`, `reduce_mul()`, `reduce_min()`, `reduce_max()` | The sum, product, minimum or maximum of all elements |
| `v.reduce_and()`, `reduce_or()` | All elements combined with `&` or `\|` |
| `v.reduce_bit_count()` | The number of bits set in all elements |
| `v.sum()`, `v.product()` | The same as `reduce_add` and `reduce_mul` |
| `v.slice[n, offset=k]()` | `n` elements starting at `k`, as a narrower vector |
| `v.insertoffset=k` | The vector with `w`'s elements inserted at `k` |
| `v.join(w)` | A vector twice as wide, with `v`'s elements then `w`'s |
| `v.split()` | The two halves, as a tuple |
| `v.interleave(w)`, `v.deinterleave()` | Elements of two vectors alternated, and the reverse |
| `v.shuffle[i, j, ...]()` | A vector of the elements at the given indexes |
| `v.rotate_left[n]()`, `rotate_right[n]()` | The elements rotated by `n` places |
| `v.shift_left[n]()`, `shift_right[n]()` | The elements shifted by `n` places, with zeros shifted in |
| `v.reversed()` | The elements in reverse order |
| `v.is_power_of_two()` | A mask of the elements that are powers of two |
| `v.to_bits()` | The elements' bits, as unsigned integers of the same width |
| `v.as_bytes()`, `SIMD.from_bytes(bytes)` | The vector as bytes, and back |
| `v.value()` | The single element of a scalar |

See also: [DType](#dtype).

### DType

```
DType.int  DType.uint  DType.bool
DType.int8 ... DType.int256  DType.uint8 ... DType.uint256
DType.float16  DType.bfloat16  DType.float32  DType.float64
```

Names an element type, for `SIMD`, `Scalar` and the many standard library functions that take one. It has methods that answer questions at compile time, such as `is_integral()`, `is_floating_point()` and `is_unsigned()`.

See also: [SIMD](#simd-1), [Scalar](#scalar).

### Scalar

```
Scalar[dtype]
```

`SIMD[dtype, 1]`: one number of the element type. `Int` is `Scalar[DType.int]` and `Float64` is `Scalar[DType.float64]`.

See also: [DType](#dtype).

## std.math

`std.math` contains the mathematical functions. Import each one by name:

```mojo
from std.math import sqrt, sin, cos, atan2, pi, floor, gcd


def main():
    var angle = atan2(1.0, 1.0)
    print(sqrt(2.0), sin(pi / 2.0), cos(0.0), angle * 180.0 / pi)
    print(floor(-2.5), gcd(12, 18))
```

The functions that take a floating-point value take any float type, scalar or vector, and return the same type. On ROSLIN they are the standard library's own code or the C library's (musl), linked into the program.

### Constants

| Name | Value |
|---|---|
| `pi` | 3.14159265358979... |
| `e` | 2.71828182845904... |
| `tau` | 2 × `pi` |
| `log2e` | log₂ e, 1.44269504088896... (from `std.math.constants`) |

The riscos package's [`riscos.maths.PI`](../riscos/10-workers-text-and-maths.md#pi) is the same number under BBC BASIC's name.

See also: [sqrt](#sqrt).

### Powers, roots and logarithms

#### sqrt

```
sqrt(x)
```

The square root. For an `Int`, the integer square root.

See also: [rsqrt](#rsqrt).

#### rsqrt

```
rsqrt(x)
```

1 divided by the square root.

See also: [sqrt](#sqrt), [cbrt](#cbrt).

#### cbrt

```
cbrt(x)
```

The cube root.

See also: [rsqrt](#rsqrt), [exp](#exp).

#### exp

```
exp(x)
```

e to the power `x`.

See also: [cbrt](#cbrt), [exp2](#exp2).

#### exp2

```
exp2(x)
```

2 to the power `x`.

See also: [exp](#exp), [expm1](#expm1).

#### expm1

```
expm1(x)
```

e to the power `x`, minus 1, accurate for small `x`.

See also: [exp2](#exp2), [log](#log).

#### log

```
log(x)
```

The natural logarithm.

See also: [expm1](#expm1), [log2](#log2).

#### log2

```
log2(x)
```

The logarithm to base 2.

See also: [log](#log), [log10](#log10).

#### log10

```
log10(x)
```

The logarithm to base 10.

See also: [log2](#log2), [log1p](#log1p).

#### log1p

```
log1p(x)
```

The natural logarithm of 1 + `x`, accurate for small `x`.

See also: [log10](#log10), [logb](#logb).

#### logb

```
logb(x)
```

The exponent of `x` as a floating-point value.

See also: [log1p](#log1p), [hypot](#hypot).

#### hypot

```
hypot(x, y)
```

The square root of x² + y², without intermediate overflow.

See also: [logb](#logb), [recip](#recip).

#### recip

```
recip(x)
```

1 divided by `x`.

See also: [hypot](#hypot), [sin](#sin).

### Trigonometry

The angles are in radians. [`riscos.maths.radians`](../riscos/10-workers-text-and-maths.md#radians) and [`degrees`](../riscos/10-workers-text-and-maths.md#degrees) convert.

#### sin

```
sin(x)
```

The sine.

See also: [recip](#recip), [cos](#cos).

#### cos

```
cos(x)
```

The cosine.

See also: [sin](#sin), [tan](#tan).

#### tan

```
tan(x)
```

The tangent.

See also: [cos](#cos), [asin](#asin).

#### asin

```
asin(x)
```

The arcsine, from -π/2 to π/2.

See also: [tan](#tan), [acos](#acos).

#### acos

```
acos(x)
```

The arccosine, from 0 to π.

See also: [asin](#asin), [atan](#atan).

#### atan

```
atan(x)
```

The arctangent, from -π/2 to π/2.

See also: [acos](#acos), [atan2](#atan2).

#### atan2

```
atan2(y, x)
```

The angle of the point (x, y) from the x axis, from -π to π. The first argument is `y`.

See also: [atan](#atan), [sinh](#sinh).

#### sinh

```
sinh(x)
```

The hyperbolic sine.

See also: [atan2](#atan2), [cosh](#cosh).

#### cosh

```
cosh(x)
```

The hyperbolic cosine.

See also: [sinh](#sinh), [tanh](#tanh).

#### tanh

```
tanh(x)
```

The hyperbolic tangent.

See also: [cosh](#cosh), [asinh](#asinh).

#### asinh

```
asinh(x)
```

The inverse hyperbolic sine.

See also: [tanh](#tanh), [acosh](#acosh).

#### acosh

```
acosh(x)
```

The inverse hyperbolic cosine.

See also: [asinh](#asinh), [atanh](#atanh).

#### atanh

```
atanh(x)
```

The inverse hyperbolic tangent.

See also: [acosh](#acosh), [floor](#floor).

### Rounding and parts of a number

#### floor

```
floor(x)
```

The largest whole number not greater than `x`: `floor(-2.5)` is -3.0.

See also: [atanh](#atanh), [ceil](#ceil).

#### ceil

```
ceil(x)
```

The smallest whole number not less than `x`.

See also: [floor](#floor), [trunc](#trunc).

#### trunc

```
trunc(x)
```

`x` with its fraction dropped, towards zero.

See also: [ceil](#ceil), [modf](#modf).

#### modf

```
modf(x) -> Tuple
```

The whole part and the fraction of `x`, as a tuple.

See also: [trunc](#trunc), [frexp](#frexp).

#### frexp

```
frexp(x) -> Tuple
```

A mantissa from 0.5 to 1 and a power of two whose product is `x`.

See also: [modf](#modf), [ldexp](#ldexp).

#### ldexp

```
ldexp(x, exp)
```

`x` times 2 to the power `exp`.

See also: [frexp](#frexp), [scalb](#scalb).

#### scalb

```
scalb(x, exp)
```

The same as `ldexp`, with a floating-point exponent.

See also: [ldexp](#ldexp), [copysign](#copysign).

#### copysign

```
copysign(magnitude, sign)
```

The magnitude of the first with the sign of the second.

See also: [scalb](#scalb), [remainder](#remainder).

#### remainder

```
remainder(x, y)
```

The IEEE remainder of `x` divided by `y`: `x - n*y`, with `n` the nearest whole number to `x/y`.

See also: [copysign](#copysign), [ulp](#ulp).

#### ulp

```
ulp(x)
```

The gap between `x` and the next representable number above it.

See also: [remainder](#remainder), [fma](#fma).

#### fma

```
fma(a, b, c)
```

`a * b + c`, rounded once.

See also: [ulp](#ulp), [clamp](#clamp).

#### clamp

```
clamp(x, lower, upper)
```

`x` limited to the range from `lower` to `upper`.

See also: [fma](#fma), [isclose](#isclose).

#### isclose

```
isclose(a, b, *, atol=..., rtol=...)
```

True when two floating-point values are equal within the given absolute and relative tolerances.

See also: [clamp](#clamp), [ceildiv](#ceildiv).

### Integer functions

#### ceildiv

```
ceildiv(numerator, denominator)
```

Division rounded up: `ceildiv(7, 2)` is 4. It is useful for questions such as "how many blocks of this size".

See also: [isclose](#isclose), [align_up](#align_up).

#### align_up

```
align_up(value, alignment) -> Int
```

The smallest multiple of `alignment` not less than `value`. RISC OS blocks are word aligned, for which use `align_up(n, 4)`.

See also: [ceildiv](#ceildiv), [align_down](#align_down).

#### align_down

```
align_down(value, alignment) -> Int
```

The largest multiple of `alignment` not greater than `value`.

See also: [align_up](#align_up), [gcd](#gcd).

#### gcd

```
gcd(m, n) -> Int
gcd(*values) -> Int
```

The greatest common divisor.

See also: [align_down](#align_down), [lcm](#lcm).

#### lcm

```
lcm(m, n) -> Int
lcm(*values) -> Int
```

The least common multiple.

See also: [gcd](#gcd), [factorial](#factorial).

#### factorial

```
factorial(n: Int) -> Int
```

n!, the product of the whole numbers from 1 to `n`.

See also: [lcm](#lcm), [comb](#comb).

#### comb

```
comb(n: Int, k: Int) -> Int
```

The number of ways to choose `k` things from `n`, without regard to order.

See also: [factorial](#factorial), [perm](#perm).

#### perm

```
perm(n: Int, k: Int = -1) -> Int
```

The number of ways to choose `k` things from `n` in order. If `k` is omitted, the result is `n!`.

See also: [comb](#comb), [iota](#iota).

#### iota

```
iota[dtype, width](offset=0) -> SIMD
iota(span, offset=0)
```

A vector, or a span filled in place, holding `offset`, `offset + 1`, `offset + 2` and so on.

See also: [perm](#perm), [erf](#erf).

### Special functions

#### erf

```
erf(x)
```

The error function.

See also: [iota](#iota), [erfc](#erfc).

#### erfc

```
erfc(x)
```

1 - erf(x).

See also: [erf](#erf), [gamma](#gamma).

#### gamma

```
gamma(x)
```

The gamma function: (x - 1)! for whole numbers.

See also: [erfc](#erfc), [lgamma](#lgamma).

#### lgamma

```
lgamma(x)
```

The natural logarithm of the absolute value of the gamma function.

See also: [gamma](#gamma), [j0](#j0).

#### j0

```
j0(x)
```

The Bessel function of the first kind, order 0.

See also: [lgamma](#lgamma), [j1](#j1).

#### j1

```
j1(x)
```

The Bessel function of the first kind, order 1.

See also: [j0](#j0), [y0](#y0).

#### y0

```
y0(x)
```

The Bessel function of the second kind, order 0.

See also: [j1](#j1), [y1](#y1).

#### y1

```
y1(x)
```

The Bessel function of the second kind, order 1.

See also: [y0](#y0).

### Functions also in the prelude

`abs`, `min`, `max`, `pow`, `round` and `divmod` are defined in `std.math` and imported into every module by the prelude. See [arithmetic](01-built-in-functions.md#arithmetic).

## Special values

`std.utils.numerics` handles the special floating-point values. It is imported as `from std.utils.numerics import inf, nan, isnan`, and `std.math` also exports these names, so `from std.math import isnan` works too.

#### inf

```
inf[DType.float64]()
```

Positive infinity of a float type. `-inf[...]()` is negative infinity.

See also: [nan](#nan).

#### nan

```
nan[DType.float64]()
```

A "not a number" value of a float type.

See also: [inf](#inf), [isnan](#isnan).

#### isnan

```
isnan(x) -> Bool
```

Whether `x` is a NaN. A NaN is not equal to anything, including itself, so `x == x` is false for a NaN.

See also: [nan](#nan), [isinf](#isinf).

#### isinf

```
isinf(x) -> Bool
```

Whether `x` is plus or minus infinity.

See also: [isnan](#isnan), [isfinite](#isfinite).

#### isfinite

```
isfinite(x) -> Bool
```

Whether `x` is neither infinite nor a NaN.

See also: [isinf](#isinf), [nextafter](#nextafter).

#### nextafter

```
nextafter(x, y)
```

The next representable number after `x` in the direction of `y`.

See also: [isfinite](#isfinite).

## std.bit

`std.bit` works on the bits of integers.

| Function | Returns |
|---|---|
| `pop_count(x)` | The number of bits set |
| `count_leading_zeros(x)` | The number of zero bits above the highest set bit |
| `count_trailing_zeros(x)` | The number of zero bits below the lowest set bit |
| `bit_width(x)` | The number of bits needed to hold `x` |
| `bit_not(x)` | Every bit inverted, as `~x` |
| `bit_reverse(x)` | The bits in reverse order |
| `byte_swap(x)` | The bytes in reverse order, which converts little-endian to big-endian and back |
| `rotate_bits_leftn`, `rotate_bits_rightn` | The bits rotated by `n` places |
| `next_power_of_two(x)`, `prev_power_of_two(x)` | The nearest power of two above or below |
| `log2_floor(x)`, `log2_ceil(x)` | The base 2 logarithm, rounded down or up |

```mojo
from std.bit import pop_count, count_trailing_zeros, byte_swap


def main():
    var flags = UInt32(0b10110000)
    print(pop_count(flags), count_trailing_zeros(flags))   # 3 4
    print(hex(byte_swap(UInt32(0x12345678))))              # 0x78563412
```

## std.random

`std.random` generates pseudo-random numbers. See [std.random](06-system-and-files.md#stdrandom).

## See also

- [Types and values](../language/02-types-and-values.md)
- [Expressions and operators](../language/04-expressions-and-operators.md)
- [riscos.maths](../riscos/10-workers-text-and-maths.md#maths)

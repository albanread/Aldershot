# The math module

The `math` module provides the mathematical functions for real numbers. The other mathematics modules, `cmath`, `decimal`, `fractions`, `random` and `statistics`, are described in [Other mathematics modules](17-maths-modules.md).

## math

The `math` module is built into the interpreter. Its functions take integers or floats and, unless an entry says otherwise, return a `float`. A value outside a function's domain raises `ValueError`, and a result too large for a float raises `OverflowError`.

### Constants

| Name | Value |
|---|---|
| `math.pi` | π, 3.141592653589793 |
| `math.tau` | 2π, 6.283185307179586 |
| `math.e` | e, 2.718281828459045 |
| `math.inf` | Positive infinity |
| `math.nan` | Not a number |

#### math.pi

```python
math.pi
```

π, the ratio of a circle's circumference to its diameter: 3.141592653589793.

```python
import math
print(math.pi)
```

#### math.tau

```python
math.tau
```

2π, the ratio of a circle's circumference to its radius: 6.283185307179586.

```python
import math
print(math.tau)
```

#### math.e

```python
math.e
```

e, the base of natural logarithms: 2.718281828459045.

```python
import math
print(math.e)
```

#### math.inf

```python
math.inf
```

Positive infinity, as a float. `-math.inf` is negative infinity.

```python
import math
print(math.inf)
```

#### math.nan

```python
math.nan
```

A float that is not a number. It is not equal to any value, including itself, so test for it with `math.isnan()`.

```python
import math
print(math.nan)
```

### Rounding and parts

#### math.ceil

```python
math.ceil(x, /)
```

Returns the smallest integer not less than `x`, as an `int`.

```python
import math
print(math.ceil(2.1), math.ceil(-2.1))    # 3 -2
```

#### math.floor

```python
math.floor(x, /)
```

Returns the largest integer not greater than `x`, as an `int`.

```python
import math
print(math.floor(2.9), math.floor(-2.1))    # 2 -3
```

#### math.trunc

```python
math.trunc(x, /)
```

Returns `x` with its fractional part removed, towards zero, as an `int`.

```python
import math
print(math.trunc(-2.9))    # -2
```

#### math.modf

```python
math.modf(x, /)
```

Returns the fractional and integer parts of `x`, both as floats with the sign of `x`.

```python
import math
print(math.modf(3.25))    # (0.25, 3.0)
```

#### math.fabs

```python
math.fabs(x, /)
```

Returns the absolute value of `x`, always as a float.

```python
import math
print(math.fabs(-3))    # 3.0
```

#### math.copysign

```python
math.copysign(x, y, /)
```

Returns the magnitude of `x` with the sign of `y`.

```python
import math
print(math.copysign(3, -0.0))    # -3.0
```

#### math.fmod

```python
math.fmod(x, y, /)
```

Returns the remainder of `x / y` with the sign of `x`, as C's `fmod()` does. For floats it is often preferred to `%`, whose result has the sign of `y`.

```python
import math
print(math.fmod(-7, 2), -7 % 2)    # -1.0 1
```

#### math.remainder

```python
math.remainder(x, y, /)
```

Returns the IEEE 754 remainder, which is `x - n*y`, where `n` is the integer nearest to `x / y`.

```python
import math
print(math.remainder(7, 4))    # -1.0
```

#### math.frexp

```python
math.frexp(x, /)
```

Returns the mantissa and exponent of `x` as `(m, e)`, where `x == m * 2**e` and `0.5 <= abs(m) < 1`.

```python
import math
print(math.frexp(8.0))    # (0.5, 4)
```

#### math.ldexp

```python
math.ldexp(x, i, /)
```

Returns `x * 2**i`.

```python
import math
print(math.ldexp(0.5, 4))    # 8.0
```

#### math.nextafter

```python
math.nextafter(x, y, /, *, steps=None)
```

Returns the next float after `x` towards `y`, or `steps` floats along.

```python
import math
print(math.nextafter(1.0, 2.0))    # 1.0000000000000002
```

#### math.ulp

```python
math.ulp(x, /)
```

Returns the value of the least significant bit of `x`, which is the gap to the next float.

```python
import math
print(math.ulp(1.0))    # 2.220446049250313e-16
```

### Tests

#### math.isclose

```python
math.isclose(a, b, *, rel_tol=1e-09, abs_tol=0.0)
```

Returns `True` if `a` and `b` are close, which means that their difference is at most `rel_tol` times the larger magnitude, or at most `abs_tol`. Set `abs_tol` when comparing with zero.

```python
import math
print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))    # False True
```

#### math.isfinite

```python
math.isfinite(x, /)
```

Returns `True` if `x` is neither an infinity nor `nan`.

#### math.isinf

```python
math.isinf(x, /)
```

Returns `True` if `x` is an infinity.

#### math.isnan

```python
math.isnan(x, /)
```

Returns `True` if `x` is `nan`.

```python
import math
print(math.isnan(float("nan")), math.isinf(-math.inf), math.isfinite(1e308))   # True True True
```

### Powers and logarithms

#### math.sqrt

```python
math.sqrt(x, /)
```

Returns the square root of `x`.

```python
import math
print(math.sqrt(2))    # 1.4142135623730951
```

Errors: `ValueError: expected a nonnegative input, got -1.0`.

#### math.isqrt

```python
math.isqrt(n, /)
```

Returns the integer square root of a non-negative integer, which is the largest `a` with `a * a <= n`. The result is exact and is an `int`.

```python
import math
print(math.isqrt(10 ** 20 + 1))    # 10000000000
```

#### math.cbrt

```python
math.cbrt(x, /)
```

Returns the cube root of `x`, which may be negative.

```python
import math
print(math.cbrt(-27))    # -3.0
```

#### math.exp

```python
math.exp(x, /)
```

Returns e raised to the power `x`.

#### math.exp2

```python
math.exp2(x, /)
```

Returns 2 raised to the power `x`.

#### math.expm1

```python
math.expm1(x, /)
```

Returns `e**x - 1`, accurately for small `x`.

#### math.log

```python
math.log(x[, base])
```

Returns the natural logarithm of `x`, or its logarithm to `base`.

```python
import math
print(math.log(math.e), math.log(8, 2), math.log(100, 10))    # 1.0 3.0 2.0
```

Errors: `ValueError: expected a positive input`.

#### math.log2

```python
math.log2(x, /)
```

Returns the base-2 logarithm of `x`, more accurately than `log(x, 2)`.

#### math.log10

```python
math.log10(x, /)
```

Returns the base-10 logarithm of `x`.

#### math.log1p

```python
math.log1p(x, /)
```

Returns the natural logarithm of `1 + x`, accurately for small `x`.

#### math.pow

```python
math.pow(x, y, /)
```

Returns `x` raised to the power `y`, always as a float. Unlike `**`, it never returns a complex result, so a negative `x` with a fractional `y` raises `ValueError`.

```python
import math
print(math.pow(2, 10))    # 1024.0
```

### Sums and products

#### math.fsum

```python
math.fsum(seq, /)
```

Returns the exact floating-point sum of the values, without the rounding errors of repeated addition.

```python
import math
print(sum([0.1] * 10) == 1.0, math.fsum([0.1] * 10))    # True 1.0
```

#### math.prod

```python
math.prod(iterable, /, *, start=1)
```

Returns the product of the values, multiplied by `start`.

```python
import math
print(math.prod([2, 3, 4]))    # 24
```

#### math.sumprod

```python
math.sumprod(p, q, /)
```

Returns the sum of the products of the pairs of values from two iterables of equal length.

```python
import math
print(math.sumprod([1, 2, 3], [4, 5, 6]))    # 32
```

#### math.fma

```python
math.fma(x, y, z, /)
```

Returns `x * y + z`, with a single rounding.

#### math.dist

```python
math.dist(p, q, /)
```

Returns the Euclidean distance between two points, given as sequences of coordinates.

```python
import math
print(math.dist((0, 0), (3, 4)))    # 5.0
```

#### math.hypot

```python
math.hypot(*coordinates)
```

Returns the length of the vector with the given coordinates: `sqrt(sum(x*x))`.

```python
import math
print(math.hypot(3, 4), math.hypot(1, 2, 2))    # 5.0 3.0
```

### Integers

#### math.factorial

```python
math.factorial(n, /)
```

Returns the factorial of a non-negative integer, as an `int`.

```python
import math
print(math.factorial(10))    # 3628800
```

Errors: `ValueError: factorial() not defined for negative values`.

#### math.comb

```python
math.comb(n, k, /)
```

Returns the number of ways to choose `k` items from `n`, without regard to order.

```python
import math
print(math.comb(49, 6))    # 13983816
```

#### math.perm

```python
math.perm(n, k=None, /)
```

Returns the number of ways to choose `k` items from `n`, in order. Without `k`, it returns `n!`.

```python
import math
print(math.perm(5, 2))    # 20
```

#### math.gcd

```python
math.gcd(*integers)
```

Returns the greatest common divisor of the integers.

```python
import math
print(math.gcd(640, 360))    # 40
```

#### math.lcm

```python
math.lcm(*integers)
```

Returns the least common multiple of the integers.

```python
import math
print(math.lcm(4, 6))    # 12
```

### Angles and trigonometry

#### math.degrees

```python
math.degrees(x, /)
```

Converts an angle from radians to degrees.

#### math.radians

```python
math.radians(x, /)
```

Converts an angle from degrees to radians.

```python
import math
print(math.degrees(math.pi), math.radians(180))    # 180.0 3.141592653589793
```

#### math.sin

```python
math.sin(x, /)
```

Returns the sine of `x` radians.

#### math.cos

```python
math.cos(x, /)
```

Returns the cosine of `x` radians.

```python
import math
for deg in (0, 90, 180):
    r = math.radians(deg)
    print(deg, round(math.sin(r), 6), round(math.cos(r), 6))
```

#### math.tan

```python
math.tan(x, /)
```

Returns the tangent of `x` radians.

#### math.asin

```python
math.asin(x, /)
```

Returns the arc sine of `x`, in radians, from -π/2 to π/2.

#### math.acos

```python
math.acos(x, /)
```

Returns the arc cosine of `x`, in radians, from 0 to π.

#### math.atan

```python
math.atan(x, /)
```

Returns the arc tangent of `x`, in radians, from -π/2 to π/2.

#### math.atan2

```python
math.atan2(y, x, /)
```

Returns the angle of the point `(x, y)` from the positive x axis, in radians, from -π to π. Unlike `atan(y / x)`, it takes the quadrant into account.

```python
import math
print(math.degrees(math.atan2(1, -1)))    # 135.0
```

#### math.sinh

```python
math.sinh(x, /)
```

Returns the hyperbolic sine of `x`.

#### math.cosh

```python
math.cosh(x, /)
```

Returns the hyperbolic cosine of `x`.

#### math.tanh

```python
math.tanh(x, /)
```

Returns the hyperbolic tangent of `x`.

#### math.asinh

```python
math.asinh(x, /)
```

Returns the inverse hyperbolic sine of `x`.

#### math.acosh

```python
math.acosh(x, /)
```

Returns the inverse hyperbolic cosine of `x`, for `x >= 1`.

#### math.atanh

```python
math.atanh(x, /)
```

Returns the inverse hyperbolic tangent of `x`, for `-1 < x < 1`.

### Special functions

#### math.erf

```python
math.erf(x, /)
```

Returns the error function of `x`.

#### math.erfc

```python
math.erfc(x, /)
```

Returns the complementary error function, `1 - erf(x)`.

#### math.gamma

```python
math.gamma(x, /)
```

Returns the gamma function of `x`. For a positive integer `n`, `gamma(n)` is `(n - 1)!`.

```python
import math
print(math.gamma(5), math.gamma(0.5) ** 2)    # 24.0 3.1415926535897927
```

#### math.lgamma

```python
math.lgamma(x, /)
```

Returns the natural logarithm of the absolute value of the gamma function of `x`.

## See also

- [Numbers](03-numbers.md)
- [Other mathematics modules](17-maths-modules.md)
- [The module catalogue](10-module-catalogue.md#numbers-and-mathematics)

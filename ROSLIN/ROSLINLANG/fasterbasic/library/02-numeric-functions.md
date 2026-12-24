# Numeric functions

This chapter describes the built-in functions that compute with numbers: signs and rounding, powers and roots, logarithms, trigonometry, random numbers, limits and time. Each takes its arguments in brackets. Unless an entry says otherwise, an argument may be an integer or a double, and angles are in radians.

## Signs and rounding

### ABS

```
ABS(x)
```

`ABS` returns the absolute value of `x`. The result has the type of the argument, which is an integer for an integer and a double for a double.

```fasterbasic
PRINT ABS(-7), ABS(2.5)         ' 7 and 2.5
```

See also: [SGN](#sgn).

### SGN

```
SGN(x)
```

`SGN` returns the sign of `x` as an integer: -1 if `x` is negative, 0 if it is zero and 1 if it is positive.

```fasterbasic
PRINT SGN(-12), SGN(0), SGN(3.5)     ' -1 0 1
```

See also: [ABS](#abs).

### INT

```
INT(x)
```

`INT` returns the largest whole number that is not greater than `x`, as an integer. `INT(2.7)` is 2 and `INT(-2.7)` is -3.

```fasterbasic
PRINT INT(2.7), INT(-2.7)           ' 2 -3
```

See also: [FIX](#fix), [FLOOR](#floor).

### FIX

```
FIX(x)
```

`FIX` removes the fraction of `x`, rounding towards zero, and returns an integer. `FIX(-2.7)` is -2.

```fasterbasic
PRINT FIX(2.7), FIX(-2.7)           ' 2 -2
```

See also: [INT](#int), [CINT](#cint).

### CINT

```
CINT(x)
```

`CINT` converts `x` to an integer by truncation towards zero, as `FIX` does. `CLNG` is the same function.

```fasterbasic
n% = CINT(9.99)
PRINT n%                            ' 9
```

See also: [FIX](#fix), [ROUND](#round), [CDBL](#cdbl).

### CLNG

```
CLNG(x)
```

`CLNG` is the same as [CINT](#cint).

```fasterbasic
PRINT CLNG(-3.8)                    ' -3
```

See also: [CINT](#cint).

### CDBL

```
CDBL(x)
```

`CDBL` converts `x` to a double. `CSNG` is the same function, because `SINGLE` values are held as doubles.

```fasterbasic
x# = CDBL(7)
PRINT x# / 2                        ' 3.5
```

See also: [CINT](#cint), [CSNG](#csng).

### CSNG

```
CSNG(x)
```

`CSNG` is the same as [CDBL](#cdbl).

```fasterbasic
PRINT CSNG(1) / 4                   ' 0.25
```

See also: [CDBL](#cdbl).

### ROUND

```
ROUND(x)
```

`ROUND` rounds `x` to the nearest whole number and returns a double. A value exactly half way is rounded away from zero, so `ROUND(2.5)` is 3 and `ROUND(-2.5)` is -3.

```fasterbasic
PRINT ROUND(2.5), ROUND(2.4), ROUND(-2.5)   ' 3 2 -3
```

See also: [INT](#int), [FIX](#fix), [FLOOR](#floor).

### FLOOR

```
FLOOR(x)
```

`FLOOR` returns the largest whole number that is not greater than `x`, as a double. `FLOOR(-2.5)` is -3.

```fasterbasic
PRINT FLOOR(2.5), FLOOR(-2.5)       ' 2 -3
```

See also: [CEIL](#ceil), [INT](#int).

### CEIL

```
CEIL(x)
```

`CEIL` returns the smallest whole number that is not less than `x`, as a double. `CEIL(2.1)` is 3.

```fasterbasic
PRINT CEIL(2.1), CEIL(-2.1)         ' 3 -2
```

See also: [FLOOR](#floor), [ROUND](#round).

## Powers, roots and logarithms

### SQR

```
SQR(x)
SQRT(x)
```

`SQR` returns the square root of `x`, as a double. `SQRT` is another name. The square root of a negative number is a NaN.

```fasterbasic
PRINT SQR(2)                        ' 1.41421
```

See also: [CBRT](#cbrt), [POW](#pow), [HYPOT](#hypot).

### CBRT

```
CBRT(x)
```

`CBRT` returns the cube root of `x`. `CBRT(-8)` is -2.

```fasterbasic
PRINT CBRT(27), CBRT(-8)            ' 3 -2
```

See also: [SQR](#sqr), [POW](#pow).

### POW

```
POW(x, y)
```

`POW` returns `x` raised to the power `y`, which is the same as `x ^ y`.

```fasterbasic
PRINT POW(2, 10)                    ' 1024
```

See also: [EXP](#exp), [SQR](#sqr), [operators](../language/03-expressions.md).

### HYPOT

```
HYPOT(x, y)
```

`HYPOT` returns the length of the hypotenuse, `SQR(x * x + y * y)`. It computes the result without overflow for large values.

```fasterbasic
PRINT HYPOT(3, 4)                   ' 5
```

See also: [SQR](#sqr), [ABSZ](06-complex-numbers.md#absz).

### EXP

```
EXP(x)
```

`EXP` returns e, the base of natural logarithms, raised to the power `x`.

```fasterbasic
PRINT EXP(1)                        ' 2.71828
```

See also: [LOG](#log), [POW](#pow).

### LOG

```
LOG(x)
```

`LOG` returns the natural logarithm of `x`. `LOG(EXP(1))` is 1. The logarithm of 0 is minus infinity, and that of a negative number is a NaN.

```fasterbasic
PRINT LOG(EXP(2))                   ' 2
```

See also: [LOG10](#log10), [EXP](#exp).

### LOG10

```
LOG10(x)
```

`LOG10` returns the logarithm of `x` to base 10. `LOG10(1000)` is 3.

```fasterbasic
PRINT LOG10(1000), LOG10(0.01)      ' 3 -2
```

See also: [LOG](#log).

## Trigonometry

### SIN

```
SIN(x)
```

`SIN` returns the sine of the angle `x`, which is in radians.

```fasterbasic
pi = 4 * ATN(1)
PRINT SIN(pi / 6)               ' 0.5
```

See also: [COS](#cos), [TAN](#tan), [ASIN](#asin).

### COS

```
COS(x)
```

`COS` returns the cosine of the angle `x`, which is in radians.

```fasterbasic
pi = 4 * ATN(1)
PRINT COS(pi)                       ' -1
```

See also: [SIN](#sin), [ACOS](#acos).

### TAN

```
TAN(x)
```

`TAN` returns the tangent of the angle `x`, which is in radians.

```fasterbasic
pi = 4 * ATN(1)
PRINT TAN(pi / 4)                   ' 1
```

See also: [ATN](#atn), [SIN](#sin).

### ATN

```
ATN(x)
ATAN(x)
```

`ATN` returns the angle whose tangent is `x`, from -pi/2 to pi/2. `ATAN` is another name.

```fasterbasic
pi = 4 * ATN(1)
PRINT pi                            ' 3.14159
```

See also: [ATAN2](#atan2), [TAN](#tan).

### ATAN2

```
ATAN2(y, x)
```

`ATAN2` returns the angle of the point (`x`, `y`) from the positive x axis, from -pi to pi. The arguments are in the order `y`, then `x`.

```fasterbasic
pi = 4 * ATN(1)
PRINT ATAN2(1, 0) * 180 / pi         ' 90: the point (0, 1)
```

See also: [ATN](#atn), [ARG](06-complex-numbers.md#arg).

### ASIN

```
ASIN(x)
```

`ASIN` returns the angle whose sine is `x`, for `x` from -1 to 1.

```fasterbasic
pi = 4 * ATN(1)
PRINT ASIN(1) * 2 / pi              ' 1
```

See also: [ACOS](#acos), [SIN](#sin).

### ACOS

```
ACOS(x)
```

`ACOS` returns the angle whose cosine is `x`, for `x` from -1 to 1.

```fasterbasic
PRINT ACOS(1)                       ' 0
```

See also: [ASIN](#asin), [COS](#cos).

### SINH

```
SINH(x)
SINH(a())
```

`SINH` returns the hyperbolic sine of `x`. Given a whole array, as in `b() = SINH(a())`, it works on each element; see [whole-array expressions](../language/06-arrays.md#whole-array-expressions).

```fasterbasic
PRINT SINH(1)                       ' 1.1752
DIM a(3) AS DOUBLE, b(3) AS DOUBLE
a(1) = 0 : a(2) = 1 : a(3) = -1
b() = SINH(a())
PRINT b(2)                          ' 1.1752
```

See also: [COSH](#cosh), [TANH](#tanh), [EXP](#exp).

### COSH

```
COSH(x)
COSH(a())
```

`COSH` returns the hyperbolic cosine of `x`, or of each element of an array. See [SINH](#sinh).

```fasterbasic
DIM a(2) AS DOUBLE, b(2) AS DOUBLE
a(1) = 0 : a(2) = 1
b() = COSH(a())
PRINT b(1)                          ' 1
```

See also: [SINH](#sinh), [TANH](#tanh).

### TANH

```
TANH(x)
TANH(a())
```

`TANH` returns the hyperbolic tangent of `x`, or of each element of an array. See [SINH](#sinh).

```fasterbasic
DIM a(2) AS DOUBLE, b(2) AS DOUBLE
a(1) = 0 : a(2) = 1
b() = TANH(a())
PRINT b(2)                          ' 0.761594
```

See also: [SINH](#sinh), [COSH](#cosh).

## Limits

### MIN

```
MIN(a, b)
MIN(array())
```

With two numbers, `MIN` returns the smaller of them. With a whole array, it returns the array's smallest element; see [MIN of an array](05-array-functions.md#min).

```fasterbasic
PRINT MIN(3, 8), MIN(-1.5, 2)       ' 3 -1.5
```

See also: [MAX](#max), [CLAMP](#clamp).

### MAX

```
MAX(a, b)
MAX(array())
```

With two numbers, `MAX` returns the larger of them. With a whole array, it returns the array's largest element; see [MAX of an array](05-array-functions.md#max).

```fasterbasic
PRINT MAX(3, 8)                     ' 8
```

See also: [MIN](#min), [CLAMP](#clamp).

### CLAMP

```
CLAMP(x, low, high)
```

`CLAMP` limits `x` to the range from `low` to `high`, and returns a double. The result is `low` if `x` is below it, `high` if `x` is above it, and `x` otherwise.

```fasterbasic
PRINT CLAMP(150, 0, 100)        ' 100
```

See also: [MIN](#min), [MAX](#max), [LERP](#lerp).

### LERP

```
LERP(a, b, t)
```

`LERP` interpolates linearly between `a` and `b`, and returns `a + (b - a) * t` as a double. A `t` of 0 gives `a`, and a `t` of 1 gives `b`.

```fasterbasic
PRINT LERP(10, 20, 0.25)        ' 12.5
```

See also: [CLAMP](#clamp).

## Random numbers

### RND

```
RND(x)
RND()
```

`RND` returns a pseudo-random double from 0 to 1. The argument is accepted and has no effect. The generator is seeded from the clock the first time it is used, so each run produces a different sequence.

```fasterbasic
die = INT(RND(1) * 6) + 1
```

See also: [TIMER](#timer), [INT](#int).

## Time

### TIMER

```
TIMER()
```

`TIMER` returns the number of seconds since the program started, as a double with millisecond precision. Write it with brackets, because without them `TIMER` is read as a variable.

```fasterbasic
t0 = TIMER()
FOR i = 1 TO 1000000 : x = x + i : NEXT
PRINT "took "; TIMER() - t0; " seconds"
```

For the time since the machine started, in centiseconds, call the SWI `OS_ReadMonotonicTime`; see [SWIs and memory](../riscos/01-sys.md).

See also: [RND](#rnd), [WAIT](01-console-io.md#wait).

## See also

- [Expressions and operators](../language/03-expressions.md)
- [Conversion and bit functions](04-conversion-and-bits.md)
- [Array and matrix functions](05-array-functions.md)
- [Complex numbers](06-complex-numbers.md)

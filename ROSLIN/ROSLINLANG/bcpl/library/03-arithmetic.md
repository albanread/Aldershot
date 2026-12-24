# Arithmetic

These routines work on integers and floats: minimum, maximum and absolute value, conversion between integers and floats, the floating-point functions, random numbers, and the routines for packs and vectors of numbers.

The float routines must be called by their capital names, because the compiler recognises their float arguments and results only by those names. Their arguments must be floats or integers, and an integer argument is converted. See [floating-point numbers](../language/02-values-and-types.md#floating-point-numbers).

## Integers

### MIN

```bcpl
MIN(a, b)
```

`MIN` returns the smaller of two signed integers.

```bcpl
WRITEF("%d*N", MIN(3, -7))        // -7
```

### MAX

```bcpl
MAX(a, b)
```

`MAX` returns the larger of two signed integers.

### ABS

```bcpl
ABS(x)
```

`ABS` returns the absolute value of a signed integer. The most negative integer, -9223372036854775808, has no positive counterpart, and `ABS` returns it unchanged.

See also: [FABS](#fabs).

## Conversion

### FLOAT

```bcpl
FLOAT(n)
```

`FLOAT` converts the integer `n` to the float with the same value. `FLOAT` is a keyword, so it cannot be used as a name.

```bcpl
FLET ratio = FLOAT(3) /. FLOAT(4)       // 0.75
```

### FIX

```bcpl
FIX(f)
```

`FIX` converts the float `f` to an integer by dropping its fraction, rounding towards zero, so `FIX(2.7)` is 2 and `FIX(-2.7)` is -2. A value outside the range of integers gives the nearest integer at that end of the range, and a NaN gives 0. `FIX` is a keyword.

## Floating-point functions

Each of these takes one float and returns a float. Angles are in radians.

### FSQRT

```bcpl
FSQRT(x)
```

`FSQRT` returns the square root of `x`. A negative `x` gives a NaN. `FSQRT` is a keyword.

### FSIN

```bcpl
FSIN(x)
```

`FSIN` returns the sine of `x`.

### FCOS

```bcpl
FCOS(x)
```

`FCOS` returns the cosine of `x`.

### FTAN

```bcpl
FTAN(x)
```

`FTAN` returns the tangent of `x`.

### FABS

```bcpl
FABS(x)
```

`FABS` returns the absolute value of `x`.

### FLOG

```bcpl
FLOG(x)
```

`FLOG` returns the natural logarithm of `x`. `FLOG(0.0)` is minus infinity, and a negative `x` gives a NaN.

### FEXP

```bcpl
FEXP(x)
```

`FEXP` returns e raised to the power `x`.

```bcpl
LET START() BE $(
    FLET angle = 3.14159265358979 /. 6.0
    WRITEF("sin %f cos %f*N", FSIN(angle), FCOS(angle))
    WRITEF("e is %f*N", FEXP(1.0))
$)
```

## Random numbers

The three random routines share one generator, an xorshift generator with a fixed starting state. Each run of a program therefore sees the same sequence. There is no way to seed it. To vary the sequence, discard a number of values that depends on, for example, the time.

### RAND

```bcpl
RAND(max)
```

`RAND` returns a random integer from 0 to `max`, both included. For `max` of 0 or less it returns 0.

```bcpl
LET die = RAND(5) + 1             // 1 to 6
```

### RND

```bcpl
RND(max)
```

`RND` returns a random float from 0.0 up to, but not including, `max`, where `max` is an integer. For `max` of 0 or less it returns 0.0.

### FRND

```bcpl
FRND()
```

`FRND` returns a random float from 0.0 up to, but not including, 1.0.

```bcpl
LET START() BE $(
    // shuffle the generator by the clock
    FOR i = 1 TO riscos_time() REM 1000 DO RAND(1)
    WRITEF("%d %f*N", RAND(99), FRND())
$)
```

## Packs and vectors of numbers

### PAIRWISE_ADD

```bcpl
PAIRWISE_ADD(p)
```

`PAIRWISE_ADD` returns the sum of the two lanes of the `PAIR` `p`, as a full word, so it cannot overflow.

```bcpl
WRITEF("%d*N", PAIRWISE_ADD(PAIR(30, 12)))    // 42
```

### PAIRWISE_MIN

```bcpl
PAIRWISE_MIN(p)
```

`PAIRWISE_MIN` returns the smaller of the two lanes of the `PAIR` `p`.

### PAIRWISE_MAX

```bcpl
PAIRWISE_MAX(p)
```

`PAIRWISE_MAX` returns the larger of the two lanes of the `PAIR` `p`.

### SUM

```bcpl
SUM(v1, v2)
```

`SUM` creates a new vector on the heap, in which each element is the sum of the corresponding elements of the vectors `v1` and `v2`. Its length is the smaller of the two lengths. If either argument is 0, it returns 0. Free the result with `FREEVEC` when the program has finished with it.

```bcpl
LET a = VEC [1, 2, 3]
LET b = VEC [10, 20, 30]
LET c = SUM(a, b)
FOR i = 0 TO LEN(c) - 1 DO WRITEF("%d ", c!i)    // 11 22 33
FREEVEC(c)
```

## See also

- [Expressions and operators](../language/04-expressions.md)
- [Packs](../language/10-packs.md)
- [Output](01-output.md#fwrite)

# The math library

The `math` library provides mathematical functions and two constants. Its functions are fields of the global table `math`. All of them work on double-precision floating-point numbers. Angles are in radians.

| Function | Purpose |
|---|---|
| [math.abs](#mathabs) | Absolute value |
| [math.ceil](#mathceil), [math.floor](#mathfloor) | Round up or down |
| [math.fmod](#mathfmod), [math.modf](#mathmodf) | Remainder; whole and fractional parts |
| [math.max](#mathmax), [math.min](#mathmin) | Largest and smallest |
| [math.sqrt](#mathsqrt), [math.pow](#mathpow), [math.exp](#mathexp) | Roots and powers |
| [math.log](#mathlog), [math.log10](#mathlog10) | Logarithms |
| [math.frexp](#mathfrexp), [math.ldexp](#mathldexp) | Mantissa and exponent |
| [math.sin](#mathsin), [math.cos](#mathcos), [math.tan](#mathtan) | Trigonometry |
| [math.asin](#mathasin), [math.acos](#mathacos), [math.atan](#mathatan), [math.atan2](#mathatan2) | Inverse trigonometry |
| [math.sinh](#mathsinh), [math.cosh](#mathcosh), [math.tanh](#mathtanh) | Hyperbolic functions |
| [math.deg](#mathdeg), [math.rad](#mathrad) | Convert angles |
| [math.random](#mathrandom), [math.randomseed](#mathrandomseed) | Pseudo-random numbers |
| [math.pi](#mathpi), [math.huge](#mathhuge) | Constants |

Each function checks that its arguments are numbers. A string that contains a number is accepted. Anything else raises an error such as `bad argument #1 to 'sqrt' (number expected, got nil)`.

## Rounding and parts

### math.abs

```lua
math.abs(x)
```

Returns the absolute value of `x`.

```lua
print(math.abs(-5), math.abs(2.5))   --> 5  2.5
```

### math.ceil

```lua
math.ceil(x)
```

Returns the smallest whole number that is not less than `x`.

```lua
print(math.ceil(1.2), math.ceil(-1.2))   --> 2  -1
```

### math.floor

```lua
math.floor(x)
```

Returns the largest whole number that is not greater than `x`. `math.floor(x + 0.5)` rounds to the nearest whole number, with halves rounded upwards. `math.floor(a / b)` is floor division.

```lua
print(math.floor(1.8), math.floor(-1.2), math.floor(7 / 2))   --> 1  -2  3
```

### math.fmod

```lua
math.fmod(x, y)
```

Returns the remainder of `x / y` with the quotient rounded towards zero. The result has the sign of `x`, unlike the `%` operator, whose result has the sign of `y`.

```lua
print(math.fmod(7, 3), math.fmod(-7, 3), -7 % 3)   --> 1  -1  2
```

### math.modf

```lua
math.modf(x)
```

Returns two values: the whole part of `x`, rounded towards zero, and the fractional part.

```lua
print(math.modf(3.7))    --> 3  0.7
print(math.modf(-3.7))   --> -3  -0.7
```

### math.max

```lua
math.max(x, ...)
```

Returns the largest of its arguments. At least one argument is required.

```lua
print(math.max(3, 9, 4))   --> 9
```

### math.min

```lua
math.min(x, ...)
```

Returns the smallest of its arguments. At least one argument is required.

```lua
print(math.min(3, 9, 4))   --> 3
```

## Powers and logarithms

### math.sqrt

```lua
math.sqrt(x)
```

Returns the square root of `x`. For a negative `x` the result is `nan`.

```lua
print(math.sqrt(2), math.sqrt(-1))   --> 1.4142135623731  nan
```

### math.pow

```lua
math.pow(x, y)
```

Returns `x` raised to the power `y`, the same as `x ^ y`.

### math.exp

```lua
math.exp(x)
```

Returns e raised to the power `x`.

```lua
print(math.exp(1))   --> 2.718281828459
```

### math.log

```lua
math.log(x [, base])
```

Returns the logarithm of `x`. Without `base` it is the natural logarithm. `math.log(0)` is `-inf`, and for a negative `x` the result is `nan`.

```lua
print(math.log(1), math.log(8, 2), math.log(100, 10))   --> 0  3  2
```

### math.log10

```lua
math.log10(x)
```

Returns the logarithm of `x` to base 10.

### math.frexp

```lua
math.frexp(x)
```

Returns `m` and `e` such that `x` is `m * 2 ^ e`, with the absolute value of `m` from 0.5 up to but not including 1, or 0 when `x` is 0.

```lua
print(math.frexp(8))   --> 0.5  4
```

### math.ldexp

```lua
math.ldexp(m, e)
```

Returns `m * 2 ^ e`. `e` must be a whole number.

```lua
print(math.ldexp(0.5, 4))   --> 8
```

## Trigonometry

### math.sin

```lua
math.sin(x)
```

Returns the sine of `x`.

### math.cos

```lua
math.cos(x)
```

Returns the cosine of `x`.

### math.tan

```lua
math.tan(x)
```

Returns the tangent of `x`.

### math.asin

```lua
math.asin(x)
```

Returns the arc sine of `x`, from -pi/2 to pi/2.

### math.acos

```lua
math.acos(x)
```

Returns the arc cosine of `x`, from 0 to pi.

### math.atan

```lua
math.atan(x)
```

Returns the arc tangent of `x`, from -pi/2 to pi/2.

### math.atan2

```lua
math.atan2(y, x)
```

Returns the arc tangent of `y / x`, using the signs of both to find the quadrant, from -pi to pi. It works when `x` is 0.

```lua
print(math.atan2(1, 1), math.atan2(1, -1))   --> 0.78539816339745  2.3561944901923
```

### math.sinh

```lua
math.sinh(x)
```

Returns the hyperbolic sine of `x`.

### math.cosh

```lua
math.cosh(x)
```

Returns the hyperbolic cosine of `x`.

### math.tanh

```lua
math.tanh(x)
```

Returns the hyperbolic tangent of `x`.

### math.deg

```lua
math.deg(x)
```

Converts the angle `x` from radians to degrees.

### math.rad

```lua
math.rad(x)
```

Converts the angle `x` from degrees to radians.

```lua
local function point_on_circle(cx, cy, r, degrees)
  local a = math.rad(degrees)
  return cx + r * math.cos(a), cy + r * math.sin(a)
end
print(point_on_circle(0, 0, 10, 90))   --> 6.1232339957368e-16  10
```

## Random numbers

LuaJIT's generator is a Tausworthe generator with a period of 2^223. It produces the same sequence for the same seed on every machine. It is not suitable for cryptography.

### math.random

```lua
math.random()
math.random(m)
math.random(m, n)
```

| Call | Returns |
|---|---|
| `math.random()` | A number from 0 up to but not including 1, with 52 random bits. |
| `math.random(m)` | A whole number from 1 to `m`. |
| `math.random(m, n)` | A whole number from `m` to `n`. |

```lua
local dice = math.random(6)
local coin = math.random() < 0.5 and "heads" or "tails"
```

The generator starts with a fixed seed, so a program that does not call `math.randomseed` gets the same numbers every time it runs. That is useful for tests and repeatable runs.

### math.randomseed

```lua
math.randomseed([x])
```

Seeds the generator with the number `x`. All the bits of `x` are used. With no argument, it seeds from the system's source of entropy, so the numbers differ on every run.

```lua
math.randomseed()             -- different numbers each run
math.randomseed(os.time())    -- also different, by the second
math.randomseed(42)           -- the same numbers each run
```

Errors: `PRNG seeding failed` when no entropy can be read.

## Constants

### math.pi

The value of pi, 3.14159265358979323846, to the precision of a double.

### math.huge

Positive infinity. `-math.huge` is negative infinity. It is larger than every other number, so it is a convenient starting value when looking for a minimum.

```lua
print(math.huge, -math.huge, math.huge > 1e308)   --> inf  -inf  true
```

See also: [arithmetic operators](../language/05-operators.md#arithmetic-operators), [the bit library](11-bit.md), [numbers](../language/02-types-and-values.md#number).

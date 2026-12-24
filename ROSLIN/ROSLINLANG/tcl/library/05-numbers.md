# Numbers and mathematics

Tcl computes with integers of any size and with IEEE 754 double-precision floating-point numbers. Arithmetic is performed by [expr](../language/04-expressions.md#expr). This chapter describes the math functions that `expr` provides, the operator commands in `::tcl::mathop`, and the commands that split floating-point numbers.

[incr](../language/03-variables.md#incr) adds to an integer variable. [format](01-strings.md#format) and [scan](01-strings.md#scan) convert numbers to and from text.

## Math functions

A math function is called inside an expression, for example `expr {sqrt(2)}`. Each is also a command in `::tcl::mathfunc`, so `::tcl::mathfunc::sqrt 2` works too. Functions that take an angle use radians.

Errors common to many functions: `domain error: argument not in valid range` for an argument outside the function's domain. `floating-point value too large to represent` on overflow. `expected floating-point number but got "x"` for an argument that is not a number. `integer value too large to represent` when an integer result does not fit where one is needed.

### Conversion functions

#### abs

`abs(x)` returns the absolute value of `x`, as an integer if `x` is one and otherwise as a double.

```tcl
expr {abs(-7)}          ;# 7
expr {abs(-2.5)}        ;# 2.5
```

See also: [bool](#bool), [ceil](#ceil).

#### bool

`bool(x)` returns 1 or 0 for any number or boolean string. Non-zero numbers are true.

See also: [abs](#abs), [ceil](#ceil).

#### ceil

`ceil(x)` returns the smallest integral value not less than `x`, as a double. `ceil(2.1)` is `3.0`.

See also: [bool](#bool), [double](#double).

#### double

`double(x)` returns `x` as a double.

See also: [ceil](#ceil), [entier](#entier).

#### entier

`entier(x)` returns the integer part of `x`, of any size.

```tcl
expr {entier(1e20)}     ;# 100000000000000000000
```

See also: [double](#double), [floor](#floor).

#### floor

`floor(x)` returns the largest integral value not greater than `x`, as a double.

```tcl
expr {floor(-2.5)}      ;# -3.0
```

See also: [entier](#entier), [int](#int).

#### int

`int(x)` returns the integer part of `x`, truncated to the machine word, which is 64 bits on ROSLIN. Use `entier` for larger values.

```tcl
expr {int(-3.7)}        ;# -3
```

See also: [floor](#floor), [isqrt](#isqrt).

#### isqrt

`isqrt(x)` returns the integer square root of the non-negative `x`, exactly, for an integer of any size.

```tcl
expr {isqrt(17)}        ;# 4
```

See also: [int](#int), [round](#round).

#### round

`round(x)` returns `x` rounded to the nearest integer, with halves rounded away from zero.

```tcl
expr {round(2.5)}       ;# 3
expr {round(-2.5)}      ;# -3
```

See also: [isqrt](#isqrt), [trunc](#trunc).

#### trunc

`trunc(x)` returns `x` with its fractional part removed, rounding towards zero, as a double.

```tcl
expr {trunc(-3.7)}      ;# -3.0
```

See also: [round](#round), [wide](#wide).

#### wide

`wide(x)` returns the integer part of `x`, truncated to 64 bits.

See also: [trunc](#trunc), [round](#round).

### Powers and logarithms

#### cbrt

`cbrt(x)` returns the cube root of `x`.

See also: [exp](#exp), [exp2](#exp2).

#### exp

`exp(x)` returns e raised to the power `x`.

See also: [cbrt](#cbrt), [exp2](#exp2).

#### exp2

`exp2(x)` returns 2 raised to the power `x`.

See also: [exp](#exp), [expm1](#expm1).

#### expm1

`expm1(x)` returns `exp(x) - 1`, accurately when `x` is near zero.

See also: [exp2](#exp2), [hypot](#hypot).

#### hypot

`hypot(x, y)` returns the length of the hypotenuse of a right-angled triangle with sides `x` and `y`, without overflow for large values.

```tcl
expr {hypot(3, 4)}      ;# 5.0
```

See also: [expm1](#expm1), [ldexp](#ldexp).

#### ldexp

`ldexp(x, n)` returns `x` multiplied by 2 to the power of the integer `n`.

See also: [hypot](#hypot), [log](#log).

#### log

`log(x)` returns the natural logarithm of the positive `x`.

See also: [ldexp](#ldexp), [log10](#log10).

#### log10

`log10(x)` returns the base-10 logarithm of `x`.

```tcl
expr {log10(1000)}      ;# 3.0
```

See also: [log](#log), [log1p](#log1p).

#### log1p

`log1p(x)` returns `log(1 + x)`, accurately when `x` is near zero. `x` must be greater than -1.

See also: [log10](#log10), [log2](#log2).

#### log2

`log2(x)` returns the base-2 logarithm of `x`.

See also: [log1p](#log1p), [logb](#logb).

#### logb

`logb(x)` returns the exponent of `x` as a floating-point number, that is, the integer `e` such that `x` is between 2 to the `e` and 2 to the `e+1`.

See also: [log2](#log2), [pow](#pow).

#### pow

`pow(x, y)` returns `x` raised to the power `y`, as a double. If `x` is negative, `y` must be an integer. The operator `**` is exact for integers.

```tcl
expr {pow(2, 10)}       ;# 1024.0
expr {2 ** 10}          ;# 1024
```

See also: [logb](#logb), [sqrt](#sqrt).

#### sqrt

`sqrt(x)` returns the square root of the non-negative `x`, as a double.

```tcl
expr {sqrt(16)}         ;# 4.0
```

See also: [pow](#pow), [logb](#logb).

### Trigonometric functions

#### sin

`sin(x)` returns the sine of `x`.

See also: [cos](#cos), [tan](#tan).

#### cos

`cos(x)` returns the cosine of `x`.

See also: [sin](#sin), [tan](#tan).

#### tan

`tan(x)` returns the tangent of `x`.

See also: [cos](#cos), [asin](#asin).

#### asin

`asin(x)` returns the arc sine of `x`, from -π/2 to π/2. `x` must be from -1 to 1.

See also: [tan](#tan), [acos](#acos).

#### acos

`acos(x)` returns the arc cosine of `x`, from 0 to π. `x` must be from -1 to 1.

See also: [asin](#asin), [atan](#atan).

#### atan

`atan(x)` returns the arc tangent of `x`, from -π/2 to π/2.

See also: [acos](#acos), [atan2](#atan2).

#### atan2

`atan2(y, x)` returns the arc tangent of `y/x`, from -π to π, using the signs of both to find the quadrant. `x` and `y` may not both be 0.

```tcl
expr {atan2(1, -1)}     ;# 2.356194490192345
```

See also: [atan](#atan), [sinh](#sinh).

#### sinh

`sinh(x)` returns the hyperbolic sine of `x`.

See also: [atan2](#atan2), [cosh](#cosh).

#### cosh

`cosh(x)` returns the hyperbolic cosine of `x`.

See also: [sinh](#sinh), [tanh](#tanh).

#### tanh

`tanh(x)` returns the hyperbolic tangent of `x`.

See also: [cosh](#cosh), [asinh](#asinh).

#### asinh

`asinh(x)` returns the inverse hyperbolic sine of `x`.

See also: [tanh](#tanh), [acosh](#acosh).

#### acosh

`acosh(x)` returns the inverse hyperbolic cosine of `x`, which must be at least 1.

See also: [asinh](#asinh), [atanh](#atanh).

#### atanh

`atanh(x)` returns the inverse hyperbolic tangent of `x`, which must be from -1 to 1.

See also: [acosh](#acosh), [asinh](#asinh).

### Arithmetic functions

#### copysign

`copysign(x, y)` returns a double with the magnitude of `x` and the sign of `y`.

See also: [dim](#dim), [fma](#fma).

#### dim

`dim(x, y)` returns `x - y` if that is positive, and otherwise 0, as a double.

See also: [copysign](#copysign), [fma](#fma).

#### fma

`fma(x, y, z)` returns `x * y + z`, rounded once.

See also: [dim](#dim), [fmod](#fmod).

#### fmod

`fmod(x, y)` returns the floating-point remainder of `x / y`, with the sign of `x`. `y` may not be 0.

```tcl
expr {fmod(7.5, 2)}     ;# 1.5
```

See also: [fma](#fma), [max](#max).

#### max

`max(x, ...)` returns the greatest of one or more numbers.

```tcl
expr {max(3, 7, 5)}     ;# 7
```

See also: [fmod](#fmod), [min](#min).

#### min

`min(x, ...)` returns the least of one or more numbers.

```tcl
expr {min(3, 7, 5)}     ;# 3
```

See also: [max](#max), [nextafter](#nextafter).

#### nextafter

`nextafter(x, y)` returns the next double after `x` in the direction of `y`, or `y` if they are equal.

See also: [min](#min), [remainder](#remainder).

#### remainder

`remainder(x, y)` returns the IEEE remainder of `x / y`, which is `x - n*y`, where `n` is `x / y` rounded to the nearest integer.

See also: [nextafter](#nextafter), [min](#min).

### Special functions

#### erf

`erf(x)` returns the error function of `x`.

See also: [erfc](#erfc), [gamma](#gamma).

#### erfc

`erfc(x)` returns `1 - erf(x)`, accurately for large `x`.

See also: [erf](#erf), [gamma](#gamma).

#### gamma

`gamma(x)` returns the absolute value of the gamma function of `x`. For a positive integer `n`, `gamma(n)` is the factorial of `n - 1`.

See also: [erfc](#erfc), [lgamma](#lgamma).

#### lgamma

`lgamma(x)` returns the natural logarithm of the absolute value of the gamma function of `x`.

See also: [gamma](#gamma), [erfc](#erfc).

### Classification functions

#### isfinite

`isfinite(x)` returns 1 if `x` is zero, subnormal or normal, and 0 if it is infinite or not a number.

See also: [isinf](#isinf), [isnan](#isnan).

#### isinf

`isinf(x)` returns 1 if `x` is infinite.

See also: [isfinite](#isfinite), [isnan](#isnan).

#### isnan

`isnan(x)` returns 1 if `x` is not a number.

See also: [isinf](#isinf), [isnormal](#isnormal).

#### isnormal

`isnormal(x)` returns 1 if `x` is a normal floating-point number, that is, not zero, subnormal, infinite or NaN.

See also: [isnan](#isnan), [issubnormal](#issubnormal).

#### issubnormal

`issubnormal(x)` returns 1 if `x` is subnormal, the result of gradual underflow.

See also: [isnormal](#isnormal), [isunordered](#isunordered).

#### isunordered

`isunordered(x, y)` returns 1 if either argument is not a number, so that the two cannot be ordered.

See also: [issubnormal](#issubnormal), [signbit](#signbit).

#### signbit

`signbit(x)` returns 1 if the sign bit of `x` is set, which is true for negative numbers and for `-0.0`.

See also: [isunordered](#isunordered), [issubnormal](#issubnormal).

### Random numbers

#### rand

`rand()` returns a pseudo-random double greater than 0 and less than 1. The generator is a simple linear congruential one, seeded from the clock. It is not suitable for secrets.

```tcl
expr {int(rand() * 6) + 1}     ;# a die roll, 1 to 6
```

See also: [srand](#srand).

#### srand

`srand(n)` seeds the generator with the integer `n` and returns the first number from that seed. The same seed always produces the same sequence. Each interpreter has its own seed.

See also: [rand](#rand).

## Operators as commands

### ::tcl::mathop

```tcl
::tcl::mathop::op ?arg ...?
```

Each operator of [expr](../language/04-expressions.md#operators) is also a command in the namespace `::tcl::mathop`. They are useful as command prefixes, for example with [lmap](../language/05-control-flow.md#lmap) or `{*}`. Import them with `namespace path ::tcl::mathop` to write them without the namespace.

| Command | Arguments | Result |
|---|---|---|
| `+` `*` | Any number | The sum or product; 0 or 1 with no arguments |
| `-` | One or more | Negation of one, or the first minus the rest |
| `/` | One or more | The reciprocal of one, or the first divided by the rest in turn |
| `%` | Two | The remainder |
| `**` | Any number | Powers, grouped from the right; 1 with no arguments |
| `&` `\|` `^` | Any number | Bitwise and, or, exclusive or |
| `~` `!` | One | Bitwise not, logical not |
| `<<` `>>` | Two | Shifts |
| `==` `eq` `<` `<=` `>` `>=` `lt` `le` `gt` `ge` | Any number | 1 if each adjacent pair satisfies the comparison |
| `!=` `ne` | Two | 1 if the two differ |
| `in` `ni` | Two | Whether the first is, or is not, an element of the list |

```tcl
namespace path ::tcl::mathop
+ 1 2 3 4           ;# 10
< 1 2 3             ;# 1
* {*}[lseq 1 10]    ;# 3628800
```

See also: [Operators](../language/04-expressions.md#operators), [expr](../language/04-expressions.md#expr).

## Splitting numbers

### divmod

```tcl
divmod x y
```

Returns a list of two integers: the quotient of `x / y` and the remainder, by the rules of the `/` and `%` operators.

```tcl
divmod 17 5      ;# 3 2
divmod -17 5     ;# -4 3
```

Errors: `divide by zero`.

See also: [fpclassify](#fpclassify), [frexp](#frexp).

### fpclassify

```tcl
fpclassify value
```

Returns the class of the floating-point `value`: `zero`, `subnormal`, `normal`, `infinite` or `nan`.

```tcl
fpclassify 1.0       ;# normal
fpclassify [expr {1e308 * 10}]   ;# infinite
```

See also: [divmod](#divmod), [frexp](#frexp).

### frexp

```tcl
frexp value
```

Returns a list of a fraction and an integer exponent, such that `value` is the fraction times 2 to the exponent. The fraction's magnitude is from 0.5 up to, but not including, 1.0.

```tcl
frexp 8.0      ;# 0.5 4
```

See also: [fpclassify](#fpclassify), [modf](#modf).

### modf

```tcl
modf value
```

Returns a list of the integral part of `value`, as a double, and its fractional part. Both have the sign of `value`.

```tcl
modf 3.75      ;# 3.0 0.75
modf -3.75     ;# -3.0 -0.75
```

See also: [frexp](#frexp), [remquo](#remquo).

### remquo

```tcl
remquo x y
```

Returns a list of the IEEE remainder of `x / y`, as `remainder()` returns it, and an integer that contains the sign and the low bits of the quotient.

See also: [modf](#modf), [frexp](#frexp).

## See also

- [Expressions](../language/04-expressions.md)
- [Strings](01-strings.md), for [format](01-strings.md#format) and [scan](01-strings.md#scan)
- [Time](09-time.md)

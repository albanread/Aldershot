# Arithmetic functions

This chapter describes BBC BASIC's built-in numeric functions: the trigonometric functions, logarithms and powers, rounding and sign, and random numbers. Each function takes a number and returns a number. The operators `+`, `-`, `*`, `/`, `^`, `DIV` and `MOD` are described in [expressions and operators](../language/05-expressions-and-operators.md).

## Using a function

A function's argument may be written in brackets or after a space. Without brackets, the function takes only the single operand that follows it, so `SQR 16+9` is `(SQR 16)+9`, which is 13. Use brackets whenever the argument is an expression: `SQR(16+9)` is 5.

Angles are in radians. `RAD` and `DEG` convert between radians and degrees.

The results are real numbers unless the description says otherwise. A real argument that is too large raises error 20, `Number too big`, or error 55, `Invalid arithmetic operation`, as each entry states.

## Trigonometry

### SIN

```basic
SIN angle
```

`SIN` returns the sine of an angle given in radians.

```basic
PRINT SIN(PI/6)          : REM prints 0.5
y = r * SIN(RAD(30))
```

See also: [COS](#cos), [TAN](#tan), [ASN](#asn), [RAD](#rad).

### COS

```basic
COS angle
```

`COS` returns the cosine of an angle given in radians.

```basic
x = r * COS(RAD(angle))
```

See also: [SIN](#sin), [ACS](#acs).

### TAN

```basic
TAN angle
```

`TAN` returns the tangent of an angle given in radians. Near an odd multiple of π/2, where the tangent has no value, the result is a very large number rather than an error.

```basic
height = distance * TAN(RAD(elevation))
```

See also: [ATN](#atn), [SIN](#sin).

### ASN

```basic
ASN x
```

`ASN` returns the angle in radians, from -π/2 to π/2, whose sine is `x`.

```basic
PRINT DEG(ASN 0.5)       : REM prints 30
```

Errors: 55, `Invalid arithmetic operation`, when `x` is outside -1 to 1.

See also: [SIN](#sin), [ACS](#acs), [ATN](#atn).

### ACS

```basic
ACS x
```

`ACS` returns the angle in radians, from 0 to π, whose cosine is `x`.

```basic
PRINT DEG(ACS 0.5)       : REM prints 60
```

Errors: 55, `Invalid arithmetic operation`, when `x` is outside -1 to 1.

See also: [COS](#cos), [ASN](#asn).

### ATN

```basic
ATN x
```

`ATN` returns the angle in radians, from -π/2 to π/2, whose tangent is `x`. To find the angle of a point (x, y) in the right quadrant, test the signs of x and y yourself.

```basic
PRINT 4 * ATN 1          : REM prints 3.14159265
```

See also: [TAN](#tan).

### PI

```basic
PI
```

`PI` returns π, 3.14159265358979.

```basic
area = PI * r^2
```

See also: [RAD](#rad), [DEG](#deg), [SIN](#sin).

### RAD

```basic
RAD degrees
```

`RAD` converts an angle from degrees to radians.

```basic
PRINT RAD 180            : REM prints 3.14159265
```

See also: [DEG](#deg).

### DEG

```basic
DEG radians
```

`DEG` converts an angle from radians to degrees.

```basic
PRINT DEG PI             : REM prints 180
```

See also: [RAD](#rad).

## Powers and logarithms

### SQR

```basic
SQR x
```

`SQR` returns the square root of `x`.

```basic
d = SQR((x2-x1)^2 + (y2-y1)^2)
```

Errors: 21, `Negative root`, when `x` is negative.

See also: [EXP](#exp).

### EXP

```basic
EXP x
```

`EXP` returns e, 2.71828183, raised to the power `x`.

```basic
PRINT EXP 1              : REM prints 2.71828183
```

Errors: 20, `Number too big`, when the result is too large, for `x` above about 709.

See also: [LN](#ln).

### LN

```basic
LN x
```

`LN` returns the natural logarithm of `x`, to the base e.

```basic
half_life = LN 2 / rate
```

Errors: 18, `Division by zero`, when `x` is 0; 55, `Invalid arithmetic operation`, when `x` is negative.

See also: [LOG](#log), [EXP](#exp).

### LOG

```basic
LOG x
```

`LOG` returns the logarithm of `x` to the base 10.

```basic
digits% = INT(LOG n) + 1
```

Errors: as for [LN](#ln).

See also: [LN](#ln).

## Rounding and sign

### INT

```basic
INT x
```

`INT` returns the largest whole number that is not greater than `x`, as an integer. It rounds down, towards minus infinity, so `INT 2.7` is 2 and `INT -2.7` is -3. To round to the nearest whole number, use `INT(x+0.5)`.

Storing a real in an integer variable truncates towards zero instead, so `A%=-2.7` stores -2.

```basic
PRINT INT(7.9), INT(-7.9)    : REM prints 7 and -8
```

Errors: 55, `Invalid arithmetic operation`, when the result is outside the integer range, such as `INT 3E10`.

See also: [ABS](#abs), [SGN](#sgn).

### ABS

```basic
ABS x
```

`ABS` returns the absolute value of `x`, which is `x` without its sign. The result is an integer when `x` is an integer.

```basic
IF ABS(a - b) < 1E-9 THEN PRINT "equal"
```

See also: [SGN](#sgn).

### SGN

```basic
SGN x
```

`SGN` returns -1 when `x` is negative, 0 when it is zero and 1 when it is positive. The result is an integer.

```basic
dx% = SGN(target% - x%)
```

See also: [ABS](#abs).

## Random numbers

### RND

```basic
RND
RND(n)
```

`RND` returns a random number. Its argument decides the kind:

| Form | Returns |
|---|---|
| `RND` | A random 32-bit integer, positive or negative |
| `RND(1)` | A random real from 0 up to, but not including, 1 |
| `RND(n)`, with `n` above 1 | A random integer from 1 to `n` |
| `RND(0)` | The real that the last `RND(1)` returned |
| `RND(-n)` | Starts the sequence afresh from the seed `n`, and returns `-n` |

A real argument is truncated to an integer first. The sequence is the same every time it is started from the same seed, which helps when testing.

```basic
die% = RND(6)
IF RND(1) < 0.25 THEN PRINT "one time in four"
dummy = RND(-12345)      : REM a repeatable sequence
```

See also: [INT](#int).

## See also

- [Expressions and operators](../language/05-expressions-and-operators.md), for `^`, `DIV`, `MOD` and the order of operations.
- [Values and types](../language/02-values-and-types.md), for the range and precision of numbers.
- [String functions](03-string-functions.md), for `VAL` and `STR$`, which convert between numbers and strings.

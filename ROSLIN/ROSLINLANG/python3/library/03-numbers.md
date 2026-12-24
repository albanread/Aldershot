# Numbers

Python has three built-in numeric types, `int`, `float` and `complex`, and the type `bool`, a subtype of `int`. This chapter describes each type, its constructor, its methods and the operations on numbers. The `math`, `cmath`, `decimal`, `fractions`, `random` and `statistics` modules add more, and are described in [The math module](16-math-module.md) and [Other mathematics modules](17-maths-modules.md).

## Operations on numbers

Every numeric type supports these operations. Mixed operands are converted to the wider type, `int` to `float` and `float` to `complex`.

| Operation | Result |
|---|---|
| `x + y`, `x - y`, `x * y` | Sum, difference, product |
| `x / y` | Quotient, always `float` or `complex` |
| `x // y` | Floor quotient; not for `complex` |
| `x % y` | Remainder of `x // y`; not for `complex` |
| `-x`, `+x` | Negation, `x` unchanged |
| `abs(x)` | Absolute value or magnitude |
| `int(x)`, `float(x)`, `complex(re, im)` | Conversions |
| `divmod(x, y)` | `(x // y, x % y)` |
| `pow(x, y)`, `x ** y` | `x` to the power `y` |
| `x == y`, `x != y` | Equality, by mathematical value |
| `x < y` and the other orderings | Order; not for `complex` |

These apply to integers only:

| Operation | Result |
|---|---|
| `x \| y` | Bitwise or |
| `x ^ y` | Bitwise exclusive or |
| `x & y` | Bitwise and |
| `x << n`, `x >> n` | Shifts |
| `~x` | Bits inverted, `-x - 1` |

## int

### int

```python
int(x=0, /)
int(x, /, base=10)
```

Creates an integer. With a number, it truncates towards zero, so `int(-2.7)` is `-2`. With a string, it reads the digits in the given base, from 2 to 36, or works out the base from a prefix `0b`, `0o` or `0x` when `base` is 0. Spaces around the string and single underscores between digits are allowed.

| Argument | Result |
|---|---|
| none | `0` |
| an `int` | The same value |
| a `float` | Truncated towards zero |
| an object with `__int__` or `__index__` | What that method returns |
| a string or bytes, with `base` | The integer it represents |

```python
print(int(3.9), int("42"), int(" -7 "), int("ff", 16), int("0x1F", 0), int("1_000"))
# 3 42 -7 255 31 1000
```

Integers have unlimited precision. Converting between `int` and decimal text is limited to 4300 digits by default, so that a huge input cannot stall a program. `sys.set_int_max_str_digits()` changes the limit, and conversions to and from bases that are powers of two have no limit.

Errors: `ValueError: invalid literal for int() with base 10: 'x'`. `ValueError: Exceeds the limit (4300 digits) for integer string conversion`. `OverflowError: cannot convert float infinity to integer`.

See also: [hex](01-built-in-functions.md#hex), [round](01-built-in-functions.md#round).

#### int.bit_length

```python
int.bit_length()
```

Returns the number of bits needed to write the integer in binary, without its sign and leading zeros. For `0` it returns `0`.

```python
print((255).bit_length(), (256).bit_length(), (-5).bit_length())   # 8 9 3
```

#### int.bit_count

```python
int.bit_count()
```

Returns the number of 1 bits in the absolute value of the integer.

```python
print((0b1011).bit_count(), (-7).bit_count())    # 3 3
```

#### int.to_bytes

```python
int.to_bytes(length=1, byteorder="big", *, signed=False)
```

Returns the integer as a `bytes` object of `length` bytes. `byteorder` is `"big"` (most significant byte first) or `"little"`. With `signed=True`, negative numbers are written in two's complement.

```python
print((0xA73).to_bytes(4, "little"))              # b's\n\x00\x00'
print((-1).to_bytes(2, "big", signed=True))       # b'\xff\xff'
```

Errors: `OverflowError: int too big to convert` when the value does not fit, and `OverflowError: can't convert negative int to unsigned` for a negative number without `signed`.

See also: [int.from_bytes](#intfrom_bytes), [struct](10-module-catalogue.md#binary-data).

#### int.from_bytes

```python
int.from_bytes(bytes, byteorder="big", *, signed=False)
```

A class method. Returns the integer that a sequence of bytes represents, in the given byte order.

```python
data = b"\x73\x0a\x00\x00"
print(int.from_bytes(data, "little"))     # 2675, which is 0xA73
```

See also: [int.to_bytes](#intto_bytes).

#### int.as_integer_ratio

```python
int.as_integer_ratio()
```

Returns the pair `(n, 1)` for the integer `n`. It exists so that every rational number type has the method.

#### int.is_integer

```python
int.is_integer()
```

Returns `True`. It exists so that `int` and `float` share the method.

#### int.conjugate

```python
int.conjugate()
```

Returns the integer itself, which is the complex conjugate of a real number.

#### int.numerator

The integer itself. A read-only attribute, shared with `fractions.Fraction`.

#### int.denominator

`1`. A read-only attribute.

#### int.real

The integer itself. A read-only attribute.

#### int.imag

`0`. A read-only attribute.

## bool

### bool

```python
bool(x=False, /)
```

Returns `True` if `x` is true by the rules of [truth values](../language/02-data-model.md#truth-values), and `False` otherwise. `bool` is a subclass of `int`, and it cannot itself be subclassed. Its only instances are `True` and `False`, which act as the integers 1 and 0 in arithmetic.

```python
print(bool(0), bool("0"), bool([]), bool([0]))    # False True False True
print(True + True, True * 10)                     # 2 10
```

`&`, `|` and `^` on two `bool` values return a `bool`. `~True` is `-2`, as for the integer 1, and Python warns that this is deprecated. Use `not` instead.

See also: [True](02-built-in-constants.md#true), [False](02-built-in-constants.md#false).

## float

### float

```python
float(x=0.0, /)
```

Creates a floating-point number. `float` values are 64-bit IEEE 754 binary numbers, with about 15 to 17 significant decimal digits and a range up to about `1.8e308`. With a string, it accepts decimal notation, an exponent, and the words `inf`, `infinity` and `nan` in any case, with an optional sign.

```python
print(float(3), float("2.5e3"), float("-inf"), float(" 1_000.5 "))   # 3.0 2500.0 -inf 1000.5
print(0.1 + 0.2)          # 0.30000000000000004: 0.1 is not exact in binary
```

Most decimal fractions cannot be stored exactly in binary, so arithmetic on them shows small errors. Compare floats with `math.isclose()`, not `==`, and use the `decimal` module where exact decimal results matter.

`sys.float_info` gives the exact properties of `float` in this build: the largest value `1.7976931348623157e+308`, the smallest normal value `2.2250738585072014e-308`, the machine epsilon `2.220446049250313e-16`, and 53 bits of mantissa.

Errors: `ValueError: could not convert string to float: 'x'`. `OverflowError: int too large to convert to float`.

See also: [math.isclose](16-math-module.md#mathisclose), [round](01-built-in-functions.md#round).

#### float.is_integer

```python
float.is_integer()
```

Returns `True` if the float has no fractional part.

```python
print((3.0).is_integer(), (3.5).is_integer())    # True False
```

#### float.as_integer_ratio

```python
float.as_integer_ratio()
```

Returns a pair of integers whose ratio is exactly the float's value, with a positive denominator.

```python
print((0.75).as_integer_ratio(), (0.1).as_integer_ratio())
# (3, 4) (3602879701896397, 36028797018963968)
```

Errors: `OverflowError` for infinity, `ValueError` for `nan`.

#### float.hex

```python
float.hex()
```

Returns the exact value of the float in hexadecimal floating-point notation.

```python
print((1.5).hex(), (0.1).hex())    # 0x1.8000000000000p+0 0x1.999999999999ap-4
```

#### float.fromhex

```python
float.fromhex(string)
```

A class method. Returns the float that a hexadecimal floating-point string represents.

```python
print(float.fromhex("0x1.8p1"))    # 3.0
```

#### float.from_number

```python
float.from_number(number)
```

A class method. Converts a number to a float. Unlike `float()`, it does not accept strings.

```python
print(float.from_number(7))     # 7.0
```

Errors: `TypeError` for a string or other non-number.

#### float.conjugate

```python
float.conjugate()
```

Returns the float itself.

#### float.real

The float itself. A read-only attribute.

#### float.imag

`0.0`. A read-only attribute.

### Special float values

`float` has three kinds of special value:

| Value | Written | Behaviour |
|---|---|---|
| Positive infinity | `float("inf")`, `math.inf` | Larger than every finite number |
| Negative infinity | `float("-inf")`, `-math.inf` | Smaller than every finite number |
| Not a number | `float("nan")`, `math.nan` | The result of an undefined operation. It is not equal to anything, itself included. |

For most operations Python raises an exception rather than returning these values. For example, `1 / 0.0` raises `ZeroDivisionError`, and `math.sqrt(-1)` raises `ValueError`. Use `math.isinf()` and `math.isnan()` to test for them.

```python
import math
nan = float("nan")
print(nan == nan, math.isnan(nan), math.inf > 1e308)   # False True True
```

## complex

### complex

```python
complex(real=0, imag=0)
complex(string)
```

Creates a complex number from a real and an imaginary part, or from a string such as `"1+2j"` with no spaces around the `+`. A number written with `j` is also complex.

```python
z = complex(3, 4)
print(z, z.real, z.imag, abs(z), z.conjugate())   # (3+4j) 3.0 4.0 5.0 (3-4j)
print(complex("1+2j") * 1j)                       # (-2+1j)
```

Complex numbers have no order, so `<` between them raises `TypeError`. The `cmath` module provides the mathematical functions for them.

Errors: `ValueError: complex() arg is a malformed string`.

#### complex.conjugate

```python
complex.conjugate()
```

Returns the complex conjugate, which is the same number with the sign of its imaginary part changed.

#### complex.from_number

```python
complex.from_number(number)
```

A class method. Converts a number to a complex number. It does not accept strings.

#### complex.real

The real part, a `float`. A read-only attribute.

#### complex.imag

The imaginary part, a `float`. A read-only attribute.

## Numbers and text

To show a number in a given form, use an f-string or `format()` with a [format specification](04-strings.md#format-specifications):

```python
n = 1234567.891
print(f"{n:,.2f}")        # 1,234,567.89
print(f"{n:e}")           # 1.234568e+06
print(f"{255:08b} {255:x} {255:#o}")   # 11111111 ff 0o377
print(f"{0.125:.1%}")     # 12.5%
```

## Hashing of numbers

Numbers that are equal have equal hashes, whatever their types: `hash(2) == hash(2.0) == hash(2 + 0j)`. Therefore `1`, `1.0` and `True` are the same key in a dictionary.

```python
d = {1: "one"}
d[1.0] = "float one"
d[True] = "true"
print(d)          # {1: 'true'}
```

## See also

- [The math module](16-math-module.md)
- [Limits](../appendix/02-limits.md)
- [Expressions](../language/03-expressions.md#arithmetic-operators)

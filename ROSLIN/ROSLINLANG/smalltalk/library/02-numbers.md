# Numbers and magnitudes

Smalltalk's numbers are objects, and arithmetic is message sending. For example, `3 + 4` sends `+` to 3 with the argument 4. This chapter describes the number classes, the ordered values they share a superclass with, points, and the random number generator.

```mermaid
flowchart TD
    MA["Magnitude"] --> N["Number"]
    MA --> CH["Character"]
    N --> I["Integer"]
    N --> D["Double"]
    N --> FR["Fraction"]
    FR --> SD["ScaledDecimal"]
    I --> SI["SmallInteger"]
    I --> LI["LargeInteger"]
    LI --> LP["LargePositiveInteger"]
    LI --> LN["LargeNegativeInteger"]
```

## How numbers combine

A result has the most general class of its operands. Integers move between `SmallInteger` and `LargeInteger` automatically. A sum that does not fit in 62 bits becomes a `LargeInteger`, and a large result that shrinks becomes a `SmallInteger` again. Dividing two integers with `/` answers an exact `Fraction` unless the division is whole. Any operation with a `Double` answers a `Double`.

| Expression | Answer | Class |
|---|---|---|
| `3 + 4` | `7` | `SmallInteger` |
| `SmallInteger maxVal + 1` | `2305843009213693952` | `LargePositiveInteger` |
| `3 / 4` | `3/4` | `Fraction` |
| `6 / 3` | `2` | `SmallInteger` |
| `3 / 4 + 0.25` | `1.0` | `Double` |
| `0.1s2 + 0.2s2` | `0.30s2` | `ScaledDecimal` |
| `7 // 2` | `3` | `SmallInteger` |
| `-7 // 2` | `-4` | `SmallInteger` |
| `-7 \\ 2` | `1` | `SmallInteger` |
| `-7 rem: 2` | `-1` | `SmallInteger` |
| `2 ** 10` | `1024` | `SmallInteger` |
| `2 sqrt` | `1.4142135623730951` | `Double` |

The division messages differ in how they round:

| Message | Quotient rounded | Remainder's sign |
|---|---|---|
| `/` | not at all: an exact `Fraction` | not applicable |
| `//` and `\\` | towards negative infinity | the divisor's |
| `quo:` and `rem:` | towards zero | the receiver's |

Division by zero with `/` signals [`ZeroDivide`](07-exceptions.md#zerodivide). For `SmallInteger`, `//` and `\\` by zero signal an `Error` with the text `large division unimplemented`, and so does a `LargeInteger` divisor (see [differences](../appendix/03-differences.md#arithmetic)). A `Double` divided by zero answers an infinity or NaN, as IEEE 754 specifies.

Number literals are described in [lexical structure](../language/01-lexical-structure.md#numbers).

## Magnitude

### Magnitude

- Superclass: `Object`.
- Defined in: `05_magnitude.mst`, `25_sortedcollection.mst`.

`Magnitude` is the abstract class of values with an order. A subclass defines `<` and `=`, and `Magnitude` derives `>`, `<=`, `>=`, `max:`, `min:` and `between:and:` from them. Anything that answers `<` can be sorted by a [`SortedCollection`](04-collections.md#sortedcollection).

#### between:and:

```smalltalk
aMagnitude between: low and: high
```

Answers true when the receiver is at least `low` and at most `high`.

```smalltalk
5 between: 1 and: 10.      "true"
$q between: $a and: $z     "true"
```

#### max:

```smalltalk
a max: b
a min: b
```

Answers the greater, or the lesser, of the two.

```smalltalk
(x max: 0) min: 639    "x held between 0 and 639"
```

Class side of `Magnitude`:

| Message | What it does |
|---|---|
| `defaultSort` | Answers the block `[:a :b \| a <= b]`, the sort block a `SortedCollection` uses by default. |

Instance side of `Magnitude`:

| Message | What it does |
|---|---|
| `< aMagnitude` | Answers true when the receiver is less than the argument. Each subclass defines it. |
| `<= aMagnitude` | Answers true when the receiver is not greater than the argument. |
| `> aMagnitude` | Answers true when the receiver is greater than the argument. |
| `>= aMagnitude` | Answers true when the receiver is not less than the argument. |
| `between: lo and: hi` | Answers true when the receiver is at least the first argument and at most the second. |
| `max: aMagnitude` | Answers the greater of the receiver and the argument. |
| `min: aMagnitude` | Answers the lesser of the receiver and the argument. |

## Number

### Number

- Superclass: `Magnitude`.
- Defined in: `05_magnitude.mst`, `17_interval.mst`, `28_point.mst`, `51_number_ext.mst`, `57_format_iter_ext.mst`, `58_final_ext.mst`, `80_numeric_completion.mst`, `84_object_stream_completion.mst`.

`Number` is the abstract class of all numbers. It supplies the arithmetic that any number can do in terms of the others: signs, powers, logarithms, the trigonometric functions (through `Double`), rounding to a grid, counted loops, intervals and points.

#### to:do:

```smalltalk
start to: stop do: [ :i | ... ]
start to: stop by: step do: [ :i | ... ]
```

Evaluates the block with each number from `start` to `stop`, both included, in steps of 1 or of `step`. A negative step counts down. When the block is literal, the compiler inlines `to:do:` as a loop (see [blocks and control](../language/03-blocks-and-control.md#loops)).

```smalltalk
1 to: 5 do: [ :i | Transcript show: i printString; show: ' ' ].
10 to: 0 by: -2 do: [ :i | Transcript show: i printString; cr ]
```

See also: [`Interval`](04-collections.md#interval), [`timesRepeat:`](#integer).

#### raisedTo:

```smalltalk
aNumber raisedTo: anInteger
aNumber ** anInteger
```

Answers the receiver raised to a whole-number power, exactly for integers and fractions. A negative power answers the reciprocal.

```smalltalk
2 raisedTo: 100.     "1267650600228229401496703205376"
2 raisedTo: -2.      "1/4"
```

Errors: a power that is not an integer signals an `Error` with the text `raisedTo: only supports integer exponents`.

#### sqrt

```smalltalk
aNumber sqrt
```

Answers the square root as a `Double`. For an exact integer root, use `sqrtFloor`.

Errors: a negative receiver signals an `Error` with the text `sqrt of a negative number`.

#### @

```smalltalk
x @ y
```

Answers the [`Point`](#point) with the two coordinates.

```smalltalk
(3 @ 4) dist: 0 @ 0     "5.0"
```

Instance side of `Number`:

| Message | What it does |
|---|---|
| `** aNumber` | Answers the receiver raised to the argument, as `raisedTo:` does. |
| `@ aNumber` | Answers the `Point` whose x is the receiver and whose y is the argument. |
| `abs` | Answers the absolute value. |
| `arcCos` | Answers the arc cosine, in radians, as a `Double`. An argument outside -1 to 1 signals an `Error`. |
| `arcSin` | Answers the arc sine, in radians, as a `Double`. An argument outside -1 to 1 signals an `Error`. |
| `arcTan` | Answers the arc tangent, in radians. |
| `arcTan: x` | Answers the angle of the point (argument, receiver), in radians, correct in every quadrant. |
| `cos` | Answers the cosine of the receiver in radians. |
| `degreesToRadians` | Answers the receiver, in degrees, converted to radians. |
| `exp` | Answers e raised to the receiver. |
| `floorLog: base` | Answers the whole number of times the argument divides into the receiver, computed exactly. A receiver of 0 or less, or a base of 1 or less, signals an `Error`. |
| `isNumber` | Answers true. |
| `isZero` | Answers true when the receiver is zero. |
| `ln` | Answers the natural logarithm. |
| `log` | Answers the base-10 logarithm. |
| `log: base` | Answers the logarithm to the base given. |
| `negated` | Answers the receiver with its sign changed. |
| `negative` | Answers true when the receiver is less than zero. |
| `positive` | Answers true when the receiver is zero or more. |
| `printPaddedWith: aChar to: width` | Answers `printString` padded on the left with the character to at least the given width. |
| `radiansToDegrees` | Answers the receiver, in radians, converted to degrees. |
| `raisedTo: aNumber` | Answers the receiver raised to an integer power, by repeated squaring. A negative power answers the reciprocal. A non-integer power signals an `Error`. |
| `reciprocal` | Answers 1 divided by the receiver, which is a `Fraction` for an integer and a `Double` for a `Double`. |
| `roundTo: aNumber` | Answers the nearest multiple of the argument. |
| `sign` | Answers -1, 0 or 1. |
| `sin` | Answers the sine of the receiver in radians. |
| `sqrt` | Answers the square root as a `Double`. A negative receiver signals an `Error` with the text `sqrt of a negative number`. |
| `squared` | Answers the receiver multiplied by itself. |
| `storeOn: aStream` | Writes `printString`. |
| `strictlyPositive` | Answers true when the receiver is greater than zero. |
| `tan` | Answers the tangent of the receiver in radians. |
| `to: stop` | Answers the `Interval` from the receiver to the argument in steps of 1. |
| `to: stop by: step` | Answers the `Interval` from the receiver to the first argument in steps of the second. |
| `to: stop by: step do: aBlock` | Evaluates the block with each value from the receiver to the first argument, in steps of the second. A negative step counts down. |
| `to: stop do: aBlock` | Evaluates the block with each value from the receiver up to the argument. The compiler inlines it when the block is literal. |
| `truncateTo: grid` | Answers the multiple of the argument nearest the receiver towards zero. |

## Integers

### Integer

- Superclass: `Number`.
- Defined in: `06_smallinteger.mst`, `23_fraction.mst`, `23a_scaleddecimal.mst`, `28_point.mst`, `51_number_ext.mst`, `57_format_iter_ext.mst`, `80_numeric_completion.mst`.

`Integer` is the abstract class of whole numbers. Its methods work on both representations: factorials, greatest common divisors, primes, bits, and printing in any radix from 2 to 36.

#### factorial

```smalltalk
anInteger factorial
```

Answers the product of the integers from 1 to the receiver, exactly, however large.

```smalltalk
30 factorial    "265252859812191058636308480000000"
```

Errors: a negative receiver signals an `Error`.

#### printString:

```smalltalk
anInteger printString: radix
```

Answers the digits of the receiver in a radix from 2 to 36, with lower-case letters for digits above 9. A literal in another radix is written with `r`, as in `16rFF`.

```smalltalk
255 printString: 16.   "'ff'"
255 printString: 2.    "'11111111'"
```

#### timesRepeat:

```smalltalk
anInteger timesRepeat: [ ... ]
```

Evaluates the block the receiver number of times. The compiler inlines it when the block is literal.

```smalltalk
3 timesRepeat: [ Transcript show: 'ho ' ]
```

#### gcd:

```smalltalk
a gcd: b
a lcm: b
```

Answer the greatest common divisor and the least common multiple. Neither is negative.

```smalltalk
12 gcd: 18.    "6"
4 lcm: 6       "12"
```

#### bitAnd:

```smalltalk
a bitAnd: b
a bitOr: b
a bitXor: b
a bitShift: n
```

These are the bitwise operations on the two's-complement form of the integers. `bitShift:` shifts left for a positive count and right for a negative one.

```smalltalk
(16rF0 bitAnd: 16r3C) printString: 16.   "'30'"
1 bitShift: 10.                          "1024"
```

Instance side of `Integer`:

| Message | What it does |
|---|---|
| `/ aNumber` | Answers the exact quotient, which is an `Integer` when the division is whole and otherwise a `Fraction`. Dividing by zero signals `ZeroDivide`. |
| `asCharacter` | Answers the `Character` with the receiver as its code. |
| `asFloat` | Answers the nearest `Double`. |
| `asFraction` | Answers the receiver. |
| `asInteger` | Answers the receiver. |
| `asScaledDecimal: s` | Answers a `ScaledDecimal` with the receiver's value and the given scale. |
| `bitAt: index` | Answers bit n, counted from 1 at the least significant end. An index below 1 signals an `Error`. |
| `bitInvert` | Answers the bitwise complement, which is `self negated - 1`. |
| `denominator` | Answers 1. |
| `even` | Answers true when the receiver is divisible by 2. |
| `factorial` | Answers the product of the integers from 1 to the receiver. A negative receiver signals an `Error`. |
| `floor` | Answers the receiver. |
| `gcd: anInteger` | Answers the greatest common divisor, never negative. |
| `hash` | Answers the receiver. |
| `highBit` | Answers the 1-based position of the highest set bit, or 0 for zero. A negative receiver signals an `Error`. |
| `isInteger` | Answers true. |
| `isPowerOfTwo` | Answers true when exactly one bit is set. Zero and negative numbers answer false. |
| `isPrime` | Answers true when the receiver is a prime number, by trial division. |
| `lcm: anInteger` | Answers the least common multiple, never negative, and 0 when either operand is 0. |
| `numerator` | Answers the receiver. |
| `odd` | Answers true when the receiver is not divisible by 2. |
| `printOn: aStream base: base` | Writes the receiver in the given radix. |
| `printString: radix` | Answers the receiver written in the given radix, 2 to 36, with lower-case digits after 9. |
| `quo: aNumber` | Answers the quotient truncated towards zero. |
| `rem: aNumber` | Answers the remainder of `quo:`, with the sign of the receiver. |
| `rounded` | Answers the receiver. |
| `sqrtFloor` | Answers the largest integer whose square is not greater than the receiver, computed exactly. |
| `timesRepeat: aBlock` | Evaluates the block the receiver number of times. The compiler inlines it when the block is literal. |
| `truncated` | Answers the receiver. |

### SmallInteger

- Superclass: `Integer`.
- Defined in: `06_smallinteger.mst`, `19_printing.mst`.

A `SmallInteger` is held in the object pointer itself, not in separate memory. It holds values from -2305843009213693952 to 2305843009213693951 (62 bits, signed). Arithmetic, comparison and the bit operations are single primitives. When a result does not fit, the method's fallback answers a `LargeInteger`.

Class side of `SmallInteger`:

| Message | What it does |
|---|---|
| `maxVal` | Answers 2305843009213693951, the largest `SmallInteger` (2 raised to 61, less 1). |
| `minVal` | Answers -2305843009213693952, the smallest `SmallInteger`. |

Instance side of `SmallInteger`:

| Message | What it does |
|---|---|
| `* aNumber` | Multiplies. Primitive 3. An overflow answers a `LargeInteger`. |
| `+ aNumber` | Adds. Primitive 1. An overflow answers a `LargeInteger`. |
| `- aNumber` | Subtracts. Primitive 2. An overflow answers a `LargeInteger`. |
| `// aNumber` | Answers the quotient rounded towards negative infinity. Primitive 4. A zero or `LargeInteger` divisor signals an `Error` with the text `large division unimplemented`. |
| `< aNumber` | Compares. Primitive 10. |
| `<= aNumber` | Compares. Primitive 11. |
| `= aNumber` | Answers true for an equal number of any class. Primitive 14. |
| `> aNumber` | Compares. Primitive 12. |
| `>= aNumber` | Compares. Primitive 13. |
| `\\ aNumber` | Answers the remainder of `//`, with the sign of the divisor. Primitive 5. A zero or `LargeInteger` divisor signals an `Error` with the text `large division unimplemented`, and a `Double` divisor signals `not implemented`. |
| `asCharacter` | Answers the `Character` with the receiver as its code. |
| `asDouble` | Answers the receiver as a `Double`. Primitive 108. |
| `asLargeInteger` | Answers the receiver as a `LargeInteger`. |
| `bitAnd: aNumber` | Answers the bitwise and. Primitive 6. |
| `bitOr: aNumber` | Answers the bitwise or. Primitive 7. |
| `bitShift: aNumber` | Shifts left by a positive count, right by a negative one. Primitive 9. |
| `bitXor: aNumber` | Answers the bitwise exclusive or. Primitive 8. |
| `hash` | Answers the receiver. |
| `identityHash` | Answers the receiver. |
| `printOn: s` | Writes the decimal digits. |
| `printString` | Answers the decimal digits. Primitive 47. |
| `~= aNumber` | Answers true for a number that is not equal. Primitive 15. |

### LargeInteger

- Superclass: `Integer`.
- Defined in: `07_largeinteger.mst`, `19_printing.mst`, `80_numeric_completion.mst`.

A `LargeInteger` is an integer of any size. Its bytes are its magnitude, least significant first, and its class gives its sign, as `LargePositiveInteger` or `LargeNegativeInteger`. Results that fit in a `SmallInteger` become one.

Class side of `LargeInteger`:

| Message | What it does |
|---|---|
| `fromSmallInteger: n` | Answers the `LargeInteger` with the value of a `SmallInteger`. |

Internal methods, used by the class itself: `copyDigitsFrom:`.

Instance side of `LargeInteger`:

| Message | What it does |
|---|---|
| `* other` | Multiplies exactly. |
| `+ other` | Adds exactly. The result is a `SmallInteger` again when it fits. |
| `- other` | Subtracts exactly. |
| `// aNumber` | Answers the quotient rounded towards negative infinity. A zero divisor signals `ZeroDivide`. |
| `< other` | Compares. |
| `= other` | Answers true for an equal number. |
| `\\ aNumber` | Answers the remainder of `//`, with the sign of the divisor. |
| `asDouble` | Answers the nearest `Double`. |
| `asLargeInteger` | Answers the receiver. |
| `bitAt: index` | Answers bit n, counted from 1 at the least significant end. |
| `byteAt: i` | Answers byte n of the magnitude, least significant first. Primitive 40. |
| `byteAt: i put: v` | Stores byte n of the magnitude. Primitive 41. |
| `flooredDivMod: aNumber` | Answers an `Association` of the floored quotient and remainder. |
| `hash` | Answers a hash of the magnitude's bytes. Primitive 44. |
| `highBit` | Answers the 1-based position of the highest set bit. A negative receiver signals an `Error`. |
| `isInteger` | Answers true. |
| `negated` | Answers the receiver with its sign changed. |
| `normalize` | Answers the receiver as a `SmallInteger` when it fits, otherwise the receiver trimmed. |
| `size` | Answers the number of bytes in the magnitude. Primitive 28. |

Internal methods, used by the class itself: `addMagnitude:`, `classSign`, `compareMagnitude:`, `divideMagnitudeBy:`, `divMod:`, `printMagnitudeOn:`, `subMagnitude:`, `trimmedTo:`, `withSign:`.

### LargePositiveInteger

- Superclass: `LargeInteger`.
- Defined in: `07_largeinteger.mst`, `19_printing.mst`.

A `LargeInteger` that is not negative.

Instance side of `LargePositiveInteger`:

| Message | What it does |
|---|---|
| `printOn: s` | Writes the decimal digits. |

### LargeNegativeInteger

- Superclass: `LargeInteger`.
- Defined in: `07_largeinteger.mst`, `19_printing.mst`.

A `LargeInteger` that is negative.

Instance side of `LargeNegativeInteger`:

| Message | What it does |
|---|---|
| `printOn: s` | Writes a minus sign and the decimal digits. |

## Floating point

### Double

- Superclass: `Number`.
- Defined in: `08_double.mst`, `19_printing.mst`, `51_number_ext.mst`, `61a_accelerate.mst`, `80_numeric_completion.mst`.

A `Double` is a 64-bit IEEE 754 binary floating-point number. A literal with a decimal point, such as `3.14`, or with a `d` exponent, such as `1d3`, is a `Double`. Operations with an integer or fraction convert it first. `printString` answers the shortest decimal that reads back as the same value.

#### rounded

```smalltalk
aDouble rounded
aDouble truncated
aDouble floor
aDouble ceiling
```

Answer an integer near the receiver: the nearest (halves up), the one towards zero, the one below and the one above.

```smalltalk
2.5 rounded.     "3"
-2.5 truncated.  "-2"
-2.5 floor.      "-3"
2.1 ceiling      "3"
```

#### isNaN

```smalltalk
aDouble isNaN
aDouble isInfinite
aDouble isFinite
```

Test for the IEEE special values. `(0.0 / 0.0) isNaN` is true, and `(1.0 / 0.0) isInfinite` is true.

Class side of `Double`:

| Message | What it does |
|---|---|
| `pi` | Answers 3.141592653589793. |

Instance side of `Double`:

| Message | What it does |
|---|---|
| `* aNumber` | Multiplies. Primitive 102. |
| `+ aNumber` | Adds. Primitive 100. |
| `- aNumber` | Subtracts. Primitive 101. |
| `/ aNumber` | Divides. Primitive 103. Division by zero answers an infinity or NaN, as IEEE 754 specifies. |
| `< aNumber` | Compares. Primitive 104. |
| `= aNumber` | Answers true for an equal `Double`. Any other number is converted first. Primitive 105. |
| `asDouble` | Answers the receiver. |
| `asFloat` | Answers the receiver. |
| `asInteger` | Answers `truncated`. |
| `atan` | Answers the arc tangent. Primitive 126. |
| `ceiling` | Answers the least integer not less than the receiver. |
| `cos` | Answers the cosine. Primitive 122. |
| `exp` | Answers e raised to the receiver. Primitive 124. |
| `floor` | Answers the greatest integer not greater than the receiver. Primitive 107. |
| `hash` | Answers the hash of `floor`. |
| `isDouble` | Answers true. |
| `isFinite` | Answers true when the receiver is neither infinite nor NaN. |
| `isInfinite` | Answers true for positive or negative infinity. |
| `isNaN` | Answers true for a NaN, the one value not equal to itself. |
| `ln` | Answers the natural logarithm. Primitive 125. |
| `negative` | Answers true when the receiver is less than zero. NaN answers false. |
| `positive` | Answers true when the receiver is zero or more. NaN answers false. |
| `printDigits` | Answers the shortest decimal text that reads back as the same value. Primitive 109. |
| `printOn: s` | Writes `printDigits`. |
| `rounded` | Answers the nearest integer, halves rounded up. |
| `sin` | Answers the sine. Primitive 121. |
| `sqrt` | Answers the square root. Primitive 106. |
| `tan` | Answers the tangent. Primitive 123. |
| `truncated` | Answers the integer part, rounded towards zero. |
| `~= aNumber` | Answers the negation of `=`. |

## Exact fractions and decimals

### Fraction

- Superclass: `Number`.
- Instance variables: `numerator`, `denominator`.
- Defined in: `23_fraction.mst`, `23a_scaleddecimal.mst`, `51_number_ext.mst`, `57_format_iter_ext.mst`.

A `Fraction` is an exact rational number, always reduced and with a positive denominator. Divide two integers with `/` to create one, or send `Fraction numerator:denominator:`. A fraction whose denominator becomes 1 is answered as an `Integer`.

```smalltalk
(1/3) + (1/6).     "1/2"
(2/4) numerator.   "1"
(1/3) asFloat      "0.3333333333333333"
```

Class side of `Fraction`:

| Message | What it does |
|---|---|
| `numerator: n denominator: d` | Answers the reduced fraction, with a positive denominator, or an `Integer` when the denominator becomes 1. A zero denominator signals `ZeroDivide`. |

Instance side of `Fraction`:

| Message | What it does |
|---|---|
| `* aNumber` | Multiplies exactly. A `Double` operand produces a `Double`. |
| `+ aNumber` | Adds exactly. |
| `- aNumber` | Subtracts exactly. |
| `/ aNumber` | Divides exactly. Dividing by zero signals `ZeroDivide`. |
| `< aNumber` | Compares exactly. |
| `<= aNumber` | Compares exactly. |
| `= aNumber` | Answers true for an equal number. |
| `> aNumber` | Compares exactly. |
| `>= aNumber` | Compares exactly. |
| `asDouble` | Answers the nearest `Double`. |
| `asFloat` | Answers the nearest `Double`. |
| `asFraction` | Answers the receiver. |
| `asInteger` | Answers `truncated`. |
| `asScaledDecimal: s` | Answers a `ScaledDecimal` with the receiver's value and the given scale. |
| `ceiling` | Answers the least integer not less than the receiver. |
| `denominator` | Answers the denominator, always positive. |
| `floor` | Answers the greatest integer not greater than the receiver. |
| `hash` | Answers a hash of the numerator and the denominator. |
| `isFraction` | Answers true. |
| `negated` | Answers the receiver with its sign changed. |
| `negative` | Answers true when the receiver is less than zero. |
| `numerator` | Answers the numerator. |
| `printOn: aStream` | Writes the numerator, `/` and the denominator, as in `3/4`. |
| `rounded` | Answers the nearest integer, halves rounded up, in exact arithmetic. |
| `truncated` | Answers the integer part, rounded towards zero. |

Internal methods, used by the class itself: `setNumerator:denominator:`.

### ScaledDecimal

- Superclass: `Fraction`.
- Instance variables: `scale`.
- Defined in: `23a_scaleddecimal.mst`.

A `ScaledDecimal` is an exact decimal, that is, a fraction that remembers its scale, the number of decimal places to print. Write one as a literal with `s`: `3.14s2`, `100s2`, or `2.5s`, whose scale is the number of digits after the point. The result of an operation has the larger of the two scales. It is usually used for money, because no rounding occurs until the value is printed.

```smalltalk
| price |
price := 19.99s2.
(price * 3) printString.        "'59.97s2'"
(1/3) asScaledDecimal: 4        "0.3333s4"
```

Class side of `ScaledDecimal`:

| Message | What it does |
|---|---|
| `fromRational: r scale: s` | Answers a `ScaledDecimal` with the value of an integer or fraction and the given scale. |
| `numerator: n denominator: d scale: s` | Answers the reduced value with the given scale. It does not become an `Integer`. A zero denominator signals `ZeroDivide`. The literal `3.14s2` compiles to this message. |

Instance side of `ScaledDecimal`:

| Message | What it does |
|---|---|
| `* aNumber` | Multiplies exactly. The scale is the larger of the two operands' scales. |
| `+ aNumber` | Adds exactly. The scale is the larger of the two operands' scales. |
| `- aNumber` | Subtracts exactly. |
| `/ aNumber` | Divides exactly. |
| `= aNumber` | Answers true for an equal value of any exact class, so `2.00s2 = 2` is true. |
| `abs` | Answers the absolute value, with the same scale. |
| `asFraction` | Answers the value as a `Fraction`, or an `Integer` when it is whole. |
| `hash` | Answers the hash of `asFraction`. |
| `isScaledDecimal` | Answers true. |
| `negated` | Answers the receiver with its sign changed. |
| `printOn: aStream` | Writes the value rounded to `scale` decimal places, then `s` and the scale, as in `3.14s2`. |
| `reciprocal` | Answers 1 divided by the receiver, with the same scale. |
| `scale` | Answers the number of decimal places shown. |

Internal methods, used by the class itself: `scaleWith:`, `setScale:`.

## Points

### Point

- Superclass: `Object`.
- Instance variables: `x`, `y`.
- Defined in: `28_point.mst`, `56_dict_point_set_ext.mst`, `80_numeric_completion.mst`.

A `Point` is a pair of coordinates, x and y. Create one with `@`. Arithmetic with another point works coordinate by coordinate. A comparison is true only when it is true of both coordinates, so neither of two points need be less than the other.

```smalltalk
| p |
p := 3 @ 4.
p + (1 @ 1).          "4@5"
p * (2 @ 2).          "6@8"
p dist: 0 @ 0.        "5.0"
(1 @ 5) < (2 @ 3)     "false"
```

Class side of `Point`:

| Message | What it does |
|---|---|
| `origin` | Answers `0@0`. |
| `x: xval y: yval` | Answers the point with the given coordinates. |

Instance side of `Point`:

| Message | What it does |
|---|---|
| `* other` | Multiplies the coordinates pairwise by another point's. |
| `+ other` | Adds another point's coordinates. |
| `- other` | Subtracts another point's coordinates. |
| `/ other` | Divides the coordinates pairwise. |
| `// other` | Divides the coordinates pairwise, rounding towards negative infinity. |
| `< other` | Answers true when both coordinates are less than the other point's. |
| `<= other` | Answers true when both coordinates are not greater. |
| `= other` | Answers true for a point with equal coordinates. |
| `> other` | Answers true when both coordinates are greater. |
| `>= other` | Answers true when both coordinates are not less. |
| `abs` | Answers the point of the absolute values. |
| `asPoint` | Answers the receiver. |
| `dist: aPoint` | Answers the straight-line distance to another point. |
| `dotProduct: aPoint` | Answers the sum of the products of the coordinates. |
| `floor` | Answers the point of the coordinates' floors. |
| `hash` | Answers a hash of both coordinates. |
| `isPoint` | Answers true. |
| `max: other` | Answers the point of the greater coordinates. |
| `min: other` | Answers the point of the lesser coordinates. |
| `negated` | Answers the point with both signs changed. |
| `printOn: s` | Writes x, `@` and y, as in `3@4`. |
| `relativeTo: p` | Answers the receiver less the argument. |
| `rounded` | Answers the point of the rounded coordinates. |
| `translatedBy: p` | Answers the receiver plus the argument. |
| `transpose` | Answers `y @ x`. |
| `truncated` | Answers the point of the truncated coordinates. |
| `truncateTo: grid` | Answers the point of the coordinates truncated to the grid. |
| `x` | Answers the x coordinate. |
| `y` | Answers the y coordinate. |

Internal methods, used by the class itself: `setX:y:`.

## Random numbers

### Random

- Superclass: `Object`.
- Instance variables: `seed`.
- Defined in: `27_random.mst`.

`Random` is the Park and Miller minimal standard generator, in which each seed is the previous one times 16807, modulo 2147483647, computed exactly. The same seed always produces the same sequence. `Random new` starts from the seed 1.

```smalltalk
| r |
r := Random newWithSeed: Time secondsSinceEpoch \\ 2147483646 + 1.
(r next * 6) truncated + 1     "a die throw, 1 to 6"
```

#### next

```smalltalk
aRandom next
aRandom nextInteger
```

`next` advances the generator and answers a `Double` greater than 0 and less than 1. `nextInteger` answers a non-negative integer. `peek` and `peekInteger` answer the same values without advancing.

Class side of `Random`:

| Message | What it does |
|---|---|
| `modulus` | Answers 2147483647, the generator's modulus. |
| `multiplier` | Answers 16807, the generator's multiplier. |
| `new` | Answers a generator with the seed 1. |
| `newWithSeed: aSeed` | Answers a generator with the given seed, from 1 to 2147483647. |

Instance side of `Random`:

| Message | What it does |
|---|---|
| `next` | Advances the generator and answers a `Double` between 0 and 1, both excluded. |
| `nextInteger` | Advances the generator and answers a non-negative integer up to `SmallInteger maxVal`. |
| `peek` | Answers the value `next` would answer, without advancing. |
| `peekInteger` | Answers the value `nextInteger` would answer, without advancing. |
| `seed` | Answers the current seed. |
| `setSeed: aSeed` | Sets the seed. |

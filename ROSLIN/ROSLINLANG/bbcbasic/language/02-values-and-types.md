# Values and types

BBC BASIC has three kinds of value: integers, real numbers and strings. Truth values are integers. This chapter describes each kind, how you write it in a program, its range, and how BASIC converts one kind into another.

## Integers

An integer is a whole number held in 32 bits, in two's complement form. Its range is -2147483648 to 2147483647, which is &80000000 to &7FFFFFFF.

Integer variables have names that end in `%`, such as `count%` or `A%`. Integer arithmetic is faster than real arithmetic and exact.

### Writing integers

| Form | Example | Value |
|---|---|---|
| Decimal digits | `42`, `007` | 42, 7 |
| `&` and hexadecimal digits | `&FF`, `&ffff0000` | 255, -65536 |
| `%` and binary digits | `%1010` | 10 |

- A hexadecimal number is always an integer. Its digits give the 32 bits directly, so `&FFFFFFFF` is -1 and `&80000000` is -2147483648. More than eight significant digits raise error 28, `Hex number too large`. An `&` with no digit after it raises error 28, `Bad Hex`.
- A binary number is always an integer. Bits beyond the 32nd are lost without an error. A `%` with no 0 or 1 after it raises error 28, `Bad Binary`.
- A decimal number with no point and no exponent is an integer only when it is less than 213909504. A larger one, such as `1000000000`, is held as a real with the same value. This does not change its value, only the speed of arithmetic on it.
- A number does not include a sign. `-5` is the operator minus applied to 5.

### Integer overflow

Integer `+` and `-` wrap round when the result does not fit in 32 bits, so `&7FFFFFFF+1` is -2147483648. Integer `*` does not wrap. When the product is too large, the result is a real. To get an exact large result, make one operand a real, for example `&7FFFFFFF+1.0`.

## Real numbers

A real number is an IEEE 754 double-precision floating-point number, held in 64 bits. It has about 15 to 17 significant decimal digits, and its range is about 2.2E-308 to 1.8E308 in size, with smaller values held with less precision down to about 4.9E-324. This is the VFP form of BBC BASIC, sometimes called BASIC VI. RISC OS's older BASIC V held reals in five bytes with less precision.

Variables with neither `%` nor `$` at the end of their names hold reals, for example `x`, `total` and `Area`.

### Writing reals

A decimal number with a point or an exponent is a real:

| Example | Value |
|---|---|
| `3.5`, `.5`, `5.` | 3.5, 0.5, 5 |
| `1E3`, `1.5E-4`, `2E+10` | 1000, 0.00015, 20000000000 |

The exponent starts with a capital `E`, may have a sign, and has at most three digits. A lower-case `e` is not an exponent, so `1e3` is the number 1 followed by the name `e3`.

A number too large for a real raises the floating-point overflow error when BASIC reads it. A number too small to hold is read as 0.

### Errors in real arithmetic

BASIC checks every real operation:

| Problem | Error |
|---|---|
| A result too large to hold | 20, `Number too big` |
| Division by zero | 18, `Division by zero` |
| An operation with no meaning, such as converting a huge real to an integer | 55, `Invalid arithmetic operation` |

A result too small to hold becomes zero, or a value with fewer digits, without an error. Real arithmetic therefore never produces an infinity or a "not a number" value, except when such a value is read from memory with the `|` operator.

Negative zero exists. It arises, for example, from `-0.0` or `0*-1.5`. It equals zero in every comparison, and `PRINT` shows it as `-0`.

## Strings

A string is a sequence of 0 to 255 bytes. Any byte may appear in it, including 0 and 13. String variables have names that end in `$`, such as `name$`.

A string constant is written in double quotation marks. Two quotation marks inside it stand for one:

```basic
PRINT "She said ""hello"""
```

A string constant cannot continue onto the next line. A string with no closing quotation mark raises error 9, `Missing "`.

An operation whose result would be longer than 255 bytes raises error 19, `String too long`. [String functions](../library/03-string-functions.md) describes the operations on strings.

## Truth values

BASIC has no separate type for truth. A comparison returns an integer, which is -1 when it is true and 0 when it is false. `IF`, `UNTIL` and `WHILE` treat any integer other than 0 as true. A real condition is first truncated to an integer, so `IF 0.5 THEN` treats the condition as false, and a real outside the integer range raises error 55.

Because -1 has every bit set, the operators `AND`, `OR`, `EOR` and `NOT` work both as logical operators on truth values and as bitwise operators on integers.

### TRUE

```basic
TRUE
```

`TRUE` is the integer -1.

```basic
done% = TRUE
IF done% THEN PRINT "finished"
```

See also: [FALSE](#false), [NOT](05-expressions-and-operators.md#not).

### FALSE

```basic
FALSE
```

`FALSE` is the integer 0.

```basic
REPEAT
  x = RND(10)
UNTIL FALSE
```

This loop never ends, because its condition is never true.

See also: [TRUE](#true).

## Conversions

BASIC converts between integers and reals as needed:

- In an operation with one integer and one real, the integer becomes a real first.
- Storing a real in an integer variable, or passing it where an integer is needed, truncates it towards zero, so `A%=2.9` stores 2 and `A%=-2.9` stores -2. A real outside the integer range raises error 55, `Invalid arithmetic operation`.
- Storing an integer in a real variable converts it exactly.

BASIC never converts between numbers and strings automatically. Use `STR$` to make a string from a number and `VAL` to make a number from a string. A number where a string is needed raises error 6, `Type mismatch: string needed`. A string where a number is needed raises error 6, `Type mismatch: number needed`.

```basic
n% = 42
s$ = "Answer " + STR$ n%
v = VAL "3.25" * 2
```

## See also

- [Variables](03-variables.md), for how values are kept.
- [Expressions and operators](05-expressions-and-operators.md), for how values are combined.
- [Text output](../library/04-text-output.md), for how `PRINT` shows numbers.

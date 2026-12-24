# Expressions and operators

An expression computes a value from operands and operators. This chapter gives the order in which BASIC applies operators, and describes each operator. Functions such as `SIN` and `LEN` are described in the library reference: [arithmetic functions](../library/02-arithmetic-functions.md) and [string functions](../library/03-string-functions.md).

## Operands

An operand, also called a factor, is one of these:

- a number, a string constant, or a hexadecimal or binary number, as [values and types](02-values-and-types.md) describes;
- a variable, an array element or a pseudo-variable such as `TIME`;
- a function call, such as `SQR(2)`, `FNarea(3)` or `INKEY(0)`;
- an indirection, such as `?addr%` or `!p%`, as [memory and indirection](10-memory-and-indirection.md#indirection-operators) describes;
- an expression in brackets;
- a unary operator applied to an operand: `-x`, `+x`, `NOT x`.

A function whose argument is not in brackets takes a single operand as its argument. For example, `SQR 4*4` is `(SQR 4)*4`, which is 8, and `LEN a$+b$` is `(LEN a$)+b$`, which is a type error. Write `SQR(4*4)` and `LEN(a$+b$)` instead.

## Precedence

BASIC applies operators of a higher level before those of a lower level. Operators of the same level apply from left to right.

| Level | Operators |
|---|---|
| 1, highest | Operands, unary `-`, unary `+`, `NOT`, indirection |
| 2 | `^` |
| 3 | `*` `/` `DIV` `MOD` |
| 4 | `+` `-` |
| 5 | `=` `<>` `<` `>` `<=` `>=` `<<` `>>` `>>>` |
| 6 | `AND` |
| 7, lowest | `OR` `EOR` |

So `2+3*4^2` is 50, `a AND b=c` is `a AND (b=c)`, and `1 OR 2 AND 3` is `1 OR (2 AND 3)`, which is 3.

Bear these consequences in mind:

- Unary minus binds more tightly than `^`, so `-2^2` is `(-2)^2`, which is 4. Write `-(2^2)` for -4.
- `^` applies from left to right, so `2^3^2` is `(2^3)^2`, which is 64.
- The shifts share level 5 with the comparisons. `1+1<<2` is `(1+1)<<2`, which is 8.
- Operators of level 5 do not chain. In `1<x<5` the expression ends after `1<x`, and the statement then fails. Use `1<x AND x<5`, or brackets.
- `NOT` applies only to the operand that follows it: `NOT a=b` is `(NOT a)=b`. Write `NOT(a=b)`.

BASIC evaluates the left operand of an operator completely before the right one, and calls functions in the order they appear. `AND` and `OR` always evaluate both operands, and there is no short cut when the left one already decides the result.

## Arithmetic operators

| Operator | Meaning | Example | Value |
|---|---|---|---|
| `+` | Addition, or joining two strings | `7+2`, `"ab"+"cd"` | 9, `"abcd"` |
| `-` | Subtraction | `7-2` | 5 |
| `*` | Multiplication | `7*2` | 14 |
| `/` | Division, always giving a real | `7/2` | 3.5 |
| `^` | Raising to a power | `2^10`, `9^0.5` | 1024, 3 |
| `DIV` | Whole-number division | `7 DIV 2` | 3 |
| `MOD` | Remainder of whole-number division | `7 MOD 2` | 1 |
| unary `-` | Negation | `-x` | |
| unary `+` | No change | `+x` | |

- When both operands of `+`, `-` or `*` are integers, the result is an integer if it fits. Integer `+` and `-` wrap round at 32 bits, as [values and types](02-values-and-types.md#integer-overflow) describes. Integer `*` returns a real when the product does not fit.
- `/` and `^` always return a real.
- Division by zero raises error 18, `Division by zero`. A real result that is too large raises error 20, `Number too big`.
- `+` with one string and one number raises error 6.

### DIV

```basic
a DIV b
```

`DIV` divides two numbers as integers and returns the quotient, truncated towards zero. Both operands are converted to integers first, so `7.9 DIV 2` is 3. The result is an integer.

| Expression | Value |
|---|---|
| `7 DIV 2` | 3 |
| `-7 DIV 2` | -3 |
| `7 DIV -2` | -3 |

```basic
minutes% = seconds% DIV 60
```

Errors: 18, `Division by zero`, when the divisor, after conversion, is 0; 55, `Invalid arithmetic operation`, when an operand is a real outside the integer range.

See also: [MOD](#mod).

### MOD

```basic
a MOD b
```

`MOD` returns the remainder of the integer division of `a` by `b`. Both operands are converted to integers first. The remainder has the sign of `a`, so that `(a DIV b)*b + a MOD b` equals `a`.

| Expression | Value |
|---|---|
| `7 MOD 3` | 1 |
| `-7 MOD 3` | -1 |
| `7 MOD -3` | 1 |

Because the operands become integers, 0.5 becomes 0 and `3 MOD 0.5` raises `Division by zero`.

```basic
seconds% = total% MOD 60
IF n% MOD 2 = 0 THEN PRINT "even"
```

Errors: 18, `Division by zero`; 55, `Invalid arithmetic operation`.

At the start of an operand, `MOD` followed by an array is a different function, which returns the array's modulus. [Arrays](04-arrays.md#mod) describes it.

See also: [DIV](#div).

## Comparison operators

| Operator | True when |
|---|---|
| `=` | The operands are equal |
| `<>` | The operands are not equal |
| `<` | The left operand is less than the right |
| `>` | The left operand is greater than the right |
| `<=` | The left operand is less than or equal to the right |
| `>=` | The left operand is greater than or equal to the right |

A comparison returns `TRUE` (-1) or `FALSE` (0). Both operands must be numbers or both must be strings.

Strings are compared byte by byte, by character code. The first byte that differs decides the result, and a string that is the start of a longer one is less than it. Upper-case letters come before lower-case ones, so `"Z"<"a"` is `TRUE`.

Real numbers are compared exactly. Because a real may not hold a decimal fraction exactly, `0.1+0.2=0.3` can be `FALSE`. Compare reals with a tolerance, such as `ABS(a-b)<1E-9`.

```basic
IF age% >= 18 THEN PRINT "adult"
IF name$ = "" THEN PRINT "no name"
found% = (INSTR(text$, "x") > 0)
```

`=<`, `=>` and `><` are not operators.

## Shift operators

| Operator | Meaning | Example | Value |
|---|---|---|---|
| `<<` | Shift left | `1<<4` | 16 |
| `>>` | Shift right, copying the sign bit | `-16>>2` | -4 |
| `>>>` | Shift right, bringing in zeros | `-16>>>28` | 15 |

The operands are integers. Bits shifted out of the 32 are lost. The shifts are at level 5, the same as the comparisons, so use brackets when you combine them with other operators of that level: `(x<<2)=y`.

## Logical and bitwise operators

`AND`, `OR`, `EOR` and `NOT` work on the 32 bits of integers. Because `TRUE` is -1, with every bit set, and `FALSE` is 0, they also combine truth values. Real operands are converted to integers first.

### AND

```basic
a AND b
```

Each bit of the result is 1 when the bit is 1 in both operands.

```basic
PRINT 12 AND 10          : REM prints 8
IF x > 0 AND x < 10 THEN PRINT "in range"
low4% = value% AND &F
```

See also: [OR](#or), [EOR](#eor), [NOT](#not).

### OR

```basic
a OR b
```

Each bit of the result is 1 when the bit is 1 in either operand.

```basic
PRINT 12 OR 3            : REM prints 15
IF key$ = "Y" OR key$ = "y" THEN PROCyes
```

See also: [AND](#and), [EOR](#eor).

### EOR

```basic
a EOR b
```

Each bit of the result is 1 when the bit differs between the operands. This is the exclusive or.

```basic
PRINT 12 EOR 10          : REM prints 6
flag% = flag% EOR TRUE   : REM changes TRUE to FALSE and back
```

See also: [AND](#and), [OR](#or).

### NOT

```basic
NOT a
```

`NOT` inverts every bit of its operand. `NOT TRUE` is `FALSE`, `NOT FALSE` is `TRUE`, and `NOT 0` is -1. `NOT` applies only to the operand that follows it, so put a comparison in brackets: `NOT(a=b)`.

```basic
IF NOT EOF#file% THEN PROCread
PRINT NOT 5              : REM prints -6
```

See also: [AND](#and), [TRUE](02-values-and-types.md#true).

## String expressions

Apart from the comparisons, the only operator on strings is `+`, which joins them. A string expression's result must not be longer than 255 bytes, or BASIC raises error 19, `String too long`.

```basic
full$ = first$ + " " + last$
line$ = STRING$(20, "-")
```

[String functions](../library/03-string-functions.md) describes the functions that make and take apart strings.

## Evaluating text as an expression

`EVAL` evaluates a string as an expression while the program runs, so a program can compute a formula typed by its user. [String functions](../library/03-string-functions.md#eval) describes it.

## Errors in expressions

| Error | Cause |
|---|---|
| 6, `Type mismatch: number needed` | A string where a number is needed |
| 6, `Type mismatch: string needed` | A number where a string is needed |
| 18, `Division by zero` | Division by zero |
| 20, `Number too big` | A result too large |
| 26, `Unknown or missing variable` | A name that has no value, or a missing operand |
| 27, `Missing )` | A bracket not closed |
| 55, `Invalid arithmetic operation` | A real too large to convert to an integer, or an operation with no result |

## See also

- [Values and types](02-values-and-types.md), for the values that operators work on.
- [Arithmetic functions](../library/02-arithmetic-functions.md), for `SIN`, `SQR`, `INT` and the other numeric functions.
- [Memory and indirection](10-memory-and-indirection.md), for the indirection operators `?`, `!`, `|` and `$`.

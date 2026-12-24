# Expressions

Arithmetic and comparison in Tcl happen inside expressions. An expression is a string that the command [expr](#expr) evaluates. The commands [if](05-control-flow.md#if), [while](05-control-flow.md#while) and [for](05-control-flow.md#for) also take expressions as their conditions.

## The expr command

### expr

```tcl
expr arg ?arg ...?
```

Joins its arguments with spaces, evaluates the result as an expression, and returns its value.

```tcl
expr {3 + 4 * 2}          ;# 11
expr {(3 + 4) * 2}        ;# 14
expr {7 / 2}              ;# 3
expr {7 / 2.0}            ;# 3.5
expr {"abc" eq "abc"}     ;# 1
set r 2.0
expr {3.14159 * $r ** 2}  ;# 12.56636
```

Always put the expression in braces. Then `expr` itself substitutes the variables and commands, so a value is read as one operand even when it contains spaces or operators, and Tcl can compile the expression. Without braces, Tcl substitutes first and `expr` parses the result again, which is slower and can run code hidden in a value.

Errors: `divide by zero` (error code `ARITH DIVZERO`). `cannot use non-numeric string "x" as left operand of "+"` (error code `ARITH DOMAIN`). `missing operand at _@_` and similar messages for a malformed expression, with `_@_` marking where parsing stopped.

See also: [Math functions](../library/05-numbers.md#math-functions), [::tcl::mathop](../library/05-numbers.md#tclmathop).

## Operands

An operand is one of these:

| Operand | Example | Meaning |
|---|---|---|
| A number | `42`, `0x1F`, `3.5e2`, `1_000` | An integer or a floating-point value. See [Numbers](02-values.md#numbers). |
| A boolean word | `true`, `no` | Accepted where a boolean is wanted, such as an operand of `!` or `&&` |
| A variable | `$x`, `$a(i)`, `${name}` | The variable's value |
| A command | `[llength $l]` | The command's result |
| A quoted string | `"text $x"` | The string, after substitutions |
| A braced string | `{text}` | The string, with no substitution |
| A function call | `sin($x)`, `max(1,2,3)` | A math function's result |
| A parenthesised expression | `($a + 1)` | The value of the inner expression |

A string operand that is not a number can be used only with the string operators and functions. A bare word that is not a number, a boolean or a function name is an error: `invalid bareword "abc"`.

## Operators

The operators are listed from the highest precedence to the lowest. Operators in the same row have the same precedence, and group from left to right unless the table says otherwise.

| Operators | Kind | Meaning |
|---|---|---|
| `-` `+` `~` `!` | Unary | Negation, plus, bitwise not, logical not |
| `**` | Exponent | Raises to a power. Groups from right to left: `2**3**2` is `2**9`. |
| `*` `/` `%` | Multiplicative | Multiply, divide, remainder |
| `+` `-` | Additive | Add, subtract |
| `<<` `>>` | Shift | Shift left, shift right (arithmetic) |
| `<` `>` `<=` `>=` `lt` `gt` `le` `ge` | Relational | Numeric comparison, or string comparison when an operand is not a number. `lt` `gt` `le` `ge` always compare as strings. |
| `==` `!=` `eq` `ne` `in` `ni` | Equality | Equal, not equal. `eq` and `ne` always compare as strings. `in` and `ni` test whether the left value is, or is not, an element of the list on the right |
| `&` | Bitwise | Bitwise and |
| `^` | Bitwise | Bitwise exclusive or |
| `\|` | Bitwise | Bitwise or |
| `&&` | Logical | And. The right operand is evaluated only when the left is true. |
| `\|\|` | Logical | Or. The right operand is evaluated only when the left is false. |
| `?` `:` | Conditional | `a ? b : c` returns `b` when `a` is true, otherwise `c`. Only the chosen branch is evaluated. Groups from right to left. |

```tcl
expr {5 % 3}                  ;# 2
expr {-5 % 3}                 ;# 1
expr {1 << 10}                ;# 1024
expr {"b" in {a b c}}         ;# 1
expr {$n > 0 ? "positive" : "not positive"}
```

## Arithmetic rules

- If both operands of an arithmetic operator are integers, the result is an integer. If either is floating-point, the result is floating-point.
- Integer arithmetic is exact. Integers grow as needed, so overflow never happens.
- Integer division `/` rounds towards negative infinity, so `-7 / 2` is `-4`.
- The remainder `%` has the sign of the divisor, so that `(a / b) * b + a % b` equals `a`.
- `%`, the shifts and the bitwise operators take integers only.
- Floating-point overflow produces `Inf` or `-Inf`. An operation whose result is not a number, such as `sqrt(-1)`, is an error: `domain error: argument not in valid range`.
- An integer raised to a negative integer power gives an integer, which is 0 unless the base is 1 or -1. `0 ** -1` is an error: `exponentiation of zero by negative power`.

## String comparison

`==`, `!=`, `<`, `>`, `<=` and `>=` compare numerically when both operands are numbers, and as strings otherwise. `eq`, `ne`, `lt`, `gt`, `le` and `ge` always compare as strings, character by character by Unicode code point.

```tcl
expr {"10" == "10.0"}     ;# 1: both are numbers
expr {"10" eq "10.0"}     ;# 0: different strings
```

Use `eq` and `ne` for strings, so that a string that happens to look like a number is still compared as text.

## Comments

A `#` in an expression, outside a string or a braced word, starts a comment that runs to the end of the line.

```tcl
set area [expr {
    $width * $height   # in square OS units
}]
```

## Math functions

A function is called as `name(arg, arg, ...)`. The built-in functions are listed below, and each is described in [Numbers and mathematics](../library/05-numbers.md#math-functions).

| Group | Functions |
|---|---|
| Conversion | `abs` `bool` `double` `entier` `int` `isqrt` `round` `wide` `ceil` `floor` `trunc` |
| Powers and logarithms | `exp` `exp2` `expm1` `log` `log10` `log1p` `log2` `logb` `pow` `sqrt` `cbrt` `hypot` `ldexp` |
| Trigonometry | `sin` `cos` `tan` `asin` `acos` `atan` `atan2` `sinh` `cosh` `tanh` `asinh` `acosh` `atanh` |
| Arithmetic | `fmod` `remainder` `fma` `dim` `copysign` `nextafter` `max` `min` |
| Special functions | `erf` `erfc` `gamma` `lgamma` |
| Classification | `isfinite` `isinf` `isnan` `isnormal` `issubnormal` `isunordered` `signbit` |
| Random numbers | `rand` `srand` |

Each function is a command in the namespace `::tcl::mathfunc`. A program can add a function by defining a procedure there:

```tcl
proc ::tcl::mathfunc::sq {x} { expr {$x * $x} }
expr {sq(7)}      ;# 49
```

The operators are also commands, in `::tcl::mathop`, so `::tcl::mathop::+ 1 2 3` returns 6. See [::tcl::mathop](../library/05-numbers.md#tclmathop).

## See also

- [Values and types](02-values.md)
- [Control flow](05-control-flow.md)
- [Numbers and mathematics](../library/05-numbers.md)

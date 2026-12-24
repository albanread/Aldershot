# Expressions and operators

An expression computes a word. This chapter lists every operator, gives the order in which operators bind, and describes each operator, the conditional expression, `VALOF` and procedure calls.

## Precedence

The table lists the operators from the loosest binding to the tightest. Operators in the same row have the same precedence. All binary operators group from left to right, so `a - b - c` is `(a - b) - c`. The conditional groups from right to left.

| Level | Operators | Kind |
|---|---|---|
| 1 (loosest) | `c -> a, b` | Conditional |
| 2 | `OR` `XOR` `\|` `BOR` `BXOR` `EQV` `NEQV` | Logical and bitwise OR family |
| 3 | `AND` `&` `BAND` | Logical and bitwise AND family |
| 4 | `=` `~=` `<` `<=` `>` `>=` and `=.` `~=.` `<.` `<=.` `>.` `>=.` | Comparison |
| 5 | `<<` `>>` | Shift |
| 6 | `+` `-` `+.` `-.` | Addition |
| 7 | `*` `/` `REM` `*.` `/.` | Multiplication |
| 8 | `-` `~` `BNOT` `NOT` `!` `@` `%` `HD` `TL` `REST` `LEN` `FREEVEC` `FREELIST` | Prefix |
| 9 (tightest) | `f(...)` `v!i` `v%i` `v.%i` `w %% (s, n)` `x.name` `x OF name` `p.\|k\|` | Postfix |

Some consequences of the table:

- Comparisons bind more tightly than `&` and `|`, so `x > 0 & y > 0` means `(x > 0) & (y > 0)`. However, a bit test needs brackets. Write `(flags & 4) = 0`, because `flags & 4 = 0` means `flags & (4 = 0)`.
- Postfix operators bind more tightly than prefix ones, so `-v!1` is `-(v!1)` and `!p!1` is `!(p!1)`.
- The right-hand side of `!`, `%` and `.%` is a single prefix expression, so `v!i + 1` is `(v!i) + 1`, and `v!(i + 1)` needs its brackets.
- Comparisons do not chain. `a < b < c` compares the truth value of `a < b` with `c`. Write `a < b & b < c`.

Brackets `( )` group any expression.

## Evaluation

Operands are evaluated from left to right. Both operands of `AND`, `OR` and `XOR` are always evaluated, and there is no short cut. Therefore `p ~= 0 AND p!0 = 5` reads `p!0` even when `p` is 0, and faults. Use nested tests or the conditional operator instead:

```bcpl
IF p ~= 0 DO IF p!0 = 5 DO WRITES("found*N")
LET ok = p = 0 -> FALSE, p!0 = 5
```

## Arithmetic operators

### Addition

```bcpl
a + b
a - b
```

`+` adds and `-` subtracts. When both operands are known to be floats, the compiler uses floating-point instructions. Otherwise it uses 64-bit integer instructions, which wrap round on overflow.

### Multiplication

```bcpl
a * b
a / b
```

`*` multiplies and `/` divides. Integer division rounds towards zero. With two float operands they are floating-point operations, as for addition. Division by zero is not checked.

### REM

```bcpl
a REM b
```

`REM` returns the integer remainder of `a / b`, with the sign of `a`, so `7 REM 3` is 1 and `-7 REM 3` is -1. There is no floating-point remainder.

### Negation

```bcpl
-a
```

Prefix `-` negates an integer, or a float when the operand is known to be a float.

### Floating-point arithmetic

```bcpl
a +. b    a -. b    a *. b    a /. b
a +# b    a -# b    a *# b    a /# b
```

The dotted operators always perform floating-point arithmetic. The `#` forms are the same operators. An operand that is not known to be a float is converted from an integer to a float first, so `x *. 2` doubles `x`. See [floating-point numbers](02-values-and-types.md#floating-point-numbers).

```bcpl
LET START() BE $(
    FLET c = 37.0
    FLET f = c *. 9.0 /. 5.0 +. 32.0
    FWRITE(f); NEWLINE()         // 98.6
$)
```

## Comparison operators

### Comparison

```bcpl
a = b    a ~= b    a < b    a <= b    a > b    a >= b
```

Each comparison returns 1 when it is true and 0 when it is not. Integers compare as signed numbers. When both operands are known to be floats the comparison is a floating-point one.

`=` compares words, so two strings are equal only when they are the same string in memory. To compare the characters of two strings, use a loop, or `declaritive_is` from the [declaritive module](../riscos/04-declaritive.md#declaritive_is).

### Floating-point comparison

```bcpl
a =. b    a ~=. b    a <. b    a <=. b    a >. b    a >=. b
```

The dotted comparisons always compare as floats. Each also has a `#` form, such as `<#`. Every floating-point comparison that involves a NaN is false, and that includes `~=.`.

## Logical operators

### NOT

```bcpl
NOT a
```

`NOT` returns 1 when `a` is 0, and 0 otherwise. It is the operator for negating a truth value.

### AND

```bcpl
a AND b
```

`AND` returns 1 when both operands are non-zero, and 0 otherwise. Both operands are evaluated.

At the top level, the sequence `AND name(` continues a declaration of mutually recursive procedures (see [the AND chain](06-procedures-and-programs.md#the-and-chain)). An expression that needs `AND` followed by a call must put the call in brackets: `x AND (f(y))`.

### OR

```bcpl
a OR b
```

`OR` returns 1 when either operand is non-zero, and 0 otherwise. Both operands are evaluated. `OR` is only an operator. It is never the "else" of a conditional statement, as it was in some older BCPL.

### XOR

```bcpl
a XOR b
```

`XOR` returns 1 when exactly one operand is non-zero, and 0 otherwise.

### EQV

```bcpl
a EQV b
```

`EQV` returns 1 when the two words are equal and 0 when they differ. It is the same as `=` at the precedence of `OR`. It is not a bitwise operation in this compiler.

## Bitwise operators

### BAND

```bcpl
a BAND b
a & b
```

`BAND` and `&` return the bitwise AND of two words.

### BOR

```bcpl
a BOR b
a | b
```

`BOR` and `|` return the bitwise OR of two words.

### BXOR

```bcpl
a BXOR b
```

`BXOR` returns the bitwise exclusive OR of two words.

### NEQV

```bcpl
a NEQV b
```

`NEQV` is another name for `BXOR`.

### BNOT

```bcpl
BNOT a
~a
```

`BNOT` and `~` flip every bit of a word. `BNOT 0` is -1, and `BNOT 1` is -2, so do not use `BNOT` to negate a truth value. Use `NOT` instead.

### Shifts

```bcpl
a << n
a >> n
```

`<<` shifts left by `n` bits, filling with zeros. `>>` shifts right by `n` bits and copies the sign bit, so `-8 >> 1` is -4. A shift of 64 bits or more, or a negative shift, has no defined result. To shift a negative number right with zeros, mask it afterwards: `(a >> n) & mask`.

```bcpl
LET hi = (w >> 32) & #XFFFFFFFF
LET lo = w & #XFFFFFFFF
```

## Indirection and subscripts

These operators reach memory through an address. [Vectors and memory](07-vectors-and-memory.md) describes them fully.

| Form | Meaning |
|---|---|
| `!p` | The word at address `p` |
| `v!i` | Word `i` of the vector `v`: the word at `v + 8 * i` |
| `%p` | The byte at address `p`, from 0 to 255 |
| `v%i` | Byte `i` of `v`: the byte at `v + i`; for a string, its character `i` |
| `v.%i` | Float `i` of the float vector `v` |
| `w %% (s, n)` | The `n` bits of `w` that start at bit `s` |
| `@x` | The address of the local variable `x` |

All except `@x` can also be assigned to, as in `v!i := 0`.

## The conditional expression

### Conditional

```bcpl
condition -> value1, value2
```

The conditional evaluates `condition`. If it is non-zero, the result is `value1`, and otherwise it is `value2`. Only the chosen value is evaluated. Conditionals nest to the right, so a chain reads as a sequence of tests:

```bcpl
LET sign(n) = n < 0 -> -1, n > 0 -> 1, 0
LET name(w) = w = 0 -> "fib", w = 1 -> "sieve", "dict"
```

A conditional may appear as an argument. In `f(a -> b, c)` the comma after `b` belongs to the conditional.

## VALOF

### VALOF

```bcpl
VALOF statement
VALOF AS Type statement
```

`VALOF` turns a statement, usually a block, into an expression. The statement runs until a `RESULTIS` inside it, whose value becomes the value of the `VALOF`. If the statement finishes without a `RESULTIS`, the value is 0.

```bcpl
LET digits(n) = VALOF $(
    LET count = 1
    WHILE n >= 10 DO $( n := n / 10; count := count + 1 $)
    RESULTIS count
$)
```

`RESULTIS` belongs to the innermost `VALOF` that contains it. An optional `AS Type` after `VALOF` is read and ignored.

### FVALOF

`FVALOF` is another spelling of `VALOF`, kept for programs that mark float results. It behaves exactly as `VALOF` does.

### RESULTIS

See [RESULTIS](05-statements.md#resultis).

## Procedure calls

### Calls

```bcpl
name(argument, ...)
name()
```

A call runs a function or routine and returns its result. A routine's result is 0. The arguments are evaluated from left to right and passed as words. The callee must be named directly: a procedure cannot be called through a variable that holds its address. Pass exactly as many arguments as the procedure has parameters. See [procedures and programs](06-procedures-and-programs.md).

## Constants in expressions

### TRUE

`TRUE` is the integer 1.

### FALSE

`FALSE` is the integer 0.

The other constants are numbers, characters, strings and `?`, described in [lexical elements](01-lexical-elements.md).

## Constructors

These keywords make values. Each is described in its own chapter.

| Constructor | Makes | Chapter |
|---|---|---|
| `VEC n`, `VEC [a, b]`, `VEC(a, b)` | A vector of words | [Vectors and memory](07-vectors-and-memory.md#vec) |
| `FVEC n`, `FVEC [a, b]` | A vector of floats | [Vectors and memory](07-vectors-and-memory.md#fvec) |
| `TABLE(a, b, ...)`, `FTABLE(...)` | A vector with given contents | [Vectors and memory](07-vectors-and-memory.md#table) |
| `LIST(a, b, ...)`, `MANIFESTLIST(...)` | A list | [Lists](09-lists.md#list) |
| `PAIR`, `FPAIR`, `QUAD`, `FQUAD`, `OCT`, `FOCT` | A pack | [Packs](10-packs.md) |

## See also

- [Statements](05-statements.md)
- [Values and types](02-values-and-types.md)
- [Keywords and tokens](../appendix/04-keywords-and-tokens.md)

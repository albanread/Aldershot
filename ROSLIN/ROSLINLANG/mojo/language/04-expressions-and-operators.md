# Expressions and operators

An expression computes a value. It consists of literals, names and calls, and the operators that combine them. This chapter lists the operators, their precedence and the special methods that define them for each type.

## Precedence

When an expression has several operators, those higher in this table bind more tightly. Operators on one row have the same precedence and group from left to right, except `**`, which groups from right to left. Parentheses override the table.

| Level | Operators | Meaning |
|---|---|---|
| 1 (highest) | `(...)`, `x[i]`, `x[a:b]`, `x.name`, `f(...)`, `x^` | Grouping, subscript, slice, field or method, call, transfer |
| 2 | `**` | Power |
| 3 | `+x`, `-x`, `~x` | Unary plus, minus, bitwise not |
| 4 | `*`, `@`, `/`, `//`, `%` | Multiply, matrix multiply, divide, floor divide, remainder |
| 5 | `+`, `-` | Add, subtract |
| 6 | `<<`, `>>` | Shift left, shift right |
| 7 | `&` | Bitwise and |
| 8 | `^` | Bitwise exclusive or |
| 9 | `\|` | Bitwise or |
| 10 | `==`, `!=`, `<`, `<=`, `>`, `>=`, `is`, `is not`, `in`, `not in` | Comparisons and tests |
| 11 | `not x` | Logical not |
| 12 | `and` | Logical and |
| 13 | `or` | Logical or |
| 14 | `a if c else b` | Conditional expression |
| 15 (lowest) | `name := x` | Assignment expression |

For example, `1 + 2 * 3` is 7, `-2 ** 2` is -4, and `a & 0xFF == 0` means `(a & 0xFF) == 0`, because the bitwise operators bind more tightly than the comparisons. The riscos package still writes the parentheses in its flag tests, such as `(flags & IF_SELECTED) != 0`, because they make the intent plain.

## Arithmetic operators

### Addition

```
a + b
+a
```

Adds two numbers, or joins two strings or two lists. `+a` is `a` unchanged. Defined by `__add__` and `__pos__`.

See also: [Subtraction](#subtraction).

### Subtraction

```
a - b
-a
```

Subtracts, or negates. Defined by `__sub__` and `__neg__`.

See also: [Addition](#addition), [Multiplication](#multiplication).

### Multiplication

```
a * b
```

Multiplies two numbers. Multiplying a `String` or `List` by an `Int` repeats it: `String("ab") * 3` is `"ababab"`. Defined by `__mul__`.

See also: [Subtraction](#subtraction), [Division](#division).

### Division

```
a / b
```

Divides. Between floating-point numbers the result is the quotient. Between two integers of one type the result is an integer of that type, rounded towards zero, so `7 / 2` is 3. Convert to `Float64` first for a fractional result. Defined by `__truediv__`.

See also: [Multiplication](#multiplication), [Remainder](#remainder).

### Floor division

```
a // b
```

Divides and rounds down, towards minus infinity: `7 // 2` is 3 and `-7 // 2` is -4. An integer floor division by zero gives 0. Defined by `__floordiv__`.

### Remainder

```
a % b
```

The remainder after `//`. Its sign is that of `b`: `-7 % 2` is 1 and `7 % -2` is -1. An integer remainder by zero gives 0. Defined by `__mod__`. The function [`divmod`](../library/01-built-in-functions.md#divmod) returns both results together.

See also: [Division](#division), [Power](#power).

### Power

```
a ** b
```

Raises `a` to the power `b`. It groups from right to left: `2 ** 3 ** 2` is `2 ** 9`. Defined by `__pow__`. The function [`pow`](../library/01-built-in-functions.md#pow) does the same.

See also: [Remainder](#remainder).

### Matrix multiplication

```
a @ b
```

Matrix multiplication. The language reserves the operator for types that define `__matmul__`. The numeric types do not define it.

## Bitwise operators

These work on the integer types and on `Bool`.

| Operator | Meaning | Special method | Example |
|---|---|---|---|
| `a & b` | And: bits set in both | `__and__` | `0b1100 & 0b1010` is `0b1000` |
| `a \| b` | Or: bits set in either | `__or__` | `0b1100 \| 0b1010` is `0b1110` |
| `a ^ b` | Exclusive or: bits set in one only | `__xor__` | `0b1100 ^ 0b1010` is `0b0110` |
| `~a` | Not: every bit inverted | `__invert__` | `~0` is -1 |
| `a << n` | Shift left by `n` bits | `__lshift__` | `1 << 4` is 16 |
| `a >> n` | Shift right by `n` bits | `__rshift__` | `256 >> 4` is 16 |

A right shift of a signed integer copies the sign bit in, so `-16 >> 2` is -4. A right shift of an unsigned integer shifts in zeros.

RISC OS packs several values into one word, and the riscos package separates them with these operators. For example, a file's type is bits 8 to 19 of its load address when the top twelve bits are set:

```mojo
def file_type_of(load: Int) -> Int:
    if (load >> 20) & 0xFFF == 0xFFF:
        return (load >> 8) & 0xFFF
    return -1
```

## Comparison operators

| Operator | True when | Special method |
|---|---|---|
| `a == b` | `a` equals `b` | `__eq__` |
| `a != b` | `a` does not equal `b` | `__ne__` |
| `a < b` | `a` is less than `b` | `__lt__` |
| `a <= b` | `a` is less than or equal to `b` | `__le__` |
| `a > b` | `a` is greater than `b` | `__gt__` |
| `a >= b` | `a` is greater than or equal to `b` | `__ge__` |

Each returns a `Bool`. Comparisons can be chained: `0 <= x < width` means `0 <= x and x < width`, with `x` evaluated once.

Strings compare by their bytes, so `"Apple" < "apple"` because `A` (65) comes before `a` (97). A struct can be compared once it defines the methods, which the traits `Equatable` and `Comparable` describe. See [standard traits](../library/07-traits.md).

### is

```
a is b
a is not b
```

Tests identity rather than equality. Its main use is with `None`: `opt is None` is true when an `Optional` holds no value, and `opt is not None` when it holds one. Defined by `__is__` and `__isnot__`.

See also: [in](#in).

### in

```
x in collection
x not in collection
```

Tests whether a collection contains a value: an element of a `List` or `Set`, a key of a `Dict`, or a substring of a `String`. Defined by `__contains__`.

```mojo
def main():
    var types: List[Int] = [0xFFF, 0xFEB, 0xA6E]
    var name = String("Hello, World")
    print(0xA6E in types, "World" in name, 5 not in types)
```

See also: [is](#is).

## Logical operators

### and

```
a and b
```

True when both are true. `b` is evaluated only when `a` is true.

See also: [or](#or).

### or

```
a or b
```

True when either is true. `b` is evaluated only when `a` is false.

See also: [and](#and), [not](#not).

### not

```
not a
```

True when `a` is false.

The operands of `and`, `or` and `not` must be `Bool` or a type that converts to `Bool` (one that conforms to `Boolable`). The result is a `Bool`.

See also: [or](#or).

## Conditional expression

```
value_if_true if condition else value_if_false
```

Returns one of two values. Only the chosen one is evaluated. Both must have the same type, or types that convert to one type.

```mojo
def collatz_step(n: Int) -> Int:
    return n // 2 if n % 2 == 0 else 3 * n + 1
```

## Subscripts and slices

```
x[i]
x[start:end]
x[start:end:step]
s[byte=start:end]
```

`x[i]` reads element `i` of a list, a tuple or a SIMD vector, or the value for key `i` of a dictionary. Indexes count from 0. A `List` or a `String` has no negative indexes. `xs[-1]` with a literal index causes the compile-time error `negative indexing is not supported`, and a negative index held in a variable is out of bounds. Write `xs[len(xs) - 1]` for the last element. Defined by `__getitem__`, and by `__setitem__` when the subscript is assigned to.

A slice `x[start:end]` names the elements from `start` up to but not including `end`. Either end may be omitted. A slice of a `List` is a `Span`, a view of the list's elements that does not copy them. See [Span](../library/05-memory-and-pointers.md#span).

A `String` cannot be indexed by a plain number, because a position in UTF-8 text is not a character. The byte slice `s[byte=start:end]` names bytes `start` up to `end`, and returns a view. Convert it to a `String` with `String(s[byte=0:5])`.

A slice keeps its source in use. Passing a slice and its source to one call where either could be changed causes the error `aliasing values passed mutably`. Assign the slice to a variable first.

## Calls

```
f(arguments)
object.method(arguments)
f[parameters](arguments)
```

A call runs a function or a method. Arguments are passed by position, or by keyword as `name=value`. Square brackets before the parentheses contain compile-time parameters. See [functions](06-functions.md) and [compile-time programming](11-compile-time-programming.md).

A call to a function that can raise an error must be inside a `try` block or a function declared `raises`. Otherwise the compiler reports `cannot call function that may raise in a context that cannot raise`. See [errors](09-errors.md).

## Transfer

```
name^
```

The transfer operator moves the value out of a variable into the place that receives it, such as another variable, an argument or a returned value. The variable cannot be read afterwards. See [ownership and lifetimes](08-ownership-and-lifetimes.md#transfer).

## Assignment expression

```
name := expression
```

Assigns a value to a name and has that value itself, so it can appear inside a condition. The compiler warns that the implicit declaration is deprecated unless the name has been declared with `var` first.

```mojo
def main():
    var xs: List[Int] = [4, 8, 15]
    var n: Int
    if (n := len(xs)) > 2:
        print("long list of", n)
```

## Lambda

```
lambda (name: Type, ...) -> Type: expression
```

Creates a small anonymous function. The arguments must be in parentheses, with types. The older form without parentheses causes the error `unparenthesized lambda arguments are not supported`.

```mojo
def main():
    var triple = lambda (x: Int) -> Int: x * 3
    print(triple(14))
```

See [functions as values](06-functions.md#functions-as-values).

## See also

- [Statements](05-statements.md)
- [Special methods](07-structs-and-traits.md#special-methods)
- [Numbers and mathematics](../library/02-numbers-and-mathematics.md)

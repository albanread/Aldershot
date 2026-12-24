# Operators

This chapter describes every operator of LuaJIT on ROSLIN. It covers the operators of Lua 5.1 and the operators that LuaJIT 2.1 takes from LuaJIT 3.0: the bitwise operators, the customary spellings `!`, `&&`, `||` and `!=`, the conditional operator `?:`, the nil-coalescing operator `??` and safe navigation `?.`.

## Precedence

The table lists the operators from the tightest binding to the loosest. Operators in one row have the same precedence.

| Level | Operators | Grouping |
|---|---|---|
| 1 | `^` | right to left |
| 2 | `not` `!` `#` `-` `~` (unary) | |
| 3 | `*` `/` `%` | left to right |
| 4 | `+` `-` | left to right |
| 5 | `..` | right to left |
| 6 | `<<` `>>` `~>>` | left to right |
| 7 | `&` | left to right |
| 8 | `~` (binary) | left to right |
| 9 | `\|` | left to right |
| 10 | `<` `>` `<=` `>=` `==` `~=` `!=` | left to right |
| 11 | `and` `&&` | left to right |
| 12 | `or` `\|\|` `??` | left to right |
| 13 | `? :` | right to left |

Parentheses change the order. Some consequences of the table:

- `-2 ^ 2` is `-(2 ^ 2)`, which is -4, because `^` binds tighter than unary minus. `2 ^ -1` is 0.5.
- `2 ^ 3 ^ 2` is `2 ^ 9`, which is 512.
- `1 + 2 .. 3` is `"33"`, because `+` binds tighter than `..`.
- `x & 1 == 0` is `(x & 1) == 0`, because the bitwise operators bind tighter than the comparisons, unlike in C.
- `a or b ?? c` is `(a or b) ?? c`, because `or` and `??` share a level and group from the left.

```lua
print(-2 ^ 2, 2 ^ 3 ^ 2, 1 + 2 .. 3, 6 & 1 == 0)   --> -4  512  33  true
```

## Arithmetic operators

The arithmetic operators work on numbers. A string operand is converted to a number first, and a string that is not a number is an error. Any other operand needs a metamethod, or it is an error such as `attempt to perform arithmetic on local 'x' (a nil value)`.

When both operands are 64-bit integer [cdata](02-types-and-values.md#cdata), or one is 64-bit and the other a Lua number, the arithmetic is done on 64-bit integers.

### Addition

```lua
a + b
```

The sum of `a` and `b`. The metamethod is `__add`.

### Subtraction

```lua
a - b
```

The difference of `a` and `b`. The metamethod is `__sub`.

### Multiplication

```lua
a * b
```

The product of `a` and `b`. The metamethod is `__mul`.

### Division

```lua
a / b
```

The quotient of `a` and `b`, as a floating-point number. `7 / 2` is 3.5. Division by zero gives `inf`, `-inf` or `nan`, not an error. The metamethod is `__div`. LuaJIT has no floor division operator `//`, so use `math.floor(a / b)` instead.

### Modulo

```lua
a % b
```

The remainder after floor division, `a - math.floor(a / b) * b`. The result has the sign of `b`: `5 % 3` is 2, `-5 % 3` is 1 and `5 % -3` is -1. `math.fmod` returns the remainder with the sign of `a` instead. The metamethod is `__mod`.

### Exponentiation

```lua
a ^ b
```

`a` raised to the power `b`. Any real power is allowed, so `2 ^ 0.5` is the square root of 2. The metamethod is `__pow`.

### Negation

```lua
-a
```

The negative of `a`. The metamethod is `__unm`.

```lua
print(7 / 2, 7 % 3, -7 % 3, 2 ^ 10, -(-3))   --> 3.5  1  2  1024  3
```

See also: [the math library](../library/05-math.md), [metatables](08-metatables.md).

## Bitwise operators

The bitwise operators work on 32-bit integers. Each operand must be a number or a 64-bit integer cdata. A string operand is an error, and there are no metamethods for these operators.

A Lua number is converted to a signed 32-bit integer first, as `bit.tobit` does. It is rounded to the nearest whole number, with halves rounded to even, and taken modulo 2^32. The result is a signed 32-bit number from -2147483648 to 2147483647. When either operand is a 64-bit integer cdata, the operation is done on 64 bits and the result is a cdata.

| Operator | Name | Example | Result |
|---|---|---|---|
| `a & b` | and | `5 & 3` | 1 |
| `a \| b` | or | `5 \| 3` | 7 |
| `a ~ b` | exclusive or | `5 ~ 3` | 6 |
| `~a` | not | `~0` | -1 |
| `a << n` | shift left | `1 << 4` | 16 |
| `a >> n` | logical shift right | `-16 >> 2` | 1073741820 |
| `a ~>> n` | arithmetic shift right | `-16 ~>> 2` | -4 |

### Bitwise and

```lua
a & b
```

Each bit of the result is 1 where both operands have a 1.

### Bitwise or

```lua
a | b
```

Each bit of the result is 1 where either operand has a 1.

### Bitwise exclusive or

```lua
a ~ b
```

Each bit of the result is 1 where exactly one operand has a 1.

### Bitwise not

```lua
~a
```

Each bit of `a` inverted. `~a` is `-a - 1`.

### Shift left

```lua
a << n
```

`a` shifted left by `n` places, with zeros shifted in. Only the low 5 bits of `n` are used (the low 6 bits for a 64-bit operand), so `1 << 33` is 2.

### Logical shift right

```lua
a >> n
```

`a` shifted right by `n` places, with zeros shifted in at the top.

### Arithmetic shift right

```lua
a ~>> n
```

`a` shifted right by `n` places, with copies of the sign bit shifted in, so a negative number stays negative.

```lua
print(0xFF & 0x0F, 0xF0 | 0x0F, 1 << 31, 2^32 | 0, 3.7 & 7)
--> 15  255  -2147483648  0  4
print(1LL << 40, -1LL >> 60, ~0ULL)
--> 1099511627776LL  15LL  18446744073709551615ULL
```

The [bit library](../library/11-bit.md) provides the same operations as functions, and adds rotations, byte swapping and conversion to hexadecimal.

## Relational operators

The relational operators compare two values and return `true` or `false`.

### Equal

```lua
a == b
```

True when `a` and `b` are equal by the rules in [types and values](02-types-and-values.md#equality). Values of different types are not equal, so `1 == "1"` is false. For two tables or two userdata that are not the same object, Lua tries the `__eq` metamethod, which both must share.

### Not equal

```lua
a ~= b
a != b
```

The opposite of `==`. The two spellings are the same operator.

### Less than

```lua
a < b
```

Numbers are compared by value. Strings are compared byte by byte, so `"Z" < "a"` and `"10" < "9"`. Comparing a number with a string, or values of any other types, needs an `__lt` metamethod shared by both operands, or it is an error such as `attempt to compare number with string`.

### Greater than

```lua
a > b
```

The same as `b < a`.

### Less than or equal

```lua
a <= b
```

Numbers and strings are compared as for `<`. Other values use the `__le` metamethod, or, without one, `not (b < a)` with `__lt`.

### Greater than or equal

```lua
a >= b
```

The same as `b <= a`.

```lua
print(1 < 2, "a" < "b", "10" < "9", 3 >= 3, 1 == 1.0)   --> true  true  true  true  true
```

## Logical operators

The logical operators treat `nil` and `false` as false and every other value as true. `and` and `or` evaluate their second operand only when they need it, and they return one of their operands, not necessarily a boolean.

### and

```lua
a and b
a && b
```

`a` if `a` is false or `nil`, otherwise `b`.

### or

```lua
a or b
a || b
```

`a` if `a` is neither false nor `nil`, otherwise `b`.

### not

```lua
not a
!a
```

`true` if `a` is false or `nil`, otherwise `false`.

```lua
print(nil and 1, 2 and 3, false or "x", 4 || 5, not 0, !nil)
--> nil  3  x  4  false  true
```

A common idiom is `x = x or default`, which gives `x` a value when it is `nil`. It also replaces `false`, so use `??` when `false` must be kept.

## Nil-coalescing operator

```lua
a ?? b
```

`a` if `a` is not `nil`, otherwise `b`. Unlike `or`, it keeps `false`. `b` is evaluated only when `a` is `nil`. It has the same precedence as `or`.

```lua
local opts = { verbose = false }
print(opts.verbose ?? true, opts.colour ?? "red", nil ?? false ?? 3)
--> false  red  false
```

## Conditional operator

```lua
cond ? a : b
```

`a` if `cond` is true, otherwise `b`. Only the chosen operand is evaluated. The operator has the lowest precedence of all and groups from the right, so `x ? 1 : y ? 2 : 3` is `x ? 1 : (y ? 2 : 3)`.

Each operand gives one value. In the middle operand a method call written with `:` is not allowed, because the colon would be read as the end of the operand. Put the call in parentheses instead.

```lua
local n = 15
print(n % 15 == 0 ? "FizzBuzz" : n % 3 == 0 ? "Fizz" : n)    --> FizzBuzz
local s = "abc"
print(#s > 2 ? (s:upper()) : s)                              --> ABC
```

## Safe navigation operator

```lua
exp?.name
exp?.[key]
exp?.(args)
exp?.:method(args)
obj:method?.(args)
```

`?.` tests the value before it. When the value is `nil`, the step after it is skipped and the whole expression is `nil`. Otherwise the step (a field, an index, a call or a method call) is performed as usual.

| Expression | When the tested value is `nil` | Otherwise |
|---|---|---|
| `t?.name` | `nil` | `t.name` |
| `t?.[k]` | `nil` | `t[k]` |
| `f?.(x)` | `nil`, and `x` is not evaluated | `f(x)` |
| `obj?.:m(x)` | `nil` | `obj:m(x)` |
| `obj:m?.(x)` | `nil`, because the method `obj.m` does not exist | `obj:m(x)` |

Each `?.` guards one step. When the tested value is `nil`, the steps that follow it in the same chain are skipped too, so `t?.a.b` is `nil` when `t` is `nil`. LuaJIT itself raises an error when the last step is a plain field or index, so write `t?.a?.b` in code that must also run there. When `t` is a table without an `a`, `t?.a.b` is an error in both.

```lua
local config = { window = { title = "Main" } }
print(config?.window?.title, config?.menu?.title)     --> Main  nil
local s = "text"
print(s:upper?.(), s:nosuch?.())                       --> TEXT  nil
```

Safe navigation can also be used on the left of an assignment, `t?.x = 1`, which assigns only when `t` is not `nil`. It cannot be used in a multiple assignment.

## Concatenation operator

```lua
a .. b
```

A new string made of `a` followed by `b`. Numbers are converted to strings as `tostring` does. Any other operand needs a `__concat` metamethod, or it is an error such as `attempt to concatenate global 'x' (a nil value)`. The operator groups from the right.

Write a space between a number and `..`, because `1..2` is a malformed number, but `1 .. 2` is `"12"`.

```lua
print("v" .. 1.5, 1 .. 2, "a" .. "b" .. "c")   --> v1.5  12  abc
```

To join many pieces, collect them in a table and use `table.concat`, or a [string buffer](../library/14-string-buffer.md), because each `..` creates a new string.

## Length operator

```lua
#a
```

- For a string, the number of bytes.
- For a table, a border: a key `n` such that `t[n]` is not `nil` and `t[n + 1]` is `nil`, or 0 when `t[1]` is `nil`. For a sequence, a table whose positive keys are exactly 1 to `n`, it is `n`. For a table with holes, any border may be returned.
- For a userdata or cdata, its `__len` metamethod.

LuaJIT does not call `__len` for tables.

```lua
print(#"hello", #{ 1, 2, 3 }, #{})   --> 5  3  0
```

See also: [expressions](04-expressions.md), [metatables](08-metatables.md), [compound assignment](06-statements.md#compound-assignment).

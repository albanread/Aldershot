# Operators

This chapter lists Elixir's operators, what each does, and the order in which they bind. Most operators are functions of `Kernel`, imported into every module.

## Arithmetic

| Operator | Meaning |
|---|---|
| `+`, `-`, `*` | Add, subtract, multiply |
| `/` | Divide, always returning a float |
| `**` | Raise to a power; an integer for integers with a non-negative exponent |
| `-x`, `+x` | Negate |
| `div(a, b)`, `rem(a, b)` | Integer division towards zero, and its remainder |

Integer division and remainder are the functions `div/2` and `rem/2`. Division by zero raises `ArithmeticError`.

## Comparison

| Operator | Meaning |
|---|---|
| `==`, `!=` | Equal, not equal; `1 == 1.0` |
| `===`, `!==` | Exactly equal, exactly not equal; `1 !== 1.0` |
| `<`, `>`, `<=`, `>=` | Order, for any two values |

## Boolean

| Operator | Takes | Meaning |
|---|---|---|
| `and`, `or` | A boolean on the left | And, or, short-circuit |
| `not` | A boolean | Not |
| `&&`, `\|\|` | Anything | And, or, short-circuit; `false` and `nil` are false |
| `!` | Anything | Not, on truthiness |

## Lists, strings and membership

| Operator | Meaning |
|---|---|
| `++` | Joins two lists, copying the left |
| `--` | Removes the first occurrence of each right element from the left list |
| `<>` | Joins two binaries |
| `in`, `not in` | Whether an element is in an enumerable: `x in [1, 2]`, `x in 1..10` |
| `..`, `..//` | A range, with a step |

## Others

| Operator | Meaning |
|---|---|
| `=` | Match |
| `^` | Pin, in a pattern |
| `\|>` | Pipe: `a \|> f(b)` is `f(a, b)` |
| `&` | Capture: `&String.upcase/1`, `&(&1 * 2)` |
| `\|` | Cons in a list `[h \| t]`; update in a map `%{m \| k: v}` |
| `::` | A binary segment's type; a type in a typespec |
| `@` | A module attribute |
| `.` | A remote call `Mod.f()`; a map key `m.key`; an anonymous call `f.()` |
| `<-` | A generator in `for`, a clause in `with` |
| `\\` | A default argument: `def f(x \\ 0)` |
| `when` | A guard |
| `->` | A clause |

## The pipe

```elixir
"  Hello, World  "
|> String.trim()
|> String.downcase()
|> String.split(", ")
# ["hello", "world"]
```

`|>` passes the value on its left as the first argument of the call on its right. The right side must be a call with parentheses. To pass the value elsewhere, use `then/2`:

```elixir
5 |> then(&Enum.take([1, 2, 3, 4, 5, 6], &1))
```

## Bitwise

`import Bitwise` provides `band/2`, `bor/2`, `bxor/2`, `bnot/1`, `bsl/2` and `bsr/2`, and the operators `&&&`, `|||`, `~~~`, `<<<` and `>>>`.

## Precedence

From the tightest binding to the loosest:

| Operators | Associativity |
|---|---|
| `@` | Unary |
| `.` | Left |
| `+`, `-`, `!`, `^`, `not` (unary) | Unary |
| `**` | Left |
| `*`, `/` | Left |
| `+`, `-` | Left |
| `++`, `--`, `+++`, `---`, `..`, `<>` | Right |
| `in`, `not in` | Left |
| `\|>`, `<<<`, `>>>`, `<<~`, `~>>`, `<~`, `~>`, `<~>` | Left |
| `<`, `>`, `<=`, `>=` | Left |
| `==`, `!=`, `=~`, `===`, `!==` | Left |
| `&&`, `&&&`, `and` | Left |
| `\|\|`, `\|\|\|`, `or` | Left |
| `=` | Right |
| `&` | Unary |
| `=>` | Right |
| `\|` | Right |
| `::` | Right |
| `when` | Right |
| `<-`, `\\` | Left |

Operators such as `<~` and `~>` have no built-in meaning, but a library may define them.

## Defining operators

A module can define a function named by one of the operators that have no built-in meaning, and import it:

```elixir
defmodule Vec do
  def a <~> b, do: Enum.zip_with(a, b, &+/2)
end

import Vec
[1, 2] <~> [10, 20]     # [11, 22]
```

## See also

- [Basic types](02-basic-types.md)
- [Reserved words and operators](../appendix/03-reserved-words-and-operators.md)

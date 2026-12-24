# Expressions and operators

Gleam is made of expressions: every piece of code has a value. This chapter describes blocks, the pipe, the operators, and the order in which operators bind.

## Blocks

A block is a sequence of expressions in braces. Its value is the value of the last one. Variables bound inside a block are not visible outside it:

```gleam
let area = {
  let w = 3
  let h = 4
  w * h
}
```

A function's body is a block. Braces also group an expression, where other languages use parentheses:

```gleam
let x = { 1 + 2 } * 3     // 9
```

## Calls

```gleam
area(shape)
list.map(numbers, double)
string.replace(in: text, each: "a", with: "b")
```

Arguments are evaluated before the call, from left to right. A call can name its arguments by their labels, in any order; see [Functions](04-functions.md#labelled-arguments).

## The pipe

`a |> f(b)` passes `a` as the first argument of `f`, so it is the same as `f(a, b)`. A chain of pipes reads in the order the work is done:

```gleam
"  Hello, World  "
|> string.trim
|> string.lowercase
|> string.split(", ")
// ["hello", "world"]
```

`a |> f` with a bare function name calls `f(a)`. To pass the value as an argument other than the first, use a function capture with `_`:

```gleam
2 |> int.subtract(10, _)    // int.subtract(10, 2): 8
```

## Arithmetic

| Int | Float | Meaning |
|---|---|---|
| `a + b` | `a +. b` | Add |
| `a - b` | `a -. b` | Subtract |
| `a * b` | `a *. b` | Multiply |
| `a / b` | `a /. b` | Divide; Int division rounds towards zero |
| `a % b` | | Remainder, with the sign of `a` |
| `-a` | `float.negate(a)`, or `0.0 -. a` | Negate; unary `-` takes an Int, and a float literal can be written negative, as `-1.5` |

Division or remainder by zero gives zero. Ints and floats are not mixed in one operation.

## Comparison

| Int | Float | Meaning |
|---|---|---|
| `<`, `>` | `<.`, `>.` | Less, greater |
| `<=`, `>=` | `<=.`, `>=.` | Less or equal, greater or equal |
| `==`, `!=` | `==`, `!=` | Equal, not equal; for any type |

Comparisons cannot be chained, so `a < b < c` is an error. Write `a < b && b < c`.

## Bool operators

| Operator | Meaning |
|---|---|
| `a && b` | And; `b` is evaluated only if `a` is `True` |
| `a \|\| b` | Or; `b` is evaluated only if `a` is `False` |
| `!a` | Not |

## Strings

`a <> b` joins two strings. It is the only string operator. `string.concat` and `string.join` join a list of them, and a `StringTree` builds a long text without copying. See [Bit arrays and trees](../library/07-bit-arrays-and-trees.md#gleamstring_tree).

## Field and element access

| Form | Value |
|---|---|
| `record.field` | A field of a custom type's value, when every variant has it |
| `tuple.0`, `tuple.1` | A tuple's element, from 0 |
| `module.name` | A public function, constant or constructor of an imported module |

## Lists and tuples

```gleam
[1, 2, 3]
[0, ..rest]
#(name, age)
```

## Anonymous functions and captures

```gleam
fn(x) { x * 2 }
int.add(1, _)            // fn(x) { int.add(1, x) }
```

See [Functions](04-functions.md#anonymous-functions).

## case

`case` chooses between patterns, and is Gleam's only way to make a choice. See [Case and patterns](05-case-and-patterns.md).

## Precedence

From the tightest binding to the loosest:

| Operators |
|---|
| Unary `!`, unary `-` |
| `*`, `/`, `%`, `*.`, `/.` |
| `+`, `-`, `+.`, `-.` |
| `\|>` |
| `<>` |
| `<`, `>`, `<=`, `>=`, `<.`, `>.`, `<=.`, `>=.` |
| `==`, `!=` |
| `&&` |
| `\|\|` |

The pipe binds more tightly than `<>` and the comparisons, so `"a" <> x |> string.trim` trims `x` alone, and `xs |> list.length == 3` compares the length.

Field access, calls and tuple indexes bind more tightly than any operator. Use a block, `{ ... }`, to group.

```gleam
1 + 2 * 3            // 7
{ 1 + 2 } * 3        // 9
"n = " <> int.to_string(n + 1)
x > 0 && x < 10
```

## See also

- [Functions](04-functions.md)
- [Case and patterns](05-case-and-patterns.md)

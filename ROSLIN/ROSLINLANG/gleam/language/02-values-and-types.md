# Values and types

Every Gleam value has a type, which the compiler knows before the program runs. Values never change, and an operation that appears to change one creates a new value. This chapter describes the built-in types and how their values are written. Types that you define are described in [Custom types](06-custom-types.md).

## The built-in types

| Type | Values | Example |
|---|---|---|
| `Int` | Whole numbers of any size | `42`, `-7`, `0xFF` |
| `Float` | 64-bit floating-point numbers | `3.14`, `1.0e10` |
| `String` | UTF-8 text | `"Grüße"` |
| `Bool` | `True` or `False` | `True` |
| `Nil` | The single value `Nil` | `Nil` |
| `List(a)` | Ordered, of any length, every element of type `a` | `[1, 2, 3]` |
| `#(a, b, ...)` | Tuples, of a fixed length, each element with its own type | `#("Ada", 36)` |
| `fn(a, b) -> c` | Functions | `fn(x) { x + 1 }` |
| `BitArray` | Binary data | `<<1, 2, 3>>` |
| `Result(a, e)` | `Ok(a)` or `Error(e)` | `Ok(5)` |
| `UtfCodepoint` | One Unicode code point, made by `string.utf_codepoint` | |

`Result`, `Bool` and `Nil` are custom types defined in the **prelude**, which every module sees without an import. The prelude also defines `List`, `Int`, `Float`, `String`, `BitArray` and `UtfCodepoint`.

## Int

An integer. On the Erlang target there is no size limit:

```gleam
let big = 1_000_000 * 1_000_000 * 1_000_000   // 1000000000000000000
let n = 17 / 5        // 3
let r = 17 % 5        // 2
let z = 1 / 0         // 0
```

Division and remainder by zero give 0 instead of failing. `int.divide`, `int.remainder` and `int.modulo` return a `Result` for a program that must know. See [Int and Float](../library/02-int-and-float.md).

## Float

```gleam
let a = 1.5 *. 2.0     // 3.0
let b = 7.0 /. 2.0     // 3.5
let c = 1.0 /. 0.0     // 0.0
```

Float operators carry a `.`, so that Int and Float are never confused. For example, `1 + 1.0` is a type error. `int.to_float` and `float.round` convert.

## String

A string is a sequence of Unicode characters, stored as UTF-8 bytes. On the Erlang target it is an Erlang binary.

```gleam
let greeting = "Hello, " <> name <> "!"
string.length("Grüße")       // 5
string.byte_size("Grüße")    // 7
```

`string.length` counts **graphemes**, what a reader sees as single characters, so it traverses the whole string. A string can be matched by its start in a `case`: `"GET " <> path`. See [String](../library/03-string.md).

## Bool

`True` and `False`, combined with `&&`, `||` and `!`. `case` on a `Bool` takes the place of `if`:

```gleam
case age >= 18 {
  True -> "adult"
  False -> "child"
}
```

## Nil

`Nil` is the type with one value, also `Nil`. A function that does its work by effects, such as printing, returns `Nil`. Gleam has no null. A value that may be absent is an `Option` or a `Result`.

## List

A list holds any number of values of one type. Lists are linked, so adding to the front and removing the front take constant time, but finding the length or the last element traverses the whole list.

```gleam
let numbers = [1, 2, 3]
let more = [0, ..numbers]        // [0, 1, 2, 3]
let empty: List(String) = []
```

`[x, ..rest]` prepends `x` to the list `rest`. To join two lists, use `list.append`. See [List](../library/04-list.md).

## Tuples

A tuple holds a fixed number of values, each with its own type:

```gleam
let person = #("Ada", 1815)
person.0          // "Ada"
person.1          // 1815
let #(name, born) = person
```

Elements are accessed by position, counting from 0. For values with named parts, a custom type is clearer.

## Functions

Functions are values, with types written `fn(ArgumentTypes) -> ReturnType`:

```gleam
let double: fn(Int) -> Int = fn(x) { x * 2 }
list.map([1, 2, 3], double)     // [2, 4, 6]
```

See [Functions](04-functions.md).

## BitArray

A bit array is a sequence of bits, usually whole bytes, built and matched with `<<` and `>>`:

```gleam
let header = <<"GIF89a":utf8>>
let size = <<640:size(16)-little, 480:size(16)-little>>
```

See [Bit arrays](11-bit-arrays.md).

## Result

`Result(value, error)` is the return type of any function that can fail. Such a function returns `Ok(value)` on success and `Error(reason)` on failure. Gleam has no exceptions, so the caller sees the failure in the type, and must handle it to reach the value:

```gleam
case int.parse(text) {
  Ok(n) -> n * 2
  Error(Nil) -> 0
}
```

The error is often `Nil`, when there is only one way to fail, or a custom type that lists the ways. See [Result, Option and Order](../library/06-result-option-order.md).

## Equality

`==` and `!=` compare any two values of the same type, by structure. Two lists are equal if their elements are equal in order, and two records are equal if their variants and fields are. Functions cannot usefully be compared.

There is no general ordering. `<` and its relatives take Ints, their `.` forms take Floats, and every other type has its own `compare` function, such as `string.compare`, that returns an `Order`.

## Type annotations

The compiler infers every type, so annotations are optional. They document a function's intent and give clearer errors:

```gleam
pub fn greet(name: String) -> String {
  "Hello, " <> name
}

let count: Int = 0
```

See [Generics and type inference](09-generics-and-inference.md).

# Case and patterns

`case` is how a Gleam program makes a choice. It matches a value against patterns, and runs the clause of the first that matches. The compiler checks that the patterns cover every possible value, so that no case is forgotten. This chapter describes `case`, every kind of pattern, guards, and the check for exhaustiveness.

## case

```gleam
case value {
  Pattern1 -> expression1
  Pattern2 -> expression2
  ...
}
```

The clauses are tried in order. The first whose pattern matches is chosen, and the value of its expression is the value of the `case`. Each clause's expression is a single expression or a block:

```gleam
case int.parse(text) {
  Ok(n) if n > 0 -> {
    io.println("positive")
    n
  }
  Ok(_) -> 0
  Error(_) -> -1
}
```

Every clause must produce a value of the same type.

## Patterns

| Pattern | Matches |
|---|---|
| `42`, `3.5`, `"text"` | That literal value |
| `True`, `Nil`, `Circle(r)` | A constructor, with patterns for its fields |
| `x` | Anything, binding it to `x` |
| `_`, `_name` | Anything, binding nothing |
| `#(a, b)` | A tuple of that size |
| `[]` | The empty list |
| `[a, b]` | A list of exactly two elements |
| `[first, ..rest]` | A list of at least one, binding its first element and the rest |
| `[a, b, ..]` | A list of at least two, ignoring the rest |
| `"GET " <> path` | A string that starts with `"GET "`, binding the rest |
| `<<a, b:size(16), rest:bytes>>` | A bit array, segment by segment; see [Bit arrays](11-bit-arrays.md#matching) |
| `pattern as name` | The pattern, binding the whole value to `name` too |
| `p1 \| p2` | Either pattern |

```gleam
fn describe(list: List(Int)) -> String {
  case list {
    [] -> "empty"
    [x] -> "just " <> int.to_string(x)
    [_, _] -> "a pair"
    [first, ..] -> "starts with " <> int.to_string(first)
  }
}
```

### Constructors and labels

A custom type's variant is matched with its constructor. Its fields can be given by position or by label, and `..` ignores the rest:

```gleam
case shape {
  Circle(radius:) -> radius
  Rectangle(width: w, ..) -> w
}
```

`radius:` is the shorthand for `radius: radius`.

### Strings

A string pattern can match a literal prefix and bind the remainder. It can also bind the prefix itself with `as`:

```gleam
case line {
  "#" <> _ -> Comment
  "set " <> rest -> Set(rest)
  "say " as verb <> rest -> Say(verb, rest)
  _ -> Unknown(line)
}
```

## Several subjects

`case` can match several values at once, separated by commas, with a pattern for each in every clause:

```gleam
case x > 0, y > 0 {
  True, True -> "both positive"
  True, False | False, True -> "one positive"
  False, False -> "neither"
}
```

## Alternatives

`|` between patterns lets one clause serve several. Each alternative must bind the same variables, with the same types:

```gleam
case day {
  Saturday | Sunday -> "weekend"
  _ -> "weekday"
}
```

## Guards

`if` after a pattern adds a test, which must be true for the clause to be chosen:

```gleam
case n {
  0 -> "zero"
  n if n < 0 -> "negative"
  n if n % 2 == 0 -> "even"
  _ -> "odd"
}
```

A guard may use variables, literals, the comparison, arithmetic and Bool operators, `<>`, field access and tuple indexes, and constants. It may not call a function.

## Exhaustiveness

The compiler checks that a `case`'s patterns cover every value the subject can have. If they do not, the program does not compile, and the error names a value that no clause matches:

```
error: Inexhaustive patterns
...
The missing patterns are:

    Error(_)
```

It also warns about a clause that can never be reached, because earlier clauses cover everything it would match. A final clause `_ -> ...` covers all remaining values. However, omitting it where the values are few lets the compiler warn when a new variant is added to a type.

## Patterns elsewhere

Patterns are also used:

- in `let`, which must match every value, as in `let #(a, b) = pair`;
- in `let assert`, which may match only some values, and panics on the others; see [let, assert and use](08-let-assert-and-use.md#let-assert);
- in the parameters of `use` callbacks.

A function's parameters are plain names. To take a value apart, use `let` or `case` in the body.

## Choosing with case

Gleam has no `if` expression. `case` on a `Bool` takes its place, and `bool.guard` provides an early return for `use`:

```gleam
case list.is_empty(items) {
  True -> "nothing to do"
  False -> process(items)
}
```

## See also

- [Custom types](06-custom-types.md)
- [Values and types](02-values-and-types.md)

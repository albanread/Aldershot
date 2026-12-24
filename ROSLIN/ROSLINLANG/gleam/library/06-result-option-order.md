# Result, Option and Order

Three small types carry much of a Gleam program's meaning: `Result`, for an operation that can fail; `Option`, for a value that may be absent; and `Order`, for the outcome of a comparison. This chapter describes them and their modules.

## Result

`Result(value, error)` is in the prelude, with its constructors `Ok(value)` and `Error(error)`. A function that can fail returns one, and its caller must examine it to obtain the value. The module `gleam/result` contains the functions for working with results.

| Function | Returns |
|---|---|
| `is_ok(result) -> Bool`, `is_error(result) -> Bool` | Which it is |
| `map(over result: Result(a, e), with fun: fn(a) -> b) -> Result(b, e)` | The value transformed, if `Ok` |
| `map_error(over result: Result(a, e), with fun: fn(e) -> f) -> Result(a, f)` | The error transformed, if `Error` |
| `try(result: Result(a, e), apply fun: fn(a) -> Result(b, e)) -> Result(b, e)` | The function's result on the value, or the error unchanged |
| `try_recover(result: Result(a, e), with fun: fn(e) -> Result(a, f)) -> Result(a, f)` | The function's result on the error, or the value unchanged |
| `unwrap(result: Result(a, e), or default: a) -> a` | The value, or `default` |
| `lazy_unwrap(result, or default: fn() -> a) -> a` | The value, or the function's result |
| `unwrap_error(result, or default: e) -> e` | The error, or `default` |
| `or(first, second)`, `lazy_or(first, second: fn() -> Result(a, e))` | The first if `Ok`, else the second |
| `flatten(result: Result(Result(a, e), e)) -> Result(a, e)` | One level removed |
| `replace(result, value: b) -> Result(b, e)`, `replace_error(result, error: f) -> Result(a, f)` | The value or error replaced |
| `all(results: List(Result(a, e))) -> Result(List(a), e)` | Every value, or the first error |
| `partition(results) -> #(List(a), List(e))` | The values and the errors |
| `values(results) -> List(a)` | The `Ok` values |

`result.try` with `use` reads as a sequence of steps that stops at the first error:

```gleam
import gleam/result

pub fn parse_point(text: String) -> Result(#(Int, Int), String) {
  use #(xs, ys) <- result.try(
    string.split_once(text, ",") |> result.replace_error("no comma"),
  )
  use x <- result.try(int.parse(xs) |> result.replace_error("bad x"))
  use y <- result.try(int.parse(ys) |> result.replace_error("bad y"))
  Ok(#(x, y))
}

parse_point("3,4")     // Ok(#(3, 4))
parse_point("3;4")     // Error("no comma")
```

### Choosing the error type

The error of a result describes what went wrong. `Nil` suits a function that can fail in one obvious way, as `int.parse` does. A custom type suits one that can fail in several ways, so that the caller can handle each:

```gleam
pub type ReadError {
  NotFound(path: String)
  NotText
  TooLarge(bytes: Int)
}
```

## Option

`gleam/option` defines `Option(a)`, with the constructors `Some(a)` and `None`, for a value that may be absent where absence is not an error, such as an optional field.

```gleam
import gleam/option.{type Option, None, Some}

pub type Settings {
  Settings(folder: String, keep_days: Option(Int))
}
```

| Function | Returns |
|---|---|
| `is_some(option) -> Bool`, `is_none(option) -> Bool` | Which it is |
| `map(over option: Option(a), with fun: fn(a) -> b) -> Option(b)` | The value transformed, if `Some` |
| `then(option: Option(a), apply fun: fn(a) -> Option(b)) -> Option(b)` | The function's result on the value |
| `unwrap(option: Option(a), or default: a) -> a` | The value, or `default` |
| `lazy_unwrap(option, or default: fn() -> a) -> a` | The value, or the function's result |
| `or(first, second)`, `lazy_or(first, second)` | The first if `Some`, else the second |
| `flatten(option: Option(Option(a))) -> Option(a)` | One level removed |
| `to_result(option: Option(a), e) -> Result(a, e)` | `Ok` for `Some`, `Error(e)` for `None` |
| `from_result(result: Result(a, e)) -> Option(a)` | `Some` for `Ok`, `None` for `Error` |
| `all(list: List(Option(a))) -> Option(List(a))` | Every value, or `None` |
| `values(options: List(Option(a))) -> List(a)` | The `Some` values |

```gleam
option.unwrap(settings.keep_days, 30)
```

Many functions that could return an `Option`, such as `list.first`, return a `Result(a, Nil)` instead, which works with `result.try` and `use`.

## Order

`gleam/order` defines `Order`, with the constructors `Lt`, `Eq` and `Gt`, which every `compare` function returns: `int.compare`, `float.compare`, `string.compare`, `bit_array.compare`.

| Function | Returns |
|---|---|
| `negate(order: Order) -> Order` | `Lt` and `Gt` swapped |
| `reverse(orderer: fn(a, a) -> Order) -> fn(a, a) -> Order` | A compare function that orders the other way |
| `break_tie(in order: Order, with other: Order) -> Order` | `order` unless it is `Eq`, otherwise `other` |
| `lazy_break_tie(in order: Order, with comparison: fn() -> Order) -> Order` | The same, evaluating `other` only if needed |
| `to_int(order: Order) -> Int` | -1, 0 or 1 |
| `compare(a: Order, with b: Order) -> Order` | The order of two orders |

```gleam
import gleam/order

/// People by surname, then by first name.
fn by_name(a: Person, b: Person) -> order.Order {
  string.compare(a.surname, b.surname)
  |> order.lazy_break_tie(fn() { string.compare(a.first, b.first) })
}

list.sort(people, by_name)
list.sort(people, order.reverse(by_name))
```

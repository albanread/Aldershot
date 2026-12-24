# Other modules

This chapter describes the smaller modules of `gleam_stdlib`: `gleam/bool`, `gleam/function`, `gleam/io`, `gleam/pair` and `gleam/uri`.

## gleam/io

| Function | Does |
|---|---|
| `print(string: String) -> Nil` | Writes text to standard output |
| `println(string: String) -> Nil` | Writes text and a line end |
| `print_error(string: String) -> Nil` | Writes text to standard error |
| `println_error(string: String) -> Nil` | Writes text and a line end to standard error |

```gleam
import gleam/io

io.println("Hello")
io.println_error("warning: no settings file")
```

In a task window both streams appear in the window. Under the service manager both are written to the service's log. `gleam_stdlib` has no function for reading input, but an external to Erlang's `io:get_line/1` reads a line:

```gleam
@external(erlang, "io", "get_line")
fn get_line(prompt: String) -> Dynamic
```

The result is a binary in binary mode or a list otherwise, or the atom `eof`. Either decode it, or wrap the call in an Erlang function that returns `Result(String, Nil)`.

To print any value for debugging, `echo` is simpler. See [let, assert and use](../language/08-let-assert-and-use.md#echo).

## gleam/bool

| Function | Returns |
|---|---|
| `and(a, b)`, `or(a, b)`, `negate(bool)` | As `&&`, `\|\|`, `!`, for passing as functions; both arguments are evaluated |
| `nand(a, b)`, `nor(a, b)`, `exclusive_or(a, b)`, `exclusive_nor(a, b)` | The other operations |
| `to_string(bool: Bool) -> String` | `"True"` or `"False"` |
| `guard(when requirement: Bool, return consequence: a, otherwise alternative: fn() -> a) -> a` | `consequence` if the requirement holds, else the function's result |
| `lazy_guard(when requirement, return consequence: fn() -> a, otherwise alternative: fn() -> a) -> a` | The same, with `consequence` evaluated only if needed |

`bool.guard` with `use` provides an early return:

```gleam
pub fn withdraw(balance: Int, amount: Int) -> Result(Int, String) {
  use <- bool.guard(amount <= 0, Error("the amount must be positive"))
  use <- bool.guard(amount > balance, Error("not enough money"))
  Ok(balance - amount)
}
```

## gleam/function

| Function | Returns |
|---|---|
| `identity(x: a) -> a` | Its argument |

## gleam/pair

| Function | Returns |
|---|---|
| `new(first: a, second: b) -> #(a, b)` | A pair |
| `first(pair: #(a, b)) -> a`, `second(pair: #(a, b)) -> b` | Its elements |
| `swap(pair: #(a, b)) -> #(b, a)` | Its elements swapped |
| `map_first(of pair, with fun) -> #(c, b)`, `map_second(of pair, with fun) -> #(a, c)` | One element transformed |

## gleam/uri

`Uri` is a record of a URI's parts:

```gleam
pub type Uri {
  Uri(
    scheme: Option(String),
    userinfo: Option(String),
    host: Option(String),
    port: Option(Int),
    path: String,
    query: Option(String),
    fragment: Option(String),
  )
}
```

| Function | Returns |
|---|---|
| `parse(uri_string: String) -> Result(Uri, Nil)` | The parts of a URI |
| `to_string(uri: Uri) -> String` | A URI from its parts |
| `origin(uri: Uri) -> Result(String, Nil)` | Its scheme, host and port, as `http://example.org:8080` |
| `merge(base: Uri, relative: Uri) -> Result(Uri, Nil)` | A relative URI resolved against a base |
| `path_segments(path: String) -> List(String)` | A path's parts, with `.` and `..` resolved |
| `parse_query(query: String) -> Result(List(#(String, String)), Nil)` | A query's pairs, decoded |
| `query_to_string(query: List(#(String, String))) -> String` | A query from pairs, encoded |
| `percent_encode(value: String) -> String`, `percent_decode(value: String) -> Result(String, Nil)` | `%` escapes |
| `empty` | A constant `Uri` with every part empty |

```gleam
import gleam/uri

let assert Ok(u) = uri.parse("http://127.0.0.1:8085/notes?tag=work")
u.port                                  // Some(8085)
u.path                                  // "/notes"
uri.parse_query("tag=work&n=2")         // Ok([#("tag", "work"), #("n", "2")])
```

A web service on ROSLIN, such as the `gleam-service` template, obtains the request's path from Erlang's HTTP packet parser and can split it with `uri.path_segments`.

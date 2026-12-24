# The standard library

Gleam's standard library is the package `gleam_stdlib`. It is not part of `!Gleam`. A project names it in `gleam.toml`, and the build tool fetches it from Hex. This chapter lists its modules, describes the prelude that every module has without an import, and names the two packages that bring Erlang's processes and OTP to Gleam. The following chapters describe each module as it is in `gleam_stdlib` 1.1.0, `gleam_erlang` 1.3.0 and `gleam_otp` 1.3.0, which are the versions that ROSLIN's own services lock.

## The prelude

These are always in scope, in every module:

| Name | Is |
|---|---|
| `Int`, `Float`, `String`, `Bool`, `Nil`, `BitArray`, `UtfCodepoint` | Built-in types |
| `List(a)` | The list type |
| `Result(value, error)`, with `Ok` and `Error` | The result type |
| `True`, `False` | `Bool`'s constructors |
| `Nil` | `Nil`'s value |

Everything else is imported.

## The modules of gleam_stdlib

| Module | Provides | See |
|---|---|---|
| `gleam/int` | Integer functions: parsing, printing, bases, division with results, `sum`, `random` | [Int and Float](02-int-and-float.md) |
| `gleam/float` | Float functions: parsing, rounding, `power`, `square_root`, `random` | [Int and Float](02-int-and-float.md) |
| `gleam/string` | Text: length, case, splitting, trimming, padding, `inspect` | [String](03-string.md) |
| `gleam/list` | Lists: `map`, `filter`, `fold`, sorting, searching and many more | [List](04-list.md) |
| `gleam/dict` | Dictionaries of keys and values | [Dict and Set](05-dict-and-set.md) |
| `gleam/set` | Sets | [Dict and Set](05-dict-and-set.md) |
| `gleam/result` | Working with `Result` | [Result, Option and Order](06-result-option-order.md) |
| `gleam/option` | `Option(a)`: `Some(a)` or `None` | [Result, Option and Order](06-result-option-order.md) |
| `gleam/order` | `Order`: `Lt`, `Eq` or `Gt` | [Result, Option and Order](06-result-option-order.md) |
| `gleam/bit_array` | Bit arrays: sizes, slices, Base 64 and Base 16 | [Bit arrays and trees](07-bit-arrays-and-trees.md) |
| `gleam/bytes_tree` | Building bit arrays from pieces | [Bit arrays and trees](07-bit-arrays-and-trees.md) |
| `gleam/string_tree` | Building strings from pieces | [Bit arrays and trees](07-bit-arrays-and-trees.md) |
| `gleam/dynamic` | Values of unknown type | [Dynamic data and decoding](08-dynamic-and-decode.md) |
| `gleam/dynamic/decode` | Turning dynamic values into typed ones | [Dynamic data and decoding](08-dynamic-and-decode.md) |
| `gleam/bool` | Bool functions, and `guard` for `use` | [Other modules](09-other-modules.md) |
| `gleam/function` | `identity` | [Other modules](09-other-modules.md) |
| `gleam/io` | Printing to standard output and error | [Other modules](09-other-modules.md) |
| `gleam/pair` | Two-element tuples | [Other modules](09-other-modules.md) |
| `gleam/uri` | Parsing and building URIs | [Other modules](09-other-modules.md) |

The standard library has no module for files, the environment, time, processes or regular expressions. Files and the environment are reached through Erlang, as [Files and the Erlang side](../riscos/02-files-and-the-erlang-side.md) describes, or through packages from Hex. Processes are in `gleam_erlang`.

## gleam_erlang and gleam_otp

| Package | Modules | See |
|---|---|---|
| `gleam_erlang` | `gleam/erlang/process`, `atom`, `charlist`, `node`, `reference`, `port`, `application` | [gleam_erlang](10-gleam-erlang.md) |
| `gleam_otp` | `gleam/otp/actor`, `static_supervisor`, `factory_supervisor`, `supervision`, `system` | [gleam_otp](11-gleam-otp.md) |

## Reading the entries

Each function is shown with its signature, as in its source:

```gleam
pub fn map(list: List(a), with fun: fn(a) -> b) -> List(b)
```

`with` is the label of the second parameter, which a caller may use: `list.map([1, 2], with: double)`. Most calls pass the first argument by position or with `|>`, and the rest by position.

## Without the standard library

A project can do without `gleam_stdlib`, as `!Code`'s templates and `!Hello` do, by declaring the Erlang functions it needs as externals. That avoids fetching anything from Hex. It suits a small program, but a larger one is clearer with the library.

## Versions

Gleam packages use semantic versions. A program written for `gleam_stdlib` 1.1.0 builds with any later 1.x, which may add functions and deprecate others, but removes none before 2.0. A deprecated function produces a warning that names its replacement. `gleam deps list` shows the versions a project uses.

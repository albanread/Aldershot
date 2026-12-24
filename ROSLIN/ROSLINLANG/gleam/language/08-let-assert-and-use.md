# let, assert and use

This chapter describes how Gleam binds names to values with `let` and `let assert`, how it checks conditions with `assert`, and the `use` expression, which flattens code that passes callbacks. It also describes the three expressions that stop or report on a program as it is written: `todo`, `panic` and `echo`.

## let

```gleam
let name = "Ada"
let #(x, y) = #(3, 4)
let Person(name:, ..) = ada
```

`let` evaluates its expression and binds the pattern on the left to its value. The pattern must match every possible value of the expression's type, so that the binding cannot fail. A pattern that could fail needs `let assert`.

A name can be bound again with a new `let`. The new binding **shadows** the old one from then on. The old value is not changed, and code that captured it keeps it:

```gleam
let text = "  Hello  "
let text = string.trim(text)        // "Hello"
```

`let` can take a type annotation: `let count: Int = 0`.

## let assert

`let assert` binds a pattern that may not match every value. If it does not match, the process **panics**, which means that it stops with a report of the value that did not match and where.

```gleam
let assert Ok(n) = int.parse("42")
let assert [first, ..] = items
```

It states that the program's author knows the pattern matches, and that if it does not, something is wrong enough to stop. In a supervised process, the supervisor then restarts it, and in `main` the program ends.

`as` gives the panic your own message:

```gleam
let assert Ok(file) = open(path) as "the settings file must be readable"
```

## assert

`assert` checks that a `Bool` expression is `True`, and panics if it is not. It is used in tests, and to state what must hold:

```gleam
assert list.length(items) == 3
assert total >= 0 as "the total is never negative"
```

When a comparison fails, the report shows both sides' values.

## use

`use` is a way of writing a call whose last argument is a function, so that the rest of the block becomes that function's body:

```gleam
use x <- f(a)
rest
```

is the same as

```gleam
f(a, fn(x) { rest })
```

It is most often used with `result.try`, to stop at the first error in a sequence of steps:

```gleam
import gleam/result

pub fn read_setting(text: String) -> Result(Int, String) {
  use line <- result.try(first_line(text))
  use value <- result.try(int.parse(line) |> result.replace_error("not a number"))
  use <- bool.guard(value < 0, Error("negative"))
  Ok(value * 2)
}
```

Each `result.try` takes a `Result` and a function. On `Ok(v)` it calls the function with `v`, and on `Error(e)` it returns the error without calling it. With `use`, each step reads as a line, and the error handling is in `result.try`. `bool.guard` returns its second argument when its condition is true, and otherwise runs the rest.

`use` with no variable, `use <- f(a)`, passes a function of no arguments. `use a, b <- f(x)` passes a function of two. A `use` takes the rest of its block, so it is usually inside a function or its own block.

Other functions that suit `use` are `list.each`, `list.map`, `result.map`, `option.then`, and resource functions such as one that opens a file, passes it to the callback, and closes it.

## todo

`todo` stands for code not written yet. The program compiles, with a warning for each `todo`, and panics if a `todo` is reached:

```gleam
pub fn export_pdf(note: Note) -> BitArray {
  todo as "PDF export"
}
```

`todo` has whatever type its place needs, so it lets the rest of a program be type-checked before every part is written.

## panic

`panic` stops the process immediately, with a message:

```gleam
case direction {
  "n" -> North
  "s" -> South
  _ -> panic as "the direction was checked when it was read"
}
```

It is for situations the program cannot recover from. For failures the caller should handle, return a `Result`.

## echo

`echo` prints a value, with the file and line where it is, to standard error, and returns the value unchanged. It is used to inspect values while working on a program:

```gleam
let total =
  items
  |> list.map(price)
  |> echo
  |> int.sum
```

prints, for example,

```
src/shop.gleam:12
[120, 45, 300]
```

`echo value as "label"` prints a label with it. `gleam publish` rejects a package that still has an `echo`, as it rejects one with a `todo`.

## What a panic does

A panic is an Erlang error in the process that panicked. The process ends, and:

- a linked process, such as a supervisor, is notified, and may restart it;
- in `gleam run`'s main process, the program prints the panic, `runtime error`, with the module, function, line and message, and ends with status 1;
- in a service, the same report is written to the service's log, and the service manager restarts the program.

## See also

- [Case and patterns](05-case-and-patterns.md)
- [Result, Option and Order](../library/06-result-option-order.md)

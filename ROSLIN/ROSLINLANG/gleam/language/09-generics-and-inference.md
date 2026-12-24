# Generics and type inference

Gleam's compiler works out the type of every expression without being told, by **type inference**. Functions and types can be **generic**, working for values of any type. This chapter describes type annotations, type variables, type aliases, and how inference works.

## Inference

The compiler infers each variable's type from its value, and each function's argument and return types from how they are used:

```gleam
fn double(x) {
  x * 2               // * takes Ints, so x is an Int
}
```

`double` has the type `fn(Int) -> Int`. A call `double(1.5)` is a type error.

Annotations are never needed for the program to compile. They state what was meant, so that a mistake is reported where it is made instead of where its effect is seen, and they document public functions. The compiler checks every annotation against what it infers.

## Type variables

A lower-case name in a type is a **type variable**. It stands for any type, and for the same one wherever it appears in that signature.

```gleam
pub fn first(list: List(a)) -> Result(a, Nil) {
  case list {
    [x, ..] -> Ok(x)
    [] -> Error(Nil)
  }
}

first([1, 2, 3])          // Ok(1): a is Int
first(["x", "y"])         // Ok("x"): a is String
```

A function with type variables is **generic**. Gleam does not let a generic function look inside a value of type `a`. The function can store the value, return it and pass it to functions, but cannot add or compare it unless it is given a function to do so:

```gleam
pub fn max_by(list: List(a), compare: fn(a, a) -> Order) -> Result(a, Nil) {
  list.reduce(list, fn(x, y) {
    case compare(x, y) {
      order.Lt -> y
      _ -> x
    }
  })
}
```

Gleam has no interfaces or type classes. Behaviour that depends on a type is passed in as a function, as `compare` is here.

## Generic types

A custom type with type parameters, as in [Custom types](06-custom-types.md#generic-custom-types), is generic in the same way. `List(Int)`, `Result(String, Nil)` and `Dict(String, List(Int))` are such types with their parameters given.

## Type aliases

`type Name = Type` gives a type another name, for readability. The alias and the type are the same type:

```gleam
pub type Headers = List(#(String, String))

pub type Handler(state) = fn(Request, state) -> #(Response, state)
```

## Annotating

| Where | Form |
|---|---|
| A parameter | `fn f(x: Int)` |
| A labelled parameter | `fn f(by amount: Int)` |
| A return type | `fn f(x) -> String` |
| A `let` | `let n: Int = 0` |
| An anonymous function | `fn(x: Int) -> Int { x + 1 }` |
| A constant | `const timeout: Int = 5000` |

A `_` in an annotation leaves that part to inference, as in `let items: List(_) = []`.

## The types of functions

| Type | Meaning |
|---|---|
| `fn() -> Nil` | A function of no arguments that returns `Nil` |
| `fn(Int, Int) -> Int` | A function of two Ints that returns an Int |
| `fn(a) -> Result(b, e)` | A generic function, such as one passed to `list.try_map` |
| `fn(fn(a) -> b, List(a)) -> List(b)` | A function that takes a function |

Labels are not part of a function's type.

## No implicit conversions

Gleam performs no conversions for you. An Int is never used as a Float, a value as a string, or a single value as a list. Each conversion is a function call: `int.to_float`, `int.to_string`, `float.round`, `[x]`.

## Dynamic values

Values from outside the type system, such as a message of unknown type or a term returned by Erlang code that could be anything, have the type `Dynamic`. A program turns a `Dynamic` into a typed value by **decoding** it, which checks its shape. See [Dynamic data and decoding](../library/08-dynamic-and-decode.md).

## See also

- [Custom types](06-custom-types.md)
- [Externals](10-externals.md), where annotations are required

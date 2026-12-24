# Constants, attributes and documentation

This chapter describes module constants, the attributes that can be placed before a definition, and documentation comments.

## Constants

```gleam
pub const port = 8085
pub const greeting = "Hello"
const primes = [2, 3, 5, 7, 11]
pub const origin = Point(0, 0)
const limits: #(Int, Int) = #(1, 100)
```

A constant is a value fixed when the module is compiled, defined at the top level with `const`, and public with `pub`. Its value may be a literal, a list, tuple or record of literals, another constant, a record update, a list with a prepended part, `<>` of strings, a bit array, or a reference to a function. It cannot call a function. A constant may be annotated.

Constants are used wherever their value is needed, including in guards:

```gleam
case code {
  c if c == port -> "ours"
  _ -> "another"
}
```

## Attributes

An attribute starts with `@` and comes before the definition it applies to.

### @external

```gleam
@external(erlang, "MODULE", "FUNCTION")
```

Before a function, this declares that it is implemented by an Erlang function, and before a type, by an Erlang type. See [Externals](10-externals.md).

### @deprecated

```gleam
@deprecated("Use area_of instead")
pub fn area(s: Shape) -> Float {
  area_of(s)
}
```

The compiler warns about code that uses a deprecated function, constant or type, and shows the message. The message is required.

### @internal

```gleam
@internal
pub fn parse_header(bits: BitArray) -> Result(Header, Nil) {
  ...
}
```

Marks a public definition as meant only for the package's own modules, which need it to be public. It is omitted from the documentation and the language server's suggestions to other packages. The `gleam.toml` key `internal_modules` does the same for whole modules.

## Documentation comments

A comment that starts with `///` documents the definition that follows it, and one that starts with `////` documents the module. Both are Markdown:

```gleam
//// Shapes, and their areas.
////
//// Every function here works on `Shape`.

/// A plane shape.
pub type Shape {
  /// A circle of the given radius.
  Circle(radius: Float)
  /// A rectangle.
  Rectangle(width: Float, height: Float)
}

/// The area of `shape`.
///
/// ```gleam
/// area(Circle(1.0))
/// // 3.14159
/// ```
pub fn area(shape: Shape) -> Float {
  ...
}
```

`gleam docs build` builds HTML pages from them, and the language server shows a definition's comment when the pointer is over a use of it in `!Code`. The compiler warns about a `///` comment that is not followed by a definition.

## See also

- [Modules and imports](07-modules-and-imports.md)
- [Externals](10-externals.md)

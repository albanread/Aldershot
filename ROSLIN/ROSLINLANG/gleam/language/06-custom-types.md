# Custom types

A custom type is a type that you define, made of one or more **variants**, each with its own **constructor** and fields. Custom types are how a Gleam program describes its data: a record of named fields, a choice between kinds, or both. This chapter describes how they are defined, built, taken apart and updated.

## Defining a custom type

```gleam
pub type Shape {
  Circle(radius: Float)
  Rectangle(width: Float, height: Float)
  Dot
}
```

`Shape` has three variants. `Circle` and `Rectangle` have fields, and `Dot` has none. Each variant's name is its constructor, a function that creates a value of the type:

```gleam
let a = Circle(radius: 1.0)
let b = Rectangle(2.0, 3.0)      // fields by position
let c = Dot
```

A field can be given by its label or by its position. Labels on fields are also optional in the definition. For example, `Point(Int, Int)` has two fields that are accessed only by position.

## Records

A custom type with one variant, usually named after the type, is a **record**:

```gleam
pub type Person {
  Person(name: String, born: Int, email: String)
}

let ada = Person(name: "Ada", born: 1815, email: "")
```

## Enumerations

A type whose variants have no fields lists a fixed set of values:

```gleam
pub type Day {
  Monday
  Tuesday
  Wednesday
  Thursday
  Friday
  Saturday
  Sunday
}
```

`Bool` is such a type, with `True` and `False`.

## Reading fields

A field that every variant has, with the same label and position, can be read with `.`:

```gleam
ada.name               // "Ada"
ada.born + 100         // 1915
```

For a field that only some variants have, use `case`, or `let assert`:

```gleam
case shape {
  Circle(radius:) -> radius
  Rectangle(width:, ..) -> width
  Dot -> 0.0
}
```

## Updating records

A record update creates a copy with some fields changed:

```gleam
let older = Person(..ada, born: 1816)
```

The value after `..` must be of the variant named. Fields not mentioned keep their values. For a type with several variants, the update is allowed where the compiler knows which variant the value is, such as inside the `case` clause that matched it.

## Generic custom types

A custom type can take **type parameters**, written in lower case, which stand for the types of some of its fields:

```gleam
pub type Pair(a, b) {
  Pair(first: a, second: b)
}

pub type Tree(value) {
  Leaf
  Node(left: Tree(value), value: value, right: Tree(value))
}

let p: Pair(String, Int) = Pair("Ada", 36)
let t = Node(Leaf, 5, Node(Leaf, 7, Leaf))      // Tree(Int)
```

The prelude's `Result(value, error)` and the standard library's `Option(a)` are generic custom types.

## Opaque types

`pub opaque type` defines a type whose name other modules can use, but whose constructors and fields they cannot. Only its own module can build or take apart its values, through the functions it chooses to make public:

```gleam
pub opaque type Counter {
  Counter(count: Int)
}

pub fn new() -> Counter {
  Counter(0)
}

pub fn add(c: Counter) -> Counter {
  Counter(c.count + 1)
}

pub fn value(c: Counter) -> Int {
  c.count
}
```

This keeps a type's rules in one place. A module can guarantee that a `Counter` is never negative, because nothing outside it can create one.

## Constructors as functions

A constructor with fields is a function, and can be passed as one:

```gleam
list.map([1.0, 2.0], Circle)       // [Circle(1.0), Circle(2.0)]
```

## Recursive types

A type can refer to itself, as `Tree` does above. Functions on such a type are usually recursive:

```gleam
pub fn size(tree: Tree(a)) -> Int {
  case tree {
    Leaf -> 0
    Node(left:, right:, ..) -> size(left) + 1 + size(right)
  }
}
```

## How custom types look in Erlang

On the Erlang target a variant with fields is a tuple whose first element is an atom, the constructor's name in `snake_case`, and a variant without fields is the atom alone:

| Gleam | Erlang |
|---|---|
| `Circle(1.0)` | `{circle, 1.0}` |
| `Rectangle(2.0, 3.0)` | `{rectangle, 2.0, 3.0}` |
| `Dot` | `dot` |
| `Person("Ada", 1815, "")` | `{person, <<"Ada">>, 1815, <<>>}` |
| `True`, `False`, `Nil` | `true`, `false`, `nil` |
| `Ok(5)`, `Error(Nil)` | `{ok, 5}`, `{error, nil}` |

This matters when Gleam and Erlang code share values. See [Externals](10-externals.md#how-gleam-values-look-in-erlang).

## See also

- [Case and patterns](05-case-and-patterns.md)
- [Generics and type inference](09-generics-and-inference.md)

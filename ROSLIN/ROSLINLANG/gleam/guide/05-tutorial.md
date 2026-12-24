# A first session

This chapter is an introduction to Gleam on ROSLIN, from a new project to a program of several processes. The first steps need no packages and no network, but the later ones add the standard library from Hex.

## 1. A project

Open a task window, and create a project from `!Code`'s template:

```
*Project new gleam shapes
*Dir /home/projects/gleam/shapes
*Gleam run
```

The build prints its progress, then the program's output:

```
  Compiling shapes
   Compiled in 0.41s
    Running shapes.main
Hello, world! This is shapes.
1 squared is 1
2 squared is 4
3 squared is 9
```

Open `src/shapes.gleam` in `!Code`, or drop the `shapes` folder on `!Code`, to edit it. In `!Code`, Ctrl-F5 does the same as `*Gleam run`.

## 2. Types of your own

Replace the file's contents with this:

```gleam
@external(erlang, "io", "put_chars")
fn put_chars(text: String) -> Nil

@external(erlang, "erlang", "float_to_binary")
fn float_to_binary(f: Float, options: List(Option)) -> String

type Option {
  Decimals(Int)
}

fn println(text: String) -> Nil {
  put_chars(text <> "\n")
}

fn show(f: Float) -> String {
  float_to_binary(f, [Decimals(2)])
}

pub type Shape {
  Circle(radius: Float)
  Rectangle(width: Float, height: Float)
}

pub fn area(shape: Shape) -> Float {
  case shape {
    Circle(radius:) -> 3.14159 *. radius *. radius
    Rectangle(width:, height:) -> width *. height
  }
}

pub fn main() {
  println("A circle: " <> show(area(Circle(1.0))))
  println("A rectangle: " <> show(area(Rectangle(width: 3.0, height: 4.0))))
}
```

`Shape` is a **custom type** with two **variants**. `area` uses `case` to choose between them, and the compiler checks that every variant is handled. Float operators have a `.`, so `*.` multiplies floats.

The external `float_to_binary` is Erlang's `erlang:float_to_binary/2`. Its option `{decimals, 2}` is the Gleam value `Decimals(2)`, because a variant with one field is a tuple in Erlang, tagged with the variant's name in lower case.

```
*Gleam run
A circle: 3.14
A rectangle: 12.00
```

## 3. A mistake caught

Add a third variant to `Shape`, `Triangle(base: Float, height: Float)`, and build:

```
*Gleam build
error: Inexhaustive patterns
  ┌─ /home/projects/gleam/shapes/src/shapes.gleam:24:3
  ...
The missing patterns are:

    Triangle(base:, height:)
```

The compiler rejects the program, because `area` does not handle a triangle. Add the clause:

```gleam
    Triangle(base:, height:) -> base *. height /. 2.0
```

## 4. Lists and recursion

Gleam has no loops. A function that traverses a list calls itself on the rest:

```gleam
fn total_area(shapes: List(Shape)) -> Float {
  case shapes {
    [] -> 0.0
    [first, ..rest] -> area(first) +. total_area(rest)
  }
}
```

```gleam
pub fn main() {
  let shapes = [Circle(1.0), Rectangle(2.0, 3.0), Triangle(4.0, 1.0)]
  println("Total: " <> show(total_area(shapes)))
}
```

`[first, ..rest]` matches a list of at least one element, binding its head and its tail.

## 5. The standard library

The standard library provides `list.map`, `string.join`, `int.to_string` and much more. It is a package that is fetched from Hex once, so the machine must be able to reach the network for this step:

```
*Gleam add gleam_stdlib
```

Now the program can use it:

```gleam
import gleam/float
import gleam/io
import gleam/list
import gleam/string

pub fn main() {
  let shapes = [Circle(1.0), Rectangle(2.0, 3.0), Triangle(4.0, 1.0)]
  shapes
  |> list.map(area)
  |> list.map(fn(a) { float.to_string(float.to_precision(a, 2)) })
  |> string.join(", ")
  |> io.println
}
```

`|>`, the **pipe**, passes the value on its left as the first argument of the call on its right. The program reads top to bottom: take the shapes, find their areas, show each, join them, print the line.

## 6. Processes

Add `gleam_erlang`, which provides Erlang's processes with types:

```
*Gleam add gleam_erlang
```

```gleam
import gleam/erlang/process
import gleam/int
import gleam/io
import gleam/list

pub fn main() {
  let numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  let results = process.new_subject()
  list.each(numbers, fn(n) {
    process.spawn(fn() { process.send(results, n * n) })
  })
  let squares = list.map(numbers, fn(_) {
    let assert Ok(sq) = process.receive(results, 1000)
    sq
  })
  io.println("Sum of squares: " <> int.to_string(int.sum(squares)))
}
```

Each `process.spawn` starts a process that sends one square to the **subject** `results`. A subject can carry only messages of its own type, here `Int`, so the compiler checks what is sent and received. `process.receive` waits up to a second for each.

`gleam add` chooses the newest version of each package. This manual follows the versions that ROSLIN's own services lock, `gleam_stdlib` 1.1.0 and `gleam_erlang` 1.3.0. A later version may add functions or remove deprecated ones, and the compiler names any function that a program uses but its version lacks.

## 7. A service

`*Project new gleam-service greeter` creates a small web service. Run it with `*Gleam run` in its folder, and open `http://127.0.0.1:8085/` in `!Browser`. Then, in `!Code`, *Install as a service* installs it in `Home.Services`, and `!Services` starts it under the service manager, which restarts it whenever it ends. [Writing a service](../riscos/03-writing-a-service.md) explains every line.

## Where to go next

- [Values and types](../language/02-values-and-types.md) and [Case and patterns](../language/05-case-and-patterns.md), for the language in full.
- [Externals](../language/10-externals.md), for reaching Erlang's libraries.
- [!Backup, a service in Gleam](../riscos/04-the-backup-service.md), for a real program.

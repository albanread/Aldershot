# Functions

All Gleam code is written in functions. This chapter describes named and anonymous functions, labelled arguments, function captures, recursion, and how functions are passed as values.

## Named functions

```gleam
pub fn area(width: Int, height: Int) -> Int {
  width * height
}

fn double(x) {
  x * 2
}
```

A named function is defined at the top level of a module with `fn`, its name, its parameters, an optional return type after `->`, and a body in braces. Its value is the value of the body's last expression, and there is no `return`.

`pub` makes the function public, so that other modules can call it. A function without `pub` is private to its module.

Parameters and the return type can be annotated, as in `area`, or left for the compiler to infer, as in `double`. Public functions are usually annotated, to document them.

Gleam has no overloading, so each name refers to one function. Two functions with the same name in one module are an error.

## Calling functions

```gleam
area(3, 4)
double(21)
list.length([1, 2, 3])     // a function of an imported module
```

A call must supply every argument. A function cannot be called with fewer arguments than it takes, so create a capture or an anonymous function instead.

## Labelled arguments

A parameter can have a **label**, used by callers, before its name, used inside the function:

```gleam
pub fn replace(in text: String, each pattern: String, with replacement: String) -> String {
  string.replace(text, pattern, replacement)
}

replace(in: "a-b-c", each: "-", with: "+")
replace(each: "-", with: "+", in: "a-b-c")    // the same
replace("a-b-c", "-", "+")                    // the same, by position
```

Labelled arguments can be given in any order, after any given by position. A label makes a call clearer where several arguments have the same type.

When a variable has the same name as the label, the shorthand `label:` passes it:

```gleam
let width = 3
let height = 4
rectangle(width:, height:)     // rectangle(width: width, height: height)
```

The same shorthand works in patterns and in record constructors.

## Anonymous functions

```gleam
let add = fn(a, b) { a + b }
add(1, 2)                       // 3

list.map([1, 2, 3], fn(x) { x * 10 })
```

An anonymous function can use the variables in scope where it is created. It retains them, as a **closure**:

```gleam
fn adder(n: Int) -> fn(Int) -> Int {
  fn(x) { x + n }
}

let add5 = adder(5)
add5(10)                        // 15
```

## Function captures

A call with `_` in place of one argument creates a function of that argument:

```gleam
let add_one = int.add(1, _)     // fn(x) { int.add(1, x) }
list.map([1, 2, 3], int.add(1, _))
list.filter(words, string.starts_with(_, "a"))
```

Only one `_` is allowed in a capture.

## Functions as values

A named function is a value, referred to by its name without parentheses:

```gleam
list.map(["1", "2", "x"], int.parse)    // [Ok(1), Ok(2), Error(Nil)]
list.sort(names, string.compare)
```

A function's type is written `fn(Parameters) -> Return`:

```gleam
fn twice(f: fn(a) -> a, x: a) -> a {
  f(f(x))
}

twice(double, 3)       // 12
```

## Recursion

Gleam has no loops. A function that repeats calls itself:

```gleam
fn count_down(n: Int) -> Nil {
  case n {
    0 -> io.println("go")
    _ -> {
      io.println(int.to_string(n))
      count_down(n - 1)
    }
  }
}
```

A call that is the last thing a function does, a **tail call**, does not grow the stack, so a recursive loop like `count_down` can run for ever. A function that builds a result usually keeps it in an extra argument, an **accumulator**, to make its recursive call a tail call:

```gleam
pub fn sum(numbers: List(Int)) -> Int {
  sum_loop(numbers, 0)
}

fn sum_loop(numbers: List(Int), total: Int) -> Int {
  case numbers {
    [] -> total
    [first, ..rest] -> sum_loop(rest, total + first)
  }
}
```

For most work on lists, `list.map`, `list.filter`, `list.fold` and their relatives express the same thing more briefly.

## The main function

A program starts at the public `main` function of the module named after the project, `src/NAME.gleam`. It takes no arguments. Its return value is ignored, and the program ends when it returns.

```gleam
pub fn main() -> Nil {
  io.println("Hello")
}
```

Any module's public `main` can be run with `gleam run --module MODULE`.

## See also

- [Case and patterns](05-case-and-patterns.md)
- [let, assert and use](08-let-assert-and-use.md#use), for `use`, which takes a function as its last argument
- [Generics and type inference](09-generics-and-inference.md)

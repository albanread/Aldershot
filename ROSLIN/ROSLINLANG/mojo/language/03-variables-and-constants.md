# Variables and constants

A variable is a name for a value that the program may change. A constant is a name for a value that the compiler knows before the program runs. This chapter describes the ways to declare a name, `var`, `let`, `ref` and `comptime`, and the rules for where a name is visible.

## Variables

### var

```
var name [: Type] [= expression]
var name1, name2 = tuple-expression
```

`var` declares a variable in the function where it appears. The variable owns its value, and the program may assign new values to it.

| Part | Meaning |
|---|---|
| `name` | The variable's name |
| `Type` | Its type. It may be omitted when an expression supplies the type |
| `expression` | The first value. It may be omitted when a type is given, but the variable must then be assigned before it is read |

```mojo
def main():
    var count = 0                  # an Int, from the literal
    var title: String = "Viewer"   # the type given and a value
    var area: Int                  # declared now, assigned later
    area = 640 * 480
    count += 1
    print(count, title, area)
```

A `var` with several names unpacks a tuple, so `var lo, hi = min_max(xs)` assigns one element to each name.

Reading a variable before it has a value causes the error `use of uninitialized value`. So does reading it after its value has been moved away with `^`. See [transfer](08-ownership-and-lifetimes.md#transfer).

`var` is also an [argument convention](06-functions.md#argument-conventions). An argument declared `var x: T` is a variable that the function owns.

Errors: `use of uninitialized value`, `cannot implicitly convert ...`.

See also: [let](#let), [comptime](#comptime), [assignment](05-statements.md#assignment).

### Implicit declaration

A name assigned in a function without `var`, such as `x = 1` for a name that does not yet exist, declares a variable as `var` would. The compiler accepts this but warns `implicit declaration of 'x' is deprecated; add 'var' before the name`. Write `var` in new programs.

## References

### let

```
let name = expression
```

`let` gives a name to an existing value without copying it. The name is a reference to the value. It stays bound to that value, and the program cannot assign to it. A change made to the value through its original name is seen through the `let` name.

```mojo
def main():
    var xs: List[Int] = [1]
    let view = xs          # no copy: view is xs under another name
    xs.append(2)
    print(len(view))       # 2
```

Assigning to a `let` name causes the error `expression must be mutable in assignment`.

`let` is an addition in this compiler, and Mojo as published by Modular has no `let`. Use `var b = a.copy()` when a separate copy is required.

See also: [var](#var), [ref arguments](06-functions.md#ref).

### ref

```
ref name = expression
```

`ref` gives a name to a place, such as an element of a list or a field of a struct, without copying its value. Unlike a `let` name, a `ref` name can be assigned to when the place it names is mutable, and the assignment changes that place.

```mojo
def main():
    var xs: List[Int] = [1, 2]
    ref first = xs[0]
    first = 9
    print(xs[0])           # 9
```

See also: [ref arguments](06-functions.md#ref).

## Constants

### comptime

```
comptime NAME [: Type] = expression
```

`comptime` declares a constant whose value the compiler works out while it compiles the program. The value is built into the program and costs nothing at run time. A `comptime` declaration may appear at the top of a module, inside a struct or inside a function.

```mojo
comptime WIDTH = 1280
comptime HEIGHT = 960
comptime CENTRE_X = WIDTH // 2
comptime TITLE: StaticString = "Shapes"
comptime OS_ReadMonotonicTime = 0x42


def main():
    print(TITLE, CENTRE_X, HEIGHT)
```

The expression may call functions, as long as the compiler can evaluate them while compiling. The word `comptime` also starts compile-time `if`, `for` and `assert` statements, and a struct may declare `comptime` members. See [compile-time programming](11-compile-time-programming.md).

The older spelling `alias NAME = expression` still works, with the warning `'alias' is deprecated; use 'comptime'`.

A `comptime` constant of a struct type can be used as a value at run time only if the struct conforms to `ImplicitlyCopyable`. Otherwise the compiler reports `cannot materialize comptime value of type 'X' to runtime because it is not 'ImplicitlyCopyable'`.

See also: [comptime if](11-compile-time-programming.md#comptime-if), [comptime for](11-compile-time-programming.md#comptime-for), [comptime assert](11-compile-time-programming.md#comptime-assert).

## No global variables

A module may contain functions, structs, traits, `comptime` constants and imports, but not variables. A `var` at the top of a module causes the error `global variables are not supported; move this into a function body or use 'comptime' to declare a constant`.

A program that needs state shared between functions keeps it in a struct and passes the struct, or makes it a field of the application's own struct. The riscos package's [desktop module](../riscos/07-desktop-applications.md) works this way: the application is a struct whose fields are its state, and the poll loop passes it to each event handler.

```mojo
struct Counter:
    var clicks: Int

    def __init__(out self):
        self.clicks = 0

    def click(mut self):
        self.clicks += 1


def main():
    var c = Counter()
    c.click()
    c.click()
    print(c.clicks)
```

## Scope

A name can be used in the region of the program where it is visible, called its scope.

- A variable declared in a function is visible from its declaration to the end of the function, including the blocks nested inside. A block of `if`, `for`, `while` or `try` does not start a new scope for `var` in the Python sense. A variable first assigned inside a block is visible after it, provided that it has been given a value on every path.
- A function's arguments are visible in its whole body.
- A name declared at the top of a module (a function, struct, trait or `comptime` constant) is visible in the whole module, and in other modules that import it.
- A nested function sees the variables of the function around it only when it is declared `capturing`, or lists them in a capture list. See [nested functions and closures](06-functions.md#nested-functions-and-closures).
- A field of a struct is reached through `self` inside the struct's methods, as `self.name`.

```mojo
def main():
    var width = 640
    var message: String
    if width > 320:
        message = "bigger"
    else:
        message = "smaller"
    print(message)          # assigned on both paths, so visible here
```

## Lifetimes in brief

A value lives until its last use. The compiler destroys it immediately after that use, not at the end of the block or function. This is called as-soon-as-possible (ASAP) destruction, and it matters when a value's destruction has an effect, such as closing a file or freeing a block that a SWI has been told about. The riscos package's `Buffer` delays freeing for this reason. See [ownership and lifetimes](08-ownership-and-lifetimes.md#asap-destruction) and [`Buffer`](../riscos/02-swi.md#buffer).

## See also

- [Types and values](02-types-and-values.md)
- [Statements](05-statements.md)
- [Ownership and lifetimes](08-ownership-and-lifetimes.md)

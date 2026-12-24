# Functions

A function is a named block of statements that takes arguments and may return a result. Every Mojo function is declared with `def`. This chapter covers the declaration, the ways arguments are passed, default and keyword arguments, variadic arguments, overloading, nested functions and closures, functions as values, decorators, and the program's entry point, `main`.

## Declaring a function

### def

```
def name[parameters](arguments) [effects] [raises] [-> ResultType]:
    block
```

| Part | Meaning |
|---|---|
| `name` | The function's name |
| `[parameters]` | Optional compile-time parameters, in square brackets. See [compile-time programming](11-compile-time-programming.md#parameters) |
| `(arguments)` | The arguments, each `name: Type`, with an optional [convention](#argument-conventions) before the name and an optional default after the type |
| `effects` | Optional [function effects](#function-effects): `capturing`, `thin`, `abi("C")` |
| `raises` | Present when the function can raise an error. See [raises](09-errors.md#raises) |
| `-> ResultType` | The type of the result. If omitted, the result is `None` |

```mojo
def area(width: Int, height: Int) -> Int:
    """The area of a rectangle."""
    return width * height


def report(name: String):
    print("Report for", name)


def main():
    report("box")
    print(area(640, 480))
```

Every argument must have a type. Every path through a function with a result type must end in a `return` with a value of that type.

The keyword `fn` of older Mojo has been removed. The compiler stops with `'fn' has been removed; use 'def' instead`. A `def` function does not raise errors unless it is declared `raises`, as an older `fn` did not.

See also: [return](05-statements.md#return), [raises](09-errors.md#raises).

## Argument conventions

A convention, written before an argument's name, states how the function receives the argument, that is, whether it may change it and whether it owns it.

| Convention | The function receives | It may change the caller's value | Typical use |
|---|---|---|---|
| none (`imm`) | An immutable reference | No | Most arguments |
| `mut` | A mutable reference | Yes | An argument the function updates |
| `var` | Its own value, copied or moved in | No: it changes its own copy | A value the function keeps or consumes |
| `out` | An uninitialised place to fill | It creates the value | Constructors and results built in place |
| `ref` | A reference whose mutability follows the caller's | If the caller's value is mutable | Functions that return a reference into an argument |
| `deinit` | A value to take apart without its destructor | It consumes it | Destructors and move constructors |

### imm

```
def f(x: Type)
def f(imm x: Type)
```

This is the default. The function receives a reference to the caller's value and cannot change it, so calling a mutating method on it causes the error `invalid use of mutating method on rvalue`. Nothing is copied, so passing a large `List` costs nothing. The word `imm` may be written but rarely is. The older word `read` means the same, with the warning `'read' is deprecated; use 'imm'`.

See also: [mut](#mut).

### mut

```
def f(mut x: Type)
```

The function receives a mutable reference to the caller's variable, and its changes are visible to the caller. The caller must pass something mutable: a `var` variable, a field of one, or an element of one.

```mojo
def double_all(mut xs: List[Int]):
    for i in range(len(xs)):
        xs[i] *= 2


def main():
    var xs: List[Int] = [1, 2, 3]
    double_all(xs)
    print(xs[2])        # 6
```

A method that changes its struct declares `mut self`. In the riscos package, every `WimpApp` handler takes `mut self` and `mut desk: Desktop`, so that it may change both.

See also: [imm](#imm), [var](#var).

### var

```
def f(var x: Type)
```

The function owns the argument. The caller's value is copied in, if the type is `ImplicitlyCopyable`, or the caller moves it in with `^`, or passes an explicit `.copy()`. The function may change its own value and keep it, for example by storing it in a struct.

```mojo
def with_total(var xs: List[Int]) -> List[Int]:
    var t = 0
    for x in xs:
        t += x
    xs.append(t)
    return xs^


def main():
    var xs: List[Int] = [1, 2]
    var ys = with_total(xs.copy())      # xs is kept
    var zs = with_total(xs^)            # xs is given away
    print(len(ys), len(zs))
```

See also: [mut](#mut), [out](#out).

### out

```
def f(out result: Type)
```

The argument is not passed by the caller, because it is the result. The function must initialise it. A constructor's `self` is always `out`. A function may also build its result this way, and is then called as if it returned the value.

```mojo
def make_origin(out p: Tuple[Int, Int]):
    p = (0, 0)


def main():
    var o = make_origin()
    print(o[0], o[1])
```

See also: [var](#var), [ref](#ref).

### ref

```
def f(ref x: Type) -> ref[origin] Type
```

The function receives a reference whose mutability follows the caller's. It is mutable when the caller passes a mutable value, and immutable otherwise. Its main use is a function that returns a reference into its argument. The result's type states where the reference points, with `ref[...]`:

```mojo
def first(ref xs: List[Int]) -> ref[xs[0]] Int:
    return xs[0]


def main():
    var xs: List[Int] = [1, 2]
    first(xs) = 7          # assigns through the returned reference
    print(xs[0])           # 7
```

See [origins](08-ownership-and-lifetimes.md#origins).

See also: [out](#out), [deinit](#deinit).

### deinit

```
def __deinit__(deinit self)
def __init__(out self, *, deinit move: Self)
```

The function consumes the value, and the value's destructor does not run afterwards. It is used for a struct's destructor and its move constructor. See [lifecycle methods](07-structs-and-traits.md#lifecycle-methods).

See also: [ref](#ref).

## Default values and keyword arguments

An argument may have a default value, written after its type. A caller may omit such an argument.

A caller may pass any argument by name, as `name=value`, in any order after the positional arguments. Two markers in the argument list restrict this:

- Arguments before a `/` can be passed only by position.
- Arguments after a `*` can be passed only by name.

```mojo
def greet(name: String, greeting: String = "Hello", *, punct: String = "!") -> String:
    return greeting + ", " + name + punct


def main():
    print(greet("Ada"))                       # Hello, Ada!
    print(greet("Ada", "Hi"))                 # Hi, Ada!
    print(greet(greeting="Yo", name="Bob"))   # Yo, Bob!
    print(greet("Cy", punct="?"))             # Hello, Cy?
```

The riscos package uses defaults widely. [`Window.create`](../riscos/07-desktop-applications.md#windowcreate) has seven arguments, of which only the title, width and height are needed.

## Variadic arguments

### *args

```
def f(*values: Type)
```

Takes any number of positional arguments of one type. Inside the function, `values` can be iterated and indexed, and `len(values)` is their number.

```mojo
def total(*xs: Int) -> Int:
    var t = 0
    for x in xs:
        t += x
    return t


def main():
    print(total(1, 2, 3, 4))
```

[`riscos.swi.call`](../riscos/02-swi.md#call) takes a SWI's registers this way: `call(0x42)` or `call("OS_File", 17, name)`.

An argument list with mixed types uses a parameter pack, `*values: *Ts`, as `print` does. See [variadic parameters](11-compile-time-programming.md#variadic-parameters).

See also: [**kwargs](#kwargs).

### **kwargs

```
def f(var **options: Type)
```

Takes any number of keyword arguments of one type. The convention must be `var`. Without it, the compiler reports `variadic keyword arguments only support the 'var' convention`. Inside the function, `options` behaves as a dictionary from names to values. Reading a value by key can raise, so the function is declared `raises`.

```mojo
def count_options(var **opts: Int) raises -> Int:
    var t = 0
    for k in opts.keys():
        t += opts[k]
    return t


def main() raises:
    print(count_options(width=640, height=480))
```

See also: [*args](#args).

## Overloading

Several functions may share a name if their argument lists differ in the types or number of arguments. The compiler chooses the one that best matches a call.

```mojo
def show(x: Int):
    print("an Int:", x)


def show(x: String):
    print("a String:", x)


def main():
    show(42)
    show("forty-two")
```

[`riscos.swi.call`](../riscos/02-swi.md#call) is overloaded this way, on whether the SWI is given by number or by name. A call that matches more than one overload equally well is an error.

## Nested functions and closures

A function may be declared inside another. A nested function that uses none of the outer function's variables needs nothing more:

```mojo
def main():
    def square(x: Int) -> Int:
        return x * x
    print(square(12))
```

A nested function that uses the outer function's variables is a closure, and must state how it captures them. Using one without doing so causes the error `Could not infer capture convention of the captured value`.

### capturing

```
def name(arguments) capturing [-> Type]:
```

The effect `capturing` lets the nested function use any variable of the outer function, by reference. Changes it makes are visible to the outer function.

```mojo
def main():
    var clicks = 0
    def click() capturing:
        clicks += 1
    click()
    click()
    print(clicks)        # 2
```

See also: [Nested functions and closures](#nested-functions-and-closures), [Parameters](11-compile-time-programming.md#parameters).

### Capture lists

```
def name(arguments) {convention name, ...} [-> Type]:
```

A capture list names the captured variables, each with its convention: `imm` to read it, `mut` to change it, `var` to take its own copy.

```mojo
def main():
    var step = 10
    var total = 0
    def add() {imm step, mut total}:
        total += step
    add()
    add()
    print(total)         # 20
```

## Functions as values

A function can be passed to another function, either as a run-time value or as a compile-time parameter.

The type of a top-level function as a run-time value is written `def(ArgTypes) thin -> Result`. The effect `thin` marks a plain function that carries no captured state.

```mojo
def apply(f: def(Int) thin -> Int, x: Int) -> Int:
    return f(x)


def inc(x: Int) -> Int:
    return x + 1


def main():
    var g: def(Int) thin -> Int = inc
    print(apply(inc, 1), g(5))
```

A closure is passed as a compile-time parameter, with `capturing` in its type:

```mojo
def apply[f: def(Int) capturing -> Int](x: Int) -> Int:
    return f(x)


def main():
    var k = 10
    def add_k(x: Int) capturing -> Int:
        return x + k
    print(apply[add_k](1))      # 11
```

A [lambda](04-expressions-and-operators.md#lambda) creates a small function value in an expression.

## Function effects

An effect is written after the argument list and before `raises` and `->`. It states something about how the function is called.

| Effect | Meaning |
|---|---|
| `capturing` | The function uses variables of the enclosing function. See [capturing](#capturing) |
| `thin` | A plain function with no captured state, which can be called through a C function pointer |
| `abi("C")` | The function uses the C calling convention. Needed with `@export` |
| `raises` | The function can raise an error. See [raises](09-errors.md#raises) |

## Decorators

A decorator is a line starting with `@` before a declaration. It changes how the compiler treats the declaration.

### @always_inline

```
@always_inline
@always_inline("nodebug")
```

Asks the compiler to insert the function's body into each caller instead of making a call. It is used for small functions that are called often. With `"nodebug"`, the inlined code carries no debug information.

See also: [@no_inline](#no_inline).

### @no_inline

Asks the compiler never to inline the function.

```
@no_inline
def name(arguments) -> Type:
```

The function keeps its own body in the program, so it appears by name in a debugger's backtrace.

```mojo
@no_inline
def slow_square(n: Int) -> Int:
    return n * n


def main():
    print(slow_square(12))      # 144
```

See also: [@always_inline](#always_inline), [@export](#export).

### @export

```
@export("symbol")
def name(arguments) abi("C") -> Type:
```

Makes the function visible to C under the given symbol name, so that C code linked into the program can call it. The function needs the effect `abi("C")`. Without it, the compiler warns `@export requires an explicit 'abi()' effect on the function`. It must not raise. ROSLIN's riscos package does not need this, because SWIs are called from Mojo and not the other way round.

See also: [@no_inline](#no_inline), [@staticmethod](#staticmethod).

### @staticmethod

Marks a method of a struct that has no `self`. It is called on the struct's name, as `File.open_in(name)`. See [static methods](07-structs-and-traits.md#static-methods).

```mojo
@fieldwise_init
struct Point(Copyable, Writable):
    var x: Int
    var y: Int

    @staticmethod
    def origin() -> Self:
        return Self(0, 0)

    def write_to(self, mut writer: Some[Writer]):
        writer.write("(", self.x, ", ", self.y, ")")


def main():
    print(Point.origin())       # (0, 0)
```

See also: [@fieldwise_init](#fieldwise_init), [Self](07-structs-and-traits.md#self-1).

### @fieldwise_init

Gives a struct a constructor that takes one argument for each field, in order. See [@fieldwise_init](07-structs-and-traits.md#fieldwise_init).

```mojo
@fieldwise_init
struct Size(Copyable):
    var width: Int
    var height: Int


def main():
    var s = Size(640, 480)
    print(s.width * s.height)   # 307200
```

See also: [@staticmethod](#staticmethod), [@implicit](#implicit).

### @implicit

Marks a constructor that may be used for implicit conversion. See [implicit conversion](07-structs-and-traits.md#implicit-conversion).

```mojo
struct Celsius(Copyable):
    var degrees: Float64

    @implicit
    def __init__(out self, degrees: Int):
        self.degrees = Float64(degrees)


def describe(t: Celsius) -> String:
    return String(t.degrees, " C")


def main():
    print(describe(21))         # the Int 21 becomes a Celsius
```

See also: [@fieldwise_init](#fieldwise_init).

The decorator `@value` of older Mojo has been removed, and using it causes the error `use of unknown declaration 'value'`. Use `@fieldwise_init` and conform to `Copyable` and `Movable`.

## Recursion

A function may call itself.

```mojo
def factorial(n: Int) -> Int:
    return 1 if n <= 1 else n * factorial(n - 1)


def main():
    print(factorial(20))
```

The stack of a program on the riscos package is below 2 GB, set up by `lowmem.c` before `main` runs. Very deep recursion can still exhaust it. See [limits](../appendix/02-limits.md).

## main

### main

```
def main():
def main() raises:
```

Every program has one function called `main`, which takes no arguments. The program starts by calling it and ends when it returns. [`*Mojo`](../guide/02-the-mojo-command.md) and [!Code](../guide/03-code-ide.md) refuse to build a file that has no `def main(`, with the message `This file has no main(): it is not a program of its own (a project builds it with others)`.

These rules apply to `main`:

- The command-line arguments are read with [`std.sys.argv`](../library/06-system-and-files.md#argv), or with [`riscos.system.args`](../riscos/04-system.md#args), which parses the command line the RISC OS way.
- A `main` that does not raise ends the program with status 0.
- A `main` declared `raises` that lets an error escape prints two lines to standard error and ends the program with status 1. On ROSLIN no stack trace is collected, so the first line is `stack trace was not collected. Enable stack trace collection with environment variable MODULAR_DEBUG=stack-trace-on-error`, and the second is `Unhandled exception caught during execution: ` followed by the error's text.
- [`riscos.system.exit`](../riscos/04-system.md#exit) ends the program immediately with a given status.

A desktop program usually catches errors in `main` itself and shows them in an error box, as the riscos examples do:

```mojo
from riscos.desktop import report_error


def run() raises:
    raise Error("Template 'main' not found")


def main():
    try:
        run()
    except e:
        _ = report_error(String(e), app_name="Example")
```

See also: [raises](09-errors.md#raises), [Errors that end the program](09-errors.md#errors-that-end-the-program).

## See also

- [Structs and traits](07-structs-and-traits.md)
- [Ownership and lifetimes](08-ownership-and-lifetimes.md)
- [Errors and error handling](09-errors.md)
- [Compile-time programming](11-compile-time-programming.md)

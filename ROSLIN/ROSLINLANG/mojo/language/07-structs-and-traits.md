# Structs and traits

A struct is a type that the program defines, consisting of a set of named fields with methods that work on them. A trait is a set of requirements that a struct can meet, so that a function can accept any struct that meets them. Mojo has no classes and no inheritance, and structs and traits are used instead. Every type in the standard library, from `Int` to `List`, is a struct, and so is every type of the riscos package, such as `Regs`, `File` and `Desktop`.

## Declaring a struct

### struct

```
struct Name[parameters](Trait1, Trait2, ...):
    """Docstring."""
    var field: Type
    comptime CONSTANT = value

    def __init__(out self, arguments):
        self.field = ...

    def method(self, arguments) -> Type:
        ...
```

| Part | Meaning |
|---|---|
| `Name` | The struct's name, by convention in capitalised words |
| `[parameters]` | Optional compile-time parameters, which make a generic struct. See [generic structs](#generic-structs) |
| `(Trait1, ...)` | The traits the struct conforms to. Optional |
| `var field: Type` | A field. Every field is declared with its type, and has no default value in the declaration |
| `comptime CONSTANT = value` | A constant that belongs to the struct, read as `Name.CONSTANT` |
| methods | Functions declared with `def` inside the struct |

```mojo
struct Rectangle(Copyable, Writable):
    """A rectangle in OS units, from its bottom left corner."""

    var x: Int
    var y: Int
    var width: Int
    var height: Int

    def __init__(out self, x: Int, y: Int, width: Int, height: Int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def area(self) -> Int:
        return self.width * self.height

    def contains(self, px: Int, py: Int) -> Bool:
        return self.x <= px < self.x + self.width and self.y <= py < self.y + self.height

    def grow(mut self, by: Int):
        self.x -= by
        self.y -= by
        self.width += 2 * by
        self.height += 2 * by


def main():
    var r = Rectangle(100, 100, 400, 300)
    r.grow(10)
    print(r.area(), r.contains(150, 150))
```

These rules apply to structs:

- A struct is declared at the top level of a module. Its fields and methods are fixed when it is compiled, and nothing can be added at run time.
- A constructor must give every field a value before it returns.
- A field is read and written as `value.field`, and inside a method as `self.field`.
- A struct cannot inherit from another struct. To reuse code, give a struct a field of the other type, or write a trait with default methods.

See also: [trait](#trait), [self](#self), [@fieldwise_init](06-functions.md#fieldwise_init).

## Methods

### self

A method's first argument is the value it is called on. By convention it is called `self`, and its convention determines what the method may do:

| First argument | The method may |
|---|---|
| `self` | Read the fields |
| `mut self` | Change the fields |
| `out self` | Create the value: constructors only |
| `deinit self` | Take the value apart: the destructor only |
| `var self` | Consume the value: the caller gives it up |
| `ref self` | Return references into the value, mutable when the caller's value is |

Calling a `mut self` method on a value that is not mutable causes the error `invalid use of mutating method on rvalue`.

```mojo
struct Counter(Copyable):
    var count: Int

    def __init__(out self):
        self.count = 0

    def bump(mut self):
        self.count += 1

    def value(self) -> Int:
        return self.count


def main():
    var c = Counter()
    c.bump()
    c.bump()
    print(c.value())            # 2
```

See also: [Self](#self-1), [Static methods](#static-methods).

### Self

Inside a struct, `Self` is the struct's own type, with its parameters. A method that returns another value of the same type declares `-> Self`. A field of a generic struct whose type is a parameter is written `Self.T`.

```mojo
struct Counter(Copyable):
    var count: Int

    def __init__(out self, count: Int):
        self.count = count

    def plus(self, other: Self) -> Self:
        return Self(self.count + other.count)


def main():
    var a = Counter(2)
    print(a.plus(Counter(3)).count)   # 5
```

See also: [self](#self), [Static methods](#static-methods).

### Static methods

A method marked `@staticmethod` has no `self`. It is called on the struct's name. The riscos package uses static methods for constructors with names, such as `File.open_in`, `SpriteArea.load` and `Window.create`:

```mojo
struct Temperature(Copyable, Writable):
    var kelvin: Float64

    def __init__(out self, kelvin: Float64):
        self.kelvin = kelvin

    @staticmethod
    def from_celsius(c: Float64) -> Temperature:
        return Temperature(c + 273.15)


def main():
    var t = Temperature.from_celsius(20.0)
    print(t.kelvin)
```

## Constructors

### `__init__`

```
def __init__(out self, arguments):
```

A constructor creates a value. It is called by writing the struct's name as a function, as in `Rectangle(0, 0, 10, 10)`. A struct may have several constructors with different arguments, and the compiler chooses one as it does for any [overloaded](06-functions.md#overloading) function. A constructor may raise, as `File.open_in` does when the file is missing.

A constructor may delegate its work to another by assigning to `self`, as `riscos.desktop.Menu` does to turn a `List` of item names into its own string form:

```
def __init__(out self, title: String, items: List[String]):
    ...
    self = Self(title, joined)
```

See also: [@fieldwise_init](#fieldwise_init).

### @fieldwise_init

```
@fieldwise_init
struct Name(...):
```

Gives the struct a constructor that takes one argument for each field, in the order of their declaration. A struct may still declare further constructors.

```mojo
@fieldwise_init
struct Point(Copyable, Writable, Equatable):
    var x: Int
    var y: Int


def main():
    var p = Point(3, 4)
    print(p, p == Point(3, 4))       # Point(x=3, y=4) True
```

See also: [`__init__`](#__init__).

### Implicit conversion

A constructor marked `@implicit` with one argument lets a value of that argument's type be used where the struct is expected:

```mojo
struct Metres(Copyable):
    var v: Float64

    @implicit
    def __init__(out self, v: Float64):
        self.v = v


def show(m: Metres):
    print(m.v, "m")


def main():
    show(2.5)          # 2.5 becomes Metres(2.5)
```

The standard library uses this so that, for example, a string literal can be used where a `String` is expected.

## Lifecycle methods

Three special methods control how a value is copied, moved and destroyed. The [ownership chapter](08-ownership-and-lifetimes.md) describes when each runs.

| Method | Signature | Runs when |
|---|---|---|
| Copy constructor | `def __init__(out self, *, copy: Self)` | The value is copied: `.copy()`, or an implicit copy |
| Move constructor | `def __init__(out self, *, deinit move: Self)` | The value is moved with `^`, or the compiler moves it |
| Destructor | `def __deinit__(deinit self)` | The value's life ends |

For a struct that conforms to `Copyable` or `Movable`, the compiler writes the copy and move constructors itself, field by field. A struct defines its own when copying or moving needs more, for example when it owns memory that a copy must duplicate. Writing one that the compiler would also write, with the same signature, causes the error `redefinition of function '__init__' with identical signature`.

A struct that owns a resource frees it in `__deinit__`. The riscos package does this throughout: a `Regs` frees its register block and its string copies, a `File` closes its RISC OS file, a `Font` loses its font handle, and a `Desktop` calls Wimp_CloseDown.

```mojo
struct Resource(Movable):
    var name: String

    def __init__(out self, name: String):
        self.name = name
        print("claimed", name)

    def __deinit__(deinit self):
        print("released", self.name)


def main():
    var r = Resource("buffer")
    print("working")
```

The older names `__copyinit__`, `__moveinit__` and `__del__` are not part of this language. `__del__` produces the warning `'__del__' is deprecated; use '__deinit__'`.

## Special methods

A struct supports an operator or a built-in function by defining the special method for it. This table lists them.

| Category | Methods | Used by |
|---|---|---|
| Arithmetic | `__add__`, `__sub__`, `__mul__`, `__truediv__`, `__floordiv__`, `__mod__`, `__pow__`, `__matmul__` | `+ - * / // % ** @` |
| Arithmetic, right-hand | `__radd__`, `__rsub__`, `__rmul__` and the rest | `x + y` when `x` has no `__add__` for `y` |
| Arithmetic in place | `__iadd__`, `__isub__`, `__imul__` and the rest | `+=` and the other augmented assignments |
| Unary | `__neg__`, `__pos__`, `__invert__` | `-x`, `+x`, `~x` |
| Bitwise | `__and__`, `__or__`, `__xor__`, `__lshift__`, `__rshift__` | `& \| ^ << >>` |
| Comparison | `__eq__`, `__ne__`, `__lt__`, `__le__`, `__gt__`, `__ge__` | `== != < <= > >=` |
| Identity | `__is__`, `__isnot__` | `is`, `is not` |
| Membership | `__contains__` | `in`, `not in` |
| Subscript | `__getitem__`, `__setitem__` | `x[i]`, `x[i] = v`, slices |
| Length | `__len__` | `len(x)` |
| Truth | `__bool__` | `if x`, `not x`, `Bool(x)` |
| Conversion | `__int__`, `__float__`, `__index__` | `Int(x)`, `Float64(x)`, indexing |
| Iteration | `__iter__`, and `__next__` on the iterator | `for` |
| Reversal | `__reversed__` | `reversed(x)` |
| Hashing | `__hash__` | `hash(x)`, keys of `Dict` and `Set` |
| Calling | `__call__` | `x(arguments)` |
| Context | `__enter__`, `__exit__` | `with` |
| Text | `write_to`, `write_repr_to` | `print`, `String(x)`, `repr(x)` |

```mojo
@fieldwise_init
struct Vec(Copyable, Writable):
    var x: Float64
    var y: Float64

    def __add__(self, other: Self) -> Self:
        return Vec(self.x + other.x, self.y + other.y)

    def __mul__(self, k: Float64) -> Self:
        return Vec(self.x * k, self.y * k)

    def write_to(self, mut writer: Some[Writer]):
        writer.write("(", self.x, ", ", self.y, ")")


def main():
    var v = Vec(1.0, 2.0) + Vec(0.5, 0.5) * 2.0
    print(v)              # (2.0, 3.0)
```

## Traits

### trait

```
trait Name(BaseTrait, ...):
    comptime MEMBER: Type
    def required(self, arguments) -> Type: ...
    def with_default(self) -> Type:
        ...
```

A trait lists methods, and compile-time members, that a conforming struct must have. A method whose body is `...` is required. A method with a body is a default, which a struct may keep or replace. A trait may build on other traits, listed in parentheses.

A struct conforms to a trait by naming it in its declaration and providing what the trait requires. The compiler checks this.

```mojo
trait Shape:
    def area(self) -> Float64: ...

    def describe(self) -> String:
        return "a shape of area " + String(self.area())


@fieldwise_init
struct Square(Shape, Copyable):
    var side: Float64

    def area(self) -> Float64:
        return self.side * self.side


@fieldwise_init
struct Circle(Shape, Copyable):
    var r: Float64

    def area(self) -> Float64:
        return 3.141592653589793 * self.r * self.r


def show[T: Shape](s: T):
    print(s.describe())


def main():
    show(Square(2.0))
    show(Circle(1.0))
```

The riscos package's [`WimpApp`](../riscos/07-desktop-applications.md#wimpapp) is a trait of this kind. Each of its fourteen handlers has a default, so an application defines only the ones it needs.

See also: [struct](#struct), [The standard traits](../library/07-traits.md).

### Using a trait

A function accepts any conforming type in one of two ways:

- With a compile-time parameter: `def show[T: Shape](s: T)`. The parameter `T` can be named again in the function, for example for a second argument of the same type.
- With `Some`: `def show(s: Some[Shape])`. This is shorter when the type is needed only once.

In either case the compiler generates a separate copy of the function for each type it is called with, so the choice has no cost at run time.

Several traits are combined with `&`: `T: Copyable & Comparable`. Naming a trait together with one it already implies, such as `Copyable & Movable` (every `Copyable` is `Movable`), produces the warning `redundant trait composition`.

```mojo
trait Shape:
    def area(self) -> Float64:
        ...


@fieldwise_init
struct Square(Copyable, Shape):
    var side: Float64

    def area(self) -> Float64:
        return self.side * self.side


def bigger[T: Shape](a: T, b: T) -> Float64:
    return max(a.area(), b.area())


def show(s: Some[Shape]):
    print("area", s.area())


def main():
    show(Square(2.0))                          # area 4.0
    print(bigger(Square(2.0), Square(3.0)))    # 9.0
```

See also: [The standard traits](../library/07-traits.md), [Compile-time programming](11-compile-time-programming.md).

## The standard traits

These are the traits most often named in programs. The [traits chapter](../library/07-traits.md) lists them all, with what each requires.

| Trait | A conforming type |
|---|---|
| `Movable` | can be moved |
| `Copyable` | can be copied explicitly with `.copy()`. Implies `Movable` |
| `ImplicitlyCopyable` | is copied implicitly on assignment. Implies `Copyable` |
| `Deinitable` | can be destroyed. A field whose type is a parameter must have this |
| `Defaultable` | has a constructor with no arguments |
| `Writable` | can be printed and converted to a `String` |
| `Equatable` | can be compared with `==` and `!=` |
| `Comparable` | can be ordered with `<` and the rest. Implies `Equatable` |
| `Hashable` | can be hashed, and so be a key of a `Dict` or an element of a `Set` |
| `Sized` | has a length, for `len` |
| `Boolable` | can be used as a condition |
| `Intable`, `Floatable` | can be converted with `Int()` or `Float64()` |
| `Iterable`, `Iterator` | can be looped over with `for` |

`Writable` and `Equatable` have default methods that work field by field, so a simple struct conforms by naming them, without writing any methods. The default `write_to` writes `Point(x=1, y=2)`.

## Generic structs

A struct with compile-time parameters is generic, so one declaration serves many types. Each use names the parameters in square brackets, as in `List[Int]` or `Dict[String, Int]`.

```mojo
struct Pair[T: Copyable & Writable & Deinitable](Copyable, Writable):
    var first: Self.T
    var second: Self.T

    def __init__(out self, first: Self.T, second: Self.T):
        self.first = first.copy()
        self.second = second.copy()

    def swapped(self) -> Self:
        return Self(self.second, self.first)


def main():
    var p = Pair[Int](1, 2)
    print(p.swapped())
```

A field whose type is a parameter needs that parameter to be `Deinitable`, so that the struct can be destroyed. Omitting it causes the error `field 'first' has non-'Deinitable' type 'T'`.

## See also

- [Functions](06-functions.md)
- [Ownership and lifetimes](08-ownership-and-lifetimes.md)
- [Compile-time programming](11-compile-time-programming.md)
- [Standard traits](../library/07-traits.md)

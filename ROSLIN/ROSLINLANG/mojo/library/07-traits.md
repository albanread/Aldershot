# Standard traits

A trait names a set of methods that a type provides. The standard library's traits describe what its functions and collections require of a type: `sort` needs `Comparable` elements, `print` needs `Writable` values, and a `Dict` needs keys that are `KeyElement`. A struct conforms to a trait by naming it in its declaration and defining its required methods. See [traits](../language/07-structs-and-traits.md#traits) for how traits are declared and used.

The traits below are in the prelude unless another module is named.

## Lifecycle traits

### AnyType

The trait every type conforms to. A parameter `T: AnyType` accepts any type at all.

```mojo
def count_args[*Ts: AnyType](*args: *Ts) -> Int:
    return len(args)


def main():
    print(count_args(1, "two", 3.0))    # 3
```

See also: [Movable](#movable), [Copyable](#copyable).

### Movable

```
def __init__(out self, *, deinit move: Self)
```

The type can be moved, with `^` or by the compiler. The compiler generates the move constructor for a struct that names `Movable` and does not define one. Almost every struct is `Movable`.

See also: [AnyType](#anytype), [Copyable](#copyable).

### Copyable

```
def __init__(out self, *, copy: Self)
def copy(self) -> Self
```

The type can be copied explicitly, with `.copy()`. It implies `Movable`. The compiler generates the copy constructor, field by field, for a struct that names `Copyable` and does not define one.

See also: [Movable](#movable), [ImplicitlyCopyable](#implicitlycopyable).

### ImplicitlyCopyable

The type is copied whenever it is assigned or passed as an owned argument, with no `.copy()`. It implies `Copyable`. `Int`, `Float64`, `Bool`, `String` and pointers are `ImplicitlyCopyable`. A `comptime` constant of a struct type can be used at run time only if the struct is.

```mojo
def main():
    var a = 5
    var b = a          # Int is ImplicitlyCopyable: b is a copy
    b += 1
    print(a, b)        # 5 6
```

See also: [Copyable](#copyable), [Copy](../language/08-ownership-and-lifetimes.md#copy).

### Deinitable

```
def __deinit__(deinit self)
```

The type can be destroyed. A struct field whose type is a parameter needs it, so that the struct can be destroyed, as in `struct Box[T: Copyable & Deinitable]`.

See also: [ImplicitlyCopyable](#implicitlycopyable), [Defaultable](#defaultable).

### Defaultable

```
def __init__(out self)
```

The type has a constructor with no arguments.

See also: [Deinitable](#deinitable), [RegisterPassable](#registerpassable-trivialregisterpassable).

### RegisterPassable, TrivialRegisterPassable

The type is small enough to pass in registers, and for `TrivialRegisterPassable`, has no copy, move or destructor logic. These matter for C calls. Claiming them for a large struct produces wrong results without any error, so leave them to the standard library's own types.

See also: [Defaultable](#defaultable).

## Text traits

### Writable

```
def write_to(self, mut writer: Some[Writer])
def write_repr_to(self, mut writer: Some[Writer])
```

The type can be written as text: by `print`, by `String(x)`, by `repr(x)` (with `write_repr_to`), and into a template string. Both methods have defaults that write the struct's name and each field, as `Point(x=1, y=2)`, so a struct whose fields are all `Writable` conforms by naming the trait. A struct writes its own form by defining `write_to`:

```mojo
@fieldwise_init
struct Box(Writable):
    var x0: Int
    var y0: Int
    var x1: Int
    var y1: Int

    def write_to(self, mut writer: Some[Writer]):
        writer.write(self.x0, ",", self.y0, " to ", self.x1, ",", self.y1)


def main():
    print(Box(0, 0, 640, 480))        # 0,0 to 640,480
```

See also: [Writer](#writer).

### Writer

```
def write(mut self, *values)
def write_string(mut self, s: StringSlice)
```

Something that text can be written to, such as `String`, `FileHandle` or standard output. A `write_to` method takes one.

See also: [Writable](#writable).

## Comparison traits

### Equatable

```
def __eq__(self, other: Self) -> Bool
def __ne__(self, other: Self) -> Bool
```

The type can be compared with `==` and `!=`. The default `__eq__` compares every field, so a struct whose fields are all `Equatable` conforms by naming the trait.

See also: [Comparable](#comparable).

### Comparable

```
def __lt__(self, other: Self) -> Bool
def __le__ ...  def __gt__ ...  def __ge__ ...
```

The type can be ordered. It implies `Equatable`. Only `__lt__` is required, because the other three have defaults built on it. `sort`, `min`, `max` and `BinaryHeap` need it.

See also: [Equatable](#equatable), [Hashable](#hashable).

### Hashable

```
def __hash__[H: Hasher](self, mut hasher: H)
```

The type can be hashed, with `hash(x)`. The method feeds the value's parts to a hasher.

See also: [Comparable](#comparable), [KeyElement](#keyelement).

### KeyElement

The type can be a key of a `Dict` or an element of a `Set`, because it is `Copyable`, `Hashable` and `Equatable`.

```mojo
def first_key[K: KeyElement](d: Dict[K, Int]) raises -> K:
    for k in d.keys():
        return k.copy()
    raise Error("empty")


def main() raises:
    var d = Dict[String, Int]()
    d["one"] = 1
    print(first_key(d))        # one
```

See also: [Hashable](#hashable), [Dict](04-collections.md#dict).

### Identifiable

```
def __is__(self, other: Self) -> Bool
def __isnot__(self, other: Self) -> Bool
```

The type supports `is` and `is not`.

See also: [KeyElement](#keyelement).

## Conversion traits

### Boolable

```
def __bool__(self) -> Bool
```

The type can be used as a condition, in `if`, `while`, `and`, `or` and `not`, and be converted with `Bool(x)`.

See also: [Intable](#intable).

### Intable

```
def __int__(self) -> Int
```

The type can be converted with `Int(x)`. `IntableRaising` is the same with a conversion that may raise, as a `String`'s does.

See also: [Boolable](#boolable), [Floatable](#floatable).

### Floatable

```
def __float__(self) -> Float64
```

The type can be converted with `Float64(x)`. `FloatableRaising` is the same with a conversion that may raise.

See also: [Intable](#intable), [Indexer](#indexer).

### Indexer

```
def __index__(self) -> Int
```

The type can be used as an index into a list or array. Every integer type is an `Indexer`.

See also: [Floatable](#floatable).

## Size and iteration traits

### Sized

```
def __len__(self) -> Int
```

The type has a length, for `len(x)`. `SizedRaising` is the same with a `__len__` that may raise.

See also: [Iterable](#iterable).

### Iterable

```
comptime IteratorType: Iterator
def __iter__(ref self) -> IteratorType
```

The type can be looped over with `for`. `__iter__` returns an iterator over the value's elements. `IterableOwned` is the same for an `__iter__(var self)` that consumes the value.

See also: [Sized](#sized), [Iterator](#iterator).

### Iterator

```
comptime Element: Movable
def __next__(mut self) raises StopIteration -> Element
```

The type produces a sequence of values, one each time `__next__` is called, and raises `StopIteration` at the end. A `for` loop calls `__next__` until then.

```mojo
struct Countdown(Iterator, Iterable):
    comptime Element = Int
    comptime IteratorType[origin: Origin] = Self
    var n: Int

    def __init__(out self, n: Int):
        self.n = n

    def __iter__(ref self) -> Self:
        return Self(self.n)

    def __next__(mut self) raises StopIteration -> Int:
        if self.n <= 0:
            raise StopIteration()
        self.n -= 1
        return self.n + 1


def main():
    for i in Countdown(3):
        print(i, end=" ")        # 3 2 1
    print()
```

See also: [Iterable](#iterable), [ReversibleRange](#reversiblerange).

### ReversibleRange

The type can be given to `reversed`.

```mojo
def main():
    for i in reversed(range(3)):
        print(i)               # 2, then 1, then 0
```

See also: [reversed](01-built-in-functions.md#reversed).

## Arithmetic traits

These are in `std.math`, and describe the types that its generic functions accept. The prelude imports `Absable`, `Powable` and `Roundable`.

| Trait | Method | Used by |
|---|---|---|
| `Absable` | `__abs__` | `abs` |
| `Powable` | `__pow__` | `pow`, `**` |
| `Roundable` | `__round__` | `round` |
| `Floorable` | `__floor__` | `floor` |
| `Ceilable` | `__ceil__` | `ceil` |
| `Truncable` | `__trunc__` | `trunc` |
| `CeilDivable` | `__ceildiv__` | `ceildiv` |
| `DivModable` | `__divmod__` | `divmod` |

## The riscos package's traits

The riscos package defines one trait, [`WimpApp`](../riscos/07-desktop-applications.md#wimpapp), to which a desktop application's struct conforms.

## See also

- [Structs and traits](../language/07-structs-and-traits.md)
- [Collections](04-collections.md)

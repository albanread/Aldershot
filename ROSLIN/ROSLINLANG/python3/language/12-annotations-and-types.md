# Annotations and types

Python is dynamically typed, which means that a name can refer to an object of any type, and types are checked only when an operation runs. Python also lets you write **annotations**, which describe the types that a variable, parameter or result is meant to have. The interpreter keeps annotations but does not check them. Separate tools read them to find mistakes. This chapter describes how to write annotations, how they are evaluated, and the syntax for generic functions, generic classes and type aliases.

## Writing annotations

| Where | Form | Example |
|---|---|---|
| A parameter | `name: annotation` | `def f(count: int)` |
| A parameter with a default | `name: annotation = default` | `def f(count: int = 0)` |
| `*args`, `**kwargs` | `*args: annotation` | `def f(*args: str, **kw: int)` |
| A return value | `-> annotation` before the colon | `def f() -> bool:` |
| A variable | `name: annotation`, with or without a value | `total: float = 0.0` |

```python
def mean(values: list[float]) -> float:
    return sum(values) / len(values)

limit: int = 10
names: dict[str, int] = {}
```

An annotation can be any expression. Types are the usual choice:

| Annotation | Meaning |
|---|---|
| `int`, `str`, `Point` | An instance of the class |
| `list[int]`, `dict[str, float]`, `tuple[int, str]` | A container with items of those types |
| `tuple[int, ...]` | A tuple of any length, all of `int` |
| `int \| None` | An `int` or `None` |
| `collections.abc.Iterable[str]`, `Callable[[int], str]` | Any object with that behaviour |
| `typing.Any` | Any type at all |

## When annotations are evaluated

Annotations are not evaluated when the function, class or module is defined. Python keeps the code of each annotation, and evaluates it the first time the annotations are requested. An annotation can therefore name a class that is defined further down the file:

```python
class Node:
    def add(self, child: Node) -> Node:     # Node is not finished yet: allowed
        return child

print(Node.add.__annotations__)
```

The annotations of a function, class or module are read in these ways:

| Way | Result |
|---|---|
| `obj.__annotations__` | A dictionary from names to the evaluated annotations. An undefined name raises `NameError` at this point. |
| `annotationlib.get_annotations(obj)` | The same dictionary |
| `annotationlib.get_annotations(obj, format=annotationlib.Format.FORWARDREF)` | The values, with each undefined name replaced by a `ForwardRef` object |
| `annotationlib.get_annotations(obj, format=annotationlib.Format.STRING)` | The source text of each annotation, as a string |

```python
import annotationlib

def f(x: Undefined) -> int:
    return 1

print(annotationlib.get_annotations(f, format=annotationlib.Format.STRING))
# {'x': 'Undefined', 'return': 'int'}
```

`from __future__ import annotations` at the top of a module makes every annotation in it a string at once.

Annotations of local variables inside a function are not kept at all.

## Type aliases

### type

```
type Name = expression
type Name[T, ...] = expression
```

The `type` statement defines a **type alias**, which is a name for a type expression. The expression is evaluated only when the alias's `__value__` attribute is read, so it can refer to names defined later, and to the alias itself.

```python
type Vector = list[float]
type Tree = dict[str, Tree] | str

def scale(v: Vector, k: float) -> Vector:
    return [x * k for x in v]

print(Vector.__value__)       # list[float]
```

`type` is a [soft keyword](01-lexical-structure.md#soft-keywords), so `type(x)` is still the built-in function.

## Generic functions and classes

A function, class or type alias can declare **type parameters** in square brackets after its name. A type parameter stands for a type that the caller chooses, so that annotations can state, for example, that a function returns the same type it is given.

```python
def first[T](items: list[T]) -> T:
    return items[0]

class Stack[T]:
    def __init__(self) -> None:
        self.items: list[T] = []
    def push(self, item: T) -> None:
        self.items.append(item)
    def pop(self) -> T:
        return self.items.pop()

s = Stack[int]()
s.push(3)
print(first(["a", "b"]), s.pop())
```

| Form | Declares |
|---|---|
| `[T]` | A type variable |
| `[T: int]` | A type variable bounded by `int`: `int` or a subclass |
| `[T: (int, str)]` | A type variable that is exactly `int` or exactly `str` |
| `[T = int]` | A type variable with a default |
| `[*Ts]` | A type variable tuple, for any number of types |
| `[**P]` | A parameter specification, for the parameters of a callable |

Python creates these objects when the definition runs. `T` is a `typing.TypeVar`, `Ts` is a `typing.TypeVarTuple` and `P` is a `typing.ParamSpec`. Their bounds and defaults, like annotations, are evaluated only when they are requested. The names are visible only inside the definition.

## The typing module

The `typing` module provides the names that annotations use beyond the built-in classes. The most commonly used are these:

| Name | Use |
|---|---|
| `Any` | A value of any type |
| `Optional[X]` | The same as `X \| None` |
| `Union[X, Y]` | The same as `X \| Y` |
| `Callable[[A, B], R]` | A callable that takes `A` and `B` and returns `R` |
| `Literal["r", "w"]` | One of the given values |
| `Final` | A name that must not be rebound |
| `ClassVar[X]` | A class attribute, in a class body |
| `TypedDict` | A dictionary with a fixed set of keys, each with its own type |
| `NamedTuple` | A tuple class with named, typed fields |
| `Protocol` | A type that any class with the right methods matches |
| `Self` | The type of the enclosing class, in a method |
| `overload` | Declares several signatures for one function |
| `cast(T, value)` | Returns `value` unchanged, and tells a checker to treat it as `T` |
| `TYPE_CHECKING` | `False` when the program runs; `True` for a type checker |

```python
from typing import NamedTuple, Literal

class Size(NamedTuple):
    width: int
    height: int

Mode = Literal["r", "w"]

def open_as(path: str, mode: Mode = "r") -> Size:
    return Size(640, 360)

print(open_as("pane"))        # Size(width=640, height=360)
```

## Checking types

The interpreter ignores annotations when it runs a program, so a wrong type is detected only when an operation fails. To check annotations before running a program, a separate type checker is needed. No type checker is part of the standard library or of `!Python3`. At run time, `isinstance()` checks a value's class:

```python
def area(w: int, h: int) -> int:
    if not isinstance(w, int) or not isinstance(h, int):
        raise TypeError("area() needs two integers")
    return w * h
```

## See also

- [Functions](06-functions.md#annotations)
- [Classes](07-classes.md)
- [The module catalogue](../library/10-module-catalogue.md)

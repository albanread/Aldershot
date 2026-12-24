# Classes

A class defines a new type of object. Its instances share the class's methods and have their own attributes. This chapter describes how to define a class, how instances and attributes work, inheritance, special methods, properties and descriptors, and metaclasses.

## Defining a class

### class

```
class Name:
    suite

class Name(Base1, Base2, keyword=value):
    suite

class Name[T]:
    suite
```

`class` runs the suite in a new scope, then creates a class object from the names that the suite bound, and binds the class to `Name`. Functions defined in the suite become the class's **methods**. Other names become **class attributes**, shared by every instance.

```python
class Point:
    """A point on a plane."""
    dimensions = 2                     # a class attribute

    def __init__(self, x, y):          # called to initialise each instance
        self.x = x                     # instance attributes
        self.y = y

    def distance_to(self, other):      # a method
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5

a = Point(0, 0)
b = Point(3, 4)
print(a.distance_to(b))       # 5.0
print(Point.dimensions)       # 2
```

The bases in parentheses are the classes this one inherits from. Without them, the base is `object`. Keyword arguments in the parentheses are passed to the metaclass and to `__init_subclass__`. The form `class Name[T]:` declares type parameters, as [Annotations and types](12-annotations-and-types.md#generic-functions-and-classes) describes.

## Instances

Calling a class creates an instance:

1. Python calls the class's `__new__(cls, ...)` with the arguments. The default, from `object`, creates an empty instance.
2. If `__new__` returned an instance of the class, Python calls its `__init__(self, ...)` with the same arguments.
3. The call returns the instance.

`__init__` must return `None`. Its purpose is to set the attributes of the new instance.

### self

A method's first parameter receives the instance through which the method was called. By convention it is named `self`. `a.distance_to(b)` is the same as `Point.distance_to(a, b)`. Looking up a function through an instance returns a **bound method**, which remembers the instance.

```python
m = b.distance_to
print(m(a))           # 5.0: self is b
```

## Attributes

Each instance has its own namespace, in its `__dict__` attribute. Looking up `obj.name` searches, in order:

1. A data descriptor named `name` in the class or its bases, such as a [property](#properties).
2. The instance's own `__dict__`.
3. The class and its bases, in the [method resolution order](#method-resolution-order).
4. The class's `__getattr__` method, if it has one.

If none of these has the name, Python raises `AttributeError: 'Point' object has no attribute 'z'`.

Assigning `obj.name = value` sets the attribute in the instance's own namespace, unless a data descriptor in the class handles the assignment. Assigning to an instance attribute never changes a class attribute of the same name, but hides it for that instance.

```python
a.dimensions = 3
print(a.dimensions, b.dimensions)    # 3 2
```

### \_\_slots\_\_

A class can list its instance attributes in `__slots__`. Its instances then have no `__dict__`, use less memory, and cannot be given other attributes.

```python
class Pixel:
    __slots__ = ("x", "y", "colour")
    def __init__(self, x, y, colour):
        self.x, self.y, self.colour = x, y, colour

p = Pixel(1, 2, 7)
p.size = 3        # AttributeError
```

### Private names

A name written `__name` inside a class body, with two leading underscores and at most one trailing underscore, is changed to `_ClassName__name`. This keeps a class's own attributes separate from those of its subclasses. It is a convenience, not a protection.

## Inheritance

A class that names a base class inherits its methods and class attributes. It can add methods and override inherited ones.

```python
class Shape:
    def __init__(self, name):
        self.name = name
    def area(self):
        return 0
    def describe(self):
        return f"{self.name} with area {self.area()}"

class Square(Shape):
    def __init__(self, side):
        super().__init__("square")
        self.side = side
    def area(self):
        return self.side ** 2

print(Square(3).describe())     # square with area 9
```

`isinstance(obj, Shape)` is true for an instance of `Shape` or of any subclass. `issubclass(Square, Shape)` is true.

### super

`super()` returns an object through which a method of the next class in the method resolution order is called. Inside a method, it needs no arguments. It is the usual way for an overriding method to call the method it overrides. [super](../library/08-object-types.md#super) describes it.

### Multiple inheritance

A class can name several bases. Python then searches for attributes in a single order that respects every class's own order of bases.

```python
class A:
    def hello(self): return "A"
class B(A):
    def hello(self): return "B then " + super().hello()
class C(A):
    def hello(self): return "C then " + super().hello()
class D(B, C):
    pass

print(D().hello())        # B then C then A
print([k.__name__ for k in D.__mro__])   # ['D', 'B', 'C', 'A', 'object']
```

### Method resolution order

The method resolution order, or MRO, is the order in which a class and its bases are searched. It is kept in the class's `__mro__` attribute. Python computes it with the C3 linearisation, in which each class comes before its bases and the bases of each class keep the order in which that class lists them. A set of bases for which no such order exists raises `TypeError: Cannot create a consistent method resolution order (MRO)`.

## Kinds of method

| Kind | Created by | First parameter | Called as |
|---|---|---|---|
| Instance method | A plain `def` in the class | The instance, `self` | `obj.method()` |
| Class method | `@classmethod` | The class, `cls` | `Class.method()` or `obj.method()` |
| Static method | `@staticmethod` | None | `Class.method()` or `obj.method()` |

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @classmethod
    def from_fahrenheit(cls, f):
        return cls((f - 32) * 5 / 9)

    @staticmethod
    def valid(celsius):
        return celsius >= -273.15

t = Temperature.from_fahrenheit(212)
print(t.celsius, Temperature.valid(-300))   # 100.0 False
```

A class method is suited to an alternative constructor, because it creates an instance of whichever class it is called on, including a subclass.

## Properties

A **property** is an attribute that runs methods when it is read, set or deleted. It looks like an ordinary attribute to the code that uses it.

```python
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def radius(self):
        return self._radius

    @radius.setter
    def radius(self, value):
        if value < 0:
            raise ValueError("radius must not be negative")
        self._radius = value

    @property
    def area(self):
        return 3.141592653589793 * self._radius ** 2

c = Circle(2)
print(c.area)
c.radius = -1      # ValueError
```

A property without a setter is read-only, and assigning to it raises `AttributeError`. [property](../library/08-object-types.md#property) describes the built-in.

## Descriptors

A **descriptor** is an object, kept as a class attribute, that controls access to an attribute of the class's instances. It is any object with at least one of the methods `__get__`, `__set__` and `__delete__`. A descriptor with `__set__` or `__delete__` is a **data descriptor**, and takes precedence over the instance's own `__dict__`.

| Method | Called for |
|---|---|
| `__get__(self, instance, owner)` | Reading the attribute. `instance` is `None` when it is read through the class. |
| `__set__(self, instance, value)` | Assigning the attribute |
| `__delete__(self, instance)` | Deleting the attribute |
| `__set_name__(self, owner, name)` | The class being created, with the attribute's name |

Functions, properties, class methods and static methods are all descriptors.

```python
class Positive:
    def __set_name__(self, owner, name):
        self.name = "_" + name
    def __get__(self, instance, owner):
        return getattr(instance, self.name)
    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} must be positive")
        setattr(instance, self.name, value)

class Box:
    width = Positive()
    height = Positive()
    def __init__(self, w, h):
        self.width, self.height = w, h

b = Box(2, 3)
b.height = 0       # ValueError: height must be positive
```

## Special methods

A class takes part in Python's syntax and built-in functions by defining [special methods](02-data-model.md#special-method-names). This example defines a vector type with arithmetic, comparison, a text form and iteration:

```python
class Vector:
    __match_args__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y
    def __repr__(self):
        return f"Vector({self.x!r}, {self.y!r})"
    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)
    def __hash__(self):
        return hash((self.x, self.y))
    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)
    def __mul__(self, k):
        return Vector(self.x * k, self.y * k)
    __rmul__ = __mul__
    def __abs__(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5
    def __iter__(self):
        yield self.x
        yield self.y

v = Vector(3, 4)
print(v + v, 2 * v, abs(v), list(v))
```

A class that defines `__eq__` but not `__hash__` has its `__hash__` set to `None`, which makes its instances unhashable. Define `__hash__` as well if the instances should be dictionary keys or set members, and make it agree with `__eq__`.

## Data classes

The `dataclasses` module generates `__init__`, `__repr__` and `__eq__` for a class from its annotated attributes:

```python
from dataclasses import dataclass, field

@dataclass
class Item:
    name: str
    price: float
    tags: list[str] = field(default_factory=list)

i = Item("pen", 1.5)
print(i)                 # Item(name='pen', price=1.5, tags=[])
print(i == Item("pen", 1.5))   # True
```

`@dataclass(frozen=True)` makes the instances immutable and hashable, and `@dataclass(order=True)` adds the order comparisons.

## Class decorators

A decorator can be applied to a class, as to a function. It receives the class and returns the class, or a replacement.

```python
registry = {}

def register(cls):
    registry[cls.__name__] = cls
    return cls

@register
class Plugin:
    pass

print(registry)
```

## Metaclasses

A class is itself an instance of a class, its **metaclass**. The default metaclass is `type`. A class can specify a different one with `metaclass=` in its bases list. The metaclass creates the class object, and can therefore change how classes are created.

```python
class Upper(type):
    def __new__(mcls, name, bases, ns):
        ns = {k.upper() if not k.startswith("__") else k: v for k, v in ns.items()}
        return super().__new__(mcls, name, bases, ns)

class Config(metaclass=Upper):
    debug = True

print(Config.DEBUG)      # True
```

Most needs are met more simply by a class decorator or by `__init_subclass__`, which a base class defines so that it is notified of each new subclass:

```python
class Base:
    kinds = []
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Base.kinds.append(cls.__name__)

class One(Base): pass
class Two(Base): pass
print(Base.kinds)        # ['One', 'Two']
```

## Abstract base classes

The `abc` module defines `ABC` and the decorator `abstractmethod`. A class with abstract methods cannot be instantiated until a subclass overrides them all.

```python
from abc import ABC, abstractmethod

class Reader(ABC):
    @abstractmethod
    def read(self): ...

class Text(Reader):
    def read(self):
        return "text"

print(Text().read())
Reader()     # TypeError: Can't instantiate abstract class Reader without an implementation for abstract method 'read'
```

## See also

- [Objects, values and types](02-data-model.md)
- [Functions](06-functions.md)
- [Object types](../library/08-object-types.md)

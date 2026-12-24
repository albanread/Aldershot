# Object types

This chapter describes the built-in classes that are not numbers, text or containers: the root class `object`, the class of classes `type`, the helpers for writing classes (`super`, `property`, `classmethod` and `staticmethod`), `slice`, and the iterator classes `enumerate`, `zip`, `map`, `filter` and `reversed`.

## Classes and objects

### object

```python
object()
```

`object` is the base of every class. Calling it creates a featureless instance, which has no `__dict__` and so accepts no attributes. Such an instance is useful as a unique marker value. Every class inherits `object`'s default methods: `__repr__`, `__str__`, `__eq__` (identity), `__hash__` (from the identity), `__init__`, `__new__`, `__getattribute__`, `__setattr__`, `__delattr__`, `__dir__`, `__format__`, `__init_subclass__`, `__reduce__` and `__sizeof__`.

```python
MISSING = object()

def lookup(d, key, default=MISSING):
    if key in d:
        return d[key]
    if default is MISSING:
        raise KeyError(key)
    return default
```

Errors: `AttributeError: 'object' object has no attribute 'x'` when an attribute is set on a plain `object()`.

### type

```python
type(object, /)
type(name, bases, dict, /, **kwds)
```

With one argument, returns the type of the object, which is the same as `object.__class__`. With three arguments, creates a new class, as a `class` statement does, where `name` is its name, `bases` is a tuple of base classes and `dict` is its namespace.

```python
print(type(3), type("a"), type(type))     # <class 'int'> <class 'str'> <class 'type'>
Point = type("Point", (), {"x": 0, "y": 0})
print(Point().x)                          # 0
```

To test whether an object is of a type, `isinstance()` is usually better than `type(x) == T`, because it accepts subclasses.

`type` is the default metaclass, so every class is an instance of it. Its method `mro()` returns the method resolution order as a list.

See also: [isinstance](01-built-in-functions.md#isinstance), [Metaclasses](../language/07-classes.md#metaclasses).

### super

```python
super()
super(type, object_or_type)
```

Returns a proxy object that finds methods in the classes after `type` in the method resolution order of `object_or_type`. Inside a method, with no arguments, it uses the current class and the method's first argument. Its common use is to call the overridden method of a base class.

```python
class Logged(list):
    def append(self, item):
        print("adding", item)
        super().append(item)

items = Logged()
items.append(3)
print(items)       # [3]
```

In multiple inheritance, `super()` calls the next class in the method resolution order, which is not always a base of the current class. For that to work, each class in the chain should call `super()` too.

Errors: `RuntimeError: super(): no arguments` when the no-argument form is used outside a method.

See also: [Inheritance](../language/07-classes.md#inheritance).

### property

```python
property(fget=None, fset=None, fdel=None, doc=None)
```

Returns a property, which is a [descriptor](../language/07-classes.md#descriptors) that runs `fget` when the attribute is read, `fset` when it is assigned, and `fdel` when it is deleted. It is normally used as a decorator. The property's `setter` and `deleter` methods return a copy with that function added.

```python
class Account:
    def __init__(self):
        self._balance = 0

    @property
    def balance(self):
        """The balance, in pence."""
        return self._balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("no overdrafts")
        self._balance = value

a = Account()
a.balance = 500
print(a.balance)
```

Errors: `AttributeError: property 'balance' of 'Account' object has no setter` when a read-only property is assigned.

See also: [Properties](../language/07-classes.md#properties), [functools.cached_property](19-functional-modules.md#functoolscached_property).

### classmethod

```python
@classmethod
def method(cls, ...): ...
```

Creates a method that receives the class, not the instance, as its first argument. It can be called on the class or on an instance. It is suitable for alternative constructors.

```python
import datetime

class Event:
    def __init__(self, when):
        self.when = when
    @classmethod
    def today(cls):
        return cls(datetime.date.today())

print(Event.today().when)
```

See also: [Kinds of method](../language/07-classes.md#kinds-of-method).

### staticmethod

```python
@staticmethod
def method(...): ...
```

Creates a method that receives no automatic first argument. It is a plain function kept in the class's namespace.

```python
class Units:
    @staticmethod
    def os_to_pixels(os_units):
        return os_units // 2

print(Units.os_to_pixels(1280))    # 640
```

See also: [classmethod](#classmethod).

### slice

```python
slice(stop, /)
slice(start, stop, step=None, /)
```

Returns a slice object, which is what the notation `a[start:stop:step]` creates. A slice object can be kept and used later as an index.

```python
FIELD = slice(2, 5)
print("ABCDEFG"[FIELD], [0, 1, 2, 3, 4, 5][FIELD])    # CDE [2, 3, 4]
```

A slice has read-only attributes `start`, `stop` and `step`, and the method `indices(length)`, which returns the `(start, stop, step)` that the slice gives for a sequence of that length.

```python
print(slice(None, None, -1).indices(5))    # (4, -1, -1)
```

## Iterator classes

Each of these classes takes iterables and returns an iterator, which computes its items on demand and can be used once.

### enumerate

```python
enumerate(iterable, start=0)
```

Returns an iterator of pairs, each a count, starting at `start`, and the next item of the iterable.

```python
for number, line in enumerate(["first", "second"], start=1):
    print(number, line)
```

### zip

```python
zip(*iterables, strict=False)
```

Returns an iterator of tuples. The first tuple holds the first item of each iterable, the second the second items, and so on. It stops when the shortest iterable is exhausted. With `strict=True`, iterables of different lengths raise `ValueError`.

```python
names, ages = ["ann", "bob"], [31, 25]
print(list(zip(names, ages)))          # [('ann', 31), ('bob', 25)]
print(dict(zip(names, ages)))          # {'ann': 31, 'bob': 25}
rows = [(1, 2, 3), (4, 5, 6)]
print(list(zip(*rows)))                # [(1, 4), (2, 5), (3, 6)]: transposed
```

Errors: `ValueError: zip() argument 2 is shorter than argument 1`, with `strict=True`.

See also: [itertools.zip_longest](19-functional-modules.md#itertoolszip_longest).

### map

```python
map(function, iterable, /, *iterables, strict=False)
```

Returns an iterator that applies `function` to each item of the iterable. With several iterables, `function` takes one argument from each, and the iterator stops at the shortest. `strict=True` requires equal lengths.

```python
print(list(map(str.upper, ["a", "b"])))          # ['A', 'B']
print(list(map(pow, [2, 3], [5, 2])))            # [32, 9]
```

A list comprehension is often clearer: `[s.upper() for s in words]`.

### filter

```python
filter(function, iterable, /)
```

Returns an iterator of the items of the iterable for which `function(item)` is true. If `function` is `None`, it keeps the items that are themselves true.

```python
print(list(filter(str.isdigit, ["1", "a", "22"])))    # ['1', '22']
print(list(filter(None, [0, 1, "", "x"])))           # [1, 'x']
```

See also: [itertools.filterfalse](19-functional-modules.md#itertoolsfilterfalse).

### reversed

```python
reversed(sequence, /)
```

Returns an iterator over the items of a sequence, from the last to the first. The object must have `__reversed__`, or `__len__` and `__getitem__`. Dictionaries and their views can be reversed too.

```python
print(list(reversed([1, 2, 3])), "".join(reversed("abc")))    # [3, 2, 1] cba
```

Errors: `TypeError: 'set' object is not reversible`.

See also: [list.reverse](06-sequences.md#listreverse).

## See also

- [Classes](../language/07-classes.md)
- [Built-in functions](01-built-in-functions.md)
- [Functional and data modules](19-functional-modules.md)

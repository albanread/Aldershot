# Objects, values and types

Every value in Python is an **object**. This chapter describes what an object is, the kinds of object that the language has built in, and how names refer to objects. It also lists the special method names through which a class takes part in the language's operations.

## Objects

Each object has three properties:

| Property | What it is | How to see it |
|---|---|---|
| Identity | A number that never changes while the object exists. No two objects that exist at the same time share it. | `id(obj)`, and the operator `is` |
| Type | The kind of object, which decides its operations and values. It is itself an object. | `type(obj)` |
| Value | The data that the object contains | Depends on the type |

```python
a = [1, 2]
b = a
c = [1, 2]
print(a is b, a is c, a == c)   # True False True
print(type(a))                   # <class 'list'>
```

`a` and `b` name the same object. `c` is a different object with an equal value.

### Mutable and immutable objects

An object whose value can change is **mutable**. Lists, dictionaries, sets and bytearrays are mutable. An object whose value cannot change is **immutable**. Numbers, strings, bytes, tuples, frozensets, `None` and `True` and `False` are immutable.

An immutable container, such as a tuple, can still contain mutable objects. The tuple always contains the same objects, but those objects can change.

### Object lifetime

An object exists for as long as something refers to it. When the last reference is removed, the interpreter frees the object. This build of CPython counts references and frees most objects immediately, and a separate collector frees groups of objects that refer to each other in a cycle. The `gc` module controls the collector.

An object that holds an external resource, such as an open file, should be closed explicitly, with a `with` statement or a `close()` call, rather than left for the interpreter to free.

## Names and binding

A name refers to an object. Binding a name, for example with `=`, makes the name refer to an object and never copies the object.

```python
x = [1, 2, 3]
y = x          # y names the same list
y.append(4)
print(x)       # [1, 2, 3, 4]
```

A name is bound by assignment, `for` loop targets, `with ... as`, `except ... as`, `import`, `def`, `class`, function parameters, the walrus operator `:=`, and names in `case` patterns. [Functions](06-functions.md#scopes) explains where a name is visible.

## The standard type hierarchy

These are the types that the language provides without an import.

```mermaid
flowchart TD
    O["object"] --> N["None, NotImplemented, Ellipsis"]
    O --> Num["Numbers"]
    Num --> I["int and bool"]
    Num --> F["float"]
    Num --> C["complex"]
    O --> Seq["Sequences"]
    Seq --> Imm["str, bytes, tuple, range"]
    Seq --> Mut["list, bytearray"]
    O --> Set["Sets: set, frozenset"]
    O --> Map["Mappings: dict"]
    O --> Call["Callables"]
    O --> Mod["Modules"]
    O --> Cls["Classes and instances"]
```

### None

`None` is the single object of type `NoneType`. It means that there is no value. A function that ends without a `return` statement returns `None`. Its truth value is false. Test for it with `is None`.

```python
result = print("hi")
print(result is None)   # True
```

### NotImplemented

`NotImplemented` is the single object of its type. A special method for a binary operation, such as `__add__`, returns it to indicate that it cannot handle the other operand. Python then tries the other operand's reflected method. Do not use it in a truth test.

### Ellipsis

`Ellipsis` is the single object of its type, written `...`. It is used in slicing by some libraries, as a placeholder in type hints, and as a statement that does nothing in an unfinished function body.

```python
def later():
    ...
```

### Numbers

| Type | Values |
|---|---|
| `int` | Integers of any size |
| `bool` | `True` and `False`, a subtype of `int` with the values 1 and 0 |
| `float` | 64-bit IEEE 754 binary floating-point numbers, including `inf` and `nan` |
| `complex` | Pairs of floats, the real and imaginary parts |

Numbers are immutable. Arithmetic between different numeric types converts the narrower type to the wider one: `int` to `float`, and `float` to `complex`. [Numbers](../library/03-numbers.md) describes the types and their methods.

### Sequences

A sequence contains items in order, numbered from 0. `len(s)` returns the number of items, `s[i]` selects one item, and `s[i:j]` selects a slice.

| Type | Mutable | Items |
|---|---|---|
| `str` | No | Unicode characters, each a `str` of length 1 |
| `bytes` | No | Integers from 0 to 255 |
| `tuple` | No | Any objects |
| `range` | No | Integers in an arithmetic progression, computed on demand |
| `list` | Yes | Any objects |
| `bytearray` | Yes | Integers from 0 to 255 |

[Strings](../library/04-strings.md), [Bytes and buffers](../library/05-bytes-and-buffers.md) and [Lists, tuples and ranges](../library/06-sequences.md) describe them.

### Sets

A set contains distinct **hashable** objects, in no order. An object is hashable when it has a hash value that never changes and it can be compared for equality. Immutable built-in objects are hashable, but lists, dictionaries and sets are not. `set` is mutable and `frozenset` is immutable. [Sets and dictionaries](../library/07-sets-and-dicts.md) describes them.

### Mappings

A mapping associates keys with values. The built-in mapping is `dict`. Its keys must be hashable. A dictionary keeps its items in the order in which they were first inserted.

### Callables

A callable is an object that can be called with `()`. The callable types are:

| Type | Created by |
|---|---|
| Function | `def` or `lambda` |
| Generator function | `def` with `yield` in its body |
| Coroutine function | `async def` |
| Asynchronous generator function | `async def` with `yield` in its body |
| Built-in function | The interpreter, such as `len` |
| Method | Looking up a function through an instance, such as `"a".upper` |
| Class | `class`. Calling it creates an instance. |
| Instance of a class with `__call__` | The class |

### Modules

A module is an object with its own namespace, created by `import`. Its attributes are the names defined at its top level. [Modules and packages](09-modules-and-packages.md) describes them.

### Classes and instances

A class is an object that creates instances of itself when called. Each instance has its own namespace for attributes, unless its class defines `__slots__`. [Classes](07-classes.md) describes them.

## Truth values

Any object can be tested for truth, by `if`, `while`, `and`, `or`, `not` or `bool()`. These values are false:

- `None` and `False`.
- Zero of any numeric type: `0`, `0.0`, `0j`.
- Empty sequences and collections: `''`, `()`, `[]`, `{}`, `set()`, `range(0)`, `b''`.
- An instance whose class defines `__bool__` returning `False`, or `__len__` returning 0.

Every other value is true.

```python
items = []
if not items:
    print("nothing to do")
```

## Comparing objects

`==` and `!=` compare values. `is` and `is not` compare identities. `<`, `<=`, `>` and `>=` compare order where the types define one.

- Numbers of different types compare by mathematical value: `1 == 1.0` is true.
- Sequences of the same type compare item by item, then by length.
- Objects of unrelated types are not equal, and order comparisons between them raise `TypeError`.
- Without its own `__eq__`, an instance is equal only to itself.

## Special method names

A class takes part in Python's operations by defining methods with special names, each starting and ending with two underscores. Python calls them itself. For example, `a + b` calls `a.__add__(b)`. These tables list them by purpose. [Classes](07-classes.md#special-methods) shows how to write them.

### Making and destroying objects

| Method | Called for |
|---|---|
| `__new__(cls, ...)` | Creating a new instance, before `__init__` |
| `__init__(self, ...)` | Initialising a new instance |
| `__del__(self)` | Just before the instance is freed |
| `__init_subclass__(cls, **kw)` | A subclass of this class being created |
| `__class_getitem__(cls, key)` | `Class[key]`, usually for type hints |

### Text forms

| Method | Called for |
|---|---|
| `__repr__(self)` | `repr(x)`, and the prompt's display of a value |
| `__str__(self)` | `str(x)` and `print(x)` |
| `__format__(self, spec)` | `format(x, spec)` and f-strings |
| `__bytes__(self)` | `bytes(x)` |

### Comparison and hashing

| Method | Operator |
|---|---|
| `__eq__`, `__ne__` | `==`, `!=` |
| `__lt__`, `__le__` | `<`, `<=` |
| `__gt__`, `__ge__` | `>`, `>=` |
| `__hash__(self)` | `hash(x)`, and use as a dictionary key or set member |
| `__bool__(self)` | Truth tests |

### Attribute access

| Method | Called for |
|---|---|
| `__getattr__(self, name)` | Reading an attribute that is not found in the usual way |
| `__getattribute__(self, name)` | Reading any attribute |
| `__setattr__(self, name, value)` | Assigning an attribute |
| `__delattr__(self, name)` | Deleting an attribute |
| `__dir__(self)` | `dir(x)` |
| `__get__`, `__set__`, `__delete__` | Access through a descriptor: see [Classes](07-classes.md#descriptors) |
| `__set_name__(self, owner, name)` | A descriptor being assigned in a class body |

### Containers

| Method | Called for |
|---|---|
| `__len__(self)` | `len(x)` |
| `__length_hint__(self)` | An estimate of the length, for `operator.length_hint` |
| `__getitem__(self, key)` | `x[key]` |
| `__setitem__(self, key, value)` | `x[key] = value` |
| `__delitem__(self, key)` | `del x[key]` |
| `__missing__(self, key)` | A missing key, in a subclass of `dict` |
| `__iter__(self)` | `iter(x)` and `for` loops |
| `__reversed__(self)` | `reversed(x)` |
| `__contains__(self, item)` | `item in x` |

### Arithmetic

Each binary operator has three methods: the ordinary one, the reflected one (with `r`), which Python tries on the right operand when the left one returns `NotImplemented`, and the in-place one (with `i`), used by augmented assignment.

| Operator | Methods |
|---|---|
| `+` | `__add__`, `__radd__`, `__iadd__` |
| `-` | `__sub__`, `__rsub__`, `__isub__` |
| `*` | `__mul__`, `__rmul__`, `__imul__` |
| `@` | `__matmul__`, `__rmatmul__`, `__imatmul__` |
| `/` | `__truediv__`, `__rtruediv__`, `__itruediv__` |
| `//` | `__floordiv__`, `__rfloordiv__`, `__ifloordiv__` |
| `%` | `__mod__`, `__rmod__`, `__imod__` |
| `divmod()` | `__divmod__`, `__rdivmod__` |
| `**`, `pow()` | `__pow__`, `__rpow__`, `__ipow__` |
| `<<` | `__lshift__`, `__rlshift__`, `__ilshift__` |
| `>>` | `__rshift__`, `__rrshift__`, `__irshift__` |
| `&` | `__and__`, `__rand__`, `__iand__` |
| `^` | `__xor__`, `__rxor__`, `__ixor__` |
| `\|` | `__or__`, `__ror__`, `__ior__` |

| Unary operation or conversion | Method |
|---|---|
| `-x`, `+x`, `abs(x)`, `~x` | `__neg__`, `__pos__`, `__abs__`, `__invert__` |
| `int(x)`, `float(x)`, `complex(x)` | `__int__`, `__float__`, `__complex__` |
| Use as an index, as in `bin(x)` or `s[x]` | `__index__` |
| `round(x)`, `math.trunc(x)`, `math.floor(x)`, `math.ceil(x)` | `__round__`, `__trunc__`, `__floor__`, `__ceil__` |

### Calling, contexts and the rest

| Method | Called for |
|---|---|
| `__call__(self, ...)` | `x(...)` |
| `__enter__(self)`, `__exit__(self, type, value, tb)` | The `with` statement |
| `__aenter__`, `__aexit__` | The `async with` statement |
| `__next__(self)` | `next(x)`, for an iterator |
| `__aiter__`, `__anext__` | `async for` |
| `__await__(self)` | `await x` |
| `__buffer__(self, flags)`, `__release_buffer__(self, view)` | The buffer protocol, as in `memoryview(x)` |
| `__instancecheck__`, `__subclasscheck__` | `isinstance()` and `issubclass()`, on a metaclass |
| `__match_args__` | A class attribute: the positional names for [class patterns](11-pattern-matching.md#class-patterns) |
| `__slots__` | A class attribute: the fixed set of instance attributes |

## Special attributes

Python gives many objects attributes with special names:

| Attribute | On | Meaning |
|---|---|---|
| `__name__` | Modules, classes, functions | The name |
| `__qualname__` | Classes, functions | The dotted name from the module's top level |
| `__module__` | Classes, functions | The name of the module that defines it |
| `__doc__` | Modules, classes, functions | The documentation string, or `None` |
| `__dict__` | Modules, classes, most instances | The namespace, as a mapping |
| `__class__` | Every object | The object's type |
| `__bases__` | Classes | The base classes, as a tuple |
| `__mro__` | Classes | The method resolution order, as a tuple |
| `__file__` | Modules loaded from files | The file's path |
| `__annotations__` | Modules, classes, functions | The annotations, as a dictionary |
| `__defaults__`, `__kwdefaults__` | Functions | The default values of the parameters |
| `__code__` | Functions | The compiled code object |
| `__closure__` | Functions | The cells of the free variables, or `None` |
| `__wrapped__` | Functions made by `functools.wraps` | The wrapped function |

## See also

- [Expressions](03-expressions.md)
- [Classes](07-classes.md)
- [Built-in functions](../library/01-built-in-functions.md)

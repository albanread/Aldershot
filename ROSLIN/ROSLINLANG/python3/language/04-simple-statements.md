# Simple statements

A simple statement fits on one logical line. Several simple statements can share a line when they are separated by semicolons, although one statement to a line is the usual style.

```python
x = 1; y = 2; print(x + y)
```

This chapter describes each simple statement. Compound statements, which contain blocks of other statements, are in [Compound statements](05-compound-statements.md).

## Expression statements

An expression on its own is a statement. Python evaluates it and discards the value. Function calls are the most common expression statements.

```python
print("hello")
items.sort()
```

At the interactive prompt, the value of an expression statement is printed, unless it is `None`.

## Assignment

### Assignment statement

```
target = expression
target1 = target2 = expression
```

Evaluates the expression, then binds the result to each target, from left to right. A target can be:

| Target | Effect |
|---|---|
| A name | Binds the name in the current scope |
| `obj.name` | Sets the attribute of the object |
| `obj[key]` | Sets the item of the object, with `__setitem__` |
| `obj[i:j]` | Replaces a slice of a mutable sequence |
| A tuple or list of targets | Unpacks the value: see [Unpacking](#unpacking) |

```python
a = b = 0
point = {}
point["x"] = 3
nums = [1, 2, 3, 4]
nums[1:3] = ["two", "three", "more"]
print(nums)      # [1, 'two', 'three', 'more', 4]
```

Assignment never copies an object. It binds the name to the same object, as [Names and binding](02-data-model.md#names-and-binding) explains.

### Unpacking

When the target is a list of targets separated by commas, the value must be an iterable with the same number of items. Each item is bound to the target in the same position.

```python
x, y = 3, 4
x, y = y, x               # swaps the two values
(a, b), c = (1, 2), 3
```

One target can be starred. It receives a list of all the items that the other targets do not take, and this list may be empty.

```python
first, *rest = [1, 2, 3, 4]       # first = 1, rest = [2, 3, 4]
head, *middle, tail = "abcde"     # middle = ['b', 'c', 'd']
```

A wrong number of items raises `ValueError`, such as `too many values to unpack (expected 2, got 3)` or `not enough values to unpack (expected 3, got 2)`.

### Augmented assignment

```
target op= expression
```

The operators are `+=`, `-=`, `*=`, `@=`, `/=`, `//=`, `%=`, `**=`, `>>=`, `<<=`, `&=`, `^=` and `|=`. The statement `x += 1` is like `x = x + 1`, with two differences: the target is evaluated only once, and a mutable object can change in place. For a list, `+=` extends the list itself, so every name bound to that list sees the change.

```python
count = 0
count += 1
names = ["a"]
alias = names
names += ["b"]
print(alias)      # ['a', 'b']
```

Augmented assignment cannot unpack into several targets.

### Annotated assignment

```
target: annotation
target: annotation = expression
```

Gives a variable a type annotation, and optionally a value. Python does not check the annotation. In a module or class the annotation is kept in `__annotations__`, but in a function it is not kept.

```python
count: int = 0
names: list[str] = []
```

[Annotations and types](12-annotations-and-types.md) describes annotations.

## assert

### assert

```
assert condition
assert condition, message
```

Raises `AssertionError` when the condition is false. The message, if given, becomes the exception's argument. When Python runs with the option `-O`, `assert` statements are removed and do nothing, so do not use them to check input from users.

```python
def mean(values):
    assert len(values) > 0, "mean of no values"
    return sum(values) / len(values)
```

## pass

### pass

```
pass
```

Does nothing. Use it where the grammar needs a statement but there is nothing to do.

```python
class Empty:
    pass

for line in data:
    pass  # to be written
```

## del

### del

```
del target, ...
```

Deletes each target, from left to right:

| Target | Effect |
|---|---|
| A name | Removes the binding of the name. Using the name afterwards raises `NameError`. |
| `obj.name` | Deletes the attribute |
| `obj[key]` | Deletes the item |
| `obj[i:j]` | Deletes the slice from a mutable sequence |

`del` removes a reference, not the object. The object is freed only when nothing else refers to it.

```python
nums = [0, 1, 2, 3, 4]
del nums[0], nums[-1]
print(nums)          # [1, 2, 3]
d = {"a": 1}
del d["a"]
```

## return

### return

```
return
return expression
```

Ends the current function call and returns the value of the expression to the caller, or `None` if there is no expression. It can appear only inside a function. In a generator, `return value` ends the generator and stores the value in the `StopIteration` that ends the iteration.

When `return` runs inside a `try` statement that has a `finally` clause, the `finally` clause runs before the function returns.

```python
def sign(n):
    if n < 0:
        return -1
    if n > 0:
        return 1
    return 0
```

## yield

### yield

```
yield expression
yield from iterable
```

Makes the function a generator, and passes one value to the code that iterates over it. [Iterators, generators and coroutines](08-iterators-generators-async.md#yield) describes `yield` in full.

## raise

### raise

```
raise
raise exception
raise exception from cause
```

Raises an exception. `exception` is an exception instance, or an exception class, which Python then calls with no arguments to create an instance. With no expression, `raise` raises again the exception being handled. If there is none, Python raises `RuntimeError: No active exception to reraise`.

`from cause` sets the new exception's `__cause__` to `cause`, which is shown in the traceback as the direct cause. `from None` hides the exception that was being handled when the new one was raised.

```python
def parse_age(text):
    try:
        return int(text)
    except ValueError as e:
        raise ValueError(f"not an age: {text!r}") from e
```

[Errors and exceptions](10-exceptions.md) describes exceptions.

## break

### break

```
break
```

Ends the innermost `for` or `while` loop immediately. The loop's `else` clause, if any, does not run. If the loop is inside a `try` with a `finally` clause, the `finally` clause runs first.

```python
for n in range(2, 100):
    if n * n > 50:
        break
print(n)     # 8
```

## continue

### continue

```
continue
```

Skips the rest of the body of the innermost `for` or `while` loop, and continues with the next iteration of the loop.

```python
for n in range(10):
    if n % 3:
        continue
    print(n)     # 0, 3, 6, 9
```

## import

### import

```
import module
import module as name
import package.module
import module1, module2
```

Finds a module, loads it if this is the first import, and binds a name to it in the current scope.

| Form | Name bound |
|---|---|
| `import os` | `os`, the module |
| `import os.path` | `os`, the top-level package; `os.path` is reached through it |
| `import numpy as np` | `np`, the module |
| `import xml.etree.ElementTree as ET` | `ET`, the submodule itself |

A module is loaded only once in a run. Later imports find it in `sys.modules`. A module that cannot be found raises `ModuleNotFoundError: No module named 'NAME'`.

```python
import math
import os.path as osp
print(math.sqrt(2), osp.basename("/home/notes.txt"))
```

[Modules and packages](09-modules-and-packages.md) describes how modules are found and loaded.

### from

```
from module import name
from module import name as alias
from module import (name1, name2,
                    name3)
from module import *
from . import sibling
from .module import name
```

Loads the module, then binds the given names from it in the current scope. The module's own name is not bound. A name that the module does not have raises `ImportError: cannot import name 'NAME' from 'MODULE'`, followed by the module's file in parentheses.

`from module import *` binds every public name of the module. These are the names in its `__all__` list if it has one, or otherwise every name that does not start with `_`. It is allowed only at the top level of a module.

Leading dots make a relative import, from the package that contains the current module. One dot means the same package, two dots mean its parent, and so on. A relative import works only in a module that is part of a package.

```python
from math import pi, sqrt
from collections import defaultdict as dd
print(sqrt(pi))
```

### Future statements

```
from __future__ import feature
```

A future statement enables a feature of the language that is planned for a later version. It must come near the top of a module, after the documentation string and comments only. In this version every feature that `__future__` names is already enabled, except `annotations`, which makes every annotation a string. `from __future__ import braces` raises `SyntaxError: not a chance`.

## global

### global

```
global name, ...
```

Declares that the names, within the current function or class body, refer to the module's top-level names. Assigning to them then changes the module's variables. Without it, an assignment in a function creates a local variable.

```python
counter = 0

def bump():
    global counter
    counter += 1

bump(); bump()
print(counter)    # 2
```

A name must not be used in the function before its `global` declaration.

## nonlocal

### nonlocal

```
nonlocal name, ...
```

Declares that the names refer to variables of the nearest enclosing function, not to local variables. The names must already exist in an enclosing function, and module-level names do not count.

```python
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step

c = make_counter()
print(c(), c(), c())    # 1 2 3
```

## type

### type statement

```
type Name = expression
type Name[T, ...] = expression
```

Defines a type alias. [Annotations and types](12-annotations-and-types.md#type) describes it.

## See also

- [Compound statements](05-compound-statements.md)
- [Functions](06-functions.md)
- [Modules and packages](09-modules-and-packages.md)

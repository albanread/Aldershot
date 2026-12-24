# Built-in functions

The built-in functions are always available, without an import. They are defined in the module `builtins`, which Python searches last when it looks up a name. This chapter describes every built-in function of this build, in alphabetical order. The built-in classes that are also called like functions, such as `int`, `list` and `range`, are described with their types: see [Numbers](03-numbers.md), [Strings](04-strings.md), [Bytes and buffers](05-bytes-and-buffers.md), [Lists, tuples and ranges](06-sequences.md), [Sets and dictionaries](07-sets-and-dicts.md) and [Object types](08-object-types.md).

In the syntax lines, a `/` marks the end of the parameters that can be given only by position, and a `*` the start of those that can be given only by keyword. Square brackets mark optional parts.

## Functions A to D

### abs

```python
abs(x, /)
```

Returns the absolute value of a number, which is the number without its sign. For a `complex` number it returns the magnitude, as a `float`. For any other object it calls `x.__abs__()`.

```python
print(abs(-7), abs(-2.5), abs(3 + 4j))    # 7 2.5 5.0
```

Errors: `TypeError: bad operand type for abs(): 'str'` for an object without `__abs__`.

See also: [math.fabs](16-math-module.md#mathfabs).

### aiter

```python
aiter(async_iterable, /)
```

Returns an asynchronous iterator for an asynchronous iterable, by calling its `__aiter__()`. It is the asynchronous form of `iter()`.

```python
async def numbers():
    for i in range(3):
        yield i

async def main():
    it = aiter(numbers())
    print(await anext(it))      # 0
```

Errors: `TypeError` for an object without `__aiter__`.

See also: [anext](#anext), [Coroutines](../language/08-iterators-generators-async.md#coroutines).

### all

```python
all(iterable, /)
```

Returns `True` if every item of the iterable is true, or if the iterable is empty. It stops at the first false item.

```python
print(all([1, 2, 3]), all([1, 0, 3]), all([]))    # True False True
print(all(n > 0 for n in [4, 5, 6]))                # True
```

See also: [any](#any).

### anext

```python
anext(async_iterator, /)
anext(async_iterator, default, /)
```

Returns an awaitable that produces the next item of an asynchronous iterator. When the iterator is exhausted, the awaitable produces `default` if it is given, and raises `StopAsyncIteration` otherwise. It is the asynchronous form of `next()`.

```python
async def main():
    it = aiter(numbers())
    print(await anext(it), await anext(it, "end"))
```

See also: [aiter](#aiter).

### any

```python
any(iterable, /)
```

Returns `True` if any item of the iterable is true. It returns `False` for an empty iterable, and stops at the first true item.

```python
words = ["apple", "Banana", "cherry"]
print(any(w[0].isupper() for w in words))    # True
```

See also: [all](#all).

### ascii

```python
ascii(obj, /)
```

Returns the same text as `repr(obj)`, but with every character outside ASCII written as an escape: `\x`, `\u` or `\U`.

```python
print(ascii("café £5"))     # 'caf\xe9 \xa35'
```

See also: [repr](#repr).

### bin

```python
bin(number, /)
```

Returns the binary form of an integer, as a string that starts with `0b`. A negative number starts with `-0b`. An object that is not an `int` must have `__index__`.

```python
print(bin(10), bin(-5))      # 0b1010 -0b101
print(format(10, "08b"))     # 00001010, without the prefix
```

Errors: `TypeError: 'float' object cannot be interpreted as an integer`.

See also: [hex](#hex), [oct](#oct), [format](#format).

### breakpoint

```python
breakpoint(*args, **kws)
```

Stops the program and starts a debugger at the line of the call. It calls `sys.breakpointhook()`, which by default starts `pdb`, the standard library's debugger, in the task window. The environment variable `PYTHONBREAKPOINT` names another function to call, or disables the call when it is `0`.

```python
def total(items):
    result = 0
    for item in items:
        breakpoint()        # stops here at each item: type c to continue
        result += item
    return result
```

See also: [Editing Python](../guide/05-editing.md#the-python-debugger-in-a-task-window).

### callable

```python
callable(obj, /)
```

Returns `True` if the object can be called: a function, a method, a class, or an instance of a class with `__call__`.

```python
print(callable(len), callable("text"), callable(str))   # True False True
```

### chr

```python
chr(i, /)
```

Returns the string of one character whose Unicode code point is the integer `i`. It is the inverse of `ord()`.

```python
print(chr(65), chr(0x3C0), chr(163))    # A π £
```

Errors: `ValueError: chr() arg not in range(0x110000)` for a value below 0 or above `0x10FFFF`.

See also: [ord](#ord).

### compile

```python
compile(source, filename, mode, flags=0, dont_inherit=False, optimize=-1)
```

Compiles source text into a code object, which `exec()` or `eval()` can run.

| Parameter | Meaning |
|---|---|
| `source` | The text, as a `str` or `bytes`, or an `ast` tree |
| `filename` | The name to show in error messages and tracebacks |
| `mode` | `"exec"` for statements, `"eval"` for one expression, `"single"` for one interactive statement |
| `flags` | Options from the `ast` and `__future__` modules, joined with `\|` |
| `dont_inherit` | When true, the calling code's future statements do not apply |
| `optimize` | `-1` for the interpreter's level, or `0`, `1` or `2`, as `-O` and `-OO` |

```python
code = compile("x * 2", "<calc>", "eval")
print(eval(code, {"x": 21}))      # 42
```

`!Code`'s Build command calls `compile()` on a file to check it without running it.

Errors: `SyntaxError` for invalid source, `ValueError` for a bad mode.

See also: [eval](#eval), [exec](#exec).

### delattr

```python
delattr(obj, name, /)
```

Deletes the attribute called `name`, a string, from the object. `delattr(x, "y")` is the same as `del x.y`.

```python
class Box: pass
b = Box(); b.size = 3
delattr(b, "size")
print(hasattr(b, "size"))    # False
```

Errors: `AttributeError` if the attribute does not exist.

See also: [getattr](#getattr), [setattr](#setattr), [hasattr](#hasattr).

### dir

```python
dir()
dir(object)
```

Without an argument, returns a sorted list of the names in the current local scope. With an argument, returns a sorted list of the object's attributes, including those it inherits. A class can change the list with `__dir__`.

```python
import math
print([n for n in dir(math) if n.startswith("a")][:4])   # ['acos', 'acosh', 'asin', 'asinh']
```

`dir()` is meant for exploring at the prompt. Its exact list can differ between versions.

See also: [vars](#vars), [help](02-built-in-constants.md#help).

### divmod

```python
divmod(x, y, /)
```

Returns a tuple of the floor quotient and the remainder: `(x // y, x % y)`.

```python
print(divmod(17, 5), divmod(-17, 5), divmod(7.5, 2))   # (3, 2) (-4, 3) (3.0, 1.5)
minutes, seconds = divmod(200, 60)
```

Errors: `ZeroDivisionError` when `y` is zero.

## Functions E to H

### eval

```python
eval(source, /, globals=None, locals=None)
```

Evaluates a Python expression, given as a string or a code object, and returns its value. `globals` and `locals` are the dictionaries in which names are looked up, and by default they are the calling code's.

```python
print(eval("2 ** 8"))                    # 256
print(eval("a + b", {"a": 1, "b": 2}))  # 3
```

Do not pass text from an untrusted source to `eval()`, because it can run any code. To read a literal value such as a list or a number from text, use `ast.literal_eval()`, which evaluates literals only.

Errors: `SyntaxError` for text that is not an expression, and any exception that the expression raises.

See also: [exec](#exec), [compile](#compile).

### exec

```python
exec(source, /, globals=None, locals=None, *, closure=None)
```

Runs Python statements, given as a string or a code object. It returns `None`. `globals` and `locals` are the namespaces to run in, and by default they are the calling code's. `closure` supplies the cells for a code object that has free variables.

```python
ns = {}
exec("def square(n):\n    return n * n", ns)
print(ns["square"](9))       # 81
```

As with `eval()`, never run text from an untrusted source.

See also: [eval](#eval), [compile](#compile).

### format

```python
format(value, format_spec="", /)
```

Returns `value` converted to text under the control of `format_spec`, by calling `value.__format__(format_spec)`. The specification language is the one f-strings use.

```python
print(format(3.14159, ".2f"), format(255, "#x"), format(42, ">6"))   # 3.14 0xff     42
```

Errors: `ValueError` for a specification that the type does not understand.

See also: [Format specifications](04-strings.md#format-specifications), [str.format](04-strings.md#strformat).

### getattr

```python
getattr(object, name)
getattr(object, name, default)
```

Returns the value of the attribute called `name`, a string. `getattr(x, "y")` is the same as `x.y`. If the attribute does not exist, it returns `default` when that is given, and raises `AttributeError` otherwise.

```python
import math
for name in ["pi", "e", "phi"]:
    print(name, getattr(math, name, "not defined"))
```

See also: [setattr](#setattr), [hasattr](#hasattr), [delattr](#delattr).

### globals

```python
globals()
```

Returns the dictionary of the current module's global names. Changing it changes the module's variables.

```python
counter = 1
print(globals()["counter"])      # 1
```

See also: [locals](#locals), [vars](#vars).

### hasattr

```python
hasattr(obj, name, /)
```

Returns `True` if the object has an attribute called `name`. It calls `getattr()` and reports whether that raised `AttributeError`.

```python
print(hasattr("text", "upper"), hasattr(5, "upper"))   # True False
```

See also: [getattr](#getattr).

### hash

```python
hash(obj, /)
```

Returns the hash value of an object, an integer. Objects that compare equal have equal hashes, so `hash(1) == hash(1.0)`. Dictionaries and sets use hashes to find keys. The hash of a `str` or `bytes` changes from one run of Python to the next, unless `PYTHONHASHSEED` fixes it.

```python
print(hash(42), hash((1, 2)) == hash((1, 2)))   # 42 True
```

Errors: `TypeError: unhashable type: 'list'` for a mutable object such as a list, dictionary or set.

### help

`help()` starts Python's help, and `help(object)` shows an object's documentation. It is added by the `site` module, and is described under [help](02-built-in-constants.md#help).

### hex

```python
hex(number, /)
```

Returns the hexadecimal form of an integer, in lower case, as a string that starts with `0x`.

```python
print(hex(255), hex(-1), hex(0xA73))     # 0xff -0x1 0xa73
print(f"&{0xA73:X}")                      # &A73, as RISC OS writes it
```

Errors: `TypeError` for a value that is not an integer.

See also: [bin](#bin), [oct](#oct), [int](03-numbers.md#int).

## Functions I to L

### id

```python
id(obj, /)
```

Returns the identity of an object, which is an integer that is unique among the objects that exist at the same time and never changes while the object exists. In this implementation it is the object's address in memory. Two objects whose lifetimes do not overlap may have the same identity.

```python
a = [1]
b = a
print(id(a) == id(b))     # True
```

See also: [Identity tests](../language/03-expressions.md#identity-tests).

### input

```python
input(prompt="", /)
```

Writes the prompt to standard output, without a newline, then reads a line from standard input and returns it without its line end.

```python
name = input("Your name? ")
age = int(input("Your age? "))
print(f"{name} will be {age + 1} next year")
```

In a task window, the line is read from the window's terminal. In GraphTask and the game pane, standard input is a pipe of the keys typed in the window, and Return sends a carriage return, which `input()` does not treat as the end of a line. Read the keys yourself there, as [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md#reading-keys) describes.

Errors: `EOFError` when the input ends before a line is read, as after Ctrl-D in a task window. `KeyboardInterrupt` if Escape is pressed.

See also: [print](#print), [Task windows](../guide/04-task-windows.md#input).

### isinstance

```python
isinstance(obj, class_or_tuple, /)
```

Returns `True` if the object is an instance of the class, or of a subclass of it. The second argument can be a tuple of classes, or a union such as `int | float`, and the test is then true if it is true for any of them.

```python
print(isinstance(3, int), isinstance(True, int), isinstance(3.0, (int, str)))   # True True False
print(isinstance(2.5, int | float))     # True
```

Errors: `TypeError` if the second argument is not a class, a tuple of classes or a union.

See also: [issubclass](#issubclass), [type](08-object-types.md#type).

### issubclass

```python
issubclass(cls, class_or_tuple, /)
```

Returns `True` if `cls` is the class, or a subclass of it. A class counts as a subclass of itself. The second argument can be a tuple or a union.

```python
print(issubclass(bool, int), issubclass(FileNotFoundError, OSError))   # True True
```

Errors: `TypeError: issubclass() arg 1 must be a class` if the first argument is not a class.

See also: [isinstance](#isinstance).

### iter

```python
iter(iterable)
iter(callable, sentinel)
```

With one argument, returns an iterator for the iterable, by calling its `__iter__()`, or by indexing it from 0 if it has only `__getitem__`. With two arguments, returns an iterator that calls `callable` with no arguments each time, and stops when the result equals `sentinel`.

```python
it = iter("ab")
print(next(it), next(it))          # a b

import random
rolls = iter(lambda: random.randint(1, 6), 6)
print(list(rolls))                 # the rolls before the first six
```

Errors: `TypeError: 'int' object is not iterable`.

See also: [next](#next), [Iterators](../language/08-iterators-generators-async.md#iterables-and-iterators).

### len

```python
len(obj, /)
```

Returns the number of items in a container: the characters of a string, the items of a list, tuple, set or dictionary, the bytes of a `bytes` object, and so on. It calls `obj.__len__()`.

```python
print(len("hello"), len([1, 2, 3]), len({"a": 1}), len(range(0, 10, 3)))   # 5 3 1 4
```

Errors: `TypeError: object of type 'int' has no len()`. `OverflowError` if the length does not fit in `sys.maxsize`.

### locals

```python
locals()
```

Returns a mapping of the current local names. In a function it is a new dictionary each time, a snapshot of the local variables, so changing it does not change them. At the top level of a module it is the same dictionary as `globals()`.

```python
def f(a, b=2):
    return locals()

print(f(1))          # {'a': 1, 'b': 2}
```

See also: [globals](#globals), [vars](#vars).

## Functions M to O

### max

```python
max(iterable, /, *, key=None)
max(iterable, /, *, default, key=None)
max(arg1, arg2, /, *args, key=None)
```

Returns the largest item of an iterable, or the largest of two or more arguments. `key` is a function applied to each item to get the value to compare. For an empty iterable it returns `default` if that is given. When several items are equally largest, it returns the first.

```python
print(max([3, 9, 2]), max(3, 9, 2), max("apple", "fig", key=len))   # 9 9 apple
print(max([], default=0))     # 0
```

Errors: `ValueError: max() iterable argument is empty` for an empty iterable without `default`. `TypeError` if the items cannot be compared.

See also: [min](#min), [sorted](#sorted).

### min

```python
min(iterable, /, *, key=None)
min(iterable, /, *, default, key=None)
min(arg1, arg2, /, *args, key=None)
```

Returns the smallest item, with the same rules as `max()`.

```python
prices = {"tea": 2.5, "cake": 3.0, "bun": 1.2}
print(min(prices, key=prices.get))     # bun
```

Errors: `ValueError: min() iterable argument is empty`.

See also: [max](#max).

### next

```python
next(iterator)
next(iterator, default)
```

Returns the next item of an iterator, by calling its `__next__()`. When the iterator is exhausted, it returns `default` if that is given, and raises `StopIteration` otherwise.

```python
lines = iter(["header", "row 1", "row 2"])
header = next(lines)
print(header, list(lines))    # header ['row 1', 'row 2']
```

Errors: `TypeError: 'list' object is not an iterator` for an object that is iterable but not an iterator. Use `iter()` first.

See also: [iter](#iter).

### oct

```python
oct(number, /)
```

Returns the octal form of an integer, as a string that starts with `0o`.

```python
print(oct(8), oct(0o755))     # 0o10 0o755
```

See also: [bin](#bin), [hex](#hex).

### open

```python
open(file, mode="r", buffering=-1, encoding=None, errors=None, newline=None, closefd=True, opener=None)
```

Opens a file and returns a file object, through which the program reads or writes it. A file object is a context manager, so a `with` statement closes it.

| Parameter | Meaning |
|---|---|
| `file` | The file's Linux path, as a string, bytes or path object; or an open file descriptor, an integer |
| `mode` | The mode letters below |
| `buffering` | `0` for no buffer (binary only), `1` for a line buffer (text only), a larger number for a buffer of that size, `-1` for the default |
| `encoding` | The text encoding, such as `"utf-8"`. Text mode only. |
| `errors` | What to do with characters the encoding cannot handle: `"strict"` (raise), `"replace"`, `"ignore"`, `"backslashreplace"`, `"surrogateescape"` |
| `newline` | How line ends are read and written: `None`, `""`, `"\n"`, `"\r"` or `"\r\n"` |
| `closefd` | When `file` is a descriptor, whether closing the file object closes it |
| `opener` | A function `opener(path, flags)` that returns a descriptor, in place of the usual one |

| Mode letter | Meaning |
|---|---|
| `r` | Read. The default. The file must exist. |
| `w` | Write. The file is created, or emptied if it exists. |
| `x` | Create and write. Fails if the file exists. |
| `a` | Append. Data is written at the end. The file is created if needed. |
| `+` | Read and write, with `r`, `w`, `x` or `a` |
| `t` | Text mode: `str` in and out. The default. |
| `b` | Binary mode: `bytes` in and out |

In text mode, with `newline=None`, any of `\n`, `\r` and `\r\n` is read as `\n`, and `\n` is written as `\n`. The default encoding is UTF-8 on ROSLIN, but giving `encoding="utf-8"` states this explicitly in a program.

```python
with open("/home/notes.txt", "w", encoding="utf-8") as f:
    f.write("first line\n")
    print("second line", file=f)

with open("/home/notes.txt", encoding="utf-8") as f:
    for line in f:
        print(line.rstrip())

with open("/home/picture,ff9", "rb") as f:
    header = f.read(12)
```

`open()` accepts Linux paths. A RISC OS name such as `<Choices$Write>.MyApp` is not understood. A file's RISC OS type is part of its Linux name, as a `,xxx` suffix. [File names and file types](../riscos/02-file-names-and-types.md) explains both.

Errors: `FileNotFoundError` for a missing file in a read mode, `FileExistsError` for an existing file in mode `x`, `IsADirectoryError`, `PermissionError`, `ValueError` for a bad mode, and `LookupError` for an unknown encoding. Each `OSError` carries `errno`, `strerror` and `filename`.

See also: [File objects](12-files-and-paths.md#file-objects), [pathlib.Path.open](12-files-and-paths.md#pathlibpath).

### ord

```python
ord(character, /)
```

Returns the Unicode code point of a string of one character, as an integer. Given a `bytes` or `bytearray` of length 1, it returns the byte's value.

```python
print(ord("A"), ord("£"), ord(b"\n"))     # 65 163 10
```

Errors: `TypeError: ord() expected a character, but string of length 2 found`.

See also: [chr](#chr).

## Functions P to S

### pow

```python
pow(base, exp, mod=None)
```

Returns `base` raised to the power `exp`, as `base ** exp` does. With `mod`, returns `base ** exp % mod`, computed efficiently for integers. With integers, a negative `exp` and `mod`, the result is a modular inverse.

```python
print(pow(2, 10), pow(2, 0.5), pow(3, 200, 7), pow(3, -1, 7))   # 1024 1.4142135623730951 2 5
```

Errors: `ValueError: base is not invertible for the given modulus`. `ZeroDivisionError` for `pow(0, -1)`.

See also: [math.pow](16-math-module.md#mathpow), [Power](../language/03-expressions.md#power).

### print

```python
print(*objects, sep=" ", end="\n", file=None, flush=False)
```

Writes each object, converted with `str()`, to a stream, with `sep` between them and `end` after the last.

| Parameter | Meaning |
|---|---|
| `objects` | Any number of objects to print |
| `sep` | The text between objects. `None` means the default, a space. |
| `end` | The text after the last object. `None` means the default, a newline. |
| `file` | A stream with a `write()` method. `None` means `sys.stdout`. |
| `flush` | When true, flushes the stream after writing |

```python
print("a", "b", "c")                 # a b c
print("a", "b", sep="-", end="!\n")  # a-b!
print(*range(5), sep=", ")           # 0, 1, 2, 3, 4
import sys
print("error!", file=sys.stderr)
```

In a task window the text appears in the window. In GraphTask it is drawn on the RISC OS screen as VDU text, where a line feed moves down without returning to the left. In GraphTask, end lines with `end="\r\n"`. [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md#text-output) explains this.

See also: [input](#input), [sys.stdout](11-sys.md#sysstdout).

### repr

```python
repr(obj, /)
```

Returns a printable text form of an object. For most built-in types, the text is a Python expression that would create an equal object. A class defines its own form with `__repr__`. The prompt uses `repr()` to show values.

```python
print(repr("it's"), repr([1, "a"]), repr(None))    # "it's" [1, 'a'] None
```

See also: [ascii](#ascii), [str](04-strings.md#str).

### round

```python
round(number, ndigits=None)
```

Rounds a number to `ndigits` digits after the decimal point. Without `ndigits`, returns the nearest integer as an `int`. A value exactly half-way is rounded to the even choice, so `round(2.5)` is `2` and `round(3.5)` is `4`. With `ndigits`, the result has the number's type. `ndigits` can be negative, to round to tens, hundreds and so on.

```python
print(round(3.14159, 2), round(2.5), round(3.5), round(1234, -2))   # 3.14 2 4 1200
print(round(2.675, 2))     # 2.67: 2.675 is stored as slightly less
```

Floating-point numbers are binary, so a decimal value such as 2.675 may round in an unexpected direction. Use the `decimal` module for exact decimal rounding.

Errors: `ValueError: cannot convert float NaN to integer`, `OverflowError: cannot convert float infinity to integer`.

See also: [math.floor](16-math-module.md#mathfloor), [math.ceil](16-math-module.md#mathceil).

### setattr

```python
setattr(obj, name, value, /)
```

Sets the attribute called `name`, a string, to `value`. `setattr(x, "y", 5)` is the same as `x.y = 5`.

```python
class Settings: pass
s = Settings()
for key, value in {"width": 640, "height": 360}.items():
    setattr(s, key, value)
print(s.width)        # 640
```

Errors: `AttributeError` if the object does not allow the attribute.

See also: [getattr](#getattr), [delattr](#delattr).

### sorted

```python
sorted(iterable, /, *, key=None, reverse=False)
```

Returns a new list of the iterable's items, in ascending order. `key` is a function that returns, for each item, the value to sort by. `reverse=True` sorts in descending order. The sort is stable, which means that items that compare equal keep their order.

```python
print(sorted([3, 1, 2]))                                # [1, 2, 3]
print(sorted(["bob", "Ann", "cy"], key=str.lower))      # ['Ann', 'bob', 'cy']
people = [("ann", 31), ("bob", 25)]
print(sorted(people, key=lambda p: p[1], reverse=True)) # [('ann', 31), ('bob', 25)]
```

Errors: `TypeError: '<' not supported between instances of 'str' and 'int'` for items that cannot be compared.

See also: [list.sort](06-sequences.md#listsort), [reversed](08-object-types.md#reversed).

### sum

```python
sum(iterable, /, start=0)
```

Returns `start` plus the sum of the items of the iterable. The items are usually numbers. Floating-point items are added with extra care to reduce rounding error.

```python
print(sum([1, 2, 3]), sum([0.1] * 10), sum([[1], [2]], start=[]))   # 6 1.0 [1, 2]
```

Errors: `TypeError: sum() can't sum strings [use ''.join(seq) instead]` when `start` is a string, and `TypeError: unsupported operand type(s) for +: 'int' and 'str'` when the items are strings.

See also: [math.fsum](16-math-module.md#mathfsum), [str.join](04-strings.md#strjoin).

## Functions V to Z and others

### vars

```python
vars()
vars(object)
```

Without an argument, acts like `locals()`. With an argument, returns the object's `__dict__`, which is the namespace of a module, class or instance.

```python
class P:
    def __init__(self): self.x, self.y = 1, 2
print(vars(P()))      # {'x': 1, 'y': 2}
```

Errors: `TypeError: vars() argument must have __dict__ attribute`.

See also: [dir](#dir).

### \_\_import\_\_

```python
__import__(name, globals=None, locals=None, fromlist=(), level=0)
```

This is the function that the `import` statement calls. Programs should use `importlib.import_module()` instead, which is simpler and returns the module that is named, rather than the top-level package.

```python
os = __import__("os")
```

See also: [Modules and packages](../language/09-modules-and-packages.md).

## The built-in classes

These names are classes, but are often called like functions. Each is described with its type.

| Name | Described in |
|---|---|
| `bool`, `int`, `float`, `complex` | [Numbers](03-numbers.md) |
| `str` | [Strings](04-strings.md) |
| `bytes`, `bytearray`, `memoryview` | [Bytes and buffers](05-bytes-and-buffers.md) |
| `list`, `tuple`, `range` | [Lists, tuples and ranges](06-sequences.md) |
| `dict`, `set`, `frozenset` | [Sets and dictionaries](07-sets-and-dicts.md) |
| `object`, `type`, `super`, `property`, `classmethod`, `staticmethod`, `slice`, `enumerate`, `zip`, `map`, `filter`, `reversed` | [Object types](08-object-types.md) |

## See also

- [Built-in constants and site names](02-built-in-constants.md)
- [Built-in exceptions](09-exceptions.md)

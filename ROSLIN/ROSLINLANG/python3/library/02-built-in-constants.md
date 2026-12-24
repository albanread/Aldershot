# Built-in constants and site names

This chapter describes the constants of the `builtins` module, and the names that the `site` module adds to it when Python starts.

## Constants

### False

The false value of the type `bool`. It is equal to the integer 0. `False` is a keyword, so it cannot be rebound.

```python
print(False == 0, False + 1, type(False))    # True 1 <class 'bool'>
```

See also: [bool](03-numbers.md#bool), [Truth values](../language/02-data-model.md#truth-values).

### True

The true value of the type `bool`. It is equal to the integer 1. `True` is a keyword.

```python
print(sum([True, True, False]))     # 2: counts the true values
```

See also: [bool](03-numbers.md#bool).

### None

The single object that means "no value". It is the result of a function that returns nothing, and the usual default for an optional argument. Its type is `NoneType`. Test for it with `is None`. `None` is a keyword.

```python
def find(items, target):
    for i, item in enumerate(items):
        if item == target:
            return i
    return None

print(find([4, 5], 9) is None)      # True
```

See also: [None in the data model](../language/02-data-model.md#none).

### NotImplemented

A special value that a binary special method, such as `__eq__` or `__add__`, returns to indicate that it cannot handle the other operand. Python then tries the other operand's reflected method, or falls back to a default. Using `NotImplemented` in a truth test raises `TypeError`.

```python
class Money:
    def __init__(self, pence):
        self.pence = pence
    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self.pence == other.pence

print(Money(5) == Money(5), Money(5) == 5)    # True False
```

See also: [Arithmetic special methods](../language/02-data-model.md#arithmetic).

### Ellipsis

The single object written `...`. It has no meaning to the interpreter, and libraries and type hints use it for their own purposes. It is also a convenient placeholder for a body that is not written yet.

```python
print(... is Ellipsis)    # True

def todo():
    ...
```

### \_\_debug\_\_

`True` unless Python runs with `-O` or `-OO`, when it is `False`. `assert` statements run only when it is true. It cannot be assigned.

```python
if __debug__:
    print("checks are on")
```

See also: [assert](../language/04-simple-statements.md#assert), [-O](../guide/02-running-programs.md#-o).

## Names added by site

The `site` module runs when Python starts, unless the option `-S` is given. It adds these names to `builtins`. They are meant for the interactive prompt, not for programs.

### help

```python
help()
help(request)
```

Shows documentation. With no argument, it starts the interactive help program, which shows a `help> ` prompt. Type a name to see its help, and `quit` to leave. With an object, it shows that object's documentation, built from its documentation strings. With a string, it looks the string up as the name of a module, function, class, method, keyword or topic.

```python
help(str.split)
help("for")          # the help for the for statement
help("modules")      # lists the available modules
```

The text comes from the documentation strings in the library itself, which this build keeps, and from the `pydoc_data` package.

See also: [Getting help](../guide/03-the-prompt.md#getting-help).

### exit

```python
exit(code=None)
```

Ends the interpreter by raising `SystemExit(code)`. At the prompt, typing `exit` without parentheses prints `Use exit() or Ctrl-D (i.e. EOF) to exit`. Programs should call `sys.exit()` instead, which is always present.

See also: [sys.exit](11-sys.md#sysexit), [Leaving the prompt](../guide/03-the-prompt.md#leaving-the-prompt).

### quit

```python
quit(code=None)
```

The same as `exit()`.

### copyright

When typed at the prompt, this prints the copyright notices of Python.

### credits

When typed at the prompt, this prints the credits of Python.

### license

```python
license()
```

Shows the full licence text of Python, a page at a time. Typed without parentheses, `license` prints `Type license() to see the full license text`.

## Module attributes of builtins

The module `builtins` itself has the attributes `__name__` (`"builtins"`), `__doc__`, `__package__`, `__spec__`, `__loader__` and `__build_class__`. `__build_class__` is the function that a `class` statement calls to create a class, and is not meant to be called directly.

## See also

- [Built-in functions](01-built-in-functions.md)
- [Built-in exceptions](09-exceptions.md)

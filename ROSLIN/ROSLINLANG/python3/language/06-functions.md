# Functions

A function is a named block of code that takes arguments and returns a value. This chapter describes how to define a function, the forms its parameters can take, how names are found inside it, closures, and decorators.

## Defining a function

### def

```
def name(parameters):
    suite

def name(parameters) -> return_annotation:
    suite

def name[T](parameters):
    suite
```

`def` creates a function object and binds it to `name` in the current scope. The suite is not run until the function is called. Each call runs the suite in a new local scope, with the parameters bound to the arguments.

```python
def area(width, height):
    """Gives the area of a rectangle."""
    return width * height

print(area(3, 4))      # 12
```

A function returns the value of the first `return` statement it runs, or `None` if it reaches the end of its suite.

A `def` is an executable statement. It can appear inside an `if`, a loop or another function, and a later `def` of the same name replaces the earlier binding.

The form `def nameT` declares type parameters, as [Annotations and types](12-annotations-and-types.md#generic-functions-and-classes) describes.

### Documentation strings

If the first statement of a function's suite is a string literal, it becomes the function's documentation string, kept in its `__doc__` attribute. `help()` shows it. Modules and classes have documentation strings in the same way.

```python
def greet(name):
    """Prints a greeting.

    The name is printed after the word Hello.
    """
    print("Hello,", name)

print(greet.__doc__.splitlines()[0])   # Prints a greeting.
```

The option `-OO` removes documentation strings.

## Parameters

A parameter list can contain these kinds of parameter, in this order:

| Kind | Written | Takes |
|---|---|---|
| Positional-only | Before a `/` | Positional arguments only |
| Positional or keyword | Plain names | Either |
| Variable positional | `*args` | Every extra positional argument, as a tuple |
| Keyword-only | After `*` or `*args` | Keyword arguments only |
| Variable keyword | `**kwargs` | Every extra keyword argument, as a dictionary |

```python
def f(a, b, /, c, d=4, *args, e, f=6, **kwargs):
    print(a, b, c, d, args, e, f, kwargs)

f(1, 2, 3, e=5)                   # 1 2 3 4 () 5 6 {}
f(1, 2, c=3, d=0, e=5, g=7)       # 1 2 3 0 () 5 6 {'g': 7}
f(1, 2, 3, 4, 9, 9, e=5)          # 1 2 3 4 (9, 9) 5 6 {}
```

A `*` on its own, with no name, ends the positional parameters without collecting extra arguments:

```python
def connect(host, *, port=80, timeout=10):
    return f"{host}:{port} ({timeout} s)"

print(connect("example", port=8080))
```

### How arguments are matched

When a function is called, Python fills its parameters in these steps:

1. Positional arguments fill the positional parameters from the left.
2. Extra positional arguments are collected in `*args`. Without `*args` they raise `TypeError`, such as `f() takes 2 positional arguments but 3 were given`.
3. Keyword arguments fill the parameters of those names. A name that is already filled raises `TypeError: f() got multiple values for argument 'a'`.
4. Keywords that match no parameter are collected in `**kwargs`. Without `**kwargs` they raise `TypeError: f() got an unexpected keyword argument 'x'`.
5. Parameters that are still empty take their default values. A parameter with no default and no argument raises `TypeError: f() missing 1 required positional argument: 'b'`.

### Default values

A parameter written `name=expression` has a default value. The expression is evaluated once, when the `def` runs, not at each call. A mutable default is therefore shared between calls:

```python
def add_item(item, items=[]):     # the list is made once
    items.append(item)
    return items

print(add_item(1), add_item(2))   # [1, 2] [1, 2]
```

Instead, use `None` as the default and create the object inside the function:

```python
def add_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```

After a parameter with a default, every positional-or-keyword parameter must have one too.

## Scopes

A **scope** is a region of the program in which a name has one meaning. Python finds a name by looking in up to four scopes, in this order:

1. **Local**: the names bound in the current function.
2. **Enclosing**: the local names of each enclosing function, innermost first.
3. **Global**: the names bound at the top level of the module.
4. **Built-in**: the names of the `builtins` module, such as `len` and `print`.

A name bound anywhere in a function, by assignment, `for`, `import`, `def` or any other binding, is local to the whole function, unless it is declared [global](04-simple-statements.md#global) or [nonlocal](04-simple-statements.md#nonlocal). Using a local name before it is bound raises `UnboundLocalError`:

```python
x = 10

def show():
    print(x)      # UnboundLocalError: x is local, because of the next line
    x = 20
```

The body of a class is a scope too, but its names are not visible inside the methods of the class. Methods reach them through `self` or the class's name.

```python
def outer():
    message = "from outer"
    def inner():
        return message      # found in the enclosing scope
    return inner()

print(outer())
```

## Closures

A function defined inside another function can use the outer function's local variables, even after the outer function has returned. The inner function, with the variables it keeps, is a **closure**.

```python
def multiplier(factor):
    def times(n):
        return n * factor
    return times

double = multiplier(2)
triple = multiplier(3)
print(double(5), triple(5))     # 10 15
```

A closure keeps the variable, not its value at the time it was created. Functions created in a loop all see the loop variable's last value, unless each takes it as a default:

```python
funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])          # [2, 2, 2]
funcs = [lambda i=i: i for i in range(3)]
print([f() for f in funcs])          # [0, 1, 2]
```

To assign to an enclosing function's variable, declare it with [nonlocal](04-simple-statements.md#nonlocal).

## Recursion

A function can call itself. Each call has its own local variables.

```python
def factorial(n):
    return 1 if n <= 1 else n * factorial(n - 1)

print(factorial(20))
```

Python limits the depth of calls. The limit is 1000 by default, and a deeper recursion raises `RecursionError: maximum recursion depth exceeded`. `sys.setrecursionlimit()` changes the limit. Python does not optimise tail calls.

## Lambdas

`lambda parameters: expression` creates a small anonymous function. [Expressions](03-expressions.md#lambda) describes it.

## Functions are objects

A function is an object like any other. It can be bound to other names, stored in containers, passed as an argument and returned.

```python
def shout(text):
    return text.upper() + "!"

actions = {"shout": shout, "quiet": str.lower}
print(actions["shout"]("hello"))
print(list(map(shout, ["a", "b"])))
```

A function object has attributes that describe it, including `__name__`, `__qualname__`, `__doc__`, `__module__`, `__defaults__`, `__kwdefaults__`, `__annotations__`, `__code__` and `__closure__`. A program can also set its own attributes on a function.

## Decorators

### Decorators

```
@decorator
def name(...):
    ...
```

A **decorator** is a callable that takes a function and returns a replacement. The lines above are equivalent to:

```python
def name(...):
    ...
name = decorator(name)
```

Several decorators are applied from the bottom up. A decorator line can be any expression, so a call that returns a decorator can take arguments.

```python
import functools

def logged(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print("calling", func.__name__, args)
        return func(*args, **kwargs)
    return wrapper

@logged
def add(a, b):
    return a + b

print(add(2, 3))
```

`functools.wraps` copies the name, documentation string and other attributes of the original function to the wrapper. Decorators from the library include [functools.cache](../library/19-functional-modules.md#functoolscache), [property](../library/08-object-types.md#property), [classmethod](../library/08-object-types.md#classmethod), [staticmethod](../library/08-object-types.md#staticmethod) and `dataclasses.dataclass`.

```python
def repeat(times):
    def decorate(func):
        def wrapper(*args):
            for _ in range(times):
                func(*args)
        return wrapper
    return decorate

@repeat(3)
def ping():
    print("ping")

ping()
```

## Annotations

Parameters and the return value can carry annotations, which are expressions that describe them, usually types:

```python
def scale(value: float, factor: float = 2.0) -> float:
    return value * factor
```

Python does not check annotations. It keeps them for tools and for code that reads them. [Annotations and types](12-annotations-and-types.md) describes them.

## See also

- [Classes](07-classes.md)
- [Iterators, generators and coroutines](08-iterators-generators-async.md)
- [The functools module](../library/19-functional-modules.md#functools)

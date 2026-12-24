# Expressions

An expression computes a value. This chapter describes each kind of expression, from the simplest atoms to conditional expressions and lambdas, and ends with the table of operator precedence.

## Atoms

An atom is the simplest part of an expression.

| Atom | Example | Value |
|---|---|---|
| A name | `count` | The object the name refers to. An unbound name raises `NameError`. |
| A literal | `42`, `"text"`, `b"\x00"`, `3.5j` | The constant |
| A parenthesised expression | `(a + b)` | The expression's value |
| A tuple display | `()`, `(1,)`, `(1, 2)` | A new tuple |
| A list display | `[]`, `[1, 2]` | A new list |
| A set display | `{1, 2}` | A new set. `{}` is an empty dictionary, not a set. |
| A dictionary display | `{}`, `{"a": 1}` | A new dictionary |
| A comprehension | `[x * 2 for x in data]` | A new list, set or dictionary |
| A generator expression | `(x * 2 for x in data)` | A generator |
| A yield expression | `(yield value)` | See [Iterators, generators and coroutines](08-iterators-generators-async.md#yield) |

### Tuple displays

A tuple is formed by the comma, not by the parentheses. The parentheses are needed only for the empty tuple, and where the comma would otherwise mean something else, as in a function call.

```python
point = 3, 4         # a tuple
single = (5,)        # a tuple of one item
empty = ()
print(type((5)))     # <class 'int'>: no comma, no tuple
```

### List, set and dictionary displays

A display lists the items between brackets. A trailing comma is allowed. An item written `*iterable` unpacks the iterable into a list, tuple or set display, and `**mapping` unpacks a mapping into a dictionary display.

```python
a = [1, 2, 3]
b = [0, *a, 4]                 # [0, 1, 2, 3, 4]
s = {*"hello"}                 # {'h', 'e', 'l', 'o'}
d = {"x": 1, **{"y": 2}}       # {'x': 1, 'y': 2}
```

In a dictionary display, a later item with an equal key replaces an earlier one.

### Comprehensions

A comprehension builds a list, set or dictionary from one or more loops and conditions.

```
[expression for target in iterable [if condition] [for ...] ...]
{expression for target in iterable ...}
{key: value for target in iterable ...}
```

The `for` and `if` clauses run as nested loops and tests, from left to right. Each time the innermost clause is reached, the expression is evaluated and added to the result.

```python
squares = [n * n for n in range(6)]               # [0, 1, 4, 9, 16, 25]
evens = {n for n in range(10) if n % 2 == 0}      # {0, 2, 4, 6, 8}
pairs = [(x, y) for x in "ab" for y in (1, 2)]    # [('a', 1), ('a', 2), ('b', 1), ('b', 2)]
index = {name: len(name) for name in ["ann", "bob"]}
```

A comprehension runs in its own scope, so its loop variables do not change names outside it. The first iterable is evaluated in the enclosing scope.

### Generator expressions

```
(expression for target in iterable [if condition] ...)
```

A generator expression is written like a list comprehension in parentheses. It does not build a list. Instead, it produces a generator that computes each value when it is requested. The parentheses can be omitted when the generator expression is the only argument of a call.

```python
total = sum(n * n for n in range(1_000_000))
```

## Primaries

A primary is an atom followed by any number of attribute references, subscriptions, slicings and calls. These bind more tightly than any operator.

### Attribute references

```
primary.name
```

Looks up the attribute `name` of the object. A missing attribute raises `AttributeError`. A class can change this behaviour through `__getattr__`, `__getattribute__` or a [descriptor](07-classes.md#descriptors).

```python
import math
print(math.pi)
print("text".upper())
```

### Subscriptions

```
primary[expression]
```

For a sequence, the expression is an integer index. A negative index counts from the end, so `s[-1]` is the last item. An index out of range raises `IndexError`. For a mapping, the expression is a key, and a missing key raises `KeyError`. A class defines the meaning of subscription with `__getitem__`. Several expressions separated by commas form a tuple used as one key.

```python
s = "Python"
print(s[0], s[-1])        # P n
d = {(1, 2): "pair"}
print(d[1, 2])            # pair
```

On a class, a subscription such as `list[int]` returns a generic alias, which is used in type hints.

### Slicings

```
primary[start:stop]
primary[start:stop:step]
```

A slice selects a range of items. `start` is included and `stop` is not. Each part can be omitted, in which case `start` defaults to the beginning, `stop` to the end and `step` to 1. A negative step moves backwards. Indexes out of range are clipped, so slicing never raises `IndexError`.

```python
s = "abcdefgh"
print(s[2:5])     # cde
print(s[:3])      # abc
print(s[::2])     # aceg
print(s[::-1])    # hgfedcba
```

Assigning to a slice of a list replaces those items. The slice notation creates a `slice` object, which can also be created with `slice()`.

### Calls

```
primary(arguments)
```

Calls a callable object with arguments. Arguments are positional, keyword or unpacked:

| Form | Meaning |
|---|---|
| `f(a, b)` | Positional arguments, matched to parameters in order |
| `f(x=1)` | A keyword argument, matched to the parameter named `x` |
| `f(*seq)` | The items of `seq`, as positional arguments |
| `f(**mapping)` | The items of `mapping`, as keyword arguments |

Positional arguments come before keyword arguments, but `*seq` and `**mapping` can be repeated and mixed with them. [Functions](06-functions.md#parameters) explains how arguments are matched to parameters. The call's value is what the callable returns.

```python
args = [3, 4]
opts = {"sep": "-"}
print(*args, **opts)    # 3-4
```

### await

```
await expression
```

Suspends a coroutine until the awaitable object is complete, and returns its result. It can be used only inside an `async def` function. [Iterators, generators and coroutines](08-iterators-generators-async.md#coroutines) describes it.

## Arithmetic operators

### Power

```
a ** b
```

Raises `a` to the power `b`. It binds more tightly than a unary minus on its left and less tightly than one on its right, so `-2 ** 2` is `-4` and `2 ** -1` is `0.5`. Two `int` operands give an `int` when `b` is not negative, and a `float` otherwise. A negative number raised to a fractional power gives a `complex` number. `0 ** -1` raises `ZeroDivisionError`.

```python
print(2 ** 10, 2 ** -1, (-8) ** (1/3))
```

### Unary operators

| Operator | Meaning |
|---|---|
| `-x` | The negation of `x` |
| `+x` | `x` unchanged |
| `~x` | The bitwise inversion of an integer: `-(x + 1)` |

### Multiplication and division

| Operator | Meaning |
|---|---|
| `a * b` | The product. With a sequence and an integer, the sequence repeated: `"ab" * 3` is `"ababab"`. |
| `a @ b` | Matrix multiplication. No built-in type defines it, but libraries do. |
| `a / b` | True division. The result is always a `float` (or `complex`), even for two integers: `7 / 2` is `3.5`. |
| `a // b` | Floor division: the quotient rounded down towards minus infinity. `7 // 2` is `3`, `-7 // 2` is `-4`. |
| `a % b` | The remainder of floor division. It has the sign of `b`: `-7 % 2` is `1`. With a string on the left, it is the [printf-style format operator](../library/04-strings.md#printf-style-formatting). |

Division or remainder by zero raises `ZeroDivisionError: division by zero`. For any numbers, `a == (a // b) * b + a % b`.

### Addition and subtraction

| Operator | Meaning |
|---|---|
| `a + b` | The sum. With two sequences of the same type, their concatenation: `[1] + [2]` is `[1, 2]`. |
| `a - b` | The difference. With two sets, the set difference. |

Adding a `str` and an `int` raises `TypeError: can only concatenate str (not "int") to str`. Convert one of them first, or use an f-string.

### Shifts

| Operator | Meaning |
|---|---|
| `a << n` | `a` shifted left by `n` bits: `a * 2 ** n` |
| `a >> n` | `a` shifted right by `n` bits: `a // 2 ** n` |

Both operands must be integers. A negative shift count raises `ValueError: negative shift count`.

### Bitwise operators

| Operator | Meaning |
|---|---|
| `a & b` | Bitwise and. With sets, the intersection. |
| `a ^ b` | Bitwise exclusive or. With sets, the symmetric difference. |
| `a \| b` | Bitwise or. With sets, the union. With dictionaries, a merged dictionary. With types, a union type for type hints. |

Negative integers behave as if they had an infinite number of 1 bits on the left, as in two's complement.

```python
flags = 0b0101
print(flags & 0b0100, flags | 0b0010, flags ^ 0b1111)   # 4 7 10
```

## Comparisons

```
a < b    a > b    a == b    a >= b    a <= b    a != b
a is b    a is not b    a in b    a not in b
```

The result of every comparison is `True` or `False`. Comparisons can be chained: `a < b < c` means `a < b and b < c`, except that `b` is evaluated only once.

```python
x = 5
print(1 < x <= 10)    # True
```

### Value comparisons

`==` and `!=` test equality. The other four test order. [Objects, values and types](02-data-model.md#comparing-objects) gives the rules for each type. An order comparison between types with no defined order raises `TypeError: '<' not supported between instances of 'int' and 'str'`.

### Membership tests

`x in s` is true when `s` contains `x`. For a string, it tests for a substring. For a dictionary, it tests the keys. `x not in s` is its opposite.

```python
print("ell" in "hello", 3 in [1, 2, 3], "k" in {"k": 1})
```

### Identity tests

`a is b` is true when `a` and `b` are the same object. `a is not b` is its opposite. Use `is` to compare with `None`, and `==` to compare values.

## Boolean operations

### not

```
not x
```

Returns `True` if `x` is false, and `False` otherwise.

### and

```
x and y
```

Evaluates `x`. If it is false, the result is `x`. Otherwise `y` is evaluated and is the result. The right operand is not evaluated when the left one decides the result.

### or

```
x or y
```

Evaluates `x`. If it is true, the result is `x`. Otherwise `y` is evaluated and is the result.

`and` and `or` return one of their operands, not necessarily `True` or `False`. This allows defaults to be written briefly:

```python
name = input("Name? ") or "anonymous"
```

## Assignment expressions

### Assignment expression

```
name := expression
```

The assignment expression, sometimes called the walrus operator, evaluates the expression, binds the value to the name and returns it. It lets a test use a value and keep it in one step. It must be in parentheses when it is used as a statement, and in most other places where it could be confused with `=`.

```python
import re

if (m := re.search(r"\d+", "order 66")) is not None:
    print(m.group())        # 66

while (line := input("> ")) != "quit":
    print(line.upper())
```

The name cannot be an attribute or a subscription. Inside a comprehension, the name is bound in the enclosing scope.

## Conditional expressions

```
value_if_true if condition else value_if_false
```

Evaluates `condition`. If it is true, `value_if_true` is evaluated and is the result. Otherwise `value_if_false` is evaluated and is the result. Only one of the two is evaluated.

```python
n = 3
print("odd" if n % 2 else "even")
```

## Lambdas

### lambda

```
lambda parameters: expression
```

Creates an anonymous function whose body is a single expression. The function returns the expression's value. The parameters have the same forms as in `def`, without annotations. A lambda cannot contain statements.

```python
words = ["banana", "Apple", "cherry"]
print(sorted(words, key=lambda w: w.lower()))
add = lambda a, b=1: a + b
print(add(2), add(2, 5))   # 3 7
```

## Expression lists

Expressions separated by commas form a tuple, except where the commas separate arguments or items of a display. An expression list can include `*iterable`, which unpacks its items into the tuple.

```python
t = 1, 2, *range(3, 5)    # (1, 2, 3, 4)
```

## Order of evaluation

Python evaluates expressions from left to right. In an assignment, the right-hand side is evaluated before the left-hand side. In `a[i] = f()`, `f()` runs first, then `a` and `i`.

## Operator precedence

The table lists the operators from the loosest binding at the top to the tightest at the bottom. Operators on one row have the same precedence and group from left to right, except `**`, which groups from right to left, and comparisons, which chain.

| Operator | Meaning |
|---|---|
| `:=` | Assignment expression |
| `lambda` | Lambda |
| `if` ... `else` | Conditional expression |
| `or` | Boolean or |
| `and` | Boolean and |
| `not x` | Boolean not |
| `in`, `not in`, `is`, `is not`, `<`, `<=`, `>`, `>=`, `!=`, `==` | Comparisons, membership and identity |
| `\|` | Bitwise or |
| `^` | Bitwise exclusive or |
| `&` | Bitwise and |
| `<<`, `>>` | Shifts |
| `+`, `-` | Addition and subtraction |
| `*`, `@`, `/`, `//`, `%` | Multiplication, matrix multiplication, division, remainder |
| `+x`, `-x`, `~x` | Unary plus, minus and bitwise not |
| `**` | Power |
| `await x` | Await |
| `x[i]`, `x[i:j]`, `x(...)`, `x.name` | Subscription, slicing, call, attribute reference |
| `(...)`, `[...]`, `{...}` | Parentheses and displays |

```python
print(1 + 2 * 3)        # 7
print((1 + 2) * 3)      # 9
print(2 ** 3 ** 2)      # 512: 3 ** 2 first
print(not 1 == 2)       # True: == before not
```

## See also

- [Simple statements](04-simple-statements.md)
- [Objects, values and types](02-data-model.md)
- [Keywords and tokens](../appendix/04-keywords-and-tokens.md)

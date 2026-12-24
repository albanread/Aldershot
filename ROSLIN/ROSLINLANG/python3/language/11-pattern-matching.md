# Pattern matching

The `match` statement compares a value with a series of **patterns**, and runs the block of the first pattern that matches. A pattern can test the value's type and shape, and bind parts of it to names, in one step. This chapter describes the statement and every kind of pattern.

## The match statement

### match

```
match subject:
    case pattern:
        suite
    case pattern if guard:
        suite
```

Evaluates the subject expression once. Then it tries each `case` clause in order:

1. It tries to match the subject against the clause's pattern. Matching may bind names.
2. If the pattern matches and the clause has a guard, it evaluates the guard. If the guard is false, the clause fails and the next one is tried.
3. If the pattern matches and the guard, if any, is true, it runs the clause's suite and the statement ends.

If no clause matches, nothing runs. `match` and `case` are [soft keywords](01-lexical-structure.md#soft-keywords), which have this meaning only here.

```python
def describe(command):
    match command.split():
        case []:
            return "nothing"
        case ["quit" | "exit"]:
            return "leave"
        case ["go", direction]:
            return f"move {direction}"
        case ["take", *things] if things:
            return "take " + ", ".join(things)
        case _:
            return "unknown"

print(describe("go north"))         # move north
print(describe("take lamp key"))    # take lamp, key
print(describe("dance"))            # unknown
```

Names bound by a pattern that matched stay bound after the statement. A pattern that failed part-way may also have bound some names, so do not rely on names from a clause that did not run.

### case

`case` begins each clause of a `match` statement. A clause contains one pattern, which can consist of several sub-patterns, and an optional guard, `if expression`. The clauses are tried in order, and only the first that matches runs.

```python
def describe(point):
    match point:
        case (0, 0):
            return "the origin"
        case (x, 0) if x > 0:
            return "on the positive x axis"
        case (x, y):
            return f"at {x}, {y}"

print(describe((4, 0)))      # on the positive x axis
```

See also: [match](#match), [Kinds of pattern](#kinds-of-pattern).

## Kinds of pattern

| Pattern | Example | Matches |
|---|---|---|
| Literal | `42`, `"yes"`, `None`, `True` | A value equal to the literal; `None`, `True` and `False` by identity |
| Capture | `name` | Anything, and binds it to `name` |
| Wildcard | `_` | Anything, and binds nothing |
| Value | `Colour.RED`, `math.pi` | A value equal to the named constant |
| Group | `(pattern)` | What the inner pattern matches |
| Sequence | `[a, b]`, `(x, *rest)` | A sequence with matching items |
| Mapping | `{"id": n}` | A mapping with the given keys and matching values |
| Class | `Point(x=0, y=yy)` | An instance of the class, with matching attributes |
| Or | `1 \| 2 \| 3` | What any one of the alternatives matches |
| As | `[x, y] as pair` | What the pattern matches, and binds the whole value |

### Literal patterns

A literal pattern is a number, a string, `None`, `True` or `False`. Numbers and strings match by `==`, whereas `None`, `True` and `False` match by `is`. Negative numbers and complex numbers such as `-1` or `1 + 2j` are allowed. Strings written next to each other are joined, but f-strings are not allowed.

```python
match status:
    case 200:
        print("ok")
    case 404:
        print("not found")
```

### Capture patterns

A bare name matches any value and binds it to the name. A name can appear only once in a pattern. Because a bare name always matches, a `case` with only a capture pattern must be the last clause, and any clause after it is a `SyntaxError`.

### Wildcard pattern

`_` matches anything and binds nothing. `case _:` is the usual last clause, for every value that the others did not match.

### Value patterns

A dotted name, such as `Colour.RED` or `config.LIMIT`, is looked up and compared with `==`. A plain name cannot be used this way, because it is a capture pattern. To match against a constant, put it in a class, an enum or a module.

```python
from enum import Enum

class Colour(Enum):
    RED = 1
    GREEN = 2

def name(c):
    match c:
        case Colour.RED:
            return "red"
        case Colour.GREEN:
            return "green"
```

### Sequence patterns

A list of patterns in square brackets or parentheses matches a sequence of the same length whose items match the patterns in order. One item can be starred, `*name`, to capture any number of items as a list, or `*_` to skip them.

A sequence pattern matches lists, tuples, ranges and other sequences, but never a `str`, `bytes` or `bytearray`, so that text is not split into characters by accident.

```python
match point:
    case (0, 0):
        print("origin")
    case (x, 0):
        print(f"on the x axis at {x}")
    case (x, y, *more):
        print(f"{x}, {y} and {len(more)} more")
```

### Mapping patterns

```
{key: pattern, ..., **rest}
```

Matches a mapping that has each of the given keys, with values that match the patterns. Other keys are allowed. The keys must be literals or value patterns. `**rest` binds a dictionary of the remaining items.

```python
event = {"type": "click", "x": 10, "y": 20, "button": 4}
match event:
    case {"type": "click", "x": x, "y": y}:
        print("click at", x, y)
    case {"type": "key", "code": code}:
        print("key", code)
```

### Class patterns

```
ClassName(pattern, ..., attribute=pattern, ...)
```

Matches an instance of the class, tested with `isinstance()`. Keyword sub-patterns match the instance's attributes of those names. Positional sub-patterns match the attributes named, in order, by the class's `__match_args__` tuple. Data classes and named tuples set `__match_args__` for you.

For the built-in types `bool`, `bytearray`, `bytes`, `dict`, `float`, `frozenset`, `int`, `list`, `set`, `str` and `tuple`, a single positional sub-pattern matches the whole value. For example, `case int(n):` matches an integer and binds it.

```python
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

def where(p):
    match p:
        case Point(0, 0):
            return "origin"
        case Point(x=0, y=y):
            return f"on the y axis at {y}"
        case Point(x, y) if x == y:
            return "on the diagonal"
        case str(text):
            return "a label: " + text
        case _:
            return "somewhere"

print(where(Point(0, 5)), where(Point(2, 2)), where("home"))
```

A class with no `__match_args__` and positional sub-patterns raises `TypeError` when the clause is tried.

### Or patterns

Patterns separated by `|` match when any one of them matches. Each alternative must bind the same names.

```python
match key:
    case "y" | "Y" | "yes":
        answer = True
    case "n" | "N" | "no":
        answer = False
```

### As patterns

`pattern as name` matches what the pattern matches, and binds the whole matched value to `name`.

```python
match shape:
    case [Point(), Point()] as line:
        print("a line through", line)
```

## Guards

A guard is `if expression` after the pattern. The clause runs only if the pattern matches and the expression is true. The names that the pattern bound can be used in the guard.

```python
match reading:
    case float(t) if t > 100:
        print("too hot")
    case float(t):
        print("fine at", t)
```

## See also

- [Compound statements](05-compound-statements.md)
- [Classes](07-classes.md)
- [Objects, values and types](02-data-model.md#special-method-names)

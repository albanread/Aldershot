# Compound statements

A compound statement contains other statements. It consists of one or more **clauses**. Each clause has a header, which starts with a keyword and ends with a colon, and a **suite**, which is the indented block of statements that follows the header.

```python
if total > 100:          # header
    print("large")       # suite
    total = 100
else:                    # header of the next clause
    print("small")       # suite
```

A suite of simple statements can also follow the colon on the same line, separated by semicolons: `if x: print(x); x = 0`. A suite on the same line cannot contain a compound statement.

This chapter covers `if`, `while`, `for`, `try` and `with`. The other compound statements have their own chapters: `match` in [Pattern matching](11-pattern-matching.md), `def` in [Functions](06-functions.md), `class` in [Classes](07-classes.md), and `async def`, `async for` and `async with` in [Iterators, generators and coroutines](08-iterators-generators-async.md).

## if

### if

```
if condition:
    suite
elif condition:
    suite
else:
    suite
```

Evaluates each condition in turn, until one is true, and runs that clause's suite. If none is true, the `else` suite runs, if there is one. There can be any number of `elif` clauses, and at most one `else`.

```python
def grade(score):
    if score >= 70:
        return "first"
    elif score >= 60:
        return "upper second"
    elif score >= 50:
        return "lower second"
    else:
        return "other"
```

Python has no `switch` statement. Use `if` with `elif`, a dictionary of functions or the [match statement](11-pattern-matching.md) instead.

### elif

`elif` is short for "else if". It is part of the [if](#if) statement above, and is tested only when every condition before it is false.

```python
n = -3
if n > 0:
    print("positive")
elif n < 0:
    print("negative")      # negative
else:
    print("zero")
```

See also: [if](#if), [match](11-pattern-matching.md#match).

### else

`else` introduces the last clause of `if`, `while`, `for` and `try`. Its meaning differs for each, as their sections describe. After a loop, the `else` suite runs only when the loop ends without `break`.

```python
for n in [3, 5, 7]:
    if n % 2 == 0:
        print("found an even number")
        break
else:
    print("no even number")      # no even number
```

See also: [if](#if), [while](#while), [for](#for), [try](#try).

## while

### while

```
while condition:
    suite
else:
    suite
```

Tests the condition, and runs the first suite while it is true. When the condition becomes false, the `else` suite runs, if there is one, and the loop ends. A `break` in the first suite ends the loop without running the `else` suite. A `continue` returns to the test.

```python
n = 27
steps = 0
while n != 1:
    n = n // 2 if n % 2 == 0 else 3 * n + 1
    steps += 1
print(steps)     # 111
```

`while True:` creates a loop that only `break`, `return` or an exception can end.

## for

### for

```
for target in iterable:
    suite
else:
    suite
```

Evaluates the iterable once, and creates an iterator from it. For each item that the iterator returns, it binds the item to the target and runs the first suite. When there are no more items, the `else` suite runs, if there is one. A `break` ends the loop without running the `else` suite.

The target can be any assignment target, including a list of targets that unpacks each item:

```python
for i, name in enumerate(["ann", "bob"], start=1):
    print(i, name)

for key, value in {"x": 1, "y": 2}.items():
    print(key, "=", value)
```

The target keeps its last value after the loop. To loop over numbers, use `range`:

```python
for n in range(10, 0, -2):
    print(n, end=" ")       # 10 8 6 4 2
```

The `else` clause suits a search, because it runs only when the loop did not `break`:

```python
for n in [3, 5, 7]:
    if n % 2 == 0:
        print("found an even number")
        break
else:
    print("all odd")
```

Changing a list while a `for` loop iterates over it can skip or repeat items. Loop over a copy, such as `items[:]`, instead.

## try

### try

```
try:
    suite
except expression as name:
    suite
except expression:
    suite
except:
    suite
else:
    suite
finally:
    suite
```

Runs the `try` suite. If it raises an exception, Python looks through the `except` clauses in order, and runs the first one whose expression matches the exception. The `else` suite runs if the `try` suite raised no exception. The `finally` suite runs last in every case.

A `try` statement must have at least one `except` clause or a `finally` clause. The `else` clause needs an `except` clause.

### except

The expression of an `except` clause is an exception class, or a tuple of them. The clause matches an exception that is an instance of one of those classes or of a subclass. When several classes are listed without `as`, the parentheses can be omitted:

```python
try:
    value = int(text)
except ValueError, TypeError:
    value = 0
```

With `as name`, the exception is bound to `name` while the clause runs. The name is deleted when the clause ends. The classes must be in parentheses when `as` is used.

```python
try:
    f = open("/home/missing.txt")
except (FileNotFoundError, PermissionError) as e:
    print("cannot open:", e)
```

An `except` clause with no expression matches every exception, including `KeyboardInterrupt` and `SystemExit`. It must be the last `except` clause. `except Exception:` is usually better, because it does not catch those two.

If no clause matches, the exception passes to the calling code. If an exception is raised inside an `except` clause, the original exception is kept as the new one's context, and the traceback shows both.

### except\*

```
try:
    suite
except* expression as name:
    suite
```

`except*` handles an [exception group](10-exceptions.md#exception-groups), which is an exception that contains several others. Each `except*` clause handles the exceptions in the group that match its classes, and its name is bound to a new group containing only those. Several `except*` clauses can each handle a part of the same group. Exceptions that no clause matches are raised again as a group.

`break`, `continue` and `return` cannot appear in an `except*` clause. A `try` statement cannot mix `except` and `except*` clauses.

```python
try:
    raise ExceptionGroup("several", [ValueError("a"), KeyError("b")])
except* ValueError as g:
    print("values:", g.exceptions)
except* KeyError as g:
    print("keys:", g.exceptions)
```

### finally

The `finally` suite runs when the `try` statement is left in any way: at the end of the suites, by an exception that is not handled, or by `return`, `break` or `continue`. An unhandled exception is held while the `finally` suite runs, and is raised again when it ends.

```python
f = open("/home/data.txt")
try:
    data = f.read()
finally:
    f.close()
```

`return`, `break` and `continue` in a `finally` suite would discard an exception, so Python issues a `SyntaxWarning` for them, such as `'return' in a 'finally' block`.

## with

### with

```
with expression as target:
    suite
with expression1 as t1, expression2 as t2:
    suite
with (expression1 as t1,
      expression2 as t2):
    suite
```

Runs a suite inside a **context manager**, which is an object with `__enter__` and `__exit__` methods that sets something up before the suite and tidies it up afterwards. The steps are:

1. The expression is evaluated to obtain the context manager.
2. Its `__enter__()` method is called. Its result is bound to the target, if `as target` is given.
3. The suite runs.
4. Its `__exit__()` method is called, however the suite ended. If the suite raised an exception, the exception's type, value and traceback are passed to `__exit__`; otherwise three `None` values are passed.
5. If `__exit__` returns a true value, the exception is discarded. Otherwise it is passed on.

Several context managers in one statement are entered from left to right and exited in the reverse order. Parentheses allow the list to span lines.

Files are context managers that close themselves:

```python
with open("/home/in.txt") as src, open("/home/out.txt", "w") as dst:
    for line in src:
        dst.write(line.upper())
```

The `contextlib` module creates context managers from generator functions:

```python
from contextlib import contextmanager
import time

@contextmanager
def timed(label):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f} s")

with timed("sum"):
    sum(range(1_000_000))
```

## Function and class definitions

### def

```
def name(parameters) -> annotation:
    suite
```

Defines a function. [Functions](06-functions.md) describes it.

### class

```
class Name(bases):
    suite
```

Defines a class. [Classes](07-classes.md) describes it.

### Decorators

```
@decorator
def name(...):
    suite
```

A decorator is an expression on its own line, after `@`, before a `def` or `class`. [Functions](06-functions.md#decorators) describes decorators.

## See also

- [Simple statements](04-simple-statements.md)
- [Pattern matching](11-pattern-matching.md)
- [Errors and exceptions](10-exceptions.md)

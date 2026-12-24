# Iterators, generators and coroutines

This chapter describes the protocol that `for` loops use to step through values, the generators that produce such values on demand, and the coroutines that let a program wait for several things at once.

## Iterables and iterators

An **iterable** is an object that can supply its items one at a time, such as a list, a string, a dictionary, a file or a range. An **iterator** is the object that supplies them, and it remembers its position.

| Object | Method | Meaning |
|---|---|---|
| Iterable | `__iter__()` | Returns a new iterator |
| Iterator | `__next__()` | Returns the next item, or raises `StopIteration` when there are no more |
| Iterator | `__iter__()` | Returns the iterator itself |

`iter(obj)` calls `__iter__`, and `next(it)` calls `__next__`. A `for` loop does both for you:

```python
it = iter([10, 20])
print(next(it))        # 10
print(next(it))        # 20
print(next(it, None))  # None: the default, in place of StopIteration
```

An iterator can be used only once. Once it is exhausted it stays exhausted, so create a new one from the iterable to start again.

A class becomes iterable by defining `__iter__`:

```python
class Countdown:
    def __init__(self, start):
        self.start = start
    def __iter__(self):
        n = self.start
        while n > 0:
            yield n
            n -= 1

print(list(Countdown(3)))    # [3, 2, 1]
```

An object with `__getitem__` that accepts the integers from 0 upwards, raising `IndexError` at the end, is also iterable.

## Generators

A function whose body contains `yield` is a **generator function**. Calling it does not run its body, but returns a **generator**, which is an iterator. Each `next()` runs the body until the next `yield`, which yields a value and pauses the function there. When the body ends, the generator raises `StopIteration`.

```python
def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

from itertools import islice
print(list(islice(fibonacci(), 10)))    # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

A generator computes values only when they are requested, so it can describe an endless series, or a large one, without holding it in memory.

### yield

```
yield
yield expression
yield from iterable
x = yield expression
```

`yield expression` passes the value of the expression to the code iterating over the generator. `yield` alone passes `None`. As an expression, `yield` has a value, which is whatever the caller passes to `send()`, or `None` after a plain `next()`.

`yield from iterable` yields every item of the iterable in turn, as if each were yielded by its own `yield`. When the iterable is another generator, the value of the `yield from` expression is that generator's return value.

```python
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item

print(list(flatten([1, [2, [3, 4]], 5])))    # [1, 2, 3, 4, 5]
```

`yield` can appear only inside a function. A `return value` statement in a generator ends it, and the value is kept in the `StopIteration` exception's `value` attribute.

### Generator methods

| Method | Effect |
|---|---|
| `gen.__next__()` | Resumes the generator, and returns the next yielded value |
| `gen.send(value)` | Resumes the generator with `value` as the result of the paused `yield`, and returns the next yielded value. The first call must send `None`. |
| `gen.throw(exception)` | Raises the exception at the paused `yield`, and returns the next yielded value if the generator handles it |
| `gen.close()` | Raises `GeneratorExit` at the paused `yield`, so that the generator ends and runs its `finally` clauses |

```python
def running_total():
    total = 0
    while True:
        value = yield total
        total += value

acc = running_total()
next(acc)                       # start it: runs to the first yield
print(acc.send(5), acc.send(10))   # 5 15
```

### Generator expressions

A generator expression, `(expression for target in iterable)`, creates a generator without a `def`. [Expressions](03-expressions.md#generator-expressions) describes it.

## Coroutines

A **coroutine** is a function that can pause while it waits for something, such as a timer or a network reply, and let other coroutines run in the meantime. Python's coroutines are run by an **event loop**, which the standard library's `asyncio` module provides. They suit programs that wait for many things at the same time, but they do not run code in parallel.

### async def

```
async def name(parameters):
    suite
```

Defines a coroutine function. Calling it returns a coroutine object, which does nothing until it is awaited or passed to an event loop. Inside its suite, `await`, `async for` and `async with` can be used.

```python
import asyncio

async def say_after(delay, text):
    await asyncio.sleep(delay)
    print(text)

async def main():
    await asyncio.gather(say_after(1, "world"), say_after(0.5, "hello"))

asyncio.run(main())     # hello, then world, after 1 s in all
```

### await

`await expression` pauses the coroutine until the awaitable object completes, and returns its result. An awaitable is a coroutine, an `asyncio` task or future, or an object with an `__await__` method. `await` in an ordinary function raises `SyntaxError: 'await' outside async function`, and at the top level of a module it raises `SyntaxError: 'await' outside function`. The one exception is the prompt that `python3 -m asyncio` provides, which accepts `await` at its top level.

```python
import asyncio

async def later(value, delay):
    await asyncio.sleep(delay)
    return value

async def main():
    a = await later("first", 0.1)
    b, c = await asyncio.gather(later("second", 0.2), later("third", 0.1))
    print(a, b, c)      # first second third

asyncio.run(main())
```

See also: [async def](#async-def), [async for](#async-for), [async with](#async-with).

### async for

```
async for target in async_iterable:
    suite
```

Loops over an **asynchronous iterable**, an object whose `__aiter__` returns an iterator whose `__anext__` is awaitable. Each step may pause the coroutine. An `else` clause works as in `for`.

### async with

```
async with expression as target:
    suite
```

Uses an **asynchronous context manager**, an object with awaitable `__aenter__` and `__aexit__` methods.

### Asynchronous generators

An `async def` function that contains `yield` is an asynchronous generator. It is iterated with `async for`.

```python
import asyncio

async def ticks(n):
    for i in range(n):
        await asyncio.sleep(0.1)
        yield i

async def main():
    async for t in ticks(3):
        print("tick", t)

asyncio.run(main())
```

### Asynchronous comprehensions

Inside an `async def`, a comprehension can use `async for`, and its expressions can use `await`:

```python
results = [x async for x in ticks(5) if x % 2 == 0]
```

## Coroutines on ROSLIN

A Python program on ROSLIN is an ordinary Linux process, so `asyncio` works as it does on Linux: timers, subprocesses, pipes and network sockets can all be awaited. A program that also draws in the game pane can call the pane's methods from a coroutine, because they write to standard output and return immediately. However, `Pane.wait()` sleeps without letting other coroutines run, so an `asyncio` program should pace its frames with `await asyncio.sleep(1 / 60)` instead. [The gamepane module](../riscos/04-gamepane.md) describes the pane.

## See also

- [Compound statements](05-compound-statements.md)
- [The itertools module](../library/19-functional-modules.md#itertools)
- [Built-in functions](../library/01-built-in-functions.md#iter)

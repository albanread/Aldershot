# Functional and data modules

This chapter describes four modules that most programs use sooner or later: `itertools`, which builds iterators; `functools`, which works with functions; `operator`, which provides Python's operators as functions; and `collections`, which adds container types.

## itertools

The `itertools` module is built into the interpreter. Each of its functions returns an iterator, which computes its items on demand.

### Infinite iterators

#### itertools.count

```python
itertools.count(start=0, step=1)
```

Returns `start`, `start + step`, `start + 2*step`, and so on, without end.

```python
from itertools import count
for i in count(10, 5):
    if i > 25:
        break
    print(i)        # 10 15 20 25
```

#### itertools.cycle

```python
itertools.cycle(iterable, /)
```

Returns the items of the iterable, then the same items again, without end.

```python
from itertools import cycle
colours = cycle([1, 2, 3])
print([next(colours) for _ in range(7)])    # [1, 2, 3, 1, 2, 3, 1]
```

#### itertools.repeat

```python
itertools.repeat(object[, times])
```

Returns the object repeatedly, either `times` times or without end.

```python
from itertools import repeat
print(list(map(pow, range(5), repeat(2))))    # [0, 1, 4, 9, 16]
```

### Iterators that end at the shortest input

#### itertools.accumulate

```python
itertools.accumulate(iterable, func=None, *, initial=None)
```

Returns running totals, or running results of a two-argument function.

```python
from itertools import accumulate
import operator
print(list(accumulate([1, 2, 3, 4])), list(accumulate([3, 1, 4], max)))   # [1, 3, 6, 10] [3, 3, 4]
print(list(accumulate([1, 2, 3], operator.mul, initial=10)))              # [10, 10, 20, 60]
```

#### itertools.batched

```python
itertools.batched(iterable, n, *, strict=False)
```

Returns tuples of `n` items at a time. The last tuple can be shorter, unless `strict=True`, which raises `ValueError` for a short last batch.

```python
from itertools import batched
print(list(batched("ABCDEFG", 3)))    # [('A', 'B', 'C'), ('D', 'E', 'F'), ('G',)]
```

#### itertools.chain

```python
itertools.chain(*iterables)
```

Returns the items of the first iterable, then of the second, and so on. `chain.from_iterable(iterables)` takes the iterables from one iterable.

```python
from itertools import chain
print(list(chain([1, 2], "ab")))                       # [1, 2, 'a', 'b']
print(list(chain.from_iterable([[1], [2, 3]])))        # [1, 2, 3]
```

#### itertools.compress

```python
itertools.compress(data, selectors)
```

Returns the items of `data` whose matching item in `selectors` is true.

```python
from itertools import compress
print(list(compress("ABCD", [1, 0, 1, 0])))    # ['A', 'C']
```

#### itertools.dropwhile

```python
itertools.dropwhile(predicate, iterable, /)
```

Skips items while the predicate is true, then returns every remaining item.

```python
from itertools import dropwhile
print(list(dropwhile(lambda x: x < 3, [1, 2, 3, 1])))    # [3, 1]
```

#### itertools.takewhile

```python
itertools.takewhile(predicate, iterable, /)
```

Returns items while the predicate is true, and stops at the first false one.

```python
from itertools import takewhile
print(list(takewhile(lambda x: x < 3, [1, 2, 3, 1])))    # [1, 2]
```

#### itertools.filterfalse

```python
itertools.filterfalse(function, iterable, /)
```

Returns the items for which the function is false, which is the opposite of `filter()`.

```python
from itertools import filterfalse
print(list(filterfalse(str.isdigit, "a1b2")))    # ['a', 'b']
```

#### itertools.groupby

```python
itertools.groupby(iterable, key=None)
```

Returns pairs of a key and an iterator over a run of consecutive items with that key. Sort the data by the same key first to group all equal items together.

```python
from itertools import groupby
words = sorted(["apple", "avocado", "banana", "blueberry", "cherry"])
for letter, group in groupby(words, key=lambda w: w[0]):
    print(letter, list(group))
```

#### itertools.islice

```python
itertools.islice(iterable, stop)
itertools.islice(iterable, start, stop[, step])
```

Returns selected items, as a slice does, from any iterable. The values cannot be negative.

```python
from itertools import islice, count
print(list(islice(count(), 5, 15, 3)))    # [5, 8, 11, 14]
```

#### itertools.pairwise

```python
itertools.pairwise(iterable, /)
```

Returns overlapping pairs of consecutive items.

```python
from itertools import pairwise
points = [(0, 0), (3, 4), (6, 8)]
for a, b in pairwise(points):
    print(a, "to", b)
```

#### itertools.starmap

```python
itertools.starmap(function, iterable, /)
```

Calls the function with each item of the iterable unpacked as its arguments.

```python
from itertools import starmap
print(list(starmap(pow, [(2, 5), (3, 2)])))    # [32, 9]
```

#### itertools.tee

```python
itertools.tee(iterable, n=2, /)
```

Returns `n` independent iterators over the same items.

```python
from itertools import tee
a, b = tee(iter([1, 2, 3]))
print(list(a), list(b))    # [1, 2, 3] [1, 2, 3]
```

#### itertools.zip_longest

```python
itertools.zip_longest(*iterables, fillvalue=None)
```

Works as `zip()`, but continues until the longest iterable is exhausted, and fills the gaps with `fillvalue`.

```python
from itertools import zip_longest
print(list(zip_longest("ab", "xyz", fillvalue="-")))    # [('a', 'x'), ('b', 'y'), ('-', 'z')]
```

### Combinatoric iterators

#### itertools.product

```python
itertools.product(*iterables, repeat=1)
```

Returns the Cartesian product, which is every tuple with one item from each iterable, as nested loops would produce.

```python
from itertools import product
print(list(product("ab", [0, 1])))          # [('a', 0), ('a', 1), ('b', 0), ('b', 1)]
print(len(list(product(range(10), repeat=3))))    # 1000
```

#### itertools.permutations

```python
itertools.permutations(iterable, r=None)
```

Returns every ordering of `r` items from the iterable, or of all of them.

```python
from itertools import permutations
print(["".join(p) for p in permutations("abc", 2)])    # ['ab', 'ac', 'ba', 'bc', 'ca', 'cb']
```

#### itertools.combinations

```python
itertools.combinations(iterable, r)
```

Returns every choice of `r` items, without regard to order and without repeats.

```python
from itertools import combinations
print(list(combinations([1, 2, 3], 2)))    # [(1, 2), (1, 3), (2, 3)]
```

#### itertools.combinations_with_replacement

```python
itertools.combinations_with_replacement(iterable, r)
```

Works as `combinations()`, but an item can be chosen more than once.

```python
from itertools import combinations_with_replacement
print(list(combinations_with_replacement("ab", 2)))    # [('a', 'a'), ('a', 'b'), ('b', 'b')]
```

## functools

#### functools.cache

```python
@functools.cache
```

A decorator that remembers a function's result for each set of arguments, and returns the remembered result when the same arguments are given again. The arguments must be hashable. It has no size limit.

```python
from functools import cache

@cache
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(200))
```

#### functools.lru_cache

```python
@functools.lru_cache(maxsize=128, typed=False)
```

Works as `cache`, but keeps only the `maxsize` most recently used results. `maxsize=None` removes the limit. With `typed=True`, arguments of different types, such as `1` and `1.0`, are cached separately. The decorated function gains `cache_info()` and `cache_clear()`.

```python
from functools import lru_cache

@lru_cache(maxsize=32)
def load_sprite(name):
    print("loading", name)
    return name.upper()

load_sprite("ship"); load_sprite("ship")
print(load_sprite.cache_info())
```

#### functools.cached_property

```python
@functools.cached_property
```

A decorator for a method that turns it into a property computed once, on first use, and then kept in the instance.

```python
from functools import cached_property

class Image:
    def __init__(self, path):
        self.path = path
    @cached_property
    def size(self):
        print("measuring")
        return 640 * 360

img = Image("/home/pic")
print(img.size, img.size)    # measuring is printed once
```

#### functools.partial

```python
functools.partial(func, /, *args, **keywords)
```

Returns a callable that calls `func` with the given arguments placed before any arguments of the call. `functools.Placeholder` in `args` marks a position that the call's arguments fill.

```python
from functools import partial, Placeholder
hex_int = partial(int, base=16)
print(hex_int("a73"))                     # 2675
power_of = partial(pow, Placeholder, 2)
print(power_of(9))                        # 81
```

#### functools.partialmethod

```python
functools.partialmethod(func, /, *args, **keywords)
```

Works as `partial`, for defining methods in a class.

```python
from functools import partialmethod
class Light:
    def set(self, on):
        self.on = on
    switch_on = partialmethod(set, True)
```

#### functools.reduce

```python
functools.reduce(function, iterable[, initial])
```

Applies a two-argument function cumulatively to the items, from the left, and returns the single result.

```python
from functools import reduce
print(reduce(lambda a, b: a * b, [1, 2, 3, 4]))    # 24
```

Errors: `TypeError: reduce() of empty iterable with no initial value`.

#### functools.wraps

```python
@functools.wraps(wrapped, assigned=WRAPPER_ASSIGNMENTS, updated=WRAPPER_UPDATES)
```

A decorator for a wrapper function, which copies the wrapped function's `__module__`, `__name__`, `__qualname__`, `__doc__`, `__annotate__` and `__type_params__`, updates its `__dict__`, and sets `__wrapped__`. [Decorators](../language/06-functions.md#decorators) shows it in use.

#### functools.update_wrapper

```python
functools.update_wrapper(wrapper, wrapped, assigned=WRAPPER_ASSIGNMENTS, updated=WRAPPER_UPDATES)
```

The function behind `wraps`. It copies the attributes to `wrapper` and returns it.

#### functools.total_ordering

```python
@functools.total_ordering
```

A class decorator. Given `__eq__` and one of `__lt__`, `__le__`, `__gt__` or `__ge__`, it fills in the other order comparisons.

```python
from functools import total_ordering

@total_ordering
class Version:
    def __init__(self, *parts): self.parts = parts
    def __eq__(self, o): return self.parts == o.parts
    def __lt__(self, o): return self.parts < o.parts

print(Version(3, 14) >= Version(3, 12))    # True
```

#### functools.cmp_to_key

```python
functools.cmp_to_key(mycmp)
```

Turns an old-style comparison function, which returns a negative number, zero or a positive number, into a key function for `sorted()`.

```python
from functools import cmp_to_key
def by_length_then_text(a, b):
    return (len(a) - len(b)) or ((a > b) - (a < b))
print(sorted(["bb", "a", "ab"], key=cmp_to_key(by_length_then_text)))    # ['a', 'ab', 'bb']
```

#### functools.singledispatch

```python
@functools.singledispatch
```

Makes a function generic, so that it chooses an implementation by the type of its first argument. Implementations are added with `@func.register`.

```python
from functools import singledispatch

@singledispatch
def describe(x):
    return "something"

@describe.register
def _(x: int):
    return f"the integer {x}"

@describe.register
def _(x: list):
    return f"a list of {len(x)}"

print(describe(5), describe([1, 2]), describe("s"))
```

#### functools.singledispatchmethod

```python
@functools.singledispatchmethod
```

Works as `singledispatch`, for methods. It dispatches on the type of the first argument after `self`.

#### functools.Placeholder

```python
functools.Placeholder
```

A marker for `functools.partial()`. A positional argument given as `Placeholder` is left open, and is filled by the first positional argument of the call.

```python
from functools import partial, Placeholder
square = partial(pow, Placeholder, 2)
print(square(7))    # 49
```

#### functools.WRAPPER_ASSIGNMENTS

```python
functools.WRAPPER_ASSIGNMENTS
```

The names of the attributes that `functools.update_wrapper()` and `functools.wraps()` copy from the wrapped function: `('__module__', '__name__', '__qualname__', '__doc__', '__annotate__', '__type_params__')`.

```python
import functools
print(functools.WRAPPER_ASSIGNMENTS)
```

#### functools.WRAPPER_UPDATES

```python
functools.WRAPPER_UPDATES
```

The names of the attributes that `functools.update_wrapper()` updates from the wrapped function rather than replaces: `('__dict__',)`.

```python
import functools
print(functools.WRAPPER_UPDATES)    # ('__dict__',)
```

## operator

The `operator` module provides Python's operators as functions, for use where a function is required, as with `sorted()`, `map()` and `reduce()`.

| Function | Operation |
|---|---|
| `add(a, b)`, `sub`, `mul`, `truediv`, `floordiv`, `mod`, `pow`, `matmul` | `a + b`, `-`, `*`, `/`, `//`, `%`, `**`, `@` |
| `neg(a)`, `pos(a)`, `abs(a)`, `invert(a)` | `-a`, `+a`, `abs(a)`, `~a` |
| `and_(a, b)`, `or_`, `xor`, `lshift`, `rshift` | `&`, `\|`, `^`, `<<`, `>>` |
| `lt(a, b)`, `le`, `eq`, `ne`, `ge`, `gt` | `<`, `<=`, `==`, `!=`, `>=`, `>` |
| `not_(a)`, `truth(a)`, `is_(a, b)`, `is_not(a, b)` | `not a`, `bool(a)`, `is`, `is not` |
| `is_none(a)`, `is_not_none(a)` | `a is None`, `a is not None` |
| `contains(a, b)` | `b in a` |
| `getitem(a, b)`, `setitem(a, b, c)`, `delitem(a, b)` | `a[b]`, `a[b] = c`, `del a[b]` |
| `concat(a, b)`, `countOf(a, b)`, `indexOf(a, b)` | `a + b` for sequences, count, index |
| `index(a)`, `length_hint(obj, default=0)` | `a.__index__()`, an estimate of `len()` |
| `call(obj, /, *args, **kwargs)` | `obj(*args, **kwargs)` |
| `iadd(a, b)` and the other `i` forms | `a += b` and the other augmented assignments |

#### operator.add

```python
operator.add(a, b, /)
```

Returns `a + b`.

```python
import operator
from functools import reduce
print(reduce(operator.add, [1, 2, 3]))    # 6
```

#### operator.sub

```python
operator.sub(a, b, /)
```

Returns `a - b`.

```python
import operator
print(operator.sub(6, 3))
```

#### operator.mul

```python
operator.mul(a, b, /)
```

Returns `a * b`.

```python
import operator
print(list(map(operator.mul, [1, 2], [3, 4])))    # [3, 8]
```

#### operator.truediv

```python
operator.truediv(a, b, /)
```

Returns `a / b`.

```python
import operator
print(operator.truediv(6, 3))
```

#### operator.floordiv

```python
operator.floordiv(a, b, /)
```

Returns `a // b`.

```python
import operator
print(operator.floordiv(6, 3))
```

#### operator.mod

```python
operator.mod(a, b, /)
```

Returns `a % b`.

```python
import operator
print(operator.mod(6, 3))
```

#### operator.pow

```python
operator.pow(a, b, /)
```

Returns `a ** b`.

```python
import operator
print(operator.pow(6, 3))
```

#### operator.matmul

```python
operator.matmul(a, b, /)
```

Returns `a @ b`. No built-in type defines `@`. It is for types such as matrices that define `__matmul__`.

#### operator.neg

```python
operator.neg(a, /)
```

Returns `-a`.

```python
import operator
print(list(map(operator.neg, [1, -2])))    # [-1, 2]
```

#### operator.pos

```python
operator.pos(a, /)
```

Returns `+a`.

```python
import operator
print(operator.pos(5))
```

#### operator.abs

```python
operator.abs(a, /)
```

Returns `abs(a)`.

```python
import operator
print(operator.abs(5))
```

#### operator.invert

```python
operator.invert(a, /)
```

Returns `~a`.

```python
import operator
print(operator.invert(5))
```

#### operator.inv

```python
operator.inv(a, /)
```

Returns `~a`. It is another name for `operator.invert`.

```python
import operator
print(operator.inv(5))
```

#### operator.and_

```python
operator.and_(a, b, /)
```

Returns `a & b`.

```python
import operator
print(operator.and_(6, 3))
```

#### operator.or_

```python
operator.or_(a, b, /)
```

Returns `a | b`.

```python
import operator
print(operator.or_(6, 3))
```

#### operator.xor

```python
operator.xor(a, b, /)
```

Returns `a ^ b`.

```python
import operator
print(operator.xor(6, 3))
```

#### operator.lshift

```python
operator.lshift(a, b, /)
```

Returns `a << b`.

```python
import operator
print(operator.lshift(6, 3))
```

#### operator.rshift

```python
operator.rshift(a, b, /)
```

Returns `a >> b`.

```python
import operator
print(operator.rshift(6, 3))
```

#### operator.lt

```python
operator.lt(a, b, /)
```

Returns `a < b`.

```python
import operator
print(operator.lt(1, 2))    # True
```

#### operator.le

```python
operator.le(a, b, /)
```

Returns `a <= b`.

```python
import operator
print(operator.le(6, 3))
```

#### operator.eq

```python
operator.eq(a, b, /)
```

Returns `a == b`.

```python
import operator
print(operator.eq(6, 3))
```

#### operator.ne

```python
operator.ne(a, b, /)
```

Returns `a != b`.

```python
import operator
print(operator.ne(6, 3))
```

#### operator.ge

```python
operator.ge(a, b, /)
```

Returns `a >= b`.

```python
import operator
print(operator.ge(6, 3))
```

#### operator.gt

```python
operator.gt(a, b, /)
```

Returns `a > b`.

```python
import operator
print(operator.gt(6, 3))
```

#### operator.not_

```python
operator.not_(a, /)
```

Returns `not a`.

```python
import operator
print(operator.not_(0))    # True
```

#### operator.truth

```python
operator.truth(a, /)
```

Returns `bool(a)`.

```python
import operator
print(operator.truth(5))
```

#### operator.is_

```python
operator.is_(a, b, /)
```

Returns `a is b`.

```python
import operator
print(operator.is_(None, None))
```

#### operator.is_not

```python
operator.is_not(a, b, /)
```

Returns `a is not b`.

```python
import operator
print(operator.is_not(None, None))
```

#### operator.is_none

```python
operator.is_none(a, /)
```

Returns `a is None`.

```python
import operator
print(list(filter(operator.is_not_none, [1, None, 2])))    # [1, 2]
```

#### operator.is_not_none

```python
operator.is_not_none(a, /)
```

Returns `a is not None`.

```python
import operator
print(operator.is_not_none(5))
```

#### operator.contains

```python
operator.contains(a, b, /)
```

Returns `b in a`.

```python
import operator
print(operator.contains([1, 2], 2))    # True
```

#### operator.getitem

```python
operator.getitem(a, b, /)
```

Returns `a[b]`.

```python
import operator
print(operator.getitem('abc', 1))    # b
```

#### operator.delitem

```python
operator.delitem(a, b, /)
```

Performs `del a[b]` and returns `None`.

```python
import operator
d = {'a': 1}
operator.delitem(d, 'a')
print(d)    # {}
```

#### operator.concat

```python
operator.concat(a, b, /)
```

Returns `a + b` for two sequences. It raises `TypeError` if `a` is not a sequence.

```python
import operator
print(operator.concat([1], [2]))    # [1, 2]
```

#### operator.index

```python
operator.index(a, /)
```

Returns `a.__index__()`.

```python
import operator
print(operator.index(5))
```

#### operator.setitem

```python
operator.setitem(a, b, c, /)
```

Performs `a[b] = c` and returns `None`.

```python
import operator
d = {}
operator.setitem(d, 'x', 1)
print(d)    # {'x': 1}
```

#### operator.countOf

```python
operator.countOf(a, b, /)
```

Returns the number of items of `a` that are equal to, or are, `b`.

```python
import operator
print(operator.countOf([1, 2, 1], 1))    # 2
```

#### operator.indexOf

```python
operator.indexOf(a, b, /)
```

Returns the index of the first item of `a` that is equal to, or is, `b`. It raises `ValueError` if there is none.

```python
import operator
print(operator.indexOf('abc', 'c'))    # 2
```

#### operator.length_hint

```python
operator.length_hint(obj, default=0, /)
```

Returns the length of `obj` if it has one, or else an estimate from its `__length_hint__()` method, or else `default`.

```python
import operator
print(operator.length_hint(iter([1, 2, 3])))    # 3
```

#### operator.call

```python
operator.call(obj, /, *args, **kwargs)
```

Returns `obj(*args, **kwargs)`.

```python
import operator
print(operator.call(max, 3, 7))    # 7
```

#### operator.iadd

```python
operator.iadd(a, b, /)
```

Performs `a += b` and returns the result, which for a mutable `a` is `a` itself. The other in-place forms are `isub`, `imul`, `itruediv`, `ifloordiv`, `imod`, `ipow`, `imatmul`, `iand`, `ior`, `ixor`, `ilshift`, `irshift` and `iconcat`, each for its augmented assignment.

```python
import operator
lst = [1]
print(operator.iadd(lst, [2]), lst)    # [1, 2] [1, 2]
```

#### operator.isub

```python
operator.isub(a, b, /)
```

Performs `a -= b` and returns the result.

```python
import operator
print(operator.isub(6, 3))
```

#### operator.imul

```python
operator.imul(a, b, /)
```

Performs `a *= b` and returns the result.

```python
import operator
print(operator.imul(6, 3))
```

#### operator.itruediv

```python
operator.itruediv(a, b, /)
```

Performs `a /= b` and returns the result.

```python
import operator
print(operator.itruediv(6, 3))
```

#### operator.ifloordiv

```python
operator.ifloordiv(a, b, /)
```

Performs `a //= b` and returns the result.

```python
import operator
print(operator.ifloordiv(6, 3))
```

#### operator.imod

```python
operator.imod(a, b, /)
```

Performs `a %= b` and returns the result.

```python
import operator
print(operator.imod(6, 3))
```

#### operator.ipow

```python
operator.ipow(a, b, /)
```

Performs `a **= b` and returns the result.

```python
import operator
print(operator.ipow(6, 3))
```

#### operator.imatmul

```python
operator.imatmul(a, b, /)
```

Performs `a @= b` and returns the result.

#### operator.iand

```python
operator.iand(a, b, /)
```

Performs `a &= b` and returns the result.

```python
import operator
print(operator.iand(6, 3))
```

#### operator.ior

```python
operator.ior(a, b, /)
```

Performs `a |= b` and returns the result.

```python
import operator
print(operator.ior(6, 3))
```

#### operator.ixor

```python
operator.ixor(a, b, /)
```

Performs `a ^= b` and returns the result.

```python
import operator
print(operator.ixor(6, 3))
```

#### operator.ilshift

```python
operator.ilshift(a, b, /)
```

Performs `a <<= b` and returns the result.

```python
import operator
print(operator.ilshift(6, 3))
```

#### operator.irshift

```python
operator.irshift(a, b, /)
```

Performs `a >>= b` and returns the result.

```python
import operator
print(operator.irshift(6, 3))
```

#### operator.iconcat

```python
operator.iconcat(a, b, /)
```

Performs `a += b` for two sequences and returns the result.

```python
import operator
print(operator.iconcat([1], [2]))    # [1, 2]
```

#### operator.itemgetter

```python
operator.itemgetter(item, /, *items)
```

Returns a function that fetches the given items from its argument, as `obj[item]` does. The function returns one value, or a tuple of several.

```python
from operator import itemgetter
rows = [("ann", 31), ("bob", 25)]
print(sorted(rows, key=itemgetter(1)))      # [('bob', 25), ('ann', 31)]
```

#### operator.attrgetter

```python
operator.attrgetter(attr, /, *attrs)
```

Returns a function that fetches the given attributes from its argument. A dotted name fetches through several levels.

```python
from operator import attrgetter
from types import SimpleNamespace as NS
items = [NS(name="b", size=2), NS(name="a", size=5)]
print([i.name for i in sorted(items, key=attrgetter("name"))])    # ['a', 'b']
```

#### operator.methodcaller

```python
operator.methodcaller(name, /, *args, **kwargs)
```

Returns a function that calls the named method on its argument, with the given arguments.

```python
from operator import methodcaller
print(list(map(methodcaller("split", ","), ["a,b", "c"])))    # [['a', 'b'], ['c']]
```

## collections

#### collections.Counter

```python
collections.Counter(iterable=None, /, **kwds)
```

A dictionary that counts things, in which each key's value is its count. A missing key has the count 0 rather than raising `KeyError`.

| Method | Result |
|---|---|
| `most_common(n=None)` | The `n` most common items and their counts, most common first |
| `elements()` | Each key, repeated as many times as its count |
| `update(iterable)`, `subtract(iterable)` | Adds or subtracts counts |
| `total()` | The sum of the counts |
| `c1 + c2`, `c1 - c2`, `c1 & c2`, `c1 \| c2` | Sums, differences, minimums and maximums of counts |

```python
from collections import Counter
c = Counter("mississippi")
print(c.most_common(2), c["s"], c["z"], c.total())    # [('i', 4), ('s', 4)] 4 0 11
```

#### collections.defaultdict

```python
collections.defaultdict(default_factory=None, /, *args, **kwargs)
```

A dictionary that creates a value for a missing key by calling `default_factory` with no arguments, and stores it.

```python
from collections import defaultdict
by_type = defaultdict(list)
for name in ["a,ff9", "b,fff", "c,ff9"]:
    by_type[name[-3:]].append(name)
print(dict(by_type))     # {'ff9': ['a,ff9', 'c,ff9'], 'fff': ['b,fff']}
```

#### collections.deque

```python
collections.deque(iterable=(), maxlen=None)
```

A double-ended queue, in which adding and removing items at either end takes constant time. With `maxlen`, adding to a full deque discards an item from the other end.

| Method | Effect |
|---|---|
| `append(x)`, `appendleft(x)` | Adds at the right or the left |
| `pop()`, `popleft()` | Removes and returns from the right or the left |
| `extend(it)`, `extendleft(it)` | Adds several items |
| `rotate(n=1)` | Rotates `n` steps to the right, or to the left if negative |
| `clear()`, `copy()`, `count(x)`, `index(x)`, `insert(i, x)`, `remove(x)`, `reverse()` | As for lists |
| `maxlen` | The maximum length, or `None` |

```python
from collections import deque
recent = deque(maxlen=3)
for key in "abcde":
    recent.append(key)
print(recent)            # deque(['c', 'd', 'e'], maxlen=3)
```

#### collections.namedtuple

```python
collections.namedtuple(typename, field_names, *, rename=False, defaults=None, module=None)
```

Creates a subclass of `tuple` whose items can also be accessed by name. `field_names` is a list of names, or a string of names separated by spaces or commas.

```python
from collections import namedtuple
Point = namedtuple("Point", "x y")
p = Point(3, 4)
print(p.x, p[1], p._asdict(), p._replace(x=0))    # 3 4 {'x': 3, 'y': 4} Point(x=0, y=4)
```

The class has the methods `_make(iterable)`, `_asdict()` and `_replace(**kwargs)`, and the attributes `_fields` and `_field_defaults`.

#### collections.OrderedDict

```python
collections.OrderedDict(*args, **kwargs)
```

A dictionary with extra methods for reordering: `move_to_end(key, last=True)` and `popitem(last=True)`. Ordinary dictionaries keep insertion order too, but `OrderedDict` suits code that moves items, such as a cache of recently used items.

```python
from collections import OrderedDict
d = OrderedDict(a=1, b=2, c=3)
d.move_to_end("a")
print(list(d))      # ['b', 'c', 'a']
```

#### collections.ChainMap

```python
collections.ChainMap(*maps)
```

A view of several mappings as one. A lookup searches them in order, and changes are made to the first. It suits layered settings, such as defaults beneath user choices.

```python
from collections import ChainMap
defaults = {"volume": 5, "speed": 1}
choices = {"volume": 8}
settings = ChainMap(choices, defaults)
print(settings["volume"], settings["speed"])    # 8 1
```

#### collections.UserDict

```python
collections.UserDict(dict=None, /, **kwargs)
```

A class that wraps a dictionary, kept in its `data` attribute, for subclassing when overriding `dict`'s own methods would not be enough.

#### collections.UserList

```python
collections.UserList(initlist=None)
```

A class that wraps a list, kept in `data`, for subclassing.

#### collections.UserString

```python
collections.UserString(seq)
```

A class that wraps a string, kept in `data`, for subclassing.

### collections.abc

The `collections.abc` module defines abstract base classes for containers: `Iterable`, `Iterator`, `Generator`, `Sized`, `Container`, `Callable`, `Hashable`, `Collection`, `Sequence`, `MutableSequence`, `Set`, `MutableSet`, `Mapping`, `MutableMapping`, `MappingView`, `KeysView`, `ItemsView`, `ValuesView`, `Awaitable`, `Coroutine`, `AsyncIterable`, `AsyncIterator`, `AsyncGenerator`, `Buffer` and `Reversible`. `isinstance()` with them tests what an object can do, and subclassing one supplies the derived methods.

```python
from collections.abc import Mapping, Iterable
print(isinstance({}, Mapping), isinstance("ab", Iterable), isinstance(5, Iterable))   # True True False
```

## See also

- [Iterators, generators and coroutines](../language/08-iterators-generators-async.md)
- [Functions](../language/06-functions.md)
- [Sets and dictionaries](07-sets-and-dicts.md)

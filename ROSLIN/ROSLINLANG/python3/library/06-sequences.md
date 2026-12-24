# Lists, tuples and ranges

A sequence holds items in order, numbered from 0. This chapter describes the operations that every sequence supports, then the three general sequence types: `list`, which is mutable, `tuple`, which is not, and `range`, which computes its numbers on demand. Strings and bytes are sequences too, and have their own chapters.

## Common sequence operations

These operations work on every sequence: `list`, `tuple`, `range`, `str`, `bytes` and `bytearray`.

| Operation | Result |
|---|---|
| `x in s`, `x not in s` | Whether an item of `s` equals `x` |
| `s + t` | The two joined. Not for `range`. |
| `s * n`, `n * s` | `s` repeated `n` times. Not for `range`. |
| `s[i]` | The item at index `i`. A negative index counts from the end. |
| `s[i:j]`, `s[i:j:k]` | A slice, of the same type |
| `len(s)` | The number of items |
| `min(s)`, `max(s)` | The smallest and largest items |
| `s.index(x[, i[, j]])` | The index of the first item equal to `x`, in `s[i:j]` |
| `s.count(x)` | The number of items equal to `x` |
| `==`, `<` and the other comparisons | Item by item, then by length; only between the same types |

`s * n` copies references, not objects. `[[]] * 3` is a list of three references to one inner list.

```python
grid = [[0] * 3 for _ in range(3)]    # three separate rows
grid[0][0] = 1
print(grid)       # [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
```

## Mutable sequence operations

These work on `list` and `bytearray`:

| Operation | Effect |
|---|---|
| `s[i] = x` | Replaces item `i` |
| `s[i:j] = t` | Replaces the slice with the items of the iterable `t`, which may be of another length |
| `s[i:j:k] = t` | Replaces the items of an extended slice; `t` must have the same number of items |
| `del s[i]`, `del s[i:j]`, `del s[i:j:k]` | Removes the items |
| `s += t` | Extends `s` with the items of `t`, in place |
| `s *= n` | Repeats the contents in place |

## list

### list

```python
list()
list(iterable)
```

Creates a new list, which is empty or contains the items of the iterable. Lists are also created with square brackets, `[1, 2]`, and with list comprehensions.

```python
print(list("abc"), list(range(3)), list({"x": 1}))    # ['a', 'b', 'c'] [0, 1, 2] ['x']
```

A list can hold objects of any mixture of types. Indexing past the end raises `IndexError: list index out of range`.

See also: [Comprehensions](../language/03-expressions.md#comprehensions).

#### list.append

```python
list.append(object, /)
```

Adds one item at the end.

```python
stack = [1, 2]
stack.append(3)
print(stack)       # [1, 2, 3]
```

#### list.extend

```python
list.extend(iterable, /)
```

Adds every item of the iterable at the end. `a.extend(b)` is the same as `a += b`.

```python
a = [1]
a.extend((2, 3))
print(a)           # [1, 2, 3]
```

#### list.insert

```python
list.insert(index, object, /)
```

Inserts an item before the index. An index past the end appends the item.

```python
a = ["b", "c"]
a.insert(0, "a")
print(a)           # ['a', 'b', 'c']
```

#### list.remove

```python
list.remove(value, /)
```

Removes the first item equal to `value`.

```python
a = [1, 2, 1]
a.remove(1)
print(a)           # [2, 1]
```

Errors: `ValueError: list.remove(x): x not in list`.

#### list.pop

```python
list.pop(index=-1, /)
```

Removes and returns the item at the index, the last by default. Together with `append`, it lets a list be used as a stack.

```python
a = [1, 2, 3]
print(a.pop(), a.pop(0), a)    # 3 1 [2]
```

Errors: `IndexError: pop from empty list`, `IndexError: pop index out of range`.

#### list.clear

```python
list.clear()
```

Removes every item. `del a[:]` does the same.

#### list.copy

```python
list.copy()
```

Returns a shallow copy, which is a new list holding the same objects. `a[:]` does the same. The `copy` module's `deepcopy()` copies the objects too.

```python
a = [[1], [2]]
b = a.copy()
b[0].append(9)
print(a)           # [[1, 9], [2]]: the inner lists are shared
```

#### list.count

```python
list.count(value, /)
```

Returns the number of items equal to `value`.

```python
print([1, 2, 1, 1].count(1))    # 3
```

#### list.index

```python
list.index(value, start=0, stop=sys.maxsize, /)
```

Returns the index of the first item equal to `value`, searching `a[start:stop]`.

```python
print(["a", "b", "c"].index("c"))    # 2
```

Errors: `ValueError: list.index(x): x not in list`.

#### list.reverse

```python
list.reverse()
```

Reverses the list in place, and returns `None`. `reversed(a)` returns an iterator over the list backwards, and `a[::-1]` a reversed copy.

```python
a = [1, 2, 3]
a.reverse()
print(a)           # [3, 2, 1]
```

#### list.sort

```python
list.sort(*, key=None, reverse=False)
```

Sorts the list in place, in ascending order, and returns `None`. `key` is a function that returns the value to sort each item by. `reverse=True` sorts in descending order. The sort is stable, so sorting by one key and then by another sorts by both.

```python
files = ["b.txt", "A.txt", "c.TXT"]
files.sort(key=str.lower)
print(files)                    # ['A.txt', 'b.txt', 'c.TXT']
scores = [("ann", 3), ("bob", 5), ("cy", 3)]
scores.sort(key=lambda s: s[1], reverse=True)
print(scores)                   # [('bob', 5), ('ann', 3), ('cy', 3)]
```

A common mistake is `a = a.sort()`, which sets `a` to `None`. Use `sorted(a)` for a new list.

Errors: `TypeError` when items cannot be compared, such as numbers and strings together.

See also: [sorted](01-built-in-functions.md#sorted), [The operator module](19-functional-modules.md#operator).

## tuple

### tuple

```python
tuple()
tuple(iterable)
```

Creates a new tuple, which is empty or contains the items of the iterable. Tuples are also created by commas, so `1, 2` is a tuple, and `(1,)` is a tuple of one item. A tuple is immutable, so it can be a dictionary key when its items are hashable.

```python
point = (3, 4)
x, y = point
locations = {(0, 0): "origin"}
print(tuple("ab"), locations[(0, 0)])    # ('a', 'b') origin
```

Tuples suit fixed groups of values of different kinds, such as a record, whereas lists suit varying numbers of values of one kind. `collections.namedtuple` and `typing.NamedTuple` create tuples whose items also have names.

#### tuple.count

```python
tuple.count(value, /)
```

Returns the number of items equal to `value`.

```python
print((1, 1, 2).count(1))    # 2
```

#### tuple.index

```python
tuple.index(value, start=0, stop=sys.maxsize, /)
```

Returns the index of the first item equal to `value`.

Errors: `ValueError: tuple.index(x): x not in tuple`.

## range

### range

```python
range(stop)
range(start, stop, step=1)
```

Returns an immutable sequence of the integers from `start`, which defaults to 0, up to but not including `stop`, in steps of `step`. A negative step counts down. A range does not store its numbers but computes each one when asked, so `range(10**12)` takes almost no memory.

```python
print(list(range(5)), list(range(2, 10, 3)), list(range(5, 0, -1)))
# [0, 1, 2, 3, 4] [2, 5, 8] [5, 4, 3, 2, 1]
r = range(0, 100, 7)
print(len(r), r[3], 49 in r, r[-1])   # 15 21 True 98
```

Two ranges are equal when they produce the same numbers: `range(0) == range(5, 5)`.

Errors: `ValueError: range() arg 3 must not be zero`. `TypeError: 'float' object cannot be interpreted as an integer`.

#### range.start

The first value, `start`. A read-only attribute.

#### range.stop

The `stop` value. A read-only attribute.

#### range.step

The `step` value. A read-only attribute.

#### range.count

```python
range.count(value, /)
```

Returns 1 if `value` is in the range, and 0 otherwise.

#### range.index

```python
range.index(value, /)
```

Returns the index of `value` in the range.

```python
print(range(10, 20, 2).index(14))    # 2
```

Errors: `ValueError: 15 is not in range`.

## Copying and unpacking

| To | Write |
|---|---|
| Copy a list | `b = a.copy()` or `b = a[:]` or `b = list(a)` |
| Copy nested lists too | `import copy; b = copy.deepcopy(a)` |
| Unpack items into names | `first, second = pair` |
| Take the first item and the rest | `first, *rest = items` |
| Join lists | `[*a, *b]` or `a + b` |

## See also

- [Sets and dictionaries](07-sets-and-dicts.md)
- [The collections module](19-functional-modules.md#collections)
- [Object types](08-object-types.md)

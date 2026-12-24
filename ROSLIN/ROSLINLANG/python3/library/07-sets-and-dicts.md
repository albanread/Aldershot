# Sets and dictionaries

A set holds distinct values without order. A dictionary maps keys to values. Both find an item by its hash, so testing whether a value is in a set, or looking up a key, takes about the same time however many items there are. Set members and dictionary keys must be **hashable**. Numbers, strings, bytes, tuples of hashable items, frozensets and most user-defined objects are hashable, but lists, dictionaries and sets are not.

## set and frozenset

### set

```python
set()
set(iterable)
```

Creates a new mutable set, which is empty or contains the distinct items of the iterable. A set display, `{1, 2, 3}`, also creates one, but `{}` is an empty dictionary, not a set.

```python
words = "the cat and the hat".split()
print(set(words))          # {'the', 'cat', 'and', 'hat'}, in some order
print(len(set(words)))     # 4
```

The order in which a set produces its items is not defined and can differ between runs.

Errors: `TypeError: unhashable type: 'list'`.

### frozenset

```python
frozenset()
frozenset(iterable)
```

Creates an immutable set. A frozenset is hashable, so it can be a member of a set or a key of a dictionary. It has every method of `set` that does not change the set.

```python
pair = frozenset({"x", "y"})
seen = {pair: 1}
print(frozenset({"y", "x"}) in seen)    # True
```

### Set operations

| Operation | Method | Result |
|---|---|---|
| `len(s)` | | The number of items |
| `x in s` | | Whether `x` is a member |
| `s \| t` | `s.union(t, ...)` | Every item of either |
| `s & t` | `s.intersection(t, ...)` | The items of both |
| `s - t` | `s.difference(t, ...)` | The items of `s` that are not in `t` |
| `s ^ t` | `s.symmetric_difference(t)` | The items of exactly one |
| `s <= t` | `s.issubset(t)` | Whether every item of `s` is in `t` |
| `s < t` | | A subset that is not equal |
| `s >= t` | `s.issuperset(t)` | Whether every item of `t` is in `s` |
| `s > t` | | A superset that is not equal |
| `s == t` | | The same members |

The operators need both operands to be sets, but the methods accept any iterables.

```python
a, b = {1, 2, 3}, {3, 4}
print(a | b, a & b, a - b, a ^ b)       # {1, 2, 3, 4} {3} {1, 2} {1, 2, 4}
print({1, 2} <= a, a.union([9]))        # True {1, 2, 3, 9}
```

#### set.add

```python
set.add(object, /)
```

Adds an item. Adding an item that is already present does nothing.

```python
s = {1}; s.add(2); s.add(2); print(s)    # {1, 2}
```

#### set.remove

```python
set.remove(object, /)
```

Removes an item.

Errors: `KeyError` if the item is not present.

#### set.discard

```python
set.discard(object, /)
```

Removes an item if it is present, and does nothing otherwise.

```python
s = {1, 2}; s.discard(5); print(s)    # {1, 2}
```

#### set.pop

```python
set.pop()
```

Removes and returns an arbitrary item.

Errors: `KeyError: 'pop from an empty set'`.

#### set.clear

```python
set.clear()
```

Removes every item.

#### set.copy

```python
set.copy()
```

Returns a shallow copy.

#### set.union

```python
set.union(*others)
```

Returns a new set of the items of the set and of every other iterable.

```python
print({1}.union([2], (3,)))    # {1, 2, 3}
```

#### set.intersection

```python
set.intersection(*others)
```

Returns a new set of the items that are in the set and in every other iterable.

#### set.difference

```python
set.difference(*others)
```

Returns a new set of the items that are in the set but in none of the others.

#### set.symmetric_difference

```python
set.symmetric_difference(other, /)
```

Returns a new set of the items that are in exactly one of the two.

#### set.update

```python
set.update(*others)
```

Adds the items of every other iterable. `s |= t` does the same with a set.

```python
s = {1}; s.update([2, 3], "a"); print(s)    # {1, 2, 3, 'a'}
```

#### set.intersection_update

```python
set.intersection_update(*others)
```

Keeps only the items that are also in every other iterable. `s &= t` does the same.

#### set.difference_update

```python
set.difference_update(*others)
```

Removes the items found in any other iterable. `s -= t` does the same.

#### set.symmetric_difference_update

```python
set.symmetric_difference_update(other, /)
```

Keeps the items that are in exactly one of the two. `s ^= t` does the same.

#### set.isdisjoint

```python
set.isdisjoint(other, /)
```

Returns `True` if the set and the other have no item in common.

```python
print({1, 2}.isdisjoint({3}))    # True
```

#### set.issubset

```python
set.issubset(other, /)
```

Returns `True` if every item of the set is in the other.

#### set.issuperset

```python
set.issuperset(other, /)
```

Returns `True` if every item of the other is in the set.

## dict

### dict

```python
dict()
dict(mapping, /, **kwargs)
dict(iterable, /, **kwargs)
dict(**kwargs)
```

Creates a new dictionary. With a mapping, it copies its items. With an iterable, each item must be a pair of a key and a value. Keyword arguments add items whose keys are the keywords' names. A dictionary display, `{"a": 1}`, and a dictionary comprehension also create one.

```python
print(dict(a=1, b=2), dict([("x", 1), ("y", 2)]), dict(zip("ab", [1, 2])))
# {'a': 1, 'b': 2} {'x': 1, 'y': 2} {'a': 1, 'b': 2}
```

A dictionary keeps its items in the order in which their keys were first added. Assigning to an existing key keeps its place.

### Dictionary operations

| Operation | Result |
|---|---|
| `d[key]` | The value for `key`. A missing key raises `KeyError`. |
| `d[key] = value` | Sets the value for `key` |
| `del d[key]` | Removes `key` and its value. A missing key raises `KeyError`. |
| `key in d`, `key not in d` | Whether `d` has the key |
| `len(d)` | The number of items |
| `iter(d)`, `for key in d` | The keys, in order |
| `list(d)` | A list of the keys |
| `reversed(d)` | The keys, in reverse order |
| `d \| other` | A new dictionary with the items of both, in which `other`'s values take precedence |
| `d \|= other` | Updates `d` with the items of `other` |
| `d == other` | The same items, in any order |

```python
stock = {"apples": 3}
stock["pears"] = 5
stock["apples"] += 1
print(stock, "pears" in stock, len(stock))    # {'apples': 4, 'pears': 5} True 2
for name, count in stock.items():
    print(f"{name}: {count}")
```

Adding or removing keys while looping over a dictionary raises `RuntimeError: dictionary changed size during iteration`. To change it, loop over `list(d)` instead.

#### dict.get

```python
dict.get(key, default=None, /)
```

Returns the value for `key`, or `default` if the key is missing. It never raises `KeyError`.

```python
colours = {"red": 1}
print(colours.get("red"), colours.get("blue"), colours.get("blue", 0))   # 1 None 0
```

#### dict.setdefault

```python
dict.setdefault(key, default=None, /)
```

Returns the value for `key`. If the key is missing, it first sets the key to `default`.

```python
groups = {}
for word in ["apple", "avocado", "banana"]:
    groups.setdefault(word[0], []).append(word)
print(groups)       # {'a': ['apple', 'avocado'], 'b': ['banana']}
```

See also: [collections.defaultdict](19-functional-modules.md#collectionsdefaultdict).

#### dict.pop

```python
dict.pop(key)
dict.pop(key, default)
```

Removes `key` and returns its value. If the key is missing, returns `default` if it is given, and raises `KeyError` otherwise.

```python
d = {"a": 1}
print(d.pop("a"), d.pop("a", "gone"))    # 1 gone
```

#### dict.popitem

```python
dict.popitem()
```

Removes and returns the last item added, as a pair.

Errors: `KeyError: 'popitem(): dictionary is empty'`.

#### dict.update

```python
dict.update(other=(), /, **kwargs)
```

Adds the items of a mapping, or of an iterable of pairs, and of the keyword arguments. Existing keys take the new values.

```python
d = {"a": 1}
d.update({"b": 2}, c=3)
print(d)          # {'a': 1, 'b': 2, 'c': 3}
```

#### dict.keys

```python
dict.keys()
```

Returns a view of the keys. A view reflects later changes to the dictionary, and a keys view supports set operations such as `&` and `-`.

```python
a, b = {"x": 1, "y": 2}, {"y": 0}
print(a.keys() & b.keys())    # {'y'}
```

#### dict.values

```python
dict.values()
```

Returns a view of the values.

```python
print(sum({"a": 2, "b": 3}.values()))    # 5
```

#### dict.items

```python
dict.items()
```

Returns a view of the items, each a pair `(key, value)`.

```python
for k, v in {"w": 640, "h": 360}.items():
    print(k, v)
```

#### dict.copy

```python
dict.copy()
```

Returns a shallow copy.

#### dict.clear

```python
dict.clear()
```

Removes every item.

#### dict.fromkeys

```python
dict.fromkeys(iterable, value=None, /)
```

A class method. Returns a new dictionary whose keys are the items of the iterable, each with `value`. Every key shares the same value object, so a mutable value is shared.

```python
print(dict.fromkeys(["a", "b"], 0))    # {'a': 0, 'b': 0}
```

### Dictionary views

The objects that `keys()`, `values()` and `items()` return are views. Each supports `len()`, iteration in the dictionary's order, `in` and `reversed()`. A keys view, and an items view whose values are hashable, also support the set operators `&`, `|`, `-` and `^`, and `isdisjoint()`. A view's `mapping` attribute is a read-only proxy of the dictionary.

## See also

- [The collections module](19-functional-modules.md#collections)
- [Lists, tuples and ranges](06-sequences.md)
- [Objects, values and types](../language/02-data-model.md#sets)

# Collections

The standard library's collections hold groups of values. `List`, `Dict`, `Optional` and `Tuple` are in the prelude and need no import. The others are imported from `std.collections`:

```
from std.collections import Set, Deque, Counter, BinaryHeap, BitSet, LinkedList
```

Every collection is generic, and its element types are given as parameters in square brackets, as in `List[String]` or `Dict[String, Int]`. Collections own their elements. They are `Copyable` when their elements are, but are never copied implicitly. A copy is made with `.copy()`, and a collection is transferred with `^`. See [ownership and lifetimes](../language/08-ownership-and-lifetimes.md).

## List literals

A list literal is written in square brackets, and a dictionary or set literal in braces. The variable's type tells the compiler what to build:

```mojo
from std.collections import Set


def main() raises:
    var xs: List[Int] = [3, 1, 4, 1, 5]
    var empty: List[String] = []
    var squares = [i * i for i in range(5)]
    var sizes: Dict[String, Int] = {"Text": 0xFFF, "Mojo": 0xA6E}
    var seen: Set[Int] = {1, 2, 3}
    print(len(xs), len(empty), squares, sizes["Mojo"], len(seen))
```

Without a declared type, a list literal of fixed values creates an [`Array`](#array), not a `List`. For example, `var xs = [1, 2, 3]` creates an `Array[Int, 3]`, which has no `append`. Declare the type, `var xs: List[Int] = [1, 2, 3]`, to get a list that can grow.

A list comprehension, `[expression for name in iterable]`, builds a list from a loop. The older form `List[T](a, b, c)` is rejected with the error `missing required argument: '__list_literal__'`, so use a literal instead.

## List

### List

```
List[T]()
List[T](capacity=n)
List[T](length=n, fill=value)
List[T](iterable)
[a, b, c]
```

A sequence of values of one type that grows as values are added. Elements are numbered from 0. A negative index is not allowed. `xs[-1]` is the compile-time error `negative indexing is not supported`, and a negative index held in a variable is out of bounds. Write `xs[len(xs) - 1]` for the last element.

| Constructor | Makes |
|---|---|
| `List[T]()` | An empty list |
| `ListT` | An empty list with room for `n` elements |
| `List[T](length=n, fill=v)` | A list of `n` copies of `v` |
| `List(iterable)` | A list of the elements of another iterable |
| `[a, b, c]` | A list literal |

```mojo
def main():
    var xs: List[Int] = [10, 20, 30]
    xs.append(40)
    xs.insert(0, 5)
    print(xs, len(xs), xs[0], xs[len(xs) - 1])     # [5, 10, 20, 30, 40] 5 5 40
    var last = xs.pop()
    print(last, 20 in xs, xs.count(10))
    for x in xs:
        print(x, end=" ")
    print()
```

The methods of `List`:

#### List.append

```
xs.append(var value)
```

Adds a value at the end.

See also: [List.insert](#listinsert).

#### List.insert

```
xs.insert(i: Int, var value)
```

Inserts a value at index `i`, moving later elements up.

See also: [List.append](#listappend), [List.extend](#listextend).

#### List.extend

```
xs.extend(var other: List)
xs.extend(elements: Span)
```

Adds every element of another list, or copies of a span's elements, at the end.

See also: [List.insert](#listinsert), [List.pop](#listpop).

#### List.pop

```
xs.pop() -> T
xs.pop(i: Int) -> T
```

Removes the last element, or element `i`, and returns it. The list must not be empty.

See also: [List.extend](#listextend), [List.clear](#listclear).

#### List.clear

```
xs.clear()
```

Removes every element.

See also: [List.pop](#listpop), [List.reverse](#listreverse).

#### List.reverse

```
xs.reverse()
```

Reverses the order of the elements in place.

See also: [List.clear](#listclear), [List.resize](#listresize).

#### List.resize

```
xs.resize(length: Int, fill: T)
```

Makes the list `length` long, truncating it or adding copies of `fill`.

See also: [List.reverse](#listreverse), [List.shrink](#listshrink).

#### List.shrink

```
xs.shrink(new_length: Int)
```

Truncates the list to `new_length`, which must not be more than its length.

See also: [List.resize](#listresize), [List.reserve](#listreserve).

#### List.reserve

```
xs.reserve(capacity: Int)
```

Reserves room for at least `capacity` elements.

See also: [List.shrink](#listshrink), [List.capacity](#listcapacity).

#### List.capacity

```
xs.capacity() -> Int
```

How many elements the list can hold before it must grow.

See also: [List.reserve](#listreserve), [List.index](#listindex).

#### List.index

```
xs.index(value, start: Int = 0, stop: Optional[Int] = None) raises -> Int
```

The index of the first element equal to `value`. It raises an error if there is none.

See also: [List.capacity](#listcapacity), [List.try_index](#listtry_index).

#### List.try_index

```
xs.try_index(value, start: Int = 0, stop: Optional[Int] = None) -> Optional[Int]
```

The same, but returns `None` instead of raising an error.

See also: [List.index](#listindex), [List.count](#listcount).

#### List.count

```
xs.count(value) -> Int
```

How many elements equal `value`.

See also: [List.try_index](#listtry_index), [List.swap_elements](#listswap_elements).

#### List.swap_elements

```
xs.swap_elements(i: Int, j: Int)
```

Exchanges two elements.

See also: [List.count](#listcount), [List.unsafe_ptr](#listunsafe_ptr).

#### List.unsafe_ptr

```
xs.unsafe_ptr() -> Pointer[T]
```

A pointer to the first element. The elements are stored one after another, so a `List[UInt8]` can be passed to RISC OS as a block, for as long as the list is not changed.

See also: [List.swap_elements](#listswap_elements), [List.unsafe_get](#listunsafe_get).

#### List.unsafe_get

```
xs.unsafe_get(i: Int) -> ref T
```

Element `i`, with no check that `i` is in range.

See also: [List.unsafe_ptr](#listunsafe_ptr), [List.byte_length](#listbyte_length).

#### List.byte_length

```
xs.byte_length() -> Int
```

The size of the elements in bytes: `len(xs)` times the size of one.

Operators on lists: `xs + ys` joins two lists, `xs += ys` adds to one, `xs * n` repeats one, `xs == ys` compares element by element, `v in xs` searches, and `xs[a:b]` returns a [Span](05-memory-and-pointers.md#span) of part of it.

Changing an element through a copy does not affect the list. `xs[i]` is a reference, but a loop variable cannot be changed, and a struct taken out of a list and changed is a separate value. Build an element completely, then append it.

See also: [List.unsafe_get](#listunsafe_get).

## Dict

### Dict

```
Dict[K, V]()
Dict[K, V](capacity=n)
{key: value, ...}
```

A table from keys to values. Keys must conform to `KeyElement`, which means that they can be hashed, compared and copied, as `Int`, `String` and the other basic types can. A `Dict` keeps the order in which keys were first added.

```mojo
def main() raises:
    var types: Dict[String, Int] = {"Text": 0xFFF, "Obey": 0xFEB}
    types["Mojo"] = 0xA6E
    print(types["Mojo"], len(types), "Obey" in types)
    for e in types.items():
        print(e.key, hex(e.value))
    var t = types.get("Data")
    if not t:
        print("no type for Data")
    print(types.get("Data", 0xFFD))
```

#### `Dict.__getitem__`

```
d[key] raises -> V
d[key] = value
```

Reads the value for a key, raising an error if the key is missing. Assigning to `d[key]` adds the key or replaces its value.

See also: [Dict.get](#dictget).

#### Dict.get

```
d.get(key) -> Optional[V]
d.get(key, default) -> V
```

The value for a key, or `None` or the default when the key is missing. It does not raise.

See also: [`Dict.__getitem__`](#dict__getitem__), [Dict.find](#dictfind).

#### Dict.find

```
d.find(key) -> Optional[V]
```

The same as `get` with one argument.

See also: [Dict.get](#dictget), [Dict.setdefault](#dictsetdefault).

#### Dict.setdefault

```
d.setdefault(key, default) -> ref V
```

The value for a key, adding the key with `default` first if it is missing.

See also: [Dict.find](#dictfind), [Dict.insert](#dictinsert).

#### Dict.insert

```
d.insert(var key, var value) -> Optional[DictEntry]
```

Adds or replaces an entry, and returns the entry it replaced, if any.

See also: [Dict.setdefault](#dictsetdefault), [Dict.pop](#dictpop).

#### Dict.pop

```
d.pop(key) raises -> V
d.pop(key, default) -> V
```

Removes a key and returns its value. Without a default it raises `DictKeyError` for a missing key.

See also: [Dict.insert](#dictinsert), [Dict.popitem](#dictpopitem).

#### Dict.popitem

```
d.popitem() raises -> DictEntry
```

Removes and returns the last entry. It raises `EmptyDictError` when the dictionary is empty.

See also: [Dict.pop](#dictpop), [Dict.keys](#dictkeys).

#### Dict.keys

```
d.keys()
```

The keys, for a `for` loop. Looping over the dictionary itself gives the same result.

See also: [Dict.popitem](#dictpopitem), [Dict.values](#dictvalues).

#### Dict.values

```
d.values()
```

The values.

See also: [Dict.keys](#dictkeys), [Dict.items](#dictitems).

#### Dict.items

```
d.items()
```

The entries. Each has `.key` and `.value`.

See also: [Dict.values](#dictvalues), [Dict.update](#dictupdate).

#### Dict.update

```
d.update(other: Dict)
```

Adds every entry of another dictionary, replacing values for keys already present.

See also: [Dict.items](#dictitems), [Dict.clear](#dictclear).

#### Dict.clear

```
d.clear()
```

Removes every entry.

See also: [Dict.update](#dictupdate), [Dict.fromkeys](#dictfromkeys).

#### Dict.fromkeys

```
Dict.fromkeys(keys, value) -> Dict
```

A new dictionary with each key given the same value.

`len(d)` is the number of entries, and `key in d` tests for a key.

See also: [Dict.clear](#dictclear), [StringDict](#stringdict).

### StringDict

```
StringDict[V]()
```

A dictionary whose keys are strings, optimised for that case. It has the same methods as `Dict[String, V]`.

See also: [Dict.fromkeys](#dictfromkeys).

## Set

### Set

```
Set[T]()
Set[T](elements: List[T])
{a, b, c}
```

A collection of distinct values, with no order and no duplicates. Elements must conform to `KeyElement`. `Set` is imported from `std.collections`.

| Method or operator | Effect |
|---|---|
| `s.add(v)` | Adds `v`, if it is not already present |
| `s.remove(v)` | Removes `v`; raises an error if it is not present |
| `s.discard(v)` | Removes `v` if it is present |
| `s.pop()` | Removes and returns any one element; raises if the set is empty |
| `s.clear()` | Removes every element |
| `v in s` | Whether `v` is an element |
| `s.union(t)`, `s \| t` | Elements of either |
| `s.intersection(t)`, `s & t` | Elements of both |
| `s.difference(t)`, `s - t` | Elements of `s` not in `t` |
| `s.symmetric_difference(t)`, `s ^ t` | Elements of one but not both |
| `s.update(t)`, `s \|= t` and the other in-place forms | The same, changing `s` |
| `s.issubset(t)`, `s.issuperset(t)`, `s.isdisjoint(t)` | Tests between sets |

```mojo
from std.collections import Set


def main() raises:
    var a: Set[Int] = {1, 2, 3}
    var b: Set[Int] = {3, 4}
    a.add(5)
    print(len(a | b), len(a & b), 2 in a, a.isdisjoint(b))
```

## Optional

### Optional

```
Optional[T]()
Optional[T](value)
None
```

Either a value of type `T` or nothing. A function that may have no result returns an `Optional`. `None` converts to an empty `Optional`, and a value of type `T` converts to a full one, so `return None` and `return x` both work in a function that returns `Optional[T]`.

| Method or test | Result |
|---|---|
| `if opt:`, `Bool(opt)` | Whether there is a value |
| `opt is None`, `opt is not None` | The same, the other way round |
| `opt.value()` | A reference to the value. On an empty `Optional` the program aborts |
| `opt.take()` | Moves the value out, leaving the `Optional` empty |
| `opt.or_else(default)` | The value, or `default` if there is none |
| `opt.copied()` | For an `Optional` of a pointer, an `Optional` of a copy of what it points at |

```mojo
def parse_size(s: String) -> Optional[Int]:
    try:
        return Int(s)
    except:
        return None


def main():
    var a = parse_size("640")
    var b = parse_size("wide")
    print(a.value(), b is None, b.or_else(0))
```

## Tuple

### Tuple

```
(a, b, c)
Tuple[T1, T2, T3](a, b, c)
```

A fixed group of values, each with its own type. A tuple is written in parentheses. Its elements are read with a literal index, such as `t[0]` or `t[1]`. It can be unpacked into several names, as in `var x, y = point`.

A tuple cannot be looped over with `for`. When an element is not implicitly copyable, such as a `List`, indexing it produces the error `cannot be implicitly copied`, so return such values another way.

| Method | Gives |
|---|---|
| `len(t)` | The number of elements |
| `t.reverse()` | A tuple of the elements in reverse order |
| `t.concat(u)` | A tuple of `t`'s elements followed by `u`'s |

The riscos package returns a few results as tuples, such as [`system.utc_time`](../riscos/04-system.md#utc_time) and [`Window.icon_screen_box`](../riscos/07-desktop-applications.md#windowicon_screen_box).

## Deque

### Deque

```
Deque[T]()
```

A double-ended queue, in which values can be added and removed quickly at either end.

| Method | Effect |
|---|---|
| `d.append(v)`, `d.appendleft(v)` | Adds at the right or left end |
| `d.pop()`, `d.popleft()` | Removes and returns from the right or left; raises if empty |
| `d.peek()`, `d.peekleft()` | Returns the right or left element without removing it; raises if empty |
| `d.extend(list)`, `d.extendleft(list)` | Adds every element of a list |
| `d.insert(i, v)` | Inserts `v` at index `i` |
| `d.remove(v)` | Removes the first element equal to `v`; raises if there is none |
| `d.index(v)` | The index of the first element equal to `v`; raises if there is none |
| `d.count(v)` | How many elements equal `v` |
| `d.rotate(n=1)` | Moves every element `n` places to the right, wrapping round at the ends |
| `d.reverse()` | Reverses the order |
| `d.clear()` | Removes every element |

```mojo
from std.collections import Deque


def main() raises:
    var q = Deque[Int]()
    q.append(1)
    q.append(2)
    q.appendleft(0)
    print(q.popleft(), q.pop(), len(q))      # 0 2 1
```

## Counter

### Counter

```
Counter[T]()
Counter[T](list)
```

A dictionary that maps each value to the number of times it has been seen. A list's elements can be counted in one call.

| Method | Gives or does |
|---|---|
| `c[v]` | The count of `v`, 0 if it has not been seen |
| `c[v] = n` | Sets the count |
| `c.most_common(n)` | A list of the `n` most common values with their counts, most common first |
| `c.total()` | The sum of all counts |
| `c.elements()` | A list of the values, each repeated by its count |
| `c.update(other)`, `c.subtract(other)` | Adds or subtracts another counter's counts |
| `c.get(v)`, `c.get(v, default)`, `c.pop(v)`, `c.keys()`, `c.values()`, `c.items()`, `c.clear()` | As for `Dict` |

```mojo
from std.collections import Counter


def main():
    var words: List[String] = ["a", "b", "a", "c", "a"]
    var c = Counter[String](words)
    print(c["a"], c["z"], c.total())        # 3 0 5
    print(len(c.most_common(2)))             # 2
```

## BinaryHeap

### BinaryHeap

```
BinaryHeap[T]()
```

A priority queue, in which `pop` always returns the largest element. Elements must conform to `Comparable`.

| Method | Effect |
|---|---|
| `h.push(v)` | Adds a value |
| `h.pop()` | Removes and returns the largest |
| `h.peek()` | The largest, without removing it |
| `h.clear()` | Removes every element |

## BitSet

### BitSet

```
BitSet[size]()
```

A fixed number of bits, `size`, each set or clear. It is smaller and quicker than a `List[Bool]`.

| Method | Effect |
|---|---|
| `b.set(i)`, `b.clear(i)`, `b.toggle(i)` | Sets, clears or flips bit `i` |
| `b.test(i)` | Whether bit `i` is set |
| `b.set_all()`, `b.clear_all()`, `b.toggle_all()` | The same for every bit |
| `b.union(o)`, `b.intersection(o)`, `b.difference(o)` | Combines two bit sets |
| `len(b)` | The number of bits set |

## LinkedList

### LinkedList

```
LinkedList[T]()
```

A list whose elements are linked one to the next, so that adding at either end never moves the others.

| Method | Effect |
|---|---|
| `l.append(v)`, `l.prepend(v)` | Adds at the end or the start |
| `l.pop()`, `l.pop(i)` | Removes and returns the last element, or element `i`; raises if there is none |
| `l.maybe_pop()`, `l.maybe_pop(i)` | The same, but returns `None` instead of raising |
| `l.insert(i, v)` | Inserts `v` at index `i` |
| `l.extend(other^)` | Adds every element of another list, consuming it |
| `l.get_nth(i)` | A reference to element `i` |
| `l.count(v)`, `l.index(v)` | As for `List` |
| `l.reverse()`, `l.clear()` | As for `List` |

## Array

### Array

```
Array[T, length](fill=value)
Array[T, length]()
```

A fixed number of values of one type, stored inline rather than on the heap. `length` is a compile-time parameter. `Array[T, n]()` sets each element to its type's default, and `fill=` gives them all the same value. Elements are read and written with `a[i]`. It is also the type the SIMD types use for their bytes, in `as_bytes`.

The older name `InlineArray` is not part of this standard library, and using it produces the error `use of unknown declaration 'InlineArray'`.

## See also

- [Memory and pointers](05-memory-and-pointers.md), for `Span`
- [Statements: for](../language/05-statements.md#for)
- [Standard traits](07-traits.md)

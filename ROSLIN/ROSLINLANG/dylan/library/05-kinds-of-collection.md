# Kinds of collection

| Kind | Good for | Not for |
|---|---|---|
| list | adding at the front, taking apart, small fixed data | finding the hundredth element |
| vector | finding an element by its index, storing many elements | changing its size |
| stretchy vector | collecting an unknown number of elements | adding at the front |
| deque | adding and removing at both ends | |
| string | text | anything but characters |
| range | numbers at equal steps, without storing them | |
| table | finding by a key | keeping an order |
| array | rows and columns | |

## Lists

A list is a chain of pairs. Each pair has a head, which is an element, and a tail, which is the rest of the list. The empty list is `#()`.

| Function | |
|---|---|
| `list(A, B, ...)` | creates a list |
| `pair(X, L)` | a list with X before L, which is not changed |
| `head(L)`, `tail(L)` | the first element, and the rest. Both are `#()` for the empty list |
| `make(<list>, size: N, fill: X)` | N times X |

```dylan
pair(1, #(2, 3))                    // => #(1, 2, 3)
tail(#(1, 2, 3))                    // => #(2, 3)
pair(1, 2)                          // => #(1 . 2)
```

`head(L) := X` and `tail(L) := X` change a pair. `size` and `c[n]` follow the list from its start, so they take longer on a longer list.

## Vectors

A vector has a fixed number of elements, and reaches every element equally quickly.

| Function | |
|---|---|
| `vector(A, B, ...)` | creates a vector |
| `make(<vector>, size: N, fill: X)` | N times X, or `#f` |

```dylan
let v = make(<vector>, size: 3, fill: 0);
v[1] := 5;
v                                   // => #[0, 5, 0]
```

`<simple-object-vector>` and `<simple-vector>` are other names for the same class.

## Stretchy vectors

A stretchy vector can grow. `add!(V, X)` adds an element at the end, and is quick. Its size can also be set.

```dylan
let v = make(<stretchy-vector>);
add!(v, "a");
add!(v, "b");
add!(v, "c");
v                                   // => {stretchy vector "a", "b", "c"}
v.size := 2;
v                                   // => {stretchy vector "a", "b"}
as(<list>, v)                       // => #("a", "b")
```

Setting an element past the end is an error, so use `add!` instead.

## Deques

Elements can be added to and removed from both ends of a deque.

| Function | |
|---|---|
| `push(D, X)`, `pop(D)` | at the front |
| `push-last(D, X)`, `pop-last(D)` | at the back |

```dylan
let d = make(<deque>);
push-last(d, 1);
push-last(d, 2);
push(d, 0);
d                                   // => {deque of 0, 1, 2}
pop(d)                              // => 0
pop-last(d)                         // => 2
```

## Ranges

`range(from: A, to: B, by: STEP)` is the numbers from A to B. It does not store them, so a large range uses no more memory than a small one. Instead of `to:` there may be `below:` or `above:`, whose values are not reached, or `size:`. Without any of them the range has no end. If omitted, `from:` is 0 and `by:` is 1.

```dylan
as(<list>, range(from: 1, to: 10, by: 3))       // => #(1, 4, 7, 10)
range(from: 10, above: 0, by: -5)[1]            // => 5
reduce(\+, 0, range(from: 1, to: 1000000))      // => 500000500000
range(from: 1).size                             // => #f
```

A range cannot be changed.

## Tables

A table finds an element by its key.

| Class | Its keys |
|---|---|
| `<table>` | anything. Numbers, characters, symbols and strings match if they are equal, and other objects if they are the same object |
| `<string-table>` | strings |

```dylan
let ages = make(<table>);
ages[#"ada"] := 36;
ages[#"alan"] := 41;
ages[#"ada"]                                    // => 36
ages.size                                       // => 2
ages[#"grace"]                                  // error: element: key not found in table
element(ages, #"grace", default: 0)             // => 0
remove-key!(ages, #"alan");
ages.size                                       // => 1
key-sequence(ages)                              // => #[#"ada"]
```

The elements are in no order that a program can rely on. Sort the keys to process them in a known order.

```dylan
let t = make(<string-table>);
for (word in #("the", "cat", "and", "the", "dog"))
  t[word] := element(t, word, default: 0) + 1;
end;
for (word in sort(key-sequence(t))) format-out("%s %d, ", word, t[word]) end;        // prints and 1, cat 1, dog 1, the 2,
```

### A table of your own

A subclass of `<table>` is also a table, and can have its own slots and methods. It matches its keys as `<table>` does.

```dylan
define class <stock> (<table>)
  slot shop, init-keyword: shop:;
end class;

define method total (s :: <stock>) reduce(\+, 0, s) end method;

let s = make(<stock>, shop: "Corner");
s[#"tea"] := 5;
s[#"jam"] := 7;
total(s)                                        // => 12
s.shop                                          // => "Corner"
```

## Arrays

An array has rows and columns, and may have more than these two dimensions.

```dylan
let a = make(<array>, dimensions: #(2, 3), fill: 0);
aref(a, 1, 2) := 7;
aref(a, 1, 2)                                   // => 7
dimensions(a)                                   // => #[2, 3]
a.size                                          // => 6
```

Use `aref` with an array. `a[1, 2]`, which other Dylans provide, does not work here, because it uses only the first number.

## Bits

`make(<bit-vector>, size: N)` is a vector whose elements are 0 or 1, and occupies little memory. `bit-vector-and`, `bit-vector-or`, `bit-vector-xor` and `bit-vector-not` work on two of them, or on one. `make(<bit-set>, members: #(1, 5))` is a set of whole numbers from 0, with `set-add`, `set-remove`, `set-union`, `set-intersection`, `set-difference` and `member?`.

```dylan
let odd = make(<bit-set>, members: #(1, 3, 5));
let few = make(<bit-set>, members: #(1, 2));
member?(3, odd)                                 // => #t
set-intersection(odd, few).size                 // => 1
```

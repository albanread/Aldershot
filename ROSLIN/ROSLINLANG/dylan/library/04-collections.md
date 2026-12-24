# Collections

A collection contains objects, called its elements. A sequence is a collection whose elements are in order and are numbered from 0. Lists, vectors, strings and ranges are sequences. Tables are collections but not sequences, because each element has a key, which may be any object.

The functions here work on all of them, unless stated otherwise. [Kinds of collection](05-kinds-of-collection.md) describes what each kind can do, and how to choose between them.

A function whose name ends with `!` may change the collection it is given, and returns the result. Use the result, and do not rely on the old collection.

## Elements

### size, empty?

```dylan
#(1, 2, 3).size                 // => 3
empty?("")                      // => #t
```

### element

`c[k]`, or `element(c, k)`, is the element with the key. It is an error if there is no such element, but `element(c, k, default: d)` returns d instead.

```dylan
#[10, 20, 30][1]                // => 20
#[10, 20, 30][7]                // error: element index out of range
element(#(1, 2), 5, default: 0) // => 0
```

`c[k] := x` changes an element, or adds one to a table.

### first, second, third, last

```dylan
first(#(4, 5, 6))               // => 4
last("hello")                   // => 'o'
```

## Doing something with each

### do

`do(F, C)` calls the function with each element. [`for`](../language/03-control.md#for) does the same with a body.

### map

`map(F, C)` returns the values of the function for the elements, in a collection of the same kind if it can hold them. If several collections are given, the function is called with an element of each, and the mapping stops at the end of the shortest.

`map-as(CLASS, F, C)` returns them in a collection of the class.

```dylan
map(method (x) x * x end, #(1, 2, 3))       // => #(1, 4, 9)
map(\+, #(1, 2, 3), #(10, 20, 30))          // => #(11, 22, 33)
map(as-uppercase, "abc")                    // => "ABC"
map-as(<vector>, even?, #(1, 2))            // => #[#f, #t]
```

### reduce

`reduce(F, FIRST, C)` calls the function with FIRST and the first element, then with the result and the second, and so on. `reduce1(F, C)` begins with the first two elements.

```dylan
reduce(\+, 0, #(1, 2, 3, 4))                // => 10
reduce1(max, #(4, 9, 2))                    // => 9
reduce(method (s, x) concatenate(s, x) end, "", #("a", "b"))        // => "ab"
```

## Looking for something

| Function | Returns |
|---|---|
| `member?(x, c, test: \=)` | whether x is present |
| `any?(f, c)` | the first value of the function that is true, or `#f` |
| `every?(f, c)` | whether the function is true for all |
| `find-key(c, f)` | the key of the first element for which the function is true, or `#f` |
| `position(s, x)` | where x is in a sequence, or `#f` |
| `count(f, c)` | the number of elements for which the function is true |
| `subsequence-position(s, part)` | where the part begins, or `#f` |

```dylan
member?(3, #(1, 2, 3))                      // => #t
any?(even?, #(1, 3))                        // => #f
every?(even?, #(2, 4))                      // => #t
find-key(#("fig", "apple"), method (s) s.size > 3 end)        // => 1
count(even?, #(1, 2, 4))                    // => 2
```

`any?` and `every?` accept several collections, as `map` does.

## Choosing some

| Function | Returns a new sequence |
|---|---|
| `choose(f, s)` | of the elements for which the function is true |
| `remove(s, x)` | without x |
| `remove-duplicates(s)` | with each element only once |
| `copy-sequence(s, start: a, end: b)` | from a up to but not including b. Either may be omitted |
| `intersection(a, b)`, `union(a, b)`, `difference(a, b)` | of the elements in both, in either, only in a |

```dylan
choose(even?, #[1, 2, 3, 4])                // => #[2, 4]
remove(#(1, 2, 1, 3), 1)                    // => #(2, 3)
remove-duplicates(#(1, 2, 1, 3))            // => #(1, 2, 3)
copy-sequence(#[5, 6, 7, 8], start: 1, end: 3)                // => #[6, 7]
```

## Adding and joining

### add, add!

`add(s, x)` returns a new sequence that includes x, at the front of a list or at the end of a vector. `add!` changes the sequence itself where it can. It is mostly used on [stretchy vectors](05-kinds-of-collection.md#stretchy-vectors), which it changes. `add-new` does nothing if x is already present.

### concatenate

`concatenate(A, B, ...)` joins sequences. `concatenate-as(CLASS, ...)` specifies the class of the result.

```dylan
add(#(1, 2), 3)                             // => #(3, 1, 2)
add(#[1, 2], 3)                             // => #[1, 2, 3]
concatenate(#(1, 2), #(3), #(4, 5))         // => #(1, 2, 3, 4, 5)
```

## Putting in order

### sort

`sort(S, test: \<)` returns the elements in order. The test is a function of two elements that returns whether the first must come before the second. Equal elements keep their original order. Without a test the result is a vector, whatever the kind of sequence. `sort!` may change the sequence.

### reverse

`reverse(S)` returns them in the opposite order.

```dylan
sort(#[3, 1, 2])                                                        // => #[1, 2, 3]
sort(#[3, 1, 2], test: \>)                                              // => #[3, 2, 1]
sort(#("kiwi", "fig"), test: method (a, b) a.size < b.size end)         // => #("fig", "kiwi")
reverse(#(1, 2, 3))                                                     // => #(3, 2, 1)
```

## Changing many at once

| Function | Does |
|---|---|
| `fill!(s, x, start: a, end: b)` | sets each element to x |
| `replace-elements!(s, test, f)` | replaces each x for which `test(x)` is true with `f(x)` |
| `replace-subsequence!(s, new, start: a, end: b)` | replaces a part with the new sequence |
| `map-into(target, f, s)` | stores the values of the function in the target |

```dylan
fill!(vector(1, 2, 3), 0)                                               // => #[0, 0, 0]
replace-elements!(vector(1, 2, 3), odd?, method (x) x * 10 end)         // => #[10, 2, 30]
```

## Collections that are equal

Two sequences are `=` if their elements are equal and in the same order, even if one is a list and the other a vector.

```dylan
#(1, 2) = #[1, 2]                           // => #t
#(1, 2) = #(2, 1)                           // => #f
```

## Functions of ROSLIN's own

Other Dylans do not have these.

| Function | Returns |
|---|---|
| `take(s, n)`, `drop(s, n)` | the first n elements, and those after them |
| `sum(s)`, `product(s)` | the elements added together, and multiplied together |
| `maximum(s)`, `minimum(s)` | the greatest and the least |
| `partition(f, s)` | two values: the elements for which the function is true, and the others |
| `zip(a, b)` | a vector of two for each pair of elements |
| `interpose(x, s)` | the elements with x between them |
| `find-element(s, f)` | the first element for which the function is true, or `#f` |

```dylan
take(#[1, 2, 3], 2)                         // => #[1, 2]
sum(#(1, 2, 3))                             // => 6
zip(#(1, 2), #("a", "b"))                   // => #[#[1, "a"], #[2, "b"]]
```

## Collections of your own

A subclass of `<sequence>` or `<collection>` works with `for`, and with the functions of this chapter that iterate over the elements, if it has a method on `forward-iteration-protocol`. The method returns eight values:

1. the first state
2. the limit, for the function that tests for the end
3. a function of the collection and a state that returns the next state
4. a function of the collection, a state and the limit that returns whether the end has been reached
5. a function that returns the key of a state
6. a function that returns the element of a state
7. a function that changes the element
8. a function that copies a state

```dylan
define class <countdown> (<sequence>)
  constant slot start-at :: <integer>, init-keyword: from:;
end class;

define method forward-iteration-protocol (c :: <countdown>)
  values(c.start-at,
         0,
         method (c, state) state - 1 end,
         method (c, state, limit) state = limit end,
         method (c, state) c.start-at - state end,
         method (c, state) state end,
         method (new, c, state) error("a countdown cannot be changed") end,
         method (c, state) state end)
end method;

let c = make(<countdown>, from: 3);
for (n in c) format-out("%d ", n) end;      // prints 3 2 1
```

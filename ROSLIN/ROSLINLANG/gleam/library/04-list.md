# List

The module `gleam/list` contains the functions for lists. A Gleam list is a linked list, so removing or adding an element at the front takes constant time, and any operation that reaches the end walks the whole list. Positions are counted from 0.

## Making lists

| Function | Returns |
|---|---|
| `new() -> List(a)` | `[]` |
| `wrap(item: a) -> List(a)` | `[item]` |
| `repeat(item a: a, times times: Int) -> List(a)` | N copies |
| `prepend(to list: List(a), this item: a) -> List(a)` | `[item, ..list]` |
| `append(first: List(a), second: List(a)) -> List(a)` | The two joined; copies `first` |
| `flatten(lists: List(List(a))) -> List(a)` | The lists joined |

## Size and tests

| Function | Returns |
|---|---|
| `length(of list: List(a)) -> Int` | Its length, found by walking it |
| `is_empty(list: List(a)) -> Bool` | Whether it is `[]` |
| `contains(list: List(a), any elem: a) -> Bool` | Whether `elem` is in it |
| `count(list: List(a), where predicate: fn(a) -> Bool) -> Int` | How many pass |
| `all(in list, satisfying predicate) -> Bool`, `any(in list, satisfying predicate) -> Bool` | Whether all, or any, pass |

## Taking parts

| Function | Returns |
|---|---|
| `first(list: List(a)) -> Result(a, Nil)` | Its first element |
| `rest(list: List(a)) -> Result(List(a), Nil)` | All but the first |
| `last(list: List(a)) -> Result(a, Nil)` | Its last element |
| `take(from list: List(a), up_to n: Int) -> List(a)` | The first N |
| `drop(from list: List(a), up_to n: Int) -> List(a)` | All but the first N |
| `take_while(in list, satisfying predicate)`, `drop_while(in list, satisfying predicate)` | The prefix that passes, and the rest |
| `split(list list: List(a), at index: Int) -> #(List(a), List(a))` | The first N and the rest |
| `split_while(list list, satisfying predicate) -> #(List(a), List(a))` | The prefix that passes and the rest |
| `partition(list: List(a), with categorise: fn(a) -> Bool) -> #(List(a), List(a))` | Those that pass and those that do not |

## Transforming

| Function | Returns |
|---|---|
| `map(list: List(a), with fun: fn(a) -> b) -> List(b)` | Each element transformed |
| `index_map(list: List(a), with fun: fn(a, Int) -> b) -> List(b)` | The same, with each position |
| `map2(list1: List(a), list2: List(b), with fun: fn(a, b) -> c) -> List(c)` | Pairs transformed |
| `filter(list: List(a), keeping predicate: fn(a) -> Bool) -> List(a)` | Those that pass |
| `filter_map(list: List(a), with fun: fn(a) -> Result(b, e)) -> List(b)` | The `Ok` values of the function |
| `flat_map(over list: List(a), with fun: fn(a) -> List(b)) -> List(b)` | Each element's list, joined |
| `try_map(over list: List(a), with fun: fn(a) -> Result(b, e)) -> Result(List(b), e)` | All the `Ok` values, or the first `Error` |
| `map_fold(over list, from initial, with fun: fn(acc, a) -> #(acc, b)) -> #(acc, List(b))` | A map that carries a state |
| `reverse(list: List(a)) -> List(a)` | Its elements in reverse |
| `intersperse(list: List(a), with elem: a) -> List(a)` | With `elem` between each |
| `unique(list: List(a)) -> List(a)` | Without repeats, keeping the first |
| `shuffle(list: List(a)) -> List(a)` | In a random order |

```gleam
list.map([1, 2, 3], fn(x) { x * 2 })                       // [2, 4, 6]
list.filter_map(["1", "x", "3"], int.parse)                // [1, 3]
list.try_map(["1", "x"], int.parse)                        // Error(Nil)
```

## Folding

| Function | Returns |
|---|---|
| `fold(over list: List(a), from initial: acc, with fun: fn(acc, a) -> acc) -> acc` | The accumulator after each element, from the front |
| `fold_right(over list, from initial, with fun) -> acc` | The same, from the back |
| `index_fold(over list, from initial, with fun: fn(acc, a, Int) -> acc) -> acc` | With each position |
| `try_fold(over list, from initial, with fun: fn(acc, a) -> Result(acc, e)) -> Result(acc, e)` | Stops at the first `Error` |
| `fold_until(over list, from initial, with fun: fn(acc, a) -> ContinueOrStop(acc)) -> acc` | Stops when the function returns `Stop(acc)`; `Continue(acc)` continues |
| `reduce(over list: List(a), with fun: fn(a, a) -> a) -> Result(a, Nil)` | A fold from the first element |
| `scan(over list, from initial, with fun) -> List(acc)` | Every accumulator along the way |

```gleam
list.fold([1, 2, 3], 0, fn(total, x) { total + x })        // 6
list.fold_until([1, 2, 3, 4], 0, fn(acc, x) {
  case acc + x > 3 {
    True -> list.Stop(acc)
    False -> list.Continue(acc + x)
  }
})                                                          // 3
```

## Searching

| Function | Returns |
|---|---|
| `find(in list: List(a), one_that is_desired: fn(a) -> Bool) -> Result(a, Nil)` | The first that passes |
| `find_map(in list: List(a), with fun: fn(a) -> Result(b, c)) -> Result(b, Nil)` | The first `Ok` value |
| `max(over list: List(a), with compare: fn(a, a) -> Order) -> Result(a, Nil)` | The largest |

## Sorting and grouping

| Function | Returns |
|---|---|
| `sort(list: List(a), by compare: fn(a, a) -> Order) -> List(a)` | Sorted, stable |
| `group(list: List(v), by key: fn(v) -> k) -> Dict(k, List(v))` | A dict from each key to its elements |
| `chunk(in list: List(a), by f: fn(a) -> k) -> List(List(a))` | Runs of elements with the same key |
| `sized_chunk(in list: List(a), into count: Int) -> List(List(a))` | Pieces of N |
| `window(list: List(a), by n: Int) -> List(List(a))` | Every run of N in a row |
| `window_by_2(list: List(a)) -> List(#(a, a))` | Every pair in a row |

```gleam
list.sort(["pear", "apple"], string.compare)      // ["apple", "pear"]
list.sort([3, 1, 2], order.reverse(int.compare))  // [3, 2, 1]
```

## Pairs and keys

| Function | Returns |
|---|---|
| `zip(list: List(a), with other: List(b)) -> List(#(a, b))` | Pairs, as long as the shorter |
| `strict_zip(list, with other) -> Result(List(#(a, b)), Nil)` | Pairs; an error if the lengths differ |
| `unzip(input: List(#(a, b))) -> #(List(a), List(b))` | The two lists |
| `key_find(in keyword_list: List(#(k, v)), find desired_key: k) -> Result(v, Nil)` | The value of the first pair with the key |
| `key_filter(in keyword_list, find desired_key) -> List(v)` | Every value with the key |
| `key_pop(list, key) -> Result(#(v, List(#(k, v))), Nil)` | The value, and the list without it |
| `key_set(list, key, value) -> List(#(k, v))` | The list with the key's value set |

## Combinations

| Function | Returns |
|---|---|
| `combinations(items: List(a), by n: Int) -> List(List(a))` | Every choice of N |
| `combination_pairs(items: List(a)) -> List(#(a, a))` | Every pair |
| `permutations(list: List(a)) -> List(List(a))` | Every order |
| `transpose(list_of_lists: List(List(a))) -> List(List(a))` | Rows as columns |
| `interleave(list: List(List(a))) -> List(a)` | One from each in turn |
| `sample(from list: List(a), up_to n: Int) -> List(a)` | N chosen at random |

## Effects

| Function | Returns |
|---|---|
| `each(list: List(a), f: fn(a) -> b) -> Nil` | Calls the function on each |
| `try_each(over list: List(a), with fun: fn(a) -> Result(b, e)) -> Result(Nil, e)` | Calls it on each until an `Error` |

`list.each` works well with `use`:

```gleam
use name <- list.each(["Ada", "Alan"])
io.println("Hello, " <> name)
```

## A range of numbers

`gleam_stdlib` 1.1.0 has no function that creates a list from a range of numbers. `int.range` folds over a range instead, as [Int and Float](02-int-and-float.md#other) describes.

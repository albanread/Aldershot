# Lists

The `lists` module contains the functions for working with lists. Lists are counted from 1. A function that takes a fun is shown with the fun's arguments, as in `map(Fun(Elem) -> New, List)`.

## Making lists

| Function | Returns |
|---|---|
| `seq(From, To)`, `seq(From, To, Step)` | The integers from `From` to `To` |
| `duplicate(N, Elem)` | `N` copies of `Elem` |
| `enumerate(List)`, `enumerate(Index, List)`, `enumerate(Index, Step, List)` | `[{1, A}, {2, B}, ...]` |
| `zip(L1, L2)`, `zip3(L1, L2, L3)` | A list of pairs or triples; `zip/3` takes `fail`, `trim` or `{pad, Defaults}` for lists of different lengths |
| `unzip(Pairs)`, `unzip3(Triples)` | The lists back |
| `zipwith(Fun(A, B) -> C, L1, L2)`, `zipwith3/4` | The fun applied to each pair |

```erlang
lists:seq(1, 10, 3)              % [1,4,7,10]
lists:enumerate([a, b])          % [{1,a},{2,b}]
lists:zip([1, 2], [a, b])        % [{1,a},{2,b}]
```

## Taking lists apart

| Function | Returns |
|---|---|
| `nth(N, List)` | The Nth element |
| `nthtail(N, List)` | The list after the first N elements |
| `last(List)` | The last element |
| `droplast(List)` | The list without its last element |
| `sublist(List, Len)`, `sublist(List, Start, Len)` | Part of a list |
| `split(N, List)` | `{First N, The rest}` |
| `splitwith(Pred, List)` | `{The longest prefix that passes, The rest}` |
| `takewhile(Pred, List)`, `dropwhile(Pred, List)` | The prefix that passes, and what follows it |
| `partition(Pred, List)` | `{Those that pass, Those that do not}` |

## Transforming

| Function | Returns |
|---|---|
| `map(Fun(A) -> B, List)` | Each element transformed |
| `filter(Pred(A) -> boolean(), List)` | The elements that pass |
| `filtermap(Fun(A) -> boolean() or {true, B}, List)` | Transformed and filtered in one pass |
| `flatmap(Fun(A) -> [B], List)` | Each element's list, joined |
| `foldl(Fun(Elem, Acc) -> Acc, Acc0, List)` | The accumulator after each element, from the left |
| `foldr(Fun(Elem, Acc) -> Acc, Acc0, List)` | The same, from the right |
| `mapfoldl(Fun(A, Acc) -> {B, Acc}, Acc0, List)`, `mapfoldr/3` | `{Mapped list, Final accumulator}` |
| `foreach(Fun(A) -> _, List)` | `ok`, calling the fun for its side effects |
| `reverse(List)`, `reverse(List, Tail)` | The list reversed, then `Tail` |
| `flatten(DeepList)` | A deep list flattened |
| `append(ListOfLists)`, `append(L1, L2)`, `concat(Things)` | Lists joined |
| `join(Sep, List)` | The elements with `Sep` between |

```erlang
lists:map(fun(X) -> X * 2 end, [1, 2, 3])         % [2,4,6]
lists:foldl(fun(X, Sum) -> X + Sum end, 0, [1, 2, 3])   % 6
lists:filtermap(fun(X) when X > 1 -> {true, X * 10}; (_) -> false end, [1, 2, 3])
                                                  % [20,30]
lists:join(", ", ["a", "b", "c"])                 % ["a",", ","b",", ","c"]
```

## Searching and testing

| Function | Returns |
|---|---|
| `member(Elem, List)` | Whether the element is present, compared by `=:=` |
| `all(Pred, List)`, `any(Pred, List)` | Whether every, or any, element passes |
| `search(Pred, List)` | `{value, Elem}` for the first that passes, or `false` |
| `max(List)`, `min(List)` | The largest or smallest term |
| `sum(List)` | The sum of numbers |
| `prefix(L1, L2)`, `suffix(L1, L2)` | Whether `L1` begins or ends `L2` |
| `subtract(L1, L2)` | As `L1 -- L2` |
| `delete(Elem, List)` | Without the first copy of `Elem` |

## Sorting

| Function | Returns |
|---|---|
| `sort(List)` | Sorted by the order of terms |
| `sort(Fun(A, B) -> boolean(), List)` | Sorted, `A` before `B` when the fun is true |
| `usort(List)`, `usort(Fun, List)` | Sorted, with duplicates removed |
| `merge(L1, L2)`, `merge(ListOfLists)`, `umerge/2` | Sorted lists merged |
| `uniq(List)`, `uniq(Fun, List)` | Duplicates removed, keeping the first, in order |

All are stable, so equal elements keep their order.

```erlang
lists:sort(fun({_, A}, {_, B}) -> A =< B end, [{x, 3}, {y, 1}])   % [{y,1},{x,3}]
```

## Lists of tuples

The `key` functions treat a list of tuples as a table, keyed on element N of each tuple:

| Function | Returns |
|---|---|
| `keyfind(Key, N, List)` | The first tuple whose Nth element is `Key`, or `false` |
| `keymember(Key, N, List)` | Whether such a tuple exists |
| `keystore(Key, N, List, New)` | The list with that tuple replaced by `New`, or `New` added at the end |
| `keyreplace(Key, N, List, New)` | The same, but nothing is added |
| `keydelete(Key, N, List)` | Without the first such tuple |
| `keytake(Key, N, List)` | `{value, Tuple, Rest}`, or `false` |
| `keysort(N, List)` | Sorted on the Nth element |
| `keymap(Fun, N, List)` | The Nth element of each tuple transformed |

```erlang
People = [{ada, 36}, {alan, 41}],
lists:keyfind(alan, 1, People)               % {alan,41}
lists:keystore(ada, 1, People, {ada, 37})    % [{ada,37},{alan,41}]
```

## Comprehensions or functions

A list comprehension and `lists:map/2` with `lists:filter/2` do the same work. Use whichever reads better. A comprehension can draw from several generators and test with guards, whereas the functions can be passed as values and combined.

## See also

- [Data types](../language/02-data-types.md#lists)
- [Maps and other collections](04-maps-and-collections.md)

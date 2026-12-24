# Maps and other collections

Besides lists and tuples, OTP has several collections for keys and values, sets, queues and arrays. Maps are part of the language and are the usual choice for keys and values. This chapter describes the `maps` module and the other collection modules of `stdlib`.

## The maps module

| Function | Returns |
|---|---|
| `new()` | An empty map, `#{}` |
| `get(Key, Map)` | The value, or the error `{badkey, Key}` |
| `get(Key, Map, Default)` | The value, or `Default` |
| `find(Key, Map)` | `{ok, Value}`, or `error` |
| `is_key(Key, Map)` | Whether the key is present |
| `put(Key, Value, Map)` | The map with the key set |
| `update(Key, Value, Map)` | The map with an existing key changed, or `{badkey, Key}` |
| `update_with(Key, Fun, Map)`, `update_with(Key, Fun, Init, Map)` | The value replaced by `Fun(Value)`, or `Init` if absent |
| `remove(Key, Map)` | The map without the key |
| `take(Key, Map)` | `{Value, MapWithout}`, or `error` |
| `keys(Map)`, `values(Map)` | The keys or the values, in an undefined order |
| `to_list(Map)`, `from_list(Pairs)` | Between maps and lists of pairs |
| `from_keys(Keys, Value)` | A map with every key set to `Value` |
| `size(Map)` | The number of keys |
| `merge(M1, M2)` | Both maps; `M2` wins on keys in both |
| `merge_with(Fun(K, V1, V2) -> V, M1, M2)` | Both, with the fun choosing values for keys in both |
| `with(Keys, Map)`, `without(Keys, Map)` | Only those keys, or all but them |
| `map(Fun(K, V) -> V2, Map)` | Each value transformed |
| `filter(Pred(K, V) -> boolean(), Map)` | The pairs that pass |
| `filtermap(Fun, Map)` | Transformed and filtered |
| `fold(Fun(K, V, Acc) -> Acc, Acc0, Map)` | The accumulator after each pair |
| `foreach(Fun(K, V) -> _, Map)` | `ok` |
| `groups_from_list(KeyFun, List)` | A map from each key to the elements that produced it |
| `iterator(Map)`, `iterator(Map, ordered)`, `next(Iterator)` | A means of traversing a large map one pair at a time |

```erlang
Counts = lists:foldl(fun(W, M) -> maps:update_with(W, fun(N) -> N + 1 end, 1, M) end,
                     #{}, ["a", "b", "a"]),
% #{"a" => 2,"b" => 1}
maps:groups_from_list(fun(N) -> N rem 2 end, [1, 2, 3, 4])
% #{0 => [2,4],1 => [1,3]}
```

A map of up to 32 keys is kept as a sorted array, and a larger one as a hash trie. Both are fast for lookups and updates.

## Property lists

A property list is a list of `{Key, Value}` pairs and bare atoms, the older way of passing options. `proplists` reads them:

| Function | Returns |
|---|---|
| `get_value(Key, List)`, `get_value(Key, List, Default)` | The first value for the key; a bare atom `Key` counts as `{Key, true}` |
| `get_bool(Key, List)` | Whether the key is set to `true` |
| `get_all_values(Key, List)` | Every value for the key |
| `lookup(Key, List)` | The first entry, or `none` |
| `delete(Key, List)` | Without the key |
| `to_map(List)`, `from_map(Map)` | Between property lists and maps |

```erlang
Opts = [binary, {active, false}, {packet, line}],
proplists:get_value(packet, Opts)     % line
proplists:get_bool(binary, Opts)      % true
```

## Sets

`sets` keeps a set of terms. `sets:new([{version, 2}])` creates a set stored as a map, the faster form, which is the default from OTP 28.

| Function | Returns |
|---|---|
| `new()`, `from_list(List)` | A set |
| `add_element(E, Set)`, `del_element(E, Set)` | The set with or without `E` |
| `is_element(E, Set)` | Whether `E` is in it |
| `size(Set)`, `is_empty(Set)` | Its size; whether it is empty |
| `to_list(Set)` | Its elements, in no order |
| `union(S1, S2)`, `intersection(S1, S2)`, `subtract(S1, S2)` | Set operations |
| `is_subset(S1, S2)`, `is_disjoint(S1, S2)` | Comparisons |
| `fold/3`, `filter/2`, `map/2` | As for lists |

`ordsets` is a set stored as a sorted list, for small sets, and `gb_sets` is a balanced tree with ordered traversal.

## Ordered keys

`gb_trees` is a balanced tree of keys and values, kept in key order:

| Function | Returns |
|---|---|
| `empty()`, `from_orddict(SortedPairs)` | A tree |
| `insert(K, V, T)`, `enter(K, V, T)` | The tree with a new key, or a key set |
| `lookup(K, T)` | `{value, V}` or `none` |
| `get(K, T)` | The value |
| `delete(K, T)`, `delete_any(K, T)` | The tree without the key |
| `smallest(T)`, `largest(T)` | The first and last pair |
| `iterator(T)`, `next(Iter)` | The pairs in order |
| `to_list(T)`, `keys(T)`, `values(T)` | The whole tree, in order |

`orddict` does the same with a sorted list of pairs, for small tables. `dict` is an older hash table, and a map should be used instead.

## Queues

`queue` is a double-ended queue:

| Function | Returns |
|---|---|
| `new()`, `from_list(List)` | A queue |
| `in(E, Q)`, `in_r(E, Q)` | `E` added at the back, or the front |
| `out(Q)`, `out_r(Q)` | `{{value, E}, Q2}` from the front, or back, or `{empty, Q}` |
| `peek(Q)`, `peek_r(Q)` | `{value, E}` or `empty` |
| `len(Q)`, `is_empty(Q)` | Its length; whether it is empty |
| `to_list(Q)` | Its elements, front first |

## Arrays

`array` is a functional array indexed from 0, which grows as needed:

```erlang
A0 = array:new([{default, 0}]),
A1 = array:set(5, 42, A0),
array:get(5, A1),        % 42
array:get(2, A1),        % 0
array:size(A1).          % 6
```

`array:from/2`, from OTP 29, creates one from a list or a function.

## Digraphs

`digraph` and `digraph_utils` provide directed graphs, stored in ETS tables, with paths, cycles and topological sorting. OTP 29 adds `graph`, which offers the same functions over a value that is not stored in tables.

## Choosing a collection

| Need | Use |
|---|---|
| Keys and values | `maps` |
| Keys in order, or the smallest and largest | `gb_trees` |
| Membership | `sets` |
| First in, first out | `queue` |
| Indexed by integer | `array`, or a tuple if its size is fixed |
| Shared between processes, or very large | ETS; see [ETS and Mnesia](08-ets-and-mnesia.md) |

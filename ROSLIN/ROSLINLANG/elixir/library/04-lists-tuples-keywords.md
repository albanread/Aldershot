# Lists, tuples and keywords

The modules `List`, `Tuple` and `Keyword` contain functions for those types. Most work on lists is done with `Enum`, which works on any enumerable, and `List` has the functions that are particular to lists. This chapter lists the three modules.

## List

| Function | Returns |
|---|---|
| `List.first(list, default \\ nil)`, `List.last(list, default \\ nil)` | The first or last element |
| `List.first!(list)`, `List.last!(list)` | The same, raising for an empty list; new in 1.20 |
| `List.flatten(list)` | A nested list made flat |
| `List.wrap(term)` | A list: the term itself if it is a list, `[]` for `nil`, otherwise `[term]` |
| `List.insert_at(list, i, v)`, `List.delete_at(list, i)`, `List.replace_at(list, i, v)`, `List.update_at(list, i, fun)` | Changes by position |
| `List.delete(list, v)` | Without the first `v` |
| `List.duplicate(v, n)` | n copies |
| `List.zip(lists)` | Tuples of corresponding elements |
| `List.foldl(list, acc, fun)`, `List.foldr(list, acc, fun)` | Folds from the left or right |
| `List.keyfind(list, key, pos)`, `List.keystore(list, key, pos, tuple)`, `List.keydelete(list, key, pos)`, `List.keysort(list, pos)` | A list of tuples as a table |
| `List.to_string(charlist)`, `List.to_integer(charlist)`, `List.to_tuple(list)` | Conversions |
| `List.improper?(list)` | Whether its last tail is not `[]` |
| `List.myers_difference(a, b)` | The edit script between two lists |

```elixir
List.first([])                       # nil
List.flatten([1, [2, [3]]])          # [1, 2, 3]
List.keyfind([{:a, 1}, {:b, 2}], :b, 0)   # {:b, 2}
```

Building a list by adding at the end, `list ++ [x]`, copies it each time. Instead, add at the front, `[x | list]`, and reverse once at the end, or use `Enum.map/2` and `for`.

## Tuple

| Function | Returns |
|---|---|
| `elem(t, i)`, `put_elem(t, i, v)`, `tuple_size(t)` | In `Kernel` |
| `Tuple.duplicate(v, n)` | A tuple of n copies |
| `Tuple.insert_at(t, i, v)`, `Tuple.delete_at(t, i)` | A copy with an element added or removed |
| `Tuple.to_list(t)` | Its elements as a list |
| `Tuple.sum(t)`, `Tuple.product(t)` | The sum or product of its numbers |

Tuples are for a fixed number of values, such as `{:ok, value}`. For a collection that grows, use a list or a map.

## Keyword

A keyword list is a list of `{atom, value}` pairs, the usual form of options. Keys may repeat, and their order is kept.

| Function | Returns |
|---|---|
| `Keyword.get(kw, key, default \\ nil)` | The first value for the key |
| `Keyword.fetch(kw, key)`, `Keyword.fetch!(kw, key)` | `{:ok, v}` or `:error`; or the value or `KeyError` |
| `Keyword.get_values(kw, key)` | Every value for the key |
| `Keyword.has_key?(kw, key)` | Whether the key is present |
| `Keyword.put(kw, key, v)` | With every value for the key replaced by one |
| `Keyword.put_new(kw, key, v)` | With the key set, if it is absent |
| `Keyword.delete(kw, key)` | Without the key |
| `Keyword.merge(kw1, kw2)` | Both merged; the second takes precedence |
| `Keyword.take(kw, keys)`, `Keyword.drop(kw, keys)` | With only those keys, or without them |
| `Keyword.keys(kw)`, `Keyword.values(kw)` | Its keys or values |
| `Keyword.validate(kw, allowed)`, `Keyword.validate!(kw, allowed)` | The options checked against the allowed keys and their defaults |
| `Keyword.keyword?(term)` | Whether a term is a keyword list |

```elixir
def connect(opts \\ []) do
  opts = Keyword.validate!(opts, port: 8080, timeout: 5000)
  {opts[:port], opts[:timeout]}
end

connect(timeout: 100)          # {8080, 100}
connect(colour: :red)          # ** (ArgumentError) unknown keys [:colour] ...
```

`kw[:key]` reads a keyword list through `Access`. In a function call, a keyword list as the last argument needs no brackets: `connect(port: 9000)`.

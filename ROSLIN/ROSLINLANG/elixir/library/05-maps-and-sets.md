# Maps and sets

`Map` contains the functions for maps, which store keys and values, and `MapSet` contains those for sets. Both are immutable. This chapter lists them.

## Map

### Reading

| Function | Returns |
|---|---|
| `map[key]` | The value, or `nil` |
| `map.key` | The value of an atom key, or `KeyError` |
| `Map.get(map, key, default \\ nil)` | The value, or the default |
| `Map.fetch(map, key)`, `Map.fetch!(map, key)` | `{:ok, v}` or `:error`; or the value or `KeyError` |
| `Map.has_key?(map, key)` | Whether the key is present |
| `Map.keys(map)`, `Map.values(map)` | Its keys or values, in no defined order |
| `Map.to_list(map)` | Its pairs |
| `map_size(map)` | Its size |

### Changing

| Function | Returns |
|---|---|
| `Map.put(map, key, v)` | With the key set |
| `Map.put_new(map, key, v)`, `Map.put_new_lazy(map, key, fun)` | With the key set, if it is absent |
| `%{map \| key: v}` | With an existing key changed, or `KeyError` |
| `Map.replace(map, key, v)`, `Map.replace!(map, key, v)` | With an existing key changed |
| `Map.update(map, key, default, fun)` | The value replaced by `fun.(value)`, or `default` if absent |
| `Map.update!(map, key, fun)` | The same; `KeyError` if absent |
| `Map.delete(map, key)` | Without the key |
| `Map.pop(map, key, default \\ nil)`, `Map.pop!(map, key)` | `{value, map_without}` |
| `Map.merge(m1, m2)`, `Map.merge(m1, m2, fun)` | Both merged; the second takes precedence, or the function chooses |
| `Map.take(map, keys)`, `Map.drop(map, keys)`, `Map.split(map, keys)` | With only some keys, or without them |
| `Map.filter(map, fun)`, `Map.reject(map, fun)` | The pairs that pass, or fail |
| `Map.new(enumerable)`, `Map.new(enumerable, fun)` | A map from pairs |
| `Map.from_struct(struct)` | A plain map, without `__struct__` |
| `Map.from_keys(keys, v)` | A map with each key set to `v` |

```elixir
counts = Enum.reduce(~w(a b a), %{}, fn w, acc -> Map.update(acc, w, 1, &(&1 + 1)) end)
# %{"a" => 2, "b" => 1}

Map.new([1, 2, 3], &{&1, &1 * &1})          # %{1 => 1, 2 => 4, 3 => 9}
```

From Elixir 1.20 the compiler tracks which keys a map has as these functions add and remove them, and warns about reading a key that cannot be present. See [Typespecs and the type system](../language/12-typespecs-and-types.md#the-type-checker).

### Going through

A map is an enumerable of `{key, value}` pairs, so `Enum` and `for` work on it:

```elixir
for {k, v} <- %{a: 1, b: 2}, into: %{}, do: {k, v * 10}
Enum.map(%{a: 1, b: 2}, fn {k, v} -> "#{k}=#{v}" end)   # ["a=1", "b=2"]
```

## MapSet

| Function | Returns |
|---|---|
| `MapSet.new()`, `MapSet.new(enumerable)` | A set |
| `MapSet.put(set, v)`, `MapSet.delete(set, v)` | With, or without, a member |
| `MapSet.member?(set, v)`, `v in set` | Whether it is a member |
| `MapSet.size(set)` | Its size |
| `MapSet.union(a, b)`, `MapSet.intersection(a, b)`, `MapSet.difference(a, b)`, `MapSet.symmetric_difference(a, b)` | Set operations |
| `MapSet.subset?(a, b)`, `MapSet.disjoint?(a, b)`, `MapSet.equal?(a, b)` | Comparisons |
| `MapSet.to_list(set)` | Its members |
| `MapSet.filter(set, fun)`, `MapSet.reject(set, fun)` | As for lists, returning a set |
| `MapSet.new(set, fun)` | A set of what `fun` returns for each member |

```elixir
seen = MapSet.new(["ada", "alan"])
"ada" in seen                      # true
MapSet.put(seen, "grace") |> MapSet.size()   # 3
```

## Access

`Access` lets `[]` read maps, keyword lists, and structs that implement it, and the nested functions `get_in/2`, `put_in/3` and `update_in/3` work through several levels. `Access.key/2`, `Access.at/1`, `Access.all/0` and `Access.filter/1` reach into structs and lists:

```elixir
data = %{users: [%{name: "Ada"}, %{name: "Alan"}]}
get_in(data, [:users, Access.all(), :name])     # ["Ada", "Alan"]
```

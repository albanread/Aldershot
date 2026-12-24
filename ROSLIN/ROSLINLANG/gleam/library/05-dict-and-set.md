# Dict and Set

`gleam/dict` provides dictionaries, which map keys to values, and `gleam/set` provides sets of values. Both are immutable, so each function that changes one returns a new one. On the Erlang target a `Dict` is an Erlang map, and a `Set` stores its members as the keys of a `Dict`.

## gleam/dict

`Dict(key, value)` has keys of one type and values of one type. Its order is not defined.

### Making and reading

| Function | Returns |
|---|---|
| `new() -> Dict(k, v)` | An empty dict |
| `from_list(list: List(#(k, v))) -> Dict(k, v)` | A dict of the pairs; a later pair wins over an earlier one with the same key |
| `to_list(dict: Dict(k, v)) -> List(#(k, v))` | Its pairs |
| `get(from: Dict(k, v), get: k) -> Result(v, Nil)` | The value of a key |
| `has_key(dict: Dict(k, v), key: k) -> Bool` | Whether the key is present |
| `size(dict: Dict(k, v)) -> Int` | The number of keys, in constant time |
| `is_empty(dict: Dict(k, v)) -> Bool` | Whether it has none |
| `keys(dict: Dict(k, v)) -> List(k)`, `values(dict: Dict(k, v)) -> List(v)` | Its keys or values |

### Changing

| Function | Returns |
|---|---|
| `insert(into dict: Dict(k, v), for key: k, insert value: v) -> Dict(k, v)` | With the key set |
| `delete(from dict: Dict(k, v), delete key: k) -> Dict(k, v)` | Without the key |
| `upsert(in dict: Dict(k, v), update key: k, with fun: fn(Option(v)) -> v) -> Dict(k, v)` | With the key set from its old value, or `None` |
| `merge(into dict: Dict(k, v), from new_entries: Dict(k, v)) -> Dict(k, v)` | Both; the second wins |
| `combine(dict: Dict(k, v), other: Dict(k, v), with fun: fn(v, v) -> v) -> Dict(k, v)` | Both, with the function choosing for keys in both |
| `take(from dict: Dict(k, v), keeping desired_keys: List(k)) -> Dict(k, v)` | Only those keys |
| `drop(from dict: Dict(k, v), drop disallowed_keys: List(k)) -> Dict(k, v)` | Without those keys |
| `filter(in dict: Dict(k, v), keeping predicate: fn(k, v) -> Bool) -> Dict(k, v)` | The pairs that pass |
| `map_values(in dict: Dict(k, v), with fun: fn(k, v) -> a) -> Dict(k, a)` | Each value transformed |

### Going through

| Function | Returns |
|---|---|
| `fold(over dict: Dict(k, v), from initial: acc, with fun: fn(acc, k, v) -> acc) -> acc` | The accumulator after each pair |
| `each(dict: Dict(k, v), fun: fn(k, v) -> a) -> Nil` | Calls the function on each pair |
| `group(key: fn(v) -> k, list: List(v)) -> Dict(k, List(v))` | A dict from each key to the list's elements that produced it |

```gleam
import gleam/dict
import gleam/option.{None, Some}

let counts =
  ["a", "b", "a"]
  |> list.fold(dict.new(), fn(d, word) {
    dict.upsert(d, word, fn(old) {
      case old {
        Some(n) -> n + 1
        None -> 1
      }
    })
  })
dict.get(counts, "a")       // Ok(2)
dict.get(counts, "z")       // Error(Nil)
```

## gleam/set

`Set(member)` contains values of one type, each once.

| Function | Returns |
|---|---|
| `new() -> Set(member)`, `from_list(members: List(member)) -> Set(member)` | A set |
| `to_list(set: Set(member)) -> List(member)` | Its members, in no defined order |
| `insert(into set, this member) -> Set(member)` | With a member added |
| `delete(from set, this member) -> Set(member)` | Without it |
| `contains(in set, this member) -> Bool` | Whether it is a member |
| `size(set) -> Int`, `is_empty(set) -> Bool` | Its size; whether it is empty |
| `union(of first, and second)`, `intersection(of first, and second)`, `difference(from first, minus second)`, `symmetric_difference(of first, and second)` | Set operations |
| `is_subset(first, of second) -> Bool`, `is_disjoint(first, from second) -> Bool` | Comparisons |
| `filter(in set, keeping predicate)`, `map(set, with fun)`, `fold(over set, from initial, with reducer)`, `each(set, fun)` | As for lists |
| `take(from set, keeping desired)`, `drop(from set, drop disallowed)` | With only, or without, those members |

```gleam
import gleam/set

let seen = set.from_list(["ada", "alan"])
set.contains(seen, "ada")                  // True
set.size(set.insert(seen, "grace"))        // 3
```

## Keys and equality

Keys and members are compared by structure, as `==` compares them. Any type can be a key, including tuples and records. Floats and Ints are different keys even when they are equal numbers, because they are different types.

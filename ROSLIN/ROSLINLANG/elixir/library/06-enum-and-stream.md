# Enum and Stream

`Enum` works on any **enumerable**: lists, maps, ranges, `MapSet`s, streams, and any type that implements the `Enumerable` protocol. Its functions are eager, so each traverses the whole collection and returns a list or a value. `Stream` has lazy forms of many of them, which do nothing until their elements are requested. This chapter lists the most used of both.

## Transforming

| Function | Returns |
|---|---|
| `Enum.map(e, fun)` | Each element transformed |
| `Enum.with_index(e, offset \\ 0)` | `{element, index}` pairs |
| `Enum.filter(e, fun)`, `Enum.reject(e, fun)` | Those that pass, or fail |
| `Enum.flat_map(e, fun)` | Each element's list, joined |
| `Enum.map_reduce(e, acc, fun)` | `{mapped, final_acc}` |
| `Enum.zip(e1, e2)`, `Enum.zip_with(e1, e2, fun)` | Pairs, or pairs combined |
| `Enum.unzip(pairs)` | The two lists |
| `Enum.reverse(e)` | In reverse |
| `Enum.uniq(e)`, `Enum.uniq_by(e, fun)`, `Enum.dedup(e)` | Without repeats; without repeats in a row |
| `Enum.into(e, collectable)` | Into a map, set or string |
| `Enum.intersperse(e, sep)` | With `sep` between each |

## Reducing

| Function | Returns |
|---|---|
| `Enum.reduce(e, acc, fun)` | The accumulator after each element; `fun` takes the element first |
| `Enum.reduce(e, fun)` | The same, starting from the first element |
| `Enum.reduce_while(e, acc, fun)` | Stops when `fun` returns `{:halt, acc}`; `{:cont, acc}` continues |
| `Enum.sum(e)`, `Enum.product(e)` | The sum or product of numbers |
| `Enum.count(e)`, `Enum.count(e, fun)` | How many, or how many pass |
| `Enum.min(e)`, `Enum.max(e)`, `Enum.min_max(e)` | The smallest, largest, or both; a sorter can be given |
| `Enum.min_by(e, fun)`, `Enum.max_by(e, fun)` | By a key |
| `Enum.frequencies(e)`, `Enum.frequencies_by(e, fun)` | A map of each value to how often it occurs |
| `Enum.group_by(e, key_fun, value_fun \\ & &1)` | A map of each key to its elements |
| `Enum.join(e, sep \\ "")` | The elements as one string |

```elixir
Enum.reduce([1, 2, 3], 0, fn x, acc -> x + acc end)      # 6
Enum.frequencies(~w(a b a c))                           # %{"a" => 2, "b" => 1, "c" => 1}
Enum.group_by(~w(ant bee cat ape), &String.first/1)     # %{"a" => ["ant", "ape"], ...}
Enum.reduce_while(1..100, 0, fn x, acc ->
  if acc + x > 10, do: {:halt, acc}, else: {:cont, acc + x}
end)                                                    # 10
```

## Searching and testing

| Function | Returns |
|---|---|
| `Enum.find(e, default \\ nil, fun)` | The first that passes |
| `Enum.find_index(e, fun)`, `Enum.find_value(e, fun)` | Its index, or the first truthy result |
| `Enum.member?(e, v)`, `v in e` | Whether it is present |
| `Enum.all?(e, fun)`, `Enum.any?(e, fun)` | Whether all, or any, pass |
| `Enum.empty?(e)` | Whether it is empty |
| `Enum.at(e, i, default \\ nil)`, `Enum.fetch(e, i)`, `Enum.fetch!(e, i)` | The element at `i` |

## Taking parts

| Function | Returns |
|---|---|
| `Enum.take(e, n)`, `Enum.drop(e, n)` | The first n, or all but those; a negative n counts from the end |
| `Enum.take_while(e, fun)`, `Enum.drop_while(e, fun)` | The prefix that passes, and the rest |
| `Enum.split(e, n)`, `Enum.split_with(e, fun)` | Two lists |
| `Enum.slice(e, range)` | Part of it |
| `Enum.chunk_every(e, n, step \\ n, leftover \\ [])` | Pieces of n |
| `Enum.chunk_by(e, fun)` | Runs with the same result |
| `Enum.random(e)`, `Enum.take_random(e, n)`, `Enum.shuffle(e)` | At random |

## Sorting

| Function | Returns |
|---|---|
| `Enum.sort(e)` | Sorted by term order |
| `Enum.sort(e, :desc)`, `Enum.sort(e, fun)` | Descending, or by a function |
| `Enum.sort(e, Date)` | Sorted with a module's `compare/2`, for structs such as dates |
| `Enum.sort_by(e, key_fun, sorter \\ :asc)` | By a key |

```elixir
Enum.sort_by(people, & &1.age, :desc)
Enum.sort([~D[2026-11-22], ~D[2025-01-01]], Date)
```

## Effects

`Enum.each(e, fun)` calls the function on each element, for its effect, and returns `:ok`.

## Ranges

`first..last//step` is an enumerable of integers, which uses no memory for its elements:

```elixir
Enum.to_list(1..5)            # [1, 2, 3, 4, 5]
Enum.sum(1..1_000_000)        # 500000500000
Range.size(1..10//3)          # 4
```

## Stream

A stream describes a computation that runs only as its elements are requested. It can be endless, or read a file of any size a line at a time:

```elixir
File.stream!("/home/Documents/log.txt")
|> Stream.map(&String.trim/1)
|> Stream.filter(&String.contains?(&1, "error"))
|> Enum.take(10)
```

Only as many lines are read as are needed for ten matches.

| Function | Returns, lazily |
|---|---|
| `Stream.map/2`, `Stream.filter/2`, `Stream.reject/2`, `Stream.flat_map/2` | As in `Enum` |
| `Stream.take/2`, `Stream.drop/2`, `Stream.take_while/2`, `Stream.chunk_every/2` | As in `Enum` |
| `Stream.with_index/2`, `Stream.zip/2`, `Stream.uniq/1`, `Stream.dedup/1` | As in `Enum` |
| `Stream.iterate(start, fun)` | `start`, `fun.(start)`, and so on |
| `Stream.unfold(acc, fun)` | Values from a state, until `fun` returns `nil` |
| `Stream.repeatedly(fun)` | `fun`'s results, for ever |
| `Stream.cycle(e)` | The elements again and again |
| `Stream.resource(start, next, stop)` | Values from a resource that must be opened and closed |
| `Stream.interval(ms)`, `Stream.timer(ms)` | Counts at intervals |
| `Stream.run(stream)` | Runs it for its effects |

```elixir
Stream.iterate(1, &(&1 * 2)) |> Enum.take(10)
# [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]
```

Any `Enum` function forces a stream.

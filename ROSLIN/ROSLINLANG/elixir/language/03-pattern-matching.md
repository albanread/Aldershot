# Pattern matching

In Elixir `=` is the **match operator**. It matches the value on its right against the pattern on its left, binding the variables in the pattern. Patterns also choose between the clauses of functions, `case` and `receive`. This chapter describes patterns, the pin operator and guards.

## The match operator

```elixir
x = 1
{:ok, value} = {:ok, 42}          # value = 42
[first | rest] = [1, 2, 3]        # first = 1, rest = [2, 3]
%{name: name} = %{name: "Ada", born: 1815}
```

If the value does not match the pattern, a `MatchError` is raised:

```elixir
{:ok, data} = File.read("missing.txt")
** (MatchError) no match of right hand side value: {:error, :enoent}
```

The value of a match is its right side.

## Patterns

| Pattern | Matches |
|---|---|
| `42`, `"text"`, `:ok` | That literal |
| `x` | Anything, binding it to `x` |
| `_`, `_name` | Anything, binding nothing |
| `{a, b}` | A tuple of two elements |
| `[]`, `[a, b]`, `[h \| t]`, `[a, b \| rest]` | Lists, by their elements and tail |
| `%{key: v}`, `%{"key" => v}` | A map with at least those keys |
| `%URI{host: h}` | A struct of that name, with at least those fields |
| `"prefix" <> rest` | A string that starts with `"prefix"` |
| `<<a::8, rest::binary>>` | A binary, segment by segment |
| `^x` | The current value of `x` |
| `p1 = p2` | Both patterns |

A variable may appear twice in one pattern, in which case both places must hold equal values:

```elixir
{a, a} = {1, 1}     # matches
{b, b} = {1, 2}     # MatchError
```

## Rebinding and the pin operator

A variable on the left of `=` is bound afresh, even if it was bound before:

```elixir
x = 1
x = 2               # x is now 2
```

To match against a variable's current value instead, **pin** it with `^`:

```elixir
x = 1
^x = 1              # matches
^x = 2              # MatchError
{^x, y} = {1, 5}    # matches, y = 5
```

The pin is needed in a pattern wherever the existing value is meant: in a `case` clause, in a function head's pattern of a map key, and, from Elixir 1.20, in a binary segment's size.

## Maps

A map pattern matches any map that has at least the keys it names, with matching values. `%{}` matches any map. Keys in a pattern must be literals or pinned variables:

```elixir
key = :born
%{^key => year} = %{name: "Ada", born: 1815}
```

## Strings and binaries

```elixir
"GET " <> path = "GET /index.html"           # path = "/index.html"
<<r, g, b>> = <<255, 128, 0>>                # r = 255, g = 128, b = 0
<<len::16, payload::binary-size(len), rest::binary>> = packet
<<c::utf8, more::binary>> = "Grüße"          # c = ?G
```

## Where patterns appear

| Place | Example |
|---|---|
| `=` | `{:ok, x} = f()` |
| Function heads | `def area({:circle, r}), do: ...` |
| `case` clauses | `case f() do {:ok, x} -> x end` |
| `receive` clauses | `receive do {:ping, from} -> send(from, :pong) end` |
| `with` clauses | `with {:ok, x} <- f() do ... end` |
| `for` generators | `for {k, v} <- map, do: ...` |
| Anonymous function heads | `fn {k, v} -> ... end` |
| `rescue` and `catch` | `rescue e in ArgumentError -> ...` |

## Guards

A guard adds a test after `when`:

```elixir
def classify(n) when is_integer(n) and n > 0, do: :positive
def classify(n) when is_integer(n) and n < 0, do: :negative
def classify(0), do: :zero
def classify(_), do: :not_an_integer
```

Several `when` clauses on one head mean *or*. A guard that raises counts as false.

### What a guard may hold

A guard may hold only expressions that are safe to run while a clause is being chosen:

- comparisons, `and`, `or`, `not`, arithmetic, `in` with a literal list or range, `<>` with a literal on the left;
- the type tests: `is_atom/1`, `is_binary/1`, `is_bitstring/1`, `is_boolean/1`, `is_exception/1,2`, `is_float/1`, `is_function/1,2`, `is_integer/1`, `is_list/1`, `is_map/1`, `is_map_key/2`, `is_nil/1`, `is_non_struct_map/1`, `is_number/1`, `is_pid/1`, `is_port/1`, `is_reference/1`, `is_struct/1,2`, `is_tuple/1`;
- these functions: `abs/1`, `binary_part/3`, `bit_size/1`, `byte_size/1`, `ceil/1`, `div/2`, `elem/2`, `floor/1`, `hd/1`, `length/1`, `map_size/1`, `max/2`, `min/2`, `node/0,1`, `rem/2`, `round/1`, `self/0`, `tl/1`, `trunc/1`, `tuple_size/1`, and the `Bitwise` functions;
- guards of your own, defined with `defguard`.

```elixir
defmodule Shapes.Guards do
  defguard is_positive(n) when is_number(n) and n > 0
end
```

From Elixir 1.20, the compiler infers types from guards, and warns about code that cannot match the types they allow. See [Typespecs and the type system](12-typespecs-and-types.md#the-type-checker).

## See also

- [Control flow](05-control-flow.md)
- [Modules and functions](06-modules-and-functions.md)

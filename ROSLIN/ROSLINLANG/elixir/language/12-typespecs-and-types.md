# Typespecs and the type system

Elixir is dynamically typed, so a value's type is checked when it is used. Two systems add static checks. **Typespecs**, `@spec` and `@type`, are annotations that document a function's types and that Dialyzer reads. Elixir's own **type checker**, in the compiler, infers types from the code and warns about code that cannot work. In Elixir 1.20 the checker understands every construct of the language. This chapter describes both.

## Typespecs

```elixir
defmodule Notes do
  @type note :: %{title: String.t(), tags: [String.t()]}
  @typep id :: pos_integer()
  @opaque store :: %{optional(id()) => note()}

  @spec new(String.t()) :: note()
  def new(title), do: %{title: title, tags: []}

  @spec find(store(), id()) :: {:ok, note()} | :error
  def find(store, id), do: Map.fetch(store, id)
end
```

| Attribute | Declares |
|---|---|
| `@type name :: type` | A public type |
| `@typep name :: type` | A private type |
| `@opaque name :: type` | A public type whose structure other modules should not rely on |
| `@spec name(args) :: return` | A function's types |
| `@callback name(args) :: return` | A behaviour's callback |
| `@macrocallback` | A behaviour's macro |

### Built-in types

| Type | Values |
|---|---|
| `any()`, `term()` | Anything |
| `none()`, `no_return()` | Nothing; a function that never returns |
| `integer()`, `pos_integer()`, `non_neg_integer()`, `neg_integer()`, `1..10` | Integers |
| `float()`, `number()` | Floats; numbers |
| `atom()`, `boolean()`, `module()`, `:ok`, `nil` | Atoms |
| `String.t()`, `binary()`, `bitstring()` | Strings and binaries |
| `charlist()`, `iodata()`, `iolist()` | Text in its other forms |
| `list(t)`, `[t]`, `nonempty_list(t)`, `keyword()`, `keyword(t)` | Lists |
| `tuple()`, `{t1, t2}` | Tuples |
| `map()`, `%{key: t}`, `%{required(k) => v}`, `%{optional(k) => v}` | Maps |
| `%Mod{}`, `Mod.t()` | Structs |
| `(t1 -> t2)`, `fun()` | Functions |
| `pid()`, `port()`, `reference()` | Processes, ports, references |
| `t1 \| t2` | Either |

Typespecs are not checked by the compiler. **Dialyzer**, which is in `!Erlang`, reads them from the BEAM files, and the package `dialyxir` runs it from `mix`.

## The type checker

The compiler checks every module it compiles, with no annotations needed, and reports **typing violations**, that is, code that would always fail when run. In Elixir 1.20 it infers:

- types from **guards**: `when is_list(x) and is_integer(y)` makes `x` a list and `y` an integer in the body; `when is_map_key(m, :foo)` makes `m` a map with the key `:foo`; `when tuple_size(t) < 3` bounds the tuple's size;
- types from the **body**: a function that uses `data.foo + data.bar` takes a map with `:foo` and `:bar` keys whose values are numbers;
- types **across clauses**: once a clause matched `nil`, the next knows the value is not `nil`; this applies to function clauses, `case`, `cond` and `with`;
- the types of **map keys** of any kind, and how `Map.put/3`, `Map.delete/2` and the other `Map` functions change them;
- the types of **dependencies**, from what their compiled modules record.

```elixir
def total(items) when is_list(items) do
  items.count                      # warning: items is a list; .count is not valid on it
end

def label(x) do
  case x do
    nil -> "none"
    nil -> "never"                 # warning: this clause cannot match
    other -> to_string(other)
  end
end
```

It also warns about redundant clauses and dead code. The checker's messages show types in their own notation: `integer()`, `binary()`, `%{..., foo: dynamic()}` (a map that has at least `:foo`), `not_set()` (a key known to be absent), `dynamic()` (a type it cannot know).

The checker reports only what is certain to fail. A function that might fail for some values is not reported, and its type is `dynamic()` where the checker cannot tell.

Elixir 1.20 has no syntax for writing the checker's types in code, and `@spec` remains for documentation and Dialyzer.

## See also

- [Pattern matching](03-pattern-matching.md#guards)
- [Structs and protocols](07-structs-and-protocols.md)

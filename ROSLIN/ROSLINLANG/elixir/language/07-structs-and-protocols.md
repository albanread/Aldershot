# Structs and protocols

A **struct** is a map with a fixed set of fields and a name. A **protocol** is a function whose implementation depends on the type of its first argument, so that a library can work with types written after it. A **behaviour** is a set of functions a module promises to define. This chapter describes all three.

## Structs

```elixir
defmodule Note do
  @enforce_keys [:title]
  defstruct [:title, text: "", tags: []]
end
```

`defstruct` lists the fields and their defaults, and a field named alone defaults to `nil`. `@enforce_keys` lists fields that must be given when a struct is created.

```elixir
n = %Note{title: "Shopping", tags: ["home"]}
n.title                              # "Shopping"
%Note{n | text: "milk"}              # a copy with text changed
%Note{title: t} = n                  # matching
is_struct(n, Note)                   # true
%Note{}                              # ** (ArgumentError) the following keys must also be given ...: [:title]
```

A struct is a map with a key `__struct__` holding its module's name. The map functions work on it, but the `Access` syntax `n[:title]` and the `Enum` functions do not, unless the struct implements them. Creating a struct with a field it does not have is a compile-time error.

## Protocols

```elixir
defprotocol Shape do
  @doc "The area of a shape."
  def area(shape)
end

defmodule Circle, do: defstruct([:r])
defmodule Square, do: defstruct([:side])

defimpl Shape, for: Circle do
  def area(%Circle{r: r}), do: :math.pi() * r * r
end

defimpl Shape, for: Square do
  def area(%Square{side: s}), do: s * s
end

Shape.area(%Square{side: 3})         # 9
```

`defprotocol` declares the functions, and `defimpl` implements them for a struct or a built-in type. The built-in types are named `Integer`, `Float`, `Atom`, `BitString`, `List`, `Map`, `Tuple`, `Function`, `PID`, `Port` and `Reference`, and `Any` for a fall-back.

Calling a protocol function on a type with no implementation raises `Protocol.UndefinedError`.

### Protocols in the standard library

| Protocol | Used by | Implement to |
|---|---|---|
| `Enumerable` | `Enum`, `Stream`, `for` | Let a collection be traversed |
| `Collectable` | `Enum.into/2`, `for ... into:` | Let a collection be filled |
| `String.Chars` | `to_string/1`, interpolation | Give a value a text form |
| `Inspect` | `inspect/2`, IEx | Show a value for debugging |
| `List.Chars` | `to_charlist/1` | Give a value a charlist form |
| `JSON.Encoder` | `JSON.encode!/1` | Encode a struct as JSON |

```elixir
defimpl String.Chars, for: Note do
  def to_string(%Note{title: t}), do: "Note: " <> t
end

"#{%Note{title: "Shopping"}}"        # "Note: Shopping"
```

### Deriving

Some protocols can be derived for a struct, using a default implementation:

```elixir
defmodule Point do
  @derive {Inspect, only: [:x]}
  @derive JSON.Encoder
  defstruct [:x, :y]
end
```

### Consolidation

When a project is compiled, `mix` **consolidates** each protocol, so that a call goes straight to the right implementation. In scripts and IEx protocols are not consolidated, which is slower but allows new implementations at any time.

## Behaviours

A behaviour names functions that a module must define, so that other code can call them. It is declared with `@callback`:

```elixir
defmodule Exporter do
  @callback export(note :: Note.t()) :: {:ok, binary()} | {:error, term()}
  @callback extension() :: String.t()
end

defmodule TextExporter do
  @behaviour Exporter

  @impl true
  def export(note), do: {:ok, note.title <> "\n" <> note.text}

  @impl true
  def extension, do: "txt"
end
```

The compiler warns if a callback is missing, or if `@impl true` is on a function that is not a callback. OTP's `GenServer` and `Supervisor` are behaviours of this kind. See [Processes and OTP](../library/09-processes-and-otp.md).

## Choosing

| Need | Use |
|---|---|
| Data with named fields | A struct |
| One operation on many types, some written by others | A protocol |
| Modules that can stand in for each other | A behaviour |

## See also

- [Basic types](02-basic-types.md#structs)
- [Modules and functions](06-modules-and-functions.md)

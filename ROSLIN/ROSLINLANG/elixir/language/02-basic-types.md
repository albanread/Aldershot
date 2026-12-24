# Basic types

Elixir's values are Erlang's terms, with Elixir's names and syntax. Every value is immutable. This chapter describes each type, how it is written, and the functions that test for it.

## The types

| Type | Example | Test |
|---|---|---|
| Integer | `42`, `0xFF` | `is_integer/1` |
| Float | `3.14` | `is_float/1` |
| Atom | `:ok`, `Enum` | `is_atom/1` |
| Boolean | `true`, `false` | `is_boolean/1` |
| `nil` | `nil` | `is_nil/1` |
| String (binary) | `"Grüße"` | `is_binary/1` |
| Bit string | `<<1::1>>` | `is_bitstring/1` |
| List | `[1, 2, 3]` | `is_list/1` |
| Tuple | `{:ok, 1}` | `is_tuple/1` |
| Map | `%{a: 1}` | `is_map/1` |
| Struct | `%URI{}` | `is_struct/1`, `is_struct/2` |
| Function | `fn x -> x end` | `is_function/1`, `is_function/2` |
| Pid, port, reference | `self()`, `make_ref()` | `is_pid/1`, `is_port/1`, `is_reference/1` |

`is_number/1` is true for integers and floats.

## Numbers

Integers have no size limit, and floats are 64-bit IEEE values.

```elixir
7 / 2          # 3.5: / always gives a float
div(7, 2)      # 3
rem(-7, 2)     # -1, with the sign of the dividend
Integer.mod(-7, 2)   # 1, with the sign of the divisor
2 ** 10        # 1024
2.0 ** 0.5     # 1.4142135623730951
```

`1 == 1.0` is `true`, and `1 === 1.0` is `false`. See [Numbers](../library/02-numbers.md).

## Atoms

An atom is a constant whose value is its name. Atoms are kept in a table for the whole emulator and are never freed, so a program should not create atoms from external text without limit. `String.to_existing_atom/1` returns only atoms that already exist.

`true`, `false` and `nil` are the atoms `:true`, `:false` and `:nil`. Module names are atoms too, so `Enum` is `:"Elixir.Enum"`.

## Booleans and truthiness

`and`, `or` and `not` take only booleans. `&&`, `||` and `!` take any value, with `false` and `nil` counting as false and every other value as true.

```elixir
nil || "default"     # "default"
0 && :yes            # :yes: 0 is true
```

## Strings

A string is a UTF-8 binary. Its functions are in the `String` module, which works on graphemes, the units that a reader sees as single characters:

```elixir
String.length("Grüße")       # 5
byte_size("Grüße")           # 7
"Grüße" <> "!"               # "Grüße!"
String.upcase("grüße")       # "GRÜSSE"
```

`String.valid?/1` reports whether a binary is valid UTF-8. See [Strings](../library/03-strings.md).

## Binaries

A binary is a sequence of bytes, written with `<<` and `>>`. Each segment is a value with options after `::`:

```elixir
<<1, 2, 255>>
<<"GIF89a", 0>>
<<640::16-little, 480::16-little>>
<<x::float-32>>
<<header::binary-size(4), rest::binary>> = data
```

| Option | Meaning |
|---|---|
| `integer` (default), `float`, `binary` or `bytes`, `bitstring` or `bits`, `utf8`, `utf16`, `utf32` | The type |
| `size(N)`, or a number alone | The size in units |
| `unit(N)` | The size of a unit in bits |
| `signed`, `unsigned` | For integers |
| `big` (default), `little`, `native` | The byte order |

Options are joined with `-`. In a pattern, a size taken from a variable bound outside the pattern must be pinned, as in `<<x::size(^n)>>`. Elixir 1.20 warns where the pin is missing.

## Lists

A list is linked, so adding an element at the front and removing the front element take constant time, but finding its length traverses the list.

```elixir
list = [1, 2, 3]
[0 | list]           # [0, 1, 2, 3]
list ++ [4]          # [1, 2, 3, 4], which copies list
[1, 2, 3] -- [2]     # [1, 3]
hd(list)             # 1
tl(list)             # [2, 3]
length(list)         # 3
```

`[head | tail]` builds and matches a list by its first element and the rest. See [Lists, tuples and keywords](../library/04-lists-tuples-keywords.md).

## Charlists

A charlist is a list of code points, written `~c"text"`, and is what Erlang calls a string. IEx shows a list of printable codes as a charlist, so `[104, 105]` prints as `~c"hi"`. `to_string/1` and `String.to_charlist/1` convert between the two forms.

## Tuples

A tuple holds a fixed number of values, stored together:

```elixir
t = {:ok, "data", 42}
elem(t, 1)               # "data", counted from 0
put_elem(t, 2, 43)       # {:ok, "data", 43}
tuple_size(t)            # 3
```

By convention a function that can fail returns `{:ok, value}` or `{:error, reason}`.

## Keyword lists

A keyword list is a list of `{atom, value}` pairs, written `[key: value]`. Keys may repeat and keep their order. It is the usual form for options:

```elixir
opts = [timeout: 5000, retries: 3]
Keyword.get(opts, :timeout)     # 5000
opts[:retries]                  # 3
```

## Maps

A map holds keys and values, with any terms as keys:

```elixir
m = %{"name" => "Ada", :born => 1815}
m["name"]                # "Ada"
m[:missing]              # nil
Map.get(m, :born)        # 1815

p = %{name: "Ada", born: 1815}
p.name                   # "Ada": the dot form needs an atom key that is there
%{p | born: 1816}        # updates a key that must be there
Map.put(p, :died, 1852)  # adds a key
```

See [Maps and sets](../library/05-maps-and-sets.md).

## Structs

A struct is a map with a fixed set of atom keys and a name, defined in a module. See [Structs and protocols](07-structs-and-protocols.md).

## Functions

A function is a value:

```elixir
square = fn x -> x * x end
square.(4)                     # 16: a dot calls an anonymous function
Enum.map([1, 2], square)
upcase = &String.upcase/1      # a named function as a value
```

See [Modules and functions](06-modules-and-functions.md#anonymous-functions).

## Pids, ports and references

A **pid** identifies a process, a **port** identifies a link to another program, and a **reference** is a value that is unique in the running system. IEx shows them as `#PID<0.110.0>`, `#Port<0.5>` and `#Reference<0.1.2.3>`.

## Comparing values

`==` compares values, with integers and floats equal if their values are, whereas `===` compares exactly. Any two values can be ordered, first by type:

```
number < atom < reference < function < port < pid < tuple < map < list < bitstring
```

`Enum.sort/1` can therefore sort any list. Structs, such as dates, must be compared with their module's `compare/2`, as in `Date.compare(a, b)`, because their maps compare field by field in key order.

## See also

- [Pattern matching](03-pattern-matching.md)
- [Operators](04-operators.md)

# Comprehensions and sigils

This chapter describes `for`, Elixir's comprehension, and **sigils**, the literals that start with `~`.

## for

`for` builds a collection from **generators**, which take elements from enumerables, and **filters**, which keep only some of them:

```elixir
for n <- 1..10, rem(n, 2) == 0, do: n * n          # [4, 16, 36, 64, 100]
for x <- [1, 2], y <- [:a, :b], do: {x, y}          # [{1, :a}, {1, :b}, {2, :a}, {2, :b}]
for {name, age} <- people, age >= 18, do: name
```

A generator `pattern <- enumerable` takes each element that matches the pattern, and skips the others. Several generators nest, with the last varying fastest. A filter is any expression, and elements for which it is `false` or `nil` are dropped.

### Binaries

`<<pattern <- binary>>` takes parts of a binary:

```elixir
for <<r, g, b <- pixels>>, do: {r, g, b}
for <<c <- "abc">>, into: "", do: <<c + 1>>         # "bcd"
```

### Options

| Option | Meaning |
|---|---|
| `into: collectable` | Collects into a map, a string, a `MapSet`, or any `Collectable`, instead of a list |
| `uniq: true` | Keeps only the first of equal results |
| `reduce: acc` | Folds instead of collecting; each clause is `acc -> new_acc` |

```elixir
for {k, v} <- %{a: 1, b: 2}, into: %{}, do: {k, v * 10}     # %{a: 10, b: 20}

for word <- ~w(a b a c b), reduce: %{} do
  counts -> Map.update(counts, word, 1, &(&1 + 1))
end
# %{"a" => 2, "b" => 2, "c" => 1}
```

`for` is eager. For large or endless sources, `Stream` works lazily. See [Enum and Stream](../library/06-enum-and-stream.md#stream).

## Sigils

A sigil is `~`, a letter, and text between delimiters. The delimiters can be `//`, `||`, `""`, `''`, `()`, `[]`, `{}`, `<>`, or a heredoc's three quotes. Letters after the closing delimiter are modifiers.

| Sigil | Produces |
|---|---|
| `~s"text"` | A string, with escapes and interpolation |
| `~S"text"` | A string, with neither |
| `~c"text"` | A charlist, with escapes and interpolation |
| `~C"text"` | A charlist, with neither |
| `~w(a b c)` | A list of words: `["a", "b", "c"]`; with `a`, atoms; with `c`, charlists |
| `~W(a b c)` | The same, with no escapes or interpolation |
| `~r/pattern/flags` | A regular expression. See [Other modules](../library/10-other-modules.md#regex) |
| `~D[2026-11-22]` | A `Date` |
| `~T[14:05:09]` | A `Time` |
| `~N[2026-11-22 14:05:09]` | A `NaiveDateTime`, with no time zone |
| `~U[2026-11-22 14:05:09Z]` | A `DateTime` in UTC |

```elixir
~w(apple pear plum)a                 # [:apple, :pear, :plum]
~r/^\d{4}-\d{2}-\d{2}$/ |> Regex.match?("2026-11-22")   # true
Date.diff(~D[2027-01-01], ~D[2026-11-22])               # 40
~S(no #{interpolation} here)         # "no \#{interpolation} here"
```

### Sigils of your own

A function `sigil_x/2` in a module defines `~x`, for a lower-case letter, and `sigil_ABC/2` defines `~ABC`, for upper-case names of any length. It takes the text and the modifiers:

```elixir
defmodule MySigils do
  def sigil_p(text, _modifiers), do: Path.split(text)
end

import MySigils
~p"/home/Documents/notes.txt"        # ["/", "home", "Documents", "notes.txt"]
```

## See also

- [Enum and Stream](../library/06-enum-and-stream.md)
- [Syntax and literals](01-syntax-and-literals.md)

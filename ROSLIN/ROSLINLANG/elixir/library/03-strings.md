# Strings

An Elixir string is a UTF-8 binary. The `String` module works on its **graphemes**, which are what a reader sees as single characters, and on its code points. `Kernel`'s `byte_size/1` and the `:binary` module work on its bytes. This chapter lists `String`'s functions, and those for charlists.

## Size and tests

| Function | Returns |
|---|---|
| `String.length(s)` | The number of graphemes; scans the string |
| `byte_size(s)` | The number of bytes; in constant time |
| `String.valid?(s)` | Whether it is valid UTF-8 |
| `String.printable?(s)` | Whether every character can be printed |
| `String.contains?(s, pattern)` | Whether it contains a pattern, or any of a list |
| `String.starts_with?(s, prefix)`, `String.ends_with?(s, suffix)` | Whether it starts with the prefix, or ends with the suffix |
| `s =~ pattern` | Whether it contains a string, or matches a regular expression |

## Case

| Function | Returns |
|---|---|
| `String.upcase(s)`, `String.downcase(s)` | In upper or lower case, by Unicode's rules |
| `String.capitalize(s)` | With the first grapheme in upper case, the rest lower |
| `String.downcase(s, :ascii)` | Only ASCII letters changed |

## Taking parts

| Function | Returns |
|---|---|
| `String.at(s, i)` | The grapheme at `i`, or `nil` |
| `String.first(s)`, `String.last(s)` | The first or last grapheme |
| `String.slice(s, range)`, `String.slice(s, start, len)` | Part of it, by graphemes; a negative index counts from the end |
| `String.split_at(s, i)` | The two parts at `i` |
| `String.graphemes(s)`, `String.codepoints(s)` | Its graphemes, or code points, as strings |
| `String.next_grapheme(s)` | `{first, rest}` or `nil` |

```elixir
String.slice("Hello, world", 7..11)     # "world"
String.at("Grüße", 2)                   # "ü"
String.slice("ROSLIN", -3..-1//1)       # "LIN"
```

## Splitting and joining

| Function | Returns |
|---|---|
| `String.split(s)` | Its words, split at white space |
| `String.split(s, pattern, opts)` | Split at a string, list of strings or regular expression; `trim: true` drops empty parts, `parts: n` limits them |
| `String.splitter(s, pattern)` | The parts, lazily |
| `Enum.join(list, sep)` | Strings joined |
| `s1 <> s2` | Two joined |
| `String.duplicate(s, n)` | n copies |

```elixir
String.split("a,b,,c", ",")                 # ["a", "b", "", "c"]
String.split("a,b,,c", ",", trim: true)     # ["a", "b", "c"]
String.split("key=value=x", "=", parts: 2)  # ["key", "value=x"]
```

## Changing

| Function | Returns |
|---|---|
| `String.replace(s, pattern, replacement, opts)` | Every match replaced, or only the first with `global: false` |
| `String.trim(s)`, `String.trim_leading(s)`, `String.trim_trailing(s)` | Without white space, or the given characters |
| `String.pad_leading(s, n, pad \\ " ")`, `String.pad_trailing(s, n, pad \\ " ")` | Padded to `n` graphemes |
| `String.reverse(s)` | Its graphemes reversed |
| `String.normalize(s, form)` | In Unicode form `:nfc`, `:nfd`, `:nfkc` or `:nfkd` |

```elixir
String.pad_leading("7", 3, "0")             # "007"
String.replace("a-b-c", "-", "+")           # "a+b+c"
```

## Converting

| Function | Returns |
|---|---|
| `String.to_integer(s)`, `String.to_float(s)` | A number, or `ArgumentError` |
| `String.to_atom(s)`, `String.to_existing_atom(s)` | An atom; the second returns only an atom that already exists |
| `String.to_charlist(s)` | A charlist |
| `to_string(v)` | Text from any value with `String.Chars` |
| `inspect(v)` | Debugging text from any value |

## Interpolation and formatting

`"#{expr}"` inserts a value into a string using `to_string/1`. For numbers in a fixed form, use `Integer.to_string/2`, `Float.round/2`, `String.pad_leading/3`, or Erlang's `:io_lib.format/2`:

```elixir
:io_lib.format("~8.2f|~-6s|", [3.14159, "ab"]) |> IO.iodata_to_binary()
# "    3.14|ab    |"
```

## IO data

An **iodata** is a nested list of binaries and bytes, which output functions write as if it were joined. Building text as iodata and writing it in one call avoids copying:

```elixir
line = [name, ": ", Integer.to_string(count), ?\n]
IO.write(line)
IO.iodata_to_binary(line)
IO.iodata_length(line)
IO.iodata_empty?(line)            # new in 1.20
```

## Charlists

A charlist is a list of code points, written `~c"text"`. Erlang's functions that take strings take charlists. `List.to_string/1` and `String.to_charlist/1` convert between the two, and `to_charlist/1` converts any value.

## Binaries as bytes

`:binary.split/3`, `:binary.match/2`, `:binary.part/3` and `:binary.copy/1` work on bytes, as do binary patterns. For example, `<<first, rest::binary>> = s` takes the first byte. `Base.encode16/1` and `Base.decode64/1` encode bytes. See [Other modules](10-other-modules.md#base).

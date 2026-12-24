# String

The module `gleam/string` contains the functions for text. A Gleam `String` is UTF-8, and most of these functions work on **graphemes**. A grapheme is what a reader sees as one character, and may be several code points, such as a letter with a combining accent. `<>` joins two strings, as [Expressions and operators](../language/03-expressions-and-operators.md#strings) describes.

## Size and tests

| Function | Returns |
|---|---|
| `length(string: String) -> Int` | The number of graphemes, found by walking the whole string |
| `byte_size(string: String) -> Int` | The number of UTF-8 bytes, in constant time |
| `is_empty(str: String) -> Bool` | Whether it is `""` |
| `contains(does haystack: String, contain needle: String) -> Bool` | Whether `needle` is in it |
| `starts_with(string: String, prefix: String) -> Bool` | Whether it begins with `prefix` |
| `ends_with(string: String, suffix: String) -> Bool` | Whether it ends with `suffix` |
| `compare(a: String, b: String) -> Order` | Their order, grapheme by grapheme |

```gleam
string.length("Grüße")             // 5
string.byte_size("Grüße")          // 7
string.contains("roslin", "lin")   // True
```

## Case

| Function | Returns |
|---|---|
| `lowercase(string: String) -> String` | In lower case |
| `uppercase(string: String) -> String` | In upper case |
| `capitalise(string: String) -> String` | With its first grapheme in upper case and the rest in lower |

## Taking parts

| Function | Returns |
|---|---|
| `slice(from string: String, at_index idx: Int, length len: Int) -> String` | `len` graphemes from `idx`; a negative `idx` counts from the end |
| `drop_start(from string: String, up_to num_graphemes: Int) -> String` | Without its first N graphemes |
| `drop_end(from string: String, up_to num_graphemes: Int) -> String` | Without its last N |
| `crop(from string: String, before substring: String) -> String` | From the first `substring` on, or the whole string if it is not present |
| `first(string: String) -> Result(String, Nil)`, `last(string)` | Its first or last grapheme |
| `pop_grapheme(string: String) -> Result(#(String, String), Nil)` | Its first grapheme and the rest |
| `remove_prefix(from string: String, matching prefix: String) -> String` | Without `prefix`, if it starts with it |
| `remove_suffix(from string: String, matching suffix: String) -> String` | Without `suffix`, if it ends with it |

```gleam
string.slice("Hello, world", at_index: 7, length: 5)   // "world"
string.drop_start("ROSLIN", up_to: 3)                   // "LIN"
string.pop_grapheme("abc")                              // Ok(#("a", "bc"))
```

To take a string apart at its start, a pattern is faster than these functions: `case s { "#" <> rest -> ... }`.

## Splitting and joining

| Function | Returns |
|---|---|
| `split(x: String, on substring: String) -> List(String)` | The parts between each `substring` |
| `split_once(string: String, on substring: String) -> Result(#(String, String), Nil)` | The parts before and after the first |
| `join(strings: List(String), with separator: String) -> String` | The strings with `separator` between |
| `concat(strings: List(String)) -> String` | The strings joined |
| `append(to first: String, suffix second: String) -> String` | As `<>` |
| `repeat(string: String, times times: Int) -> String` | N copies |
| `to_graphemes(string: String) -> List(String)` | Each grapheme |

```gleam
string.split("a,b,,c", on: ",")          // ["a", "b", "", "c"]
string.split_once("key=value", on: "=")  // Ok(#("key", "value"))
string.join(["a", "b", "c"], with: ", ") // "a, b, c"
```

## Changing

| Function | Returns |
|---|---|
| `replace(in string: String, each pattern: String, with substitute: String) -> String` | Every `pattern` replaced |
| `reverse(string: String) -> String` | Its graphemes in reverse |
| `trim(string)`, `trim_start(string)`, `trim_end(string)` | Without white space at both ends, the start or the end |
| `pad_start(string: String, to desired_length: Int, with pad_string: String) -> String` | Padded at the start to a length in graphemes |
| `pad_end(string: String, to desired_length: Int, with pad_string: String) -> String` | Padded at the end |

```gleam
string.pad_start("7", to: 3, with: "0")     // "007"
string.trim("  hello\n")                    // "hello"
```

## Code points

| Function | Returns |
|---|---|
| `to_utf_codepoints(string: String) -> List(UtfCodepoint)` | Its code points |
| `from_utf_codepoints(utf_codepoints: List(UtfCodepoint)) -> String` | A string from code points |
| `utf_codepoint(value: Int) -> Result(UtfCodepoint, Nil)` | The code point for an Int, if valid |
| `utf_codepoint_to_int(cp: UtfCodepoint) -> Int` | Its number |

## Other

| Function | Returns |
|---|---|
| `inspect(term: anything) -> String` | Any value as it would be written in Gleam source, for debugging |
| `to_option(string: String) -> Option(String)` | `None` for `""`, otherwise `Some` |

```gleam
string.inspect(#(1, "a", [True]))     // "#(1, \"a\", [True])"
```

## Numbers and text

`int.to_string`, `int.parse`, `float.to_string` and `float.parse` convert between numbers and text. See [Int and Float](02-int-and-float.md).

## Regular expressions

`gleam_stdlib` has no regular expressions. The package `gleam_regexp` from Hex provides them. Alternatively, Erlang's `re` can be reached through an external function in the program's own Erlang module.

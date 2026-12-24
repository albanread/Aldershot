# Syntax and literals

This chapter describes how Elixir source is written: its character set, comments, names, the forms of literal values, and the shape of calls and blocks.

## Source files

Elixir source is UTF-8 text. A file that is compiled into a project is named `NAME.ex`, and a script, run without being compiled to a file, is named `NAME.exs`. Both have the RISC OS type &A68 on ROSLIN. From Elixir 1.20, a carriage return on its own, without a line feed after it, is rejected inside strings and comments.

Expressions are separated by line ends or by `;`. An expression can continue over several lines where it is clearly incomplete, such as after an operator or an open bracket.

## Comments

`#` starts a comment, which runs to the end of the line. Documentation is not written in comments but in the attributes `@moduledoc` and `@doc`. See [Modules and functions](06-modules-and-functions.md#documentation).

## Names

| Kind | Form | Examples |
|---|---|---|
| Variables and functions | Start with a lower-case letter or `_`, then letters, digits and `_`; may end in `?` or `!` | `total`, `valid?`, `read!`, `_unused` |
| Module names (aliases) | Start with an upper-case letter, then letters, digits and `_`; parts joined by `.` | `Enum`, `MyApp.Store` |
| Atoms | `:` then a name, or a quoted string | `:ok`, `:error`, `:"with space"` |

By convention a function whose name ends in `?` returns a boolean, and one ending in `!` raises an exception where its plain form returns an error tuple. For example, `File.read/1` returns `{:ok, text}` or `{:error, reason}`, while `File.read!/1` returns the text or raises.

A variable whose name starts with `_` causes no warning when it is unused. `_` alone matches anything and binds nothing.

A module name such as `Enum` is an atom, `:"Elixir.Enum"`. An Erlang module is named by its plain atom, such as `:lists`, `:math` or `:gen_tcp`.

## Numbers

```elixir
42
-7
1_000_000
0b1010          # 10
0o777           # 511
0xFF            # 255
3.14
1.0e-10
?a              # 97, the code point of a
```

Integers have no size limit. A float needs a digit on each side of its point, as in `1.0`, so `1.` is not a float.

## Atoms and booleans

`:ok`, `:error` and the like are atoms. `true`, `false` and `nil` are atoms too, written without the colon.

## Strings

A string in double quotes is UTF-8 binary text, and may contain interpolations and escapes:

```elixir
"Hello, #{name}!"
"a tab\there and a line end\n"
"Grüße"
```

`#{...}` inserts the value of any expression into the string, converted by the `String.Chars` protocol.

| Escape | Meaning |
|---|---|
| `\"`, `\\`, `\#` | A quote, a backslash, a `#` |
| `\n`, `\r`, `\t` | Line feed, carriage return, tab |
| `\a`, `\b`, `\d`, `\e`, `\f`, `\s`, `\v`, `\0` | Bell, backspace, delete, escape, form feed, space, vertical tab, zero |
| `\xHH` | A byte in hexadecimal |
| `\uHHHH`, `\u{H...}` | A Unicode code point |

### Heredocs

Three double quotes start a string over several lines. Its indentation is that of the closing quotes:

```elixir
help = """
Usage: report FILE
  Prints a summary of FILE.
"""
```

### Charlists

Text in single quotes is a **charlist**, a list of code points, as an Erlang string is. It is written in new code as `~c"..."`. Charlists are needed mainly for Erlang functions that take strings:

```elixir
~c"hello"       # the same as [104, 101, 108, 108, 111]
:string.uppercase(~c"abc")
```

## Lists, tuples, maps and keyword lists

```elixir
[1, 2, 3]                       # a list
{:ok, 42}                       # a tuple
%{"name" => "Ada", "born" => 1815}   # a map with any keys
%{name: "Ada", born: 1815}      # a map with atom keys
[name: "Ada", born: 1815]       # a keyword list: [{:name, "Ada"}, {:born, 1815}]
```

A keyword list is a list of two-element tuples whose first elements are atoms. The `key: value` form is short for `{:key, value}` in a list, and for `:key => value` in a map.

## Ranges

```elixir
1..10           # 1 to 10
1..10//2        # 1, 3, 5, 7, 9
10..1//-1       # counting down
```

## Binaries and bit strings

`<<...>>` creates a binary: `<<1, 2, 3>>`, `<<"text", 0>>`, `<<x::16-little>>`. See [Basic types](02-basic-types.md#binaries).

## Sigils

`~` and a letter make a literal of a special kind: `~r/regex/`, `~w(a list of words)`, `~D[2026-11-22]`. See [Comprehensions and sigils](10-comprehensions-and-sigils.md#sigils).

## Calls

```elixir
String.upcase("abc")
String.upcase "abc"             # parentheses may be left out
IO.puts("total: #{n}")
Enum.map(list, fn x -> x * 2 end)
```

Parentheses may be omitted from a call with arguments where the meaning is clear, and usually are for macros such as `def` and `if`. A call with no arguments keeps its parentheses, as in `self()` and `node()`.

A keyword list as the last argument may omit its brackets:

```elixir
String.split("a b c", " ", trim: true)    # String.split("a b c", " ", [trim: true])
```

## do-blocks

`do ... end` is short for a keyword argument `do:`. These are the same:

```elixir
if x > 0 do
  :positive
else
  :not_positive
end

if(x > 0, do: :positive, else: :not_positive)
```

Every construct that takes a block, `def`, `defmodule`, `case`, `if`, `for` and the rest, is a call with a `do:` argument. This is why macros can define new constructs that look the same.

## The shape of the whole

Everything in Elixir is an expression and has a value. A module, a function definition and a `case` all return values. There are no statements.

## See also

- [Basic types](02-basic-types.md)
- [Operators](04-operators.md)

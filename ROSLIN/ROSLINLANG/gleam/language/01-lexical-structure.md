# Lexical structure

This chapter describes how the Gleam compiler reads source text: the character set, comments, names, literals, keywords and punctuation.

## Source files

A Gleam source file is UTF-8 text with a name that ends in `.gleam`. Its path below `src`, `test` or `dev` gives its module's name, so `src/notes/store.gleam` is the module `notes/store`. A file is a sequence of **definitions**: imports, types, constants and functions, in any order. A definition can use another that comes later in the file.

Spaces, tabs and line ends separate tokens. Line ends have no special meaning. There are no statement terminators, and an expression can run over several lines. `gleam format` formats a file in the standard way.

## Comments

| Comment | Meaning |
|---|---|
| `// text` | An ordinary comment, to the end of the line |
| `/// text` | Documentation for the definition that follows it |
| `//// text` | Documentation for the whole module, at the top of the file |

```gleam
//// Areas of plane shapes.

/// The area of a circle of radius r.
pub fn circle_area(r: Float) -> Float {
  // π r²
  3.14159 *. r *. r
}
```

Documentation comments are Markdown, and `gleam docs build` and the language server show them.

## Names

| Kind | Form | Examples |
|---|---|---|
| Variables, functions, constants, labels, module names, type variables | `snake_case`: a lower-case letter, then lower-case letters, digits and `_` | `total`, `area_of`, `max_size`, `a` |
| Types and constructors | `UpperCamelCase`: an upper-case letter, then letters and digits | `Shape`, `Circle`, `HttpRequest` |
| Discarded names | `_` alone, or `_` followed by a `snake_case` name | `_`, `_unused` |

A name starting with `_` binds nothing in a pattern and can be used any number of times. The compiler warns about a variable that is bound and never used. Give it a `_` prefix to show that this is intended.

A module's path is its names joined by `/`: `gleam/list`, `notes/store`. In code, a module is referred to by its last part, `list` or `store`, unless it is imported under another name.

## Integers

```gleam
42
-7
1_000_000
0b1010      // 10
0o777       // 511
0xFF        // 255
```

`_` can be placed between digits for readability. On the Erlang target an integer has no size limit.

## Floats

```gleam
3.14
-0.5
1.0e10
6.022e23
1_000.0
```

A float has a decimal point, and may have an exponent. On the Erlang target a float is a 64-bit IEEE value, and there are no infinities or NaN values.

## Strings

A string is text in double quotes. It may run over several lines, in which case it contains the line ends:

```gleam
"Hello, world!"
"Grüße"
"two
lines"
```

| Escape | Meaning |
|---|---|
| `\"` | A double quote |
| `\\` | A backslash |
| `\n` | Line feed |
| `\r` | Carriage return |
| `\t` | Tab |
| `\f` | Form feed |
| `\u{H}` | The Unicode character with hexadecimal code H, one to six digits: `\u{1F600}` |

There is no character type and no single-quoted string. A string is UTF-8 text, described in [Values and types](02-values-and-types.md#string).

## Bit arrays

`<<` and `>>` enclose a bit array, binary data made of segments: `<<1, 2, 3>>`, `<<"text":utf8>>`. See [Bit arrays](11-bit-arrays.md).

## Keywords

These words are reserved:

```
as  assert  case  const  echo  fn  if  import  let  opaque  panic  pub  todo  type  use
```

These are reserved for possible future use, and cannot be used as names either:

```
auto  delegate  derive  else  implement  macro  test
```

`True`, `False` and `Nil` are not keywords. They are the constructors of the built-in types `Bool` and `Nil`.

## Punctuation and operators

| Token | Use |
|---|---|
| `(` `)` | Calls, parameters, grouping |
| `{` `}` | Blocks, function bodies, custom type definitions, `case` |
| `[` `]` | Lists |
| `#(` `)` | Tuples |
| `<<` `>>` | Bit arrays |
| `,` | Separates arguments, elements and fields |
| `.` | Field access, tuple index, module access |
| `..` | The rest of a list, and record update |
| `:` | Type annotations, labels, bit array segment options |
| `->` | A function's return type, a `case` clause |
| `<-` | `use` |
| `=` | `let`, `const` |
| `\|` | Alternative patterns in `case` |
| `@` | An attribute, such as `@external` |
| `_` | A discard; a hole in a function capture |
| `+` `-` `*` `/` `%` | Int arithmetic |
| `+.` `-.` `*.` `/.` | Float arithmetic |
| `<` `>` `<=` `>=` | Int comparison |
| `<.` `>.` `<=.` `>=.` | Float comparison |
| `==` `!=` | Equality, for any type |
| `&&` `\|\|` `!` | Bool and, or, not |
| `<>` | String concatenation |
| `\|>` | The pipe |

[Expressions and operators](03-expressions-and-operators.md#precedence) gives their precedence.

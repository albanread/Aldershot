# Lexical structure

This chapter describes how the Erlang compiler divides source text into tokens: the character set, comments, names, the forms of literal values, and the punctuation that separates the parts of a program.

## Source files

An Erlang source file is text in UTF-8, the default since OTP 17. A comment on the first or second line of the form `%% -*- coding: latin-1 -*-` declares that the file is in Latin-1 instead. A module's source file is named after the module, `NAME.erl`. A file of declarations to be included in others is named `NAME.hrl`.

A file is a sequence of **forms**. Each form is an attribute, such as `-module(geometry).`, or a function declaration, and each ends with a full stop followed by white space or a comment.

## White space and comments

Spaces, tabs, line ends and form feeds separate tokens and are otherwise ignored. Line ends have no other meaning.

A comment starts with `%` and runs to the end of the line. By custom, a comment beside code has one `%`, a comment on its own line within a function has two, and a comment before a function or at the head of a module has three:

```erlang
%%% geometry: areas and perimeters.

%% The area of a shape.
area({square, S}) -> S * S.   % a square
```

A documentation attribute, `-doc` or `-moduledoc`, contains text that tools read. See [Functions and modules](05-functions-and-modules.md#documentation).

## Variables

A variable name starts with a capital letter or `_`, and continues with letters, digits, `_` and `@`:

```erlang
X  Total  Count2  _Ignored  _
```

A variable can be bound only once in a function clause. A name that starts with `_` is a variable that the compiler does not warn about when it is unused. `_` alone is the **anonymous variable**, which matches anything, binds nothing and can appear many times in one pattern.

## Atoms

An atom is a named constant. An unquoted atom starts with a lower-case letter and continues with letters, digits, `_` and `@`:

```erlang
ok  error  point  file_not_found  node@host
```

Any other atom is written in single quotes. A quoted atom can contain any characters, using the string escapes described below:

```erlang
'Hello world'  'end'  'with space'  ''
```

A reserved word, such as `end`, `case` or `maybe`, can be an atom only in quotes. [Reserved words and operators](../appendix/04-reserved-words-and-operators.md) lists them. An atom can be at most 255 characters long.

## Numbers

### Integers

| Form | Example | Value |
|---|---|---|
| Decimal | `42`, `-7` | 42, minus 7 |
| With separators | `1_000_000` | 1000000 |
| A base from 2 to 36 | `16#FF`, `2#1010`, `36#Z` | 255, 10, 35 |
| A character's code | `$a`, `$\n`, `$\s` | 97, 10, 32 |

An integer has no size limit. The `_` separator can appear between digits in any base.

### Floats

A float has a decimal point with a digit on each side, and an optional exponent:

```erlang
3.14  -0.5  1.0e10  6.022e23  2.5E-3  1_000.0
```

`1.` and `.5` are not floats. A float can also be written in a base, as `16#1.8#e0`. Floats are 64-bit IEEE 754 values. Erlang has no infinity or NaN values, so an operation that would produce one raises a `badarith` error.

`0.0` and `-0.0` are different terms. They compare equal with `==` but not with `=:=`, and they do not match each other in a pattern.

## Characters and strings

`$c` is the integer code of the character `c`. A string, in double quotes, is a list of character codes:

```erlang
"hello"        % the same as [104,101,108,108,111]
"two\nlines"
"Grüße"        % [71,114,252,223,101]
```

Two strings next to each other are joined at compile time, so `"abc" "def"` is `"abcdef"`.

### Escape sequences

In strings, quoted atoms and character literals, `\` starts an escape:

| Escape | Meaning |
|---|---|
| `\b` | Backspace, 8 |
| `\d` | Delete, 127 |
| `\e` | Escape, 27 |
| `\f` | Form feed, 12 |
| `\n` | Line feed, 10 |
| `\r` | Carriage return, 13 |
| `\s` | Space, 32 |
| `\t` | Tab, 9 |
| `\v` | Vertical tab, 11 |
| `\'`, `\"`, `\\` | The quote characters and the backslash |
| `\NNN` | The character with octal code NNN, one to three digits |
| `\xHH` | The character with hexadecimal code HH |
| `\x{H...}` | The character with any hexadecimal code |
| `\^a` to `\^z` | Ctrl-A to Ctrl-Z, 1 to 26 |

### Triple-quoted strings

A string can also be written between lines of three double quotes. Its text is the lines between, with the indentation of the closing line removed from each, and no escapes are read:

```erlang
Help = """
    Usage: report FILE
      Prints a summary of FILE.
    """.
```

The value is `"Usage: report FILE\n  Prints a summary of FILE."`. Four or more quotes allow a line of three inside the string.

### Sigils

A sigil is a letter before a string that specifies how it is read:

| Sigil | Result |
|---|---|
| `~b"text"` | A UTF-8 binary, with escapes read |
| `~"text"` | The same as `~b`, or before a triple-quoted string the same as `~B` |
| `~B"text"` | A UTF-8 binary, with no escapes read |
| `~s"text"` | A string, with escapes read |
| `~S"text"` | A string, with no escapes read |

The delimiters can be `"`, `'`, `(`, `[`, `{`, `<`, `/`, `|`, `` ` ``, `#`, or a triple-quoted string. `~"Grüße"` is the binary `<<"Grüße"/utf8>>`.

## Separators and operators

| Token | Use |
|---|---|
| `.` | Ends a form, and a shell expression |
| `,` | Separates expressions in a sequence, arguments, and elements |
| `;` | Separates clauses, and guard alternatives |
| `->` | Separates a clause's head from its body |
| `( )`, `[ ]`, `{ }`, `<< >>` | Group expressions; lists; tuples; binaries |
| `#{ }`, `#Name{ }` | Maps; records |
| `\|`, `\|\|` | The tail of a list; the generators of a comprehension |
| `<-`, `<=`, `<:-`, `<:=` | Generators in comprehensions |
| `=`, `:=`, `=>` | The match operator; map fields to update and to set |
| `?=` | The conditional match of `maybe` |
| `:` | Separates a module from a function in a call |
| `?` | Uses a macro |
| `!` | Sends a message |
| `fun`, `/` | A fun of a named function, such as `fun lists:sum/1` |

[Expressions](04-expressions.md#operator-precedence) lists the arithmetic, comparison and logical operators and their precedence.

## Preprocessor tokens

Before compiling, the preprocessor reads attributes such as `-define`, `-include` and `-ifdef`, and replaces each `?NAME` with its macro's text. [Records and the preprocessor](09-records-and-macros.md) describes it.

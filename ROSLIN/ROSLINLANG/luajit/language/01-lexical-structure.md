# Lexical structure

This chapter describes how LuaJIT reads the text of a program: the characters it accepts, names, keywords, comments, numbers and strings. The text of a program is called a chunk. A chunk can be a file, a string given to `load`, or a line typed at the prompt.

## Source text

A chunk is a sequence of bytes. LuaJIT reads it with these rules:

- Spaces, tabs, form feeds, vertical tabs and line ends separate tokens and are otherwise ignored.
- A line ends at a line feed (10), a carriage return (13), or either pair of the two. Line numbers in error messages count these line ends.
- Bytes from 128 to 255 are accepted in names and strings, so text in UTF-8 can be used in both. LuaJIT does not check that the bytes form valid UTF-8.
- A UTF-8 byte order mark (the bytes &EF &BB &BF) at the very start of a chunk is skipped.
- When a file is loaded, a first line that starts with `#` is skipped. This lets a file start with a Unix `#!` line.

Case is significant everywhere, so `print`, `Print` and `PRINT` are three different names.

## Names

A name, also called an identifier, is a letter or underscore followed by any number of letters, digits and underscores. Any byte from 128 to 255 counts as a letter.

```lua
local count, _private, Name2, café = 1, 2, 3, 4
```

By convention, names that start with an underscore followed by capital letters, such as `_G` and `_VERSION`, are used by Lua itself.

## Keywords

These words are reserved and cannot be used as names:

| | | | | |
|---|---|---|---|---|
| `and` | `break` | `do` | `else` | `elseif` |
| `end` | `false` | `for` | `function` | `if` |
| `in` | `local` | `nil` | `not` | `or` |
| `repeat` | `return` | `then` | `true` | `until` |
| `while` | | | | |

Three more words are soft keywords. Each is a keyword only where its statement can start, and an ordinary name everywhere else:

| Word | It is a keyword when | Statement |
|---|---|---|
| `goto` | it starts a statement and a name follows it | [goto](06-statements.md#goto) |
| `continue` | it starts a statement and the block ends immediately after it | [continue](06-statements.md#continue) |
| `const` | it starts a statement and a name or `function` follows it | [const](06-statements.md#const) |

```lua
local continue = 3       -- a variable called continue
const LIMIT = 10         -- a constant
```

The [keyword table](../appendix/04-keywords-and-tokens.md) lists every token.

## Comments

A comment starts with `--` anywhere outside a string.

- A short comment runs to the end of the line.
- A long comment starts with `--` followed by a long bracket, such as `--[[` or `--[==[`, and runs to the matching closing bracket. It may span many lines.

```lua
-- a short comment
local x = 1  -- after a statement
--[[ a long comment
     over two lines ]]
--[==[ a long comment that can hold ]] inside ]==]
```

An unfinished long comment causes the error `unfinished long comment`.

## Numbers

A number literal is a decimal or hexadecimal number. Every number literal has a double-precision floating-point value, unless it has one of the suffixes for 64-bit integers or imaginary numbers.

| Form | Examples | Value |
|---|---|---|
| Decimal integer | `42`, `007` | 42, 7 |
| Decimal with a fraction or exponent | `3.14`, `.5`, `5.`, `1e10`, `2.5E-3` | as written |
| Hexadecimal | `0xFF`, `0X1a` | 255, 26 |
| Hexadecimal with a fraction or binary exponent | `0x1p4`, `0x.8`, `0x1.8P1` | 16, 0.5, 3 |
| Binary | `0b101`, `0B1111` | 5, 15 |
| With underscores | `1_000_000`, `0xFF_FF`, `0b1111_0000` | 1000000, 65535, 240 |
| Signed 64-bit integer | `42LL`, `0x7fLL` | an `int64_t` [cdata](02-types-and-values.md#cdata) |
| Unsigned 64-bit integer | `42ULL`, `0xffULL` | a `uint64_t` cdata |
| Imaginary | `12i`, `1.5I` | a `complex` cdata |

Underscores may appear anywhere after the first digit and are ignored. A minus sign is not part of a literal, so `-5` is the operator `-` applied to `5`.

A malformed literal, such as `0b102` or `3x`, causes the error `malformed number near '0b102'`.

```lua
print(0x10, 0b11, 1_000, 1e3, 0x1p-1)   --> 16  3  1000  1000  0.5
print(1LL << 40)                         --> 1099511627776LL
```

## Strings

A string literal is text between double quotes `"..."` or single quotes `'...'`, or between long brackets. A string can contain any byte, including zero bytes.

### Escape sequences

Inside quotes, a backslash starts an escape sequence:

| Escape | Byte |
|---|---|
| `\a` | 7, bell |
| `\b` | 8, backspace |
| `\f` | 12, form feed |
| `\n` | 10, line feed |
| `\r` | 13, carriage return |
| `\t` | 9, tab |
| `\v` | 11, vertical tab |
| `\\` | 92, backslash |
| `\"` | 34, double quote |
| `\'` | 39, single quote |
| `\` and a line end | a line feed, so the string continues on the next line |
| `\ddd` | the byte with decimal value `ddd`, one to three digits, at most 255 |
| `\xXX` | the byte with hexadecimal value `XX`, exactly two digits |
| `\u{XXX}` | the UTF-8 encoding of the code point `XXX`, in hexadecimal, which must be at most &10FFFF and not a surrogate from &D800 to &DFFF |
| `\z` | skips the spaces and line ends that follow, so a long string can be split over lines |

Any other character after a backslash causes the error `invalid escape sequence`. A quoted string that reaches the end of the line or of the chunk causes the error `unfinished string`.

```lua
print("tab\there", 'it\'s', "\65\066\x43", "\u{263A}")
print("one \z
       line")                 --> one line
```

### Long strings

A long bracket is `[` followed by any number of `=` signs and another `[`. The string runs to the next `]` with the same number of `=` signs and another `]`. Nothing inside a long string is an escape, and it may span lines. A line end immediately after the opening bracket is discarded.

```lua
local text = [[
first line
second line]]
local code = [==[ a ]] b ]==]
```

An opening bracket with a wrong form, such as `[=` followed by something other than `[` or `=`, causes the error `invalid long string delimiter`.

## Other tokens

These tokens are operators and punctuation:

```text
+    -    *    /    %    ^    #
&    |    ~    <<   >>   ~>>
==   ~=   !=   <=   >=   <    >    =
+=   -=   *=   /=   %=   &=   |=   ~=   <<=  >>=  ~>>=  ..=
!    &&   ||   ?    ??   ?.   ->
(    )    {    }    [    ]    ::
;    :    ,    .    ..   ...
```

`~=` is both the "not equal" operator in an expression and the "exclusive or" compound assignment in a statement. The [operators chapter](05-operators.md) describes each operator, and the [statements chapter](06-statements.md#compound-assignment) the compound assignments.

## Semicolons

A semicolon may follow any statement. It is never needed, because Lua can always tell where one statement ends and the next begins. Two semicolons in a row, or a semicolon on its own, are a syntax error.

See also: [keywords and tokens](../appendix/04-keywords-and-tokens.md), [the character set](../appendix/05-character-set.md).

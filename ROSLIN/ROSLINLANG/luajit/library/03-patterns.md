# String patterns

`string.find`, `string.match`, `string.gmatch` and `string.gsub` search with patterns. A Lua pattern is a small language for describing text. It is simpler than a regular expression, because it has no alternation (`a|b`) and its repetition applies only to single character classes. This chapter describes the whole syntax.

## Character classes

A character class matches one byte from a set.

| Class | Matches |
|---|---|
| `x` | The byte `x` itself, when `x` is not one of the magic characters `^$()%.[]*+-?` |
| `.` | Any byte |
| `%a` | A letter, A to Z or a to z |
| `%c` | A control character, 0 to 31 and 127 |
| `%d` | A digit, 0 to 9 |
| `%g` | A printable character other than space, 33 to 126 |
| `%l` | A lower-case letter |
| `%p` | A punctuation character: a printable character that is neither a letter, a digit nor a space |
| `%s` | A space character: space, tab, line feed, vertical tab, form feed or carriage return |
| `%u` | An upper-case letter |
| `%w` | A letter or a digit |
| `%x` | A hexadecimal digit, 0 to 9, A to F or a to f |
| `%z` | The zero byte. A pattern can also contain `\0` directly. |
| `%X` | When `X` is not a letter or digit, the byte `X` itself. `%%` is `%`, `%.` is `.`, `%[` is `[`. |
| `[set]` | Any byte in the set. See [sets](#sets). |
| `[^set]` | Any byte not in the set. |

An upper-case class letter is the complement of the lower-case one. For example, `%S` is any byte that is not a space, and `%D` is any byte that is not a digit.

The classes cover ASCII only. Bytes from 128 to 255, which include the bytes of UTF-8 characters, belong to none of the letter, digit, space or punctuation classes. They match `.` and the complements such as `%A`.

### Sets

A set, written between `[` and `]`, can contain:

- single bytes, such as `[aeiou]`;
- ranges, written with `-`, such as `[a-z]` or `[0-9A-F]`;
- classes, such as `[%a_]` for a letter or underscore.

A `^` immediately after `[` selects the complement. To include `]`, put it first or write `%]`. To include `-`, put it first or last, or write `%-`.

```lua
print(("x = 42;"):match("[%d]+"))       --> 42
print(("hello"):gsub("[aeiou]", "*"))   --> h*ll*  2
print(("a-b_c"):match("[%w_%-]+"))      --> a-b_c
```

## Pattern items

A pattern item is a character class, optionally followed by a repetition mark:

| Item | Matches |
|---|---|
| `c` | Exactly one byte of class `c` |
| `c*` | Zero or more, as many as possible |
| `c+` | One or more, as many as possible |
| `c-` | Zero or more, as few as possible |
| `c?` | Zero or one |
| `%n` | The text of capture `n`, for `n` from 1 to 9. For example, `"(%a)%1"` matches a doubled letter |
| `%bxy` | A balanced run from `x` to `y`. For example, `%b()` matches `(a(b)c)` with its inner brackets |
| `%f[set]` | A frontier, which is an empty match at a place where the byte before is not in `set` and the byte after is. The start and end of the subject count as the zero byte. |

```lua
print(("<<a>>"):match("<(.*)>"))           --> <a>
print(("<<a>>"):match("<(.-)>"))           --> <a
print(("f(x, g(y))"):match("%b()"))        --> (x, g(y))
print(("THE (quick) fox"):gsub("%f[%a]%a+", "W"))   --> W (W) W  3
```

## Anchors

- A `^` at the start of a pattern anchors it to the start of the subject, or to `init`.
- A `$` at the end of a pattern anchors it to the end of the subject.

Anywhere else, `^` and `$` are ordinary bytes. `string.gmatch` treats a leading `^` as an ordinary byte too.

```lua
print(("hello"):find("^h"))   --> 1  1
print(("hello"):find("^e"))   --> nil
print(("file.txt"):match("%.(%w+)$"))               --> txt
```

## Captures

A part of a pattern in parentheses is a capture. When the pattern matches, the text that each capture matched is returned, or used in a `gsub` replacement as `%1` to `%9`. Captures are numbered by their opening parenthesis, from the left.

An empty capture `()` captures the position in the subject, as a number, instead of text.

```lua
print(("Ada Lovelace"):match("(%a+) (%a+)"))   --> Ada  Lovelace
print(("hello"):match("()ll()"))                --> 3  5
print(("2+3"):gsub("(%d)%+(%d)", "%2+%1"))      --> 3+2  1
```

A pattern may have at most 32 captures.

## Pattern errors

| Error | Cause |
|---|---|
| `malformed pattern (ends with '%')` | A `%` at the end of the pattern |
| `malformed pattern (missing ']')` | A set without its closing `]` |
| `missing '[' after '%f' in pattern` | `%f` not followed by a set |
| `invalid capture index` | `%n` names a capture that does not exist or is not yet closed |
| `too many captures` | More than 32 captures |
| `pattern too complex` | The match needs too deep a recursion |

## Common patterns

| Pattern | Finds |
|---|---|
| `"^%s*(.-)%s*$"` | The text without its leading and trailing spaces |
| `"%-?%d+"` | A whole number, with an optional minus sign |
| `"%-?%d+%.?%d*"` | A number with an optional fraction |
| `"[%a_][%w_]*"` | A Lua name |
| `"([^,]+)"` | Each field of a comma-separated list, with `gmatch` |
| `"^([^=]+)=(.*)$"` | A `key=value` line |
| `"([^.]+)$"` | The last part of a RISC OS path, its leaf name |

```lua
local path = "HostFS::Home.$.Documents.Notes"
print(path:match("([^.]+)$"))     --> Notes
for field in ("a,b,c"):gmatch("([^,]+)") do io.write("[", field, "]") end
print()     --> [a][b][c]
```

See also: [the string library](02-string.md).

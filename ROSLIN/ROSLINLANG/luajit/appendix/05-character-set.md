# The character set

Lua strings are sequences of bytes, and the source of a program is a sequence of bytes. This appendix describes how LuaJIT treats those bytes, how text in UTF-8 fits in, and how the bytes meet the RISC OS character set on ROSLIN.

## Bytes, not characters

A Lua string can hold any byte from 0 to 255. The library counts and indexes bytes, so `#s`, `s:sub(i, j)`, `s:byte(i)` and the patterns all work on single bytes. Nothing in the language checks or decodes an encoding.

| Byte range | Meaning to LuaJIT |
|---|---|
| 0 | An ordinary byte inside a string. It cannot appear in a name. |
| 1 to 31, 127 | Control characters. Line feed (10) and carriage return (13) end lines in source. Tab (9), vertical tab (11) and form feed (12) are spaces in source. |
| 32 to 126 | ASCII: letters, digits, punctuation and the space |
| 128 to 255 | Accepted in names and strings as letters. They have no case and belong to no class in the pattern functions. |

## UTF-8

UTF-8 is the usual encoding of text on Linux and on ROSLIN. A character outside ASCII takes two to four bytes, each from 128 to 255. Because those bytes count as letters, a UTF-8 name such as `größe` is a valid Lua name, and UTF-8 text in a string is kept unchanged.

To write a character by its code point in a string, use the escape `\u{...}`, which produces its UTF-8 bytes:

```lua
local smile = "\u{263A}"
print(#smile, smile:byte(1, -1))   --> 3  226  152  186
```

`#` counts bytes, so `#"é"` is 2. To count the characters of UTF-8 text, count the bytes that do not start with the bits `10`:

```lua
local function utf8_len(s)
  local _, n = s:gsub("[^\128-\191]", "")
  return n
end
print(utf8_len("café"), #"café")   --> 4  5
```

To visit each character, match one leading byte followed by any continuation bytes:

```lua
for ch in ("naïve"):gmatch("[%z\1-\127\194-\244][\128-\191]*") do
  io.write("[", ch, "]")
end
print()   --> [n][a][ï][v][e]
```

`string.upper` and `string.lower` change only the ASCII letters A to Z and a to z, and `string.reverse` reverses bytes, which breaks a character of several bytes.

## Character classes

The pattern classes are defined for ASCII only:

| Class | Bytes |
|---|---|
| `%a` letters | 65 to 90, 97 to 122 |
| `%d` digits | 48 to 57 |
| `%l` lower case | 97 to 122 |
| `%u` upper case | 65 to 90 |
| `%s` spaces | 9 to 13, 32 |
| `%c` control | 0 to 31, 127 |
| `%p` punctuation | 33 to 47, 58 to 64, 91 to 96, 123 to 126 |
| `%x` hexadecimal digits | 48 to 57, 65 to 70, 97 to 102 |
| `%g` printable except space | 33 to 126 |
| `%w` letters and digits | `%a` and `%d` together |

These classes do not depend on the locale.

## Line ends

LuaJIT's lexer accepts line feed, carriage return, or either pair of the two as a line end in source, so a Lua file saved with RISC OS's line feeds, or with carriage returns, loads correctly.

The `io` library does not convert line ends. `io.lines` and `file:read("l")` split at line feed only, so a file that uses carriage returns alone reads as one line. Split such text with a pattern:

```lua
local text = "one\rtwo\rthree"
for line in text:gmatch("[^\r\n]+") do print(line) end
```

`print` and `io.write` write a line feed for `\n`. `OS_NewLine` writes a line feed and a carriage return, as RISC OS's VDU output does.

## Text typed at the prompt

The line editor of a task window, which the [prompt](../guide/03-the-prompt.md) uses, treats a run of bytes that forms a UTF-8 character as one character, so the cursor moves over it and Delete removes it whole. A key above 127 that the Wimp delivers as a single byte, a character of RISC OS's Latin-1 set, is passed to the program as that one byte.

See also: [lexical structure](../language/01-lexical-structure.md), [string patterns](../library/03-patterns.md), [the string library](../library/02-string.md).

# The string library

The `string` library works on strings. Its functions are fields of the global table `string`. Every string has a metatable whose `__index` is this table, so `string.upper(s)` can be written `s:upper()`.

Strings are sequences of bytes, and every function here counts in bytes. Positions start at 1. A negative position counts from the end, so -1 is the last byte. The functions that take patterns are described with the [pattern syntax](03-patterns.md).

| Function | Purpose |
|---|---|
| [string.byte](#stringbyte) | The byte values at positions |
| [string.char](#stringchar) | A string from byte values |
| [string.dump](#stringdump) | A function as a string that `load` accepts |
| [string.find](#stringfind) | Find a pattern or plain text |
| [string.format](#stringformat) | Format values like C's `printf` |
| [string.gmatch](#stringgmatch) | Iterate over the matches of a pattern |
| [string.gsub](#stringgsub) | Replace the matches of a pattern |
| [string.len](#stringlen) | The length in bytes |
| [string.lower](#stringlower), [string.upper](#stringupper) | Change the case of ASCII letters |
| [string.match](#stringmatch) | The captures of the first match |
| [string.rep](#stringrep) | A string repeated |
| [string.reverse](#stringreverse) | A string backwards |
| [string.sub](#stringsub) | A part of a string |

The [string.buffer](14-string-buffer.md) module builds strings efficiently.

### string.byte

```lua
string.byte(s [, i [, j]])
s:byte([i [, j]])
```

Returns the byte values of `s[i]` to `s[j]` as numbers from 0 to 255. `i` defaults to 1, and `j` to `i`. Positions outside the string return no values.

```lua
print(("ABC"):byte())        --> 65
print(("ABC"):byte(1, -1))   --> 65  66  67
print(("ABC"):byte(10))      -- nothing
```

See also: [string.char](#stringchar).

### string.char

```lua
string.char(...)
```

Returns a string made of the bytes whose values are given. Each value must be a whole number from 0 to 255.

```lua
print(string.char(72, 105, 33))   --> Hi!
```

Errors: `bad argument #1 to 'char' (invalid value)`.

See also: [string.byte](#stringbyte).

### string.dump

```lua
string.dump(f [, strip])
```

Returns the Lua function `f` as a binary string, which `load` can turn back into a function. `strip` is accepted, as LuaJIT accepts it, and has no effect. The function's upvalues are not saved, so the loaded function receives new ones containing `nil`.

The string is not bytecode, which NewLua does not have. For a function that came from a script or from `load`, it holds the text of the whole chunk and the function's place in it. It therefore shows the source to anyone who looks, and it loads into `!LuaJIT` on either processor, but not into LuaJIT itself or standard Lua. In a program made by `*LuaJIT -build`, the string of a function compiled into the program loads only in that same program.

```lua
local code = string.dump(function(x) return x * 2 end, true)
print(load(code)(21))        --> 42
```

Errors: `unable to dump given function` for a built-in or C function.

See also: [load](01-basic-functions.md#load).

### string.find

```lua
string.find(s, pattern [, init [, plain]])
s:find(pattern [, init [, plain]])
```

Looks for the first match of `pattern` in `s`, starting at position `init` (default 1). Returns the start and end positions of the match, followed by any captures, or `nil` if there is no match. When `plain` is `true`, `pattern` is treated as plain text and not as a pattern, and `init` must also be given.

```lua
print(("hello world"):find("o w"))        --> 5  7
print(("hello"):find("l+"))               --> 3  4
print(("a.b.c"):find(".", 1, true))       --> 2  2
print(("key=val"):find("(%w+)=(%w+)"))    --> 1  7  key  val
```

See also: [string.match](#stringmatch), [patterns](03-patterns.md).

### string.format

```lua
string.format(format, ...)
format:format(...)
```

Returns a string made from `format`, in which each conversion specification, starting with `%`, is replaced by the next argument. The specifications follow C's `printf`.

A specification is `%[flags][width][.precision]conversion`:

| Part | Meaning |
|---|---|
| flags | `-` left-justify; `+` always a sign; space a space for a positive number; `#` alternate form; `0` pad with zeros |
| width | The minimum number of characters, padded with spaces on the left. At most two digits. |
| precision | For a number, digits after the point (`f`, `e`) or significant digits (`g`). For `s`, the maximum number of characters taken. At most two digits. |

| Conversion | Argument | Output |
|---|---|---|
| `%d`, `%i` | a number | A decimal integer, from the number's whole part. Values up to 64 bits are exact. |
| `%u` | a number | An unsigned decimal integer. |
| `%c` | a number | The byte with that value. |
| `%o` | a number | Octal. |
| `%x`, `%X` | a number | Hexadecimal, in lower or upper case. A negative number is shown as its 64-bit two's complement. |
| `%e`, `%E` | a number | Exponent form, `1.234568e+04`. |
| `%f`, `%F` | a number | Fixed point, `3.141593`. |
| `%g`, `%G` | a number | The shorter of `%e` and `%f`. |
| `%a`, `%A` | a number | Hexadecimal floating point, `0x1p+0`. |
| `%s` | any value | The value as `tostring` returns it, calling `__tostring`. |
| `%q` | a string or number | The value quoted so that Lua can read it back: quotes, backslashes and line feeds are escaped, and control characters are written as `\ddd`. |
| `%%` | none | A `%` sign. |

```lua
print(string.format("%-6s|%6.2f|%03d|%x", "pi", math.pi, 7, 255))
--> pi    |  3.14|007|ff
print(string.format("%q", 'say "hi"\n'))
--> "say \"hi\"\
--> "
print(("%d of %d"):format(3, 10))   --> 3 of 10
```

Errors: `invalid option '%y' to 'format'` for an unknown conversion, and also for a width or precision of more than two digits (`invalid option '%100' to 'format'`); `bad argument #2 to 'format' (number expected, got string)`.

See also: [tostring](01-basic-functions.md#tostring), [buffer:putf](14-string-buffer.md#bufputf).

### string.gmatch

```lua
string.gmatch(s, pattern)
s:gmatch(pattern)
```

Returns an iterator over the successive matches of `pattern` in `s`. Each call returns the captures of the next match, or the whole match when the pattern has no captures. A `^` at the start of the pattern matches only literally, since an anchor makes no sense for repeated matching.

```lua
for word in ("one two  three"):gmatch("%a+") do io.write(word, ";") end
--> one;two;three;
for k, v in ("a=1, b=2"):gmatch("(%w+)=(%w+)") do print(k, v) end
```

See also: [generic for](../language/06-statements.md#generic-for), [patterns](03-patterns.md).

### string.gsub

```lua
string.gsub(s, pattern, repl [, n])
s:gsub(pattern, repl [, n])
```

Returns a copy of `s` in which every match of `pattern`, or the first `n` matches, is replaced by `repl`, and the number of matches made.

| `repl` | Replacement |
|---|---|
| a string | The string, in which `%0` is the whole match, `%1` to `%9` are the captures, and `%%` is a `%`. |
| a table | The table's value for the first capture, or the whole match when there are no captures. |
| a function | The function's result, called with the captures, or the whole match. |

When the table's value or the function's result is `false` or `nil`, the match is kept unchanged. Any other value must be a string or a number.

```lua
print(("hello world"):gsub("o", "0"))                    --> hell0 w0rld  2
print(("hello world"):gsub("(%w+)", "<%1>"))             --> <hello> <world>  2
print(("$name is $age"):gsub("%$(%w+)", { name = "Ann", age = 31 }))
--> Ann is 31  2
print(("abc"):gsub("%w", string.upper, 2))               --> ABc  2
```

Errors: `invalid capture index`, `invalid replacement value (a table)`, and the pattern errors listed with the [patterns](03-patterns.md#pattern-errors).

See also: [string.find](#stringfind), [patterns](03-patterns.md).

### string.len

```lua
string.len(s)
```

Returns the length of `s` in bytes, the same as `#s`. Zero bytes are counted.

```lua
print(string.len("\0ab"), #"héllo")   --> 3  6
```

### string.lower

```lua
string.lower(s)
```

Returns a copy of `s` with the ASCII letters A to Z changed to lower case. Other bytes, including the bytes of UTF-8 characters, are unchanged.

```lua
print(("Hello WORLD"):lower())   --> hello world
```

### string.match

```lua
string.match(s, pattern [, init])
s:match(pattern [, init])
```

Looks for the first match of `pattern` in `s`, from position `init` (default 1). Returns the captures, or the whole match when the pattern has none, or `nil` when there is no match.

```lua
print(("2026-11-18"):match("(%d+)-(%d+)-(%d+)"))   --> 2026  11  18
print(("  padded  "):match("^%s*(.-)%s*$"))         --> padded
```

See also: [string.find](#stringfind), [patterns](03-patterns.md).

### string.rep

```lua
string.rep(s, n [, sep])
```

Returns `n` copies of `s` joined together, with `sep` between them when it is given. When `n` is 0 or less, the result is the empty string.

```lua
print(("ab"):rep(3), ("ab"):rep(3, ", "))   --> ababab  ab, ab, ab
```

Errors: `not enough memory` when the result is too large.

### string.reverse

```lua
string.reverse(s)
```

Returns `s` with its bytes in the opposite order. A UTF-8 character of several bytes is not kept intact.

```lua
print(("stressed"):reverse())   --> desserts
```

### string.sub

```lua
string.sub(s, i [, j])
s:sub(i [, j])
```

Returns the part of `s` from position `i` to position `j`, both included. `j` defaults to -1, the end. Positions beyond the string are clipped to it, and a range with `i` after `j` produces the empty string.

```lua
local s = "Lua on ROSLIN"
print(s:sub(1, 3), s:sub(-6), s:sub(5, 6), s:sub(20))   --> Lua  ROSLIN  on
```

### string.upper

```lua
string.upper(s)
```

Returns a copy of `s` with the ASCII letters a to z changed to upper case.

```lua
print(("riscos"):upper())   --> RISCOS
```

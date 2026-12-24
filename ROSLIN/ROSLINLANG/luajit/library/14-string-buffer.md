# String buffers

A string buffer is a growable area of bytes. Appending to a buffer is much cheaper than joining strings with `..`, which makes a new string each time, so a buffer is the fast way to build a long string from many pieces. A buffer can also be read from the front, like a stream, and it can serialise Lua values to a compact binary form and back.

```lua
local buffer = require "string.buffer"
```

`string.buffer` is a built-in module. It is not a field of the `string` table until you require it.

| Function | Purpose |
|---|---|
| [buffer.new](#buffernew) | Create a buffer |
| [buffer.encode](#bufferencode), [buffer.decode](#bufferdecode) | Serialise a value to a string, and back |

| Method | Purpose |
|---|---|
| [buf:put](#bufput), [buf:putf](#bufputf), [buf:putcdata](#bufputcdata), [buf:set](#bufset) | Write |
| [buf:get](#bufget), [buf:skip](#bufskip), [buf:tostring](#buftostring) | Read |
| [buf:reserve](#bufreserve), [buf:commit](#bufcommit), [buf:ref](#bufref) | Direct access through the FFI |
| [buf:encode](#bufencode), [buf:decode](#bufdecode) | Serialise |
| [buf:reset](#bufreset), [buf:free](#buffree) | Empty or release |

`#buf` is the number of bytes in the buffer that have not yet been read. `tostring(buf)` is the same as `buf:tostring()`. The writing methods return the buffer, so calls can be chained.

### buffer.new

```lua
buffer.new([size] [, options])
```

Returns a new, empty buffer. `size` is the number of bytes to reserve initially, although the buffer grows as needed in any case. `options` is a table for serialisation:

| Option | Meaning |
|---|---|
| `dict` | A list of strings, such as common table keys, that are encoded as small numbers. The decoder must be given the same list. |
| `metatable` | A list of metatables. A table that has one of them is encoded with it, and has it set again when decoded. |

```lua
local buf = buffer.new()
for i = 1, 5 do buf:put(i, i < 5 and "," or "") end
print(buf:tostring())   --> 1,2,3,4,5
```

Errors: `bad options table`.

### buffer.encode

```lua
buffer.encode(value)
```

Returns `value` serialised as a binary string. The value may be `nil`, a boolean, a number, a string, a table of such values (nested tables included), or a 64-bit integer or complex cdata. Functions, userdata, threads and other cdata cannot be encoded. A table that refers to itself cannot be encoded either.

```lua
local data = buffer.encode({ name = "Ada", scores = { 9, 7 } })
local copy = buffer.decode(data)
print(copy.name, copy.scores[2])   --> Ada  7
```

Errors: `cannot serialize 'function'`, `too deep to serialize`.

### buffer.decode

```lua
buffer.decode(str)
```

Returns the value serialised in `str`, a string made by `buffer.encode`.

Errors: `unexpected end of buffer`, `left-over data in buffer`, `cannot deserialize tag 0x..`, `duplicate table key`.

### buf:put

```lua
buf:put(...)
```

Appends each argument: a string, a number (written as `tostring` writes it), another buffer, or any value with a `__tostring` metamethod. Returns `buf`.

Errors: `cannot put buffer into itself`.

### buf:putf

```lua
buf:putf(format, ...)
```

Appends the arguments formatted as `string.format` would format them. Returns `buf`.

```lua
local b = buffer.new()
b:putf("%-6s%5.1f\n", "pi", math.pi):putf("%-6s%5.1f\n", "e", math.exp(1))
io.write(b:tostring())
```

### buf:putcdata

```lua
buf:putcdata(cdata, len)
```

Appends `len` bytes from the memory that the FFI pointer or array `cdata` refers to. Returns `buf`.

### buf:set

```lua
buf:set(str)
buf:set(cdata, len)
```

Makes the buffer read from the string `str`, or from `len` bytes at `cdata`, without copying them. Any earlier contents are discarded. The string or memory must not change while the buffer reads it. Returns `buf`.

```lua
local b = buffer.new():set("hello world")
print(b:get(5), b:skip(1):get())   --> hello  world
```

### buf:get

```lua
buf:get([len, ...])
```

Removes bytes from the front of the buffer and returns them as strings: `len` bytes for each number given, or everything left when called with no argument or with `nil`. When fewer bytes are left, it returns those that remain.

### buf:skip

```lua
buf:skip(len)
```

Discards `len` bytes from the front of the buffer, or all of them if fewer are left. Returns `buf`.

### buf:tostring

```lua
buf:tostring()
```

Returns the unread contents as a string, without removing them from the buffer.

### buf:reserve

```lua
buf:reserve(size)
```

Reserves space for at least `size` more bytes and returns a `uint8_t *` FFI pointer to the free space and its length. Write into it, then call `commit` with the number of bytes written.

### buf:commit

```lua
buf:commit(used)
```

Adds `used` bytes from the space returned by `reserve` to the buffer. Returns `buf`.

### buf:ref

```lua
buf:ref()
```

Returns a `uint8_t *` FFI pointer to the unread contents and their length, for reading them in place. The pointer is valid only until the buffer is next changed.

### buf:encode

```lua
buf:encode(value)
```

Appends `value` serialised, as `buffer.encode` would, using the buffer's options. Returns `buf`.

### buf:decode

```lua
buf:decode()
```

Removes one serialised value from the front of the buffer and returns it. Several values encoded one after another are decoded in the same order.

```lua
local b = buffer.new()
b:encode(1):encode("two")
print(b:decode(), b:decode())   --> 1  two
```

Errors: `unexpected end of buffer` when the buffer is empty or contains only part of a value.

### buf:reset

```lua
buf:reset()
```

Empties the buffer but keeps its memory for reuse. Returns `buf`.

### buf:free

```lua
buf:free()
```

Empties the buffer and releases its memory. The buffer can still be used afterwards.

## Building text fast

```lua
local buffer = require "string.buffer"
local out = buffer.new()
for i = 1, 10000 do
  out:put("line ", i, "\n")
end
local text = out:tostring()
print(#text)   --> 98894
```

The same loop with `text = text .. "line " .. i .. "\n"` copies the growing string on every iteration.

See also: [string.format](02-string.md#stringformat), [table.concat](04-table.md#tableconcat), [the ffi library](13-ffi.md).

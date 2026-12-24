# Types and values

Lua is dynamically typed. A variable has no type, but the value it holds has one. Every value belongs to one of the types in this chapter, and the function `type` returns the type's name as a string.

| Type | `type(v)` | Values |
|---|---|---|
| [nil](#nil) | `"nil"` | `nil` alone |
| [boolean](#boolean) | `"boolean"` | `true` and `false` |
| [number](#number) | `"number"` | double-precision floating-point numbers |
| [string](#string) | `"string"` | immutable sequences of bytes |
| [table](#table) | `"table"` | associative arrays |
| [function](#function) | `"function"` | Lua functions and built-in functions |
| [userdata](#userdata) | `"userdata"` | blocks of memory owned by C code |
| [thread](#thread) | `"thread"` | coroutines |
| [cdata](#cdata) | `"cdata"` | C data created by the FFI library |

Tables, functions, userdata, threads and cdata are reference values. A variable holds a reference to the object, so assigning it or passing it to a function does not copy the object.

## Truth

In a condition, `nil` and `false` are false and every other value is true. The number 0 and the empty string are true.

```lua
if 0 then print("0 is true") end
if "" then print("the empty string is true") end
```

## nil

`nil` is the type of the single value `nil`. It means "no value". A variable that has never been assigned holds `nil`, a table holds `nil` for every key that it does not contain, and assigning `nil` to a table field removes the field.

`nil` cannot be a table key. Using it as one when storing causes the error `table index is nil`.

## boolean

This is the type of `true` and `false`. The comparison operators return booleans, and `not` converts any value to one.

## number

A number is an IEEE 754 double-precision floating-point value. LuaJIT has no separate integer type for ordinary numbers.

- Every whole number from -2^53 to 2^53 is exact. Above that, numbers keep 53 bits of precision.
- Division is always floating point, so `7 / 2` is `3.5`.
- Infinity and "not a number" exist: `1/0` is `inf`, `-1/0` is `-inf`, and `0/0` is `nan`. A `nan` is not equal to itself.
- `math.huge` is positive infinity.

### Numbers as text

`tostring` and `print` show a number with up to 14 significant digits, in the shortest of the fixed or exponent forms, as C's `%.14g` does:

```lua
print(1/3, 100, 1e15, 2^53, 1e100)
--> 0.33333333333333  100  1e+15  9.007199254741e+15  1e+100
print(1/0, -1/0, 0/0, -0.0)   --> inf  -inf  nan  -0
```

Use `string.format` with `%.17g` to see every digit, or with `%d` for a whole number.

### Conversion between strings and numbers

Lua converts between the two in these places:

- An arithmetic operator applied to a string converts the string to a number. `"10" + 1` is `11`. A string that is not a number causes the error `attempt to perform arithmetic on a string value`.
- Concatenation with `..` converts a number to a string. `1 .. 2` is `"12"`.
- The bitwise operators do not convert strings, so `"3" & 1` is an error.
- Comparison never converts, so `1 == "1"` is false and `1 < "2"` is an error.

`tonumber` converts explicitly. It accepts decimal and hexadecimal numbers, with leading and trailing spaces, and returns `nil` for anything else.

## string

A string is an immutable sequence of bytes. It can contain any byte value, including zero. Its length, given by `#s`, is its number of bytes. Lua keeps only one copy of each distinct string, so comparing two strings for equality is fast.

Strings have a metatable whose `__index` is the `string` table. That is why the method form works:

```lua
local s = "Hello"
print(#s, s:upper(), s:sub(2, 3), ("x"):rep(3))   --> 5  HELLO  el  xxx
```

Characters are bytes. A UTF-8 character outside ASCII takes two to four bytes, and `#` counts the bytes.

## table

A table is an associative array, which is a set of key and value pairs. Any value except `nil` and `nan` can be a key, and any value can be stored. Tables are Lua's only way to build data structures, so arrays, records, sets, objects and modules are all tables.

```lua
local t = {}            -- an empty table
t[1] = "one"            -- a numeric key
t.name = "Ada"          -- the same as t["name"]
t[t] = true             -- a table as a key
print(t[1], t.name, t.missing)   --> one  Ada  nil
```

Number keys are compared by value, so `t[1]` and `t[1.0]` are the same field. A table used with keys 1, 2, 3 ... is called a sequence, and the [length operator](05-operators.md#length-operator) returns its length.

Each table can have a [metatable](08-metatables.md) that changes how it behaves.

## function

Functions are first-class values. They can be stored in variables and tables, passed as arguments and returned as results. A function written in Lua is a closure, which keeps the local variables of the functions around it. `tostring` shows a function of LuaJIT's own libraries as `function: builtin#N`, and any other function as `function: 0x` followed by its address.

```lua
local twice = function(f, x) return f(f(x)) end
print(twice(math.sqrt, 16))   --> 2
```

The [functions chapter](07-functions.md) describes them.

## userdata

A userdata is a block of memory that C code created, with an optional metatable. Lua code cannot change a userdata except through its metatable. On ROSLIN you meet these kinds:

- Files from the [io library](../library/06-io.md).
- Memory blocks from [riscos.dim](../riscos/01-the-riscos-library.md#riscosdim).
- Buffers from [string.buffer](../library/14-string-buffer.md).
- Proxies from `newproxy`.

## thread

A thread is a [coroutine](10-coroutines.md), which is a function that can suspend itself and be resumed later. It is not an operating system thread. Only one coroutine runs at a time.

## cdata

A cdata is a C value created by the [FFI library](../library/13-ffi.md): a C number, structure, array or pointer. The 64-bit integer literals `1LL` and `1ULL` and the imaginary literal `1i` also create cdata.

```lua
local ffi = require "ffi"
local p = ffi.new("int[4]", 1, 2, 3, 4)
print(type(p), p[2], 2^62 + 0LL)   --> cdata  3  4611686018427387904LL
```

Arithmetic on a 64-bit integer cdata is 64-bit integer arithmetic. The [FFI chapter](../library/13-ffi.md) describes the rules.

## Equality

`==` compares values of the same type:

- Numbers, booleans and `nil` are equal when their values are equal.
- Strings are equal when they contain the same bytes.
- Tables, functions, userdata and threads are equal only when they are the same object, unless an `__eq` metamethod decides otherwise.
- Values of different types are never equal, with one exception: a cdata number and a Lua number are compared by value.

See also: [type](../library/01-basic-functions.md#type), [tostring](../library/01-basic-functions.md#tostring), [tonumber](../library/01-basic-functions.md#tonumber).

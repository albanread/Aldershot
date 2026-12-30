# Basic functions

The basic functions are global variables in every chunk. This chapter describes each of them, and the global values `_G`, `_VERSION` and `arg`. `require` and `module` belong to the [package library](10-package.md).

| Function | Purpose |
|---|---|
| [assert](#assert) | Raise an error when a value is false |
| [collectgarbage](#collectgarbage) | Control the garbage collector |
| [dofile](#dofile) | Run a Lua file |
| [error](#error) | Raise an error |
| [gcinfo](#gcinfo) | Memory in use, in kilobytes |
| [getfenv](#getfenv), [setfenv](#setfenv) | Read or change a function's environment |
| [getmetatable](#getmetatable), [setmetatable](#setmetatable) | Read or change a metatable |
| [ipairs](#ipairs), [pairs](#pairs), [next](#next) | Visit the fields of a table |
| [load](#load), [loadfile](#loadfile), [loadstring](#loadstring) | Compile a chunk |
| [newproxy](#newproxy) | Create an empty userdata |
| [pcall](#pcall), [xpcall](#xpcall) | Call a function and catch errors |
| [print](#print) | Write values to standard output |
| [rawequal](#rawequal), [rawget](#rawget), [rawset](#rawset) | Table access without metamethods |
| [select](#select) | Select from or count a list of arguments |
| [tonumber](#tonumber), [tostring](#tostring) | Convert values |
| [type](#type) | The type of a value |
| [unpack](#unpack) | The elements of a table as separate values |

### assert

```lua
assert(v [, message, ...])
```

Raises an error if `v` is `false` or `nil`. The error value is `message`, which may be of any type, or the string `assertion failed!` when `message` is absent. Otherwise it returns all its arguments.

| Parameter | Meaning |
|---|---|
| `v` | The value to test. |
| `message` | The error value to raise. |

Returns: `v`, `message` and any further arguments.

```lua
local f = assert(io.open("/etc/hostname"))
local n = assert(tonumber("42"), "not a number")
```

Errors: `assertion failed!`, or `message`. A message string is raised without a position.

See also: [error](#error), [errors](../language/09-errors.md).

### collectgarbage

```lua
collectgarbage([option [, arg]])
```

Controls the garbage collector, which frees the memory of objects that nothing refers to.

| Option | What it does | Returns |
|---|---|---|
| `"collect"`, the default | Performs a full collection cycle. | 0 |
| `"stop"`, `"restart"` | Accepted, with no effect. The collector always runs. | 0 |
| `"count"` | | The memory in use, in kilobytes, as a number with a fraction. |
| `"step"` | Performs a collection. `arg` has no effect. | 0 |
| `"setpause"`, `"setstepmul"` | Accepted, with no effect. NewLua's collector is not LuaJIT's, and has no such settings. | 0 |

```lua
print(string.format("%.1f KB in use", collectgarbage("count")))
collectgarbage()
```

Errors: `bad argument #1 to 'collectgarbage' (invalid option 'x')`.

See also: [gcinfo](#gcinfo), [__gc](../language/08-metatables.md#__gc).

### dofile

```lua
dofile([filename])
```

Loads and runs the Lua file `filename`, a Linux path, and returns all the values that the chunk returns. With no argument it reads standard input. Unlike `require`, it runs the file every time it is called, and it does not catch errors, so a syntax error or a runtime error in the file is raised in the caller.

```lua
local config = dofile(os.getenv("HOME") .. "/settings.lua")
```

Errors: `cannot open <name>`, and any error raised by the file.

See also: [loadfile](#loadfile), [require](10-package.md#require).

### error

```lua
error(message [, level])
```

Raises an error with `message` as the error value. It never returns.

| Parameter | Meaning |
|---|---|
| `message` | The error value, usually a string, although any value is allowed. |
| `level` | Where the position comes from: 1 (the default) is the call of `error`, 2 is the caller of that function, and so on. 0 adds no position. A position is added only to a string. |

```lua
local function need(t)
  if type(t) ~= "table" then error("table expected", 2) end
end
```

See also: [assert](#assert), [pcall](#pcall), [errors](../language/09-errors.md).

### gcinfo

```lua
gcinfo()
```

Returns the memory in use by Lua, in whole kilobytes. It is the same as `math.floor(collectgarbage("count"))`, and is kept from Lua 5.0.

```lua
print(gcinfo() .. " KB")
```

See also: [collectgarbage](#collectgarbage).

### getfenv

```lua
getfenv([f])
```

Returns the environment of a function, which is the table in which it looks up globals.

| Parameter | Meaning |
|---|---|
| `f` | A Lua function, or a level on the stack: 1 (the default) is the function that calls `getfenv`, 2 is its caller, and so on. 0 selects the global environment. |

A C function's environment is the global table.

```lua
print(getfenv() == _G)   --> true
```

Errors: `bad argument #1 to 'getfenv' (invalid level)`.

See also: [setfenv](#setfenv), [environments](../language/03-variables-and-scope.md#environments).

### getmetatable

```lua
getmetatable(object)
```

Returns the metatable of `object`, or `nil` if it has none. If the metatable has a `__metatable` field, returns that field instead.

```lua
print(getmetatable("abc").__index == string)   --> true
print(getmetatable({}))                         --> nil
```

See also: [setmetatable](#setmetatable), [metatables](../language/08-metatables.md).

### ipairs

```lua
ipairs(t)
```

Returns an iterator, `t` and 0, so that `for i, v in ipairs(t)` visits `t[1]`, `t[2]` and so on, up to the first key whose value is `nil`.

```lua
for i, v in ipairs({ "a", "b", nil, "d" }) do print(i, v) end
--> 1 a, 2 b
```

`ipairs` does not use `__ipairs`, but it does read the table with `__index`.

See also: [pairs](#pairs), [generic for](../language/06-statements.md#generic-for).

### load

```lua
load(chunk [, chunkname [, mode [, env]]])
```

Compiles a chunk without running it, and returns it as a function. Returns `nil` and the error message if the chunk has a syntax error.

| Parameter | Meaning |
|---|---|
| `chunk` | A string containing the chunk, or a function that returns the chunk in pieces. The function is called until it returns `nil` or an empty string. |
| `chunkname` | The name for error messages and debug information. The default is `=(load)` for a function, and the string itself for a string, shown as `[string "..."]`. A name starting with `=` is shown as it is, and one starting with `@` is shown as a file name. |
| `mode` | `"t"` for text only, `"b"` for a string from `string.dump` only, `"bt"` (the default) for either. |
| `env` | The environment of the new function. The default is the global table. |

```lua
local f = assert(load("return 2 + 3"))
print(f())                                       --> 5
local g = load("return x", "=calc", "t", { x = 9 })
print(g())                                       --> 9
print(load("return +"))                          --> nil  [string "return +"]:1: unexpected symbol near '+'
```

Loading a chunk in the wrong mode fails with `attempt to load chunk with wrong mode`. Bytecode from LuaJIT itself fails with `cannot load incompatible bytecode`.

See also: [loadstring](#loadstring), [loadfile](#loadfile), [string.dump](02-string.md#stringdump).

### loadfile

```lua
loadfile([filename [, mode [, env]]])
```

Like `load`, but reads the chunk from the file `filename`, a Linux path, or from standard input when it is absent. The chunk is named `@filename`. A first line starting with `#` is skipped. Returns the function, or `nil` and an error message.

```lua
local f, err = loadfile("/tmp/test.lua")
if not f then print("cannot load: " .. err) end
```

See also: [dofile](#dofile), [load](#load).

### loadstring

```lua
loadstring(string [, chunkname [, mode [, env]]])
```

This is the same function as `load`. The name is kept from Lua 5.1.

### newproxy

```lua
newproxy([arg])
```

Creates a new, empty userdata. It is mostly used to attach a `__gc` finaliser, which tables do not support in LuaJIT.

| `arg` | Result |
|---|---|
| absent or `false` | A userdata with no metatable. |
| `true` | A userdata with a new empty metatable. |
| another proxy | A userdata that shares that proxy's metatable. |

```lua
local p = newproxy(true)
getmetatable(p).__gc = function() print("collected") end
```

Errors: `bad argument #1 to 'newproxy' (boolean or proxy expected)`.

### next

```lua
next(t [, key])
```

Returns the key after `key` in table `t`, and its value. With `key` absent or `nil`, returns the first key and value. After the last key, returns `nil`. The order is not defined, and it is not changed by `__pairs`.

`next(t) == nil` tests whether a table is empty. Assigning a new key to a table while traversing it with `next` has undefined results, but changing or clearing an existing key is allowed.

```lua
print(next({}) == nil)          --> true
```

Errors: `invalid key to 'next'`.

See also: [pairs](#pairs).

### pairs

```lua
pairs(t)
```

Returns `next`, `t` and `nil`, so that `for k, v in pairs(t)` visits every key and value of `t` in an undefined order. `__pairs` is not used.

```lua
for name, age in pairs({ ann = 31, bob = 27 }) do print(name, age) end
```

See also: [ipairs](#ipairs), [next](#next).

### pcall

```lua
pcall(f, ...)
```

Calls `f` with the arguments that follow, in protected mode. Returns `true` and `f`'s results if it finishes, or `false` and the error value if it raises an error. A coroutine can yield inside `pcall`.

```lua
local ok, err = pcall(error, "boom")
print(ok, err)                  --> false  boom
```

See also: [xpcall](#xpcall), [error](#error).

### print

```lua
print(...)
```

Writes each argument to standard output, converted with `tostring`, separated by tab characters and followed by a line feed. Use `io.write` for output without the tabs and the line feed, and `string.format` for formatted output.

```lua
print("x", 1, nil, true)        --> x  1  nil  true
```

Errors: `'tostring' must return a string to 'print'`.

See also: [io.write](06-io.md#iowrite), [tostring](#tostring).

### rawequal

```lua
rawequal(a, b)
```

Returns `true` if `a` and `b` are equal without calling `__eq`.

### rawget

```lua
rawget(t, key)
```

Returns `t[key]` without calling `__index`. `t` must be a table.

```lua
local t = setmetatable({}, { __index = function() return "default" end })
print(t.x, rawget(t, "x"))      --> default  nil
```

### rawset

```lua
rawset(t, key, value)
```

Sets `t[key] = value` without calling `__newindex`, and returns `t`.

Errors: `table index is nil`, `table index is NaN`.

See also: [__newindex](../language/08-metatables.md#__newindex).

### select

```lua
select(n, ...)
select("#", ...)
```

With a number `n`, returns the arguments after `n`, from the `n`th onwards. A negative `n` counts from the end, so `select(-1, ...)` is the last argument. With `"#"`, returns the number of arguments that follow, counting `nil`s.

```lua
print(select(2, "a", "b", "c"))    --> b  c
print(select(-1, "a", "b", "c"))   --> c
print(select("#", nil, nil))       --> 2
```

Errors: `bad argument #1 to 'select' (index out of range)`.

### setfenv

```lua
setfenv(f, table)
```

Sets the environment of `f`, a Lua function or a level on the stack, to `table`, and returns `f`. With level 0 it changes the environment of the current thread.

```lua
local f = load("y = 1")
local env = {}
setfenv(f, env)
f()
print(env.y, y)                 --> 1  nil
```

Errors: `'setfenv' cannot change environment of given object`.

See also: [getfenv](#getfenv), [environments](../language/03-variables-and-scope.md#environments).

### setmetatable

```lua
setmetatable(t, mt)
```

Sets the metatable of table `t` to `mt`, or removes it when `mt` is `nil`, and returns `t`. Only a table can be given. Use `debug.setmetatable` for other types.

```lua
local obj = setmetatable({}, { __index = { kind = "thing" } })
print(obj.kind)                 --> thing
```

Errors: `cannot change a protected metatable`, `bad argument #2 to 'setmetatable' (nil or table expected)`.

See also: [getmetatable](#getmetatable), [metatables](../language/08-metatables.md).

### tonumber

```lua
tonumber(v [, base])
```

Converts `v` to a number. Returns `nil` if it cannot be converted.

- Without `base`, a number is returned unchanged, and a string is read as a decimal or hexadecimal numeral (`"0x1A"`), with optional leading and trailing spaces and an optional sign. Decimal exponents and hexadecimal fractions and exponents are allowed.
- With `base`, from 2 to 36, `v` is read as a whole number in that base. Letters stand for the digits from 10 upwards, in either case.

```lua
print(tonumber("  42  "), tonumber("0x10"), tonumber("1e3"))   --> 42  16  1000
print(tonumber("ff", 16), tonumber("101", 2), tonumber("z", 36)) --> 255  5  35
print(tonumber("12abc"), tonumber(nil))                         --> nil  nil
```

Errors: `bad argument #2 to 'tonumber' (base out of range)`.

### tostring

```lua
tostring(v)
```

Converts any value to a string. A number is written with up to 14 significant digits, as by `%.14g`. `nil`, `true` and `false` become their names. A value with a `__tostring` metamethod is converted by that function. Any other value becomes its type and address, such as `table: 0x7f2c4a10`.

```lua
print(tostring(1/3), tostring(nil), tostring({}) ~= nil)   --> 0.33333333333333  nil  true
```

See also: [string.format](02-string.md#stringformat).

### type

```lua
type(v)
```

Returns the name of the type of `v`: `"nil"`, `"boolean"`, `"number"`, `"string"`, `"table"`, `"function"`, `"thread"`, `"userdata"` or `"cdata"`.

```lua
print(type(print), type(nil), type(io.stdout))   --> function  nil  userdata
```

Errors: `bad argument #1 to 'type' (value expected)` when called with no argument.

See also: [types and values](../language/02-types-and-values.md), [ffi.istype](13-ffi.md#ffiistype).

### unpack

```lua
unpack(t [, i [, j]])
```

Returns `t[i]`, `t[i+1]` ... `t[j]` as separate values. `i` defaults to 1 and `j` to `#t`.

```lua
print(unpack({ 1, 2, 3 }))           --> 1  2  3
print(unpack({ "a", "b", "c" }, 2))  --> b  c
local x, y = unpack({ 10, 20 })
```

Errors: `too many results to unpack` when the range is too long for the stack.

### xpcall

```lua
xpcall(f, handler, ...)
```

Calls `f` with the arguments after `handler`, in protected mode. When an error is raised, `handler` is called with the error value before the stack unwinds, and its result is returned with `false`. Without an error, returns `true` and `f`'s results.

```lua
local ok, msg = xpcall(function(a) return a.b end, debug.traceback, nil)
print(ok)                        --> false
print(msg)                       -- the message and a stack traceback
```

See also: [pcall](#pcall), [debug.traceback](09-debug.md#debugtraceback).

## Global values

### _G

A global variable that contains the global table. See [the global table](../language/03-variables-and-scope.md#_g).

### _VERSION

The string `"Lua 5.1"`. See [\_VERSION](../language/03-variables-and-scope.md#_version).

### arg

A table that contains the command line of a script. `arg[0]` is the script's name, `arg[1]` onwards are its arguments, and `arg[-1]` is the `luajit` program. The script also receives its arguments as `...`. At the prompt `arg[0]` is `nil`. See [the arg table](../guide/02-running-programs.md#the-arg-table).

```lua
print(#arg .. " arguments")
for i = 1, #arg do print(i, arg[i]) end
```

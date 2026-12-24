# The debug library

The `debug` library inspects running code: the call stack, local variables, upvalues and metatables, and hooks that run at each line or call. Its functions are fields of the global table `debug`. They break the normal rules of the language, such as the privacy of local variables, so use them for debugging and tools, not in ordinary program logic.

Many functions take a stack level, where 1 is the function that calls the debug function, 2 is the function that called that one, and so on. Several also take an optional coroutine as their first argument, to inspect that coroutine's stack instead of the current one.

Local variables and hooks cost time, so `!LuaJIT` keeps what they need only for programs that ask. It looks at the text of each chunk as it loads it. When the text contains `getlocal` or `setlocal`, that chunk and those loaded after it keep their locals where these functions can find them, and when it contains `sethook`, they call hooks. In a chunk loaded before that, `getlocal` finds no variables and a hook is never called. There is no need to turn the compiler off first, as there is in LuaJIT itself.

| Function | Purpose |
|---|---|
| [debug.debug](#debugdebug) | A simple interactive prompt |
| [debug.getinfo](#debuggetinfo) | Information about a function or stack level |
| [debug.getlocal](#debuggetlocal), [debug.setlocal](#debugsetlocal) | Read or change a local variable |
| [debug.getupvalue](#debuggetupvalue), [debug.setupvalue](#debugsetupvalue) | Read or change an upvalue |
| [debug.upvalueid](#debugupvalueid), [debug.upvaluejoin](#debugupvaluejoin) | Identify or share upvalues |
| [debug.getmetatable](#debuggetmetatable), [debug.setmetatable](#debugsetmetatable) | Any value's metatable |
| [debug.getfenv](#debuggetfenv), [debug.setfenv](#debugsetfenv) | Any object's environment |
| [debug.getregistry](#debuggetregistry) | The registry table |
| [debug.sethook](#debugsethook), [debug.gethook](#debuggethook) | Hooks on calls, returns and lines |
| [debug.traceback](#debugtraceback) | A stack traceback |

### debug.debug

```lua
debug.debug()
```

Reads lines from standard input and runs each one, until a line that contains only `cont`. Errors are printed and do not stop it. The prompt is `lua_debug> `. Each line runs in the global environment, not in the scope of the caller.

### debug.getinfo

```lua
debug.getinfo([thread,] f [, what])
```

Returns a table of information about a function. `f` is a function or a stack level. A level beyond the top of the stack returns `nil`. `what` is a string of letters that select the fields to fill. The default is all of them.

| Letter | Fields |
|---|---|
| `S` | `source` (`@` and a file name, `=` and a name, or the text of a string chunk), `short_src` (a printable form, at most 60 characters), `what` (`"Lua"`, `"C"` or `"main"`), `linedefined`, `lastlinedefined` |
| `l` | `currentline`, the line running at that level |
| `n` | `name` and `namewhat` (`"global"`, `"local"`, `"method"`, `"field"`, `"upvalue"`, `"metamethod"` or `""`) |
| `u` | `nups` (the number of upvalues), `nparams` (the number of parameters), `isvararg` |
| `f` | `func`, the function itself |
| `L` | `activelines`, a table whose keys are the lines that contain code |

```lua
local function where()
  local info = debug.getinfo(2, "Sl")
  return info.short_src .. ":" .. info.currentline
end
print("called at " .. where())
```

When a metamethod runs, `getinfo` reports `namewhat` as `"metamethod"` and `name` as the metamethod's name, such as `"__index"`.

Errors: `bad argument #2 to 'getinfo' (invalid option)`.

### debug.getlocal

```lua
debug.getlocal([thread,] level, n)
debug.getlocal(f, n)
```

Returns the name and value of local variable number `n` at stack level `level`, or `nil` when there is no such variable. Locals are numbered from 1 in the order they were declared, parameters first. A negative `n` selects the extra arguments of a vararg function, where -1 is the first. With a function `f` instead of a level, returns only the names of its parameters.

```lua
local function show(a, b)
  local sum = a + b
  for i = 1, 3 do
    local name, value = debug.getlocal(1, i)
    print(name, value)
  end
end
show(2, 3)   --> a 2, b 3, sum 5
```

### debug.setlocal

```lua
debug.setlocal([thread,] level, n, value)
```

Sets local variable `n` at stack level `level` to `value`. Returns its name, or `nil` when there is no such variable.

### debug.getupvalue

```lua
debug.getupvalue(f, n)
```

Returns the name and value of upvalue number `n` of function `f`, or `nil` when there is none. For a C function the name is the empty string.

```lua
local count = 0
local function inc() count += 1 end
print(debug.getupvalue(inc, 1))   --> count  0
```

### debug.setupvalue

```lua
debug.setupvalue(f, n, value)
```

Sets upvalue number `n` of function `f` to `value`, and returns its name, or `nil` when there is none.

### debug.upvalueid

```lua
debug.upvalueid(f, n)
```

Returns a light userdata that identifies upvalue `n` of function `f`. Two closures share an upvalue when their identifiers are equal.

### debug.upvaluejoin

```lua
debug.upvaluejoin(f1, n1, f2, n2)
```

Makes upvalue `n1` of the Lua function `f1` refer to upvalue `n2` of the Lua function `f2`.

### debug.getmetatable

```lua
debug.getmetatable(value)
```

Returns the metatable of any value, ignoring `__metatable`, or `nil`.

### debug.setmetatable

```lua
debug.setmetatable(value, mt)
```

Sets the metatable of `value` to `mt`, or removes it when `mt` is `nil`. For a value of a type other than table and userdata, the metatable is shared by every value of that type. Returns `true`.

```lua
debug.setmetatable(0, { __index = math })
print((16):sqrt())   --> 4
debug.setmetatable(0, nil)
```

### debug.getfenv

```lua
debug.getfenv(o)
```

Returns the environment of the object `o`, a function, a thread or a userdata.

### debug.setfenv

```lua
debug.setfenv(o, table)
```

Sets the environment of `o` to `table` and returns `o`.

### debug.getregistry

```lua
debug.getregistry()
```

Returns the registry, a table that C code uses to keep values. Lua code rarely needs it.

### debug.sethook

```lua
debug.sethook([thread,] hook, mask [, count])
debug.sethook()
```

Sets `hook` as the function called on the events chosen by `mask`, a string of letters:

| Letter | Event | The hook's first argument |
|---|---|---|
| `c` | Each call of a function | `"call"`, or `"tail call"` |
| `r` | Each return from a function | `"return"` |
| `l` | Each new line of code | `"line"`, with the line number as the second argument |

When `count` is given and not 0, the hook is also called every `count` operations of the program with the event `"count"`. Called with no arguments, `sethook` removes the hook. Inside the hook, `debug.getinfo(2)` describes the function that is running.

```lua
local lines = 0
debug.sethook(function() lines += 1 end, "l")
for i = 1, 3 do local _ = i end
debug.sethook()
print(lines .. " lines ran")
```

### debug.gethook

```lua
debug.gethook([thread])
```

Returns the current hook function, its mask and its count, as `sethook` was given them.

### debug.traceback

```lua
debug.traceback([thread,] [message [, level]])
```

Returns a string that contains `message`, then a line `stack traceback:`, then one line for each function on the stack from `level` (default 1) outwards. Each line shows the location and, where known, the function's name. When `message` is neither a string nor `nil`, it is returned unchanged.

```lua
local function inner() print(debug.traceback("here")) end
local function outer() inner() end
outer()
```

The output looks like this:

```text
here
stack traceback:
	/home/user/Trace,18c:1: in function 'inner'
	/home/user/Trace,18c:2: in function 'outer'
	/home/user/Trace,18c:3: in main chunk
```

`debug.traceback` is the usual message handler for `xpcall`.

See also: [errors](../language/09-errors.md), [xpcall](01-basic-functions.md#xpcall), [editing and debugging](../guide/04-editing-and-debugging.md).

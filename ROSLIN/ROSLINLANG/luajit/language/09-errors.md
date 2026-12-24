# Errors

An error stops the code that is running and unwinds the stack until something catches it. Lua raises errors for mistakes such as calling `nil`, and a program raises its own with `error`. This chapter describes how errors are raised, caught and reported.

## How an error travels

```mermaid
flowchart TD
    A["error raised"] --> B{"inside pcall or xpcall?"}
    B -->|"yes"| C["message handler runs (xpcall)"]
    C --> D["pcall returns false and the error value"]
    B -->|"no"| E["the chunk stops"]
    E --> F{"where did it run?"}
    F -->|"a script"| G["LuaJIT: message on stderr, exit status 1"]
    F -->|"the prompt"| H["message printed, prompt returns"]
```

An error unwinds through every Lua function between the place it was raised and the nearest protected call. Lua functions have no destructors, so files and other resources that were open stay open until the collector frees them, or until the program ends.

## Raising an error

### error

```lua
error(value [, level])
```

Raises an error with `value` as the error value. `value` is usually a string, but it can be any value, such as a table that carries an error code.

When `value` is a string and `level` is not 0, Lua adds the position of an earlier call in front of it:

| `level` | Position added |
|---|---|
| 1, the default | Where `error` was called. |
| 2 | Where the function that called `error` was called. |
| 0 | None. |

```lua
local function check(n)
  if type(n) ~= "number" then
    error("check: number expected, got " .. type(n), 2)
  end
  return n
end
check("x")
--> LuaJIT: /home/user/Check,18c:7: check: number expected, got string
```

Level 2 blames the line that called `check`, which is where the mistake is.

### assert

```lua
assert(v [, message, ...])
```

Raises an error when `v` is `false` or `nil`. The error value is `message`, which can be any value, or `assertion failed!` when there is none. Otherwise `assert` returns all its arguments, so it can wrap a call that returns `nil` and a message on failure:

```lua
local f = assert(io.open("/no/such/file"))
--> LuaJIT: /home/user/Open,18c:1: /no/such/file: No such file or directory
```

## Catching an error

### pcall

```lua
pcall(f, ...)
```

Calls `f` with the given arguments in protected mode. If `f` finishes, `pcall` returns `true` and all of `f`'s results. If an error is raised, `pcall` returns `false` and the error value.

```lua
local ok, err = pcall(function() return nil + 1 end)
print(ok, err)
--> false  /home/user/Try,18c:1: attempt to perform arithmetic on a nil value
```

### xpcall

```lua
xpcall(f, handler, ...)
```

Like `pcall`, but when an error is raised, `handler` is called with the error value before the stack is unwound, and its result becomes the error value. The handler can therefore see where the error happened. In LuaJIT, `xpcall` passes the arguments after `handler` to `f`.

```lua
local ok, trace = xpcall(function(x) return x.field end, debug.traceback, nil)
print(trace)
```

`debug.traceback` as the handler returns the message followed by a stack traceback.

## Error values

An error value can be any Lua value. Strings are the usual kind. A table lets the program carry structured information:

```lua
local ok, e = pcall(error, { code = 42, text = "bad input" })
if not ok and type(e) == "table" then
  print(e.code, e.text)    --> 42  bad input
end
```

When an uncaught error value is not a string, `luajit` cannot print it and reports `LuaJIT: (error object is not a string)`. Give such a table a `__tostring` metamethod and convert it with `tostring` in a handler, or catch it.

## The form of error messages

The messages that LuaJIT itself raises have this form:

```text
chunkname:line: message
```

- `chunkname` is the source of the chunk. For a script it is its Linux path, shortened from the front with `...` when it is longer than 60 characters. For a string given to `load` it is `[string "..."]` with the start of the string, unless `load` was given a name. At the prompt it is `stdin`.
- `line` is the line in that chunk.
- `message` describes the error. Where it can, it names the variable involved: `attempt to call global 'pritn' (a nil value)`, `attempt to index field 'x' (a nil value)`, `attempt to perform arithmetic on local 'n' (a string value)`.

A syntax error has the form `chunkname:line: message near 'token'`, where `token` is the text where the parser stopped. A syntax error at the end of the text reports `near '<eof>'`.

Errors in the arguments of a built-in function have the form `bad argument #n to 'name' (reason)`, for example `bad argument #1 to 'insert' (table expected, got nil)`. When LuaJIT cannot tell the function's name, which happens for a function called through `pcall`, the name is `'?'`.

The [error messages appendix](../appendix/01-error-messages.md) lists every message.

## Errors from RISC OS

`riscos.sys` does not raise an error when a SWI fails. It returns `nil` and the RISC OS error message, as the `io` functions do. To turn such a failure into an error, wrap the call:

```lua
local riscos = require "riscos"
local function swi(name, ...)
  local r = { riscos.sys(name, ...) }
  if r[1] == nil then error(name .. ": " .. tostring(r[2]), 2) end
  return unpack(r, 1, 8)
end
```

The `declaritive` and `gamepane` modules do this for each SWI they call, so their errors read like `GamePane_Attach: this program is not in a game pane: drag it onto !GamePane or !GraphTask`. See [SWI calls](../riscos/02-swi-calls.md#errors).

## Errors that cannot be caught

Some conditions end the program whatever it does:

- `not enough memory` when an allocation fails, which `pcall` reports, but the program may not recover.
- Escape in a task window, which ends the program immediately. See [Escape](../guide/02-running-programs.md#escape).
- A fault in memory access through `riscos["!"]` and the other memory views, or through the FFI, when the address is wrong. The program is stopped by the system with no Lua error.

See also: [error](../library/01-basic-functions.md#error), [pcall](../library/01-basic-functions.md#pcall), [xpcall](../library/01-basic-functions.md#xpcall), [debug.traceback](../library/09-debug.md#debugtraceback).

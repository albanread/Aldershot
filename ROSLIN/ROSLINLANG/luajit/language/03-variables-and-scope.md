# Variables and scope

A variable is a name that holds a value. Lua has three kinds: global variables, local variables and table fields. This chapter describes the first two, the constants that LuaJIT adds, and how functions keep the variables around them.

## Global variables

A name that has not been declared `local` refers to a global variable. Globals are stored in a table called the environment, which is normally the global table `_G`. Reading a global that was never assigned returns `nil`, and assigning `nil` removes it.

```lua
count = 1          -- a global
print(_G.count)    --> 1
_G["count"] = 2
print(count)       --> 2
```

Reading or writing a global is a table access, so it is slower than using a local, and a misspelt name silently gives `nil`. Prefer locals.

## Local variables

`local` declares one or more local variables:

```lua
local a, b = 1, 2
local c            -- c is nil
local d, e = 3     -- e is nil
```

A local exists from the statement after its declaration to the end of the block that contains it. A block is the body of a control structure, a function body, a `do ... end` block, or a whole chunk.

```lua
local x = 10
do
  local x = x + 1  -- a new x; the x on the right is the outer one
  print(x)         --> 11
end
print(x)           --> 10
```

A local hides any global or outer local with the same name for the rest of its block. A function may have at most 200 local variables active at once.

### local function

`local function f () body end` declares `f` as a local before it compiles the body, so the function can call itself:

```lua
local function fact(n)
  if n <= 1 then return 1 end
  return n * fact(n - 1)
end
```

It is the same as `local f; f = function () body end`, not as `local f = function () body end`, in which `f` inside the body would be a global.

## Constants

### const

```lua
const name1 [, name2 ...] [= exp1 [, exp2 ...]]
const function name (params) body end
```

`const` declares local variables that cannot be assigned again. It is a soft keyword: it starts a declaration only when a name or `function` follows it.

```lua
const WIDTH, HEIGHT = 640, 360
const function area() return WIDTH * HEIGHT end
print(area())      --> 230400
```

The parser checks constants when it compiles the chunk:

| Mistake | Error |
|---|---|
| Assigning to a constant | `attempt to assign to const variable 'WIDTH'` |
| Declaring the same name twice in one `const` statement | `attempt to re-declare const variable 'a'` |

A constant holds a reference like any variable. The fields of a `const` table can still be changed, because only the variable itself is fixed.

See also: [local](06-statements.md#local), [const](06-statements.md#const).

## Upvalues and closures

A function can use the local variables of the functions around it. Such a variable is called an upvalue of the inner function. The inner function and its upvalues together form a closure. The variable lives on for as long as any closure uses it, even after the outer function has returned.

```lua
local function counter()
  local n = 0
  return function()
    n = n + 1
    return n
  end
end

local c1, c2 = counter(), counter()
print(c1(), c1(), c2())   --> 1  2  1
```

Each call of `counter` creates a new `n`, so `c1` and `c2` count separately. A function can have at most 60 upvalues.

Each turn of a loop creates new loop variables, so closures created in different turns see different variables:

```lua
local fns = {}
for i = 1, 3 do fns[i] = function() return i end end
print(fns[1](), fns[3]())  --> 1  3
```

## Environments

Every Lua function has an environment, which is the table in which it looks up its global variables. A function takes the environment of the function that created it. A chunk loaded by `load`, `loadfile` or `require` starts with the global table, unless an environment is given to `load`.

`getfenv` and `setfenv` read and change environments:

```lua
local sandbox = { print = print }
local f = load("x = 5; print(x)")
setfenv(f, sandbox)
f()                     --> 5
print(x, sandbox.x)     --> nil  5
```

The same can be done in one step with the fourth argument of `load`:

```lua
local f = load("return x * 2", "calc", "t", { x = 21 })
print(f())              --> 42
```

LuaJIT follows Lua 5.1 here. It has no `_ENV` variable.

See also: [getfenv](../library/01-basic-functions.md#getfenv), [setfenv](../library/01-basic-functions.md#setfenv), [load](../library/01-basic-functions.md#load).

## The global table

### _G

`_G` is a global variable that holds the global table itself, so `_G.print` is `print`. Changing `_G` changes only the variable, not the environment of any function.

The global table contains the basic functions and the libraries: `string`, `table`, `math`, `io`, `os`, `coroutine`, `debug`, `package`, `bit` and `jit`. `ffi` and `riscos` are not globals until you assign them: `local ffi = require "ffi"`.

### _VERSION

`_VERSION` is the string `"Lua 5.1"`, the language version that LuaJIT follows. `jit.version` names the implementation, NewLua, and its version.

```lua
print(_VERSION, jit.version)   --> Lua 5.1  NewLua 0.2 (LuaJIT 2.1's dialect)
```

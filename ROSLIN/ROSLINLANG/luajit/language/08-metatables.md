# Metatables

A metatable is an ordinary table that changes how another value behaves. When Lua meets an operation that a value does not support by itself, such as adding two tables or reading a missing field, it looks in the value's metatable for a field with a special name, a metamethod, and calls it.

## Getting and setting a metatable

Every table and full userdata can have its own metatable. All strings share one metatable, whose `__index` is the `string` table. Other types have none unless the debug library sets one.

```lua
local mt = {}
local t = setmetatable({}, mt)   -- returns t
print(getmetatable(t) == mt)     --> true
```

`setmetatable` works only on tables. `debug.setmetatable` sets the metatable of any value, including the shared one of a whole type such as numbers.

### Protecting a metatable

When a metatable has a `__metatable` field, `getmetatable` returns that field instead of the metatable, and `setmetatable` fails with `cannot change a protected metatable`.

```lua
local t = setmetatable({}, { __metatable = "locked" })
print(getmetatable(t))            --> locked
print(pcall(setmetatable, t, {})) --> false  cannot change a protected metatable
```

## The metamethods

| Field | Called for | Arguments | Notes |
|---|---|---|---|
| `__index` | Reading a missing field `t[k]` | `t`, `k` | A function, or a table to look in instead. |
| `__newindex` | Writing a missing field `t[k] = v` | `t`, `k`, `v` | A function, or a table to write to instead. |
| `__call` | Calling the value `t(...)` | `t`, then the arguments | |
| `__add`, `__sub`, `__mul`, `__div`, `__mod`, `__pow` | `+`, `-`, `*`, `/`, `%`, `^` | the two operands | |
| `__unm` | Unary `-` | the operand, twice | |
| `__concat` | `..` | the two operands | |
| `__eq` | `==` and `~=` | the two operands | Only for two tables or two userdata, and both must have the same `__eq`. |
| `__lt` | `<` and `>` | the two operands | Both must have the same `__lt`. |
| `__le` | `<=` and `>=` | the two operands | Without it, `not (b < a)` with `__lt` is used. |
| `__len` | `#` | the operand | Userdata and cdata only. Ignored for tables. |
| `__tostring` | `tostring` and `print` | the value | Must return a string. |
| `__gc` | Collection of the value | the value | Userdata and cdata only. Ignored for tables. |
| `__mode` | Weak references | | `"k"`, `"v"` or `"kv"`. See [weak tables](#weak-tables). |
| `__metatable` | `getmetatable` and `setmetatable` | | See [protecting a metatable](#protecting-a-metatable). |

For a binary operator, Lua looks first in the left operand's metatable and then in the right one's. The bitwise operators have no metamethods, and LuaJIT does not call `__pairs` or `__ipairs`.

### __index

When `t[k]` finds no field `k` in `t`, Lua looks at `__index`:

- If it is a table, the lookup is repeated in that table, which may itself have an `__index`. This is how inheritance works.
- If it is a function, Lua calls it with `t` and `k`, and its first result is the value.

```lua
local defaults = { colour = "black", size = 12 }
local style = setmetatable({ size = 14 }, { __index = defaults })
print(style.size, style.colour)   --> 14  black

local squares = setmetatable({}, { __index = function(t, k) return k * k end })
print(squares[9])                 --> 81
```

`rawget(t, k)` reads a field without calling `__index`. A chain of `__index` tables may be at most 100 long, otherwise the read causes the error `loop in gettable`.

### __newindex

When an assignment `t[k] = v` stores into a field `k` that `t` does not have, Lua looks at `__newindex`:

- If it is a table, the assignment is made in that table instead.
- If it is a function, Lua calls it with `t`, `k` and `v`, and stores nothing itself.

```lua
local log = {}
local watched = setmetatable({}, {
  __newindex = function(t, k, v)
    log[#log + 1] = k
    rawset(t, k, v)
  end })
watched.a = 1; watched.b = 2; watched.a = 3
print(table.concat(log, " "))     --> a b
```

The third assignment does not call the function, because `a` already exists. `rawset` stores without calling `__newindex`.

### __call

Makes a table callable.

```lua
local Vec = setmetatable({}, { __call = function(self, x, y) return { x = x, y = y } end })
local v = Vec(3, 4)
print(v.x, v.y)                   --> 3  4
```

### Arithmetic and concatenation

```lua
local V = {}
V.__index = V
V.__add = function(a, b) return setmetatable({ x = a.x + b.x, y = a.y + b.y }, V) end
V.__tostring = function(v) return "(" .. v.x .. ", " .. v.y .. ")" end
V.__concat = function(a, b) return tostring(a) .. tostring(b) end

local a = setmetatable({ x = 1, y = 2 }, V)
local b = setmetatable({ x = 10, y = 20 }, V)
print(tostring(a + b), a .. "!")  --> (11, 22)  (1, 2)!
```

### Comparison

`__eq` is called only when both operands are tables, or both userdata, that are not the same object, and both have the same `__eq` function. `__lt` and `__le` are called only when both operands have the same metamethod. Comparing a table with a number is always an error, whether or not there are metamethods.

```lua
local Ver = {}
Ver.__lt = function(a, b) return a.n < b.n end
Ver.__eq = function(a, b) return a.n == b.n end
local v1, v2 = setmetatable({ n = 1 }, Ver), setmetatable({ n = 2 }, Ver)
print(v1 < v2, v1 == v2, v2 > v1)  --> true  false  true
```

### __tostring

`tostring` calls `__tostring` and uses its result. `print` calls `tostring` for each argument, so it uses `__tostring` too. `string.format("%s", v)` also calls it.

### __gc

This is a finaliser, which is called when the collector frees the value. In LuaJIT it works for userdata and cdata. A table's `__gc` is ignored. To run code when a table is freed, attach a proxy from `newproxy(true)` or a cdata with `ffi.gc`.

```lua
local p = newproxy(true)
getmetatable(p).__gc = function() print("freed") end
p = nil
collectgarbage()                  --> freed
```

## Weak tables

A weak table holds its keys, its values or both weakly, and a weak reference does not keep an object alive. When the only references to an object are weak, the collector frees it and removes the entry. A table is weak when its metatable's `__mode` contains `k` (weak keys), `v` (weak values) or both.

```lua
local cache = setmetatable({}, { __mode = "k" })
local key = {}
cache[key] = "data"
key = nil
collectgarbage()
print(next(cache))                --> nil
```

Strings, numbers and booleans are values, not objects, and are never removed from a weak table.

## Classes and objects

Lua has no classes, but a metatable with `__index` gives the same effect. A class is a table of methods that is also the metatable of its objects:

```lua
local Animal = {}
Animal.__index = Animal

function Animal.new(name, sound)
  return setmetatable({ name = name, sound = sound }, Animal)
end

function Animal:speak()
  return self.name .. " says " .. self.sound
end

-- a subclass: its methods table falls back to Animal's
local Dog = setmetatable({}, { __index = Animal })
Dog.__index = Dog

function Dog.new(name)
  local d = Animal.new(name, "woof")
  return setmetatable(d, Dog)
end

function Dog:fetch() return self.name .. " fetches" end

local d = Dog.new("Rex")
print(d:speak(), d:fetch())       --> Rex says woof  Rex fetches
```

See also: [setmetatable](../library/01-basic-functions.md#setmetatable), [getmetatable](../library/01-basic-functions.md#getmetatable), [rawget](../library/01-basic-functions.md#rawget), [rawset](../library/01-basic-functions.md#rawset), [ffi.metatype](../library/13-ffi.md#ffimetatype).

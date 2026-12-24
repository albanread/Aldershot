# The table library

The `table` library works on tables used as lists, or sequences, which are tables whose keys are 1 to `n`. Its functions are fields of the global table `table`. They read and write the table directly and do not call `__index` or `__newindex`, except where noted.

| Function | Purpose |
|---|---|
| [table.concat](#tableconcat) | Join a list of strings |
| [table.insert](#tableinsert) | Insert a value into a list |
| [table.remove](#tableremove) | Remove a value from a list |
| [table.move](#tablemove) | Copy a range of elements |
| [table.sort](#tablesort) | Sort a list in place |
| [table.maxn](#tablemaxn) | The largest positive numeric key |
| [table.getn](#tablegetn) | The length of a list |
| [table.foreach](#tableforeach), [table.foreachi](#tableforeachi) | Call a function for each element |
| [table.new](#tablenew) | Create a table with space reserved |
| [table.clear](#tableclear) | Empty a table and keep its space |

### table.concat

```lua
table.concat(list [, sep [, i [, j]]])
```

Returns the elements `list[i]` to `list[j]` joined into one string, with `sep` between them. `sep` defaults to the empty string, `i` to 1 and `j` to `#list`. Each element must be a string or a number. When `i` is greater than `j`, the result is the empty string.

```lua
print(table.concat({ "a", "b", "c" }, ", "))      --> a, b, c
print(table.concat({ 1, 2, 3, 4 }, "-", 2, 3))    --> 2-3
```

`table.concat` is the fast way to build a long string from pieces. Collect them in a table and join them once.

Errors: `invalid value (table) at index 2 in table for 'concat'`.

### table.insert

```lua
table.insert(list, value)
table.insert(list, pos, value)
```

With two arguments, appends `value` at position `#list + 1`. With three, inserts `value` at position `pos` and moves the elements from `pos` onwards up by one position. Returns nothing.

```lua
local t = { "b", "c" }
table.insert(t, "d")          -- b c d
table.insert(t, 1, "a")       -- a b c d
print(table.concat(t, " "))   --> a b c d
```

Errors: `wrong number of arguments to 'insert'`.

### table.remove

```lua
table.remove(list [, pos])
```

Removes the element at position `pos`, which defaults to `#list`, moves the elements above it down by one, and returns the removed value. On an empty list it returns `nil`.

```lua
local t = { 1, 2, 3 }
print(table.remove(t), table.remove(t, 1), #t)   --> 3  1  1
```

### table.move

```lua
table.move(a1, f, e, t [, a2])
```

Copies the elements `a1[f]` to `a1[e]` into `a2[t]` onwards, and returns `a2`. `a2` defaults to `a1`. The ranges may overlap, because the copy is done in the correct order. This function uses `__index` and `__newindex`.

```lua
local t = table.move({ 1, 2, 3 }, 1, 3, 2)         -- shift right: 1 1 2 3
local copy = table.move({ "x", "y" }, 1, 2, 1, {})  -- a copy
print(table.concat(t, " "), copy[2])                --> 1 1 2 3  y
```

### table.sort

```lua
table.sort(list [, comp])
```

Sorts the elements `list[1]` to `list[#list]` in place. `comp(a, b)` must return `true` when `a` must come before `b`. Without it, `<` is used. The sort is not stable, so equal elements may change order.

```lua
local names = { "Cat", "ann", "Bob" }
table.sort(names)
print(table.concat(names, " "))                     --> Bob Cat ann
table.sort(names, |a, b| -> a:lower() < b:lower())
print(table.concat(names, " "))                     --> ann Bob Cat
```

`comp` must define a consistent order. In particular, `comp(a, a)` must be false.

Errors: `invalid order function for sorting`, `attempt to compare string with number` and similar errors when the elements cannot be compared. A coroutine cannot yield inside `comp`.

### table.maxn

```lua
table.maxn(t)
```

Returns the largest positive numeric key of `t`, or 0 when it has none. It visits the whole table.

```lua
print(table.maxn({ [1] = "a", [10] = "b", [2.5] = "c" }))   --> 10
```

### table.getn

```lua
table.getn(list)
```

Returns `#list`. It is kept from Lua 5.0.

### table.foreach

```lua
table.foreach(t, f)
```

Calls `f(key, value)` for each field of `t`, as `pairs` would visit them. If `f` returns a value other than `nil`, the loop stops and `table.foreach` returns that value. It is kept from Lua 5.0, but a `for` loop with `pairs` is clearer.

### table.foreachi

```lua
table.foreachi(t, f)
```

Calls `f(i, t[i])` for `i` from 1 to `#t`. If `f` returns a value other than `nil`, the loop stops and `table.foreachi` returns that value. It is kept from Lua 5.0.

### table.new

```lua
local new = require "table.new"
new(narray, nhash)
```

Returns a new, empty table with space reserved for `narray` elements in its array part and `nhash` fields in its hash part. A table that will grow large is faster to fill when its final size is given in advance. After the `require`, the function is also available as `table.new`.

```lua
local new = require "table.new"
local squares = new(1000, 0)
for i = 1, 1000 do squares[i] = i * i end
```

### table.clear

```lua
local clear = require "table.clear"
clear(t)
```

Removes every key and value from `t`, but keeps its allocated space, so that it can be filled again without growing. It is meant for a table that is shared by many references or refilled in a loop. Usually it is better to create a new table. After the `require`, the function is also available as `table.clear`.

```lua
local clear = require "table.clear"
local frame = {}
for n = 1, 3 do
  clear(frame)
  frame[1] = n
end
```

See also: [the length operator](../language/05-operators.md#length-operator), [ipairs](01-basic-functions.md#ipairs), [unpack](01-basic-functions.md#unpack).

# Expressions

An expression computes a value. This chapter describes the kinds of expression other than operators: constants, variables, table constructors, function calls, varargs and parentheses, and the rule by which Lua adjusts a list of values to the number it needs. The [operators chapter](05-operators.md) describes the operators and their precedence.

## Simple expressions

| Expression | Value |
|---|---|
| `nil`, `true`, `false` | The constants. |
| A number or string literal | The value it denotes. See [lexical structure](01-lexical-structure.md). |
| A name | The value of the local or global variable. |
| `exp.name` | The field `name` of a table. It is the same as `exp["name"]`. |
| `exp[key]` | The field with the value of `key`. |
| `...` | The extra arguments of the current function. |
| `function ... end` | A new function. See [functions](07-functions.md). |
| `\|params\| -> exp` | A short function expression. See [functions](07-functions.md#short-function-expressions). |
| `{ ... }` | A new table. See [table constructors](#table-constructors). |
| `f(args)` | A call. See [function calls](#function-calls). |
| `( exp )` | The value of `exp`, cut to one value. |

Indexing a value that is not a table, a string or a value with an `__index` metamethod is an error such as `attempt to index local 't' (a nil value)`.

## Table constructors

A table constructor creates a new table. It is a list of fields between braces, separated by commas or semicolons. A separator after the last field is allowed.

| Field | Meaning |
|---|---|
| `[k] = v` | The key is the value of the expression `k`. |
| `name = v` | The same as `["name"] = v`. |
| `v` | A positional field. The first is key 1, the next key 2, and so on. |

```lua
local point = { x = 3, y = 4 }
local list = { "a", "b", "c", }
local mixed = { 10, 20, n = 2, [100] = "far", ["two words"] = true }
print(list[2], mixed[1], mixed.n, mixed[100])   --> b  10  2  far
```

Positional fields are counted separately from the others, so in `{ 10, x = 1, 20 }` the 20 has key 2. When the last field is a positional call or `...`, all its values are added:

```lua
local function three() return 1, 2, 3 end
local t = { three() }        -- { 1, 2, 3 }
local u = { three(), 10 }    -- { 1, 10 }: the call is cut to one value
```

## Function calls

A call has the form `prefix(args)`. The prefix is a name, a field, a call, or an expression in parentheses. There are three short forms:

| Form | Meaning |
|---|---|
| `f "text"` or `f [[text]]` | A call with one string argument. |
| `f { fields }` | A call with one table argument. |
| `obj:name(args)` | A method call: `obj.name(obj, args)`, with `obj` evaluated once. |

```lua
print "hello"
local ui = require "declaritive"
local node = ui.button{ text = "OK" }
local s = ("abc"):upper()
```

The arguments are evaluated from left to right before the call. Calling a value that is not a function and has no `__call` metamethod is an error such as `attempt to call global 'pritn' (a nil value)`.

A call written as a statement on its own discards its results. A call cannot start on a new line after the function it calls when that would be ambiguous: in

```lua
local x = f
(g).y = 1
```

LuaJIT reads `f(g)` and reports `ambiguous syntax (function call x new statement)`. Put a semicolon after `f`, or keep the `(` on the same line.

### Safe navigation in calls and fields

The safe navigation operator `?.` stops an index or a call when the value before it is `nil`. It is described in the [operators chapter](05-operators.md#safe-navigation-operator).

## Varargs

`...` is the list of extra arguments of a function declared with `...` as its last parameter. A chunk is such a function. Using `...` in a function that was not declared with it causes the error `cannot use '...' outside a vararg function`.

```lua
local function show(...)
  print(select("#", ...), ...)
end
show(1, nil, 3)    --> 3  1  nil  3
```

`select("#", ...)` counts the values, including `nil`s. `{...}` collects them in a table, but `#` of that table is not reliable when the values include `nil`.

## Multiple results and adjustment

A function call and `...` can produce any number of values. Lua adjusts the number to what the place needs:

| Place | Result |
|---|---|
| The last expression in a list: arguments, the right side of an assignment or `local`, a `return`, a table constructor | Every value. |
| Any other expression in a list | The first value only, or `nil` if there is none. |
| Inside parentheses, `(f())` | The first value only. |
| An operand of an operator | The first value only. |

When a list supplies more values than there are variables, the extra values are discarded. When it supplies fewer, the remaining variables are set to `nil`.

```lua
local function two() return "a", "b" end
local x, y, z = two()          -- "a", "b", nil
local p, q = two(), "c"        -- "a", "c"
print(two(), two())            --> a  a  b
print((two()))                 --> a
```

## Evaluation order

Lua does not fix the order in which the operands of an operator, or the expressions of an assignment, are evaluated. Do not write code whose result depends on it. The arguments of a call are evaluated from left to right.

## Conditional expressions

LuaJIT has two operators that choose values, the conditional operator `?:` and the nil-coalescing operator `??`. The older idiom `cond and a or b` also works, but gives `b` whenever `a` is `false` or `nil`.

```lua
local n = 7
print(n % 2 == 0 ? "even" : "odd")    --> odd
print(nil ?? "default")               --> default
```

See [the conditional operator](05-operators.md#conditional-operator) and [the nil-coalescing operator](05-operators.md#nil-coalescing-operator).

See also: [operators](05-operators.md), [statements](06-statements.md), [functions](07-functions.md).

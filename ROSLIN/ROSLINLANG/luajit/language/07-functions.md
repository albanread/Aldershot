# Functions

A function is a value that holds a piece of code with parameters. This chapter describes how to define functions, how they receive arguments and return results, methods, closures, tail calls, iterators and LuaJIT's short function expressions.

## Defining a function

### function

```lua
function ( [params] ) body end
```

A function expression creates a new function each time it is evaluated. The usual ways to define a function are statements that assign one:

```lua
function greet(name) print("Hello, " .. name) end   -- a global
local function add(a, b) return a + b end            -- a local
local mul = function(a, b) return a * b end          -- also a local
local m = {}
function m.half(x) return x / 2 end                  -- a field
```

The parameter list is a list of names, optionally followed by `...`. A function may have at most 200 local variables, its parameters included, and 60 upvalues.

## Parameters and arguments

When a function is called, its parameters are local variables that hold the arguments. Extra arguments are discarded, and missing ones are `nil`:

```lua
local function f(a, b) return a, b end
print(f(1))          --> 1  nil
print(f(1, 2, 3))    --> 1  2
```

Lua does not check the number or the types of arguments. A function that needs them checks them itself, often with `assert` or `type`. Default values are usually given with `or` or `??`:

```lua
local function repeat_text(s, n, sep)
  n = n ?? 1
  sep = sep or ""
  return string.rep(s, n, sep)
end
print(repeat_text("ab", 3, "-"))   --> ab-ab-ab
```

### Named arguments

Lua has no named arguments, but a function that takes one table argument comes close, and the call can omit the parentheses:

```lua
local function window(opts)
  return string.format("%s %dx%d", opts.title or "Untitled", opts.w or 400, opts.h or 300)
end
print(window{ title = "Notes", w = 640 })   --> Notes 640x300
```

## Variable arguments

A function whose parameter list ends in `...` is a vararg function. `...` in its body stands for the arguments after the named ones.

```lua
local function sum(...)
  local total = 0
  for i = 1, select("#", ...) do
    total += select(i, ...)
  end
  return total
end
print(sum(1, 2, 3, 4))   --> 10
```

| Tool | What it gives |
|---|---|
| `...` | All the extra arguments, adjusted like a call. |
| `select("#", ...)` | Their number, counting `nil`s. |
| `select(n, ...)` | The arguments from the `n`th on. |
| `{...}` | A table of them. |
| `unpack(t, 1, n)` | The values of a table as separate values again. |

## Results

`return` gives a function's results. A function can return any number of values, and a function that ends without `return` returns none.

```lua
local function stats(t)
  local lo, hi = math.huge, -math.huge
  for _, v in ipairs(t) do lo = math.min(lo, v); hi = math.max(hi, v) end
  return lo, hi, #t
end
local lo, hi, n = stats{ 4, 8, 1 }
print(lo, hi, n)        --> 1  8  3
```

How many of the results are used depends on where the call appears. See [adjustment](04-expressions.md#multiple-results-and-adjustment).

## Methods

A method is a function stored in a table and called with the colon syntax. `obj:name(args)` calls `obj.name(obj, args)`. A method defined with a colon has an extra first parameter called `self`:

```lua
local account = { balance = 0 }
function account:deposit(v) self.balance += v end
account:deposit(50)
account.deposit(account, 25)   -- the same call written out
print(account.balance)         --> 75
```

Methods shared between many tables are kept in a class table and found through a metatable's `__index`. The [metatables chapter](08-metatables.md#classes-and-objects) shows the pattern.

## Closures

A function defined inside another function can use the outer function's local variables. Each time the outer function runs, a new set of those variables is created, and the inner function keeps the set it was created with. See [upvalues and closures](03-variables-and-scope.md#upvalues-and-closures).

```lua
local function make_adder(n)
  return function(x) return x + n end
end
local add5 = make_adder(5)
print(add5(10))    --> 15
```

## Recursion

A function can call itself through a name that is visible in its body: a `local function`, a global, or a field.

```lua
local function fib(n)
  if n < 2 then return n end
  return fib(n - 1) + fib(n - 2)
end
print(fib(20))     --> 6765
```

Deep recursion that is not a tail call uses stack space. When the Lua stack is exhausted, the error is `stack overflow`. The limit is about 65500 stack slots for each coroutine.

## Tail calls

A call written as `return f(args)` is a tail call. The called function replaces the caller on the stack, so the caller's frame is removed. Tail calls never overflow the stack, so a loop can be written as tail recursion:

```lua
local function count_down(n)
  if n == 0 then return "done" end
  return count_down(n - 1)
end
print(count_down(1000000))   --> done
```

A tail call leaves no trace of the caller in a traceback, and an error raised by the called function with level 2 has no line to report.

## Writing an iterator

An iterator for the generic `for` is a function that returns the next values each time it is called, and `nil` when it has no more. A closure is the simplest way to keep its state:

```lua
local function range(n, step)
  local i = 0
  step = step or 1
  return function()
    i += step
    if i <= n then return i end
  end
end
for v in range(10, 3) do io.write(v, " ") end   --> 3 6 9
```

A stateless iterator returns a function, a state and a starting value, as `ipairs` does. The `for` statement calls `f(state, control)` each turn.

## Short function expressions

```lua
|params| -> exp
|params| -> do block end
|| -> exp
name -> exp
```

A short function expression writes a small function in one line. The parameters are written between bars, or a single parameter can be written without them. After `->` comes either one expression, whose value the function returns, or a block in `do ... end`, which may use `return` as usual.

| Form | Is the same as |
|---|---|
| `\|x\| -> x * x` | `function(x) return x * x end` |
| `\|a, b\| -> a + b` | `function(a, b) return a + b end` |
| `\|\| -> 42` | `function() return 42 end` |
| `x -> x + 1` | `function(x) return x + 1 end` |
| `\|...\| -> select("#", ...)` | `function(...) return select("#", ...) end` |
| `\|t\| -> do t.n += 1; return t end` | `function(t) t.n += 1; return t end` |

```lua
local squares = {}
for i, v in ipairs{ 1, 2, 3 } do squares[i] = (|x| -> x * x)(v) end
table.sort(squares, |a, b| -> a > b)
print(table.concat(squares, " "))       --> 9 4 1

local adder = x -> y -> x + y
print(adder(2)(3))                      --> 5
```

The expression form returns exactly one value. In `local f = || -> 1, 2`, the `, 2` belongs to the `local` statement, not to the function. Use the `do` form to return several values.

The form without bars, `name -> exp`, is allowed only where an expression is expected and the name would otherwise be read as a variable.

See also: [return](06-statements.md#return), [function](06-statements.md#function), [select](../library/01-basic-functions.md#select).

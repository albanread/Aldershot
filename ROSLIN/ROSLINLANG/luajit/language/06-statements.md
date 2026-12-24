# Statements

A chunk and every block are lists of statements, run in order. This chapter describes each statement. Statements may be separated by semicolons, but need not be.

## Blocks and chunks

A block is a list of statements. These are blocks: a whole chunk, the body of a function, the body of `do`, `while`, `repeat` and `for`, and each part of an `if`. A block is also the unit of scope, so a [local variable](03-variables-and-scope.md#local-variables) lasts to the end of the block that declares it.

`return`, `break` and `continue` must be the last statement in their block. To leave from the middle of a block, wrap the statement in its own block: `do return end`.

## Assignment

```lua
var1 [, var2 ...] = exp1 [, exp2 ...]
```

Assignment evaluates all the expressions on the right, then assigns the values to the variables on the left. A variable is a local, a global, or a table field written `t.name` or `t[key]`.

```lua
local a, b = 1, 2
a, b = b, a            -- swaps a and b
local t = {}
t.x, t["y"] = 10, 20
```

The values are adjusted to the number of variables. Extra values are discarded, and missing values are `nil`. When the last expression is a call or `...`, all its values are used. See [adjustment](04-expressions.md#multiple-results-and-adjustment).

Assigning to a table field calls the `__newindex` metamethod when the field is absent and the table has one. Assigning to a [const](#const) variable is a compile-time error.

## Compound assignment

```lua
var += exp      var -= exp      var *= exp      var /= exp      var %= exp
var &= exp      var |= exp      var ~= exp
var <<= exp     var >>= exp     var ~>>= exp
var ..= exp
```

A compound assignment applies an operator to a variable and a value and stores the result in the variable. `x += 1` is `x = x + 1`, except that a table and key in `var` are evaluated once.

| Statement | Means |
|---|---|
| `x += e` | `x = x + e` |
| `x -= e` | `x = x - e` |
| `x *= e` | `x = x * e` |
| `x /= e` | `x = x / e` |
| `x %= e` | `x = x % e` |
| `x &= e` | `x = x & e` |
| `x \|= e` | `x = x \| e` |
| `x ~= e` | `x = x ~ e`, exclusive or |
| `x <<= e` | `x = x << e` |
| `x >>= e` | `x = x >> e` |
| `x ~>>= e` | `x = x ~>> e` |
| `x ..= e` | `x = x .. e` |

There is no `^=`. `x ~= e` as a statement is exclusive-or assignment, but in an expression `~=` is "not equal". A compound assignment takes exactly one variable and one expression, and the operator and `=` must be written together, so `x + = 1` is an error. A compound assignment does not call any special metamethod. It calls the operator's own metamethod, such as `__add`.

```lua
local n = 10
n += 5; n *= 2
local s = "ab"
s ..= "c"
local t = { count = 0 }
t.count += 1
print(n, s, t.count)   --> 30  abc  1
```

## Function calls as statements

```lua
f(args)
obj:method(args)
```

A call can be a statement on its own. Its results are discarded. See [function calls](04-expressions.md#function-calls).

## local

```lua
local name1 [, name2 ...] [= exp1 [, exp2 ...]]
local function name (params) body end
```

Declares local variables and gives them values. Without `=`, every variable is `nil`. The variables become visible in the statement after the declaration, so `local x = x` gives the new `x` the value of an outer `x`. `local function` makes the name visible inside the function's own body. See [local variables](03-variables-and-scope.md#local-variables).

```lua
local width, height = 640, 360
local function clamp(v, lo, hi) return math.max(lo, math.min(hi, v)) end
```

## const

```lua
const name1 [, name2 ...] [= exp1 [, exp2 ...]]
const function name (params) body end
```

Declares local variables that cannot be assigned again. It is otherwise the same as `local`. `const` is a keyword only when a name or `function` follows it. See [constants](03-variables-and-scope.md#constants).

```lua
const MAX = 100
```

Errors: `attempt to assign to const variable 'MAX'`, `attempt to re-declare const variable 'MAX'`.

## function

```lua
function name (params) body end
function name.field.field (params) body end
function name:method (params) body end
```

Assigns a new function to a variable or a table field. The colon form adds a first parameter called `self`. The statement `function t.a.b:m (x) end` is the same as `t.a.b.m = function (self, x) end`. See [functions](07-functions.md).

```lua
local shapes = {}
function shapes.square(n) return n * n end
function shapes:count() return 1 end
```

## do

```lua
do
  block
end
```

Runs the block. It is used to limit the scope of local variables, or to put a `return` or `break` in the middle of other statements.

```lua
do
  local tmp = 42
  print(tmp)
end
-- tmp is not visible here
```

## while

```lua
while exp do
  block
end
```

Tests `exp`, and while it is true, runs the block and tests again. When `exp` is false at the start, the block never runs.

```lua
local n = 1
while n < 1000 do n = n * 2 end
print(n)   --> 1024
```

## repeat

```lua
repeat
  block
until exp
```

Runs the block, then tests `exp`, and repeats until it is true. The block always runs at least once. The condition can use the local variables declared in the block.

```lua
local tries = 0
repeat
  tries += 1
  local roll = math.random(6)
until roll == 6
print("took " .. tries)
```

## if

```lua
if exp then
  block
{elseif exp then
  block}
[else
  block]
end
```

Runs the block of the first `if` or `elseif` whose expression is true, or the `else` block when none is. There may be any number of `elseif` parts, and at most one `else` part, which must be last.

```lua
local function sign(x)
  if x > 0 then return 1
  elseif x < 0 then return -1
  else return 0 end
end
```

## Numeric for

```lua
for name = start, limit [, step] do
  block
end
```

Runs the block for each value of `name` from `start` to `limit` in steps of `step`. The step is 1 when it is omitted. The three expressions are evaluated once, before the loop starts, and must be numbers.

- With a positive step the loop runs while `name <= limit`, and with a negative step it runs while `name >= limit`.
- The loop variable is a new local in each turn. Changing it inside the block does not change the count.
- A step of 0 makes the loop run for ever.

```lua
for i = 1, 3 do io.write(i, " ") end          --> 1 2 3
for i = 10, 1, -3 do io.write(i, " ") end     --> 10 7 4 1
for x = 0, 1, 0.25 do io.write(x, " ") end    --> 0 0.25 0.5 0.75 1
```

Errors: `'for' initial value must be a number`, `'for' limit must be a number`, `'for' step must be a number`.

## Generic for

```lua
for name1 [, name2 ...] in explist do
  block
end
```

Runs the block once for each set of values an iterator returns. `explist` is evaluated once and adjusted to three values: an iterator function `f`, a state `s` and a control value `c`. Each turn calls `f(s, c)`. The loop ends when the first result is `nil`. Otherwise the results are assigned to the names, the first result becomes the new control value, and the block runs.

```lua
for i, v in ipairs({ "a", "b" }) do print(i, v) end
for k, v in pairs({ x = 1 }) do print(k, v) end
for line in io.lines("/etc/hostname") do print(line) end
for word in ("one two"):gmatch("%a+") do print(word) end
```

The library iterators are `pairs`, `ipairs`, `io.lines`, `file:lines`, `string.gmatch` and `riscos.dir`. The [functions chapter](07-functions.md#writing-an-iterator) shows how to write one.

## break

```lua
break
```

Leaves the innermost `while`, `repeat` or `for` loop. It must be the last statement in its block. Outside a loop it causes the error `no loop to break`.

```lua
for i = 1, 10 do
  if i * i > 20 then break end
  io.write(i, " ")
end                     --> 1 2 3 4
```

## continue

```lua
continue
```

Ends the current turn of the innermost loop and starts the next one. In a `while` or `for` loop the next turn starts with the loop's test or step. In a `repeat` loop it jumps to the `until` test.

`continue` is a soft keyword. It is the statement only when it is the last statement of its block, followed by `end`, `else`, `elseif`, `until` or the end of the chunk. Anywhere else the word is an ordinary name, so `continue;` with a semicolon is read as the start of an assignment. Outside a loop it causes the error `no loop to continue`.

```lua
for i = 1, 6 do
  if i % 2 == 1 then continue end
  io.write(i, " ")
end                     --> 2 4 6
```

## goto

```lua
goto name
```

Jumps to the label `name`. A label is written `::name::` and marks a place in a block. A `goto` can jump to any visible label, that is, one in its own block or in an enclosing block of the same function. It cannot jump into a block, out of a function, or into the scope of a local variable.

`goto` is a keyword only when a name follows it.

```lua
for i = 1, 3 do
  for j = 1, 3 do
    if i * j == 4 then goto found end
  end
end
print("not found")
::found::
```

| Mistake | Error |
|---|---|
| No label of that name is visible | `undefined label 'name'` |
| Two labels of the same name in one block | `duplicate label 'name'` |
| Jumping past a `local` into its scope | `<goto name> jumps into the scope of local 'x'` |

### Labels

```lua
::name::
```

A label is a statement that marks a place for `goto`. It does nothing when it is reached.

## return

```lua
return [exp1 [, exp2 ...]]
```

Ends the current function and returns its results. At the top level of a chunk it ends the chunk, and the values are the chunk's results, which `require` and `dofile` pass on. `return` must be the last statement of its block.

```lua
local function divide(a, b)
  if b == 0 then return nil, "division by zero" end
  return a / b
end
print(divide(1, 0))   --> nil  division by zero
```

`return f(x)` is a tail call, in which the called function replaces the caller, so tail calls can recurse without limit. See [tail calls](07-functions.md#tail-calls).

See also: [expressions](04-expressions.md), [functions](07-functions.md), [keywords](../appendix/04-keywords-and-tokens.md).

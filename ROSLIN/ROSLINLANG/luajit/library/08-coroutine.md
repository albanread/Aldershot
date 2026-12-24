# The coroutine library

The `coroutine` library creates and controls coroutines. Its functions are fields of the global table `coroutine`. The [coroutines chapter](../language/10-coroutines.md) explains what a coroutine is and how its states change.

| Function | Purpose |
|---|---|
| [coroutine.create](#coroutinecreate) | Create a coroutine from a function |
| [coroutine.resume](#coroutineresume) | Start or continue a coroutine |
| [coroutine.yield](#coroutineyield) | Suspend the running coroutine |
| [coroutine.status](#coroutinestatus) | The state of a coroutine |
| [coroutine.running](#coroutinerunning) | The running coroutine |
| [coroutine.isyieldable](#coroutineisyieldable) | Whether the running code can yield |
| [coroutine.wrap](#coroutinewrap) | A coroutine as a function |

### coroutine.create

```lua
coroutine.create(f)
```

Returns a new coroutine, a value of type `thread`, whose body is the function `f`. The coroutine is suspended until it is first resumed.

```lua
local co = coroutine.create(function(a) print("got", a) end)
print(type(co), coroutine.status(co))   --> thread  suspended
```

Errors: `bad argument #1 to 'create' (function expected, got nil)`.

### coroutine.resume

```lua
coroutine.resume(co, ...)
```

Starts or continues the coroutine `co`. On the first resume, the arguments are passed to its function. On later resumes, they become the results of the `coroutine.yield` that suspended it.

Returns `true` followed by the values passed to `yield`, or by the function's results when it ends. If the coroutine raises an error, returns `false` and the error value. The coroutine is then dead.

```lua
local co = coroutine.create(function(x)
  local y = coroutine.yield(x * 2)
  return x + y
end)
print(coroutine.resume(co, 5))    --> true  10
print(coroutine.resume(co, 1))    --> true  6
print(coroutine.resume(co))       --> false  cannot resume dead coroutine
```

Errors returned: `cannot resume dead coroutine`, `cannot resume non-suspended coroutine` (a coroutine that is running or that resumed another).

### coroutine.yield

```lua
coroutine.yield(...)
```

Suspends the running coroutine. The values given become the results of the `coroutine.resume` that ran it. When it is resumed again, `yield` returns the values passed to that resume.

A coroutine can yield from inside `pcall`, `xpcall`, metamethods and `for` iterators. It cannot yield from inside a C function such as `table.sort`'s comparison, nor from the main program.

Errors: `attempt to yield across C-call boundary`.

### coroutine.status

```lua
coroutine.status(co)
```

Returns the state of `co` as a string:

| State | Meaning |
|---|---|
| `"suspended"` | Not started, or stopped in `yield`. It can be resumed. |
| `"running"` | It is the coroutine that called `status`. |
| `"normal"` | It is active but not running, because it resumed another coroutine. |
| `"dead"` | Its function has ended or raised an error. |

### coroutine.running

```lua
coroutine.running()
```

Returns the running coroutine, or `nil` when called from the main program.

```lua
print(coroutine.running())                                  --> nil
coroutine.wrap(function() print(type(coroutine.running())) end)()   --> thread
```

### coroutine.isyieldable

```lua
coroutine.isyieldable()
```

Returns `true` when the running code is inside a coroutine and can yield, and `false` otherwise.

### coroutine.wrap

```lua
coroutine.wrap(f)
```

Creates a coroutine with body `f` and returns a function. Each call of the function resumes the coroutine with the call's arguments and returns the values it yields or returns, without the leading `true`. An error in the coroutine is raised again in the caller. Calling the function after the coroutine has ended raises the error `cannot resume dead coroutine`.

```lua
local gen = coroutine.wrap(function()
  for i = 1, 3 do coroutine.yield(i) end
end)
print(gen(), gen(), gen())   --> 1  2  3
```

`coroutine.wrap` makes a good iterator for the generic `for`, because the loop ends when the function returns nothing.

See also: [coroutines](../language/10-coroutines.md).

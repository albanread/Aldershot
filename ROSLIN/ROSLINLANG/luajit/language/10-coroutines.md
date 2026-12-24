# Coroutines

A coroutine is a function that can stop part way through, return values to the code that started it, and later continue from where it stopped. Coroutines are cooperative, which means that only one runs at a time and a coroutine runs until it yields or ends. They are not operating system threads, and they never run in parallel.

Coroutines suit generators, which produce a sequence of values one at a time, and programs that must wait for events without losing their place, such as a game's animation.

## The life of a coroutine

```mermaid
stateDiagram-v2
    [*] --> suspended : coroutine.create
    suspended --> running : coroutine.resume
    running --> suspended : coroutine.yield
    running --> normal : it resumes another coroutine
    normal --> running : that coroutine yields or ends
    running --> dead : the function returns
    running --> dead : an error is raised
    dead --> [*]
```

`coroutine.status` returns the state as one of the strings `"suspended"`, `"running"`, `"normal"` and `"dead"`.

## Creating and resuming

`coroutine.create(f)` creates a coroutine from a function and returns it, suspended, as a value of type `thread`. `coroutine.resume(co, ...)` starts or continues it:

1. The first resume calls `f` with the arguments of the resume.
2. When the coroutine calls `coroutine.yield(...)`, the resume returns `true` and the values given to `yield`.
3. The next resume continues the coroutine from the `yield`, and the values given to that resume become the results of `yield`.
4. When `f` returns, the resume returns `true` and `f`'s results, and the coroutine is dead.
5. If the coroutine raises an error, the resume returns `false` and the error value, and the coroutine is dead.

```lua
local co = coroutine.create(function(a, b)
  print("start", a, b)
  local c = coroutine.yield(a + b)
  print("got", c)
  return "finished"
end)

print(coroutine.resume(co, 1, 2))   --> start 1 2, then: true  3
print(coroutine.resume(co, "x"))    --> got x, then: true  finished
print(coroutine.resume(co))         --> false  cannot resume dead coroutine
```

## Generators with coroutine.wrap

`coroutine.wrap(f)` creates a coroutine and returns a function that resumes it. Calling the function returns the yielded values directly, and an error inside the coroutine is raised again in the caller. This makes a neat iterator:

```lua
local function permutations(t, n)
  n = n or #t
  if n <= 1 then
    coroutine.yield(t)
  else
    for i = 1, n do
      t[n], t[i] = t[i], t[n]
      permutations(t, n - 1)
      t[n], t[i] = t[i], t[n]
    end
  end
end

for p in coroutine.wrap(|| -> permutations({ "a", "b", "c" })) do
  print(table.concat(p))
end
```

The loop prints the six orderings of `a`, `b` and `c`.

## Yielding across calls

LuaJIT's virtual machine is fully resumable. A coroutine can yield from inside a `pcall`, an `xpcall`, an iterator of a `for` loop and a metamethod, which standard Lua 5.1 does not allow. It cannot yield across a C function that does not expect it, which causes the error `attempt to yield across C-call boundary`.

```lua
local co = coroutine.wrap(function()
  pcall(function() coroutine.yield(1) end)
  return 2
end)
print(co(), co())      --> 1  2
```

## The main program

The main program is not a coroutine. In it, `coroutine.running()` returns `nil` and `coroutine.isyieldable()` returns `false`, and calling `coroutine.yield` causes the error `attempt to yield across C-call boundary`. Yielding inside a comparison function given to `table.sort` causes the same error.

## Coroutines and events

A desktop or game program can keep each moving part in its own coroutine and resume each one once a frame:

```lua
local function mover(name, step)
  return coroutine.wrap(function()
    local x = 0
    while true do
      x += step
      coroutine.yield(name .. " at " .. x)
    end
  end)
end

local parts = { mover("ship", 2), mover("rock", 5) }
for frame = 1, 3 do
  for _, p in ipairs(parts) do print(frame, p()) end
end
```

With the [game pane](../riscos/05-gamepane.md), the loop body would draw each part and call `pane:wait()` once a frame.

See also: [the coroutine library](../library/08-coroutine.md).

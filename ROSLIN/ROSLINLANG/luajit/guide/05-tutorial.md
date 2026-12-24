# A tutorial

This tutorial introduces Lua on ROSLIN in short steps. Each step is a small program that you can type at the [prompt](03-the-prompt.md) or save in a Lua file and run with `*LuaJIT`. The steps build from values and functions to tables, files, RISC OS calls, a desktop window and the game pane.

## 1. Values and variables

Lua has numbers, strings, booleans, `nil`, tables and functions. A variable can hold any of them. A variable is global unless you declare it `local`.

```lua
local name = "Ada"
local year = 1843
local done = false
print(name, year, done, nothing)   --> Ada  1843  false  nil
print(type(name), type(year))       --> string  number
```

A comment starts with `--` and runs to the end of the line. `..` joins strings, and a number is converted to a string when it is joined:

```lua
print("Year " .. year)               --> Year 1843
print(10 / 4, 2 ^ 10, 7 % 3)         --> 2.5  1024  1
```

All numbers are double-precision floating point. Whole numbers up to 2^53 are exact.

## 2. Making decisions and loops

```lua
for i = 1, 5 do
  if i % 2 == 0 then
    print(i .. " is even")
  elseif i == 5 then
    print("five")
  else
    print(i .. " is odd")
  end
end

local n = 1
while n < 100 do n = n * 2 end
print(n)                              --> 128
```

Only `false` and `nil` count as false. The number 0 and the empty string count as true.

LuaJIT adds some short forms. `+=` and the other compound assignments change a variable in place, `continue` starts the next iteration of a loop, and `?:` chooses between two values:

```lua
local total = 0
for i = 1, 10 do
  if i % 3 == 0 then continue end
  total += i
end
print(total, total > 30 ? "big" : "small")   --> 37  big
```

## 3. Functions

```lua
local function hypot(a, b)
  return math.sqrt(a * a + b * b)
end
print(hypot(3, 4))                    --> 5

local function minmax(...)
  local lo, hi = math.huge, -math.huge
  for _, v in ipairs({...}) do
    lo, hi = math.min(lo, v), math.max(hi, v)
  end
  return lo, hi
end
print(minmax(4, 9, 1, 7))             --> 1  9
```

A function can return several values, and `...` stands for the arguments a function was given. A function is a value, so it can be stored and passed. A short function expression defines a small function on one line:

```lua
local square = |x| -> x * x
print(square(12))                     --> 144
```

## 4. Tables

A table is Lua's only data structure. It maps keys to values. A table with keys 1, 2, 3 ... is a list, and `#` returns its length.

```lua
local fruit = { "apple", "pear", "plum" }
fruit[#fruit + 1] = "fig"
for i, f in ipairs(fruit) do print(i, f) end

local ages = { ann = 31, bob = 27 }
ages.cat = 40
for name, age in pairs(ages) do print(name, age) end

table.sort(fruit)
print(table.concat(fruit, ", "))      --> apple, fig, pear, plum
```

`pairs` visits every key in no fixed order. `ipairs` visits 1, 2, 3 ... until the first `nil`.

## 5. Objects with methods

A table can hold functions, and the colon syntax passes the table itself as the first argument, `self`. A metatable with `__index` lets many tables share one set of methods:

```lua
local Counter = {}
Counter.__index = Counter

function Counter.new(start)
  return setmetatable({ n = start or 0 }, Counter)
end

function Counter:add(k)
  self.n += k or 1
  return self
end

local c = Counter.new(10)
c:add():add(5)
print(c.n)                            --> 16
```

The [metatables chapter](../language/08-metatables.md) explains how `__index` works.

## 6. Strings and patterns

```lua
local line = "width=640 height=360"
for key, value in line:gmatch("(%a+)=(%d+)") do
  print(key, tonumber(value) * 2)
end
print(("Hello"):upper(), ("Hello"):rep(2, "-"))  --> HELLO  Hello-Hello
print(string.format("%-8s|%5.2f|%04d", "pi", math.pi, 42))
```

Lua's patterns are simpler than regular expressions. The [patterns chapter](../library/03-patterns.md) lists them.

## 7. Errors

`error` raises an error, and `pcall` calls a function and catches any error it raises:

```lua
local function parse(text)
  local n = tonumber(text)
  if not n then error("not a number: " .. text) end
  return n
end

local ok, result = pcall(parse, "12x")
print(ok, result)
```

`pcall` returns `false` and the message. The message starts with the chunk's name and the line of the `error` call, such as `/home/user/Parse,18c:3: not a number: 12x`.

## 8. Reading and writing files

Lua's `io` library takes Linux paths. Your home directory, which the Filer shows as the disc Home, is `os.getenv("HOME")`:

```lua
local path = os.getenv("HOME") .. "/notes.txt"

local f = assert(io.open(path, "w"))
f:write("first line\n", "second line\n")
f:close()

for line in io.lines(path) do
  print("> " .. line)
end
```

A file created this way has no type suffix. The desktop still shows it as a Text file, because ROSLIN gives a file whose name ends in `.txt` the type Text (&FFF). A name with no such ending, such as `notes`, is shown as Data (&FFD). Name it `notes,fff` to make it a Text file. The [files chapter](../riscos/03-files-and-paths.md) shows how to use RISC OS names and file types.

## 9. Calling RISC OS

The `riscos` library makes SWI calls, RISC OS's system calls. `riscos.sys` takes the SWI's name and the values for its registers, and returns the eight registers from the call:

```lua
local riscos = require "riscos"

local t = riscos.sys("OS_ReadMonotonicTime")
print(string.format("Up for %.1f seconds", t / 100))

riscos.sys("OS_CLI", "Echo Hello from a * command")

for leaf, ftype in riscos.dir("<LuaJIT$Dir>") do
  print(string.format("%-12s &%03X", leaf, ftype))
end
```

When a SWI fails, `riscos.sys` returns `nil` and the RISC OS error message. The [SWI chapter](../riscos/02-swi-calls.md) has more examples.

## 10. A desktop window

The `declaritive` module builds a window from a table that describes it. This program shows a field, a button and a line of text, and changes the text when you click the button:

```lua
local ui = require "declaritive"

local app = ui.app("Greeter")
local win = app:window{ title = "Greeter",
  ui.stack{
    ui.input{ id = "name", value = "world" },
    ui.text{ id = "msg", text = "Type a name and click Greet" },
    ui.button{ text = "Greet", event = "greet", default = true } } }

app:on("greet", function()
  win:set("msg", "text", "Hello, " .. win:get("name", "value"))
end)
app:run()
```

Save it as a Lua file and double-click it. The program ends when you close the window. The [Declaritive chapter](../riscos/04-declaritive.md) lists the node types and the methods.

## 11. The game pane

The `gamepane` module draws on `!GamePane`'s 640 x 360 picture at 60 frames a second. This program moves a square across the pane. Save it as a Lua file, then drop it on `!GamePane`:

```lua
local gp = require "gamepane"
local pane = gp.attach()
pane:colour(1, 255, 200, 0)          -- colour 1 is gold

local x = 0
while true do
  pane:begin()
  pane:clear(0)
  pane:rect(x, 160, 40, 40, 1)
  pane:text(8, 8, "Space stops", 255, 255, 255)
  pane:finish()
  pane:wait()
  x = (x + 2) % 640
  if pane:key(-99) then break end    -- -99 is Space
end
```

The [game pane chapter](../riscos/05-gamepane.md) describes every method.

## Where to go next

- The [language reference](../language/01-lexical-structure.md) describes the language exactly.
- The [library reference](../library/01-basic-functions.md) describes every built-in function.
- The [riscos library](../riscos/01-the-riscos-library.md) describes the RISC OS side.

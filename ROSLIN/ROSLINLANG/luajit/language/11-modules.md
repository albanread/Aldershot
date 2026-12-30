# Modules

A module is a piece of Lua code that other code loads by name with `require`. A module is usually a file that returns a table of functions. This chapter describes how `require` finds a module on ROSLIN, and how to write one.

## Loading a module

```lua
local riscos = require "riscos"
local ui = require "declaritive"
local mylib = require "mylib"
```

`require(name)` performs these steps:

1. If `package.loaded[name]` is set, it returns that value immediately. Each module is loaded only once.
2. Otherwise it asks each function in `package.loaders` in turn to find a loader for `name`.
3. It calls the loader with `name`. The loader runs the module's code.
4. It stores the loader's result in `package.loaded[name]`, or `true` when the result is `nil` and the module has not stored anything there itself, and returns it.

```mermaid
flowchart TD
    A["require name"] --> B{"In package.loaded?"}
    B -- yes --> C["Return the stored value"]
    B -- no --> D["Try package.preload"]
    D --> E["Try each template on package.path"]
    E --> F["Try package.cpath"]
    F --> G{"Loader found?"}
    G -- no --> H["Error: module not found"]
    G -- yes --> I["Call the loader"]
    I --> J["Store the result in package.loaded"]
    J --> C
```

When no loader is found, the error lists every place that was tried:

```text
module 'mylib' not found:
	no field package.preload['mylib']
	no file '/disc/Apps/!LuaJIT/lib/mylib.lua'
	no file './mylib.lua'
	...
```

## The searchers

`package.loaders` contains four searchers, tried in this order:

| Order | Searcher | What it looks for |
|---|---|---|
| 1 | Preload | A function in `package.preload[name]`. The `riscos` library is found here. |
| 2 | Lua | A Lua file on `package.path`. |
| 3 | C | A C library on `package.cpath`. |
| 4 | All-in-one | A C library for the first part of a dotted name, on `package.cpath`. |

LuaJIT's own built-in modules, `ffi`, `jit.util`, `jit.profile`, `string.buffer`, `table.new` and `table.clear`, are already in `package.loaded` or `package.preload`, so they always load.

`luajit` on ROSLIN is a static program and cannot load C libraries, so the C searchers find nothing that works. All modules beyond the built-in ones are Lua files.

## The search path

`package.path` is a list of templates separated by semicolons. Each `?` in a template is replaced by the module's name, with each `.` in the name converted to `/`. The first file that can be opened is loaded.

On ROSLIN the path starts with the `lib` directory inside `!LuaJIT`, followed by LuaJIT's default templates:

```text
<LuaJIT$Dir as a Linux path>/lib/?.lua;./?.lua;/usr/local/share/luajit-2.1/?.lua;/usr/local/share/lua/5.1/?.lua;/usr/local/share/lua/5.1/?/init.lua
```

- `lib/?.lua` finds the modules supplied with `!LuaJIT`: `declaritive`, `scene3d`, `tk`, `gamepane`, `gamepad` and `gamekit`.
- `./?.lua` finds a module in the Linux working directory of the program.
- The `/usr/local` templates find modules installed for LuaJIT in the usual Linux places.

The templates are Linux paths. A RISC OS name such as `Declaritive:?` in `package.path` is tried as a Linux file name and is never found. When the Linux environment variable `LUA_PATH` is set, it replaces LuaJIT's default templates, and a `;;` in it stands for the default. The `lib` directory is still placed first.

### Adding a directory

To load modules from your own directory, add it to the front of `package.path`:

```lua
local here = arg[0]:match("^(.*)/[^/]*$") or "."
package.path = here .. "/?.lua;" .. here .. "/?,18c;" .. package.path
local helpers = require "helpers"
```

`arg[0]` is the script's name as typed, so this works when the script was started with a Linux path. The second template finds a module saved as a Lua file with the type suffix, `helpers,18c`. To work from a RISC OS name, convert it first, as described in [files and path names](../riscos/03-files-and-paths.md).

A module name with dots names a file in a subdirectory, so `require "games.board"` looks for `games/board.lua`.

## Writing a module

A module is a chunk that returns a value, usually a table of its public functions. Its local variables and functions stay private.

```lua
-- geometry.lua: a module of plane geometry
local M = {}

local function square(x) return x * x end   -- private

function M.distance(x1, y1, x2, y2)
  return math.sqrt(square(x2 - x1) + square(y2 - y1))
end

function M.midpoint(x1, y1, x2, y2)
  return (x1 + x2) / 2, (y1 + y2) / 2
end

return M
```

Save it as `geometry.lua` in a directory on the path, then:

```lua
local geo = require "geometry"
print(geo.distance(0, 0, 3, 4))   --> 5
```

`require` passes the module's name to the chunk as its first vararg, so a module can find its own name with `local name = ...`.

### The module function

`module(name [, ...])` is the Lua 5.1 way to write a module. It creates a table for `name`, stores it in `package.loaded[name]` and in a global of that name, and makes it the environment of the rest of the chunk, so the chunk's globals become the module's fields. Passing `package.seeall` lets the module also see the global table. New code should return a table instead.

```lua
module("counter", package.seeall)
local n = 0
function next_value() n = n + 1; return n end
```

## Preloading a module

A program can register a loader for a name without a file, which is how `luajit` provides `riscos`:

```lua
package.preload["settings"] = function()
  return { width = 640, height = 360 }
end
local s = require "settings"
print(s.width)   --> 640
```

## Reloading a module

Because `require` returns the stored value, a changed file is not read again. To load it afresh, clear its entry first:

```lua
package.loaded["geometry"] = nil
local geo = require "geometry"
```

See also: [the package library](../library/10-package.md), [require](../library/10-package.md#require), [dofile](../library/01-basic-functions.md#dofile).

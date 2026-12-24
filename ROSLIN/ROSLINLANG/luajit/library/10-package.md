# The package library

The `package` library loads modules. It provides the global functions `require` and `module`, and the table `package` that contains the search paths and the modules already loaded. The [modules chapter](../language/11-modules.md) explains how to write and find a module on ROSLIN.

| Name | Purpose |
|---|---|
| [require](#require) | Load a module by name |
| [module](#module) | Make the rest of a chunk into a module |
| [package.path](#packagepath) | Where Lua modules are searched for |
| [package.cpath](#packagecpath) | Where C modules are searched for |
| [package.loaded](#packageloaded) | The modules already loaded |
| [package.preload](#packagepreload) | Loaders registered by name |
| [package.loaders](#packageloaders) | The searchers that `require` tries |
| [package.searchpath](#packagesearchpath) | Search a path for a name |
| [package.loadlib](#packageloadlib) | Load a C library |
| [package.seeall](#packageseeall) | Let a module see the globals |
| [package.config](#packageconfig) | The path syntax |

### require

```lua
require(name)
```

Loads the module `name` and returns its value. If `package.loaded[name]` is already set, returns it without loading anything. Otherwise it tries each searcher in `package.loaders` until one finds a loader, calls the loader with `name`, and stores and returns its result. When a loader returns nothing, `true` is stored, unless the loader set `package.loaded[name]` itself.

```lua
local riscos = require "riscos"
local ffi = require "ffi"
local gp = require "gamepane"
```

Errors: `module 'name' not found:` followed by a line for each place tried; any error raised while the module runs; `loop or previous error loading module 'name'` when a module requires itself while it is loading.

See also: [modules](../language/11-modules.md).

### module

```lua
module(name [, ...])
```

Creates a module table for `name` and sets it up in the manner of Lua 5.1 modules. It finds `package.loaded[name]`, or a global table of that name, or creates a new table, and stores it in both places, with a dotted name making nested tables. It sets its fields `_NAME` to the name, `_M` to the table itself and `_PACKAGE` to the name up to and including its last dot (`shapes.` for `shapes.two`). Finally, it makes the table the environment of the calling chunk. Each further argument is a function that is applied to the module table, such as `package.seeall`.

```lua
module("shapes", package.seeall)
function area(w, h) return w * h end   -- shapes.area
```

Errors: `name conflict for module 'name'` when a field on the way is not a table.

### package.path

A string of templates separated by `;`, in which `require` looks for Lua modules. Each `?` is replaced by the module name with its dots replaced by `/`. On ROSLIN it starts with the `lib` directory of `!LuaJIT`:

```text
<the program's directory>/lib/?.lua;./?.lua;/usr/local/share/luajit-2.1/?.lua;/usr/local/share/lua/5.1/?.lua;/usr/local/share/lua/5.1/?/init.lua
```

The templates are Linux paths. Change the string to change the search.

```lua
package.path = "/home/user/lua/?.lua;" .. package.path
```

### package.cpath

A string of templates in which `require` looks for C modules. This is LuaJIT's default:

```text
./?.so;/usr/local/lib/lua/5.1/?.so;/usr/local/lib/lua/5.1/loadall.so
```

The `luajit` program on ROSLIN is linked statically, so it cannot load C modules found on this path.

### package.loaded

A table of the modules already loaded, by name. `require` stores each module here, and checks here first. The standard libraries are here too, so `package.loaded.string` is `string`. Setting an entry to `nil` makes the next `require` load the module again.

```lua
print(package.loaded.math == math)   --> true
```

### package.preload

A table of loader functions by module name. The first searcher calls `package.preload[name]` when it is set. `luajit` registers `riscos` here, and LuaJIT registers `ffi`, `jit.util`, `jit.profile`, `string.buffer`, `table.new` and `table.clear`.

```lua
package.preload.colours = function() return { red = 0x0000FF } end
print(require("colours").red)   --> 255
```

### package.loaders

The list of searchers that `require` tries in order. Each is called with the module name and returns a loader function, or a string that explains why it found nothing.

| Index | Searcher |
|---|---|
| 1 | `package.preload` |
| 2 | Lua files on `package.path` |
| 3 | C libraries on `package.cpath` |
| 4 | The all-in-one C searcher, for the first part of a dotted name |

A program can add its own searcher, for example one that reads modules from a RISC OS directory.

```lua
table.insert(package.loaders, 2, function(name)
  local path = os.getenv("HOME") .. "/LuaLib/" .. name .. ",18c"
  local f = loadfile(path)
  return f or ("\n\tno file '" .. path .. "'")
end)
```

### package.searchpath

```lua
package.searchpath(name, path [, sep [, rep]])
```

Looks for `name` in the templates of `path`, replacing each `sep` in the name (default `.`) by `rep` (default `/`). Returns the first file name that can be opened for reading, or `nil` and a message that lists every name tried.

```lua
print(package.searchpath("gamepane", package.path))
```

### package.loadlib

```lua
package.loadlib(library, funcname)
```

Loads the C library `library` dynamically and returns its C function `funcname` as a Lua function. When `funcname` is `"*"`, it only links the library. On failure, returns `nil`, a message, and `"open"` or `"init"` to say which step failed. The static `luajit` program on ROSLIN cannot load shared libraries.

### package.seeall

```lua
package.seeall(module)
```

Gives the table `module` a metatable whose `__index` is the global table, so that code inside a module made by `module` can still use the globals. It is used as an argument to `module`.

### package.config

A string that describes the path syntax, one item per line: the directory separator `/`, the template separator `;`, the substitution mark `?`, the executable's directory mark `!`, and the mark `-` that ends the part of a name ignored when making a C function name.

See also: [modules](../language/11-modules.md), [loadfile](01-basic-functions.md#loadfile).

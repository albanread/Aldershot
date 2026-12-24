# The ffi library

The FFI library, short for foreign function interface, lets Lua code declare C types and work with C data: numbers of exact sizes, structures, arrays and pointers. These values are of type `cdata`. In `!LuaJIT` each operation on C data is a call of the library, even in compiled code, so it is slower than the same operation on a Lua number or table.

```lua
local ffi = require "ffi"
```

`ffi` is not a global until you require it.

## The FFI on ROSLIN

`luajit` on ROSLIN is a static Linux program. That has two consequences:

- C data works fully: `ffi.cdef` for types, `ffi.new`, `ffi.cast`, structures, arrays, pointers, 64-bit integers, metatypes and finalisers.
- Calling C functions by name does not work. A static program has no dynamic loader to look names up, so `ffi.C.name` raises `Symbol not found: name`, and `ffi.load` cannot load shared libraries. A program made by [*LuaJIT -build](../guide/01-the-application.md#luajit--build) can call the C library's functions, because the compiler links those that its `ffi.cdef` strings name. In a script, use `riscos.sys` to reach the system instead.

C data is still useful with the `riscos` library: an FFI array is a block of memory whose address can be passed to a SWI. See [memory for SWIs](#memory-for-swis).

| Function | Purpose |
|---|---|
| [ffi.cdef](#fficdef) | Declare C types |
| [ffi.new](#ffinew) | Create new C data |
| [ffi.typeof](#ffitypeof) | A C type as a value |
| [ffi.cast](#fficast) | Convert to a C type |
| [ffi.metatype](#ffimetatype) | Give a C type methods and operators |
| [ffi.gc](#ffigc) | Attach a finaliser |
| [ffi.sizeof](#ffisizeof), [ffi.alignof](#ffialignof), [ffi.offsetof](#ffioffsetof) | Sizes and layout |
| [ffi.istype](#ffiistype) | Test the type of C data |
| [ffi.string](#ffistring), [ffi.copy](#fficopy), [ffi.fill](#ffifill) | Strings and memory |
| [ffi.errno](#ffierrno) | The C error number |
| [ffi.abi](#ffiabi), [ffi.os](#ffios), [ffi.arch](#ffiarch) | Facts about the platform |
| [ffi.C](#ffic), [ffi.load](#ffiload) | C libraries |
| [ffi.typeinfo](#ffitypeinfo) | Information about a type |

## Functions

### ffi.cdef

```lua
ffi.cdef(declarations)
```

Adds C declarations, written in C syntax, to the FFI's set of known types: `typedef`s, `struct`s, `union`s, `enum`s, and declarations of functions and variables. Preprocessor lines such as `#define` are not accepted.

```lua
ffi.cdef[[
typedef struct { int x, y; } point;
typedef struct { point min, max; } box;
enum { RED = 1, GREEN = 2 };
]]
```

Errors: `declaration specifier expected near 'x'`, `attempt to redefine 'point'`, and other C syntax errors.

### ffi.new

```lua
ffi.new(ct [, nelem] [, init ...])
```

Creates a new C object of type `ct`, which is a type name, a declaration or a ctype, and returns it as cdata. The memory is managed by the garbage collector and is set to zero, unless initialisers are given. For a variable-length array, written `[?]`, `nelem` gives the number of elements.

```lua
local p = ffi.new("point", 3, 4)            -- p.x = 3, p.y = 4
local buf = ffi.new("uint8_t[?]", 256)      -- 256 bytes, zeroed
local b = ffi.new("box", { { 0, 0 }, { 10, 20 } })
print(p.x + p.y, ffi.sizeof(buf), b.max.y)  --> 7  256  20
```

Initialisers fill the fields or elements in order. A table can initialise a structure by name, `{ x = 1, y = 2 }`, or an array by position.

Errors: `too many initializers for 'point'`, `size of C type is unknown or too large`.

### ffi.typeof

```lua
ffi.typeof(ct)
```

Returns the ctype for `ct`. A ctype can be called like a function to create objects of that type, which is faster than `ffi.new` with a string.

```lua
local point_t = ffi.typeof("point")
local p = point_t(1, 2)
```

### ffi.cast

```lua
ffi.cast(ct, value)
```

Converts `value` to the C type `ct` and returns new cdata. It works like a cast in C, so numbers are truncated or wrapped, and a pointer can be made from a number or another pointer.

```lua
print(tonumber(ffi.cast("int32_t", 0xffffffff)))   --> -1
print(tonumber(ffi.cast("uint8_t", 300)))          --> 44
local addr = tonumber(ffi.cast("uintptr_t", buf))  -- the address as a number
```

### ffi.metatype

```lua
ffi.metatype(ct, mt)
```

Gives the structure or union type `ct` the metatable `mt`, and returns its ctype. Every object of the type then has the metamethods of `mt`, such as `__index` for methods and `__add` for `+`. The metatable cannot be changed afterwards.

```lua
local vec = ffi.metatype("point", {
  __add = function(a, b) return ffi.new("point", a.x + b.x, a.y + b.y) end,
  __index = { length = function(v) return math.sqrt(v.x * v.x + v.y * v.y) end },
})
local v = vec(3, 4) + vec(0, 0)
print(v.x, v.y, v:length())   --> 3  4  5
```

### ffi.gc

```lua
ffi.gc(cdata, finaliser)
```

Attaches `finaliser`, a function, to `cdata`, and returns `cdata`. The finaliser is called with the object when the collector frees it. `nil` removes a finaliser.

### ffi.sizeof

```lua
ffi.sizeof(ct [, nelem])
```

Returns the size of `ct` in bytes, or `nil` when it is not known. For a variable-length type, `nelem` gives the number of elements.

```lua
print(ffi.sizeof("int"), ffi.sizeof("point"), ffi.sizeof("double[?]", 4))   --> 4  8  32
```

### ffi.alignof

```lua
ffi.alignof(ct)
```

Returns the alignment of `ct` in bytes.

### ffi.offsetof

```lua
ffi.offsetof(ct, field)
```

Returns the offset in bytes of `field` within the structure `ct`. For a bit field, also returns its bit position and width.

```lua
print(ffi.offsetof("point", "y"))   --> 4
```

### ffi.istype

```lua
ffi.istype(ct, obj)
```

Returns `true` if `obj` is cdata of type `ct`, ignoring `const` and `volatile`. A Lua number is never a C type, so `ffi.istype("int", 1)` is `false`.

### ffi.string

```lua
ffi.string(ptr [, len])
```

Returns a Lua string made from the memory at `ptr`. Without `len`, `ptr` must point to a zero-terminated string. With `len`, exactly `len` bytes are taken, including zero bytes.

```lua
local s = ffi.new("char[16]")
ffi.copy(s, "hello")
print(ffi.string(s), ffi.string(s, 3))   --> hello  hel
```

### ffi.copy

```lua
ffi.copy(dst, src, len)
ffi.copy(dst, str)
```

Copies `len` bytes from `src` to `dst`. With a Lua string `str` and no length, copies the string and a zero byte after it.

### ffi.fill

```lua
ffi.fill(dst, len [, c])
```

Sets `len` bytes at `dst` to the byte `c`, 0 by default.

### ffi.errno

```lua
ffi.errno([newerr])
```

Returns the C library's error number as it was after the last FFI call, and sets it to `newerr` when given.

### ffi.abi

```lua
ffi.abi(param)
```

Returns `true` if the platform has the property `param`: `"32bit"`, `"64bit"`, `"le"`, `"be"`, `"fpu"`, `"softfp"`, `"hardfp"`, `"eabi"`, `"win"`, `"uwp"`, `"pauth"` or `"gc64"`. On ROSLIN `"64bit"` and `"le"` are true.

### ffi.os

The operating system, `"Linux"` on ROSLIN.

### ffi.arch

The processor, `"arm64"` or `"x64"`.

### ffi.C

The namespace of the C library linked into the program. After a function or variable is declared with `ffi.cdef`, it would be accessed as `ffi.C.name`. In the static `luajit` program on ROSLIN the lookup fails with `Symbol not found: name`. In a program made by `*LuaJIT -build` it succeeds for a function that a literal `ffi.cdef` string declares and the C library has.

### ffi.load

```lua
ffi.load(name [, global])
```

Loads a shared library and returns its namespace. The static `luajit` program on ROSLIN cannot load shared libraries, so this fails with `Dynamic loading not supported`.

### ffi.typeinfo

```lua
ffi.typeinfo(id)
```

Returns a table of internal information about the ctype with number `id`: its `info`, `size` and `sib` fields, and its `name` when it has one. It is intended for tools.

## How C data behaves

- **Indexing.** A pointer or array is indexed from 0, so `buf[0]` is the first element. A structure's fields are read and written by name. Indexing beyond an array's end is not checked.
- **Conversion.** Assigning a Lua number to a C number field converts it. Reading a C number smaller than 64 bits returns a Lua number. A 64-bit integer remains cdata, and `tonumber` converts it to a Lua number.
- **Arithmetic.** `+`, `-`, `*`, `/`, `%`, `^` and unary `-` on a 64-bit integer cdata are 64-bit integer operations, and comparison works between cdata and Lua numbers. Pointer arithmetic works as in C.
- **Equality.** A null pointer is equal to `nil`, so `ptr == nil` tests for null.
- **Strings.** A Lua string can be passed where a `const char *` is expected.
- **Length.** `#` on cdata is an error, `attempt to get length of 'unsigned char [?]'`, unless a metatype provides `__len`.
- **Callbacks.** A Lua function cast to a C function pointer type becomes a callback, which must be freed with `cb:free()`.

```lua
local n = ffi.new("int64_t", 2^40)
print(n * 2, tonumber(n))       --> 2199023255552LL  1099511627776
print(ffi.new("void *") == nil) --> true
```

## Memory for SWIs

`riscos.sys` takes numbers and strings, not cdata. To give a SWI your own buffer, create an FFI array and pass its address as a number. The memory belongs to the garbage collector, so keep a reference to the array until the SWI has finished with it.

```lua
local ffi = require "ffi"
local riscos = require "riscos"

local buf = ffi.new("char[256]")
local addr = tonumber(ffi.cast("uintptr_t", buf))
local r = { riscos.sys("OS_ReadVarVal", "LuaJIT$Dir", addr, 256, 0, 0) }
if r[1] then
  print(ffi.string(buf, r[3]))   -- R2 is the length of the value
else
  print("error: " .. r[2])
end
```

See also: [the riscos library](../riscos/01-the-riscos-library.md), [cdata](../language/02-types-and-values.md#cdata).

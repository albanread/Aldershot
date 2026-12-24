# The riscos library

The `riscos` library is the RISC OS side of Lua on ROSLIN. It makes SWI calls, the system calls of RISC OS, and provides the memory blocks and memory views that SWIs need. It also reads directories and file types.

```lua
local riscos = require "riscos"
```

The library is built into `luajit` and registered in `package.preload`, so `require` always finds it. It is not a global until you require it. It comes from RiscLua, a Lua for RISC OS, and is the same library that BOX's Lua has. On ROSLIN its SWIs are handled by `libriscos`, the library that provides the RISC OS calls to every ROSLIN program.

| Name | Purpose |
|---|---|
| [riscos.sys](#riscossys) | Call a SWI by name or number |
| [riscos.dim](#riscosdim) | Create a block of memory |
| [riscos.block](#riscosblock) | The blocks created by `dim`, by address |
| [riscos.dir](#riscosdir) | Iterate over a directory |
| [riscos.filetype](#riscosfiletype) | The type of a file |
| [riscos.version](#riscosversion) | The library's version |
| [riscos["!"]](#riscos) | Words of memory |
| [riscos["?"]](#riscos-1) | Bytes of memory |
| [riscos["$"]](#riscos-2) | Strings in memory |

## Calling RISC OS

### riscos.sys

```lua
riscos.sys(swi [, r0 [, r1 ... [, r7]]])
```

Calls the SWI `swi` with the given values in its registers R0 to R7. Returns the eight registers R0 to R7 after the call, or `nil` and the error message when the SWI fails.

| Parameter | Meaning |
|---|---|
| `swi` | The SWI's name, such as `"OS_WriteC"` or `"XOS_WriteC"`, or its number, such as `0` or `0x20000`. |
| `r0` ... `r7` | The values for the registers. A number is placed in the register. A string is copied into memory with a zero byte after it, and the register holds the copy's address. `nil` is passed as 0. Omitted registers are 0. |

At most eight register values are used, and any more are ignored. A string may be at most 255 bytes long.

The results are the eight registers as numbers. The SWI's description in libriscos states which registers hold addresses. An address is returned whole, and any other register is returned as a signed 32-bit number, so `&FFFFFFFF` is returned as -1. A register that the SWI does not change is returned unchanged.

```lua
local riscos = require "riscos"

riscos.sys("OS_WriteC", 65)                     -- writes "A"
riscos.sys("OS_Write0", "Hello\r\n")
local t = riscos.sys("OS_ReadMonotonicTime")    -- R0: centiseconds
print(t)

local ok, err = riscos.sys("OS_CLI", "NoSuchCommand")
print(ok, err)                                  --> nil  File 'NoSuchCommand' not found
```

A SWI never raises a Lua error. Check the first result, or wrap the call as shown in [SWI calls](02-swi-calls.md#errors).

| Error returned | Cause |
|---|---|
| `sys: SWI name not known` | No SWI has the name given. |
| `sys: bad swi type` | `swi` is neither a number nor a string. |
| `sys: bad arg type` | A register value is a boolean, table, function, userdata or cdata. |
| `sys: string argument too long` | A string is longer than 255 bytes. |
| `SWI &XXXXX not known` | The number names a SWI that ROSLIN does not provide. |
| the SWI's own message | The SWI failed, for example `System variable 'X' not found`. |

The string copies exist only during the call. An address that a SWI returns into a string you passed, such as the end pointer of `OS_Write0`, is not valid afterwards. When a SWI must keep memory, or must write into it, pass it a block from [riscos.dim](#riscosdim), the RMA or the FFI.

See also: [SWI calls](02-swi-calls.md), [riscos.dim](#riscosdim).

## Memory blocks

### riscos.dim

```lua
riscos.dim(size)
riscos.dim(string)
```

Creates a block of memory and returns it as a userdata. With a number, the block has `size` bytes, whose contents are not set. With a string, the block contains a copy of the string's bytes. `#block` returns its size in bytes.

The block's address is a key of [riscos.block](#riscosblock). Read and write the block through the [memory views](#memory-views).

```lua
local riscos = require "riscos"
local blk = riscos.dim(256)
print(#blk)                                     --> 256

local function address_of(b)
  for addr, v in pairs(riscos.block) do
    if v == b then return addr end
  end
end
local addr = address_of(blk)
riscos["!"][addr] = 0x12345678
print(string.format("%X", riscos["!"][addr]))   --> 12345678
```

Errors: `dim: negative argument`, `dim: bad argument type`.

Blocks are kept in `riscos.block`, so they are never freed while the program runs. Create the blocks you need once, at the start, and reuse them.

### riscos.block

A table that maps the address of each block created by `riscos.dim` to the block. Its keys are the addresses, as numbers, and its values are the blocks. Use it to find a block's address.

## Memory views

The three memory views are tables whose fields are memory addresses. Reading `riscos["!"][addr]` reads the word at `addr`, and assigning to it writes the word. The views are named by single characters, so they must be written with brackets and quotes.

An address must be one that the program owns: a block from `riscos.dim`, memory from `OS_Module` or the FFI, or an address a SWI returned. A wrong address stops the program with a memory fault, which no Lua code can catch.

### riscos["!"]

```lua
riscos["!"][addr]
riscos["!"][addr] = value
```

This is the word view. Reading returns the 32-bit word at `addr` as a signed number. Writing stores the low 32 bits of `value`. The word need not be aligned.

```lua
riscos["!"][addr + 4] = -1
print(riscos["!"][addr + 4])     --> -1
```

### riscos["?"]

```lua
riscos["?"][addr]
riscos["?"][addr] = value
```

This is the byte view. Reading returns the byte at `addr`, from 0 to 255. Writing stores the low 8 bits of `value`.

```lua
riscos["?"][addr] = 72
riscos["?"][addr + 1] = 0
print(riscos["?"][addr])         --> 72
```

### riscos["$"]

```lua
riscos["$"][addr]
riscos["$"](addr [, len])
riscos["$"][addr] = string
```

This is the string view.

| Form | What it does |
|---|---|
| `riscos["$"][addr]` | Returns the zero-terminated string at `addr`. |
| `riscos"$"` | Returns the string at `addr` up to the first control character, a byte below 32, as RISC OS strings end at a line end or a zero. On an Intel machine a byte from 128 to 255 also ends the string, because the test treats bytes as signed there, so give a length when the text may contain such bytes. |
| `riscos["$"](addr, len)` | Returns exactly `len` bytes from `addr`. |
| `riscos["$"][addr] = s` | Copies the bytes of `s` to `addr`. No zero byte is added, so write `s .. "\0"` when the SWI needs one. |

```lua
riscos["$"][addr] = "LuaJIT\0"
print(riscos["$"][addr], riscos["$"](addr, 3))   --> LuaJIT  Lua
```

Errors: `$: string required` when the value assigned is neither a string nor a number. A number is written as its text.

## Files and directories

### riscos.dir

```lua
riscos.dir(path)
```

Returns an iterator over the objects in the directory `path`, for a generic `for`. Each iteration returns the object's leaf name and its file type. `path` may be a RISC OS name or a Linux path, and may contain system variables in angle brackets, such as `<LuaJIT$Dir>`.

| Type | Object |
|---|---|
| &1000 | A directory |
| &2000 | An application directory, whose name starts with `!` |
| &000 to &FFF | A file of that type |

Names are returned as the desktop shows them, without the `,xxx` type suffix and with a `.` in a Linux name shown as `/`. Objects whose Linux names start with `.` are omitted. The objects are returned in the order in which Linux lists the directory, which is not sorted. A directory that does not exist produces no iterations and no error.

```lua
local riscos = require "riscos"
for leaf, ftype in riscos.dir("<LuaJIT$Dir>") do
  print(string.format("%-12s &%03X", leaf, ftype))
end
--> !Boot        &FEB
--> !Run         &FEB
--> !SpritesV    &A6F
--> Sprites      &FF9
--> lib          &1000
--> luajit       &FE6
```

### riscos.filetype

```lua
riscos.filetype(path)
```

Returns the file type of `path`, a RISC OS name or a Linux path:

| Result | Meaning |
|---|---|
| -1 | There is no such object. |
| &1000 | A directory. |
| &2000 | An application directory. |
| &000 to &FFF | The file's type, from its `,xxx` suffix, from its name's ending (such as `.lua` for &18C or `.txt` for &FFF), &FE6 for a Linux program, or &FFD (Data) otherwise. |

`riscos.filetype` looks for the object under the exact name it is given, after converting a RISC OS name to a Linux path. It does not add a type suffix, so for a typed file stored as `Notes,fff` the name `Notes` returns -1. Give the full Linux name, or use `OS_File` 5, which finds the file by its RISC OS name and returns its type in R6 (see [OS_File](02-swi-calls.md#os_file)).

```lua
local riscos = require "riscos"
print(riscos.filetype("<LuaJIT$Dir>"))           --> 8192, an application
print(riscos.filetype("<LuaJIT$Dir>.lib"))       --> 4096, a directory
print(riscos.filetype("/etc/hostname"))          --> 4093, &FFD Data
```

See also: [files and path names](03-files-and-paths.md).

### riscos.version

A string that names the library's version: `riscos 1.00 (the box's LuaJIT, from RiscLua 8.6)`.

# SWI calls

A SWI, short for software interrupt, is a RISC OS system call. Each SWI has a name, such as `OS_WriteC`, and a number. It takes its arguments in the processor registers R0 to R9 and returns its results in them. A Lua program makes SWI calls with [riscos.sys](01-the-riscos-library.md#riscossys). This chapter explains how values pass to and from a SWI on ROSLIN, and gives worked examples of the SWIs that Lua programs use most.

## How a call works on ROSLIN

On ROSLIN, RISC OS is a library inside the program, `libriscos`. A call of `riscos.sys` goes through these steps:

```mermaid
sequenceDiagram
    participant P as Lua program
    participant R as riscos.sys
    participant L as libriscos
    participant W as wimpd and other servers
    P->>R: riscos.sys(name, values)
    R->>L: number, registers, string copies
    L->>W: requests, when the SWI needs the desktop
    W-->>L: replies
    L-->>R: registers, or an error block
    R-->>P: R0 to R7, or nil and the message
```

1. A name is converted to a number. The name may start with `X`, which RISC OS uses for the form that returns errors instead of raising them. On ROSLIN both forms behave the same, and both return the error.
2. Each string is copied into its own memory, with a zero byte after it, and its address is placed in the register. Each number is placed in its register.
3. libriscos runs the SWI. SWIs that concern the desktop, such as `Wimp_Poll` or system variables, ask the window server `wimpd`.
4. On success the registers are returned. On failure the error's message is returned after `nil`.

ROSLIN's SWIs are 64-bit, so a register holds a whole Linux address. Each SWI's description states which registers are addresses and which are 32-bit numbers. A number for a 32-bit register is reduced to 32 bits, and a 32-bit result is returned as a signed number. Pass an address only in a register that the SWI takes as an address.

## Errors

When a SWI fails, `riscos.sys` returns `nil` and the message from the RISC OS error block. It does not raise a Lua error. A small wrapper turns failures into errors and returns the registers as separate values:

```lua
local riscos = require "riscos"

local function swi(name, ...)
  local r = { riscos.sys(name, ...) }
  if r[1] == nil then error(name .. ": " .. tostring(r[2]), 2) end
  return unpack(r, 1, 8)
end

local now = swi("OS_ReadMonotonicTime")
print(now)
```

The `declaritive` and `gamepane` modules use the same wrapper. The examples below use `swi` where a failure should stop the program.

## Strings and memory

| What the SWI needs | What to pass |
|---|---|
| A string to read, such as a name or a command | A Lua string. It is copied for the call. |
| A buffer to write into | The address of memory you own: a [riscos.dim](01-the-riscos-library.md#riscosdim) block, an FFI array, or a block claimed with `OS_Module`. |
| A block that must stay valid after the call | Memory from `OS_Module` or a `riscos.dim` block, not a Lua string. |
| A string it returns | The address is returned in a register. Read it with `riscos["$"][addr]`. |

Strings passed directly may be at most 255 bytes. For a longer string, write it into a block with `riscos["$"]` and pass the block's address.

## Worked examples

Each example is a complete program. Run it in a task window with `*LuaJIT`.

### OS_WriteC

Writes one character, given by its code in R0, to the VDU stream, which is the screen or task window, or GraphTask's screen.

```lua
local riscos = require "riscos"
for c in ("Hello"):gmatch(".") do riscos.sys("OS_WriteC", c:byte()) end
riscos.sys("OS_NewLine")
```

VDU control codes below 32 are also sent through `OS_WriteC`. In a task window only printable text and line ends are shown, but in GraphTask every code takes effect. See [GraphTask and VDU output](06-graphtask-and-vdu.md).

### OS_Write0

Writes the zero-terminated string whose address is in R0.

```lua
local riscos = require "riscos"
riscos.sys("OS_Write0", "Written by RISC OS\r\n")
```

### OS_NewLine

Writes a line feed and a carriage return. It takes no registers.

### OS_CLI

Runs a `*` command line, given in R0. Its output is sent to the same place as the program's output.

```lua
local riscos = require "riscos"
local ok, err = riscos.sys("OS_CLI", "Echo <LuaJIT$Dir>")
if not ok then print("failed: " .. err) end
riscos.sys("OS_CLI", "Set MyApp$Colour red")
```

An unknown command returns the error `File 'Word' not found`, as on RISC OS.

### OS_ReadMonotonicTime

Returns in R0 the time since the machine started, in centiseconds. It is the right clock for measuring how long something takes.

```lua
local riscos = require "riscos"
local t0 = riscos.sys("OS_ReadMonotonicTime")
local s = 0
for i = 1, 1e6 do s = s + i end
local t1 = riscos.sys("OS_ReadMonotonicTime")
print(string.format("%d cs", t1 - t0))
```

### OS_ReadVarVal

Reads a system variable. In: R0 the name, R1 a buffer's address, R2 the buffer's size, R3 0, R4 3 to have the value expanded to a string. Out: R2 the length of the value, R4 its kind: 0 a string, or 2 a macro when R4 was not 3 on entry. When the variable does not exist, the error is `System variable 'Name' not found`. When the value does not fit in the buffer, the error is `Buffer overflow`.

```lua
local riscos = require "riscos"
local ffi = require "ffi"

local function getvar(name)
  local buf = ffi.new("char[256]")
  local r = { riscos.sys("OS_ReadVarVal", name, tonumber(ffi.cast("uintptr_t", buf)), 256, 0, 3) }
  if r[1] == nil then return nil, r[2] end
  return ffi.string(buf, r[3])
end

print(getvar("LuaJIT$Dir"))
print(getvar("No$Such$Variable"))   --> nil  System variable 'No$Such$Variable' not found
```

### OS_SetVarVal

Sets a system variable. In: R0 the name, R1 the value, R2 the value's length, R3 0, R4 the kind of variable. With R4 set to 1 the variable is a number, and R1 is the address of a 4-byte word that holds it. Every other kind is stored as a plain string, exactly as given, because ROSLIN does not expand the value or keep it as a macro. A negative length in R2 deletes the variable.

```lua
local riscos = require "riscos"
local value = "Hello"
assert(riscos.sys("OS_SetVarVal", "Demo$Greeting", value, #value, 0, 4))
riscos.sys("OS_CLI", "Show Demo$Greeting")
```

System variables belong to `wimpd`, so they are shared by every program on the desktop. When `wimpd` cannot be reached, the call fails with `OS_SetVarVal: Not a Wimp task`. A value of 1024 bytes or more fails with the error `Buffer overflow`.

### OS_File

Works on files by RISC OS name. R0 is the reason code.

| Reason | What it does | Registers |
|---|---|---|
| 5 | Reads an object's catalogue information | In: R1 the name. Out: R0 the object type (0 none, 1 file, 2 directory), R2 the load address, R3 the execution address, R4 the length, R5 the attributes, R6 the file type |
| 6 | Deletes an object | In: R1 the name |
| 8 | Creates a directory | In: R1 the name |
| 18 | Sets a file's type | In: R1 the name, R2 the type |

```lua
local riscos = require "riscos"
local kind, _, load, exec, length, attr, ftype = riscos.sys("OS_File", 5, "<LuaJIT$Dir>.!Run")
if kind == 1 then
  print(string.format("a file of %d bytes, type &%03X", length, ftype))
elseif kind == 0 then
  print("not found")
end
```

See [files and path names](03-files-and-paths.md) for setting types and creating directories.

### OS_Module

Reason 6 claims a block of memory from the RMA, RISC OS's shared memory area. R3 is the size in bytes, and the address is returned in R2. Reason 7 frees the block whose address is in R2. Unlike a `riscos.dim` block, a claimed block can be freed, and it never moves.

```lua
local riscos = require "riscos"
local _, _, block = assert(riscos.sys("OS_Module", 6, 0, 0, 64))
riscos["$"][block] = "kept in the RMA\0"
print(riscos["$"][block])
riscos.sys("OS_Module", 7, 0, block)
```

### Wimp_ReportError

Shows an error box on the desktop. In: R0 an error block (a 4-byte error number followed by the zero-terminated message), R1 flags (1 for an OK button), R2 the program's name. Out: R1 the button that was clicked.

```lua
local riscos = require "riscos"
local _, _, blk = assert(riscos.sys("OS_Module", 6, 0, 0, 256))
riscos["!"][blk] = 0
riscos["$"][blk + 4] = "Something needs your attention\0"
riscos.sys("Wimp_ReportError", blk, 1, "MyProgram")
riscos.sys("OS_Module", 7, 0, blk)
```

### OS_ReadModeVariable

Reads a property of the screen mode. In: R0 -1 for the current mode, R1 the variable's number. Out: R2 the value. Variable 11 is the width in pixels less one, 12 the height less one, and 4 and 5 the number of bits by which a pixel's coordinate is shifted to give OS units.

```lua
local riscos = require "riscos"
local function mode_var(v) return select(3, riscos.sys("OS_ReadModeVariable", -1, v)) end
local w = (mode_var(11) + 1) * 2 ^ mode_var(4)
local h = (mode_var(12) + 1) * 2 ^ mode_var(5)
print(string.format("the screen is %d by %d OS units", w, h))
```

### OS_Plot

Draws on the graphics screen. In: R0 the plot code, R1 x and R2 y in OS units, from the bottom left. Code 4 moves, 5 draws a line, and 101 fills a rectangle to the point. The drawing appears only where the program's VDU output is a screen, as in GraphTask. See [GraphTask and VDU output](06-graphtask-and-vdu.md#drawing-with-os_plot).

### ColourTrans_SetGCOL

Sets the graphics colour nearest to a 24-bit colour. In: R0 the colour as `&BBGGRR00`, R3 flags (0 for the foreground), R4 the plot action (0 to overwrite). R0 is a 32-bit register, so only the low 32 bits of the number are used. A word whose top bit is set may be passed either unchanged, such as `0xFF800000`, or as the equivalent negative number. The helper below returns the negative form.

```lua
local riscos = require "riscos"
local function colour_word(r, g, b)
  local w = b * 0x1000000 + g * 0x10000 + r * 0x100
  if w >= 0x80000000 then w = w - 0x100000000 end
  return w
end
riscos.sys("ColourTrans_SetGCOL", colour_word(255, 128, 0), 0, 0, 0, 0)
```

### OS_SWINumberFromString

Finds the number of a SWI from its name. In: R1 the name. Out: R0 the number.

```lua
local riscos = require "riscos"
print(string.format("&%X", riscos.sys("OS_SWINumberFromString", 0, "Wimp_Poll")))   --> &400C7
```

## Which SWIs exist

ROSLIN provides the SWIs that its desktop programs use: most of the `OS_`, `Wimp_`, `Font_`, `ColourTrans_`, `Territory_` and `Sound_` calls, the `GamePane_` and `Declaritive_` calls, and many others. A name is looked up only among the SWIs that ROSLIN provides, so a name that it does not provide returns `sys: SWI name not known`. A SWI given by a number that ROSLIN does not provide returns `SWI &XXXXX not known`.

The [Declaritive](04-declaritive.md) and [game pane](05-gamepane.md) modules show larger programs built on `riscos.sys`.

See also: [the riscos library](01-the-riscos-library.md), [errors](../language/09-errors.md).

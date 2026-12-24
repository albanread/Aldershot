# Files and path names

A Lua program on ROSLIN meets two kinds of file name. RISC OS names are what the desktop, the Filer and `*` commands use. Linux paths are what the C library, and therefore Lua's own `io` and `os` libraries, use. This chapter explains both, lists which functions take which, and shows how to read and write files by RISC OS name, set file types and use system variables.

## The two kinds of name

| | RISC OS name | Linux path |
|---|---|---|
| Example | `HostFS::Home.$.Documents.Notes` | `/home/user/Documents/Notes,fff` |
| Separator | `.` | `/` |
| Root | `$`, after a filing system and disc | `/` |
| A dot in a leaf | written `/`, as in `notes/txt` | written `.`, as in `notes.txt` |
| File type | kept separately from the name | a `,xxx` suffix on the leaf |
| Variables | `<Name>` is replaced by the system variable's value | none |
| Path variables | `Choices:Lua.Settings` searches the directories in `Choices$Path` | none |

ROSLIN converts a RISC OS name to a Linux path by these rules:

1. Each `<Name>` is replaced by the value of the system variable `Name`.
2. A name that starts with a path variable, such as `Choices:`, is tried with each directory of `Choices$Path` in turn.
3. `HostFS::Home.$` is the user's home directory, the Linux `$HOME`, which the Filer shows as the disc Home. Other discs that the Filer shows are their mounted directories.
4. `HostFS::Host.$`, and a name starting with `$.`, start at the Linux root `/`.
5. Each `.` becomes `/`, and each `/` in a leaf becomes `.`.
6. A name that is already an existing Linux path is used unchanged.

When a file has a type, its Linux name has the suffix. RISC OS calls such as `OS_File` and `OS_Find` find `Notes,fff` when given `Notes`. Plain Linux calls do not.

## Which functions take which name

| Function | Name it takes |
|---|---|
| `*LuaJIT script` | Either. The type suffixes `,18c`, `,fff` and `,feb` are tried. |
| `io.open`, `io.lines`, `io.input`, `io.output`, `loadfile`, `dofile` | Linux path |
| `os.remove`, `os.rename`, `os.tmpname` | Linux path |
| `package.path`, `require` | Linux path templates |
| `riscos.dir`, `riscos.filetype` | Either, with `<Name>` variables. No type suffix is added. |
| `OS_File`, `OS_Find`, `OS_GBPB`, `OS_CLI` and the other SWIs | RISC OS name. A Linux path that exists also works. |

## Working with Linux paths

The simplest way for a program to keep its own files is in the home directory, with Linux paths:

```lua
local home = os.getenv("HOME")
local path = home .. "/scores,fff"

local f = assert(io.open(path, "a"))
f:write(os.date("%Y-%m-%d"), " 120\n")
f:close()

for line in io.lines(path) do print(line) end
```

The suffix `,fff` makes the file a Text file on the desktop. Without a suffix, the desktop shows a file as Data (&FFD), or as a Linux program (&FE6) when it is executable, or by its ending, such as `.txt` for Text and `.lua` for Lua.

## Reading and writing by RISC OS name

A name typed by the user, given in `arg`, or taken from a system variable is a RISC OS name. RISC OS's own calls accept it unchanged. These two functions read and write a whole file with `OS_File`, using an FFI buffer for the data:

```lua
local riscos = require "riscos"
local ffi = require "ffi"

-- Saves data as a file of type ftype. Returns true, or nil and a message.
local function save_file(name, data, ftype)
  local buf = ffi.new("char[?]", #data + 1)
  ffi.copy(buf, data, #data)
  local start = tonumber(ffi.cast("uintptr_t", buf))
  local ok, err = riscos.sys("OS_File", 10, name, ftype, 0, start, start + #data)
  if not ok then return nil, err end
  return true
end

-- Loads a whole file. Returns its contents, or nil and a message.
local function load_file(name)
  local kind, r1, _, _, length = riscos.sys("OS_File", 5, name)
  if kind == nil then return nil, r1 end
  if kind ~= 1 then return nil, "not a file: " .. name end
  local buf = ffi.new("char[?]", length + 1)
  local ok, err = riscos.sys("OS_File", 255, name, tonumber(ffi.cast("uintptr_t", buf)), 0)
  if not ok then return nil, err end
  return ffi.string(buf, length)
end

assert(save_file("HostFS::Home.$.Greeting", "Hello from Lua\n", 0xFFF))
print(load_file("HostFS::Home.$.Greeting"))
```

`OS_File` 10 saves with the type in R2, and `OS_File` 255 loads to the address in R2. The [SWI chapter](02-swi-calls.md#os_file) lists the other reason codes.

### Byte by byte

`OS_Find` opens a file and returns a RISC OS file handle. `OS_BGet` reads a byte and `OS_BPut` writes one. `OS_Find` 0 closes the handle.

| Call | Registers |
|---|---|
| `OS_Find` &40 | Opens for reading. In: R1 the name. Out: R0 the handle. |
| `OS_Find` &80 | Creates a file for writing. |
| `OS_Find` &C0 | Opens for reading and writing. |
| `OS_Find` 0 | Closes. In: R1 the handle. |
| `OS_BGet` | In: R1 the handle. Out: R0 the byte. |
| `OS_BPut` | In: R0 the byte, R1 the handle. |

```lua
local riscos = require "riscos"
local h = assert(riscos.sys("OS_Find", 0x80, "HostFS::Home.$.Letters"))
for c in ("ABC"):gmatch(".") do riscos.sys("OS_BPut", c:byte(), h) end
riscos.sys("OS_Find", 0, h)
```

## File types

A file type is a number from &000 to &FFF. These are some that a Lua program meets:

| Type | Name | |
|---|---|---|
| &18C | Lua | Lua programs |
| &FFF | Text | Plain text |
| &FFD | Data | Untyped data |
| &FEB | Obey | Command files |
| &FE6 | UnixEx | Linux programs |
| &FF9 | Sprite | RISC OS sprite files |
| &1000 | | A directory, as `riscos.dir` reports it |
| &2000 | | An application directory |

To set the type of a file, use `OS_File` 18, or the command `*SetType`:

```lua
local riscos = require "riscos"
assert(riscos.sys("OS_File", 18, "HostFS::Home.$.Greeting", 0x18C))
riscos.sys("OS_CLI", "SetType HostFS::Home.$.Greeting Text")
```

Setting the type renames the Linux file, changing its suffix.

To read a type, use `OS_File` 5, which returns the type in R6, or `riscos.filetype` with the file's full Linux name. See [riscos.filetype](01-the-riscos-library.md#riscosfiletype).

## Directories

`riscos.dir` lists a directory by either kind of name. `OS_File` 8 creates a directory, and `OS_File` 6 deletes an object.

```lua
local riscos = require "riscos"
local dir = "HostFS::Home.$.LuaFiles"
assert(riscos.sys("OS_File", 8, dir))
for leaf, ftype in riscos.dir(dir) do
  print(leaf, string.format("&%03X", ftype))
end
```

## System variables

A system variable is a named string that RISC OS keeps for every program, such as `LuaJIT$Dir`, `Choices$Write` and `Sys$ReturnCode`. On ROSLIN they are kept by `wimpd` and shared by every program on the desktop. They are not Linux environment variables, so `os.getenv` cannot read them.

| To | Use |
|---|---|
| Use one in a name | `<Name>` inside the name, for any RISC OS call or for `riscos.dir` |
| Read one | `OS_ReadVarVal`; see [OS_ReadVarVal](02-swi-calls.md#os_readvarval) |
| Set one | `OS_SetVarVal`, or `riscos.sys("OS_CLI", "Set Name value")` |
| Remove one | `riscos.sys("OS_CLI", "Unset Name")` |
| List them | `riscos.sys("OS_CLI", "Show")` |

These are some of the variables that a Lua program uses:

| Variable | Value |
|---|---|
| `LuaJIT$Dir` | The `!LuaJIT` application directory |
| `Obey$Dir` | The directory of the Obey file being obeyed, such as an application's `!Run` |
| `Choices$Write` | Where programs keep their settings |
| `Sys$ReturnCode` | The exit status of the last program |
| `File$Type_XXX` | The name of file type `XXX`, such as `File$Type_18C` for `Lua` |
| `Alias$Name` | The text of the `*Name` command |

### A program's own directory

A Lua application in its own application directory finds its files through a variable that its `!Run` file sets:

```text
| !Run of !MyGame
Set MyGame$Dir <Obey$Dir>
IconSprites <MyGame$Dir>.!Sprites
LuaJIT <MyGame$Dir>.!RunImage %*0
```

The program can then name its files as `<MyGame$Dir>.Levels` in RISC OS calls.

See also: [the io library](../library/06-io.md), [the os library](../library/07-os.md), [SWI calls](02-swi-calls.md).

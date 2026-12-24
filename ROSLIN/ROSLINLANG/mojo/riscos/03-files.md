# riscos.files

`riscos.files` reads and writes files by their RISC OS names, as a RISC OS program does. It loads and saves whole files, reads and writes open files a byte or a line at a time, lists directories with each object's file type, and converts file types to names and back. Its calls are FileSwitch's SWIs: OS_File for whole files, OS_Find, OS_GBPB, OS_Args, OS_BGet and OS_BPut for open ones, and OS_FSControl for copying, renaming, names and types.

```mojo
from riscos import files


def main() raises:
    files.save_text("<Wimp$ScrapDir>.Greeting", "Hello from Mojo\n")
    print(files.load_text("<Wimp$ScrapDir>.Greeting"))
    print(files.type_name(files.file_type("<Wimp$ScrapDir>.Greeting")))   # Text
```

Every call raises a Mojo error when RISC OS returns one, such as `File 'x' not found`, so a program can catch it or let it end the program.

## RISC OS names and Linux paths

A RISC OS file name uses `.` between directories, and may start with a filing system and disc: `HostFS::Host.$.Documents.Notes`. ROSLIN turns each name into a Linux path with libriscos's `ro_host_path`, by these rules:

- A system variable in angle brackets is replaced by its value: `<Obey$Dir>.Data` is the `Data` file in the running application's directory.
- `$` is the root. `HostFS::Host.$.a.b` and `$.a.b` are both the Linux path `/a/b`.
- A disc the Filer lists is named by its own root: `HostFS::Home.$.Notes` is the file `Notes` in the user's home directory.
- A path variable, such as `Choices:` with `Choices$Path` set, is tried with each of its prefixes in turn, and the first that exists is used.
- `.` between names becomes `/`, and a `/` inside a RISC OS name becomes `.`: the RISC OS name `Hello/mojo` is the Linux file `Hello.mojo`.
- A Linux path that exists is accepted unchanged.

A file's RISC OS file type is kept in its Linux name as a suffix of a comma and three hexadecimal digits: `Notes,fff` is a Text file called `Notes`. The suffix is not part of the RISC OS name. ROSLIN finds a file whether or not it has a suffix, and keeps the suffix when it copies or renames one. A Linux file without a suffix takes its type from its extension, so `hello.mojo` is typed Mojo.

The SWI ROSApps_LinuxPath (&C0206) returns the Linux path of a RISC OS name. R0 is the name, R1 a buffer and R2 its size. A program that must pass a path to the standard library's [`open`](../library/01-built-in-functions.md#open) calls it:

```mojo
from riscos.swi import Regs, Buffer, swi


def linux_path(name: String) raises -> String:
    var buf = Buffer(1024)
    var r = Regs()
    r.set_string(0, name)
    r[1] = buf.addr()
    r[2] = 1024
    swi(0xC0206, r)                 # ROSApps_LinuxPath
    return buf.string()


def main() raises:
    print(linux_path("<Wimp$ScrapDir>.Notes"))
```

## Constants

### Object types

| Constant | Value | Meaning |
|---|---|---|
| `NOT_FOUND` | 0 | Nothing of that name |
| `IS_FILE` | 1 | A file |
| `IS_DIRECTORY` | 2 | A directory |
| `IS_IMAGE` | 3 | An image file: a file that is also a directory, such as an archive |

### File types

| Constant | Value | Type |
|---|---|---|
| `TYPE_TEXT` | &FFF | Text |
| `TYPE_DATA` | &FFD | Data |
| `TYPE_OBEY` | &FEB | Obey (a file of `*` commands) |
| `TYPE_BASIC` | &FFB | BBC BASIC program |
| `TYPE_SPRITE` | &FF9 | Sprite file |
| `TYPE_DRAW` | &AFF | Draw file |
| `TYPE_JPEG` | &C85 | JPEG image |
| `TYPE_PNG` | &B60 | PNG image |
| `TYPE_HTML` | &FAF | HTML |
| `TYPE_CSV` | &DFE | Comma-separated values |
| `TYPE_MOJO` | &A6E | Mojo source |
| `TYPE_APPLICATION` | &FF8 | Absolute (an application's code on RISC OS) |
| `TYPE_DIRECTORY` | &1000 | What `file_type` returns for a directory, as in the Filer |
| `TYPE_APP_DIRECTORY` | &2000 | What `file_type` returns for an application directory, whose name starts with `!` |
| `TYPE_UNTYPED` | -1 | What `file_type` returns for a file with load and execution addresses instead of a type |

### Open modes

| Constant | Value | Opens |
|---|---|---|
| `OPEN_IN` | &4F | An existing file, to read. An error if it is missing or is a directory |
| `OPEN_OUT` | &8F | A new, empty file, to write |
| `OPEN_UP` | &CF | An existing file, to read and write |

### SWI numbers

`OS_File` (&08), `OS_Args` (&09), `OS_BGet` (&0A), `OS_BPut` (&0B), `OS_GBPB` (&0C), `OS_Find` (&0D) and `OS_FSControl` (&29).

## Information about an object

### CatalogueInfo

```
struct CatalogueInfo(Copyable, Movable)
```

An object's catalogue information, as OS_File 23 returns it.

| Field | Meaning |
|---|---|
| `object_type` | `NOT_FOUND`, `IS_FILE`, `IS_DIRECTORY` or `IS_IMAGE` |
| `load` | The load address, or for a typed file &FFFtttdd: the type and the top of the date stamp |
| `exec` | The execution address, or the rest of the date stamp |
| `length` | The length in bytes |
| `attributes` | The access attributes: bit 0 owner read, bit 1 owner write, bit 3 locked |
| `file_type` | The file type, or `TYPE_DIRECTORY`, `TYPE_APP_DIRECTORY` or `TYPE_UNTYPED` |

See also: [read_info](#read_info).

### read_info

```
read_info(name: String) raises -> CatalogueInfo
```

An object's catalogue information (OS_File 23). An object that does not exist is not an error. Its `object_type` is `NOT_FOUND`.

See also: [CatalogueInfo](#catalogueinfo), [object_type](#object_type).

### object_type

```
object_type(name: String) -> Int
```

What a name is: `NOT_FOUND`, `IS_FILE`, `IS_DIRECTORY` or `IS_IMAGE`. It never raises, and an error is returned as `NOT_FOUND`.

See also: [read_info](#read_info), [exists](#exists).

### exists

```
exists(name: String) -> Bool
```

Whether there is a file or directory of this name.

See also: [object_type](#object_type), [file_type](#file_type).

### file_type

```
file_type(name: String) raises -> Int
```

An object's file type: &FFF for Text, `TYPE_DIRECTORY` for a directory, and so on. It raises `File '<name>' not found` if there is nothing of that name.

See also: [exists](#exists), [length](#length).

### length

```
length(name: String) raises -> Int
```

A file's length in bytes. It raises `File '<name>' not found` if there is nothing of that name.

See also: [file_type](#file_type), [set_type](#set_type).

### set_type

```
set_type(name: String, file_type: Int) raises -> None
```

Sets a file's type (OS_File 18), as `*SetType` does.

```mojo
from riscos import files


def main() raises:
    var name = String("<Wimp$ScrapDir>.Info")
    files.save_text(name, "x")
    var info = files.read_info(name)
    print(info.object_type == files.IS_FILE, info.length, files.type_name(info.file_type))
    files.set_type(name, files.TYPE_DATA)
    print(files.type_name(files.file_type(name)))       # Data
```

See also: [length](#length).

## Whole files

### load

```
load(name: String) raises -> List[UInt8]
```

A whole file, as bytes (OS_File 23 for its length, then OS_File 16).

See also: [load_text](#load_text).

### load_text

```
load_text(name: String) raises -> String
```

A whole file, as a `String`. Lines end as they do in the file: RISC OS text has a line feed (10) at the end of each line.

See also: [load](#load), [load_into](#load_into).

### load_into

```
load_into(name: String, address: Int) raises -> Int
```

Loads a file at an address (OS_File 16), and returns its length. The memory there must be large enough. See [length](#length).

See also: [load_text](#load_text), [save](#save).

### save

```
save(name: String, data: List[UInt8], file_type: Int = TYPE_DATA) raises -> None
```

Saves bytes as a file of the given type (OS_File 10). A file of that name is replaced.

See also: [load_into](#load_into), [save_text](#save_text).

### save_text

```
save_text(name: String, text: String, file_type: Int = TYPE_TEXT) raises -> None
```

Saves a string as a file, typed Text unless another type is given.

See also: [save](#save), [save_block](#save_block).

### save_block

```
save_block(name: String, start: Int, end: Int, file_type: Int = TYPE_DATA) raises -> None
```

Saves the memory from `start` up to, but not including, `end` as a file of the given type (OS_File 10).

```mojo
from riscos import files


def main() raises:
    var data = List[UInt8]()
    for i in range(256):
        data.append(UInt8(i))
    files.save("<Wimp$ScrapDir>.Bytes", data)
    var back = files.load("<Wimp$ScrapDir>.Bytes")
    print(len(back), back[255])          # 256 255
```

See also: [save_text](#save_text).

## Managing objects

### delete

```
delete(name: String) raises -> None
```

Deletes a file or an empty directory (OS_File 6). A name that does not exist is not an error.

See also: [create_dir](#create_dir).

### create_dir

```
create_dir(name: String) raises -> None
```

Creates a directory (OS_File 8), as `*CDir` does. A directory that already exists is left unchanged.

See also: [delete](#delete), [copy](#copy).

### copy

```
copy(source: String, dest: String) raises -> None
```

Copies a file, or a directory and everything in it (OS_FSControl 26), as `*Copy` with the R (recurse) and F (force) options does. The copy keeps the source's file type.

See also: [create_dir](#create_dir), [rename](#rename).

### rename

```
rename(old: String, new: String) raises -> None
```

Renames or moves an object (OS_FSControl 25), as `*Rename` does. The object keeps its file type.

See also: [copy](#copy), [canonicalise](#canonicalise).

### canonicalise

```
canonicalise(name: String) raises -> String
```

A name in full, with any system variables in it translated (OS_FSControl 37). On ROSLIN this translates the variables and leaves the rest of the name unchanged. The result is at most 1024 bytes.

See also: [rename](#rename), [leaf_name](#leaf_name).

### leaf_name

```
leaf_name(name: String) -> String
```

The last part of a name: `Data` from `HostFS::Host.$.Data`. It looks for the last `.` or `:`.

See also: [canonicalise](#canonicalise), [parent_dir](#parent_dir).

### parent_dir

```
parent_dir(name: String) -> String
```

The directory a name is in: `HostFS::Host.$` from `HostFS::Host.$.Data`. A name with no `.` returns `@`, the current directory.

```mojo
from riscos import files


def main() raises:
    var dir = String("<Wimp$ScrapDir>.MojoDemo")
    files.create_dir(dir)
    files.save_text(dir + ".One", "1")
    files.copy(dir + ".One", dir + ".Two")
    files.rename(dir + ".Two", dir + ".Three")
    print(files.leaf_name(dir + ".Three"), files.parent_dir(dir + ".Three"))
    files.delete(dir + ".One")
    files.delete(dir + ".Three")
    files.delete(dir)
```

See also: [leaf_name](#leaf_name).

## File types

### type_name

```
type_name(file_type: Int) -> String
```

A file type's name: `Text` for &FFF (OS_FSControl 18). `TYPE_DIRECTORY` returns `Directory`, `TYPE_APP_DIRECTORY` returns `Application`, and a negative type returns `Untyped`. A type with no name is returned in hexadecimal, as the Filer shows it: `&123`.

See also: [type_number](#type_number).

### type_number

```
type_number(name: String) raises -> Int
```

A file type's number from its name, or from three hexadecimal digits: `type_number("Text")` is &FFF (OS_FSControl 31). It raises `File type '<name>' not known` for a name ROSLIN does not know.

```mojo
from riscos import files


def main() raises:
    print(files.type_name(0xA6E), files.type_name(0x1000), hex(files.type_number("Mojo")))
```

See also: [type_name](#type_name).

## Directories

### read_dir

```
read_dir(dir_name: String, wildcard: String = "*") raises -> Directory
```

The objects in a directory, in the order the filing system returns them (OS_GBPB 10). The wildcard may contain `*`, for any characters, and `#`, for one character. Letters match in either case. It is matched against the RISC OS leaf name, without any `,xxx` type suffix. On ROSLIN, names that start with `.` (Linux's hidden files) are omitted. A directory that does not exist raises `Directory '<name>' not found`.

See also: [Directory](#directory).

### Directory

```
struct Directory(Movable, Sized)
```

A directory's contents, as `read_dir` reads them: OS_GBPB 10's records, five words and a name each, held in one block of bytes. `len(d)` is the number of objects.

| Method | Returns |
|---|---|
| `d[i]` | Object `i`, as a [DirEntry](#direntry) |
| `d.entries()` | Every object, as a `List[DirEntry]` |
| `d.names()` | Every leaf name, as a `List[String]` |
| `d.name(i)` | Object `i`'s leaf name |
| `d.object_type(i)` | `IS_FILE`, `IS_DIRECTORY` or `IS_IMAGE` |
| `d.file_type(i)` | Its file type, or `TYPE_DIRECTORY`, `TYPE_APP_DIRECTORY` or `TYPE_UNTYPED` |
| `d.length(i)` | Its length in bytes |
| `d.load_address(i)`, `d.exec_address(i)` | Its load and execution address words |
| `d.attributes(i)` | Its access attributes |

On ROSLIN, OS_GBPB 10 returns no date stamp. Each object's load address word is &FFF00000 with the file type in bits 8 to 19, and its execution address word is 0. Use [read_info](#read_info) for an object's date.

See also: [read_dir](#read_dir), [DirEntry](#direntry).

### DirEntry

```
struct DirEntry(Copyable, Movable)
```

One object of a directory, with the fields `name`, `object_type`, `file_type`, `length`, `load`, `exec` and `attributes`, as for [CatalogueInfo](#catalogueinfo).

```mojo
from riscos import files


def main() raises:
    for e in files.read_dir("<Wimp$ScrapDir>").entries():
        print(e.name, files.type_name(e.file_type), e.length)
    var d = files.read_dir("<Wimp$ScrapDir>", "M*")
    print(len(d), "names start with M")
```

See also: [Directory](#directory).

## Open files

### File

```
File(name: String, mode: Int) raises
File.open_in(name: String) raises -> File
File.open_out(name: String) raises -> File
File.open_up(name: String) raises -> File
```

An open file, as BBC BASIC's `OPENIN`, `OPENOUT` and `OPENUP` give. The file is closed when the `File` is destroyed, if `close` has not been called. Opening a file that does not exist raises `File '<name>' not found`.

| Constructor | Opens |
|---|---|
| `File.open_in(name)` | An existing file, to read (`OPENIN`) |
| `File.open_out(name)` | A new, empty file, to write (`OPENOUT`). It is typed Data, which `set_type` can change after closing |
| `File.open_up(name)` | An existing file, to read and write (`OPENUP`) |
| `File(name, mode)` | With an OS_Find reason: `OPEN_IN`, `OPEN_OUT` or `OPEN_UP` |

The field `handle` is the RISC OS file handle from OS_Find.

#### File.close

```
f.close() raises -> None
```

Closes the file (OS_Find 0). Calling it twice does nothing the second time.

See also: [File.read_byte](#fileread_byte).

#### File.read_byte

```
f.read_byte() raises -> Int
```

The next byte, or -1 at the end of the file (OS_BGet, BASIC's `BGET#`).

See also: [File.close](#fileclose), [File.write_byte](#filewrite_byte).

#### File.write_byte

```
f.write_byte(b: Int) raises -> None
```

Writes one byte (OS_BPut, `BPUT#`).

See also: [File.read_byte](#fileread_byte), [File.read](#fileread).

#### File.read

```
f.read(count: Int) raises -> List[UInt8]
```

Up to `count` bytes from the file pointer onwards, or fewer at the end of the file.

See also: [File.write_byte](#filewrite_byte), [File.read_into](#fileread_into).

#### File.read_into

```
f.read_into(address: Int, count: Int) raises -> Int
```

Reads up to `count` bytes to an address (OS_GBPB 4), and returns how many it read.

See also: [File.read](#fileread), [File.write](#filewrite).

#### File.write

```
f.write(data: List[UInt8]) raises -> None
```

Writes bytes at the file pointer.

See also: [File.read_into](#fileread_into), [File.write_from](#filewrite_from).

#### File.write_from

```
f.write_from(address: Int, count: Int) raises -> None
```

Writes `count` bytes from an address (OS_GBPB 2).

See also: [File.write](#filewrite), [File.write_string](#filewrite_string).

#### File.write_string

```
f.write_string(s: String) raises -> None
```

Writes a string's bytes, with nothing added.

See also: [File.write_from](#filewrite_from), [File.write_line](#filewrite_line).

#### File.write_line

```
f.write_line(s: String) raises -> None
```

Writes a string and a line feed (10), as RISC OS text has it.

See also: [File.write_string](#filewrite_string), [File.read_line](#fileread_line).

#### File.read_line

```
f.read_line() raises -> String
```

The next line, without its line end, or `""` at the end of the file. A line ends at a line feed (10) or a carriage return (13), and a carriage return followed by a line feed ends one line. Use `eof` to distinguish an empty line from the end.

See also: [File.write_line](#filewrite_line), [File.eof](#fileeof).

#### File.eof

```
f.eof() raises -> Bool
```

Whether the file pointer is at the end (OS_Args 5, `EOF#`).

See also: [File.read_line](#fileread_line), [File.pointer](#filepointer).

#### File.pointer

```
f.pointer() raises -> Int
```

The file pointer (OS_Args 0, `PTR#`).

See also: [File.eof](#fileeof), [File.set_pointer](#fileset_pointer).

#### File.set_pointer

```
f.set_pointer(at: Int) raises -> None
```

Moves the file pointer (OS_Args 1, `PTR# =`).

See also: [File.pointer](#filepointer), [File.extent](#fileextent).

#### File.extent

```
f.extent() raises -> Int
```

The file's length (OS_Args 2, `EXT#`).

```mojo
from riscos.files import File
from riscos import files


def main() raises:
    var name = String("<Wimp$ScrapDir>.Lines")
    var out = File.open_out(name)
    out.write_line("first")
    out.write_line("second")
    out.close()
    files.set_type(name, files.TYPE_TEXT)

    var f = File.open_in(name)
    while not f.eof():
        print(f.read_line())
    f.close()
```

See also: [File.set_pointer](#fileset_pointer).

## See also

- [riscos.system](04-system.md)
- [System, time and files](../library/06-system-and-files.md), for the standard library's files by Linux path
- [SWIs on ROSLIN: FileSwitch](12-swis-on-roslin.md#fileswitch)

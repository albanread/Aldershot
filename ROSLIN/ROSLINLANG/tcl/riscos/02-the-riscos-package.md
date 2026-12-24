# The riscos package

The `riscos` package gives Tcl access to RISC OS: SWIs, `*` commands, system variables, files by their RISC OS names, memory blocks and the Wimp's tasks. It is built into ROSLIN's `tclsh` and always loaded, so a script needs no `package require`. Its commands, arguments and results are those of BOX's `riscos` package, so that a script written for BOX runs on ROSLIN. Beneath them is ROSLIN's libriscos, the library that provides RISC OS's interfaces to a Linux program, running in the Tcl process itself.

```tcl
puts [riscos::var get {Sys$Time}]
puts [riscos::file type Home.Notes.todo]       ;# FFF
set r [riscos::swi OS_ReadMonotonicTime]
puts "[lindex $r 0] centiseconds since start-up"
```

Every command is in the namespace `::riscos`. The commands are grouped below.

| Group | Commands |
|---|---|
| SWIs | [riscos::swi](#riscosswi), [riscos::swinumber](#riscosswinumber), [riscos::swiname](#riscosswiname) |
| `*` commands | [riscos::star](#riscosstar), [riscos::oscli](#riscososcli), [riscos::shell](#riscosshell), [riscos::commands](#riscoscommands), [riscos::iscommand](#riscosiscommand) |
| System variables | [riscos::var](#riscosvar), [riscos::gstrans](#riscosgstrans), [riscos::putenv](#riscosputenv) |
| Files and names | [riscos::file](#riscosfile), [riscos::path](#riscospath), [riscos::name](#riscosname) |
| Memory | [riscos::block](#riscosblock), [riscos::read](#riscosread) |
| The system | [riscos::tasks](#riscostasks), [riscos::modules](#riscosmodules), [riscos::ctl](#riscosctl) |

Integers given to these commands may be written in decimal, in hexadecimal with `0x` or RISC OS's `&`, or as a negative decimal. A RISC OS error is a Tcl error with the error code `RISCOS number message`. See [RISC OS errors](03-names-files-variables.md#risc-os-errors). Text is passed in UTF-8 in both directions.

## SWIs

A SWI (software interrupt) is a RISC OS system call, named by a number and a name, such as `OS_ReadMonotonicTime`, which is `&42`. It takes up to ten registers, R0 to R9, and returns them. [SWIs and memory](04-swis-and-memory.md) explains how to use them from Tcl.

### riscos::swi

```tcl
riscos::swi name|number ?arg ...?
```

Calls a SWI and returns the ten registers R0 to R9 after the call, as a list of integers. Each `arg` fills the next register, from R0, and registers not given are 0. At most ten arguments may be given.

| An argument that is | Is passed in the register as |
|---|---|
| An integer: `42`, `-1`, `0x1F`, `&1F` | The integer |
| The name of a block from [riscos::block new](#riscosblock-new) | The block's address |
| Anything else | The address of a copy of the text, ended with a zero byte. The copy lasts for the call. |

A register the SWI returns as an address is returned whole, as a 64-bit number. An integer register is returned as an unsigned 32-bit number, from 0 to 4294967295. Convert a signed value with `expr {$v >= 0x80000000 ? $v - 0x100000000 : $v}`. Read memory at a returned address with [riscos::read](#riscosread).

The X bit of the number, `&20000`, is ignored, because an error is always returned as a Tcl error, never as a register.

The SWIs available are those that libriscos handles, which include the common `OS_`, `Wimp_`, `Font_`, `ColourTrans_`, `Territory_` and `Declaritive_` calls and ROSLIN's own. Any other SWI fails with RISC OS error `&1E6`. `tclsh` also handles the ROSApps SWIs. See [ROSApps SWIs](04-swis-and-memory.md#rosapps-swis).

Standard output and standard error are flushed before the call, so that the SWI's own output comes after Tcl's.

```tcl
lindex [riscos::swi OS_ReadMonotonicTime] 0
set b [riscos::block new 16]
riscos::swi OS_ConvertHex8 0x1234ABCD $b 16
riscos::block get $b 0 string                 ;# 1234ABCD
riscos::block free $b
```

Errors: `no SWI is named "x"`, with the error code `RISCOS SWI x`. The SWI's own error, with the error code `RISCOS number message`. `wrong # args: should be "riscos::swi NAME|NUMBER ?ARG ...? (at most 10)"`.

See also: [riscos::block](#riscosblock), [riscos::swinumber](#riscosswinumber).

### riscos::swinumber

```tcl
riscos::swinumber name
```

Returns the number of the SWI `name`, as an integer. A number given in place of a name is returned unchanged.

```tcl
format &%X [riscos::swinumber OS_ReadMonotonicTime]    ;# &42
```

Errors: `no SWI is named "x"`.

See also: [riscos::swi](#riscosswi), [riscos::swiname](#riscosswiname).

### riscos::swiname

```tcl
riscos::swiname number
```

Returns the name of the SWI `number`, as `OS_SWINumberToString` returns it.

```tcl
riscos::swiname 0x42      ;# OS_ReadMonotonicTime
```

See also: [riscos::swinumber](#riscosswinumber), [riscos::swi](#riscosswi).

## Star commands

### riscos::star

```tcl
riscos::star command
```

Runs one command line and returns its output as a string, exactly as written, with carriage returns removed. The line is obeyed as a task window's `*` prompt obeys it: a `*` command, an alias or a file to run, and otherwise a Linux program of that name on `PATH`. The output of a program that the command starts is included too.

It is BOX's command, whereas the shell's [star](01-the-shell.md#star) takes separate words and trims the last newline.

```tcl
set text [riscos::star "Cat Home.Work"]
```

Errors: the command's error, with the error code `RISCOS number message`. `no scratch file for a command's output (path): reason` when no temporary file can be created in `TMPDIR`.

See also: [riscos::oscli](#riscososcli), [riscos::shell](#riscosshell).

### riscos::oscli

```tcl
riscos::oscli command
```

Runs one `*` command line with `OS_CLI`'s rules, and sends its output to the same place as Tcl's. Unlike [riscos::shell](#riscosshell), it does not fall back to a Linux program.

```tcl
riscos::oscli "Set MyApp\$Done yes"
```

See also: [riscos::star](#riscosstar), [riscos::shell](#riscosshell).

### riscos::shell

```tcl
riscos::shell line
```

Runs one command line as a task window's `*` prompt does: a `*` command, an alias or a file to run. If the command line reports that the name is not found (`File 'name' not found`), a Linux program of that name on `PATH` is run instead, tried as typed and then in lower case. Its output is sent to the same place as Tcl's. A program it starts runs in the foreground, on Tcl's terminal, and Tcl waits for it.

The shell's unknown words and `*` lines are run by this command.

```tcl
riscos::shell "Dir Home.Work"
riscos::shell "make -C src"
```

A program's exit status is left in `Sys$ReturnCode`. A status above `Sys$RCLimit` is an error.

See also: [riscos::oscli](#riscososcli), [riscos::commands](#riscoscommands).

### riscos::commands

```tcl
riscos::commands
```

Returns the command line's table of `*` commands, as a list of dictionaries with the keys `name`, `section` (the group, such as `Filing` or `Scripting`), `origin` (a letter for where the command comes from) and `flags`.

```tcl
foreach c [riscos::commands] {
    if {[dict get $c section] eq "Scripting"} { puts [dict get $c name] }
}
```

See also: [riscos::shell](#riscosshell), [riscos::iscommand](#riscosiscommand).

### riscos::iscommand

```tcl
riscos::iscommand word ?-files?
```

Returns 1 if `word` is a `*` command, in any case, or an alias (the system variable `Alias$word` exists), and otherwise 0. A leading `*` or space is ignored. With `-files`, it also returns 1 for a file that `*Run` would find on `Run$Path`, a file by its RISC OS name, or a Linux program on `PATH`, as typed or in lower case.

```tcl
riscos::iscommand Cat           ;# 1
riscos::iscommand nosuchthing   ;# 0
```

See also: [riscos::commands](#riscoscommands), [riscos::shell](#riscosshell).

## System variables

A system variable is RISC OS's kind of environment variable, held by the desktop and shared by all its programs. Names such as `Sys$Time`, `Obey$Dir` and `Tcl$Dir` have a `$` in them, so write them in braces in a script. See [System variables](03-names-files-variables.md#system-variables).

### riscos::var

```tcl
riscos::var get|set|unset|exists|names ?arg ...?
```

#### riscos::var get

```tcl
riscos::var get name ?default?
```

Returns the variable's value as `*Show` shows it, so a macro variable is expanded. If the variable is not set, it returns `default`, or raises RISC OS error `&124` if there is no default.

```tcl
riscos::var get {Tcl$Dir}
riscos::var get {MyApp$Colour} blue
```

Errors: `System variable 'x' not found`, with the error code `RISCOS 0x124 ...`.

See also: [riscos::var](#riscosvar), [riscos::var set](#riscosvar-set).

#### riscos::var set

```tcl
riscos::var set name value ?-string|-number|-expand|-macro?
```

Sets the variable. The kind determines how the value is stored:

| Kind | Meaning |
|---|---|
| `-string` | As text. This is the default. |
| `-number` | As a number. The value must be an integer, in decimal or hexadecimal, and is kept as the decimal digits of its signed 32-bit value. |
| `-expand` | As text, after the `<Var>` references in it have been expanded once, at the time it is set |
| `-macro` | As a macro: references are expanded each time it is read, as `*SetMacro` does |

```tcl
riscos::var set {MyApp$Path} {<MyApp$Dir>.Lib.} -macro
riscos::var set {MyApp$Count} 3 -number
```

Errors: `a number variable's value must be an integer, not "x"`. `the value is too long`.

See also: [riscos::var](#riscosvar), [riscos::var get](#riscosvar-get), [riscos::var unset](#riscosvar-unset).

#### riscos::var unset

```tcl
riscos::var unset name
```

Removes the variable. It is not an error if the variable does not exist.

See also: [riscos::var](#riscosvar), [riscos::var set](#riscosvar-set), [riscos::var exists](#riscosvar-exists).

#### riscos::var exists

```tcl
riscos::var exists name
```

Returns 1 if the variable is set.

See also: [riscos::var](#riscosvar), [riscos::var unset](#riscosvar-unset), [riscos::var names](#riscosvar-names).

#### riscos::var names

```tcl
riscos::var names ?pattern?
```

Returns the names of the variables that match `pattern`, using RISC OS's wildcards: `*` for any run of characters and `#` for any one. The default is `*`, which matches every variable.

```tcl
riscos::var names {Alias$*}
```

See also: [riscos::var](#riscosvar), [riscos::var exists](#riscosvar-exists).

### riscos::gstrans

```tcl
riscos::gstrans text
```

Returns `text` with each `<Var>` replaced by the variable's value, as RISC OS's `GSTrans` does. A reference to a variable that is not set becomes empty. The result is at most 4095 bytes.

```tcl
riscos::gstrans "Tcl is in <Tcl\$Dir>"
```

See also: [riscos::var](#riscosvar), [riscos::putenv](#riscosputenv).

### riscos::putenv

```tcl
riscos::putenv name value
```

Adds `name=value` to the process's Linux environment, where Tcl's `env` and the programs Tcl starts see it. The shell's `env` trace uses it. It does not set a system variable.

Errors: `wrong # args: should be "riscos::putenv NAME VALUE"`, also when the name is empty or contains `=`.

See also: [riscos::gstrans](#riscosgstrans), [riscos::var](#riscosvar).

## Files and names

On ROSLIN every file has a RISC OS name, such as `HostFS::Home.$.Notes.todo`, and a Linux path, such as `/home/user/Notes/todo,fff`. These commands accept either form and convert between them. See [Names, files and variables](03-names-files-variables.md).

### riscos::file

```tcl
riscos::file info|type|settype|list name ?arg ...?
```

`name` is a RISC OS name or a Linux path. If it does not exist, each subcommand fails with the message `"name" is not there` and the error code `RISCOS 0xD6 {Not found}`.

#### riscos::file info

```tcl
riscos::file info name
```

Returns a dictionary describing the object:

| Key | Value |
|---|---|
| `kind` | `file` or `directory` |
| `type` | The file type, as three hexadecimal digits such as `FFF`. A directory is `FFD` here. |
| `load` | The load address, as eight hexadecimal digits: `FFFtttdd`, where `ttt` is the type and `dd` the top byte of the date |
| `exec` | The execution address: the low four bytes of the date, as eight hexadecimal digits |
| `length` | The length in bytes, or 0 for a directory |
| `attr` | The RISC OS access attributes, as an integer |

The date in `load` and `exec` is the time the file was last changed, in centiseconds since 1 January 1900.

```tcl
dict get [riscos::file info Home.Notes.todo] length
```

See also: [riscos::file](#riscosfile), [riscos::file type](#riscosfile-type).

#### riscos::file type

```tcl
riscos::file type name
```

Returns the file type, as three upper-case hexadecimal digits, or `directory` for a directory.

```tcl
riscos::file type Home.Scripts.hello      ;# A6D
```

See also: [riscos::file](#riscosfile), [riscos::file info](#riscosfile-info), [riscos::file settype](#riscosfile-settype).

#### riscos::file settype

```tcl
riscos::file settype name type
```

Sets the file type, as `*SetType` does. `type` is `&XXX` or `0xXXX`, one to three hexadecimal digits, or a type's name such as `Text` or `Tcl`. On ROSLIN this changes the Linux name's `,xxx` suffix.

```tcl
riscos::file settype /tmp/report Text
```

Errors: `Bad file type`, with the error code `RISCOS 0xFE ...`.

See also: [riscos::file](#riscosfile), [riscos::file type](#riscosfile-type), [riscos::file list](#riscosfile-list).

#### riscos::file list

```tcl
riscos::file list directory ?pattern?
```

Returns the names of the objects in the directory, as the desktop shows them, sorted without regard to case. A Linux `.` becomes `/`, the `,xxx` type suffix is removed, and names that start with `.` are omitted. `pattern` uses RISC OS's wildcards, `*` and `#`, without regard to case.

```tcl
foreach f [riscos::file list Home.Notes] {
    if {[riscos::file type Home.Notes.$f] eq "FFF"} { puts $f }
}
```

Errors: `Not a directory`, with the error code `RISCOS 0xD6 ...`.

See also: [riscos::file](#riscosfile), [riscos::file settype](#riscosfile-settype).

### riscos::path

```tcl
riscos::path name
```

Returns the Linux path of the RISC OS name `name`. This is the file's path if the file exists, and otherwise the path to which the name leads. Use it to pass a RISC OS name to Tcl's own file commands.

```tcl
set f [open [riscos::path Home.Notes.todo] r]
```

See also: [riscos::file](#riscosfile), [riscos::name](#riscosname).

### riscos::name

```tcl
riscos::name path
```

Returns the canonical RISC OS name of a Linux path or a RISC OS name, as `OS_FSControl 37` returns it.

```tcl
riscos::name [pwd]           ;# HostFS::Home.$.Work, for example
```

See also: [riscos::path](#riscospath), [riscos::file](#riscosfile).

## Memory

### riscos::block

```tcl
riscos::block new|free|address|size|get|set ?arg ...?
```

A block is an area of memory for SWIs to read and write, owned by the riscos package. A block is named by a string such as `block3`. Give the name to [riscos::swi](#riscosswi) and it passes the block's address. The memory is zeroed when the block is created. Offsets count in bytes from 0.

#### riscos::block new

```tcl
riscos::block new size
```

Creates a block of `size` bytes, from 0 to 64 MB, and returns its name.

Errors: `a block is from 0 to 64 MB`. `no room for the block`.

See also: [riscos::block](#riscosblock), [riscos::block free](#riscosblock-free).

#### riscos::block free

```tcl
riscos::block free b
```

Frees the block. Its name cannot be used after this.

See also: [riscos::block](#riscosblock), [riscos::block new](#riscosblock-new), [riscos::block address](#riscosblock-address).

#### riscos::block address

```tcl
riscos::block address b
```

Returns the block's address, as an integer.

See also: [riscos::block](#riscosblock), [riscos::block free](#riscosblock-free), [riscos::block size](#riscosblock-size).

#### riscos::block size

```tcl
riscos::block size b
```

Returns the block's size in bytes.

See also: [riscos::block](#riscosblock), [riscos::block address](#riscosblock-address), [riscos::block get](#riscosblock-get).

#### riscos::block get

```tcl
riscos::block get b offset word|byte|string|bytes ?length?
```

Reads from the block at `offset`:

| Type | Reads |
|---|---|
| `word` | A 32-bit little-endian word, as an unsigned integer |
| `byte` | One byte |
| `string` | Characters up to the first control character (below 32), or the end of the block, as RISC OS strings end |
| `bytes` | `length` bytes, or the rest of the block, as binary data |

See also: [riscos::block](#riscosblock), [riscos::block size](#riscosblock-size), [riscos::block set](#riscosblock-set).

#### riscos::block set

```tcl
riscos::block set b offset word|byte|string|bytes value
```

Writes into the block at `offset`: a 32-bit word or a byte (an integer, in decimal or hexadecimal), a string followed by a zero byte, or binary data.

```tcl
set b [riscos::block new 8]
riscos::block set $b 0 word 0x12345678
riscos::block get $b 0 byte         ;# 120, which is 0x78
```

Errors for both: `no block named "x"`. `offset N is outside the block (S bytes)`. `expected an integer, not "x"`. `the string does not fit in the block`. `the bytes do not fit in the block`.

See also: [riscos::block](#riscosblock), [riscos::block get](#riscosblock-get).

### riscos::read

```tcl
riscos::read address word|byte|string|bytes ?length?
```

Reads memory at an address that a SWI returned, with the types of [riscos::block get](#riscosblock-get). The memory is checked to be mapped first. A `string` is read to the first control character, at most `length` bytes, by default 65536, and never past mapped memory. `bytes` reads exactly `length` bytes; without a length it returns an empty string. `length` may be at most 64 MB, and a larger value produces the `wrong # args` message.

```tcl
set p [lindex [riscos::swi ROSApps_Poll $session] 0]
if {$p != 0} { puts [riscos::read $p string] }
```

Errors: `&ADDR is not memory this program may read`.

See also: [riscos::block](#riscosblock).

## The system

### riscos::tasks

```tcl
riscos::tasks
```

Returns the Wimp's tasks, as a list of dictionaries with the keys `handle` (eight hexadecimal digits), `name` and `memory` (in bytes). It works whether or not the Tcl program is itself a task.

```tcl
foreach t [riscos::tasks] { puts [dict get $t name] }
```

See also: [riscos::modules](#riscosmodules), [riscos::ctl](#riscosctl).

### riscos::modules

```tcl
riscos::modules
```

Returns an empty list. On RISC OS it lists the relocatable modules, but ROSLIN has none, because libriscos's code is part of each program. It is kept so that BOX scripts run.

See also: [riscos::tasks](#riscostasks), [riscos::ctl](#riscosctl).

### riscos::ctl

```tcl
riscos::ctl windows|menus|pointer|key|modifiers|scroll|shot|window ?arg ...?
```

Communicates with the window server's control connection, which drives the desktop as a person would, by moving the pointer, pressing keys and reading the windows. The [wimp package](06-the-wimp-package.md) is built on it, and should be used in preference to this command.

| Subcommand | Effect |
|---|---|
| `windows` | The open windows, front first, one line each |
| `menus` | The open menus, one line for each level and each item |
| `pointer x y buttons` | Moves the pointer to `x`, `y` in OS units, with the buttons held: 4 Select, 2 Menu, 1 Adjust |
| `key code` | Presses a key, by the Wimp's code for it |
| `modifiers mods` | Holds modifier keys until the next such call: 1 Shift, 2 Ctrl, 4 Alt |
| `scroll dx dy` | Scrolls, as a wheel does |
| `shot file` | Saves a picture of the screen as a PNG file, at a Linux path |
| `window handle front\|close` | Asks a window's owner to bring it to the front, or to close it |

The window server obeys these only when it was started with the option `--control`, which is given on a machine set up to be driven, or on a test rig. On any other desktop each subcommand fails with the error code `WIMP nocontrol` and the message `the desktop does not let a program drive it (wimpd was not started with --control)`. When the window server cannot be reached, the error code is `WIMP nodesktop` and the message `there is no desktop to drive (wimpd cannot be reached)`. Any other failure has the error code `WIMP failed`.

See also: [riscos::modules](#riscosmodules), [riscos::tasks](#riscostasks).

## See also

- [Names, files and variables](03-names-files-variables.md)
- [SWIs and memory](04-swis-and-memory.md)
- [The shell](01-the-shell.md)

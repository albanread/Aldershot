# Names, files and variables

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs, so its files are Linux files and its Tcl is a Linux program. RISC OS's own concepts, such as dotted file names, file types and system variables, are layered on top. This chapter explains how a Tcl script sees each of them.

## Two names for every file

A file on ROSLIN has a RISC OS name and a Linux path.

| | RISC OS name | Linux path |
|---|---|---|
| Example | `HostFS::Home.$.Notes.todo` | `/home/user/Notes/todo,fff` |
| Separator between parts | `.` | `/` |
| A dot in a leaf name | `/`, as in `Report/md` | `.`, as in `Report.md` |
| The root | `$` | `/` |
| The parent directory | `^` | `..` |
| The current directory | `@` | `.` |
| File type | Kept with the file | A `,xxx` suffix on the name, such as `,fff` |
| Case | Ignored when looking a name up | Significant |

Tcl's own commands, such as [open](../library/07-channels.md#open), [file](../library/06-files.md#file), [glob](../library/06-files.md#glob), [cd](../library/06-files.md#cd) and [source](../library/06-files.md#source), take Linux paths and are unchanged. `*` commands, the [riscos package](02-the-riscos-package.md) and ROSLIN's other packages accept either form.

Convert with [riscos::path](02-the-riscos-package.md#riscospath) and [riscos::name](02-the-riscos-package.md#riscosname):

```tcl
set p [riscos::path Home.Notes.todo]     ;# a Linux path
set f [open $p r]
puts [riscos::name $p]                    ;# its RISC OS name
puts [riscos::name [pwd]]                 ;# the current directory
```

When a script is given to `*Tcl`, `tclsh` accepts a RISC OS name or a Linux path, and converts a RISC OS name before Tcl starts. Therefore [argv0](../library/15-global-variables.md#argv0) and [info script](../library/11-introspection.md#info-script) are always Linux paths.

Files that a RISC OS program sends, such as the path of a file dropped on a window, are RISC OS names. The [declaritive package](05-windows.md) converts them to Linux paths before a bound script sees them.

## File types

A RISC OS file type is a 12-bit number, written as three hexadecimal digits, that identifies the kind of file. On ROSLIN it is stored in a `,xxx` suffix on the Linux name, or, for a name without one, inferred from an extension such as `.tcl`.

| Type | Name | Linux names | A double-click |
|---|---|---|---|
| &A6D | `Tcl` | `name,a6d`, `name.tcl` | Runs the script in a task window |
| &A6C | `Workflow` | `name,a6c`, `name.workflow` | Opens it in `!Workflows` |
| &FFF | `Text` | `name,fff`, `name.txt` | Opens it in a text editor |
| &FEB | `Obey` | `name,feb` | Obeys it as a list of `*` commands |

Read a file's type with [riscos::file type](02-the-riscos-package.md#riscosfile-type), set it with [riscos::file settype](02-the-riscos-package.md#riscosfile-settype), and list a directory as the Filer shows it with [riscos::file list](02-the-riscos-package.md#riscosfile-list).

A file written by Tcl's own commands takes its type from its Linux name. To create a text file that RISC OS programs open as text, give it the suffix or set the type afterwards:

```tcl
set path [riscos::path Home.Notes.Out]
writeFile $path "hello\n"
riscos::file settype $path Text
```

## System variables

A system variable is a named value held by the desktop and shared by every program in it. RISC OS uses them for configuration. For example, `Tcl$Dir` gives the location of `!Tcl`, `Run$Path` lists where `*Run` looks for programs, `Alias$Name` defines a `*` command, and `Sys$Time` gives the time. Names are not case-sensitive.

| Way | Example |
|---|---|
| Read | `riscos::var get {Tcl$Dir}`, `$env(Tcl\$Dir)`, `star Show Tcl$Dir` |
| Set | `riscos::var set {MyApp$Colour} red`, `Set MyApp$Colour red` at the prompt |
| Remove | `riscos::var unset {MyApp$Colour}`, `Unset MyApp$Colour` at the prompt |
| Expand references | `riscos::gstrans "<Tcl\$Dir>.bin"` |
| List | `riscos::var names {Sys$*}` |

A variable may be a string, a number or a macro, which is expanded each time it is read. See [riscos::var](02-the-riscos-package.md#riscosvar).

Through the array `env`, a script can also read system variables that are not in Linux's environment, for example `$env(Sys\$Time)`. Writing `env(Name)` sets only the Linux environment variable, which programs that Tcl starts inherit. See [The environment](01-the-shell.md#the-environment).

These are the variables that matter most to a Tcl program on ROSLIN:

| Variable | Set by | Meaning |
|---|---|---|
| `Tcl$Dir` | `!Tcl`'s `!Boot` | Where `!Tcl` is. `*Tcl` needs it. |
| `Alias$Tclsh` | `!Tcl`'s `!Boot` | Defines `*Tclsh`, which runs `<Tcl$Dir>.bin.tclsh` |
| `Alias$@RunType_A6D` | `!Tcl`'s `!Boot` | How a Tcl file is run when it is double-clicked |
| `Choices$Write` | The desktop | Where choices are kept. Tcl's own files are in `<Choices$Write>.Tcl`. |
| `Sys$ReturnCode` | The command line | The status of the last program run |
| `Sys$RCLimit` | The desktop | The highest status that is not an error |
| `Obey$Dir` | An Obey file | The directory of the Obey file being run |

## RISC OS errors

A RISC OS error has a number and a message. In Tcl it is an error whose message is the RISC OS message and whose error code is the list `RISCOS number message`, with the number in hexadecimal such as `0xD6`.

```tcl
try {
    star Copy Home.NoSuchFile Home.Backup
} trap {RISCOS 0xD6} {msg} {
    puts "not found: $msg"
} trap RISCOS {msg opts} {
    puts "RISC OS error [lindex [dict get $opts -errorcode] 1]: $msg"
}
```

ROSLIN's command line reports an error's text but not its number, so for a `*` command's error the number is chosen from the text:

| Number | When |
|---|---|
| `0xD6` | The message ends with `not found` |
| `0xFE` | Any other error from the command line. The message is `Bad command` when the command line gave no text. |

Other numbers come from their sources:

| Number | Message | Source |
|---|---|---|
| `0x11` | `Escape` | Escape pressed while a typed command ran |
| `0x124` | `System variable 'x' not found` | [riscos::var get](02-the-riscos-package.md#riscosvar-get) without a default |
| `0x1E6` | Various | A SWI that libriscos does not handle, a failed ROSApps SWI, or a failure to set or list variables |
| `0xD6` | `Not found`, `Not a directory` | [riscos::file](02-the-riscos-package.md#riscosfile) |
| `0xFE` | `Bad file type` | [riscos::file settype](02-the-riscos-package.md#riscosfile-settype) |
| The SWI's own | The SWI's own | Any SWI called by [riscos::swi](02-the-riscos-package.md#riscosswi) |
| Declaritive's own | Declaritive's own | The [declaritive package](05-windows.md) |

A SWI that is not known by name has the error code `RISCOS SWI name` instead.

## Escape

In a task window, Escape sends the program an interrupt. At Tcl's prompt, Escape while a command is running ends that command with the error `Escape` and the error code `RISCOS 0x11 Escape`, and the prompt continues. A command waiting in the event loop, in `vwait` or `update`, is ended the same way. Escape at an idle prompt abandons the line being typed. A script run on its own is ended by Escape, as any program is.

## Text

Text is passed between Tcl and RISC OS in UTF-8, in both directions: file names, `*` command lines and their output, system variables and SWI strings. ROSLIN's file names are Linux's, which are UTF-8. See [Characters and encodings](../appendix/05-characters.md).

## See also

- [The riscos package](02-the-riscos-package.md)
- [Files and directories](../library/06-files.md)
- [Errors](../language/09-errors.md)

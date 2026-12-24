# Files and names

A BCPL program on ROSLIN names files in the RISC OS way, and ROSLIN finds them in the Linux file system. This chapter explains RISC OS file names, file types and system variables as a BCPL program encounters them: in `*BCPL`, in `GET`, in the stream routines and in SWIs.

## RISC OS file names

A RISC OS file name is a path whose parts are separated by dots.

| Part | Meaning | Example |
|---|---|---|
| `FS::Disc.` | The filing system and disc | `RAM::RamDisc0.` |
| `$` | The root directory of the disc | `RAM::RamDisc0.$.Programs` |
| `.` | The separator between directories and the leaf | `Programs.Hello` |
| `^` | The parent directory | `^.Lib.Util` |
| `@` | The current directory | `@.Hello` |
| `/` | A dot within a leaf name | `util/bcl` is the leaf `util.bcl` |
| `<Name>` | The value of a system variable | `<Wimp$ScrapDir>.Notes` |
| `Name:` | A path variable, `Name$Path`, searched in order | `BCPL:` if `BCPL$Path` is set |

A name without a filing system is relative to the current directory. ROSLIN maps each RISC OS name to a Linux path, in the way that libriscos's FileSwitch does for every ROSLIN program.

## Where names are used

| Place | Names it accepts |
|---|---|
| `*BCPL <file>` | A RISC OS name or a Linux path |
| `GET "name"` | A name relative to the including file's directory, or a library name. See [GET](../language/11-modules-and-get.md#get). |
| `FINDINPUT`, `FINDOUTPUT`, `FINDAPPEND` | A RISC OS name, through `OS_Find` |
| SWIs such as `OS_File` | Whatever the SWI accepts |

The compiler records a program's own name as a RISC OS name. Error messages use it, and `GET` looks beside it.

## File types

RISC OS records a 12-bit [file type](../glossary.md#f) for each file. On the Linux file system ROSLIN keeps the type as a suffix on the file's name, consisting of a comma and three hexadecimal digits. A program names the file without the suffix.

| Type | Name | Use with BCPL |
|---|---|---|
| &A76 | `BCPL` | BCPL source. `Hello` is stored as `Hello,a76`. |
| &FFF | `Text` | Plain text, which may also hold BCPL source |
| &FE6 | `UnixEx` | A Linux executable, such as a [bundle](../guide/04-running-programs.md#bundles) |
| &FEB | `Obey` | A file of `*` commands, such as `!Run` |

A file created by `FINDOUTPUT` has the type that RISC OS gives to new files. To set another type, run the `*SetType` command:

```bcpl
riscos_cli("SetType <Wimp$ScrapDir>.Out Text")
```

## System variables

A system variable is a named string that RISC OS keeps for all programs, such as `Wimp$ScrapDir`. A file name may use one in angle brackets, and a program reads and sets them like this:

```bcpl
LET START() BE $(
    LET e = riscos_cli("Set MyProg$Greeting Hello")
    WRITES(riscos_getenv("MyProg$Greeting")); NEWLINE()
$)
```

These variables are relevant to BCPL programs.

| Variable | Meaning |
|---|---|
| `BCPL$Dir` | The `!BCPL` application's directory, set by its `!Boot` |
| `Wimp$ScrapDir` | A directory for temporary files |
| `Sys$ReturnCode` | The exit status of the last program the command line ran |
| `Sys$Time` | The time of day, as text |
| `Alias$BCPL` | The definition of the `*BCPL` command |

`ROSLIN_TARGET` is not a system variable but a Linux environment variable. `!GraphTask` and `!GamePane` set it to `graphtask` or `gamepane` for the programs they run, and libriscos's game pane SWIs read it. See [run targets](../guide/04-running-programs.md#run-targets).

## Reading and writing files

The stream routines read and write files byte by byte. See [input and streams](../library/02-input-and-streams.md). To read or write a whole file at once, call `OS_File` through `SYS`. Its reason 255, with R2 the address of a buffer and R3 set to 0, loads a file into that buffer. Its reason 10 saves a block of memory, from R4 up to R5, as a file of the type in R2:

```bcpl
// Saves the first n bytes of buf as a text file
LET save(name, buf, n) = VALOF $( LET r = VEC 9
    r!0 := 10                     // save with a file type
    r!1 := name
    r!2 := #XFFF                  // Text
    r!4 := buf
    r!5 := buf + n
    RESULTIS XSYS(#X08, r)        // OS_File; 0 if it worked
$)
```

`OS_File` is handled by libriscos, like the other SWIs. Check its result with `XSYS` before relying on it.

## See also

- [Input and streams](../library/02-input-and-streams.md)
- [The riscos module](02-the-riscos-module.md)
- [The application](../guide/01-the-application.md#the-bcpl-file-type)

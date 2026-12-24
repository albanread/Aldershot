# Files, commands and system variables

This chapter describes how a FasterBASIC program on ROSLIN names files, reads and writes them, runs RISC OS commands, and reads and sets system variables. In this build, files are handled through SWIs, because the language's own file statements cannot be run.

## File names

ROSLIN stores RISC OS files on a Linux file system. A file has two names:

| Form | Example | Notes |
|---|---|---|
| The RISC OS name | `$.Apps.Hello` | Directories are separated by `.`. A `/` in a leaf name stands for a `.` in the Linux name. |
| The Linux name | `/disc/Apps/Hello,a75` | Directories are separated by `/`. The [file type](../glossary.md#f) is a `,xxx` suffix. |

A RISC OS name may start with a path variable, such as `<FasterBASIC$Dir>.Examples.Hello`, or with a path such as `HostFS::` or `Resources:`. libriscos translates these to Linux paths.

### How a file name is found

When you name a program to `*FasterBASIC`, and when a SWI is given a file name, the name is found in this order:

1. If a Linux file or directory of exactly that name exists, it is used.
2. Otherwise the name is read as a RISC OS name and translated to a Linux path.
3. If no file has that path, a file with the same path and any `,xxx` type suffix is used.

So `*FasterBASIC Examples.Hello`, `*FasterBASIC Examples/Hello,a75` and the full Linux path all name the same file.

A RISC OS name given to a SWI from FasterBASIC is passed as a string, in which each character from 0 to 255 becomes one byte. Use RISC OS names in programs that may also run on RISC OS itself.

See also: [file names](#file-names), [the * command](../guide/01-the-application.md).

## File statements

FasterBASIC's own file statements are recognised by the compiler, but this build cannot run them. A program that uses `OPEN`, `CLOSE`, `PRINT #`, `INPUT #`, `LINE INPUT #` or `SEEK`, or the functions `EOF`, `LOF`, `LOC`, `FREEFILE`, `SLURP` or the statement `SPIT`, does not compile, with an error naming the missing routine, such as `Error: the box's runtime has no basic_open`. The statements `FIELD`, `LSET`, `RSET`, `PUT` and `GET` are accepted and compiled to nothing.

[What this build provides](../appendix/03-roslin-build.md#file-statements) lists their syntax. The sections below do the same work with SWIs.

### OPEN

```
OPEN file$ FOR mode AS #number
```

`OPEN` opens a file. The modes are `INPUT`, `OUTPUT`, `APPEND`, `BINARY` and `RANDOM`. It is not available in this build. Use [OS_Find](#reading-a-file-a-byte-at-a-time) instead.

See also: [CLOSE](#close), [reading a file a byte at a time](#reading-a-file-a-byte-at-a-time).

### CLOSE

```
CLOSE [#number]
```

`CLOSE` closes a file. It is not available in this build. Use `OS_Find` with reason 0 instead.

See also: [OPEN](#open).

### SEEK

```
SEEK #number, position
```

`SEEK` moves a file's pointer. It is not available in this build. Use `OS_Args` with reason 1 instead.

See also: [LOC](#loc).

### EOF

```
EOF(number)
```

`EOF` reports whether a file has been read to its end. It is not available in this build, because open files are not provided. With `OS_BGet`, a value in R0 above 255 shows that the end has been reached.

See also: [reading a file a byte at a time](#reading-a-file-a-byte-at-a-time).

### LOF

```
LOF(number)
```

`LOF` returns a file's length. It is not available in this build. Read the length with `OS_File` 5, as [reading a whole file](#reading-a-whole-file) shows.

See also: [reading a whole file](#reading-a-whole-file).

### LOC

```
LOC(number)
```

`LOC` returns a file's current position. It is not available in this build, but `OS_Args` with reason 0 reads the position of a file handle.

See also: [SEEK](#seek).

### FREEFILE

```
FREEFILE()
```

`FREEFILE` returns the next free file number. It is not available in this build, because `OS_Find` chooses the handle itself.

See also: [OPEN](#open).

## Reading a whole file

`OS_File` 5 reads a file's catalogue information, with its length in R4. `OS_File` 255 loads the file into memory.

```fasterbasic
FUNCTION ReadFile$(name AS STRING)
    DIM kind AS INTEGER, bytes AS INTEGER, b AS INTEGER, s AS STRING, i AS INTEGER
    SYS "OS_File", 5, name TO kind, , , , bytes
    IF kind <> 1 THEN
        ReadFile$ = ""
        EXIT FUNCTION
    END IF
    b = BLOCK(bytes + 1)
    SYS "OS_File", 255, name, b, 0
    FOR i = 0 TO bytes - 1
        s = s + CHR$(PEEK(b + i))
    NEXT i
    ReadFile$ = s
END FUNCTION

text$ = ReadFile$("<FasterBASIC$Dir>.!Help")
PRINT LEN(text$); " characters"
```

`OS_File` 5 returns the object's kind in R0: 0 if there is none, 1 for a file, 2 for a directory. It does not raise an error for a missing file.

The block is freed only when the program ends, so this method suits a few files of moderate size. A `BLOCK` is at most 16 MB.

## Writing a whole file

`OS_File` 10 saves memory as a file of a given type. R2 is the type, R4 the start of the data and R5 the address just past its end.

```fasterbasic
SUB WriteFile(name AS STRING, body AS STRING, filetype AS INTEGER)
    DIM b AS INTEGER, i AS INTEGER, n AS INTEGER
    n = LEN(body)
    b = BLOCK(n + 1)
    FOR i = 1 TO n
        POKE b + i - 1, ASC(MID$(body, i, 1))
    NEXT i
    SYS "OS_File", 10, name, filetype, 0, b, b + n
END SUB

WriteFile "$.tmp.Note", "Saved by FasterBASIC" + CHR$(10), &FFF
```

The file `Note` is written with type &FFF (Text), as `/tmp/Note,fff` on the Linux disc.

## Reading a file a byte at a time

`OS_Find` opens a file and returns a file handle. `OS_BGet` reads one byte into R0. At the end of the file R0 is &FFFFFFFF, which is above 255. On RISC OS the C flag also marks the end, but `SYS` on ROSLIN reports only the V flag, so test R0 instead. `OS_Find` with reason 0 closes the file.

```fasterbasic
SYS "OS_Find", &40, "<FasterBASIC$Dir>.Examples.Hello" TO h%
lines% = 0
DO
    SYS "OS_BGet", , h% TO c%
    IF c% > 255 THEN EXIT DO
    IF c% = 10 THEN lines% = lines% + 1
LOOP
SYS "OS_Find", 0, h%
PRINT lines%; " lines"
```

| `OS_Find` reason | Opens |
|---|---|
| &40 | An existing file, to read |
| &80 | A new file, to write |
| &C0 | An existing file, to read and write |
| 0 | Closes the handle in R1 |

`OS_BPut` writes the byte in R0 to the handle in R1. `OS_GBPB` moves blocks of bytes between memory and a file.

## Running commands

A RISC OS **\* command** is a line of text that the command line interpreter runs, such as `Set`, `Echo` or `Filer_OpenDir`. A program runs one with [SHELL](../library/01-console-io.md#shell), or with the SWI `OS_CLI`:

```fasterbasic
SHELL "Filer_OpenDir <FasterBASIC$Dir>.Examples"
SYS "XOS_CLI", "Set FB$Last Hello" TO ; f%
IF f% BAND 1 THEN PRINT "The command failed"
```

`SHELL` prints a failing command's message and continues. `OS_CLI` in its plain form stops the program with the error, whereas in its X form it sets the V flag.

## System variables

A **system variable** is a named value kept by RISC OS, such as `Sys$Time` or `FasterBASIC$Dir`. On ROSLIN the system variables include the program's Linux environment.

### Reading a system variable

`OS_ReadVarVal` copies a variable's value into a block. With R4 = 3 the value is expanded to text. R2 after the call is the value's length.

```fasterbasic
FUNCTION GetVar$(name AS STRING)
    DIM b AS INTEGER, n AS INTEGER, f AS INTEGER
    b = BLOCK(256)
    SYS "XOS_ReadVarVal", name, b, 255, 0, 3 TO , , n; f
    IF f BAND 1 THEN
        GetVar$ = ""
    ELSE
        POKE b + n, 0
        GetVar$ = PEEK$(b)
    END IF
END FUNCTION

PRINT "The time is "; GetVar$("Sys$Time")
PRINT "FasterBASIC is in "; GetVar$("FasterBASIC$Dir")
```

The X form returns an error, with V set, when the variable does not exist.

See also: [setting a system variable](#setting-a-system-variable), [ENVIRON$](../library/04-conversion-and-bits.md#environ).

### Setting a system variable

`OS_SetVarVal` sets a variable. R0 is the name, R1 the value, R2 its length and R4 its kind (0 for a string). A `*Set` command does the same:

```fasterbasic
v$ = "fast"
SYS "OS_SetVarVal", "MyProg$Mode", v$, LEN(v$), 0, 0
SHELL "Set MyProg$Mode fast"
```

See also: [reading a system variable](#reading-a-system-variable), [SHELL](../library/01-console-io.md#shell).

## See also

- [SWIs and memory](01-sys.md)
- [The ROSLIN environment](05-environment.md)
- [What this build provides](../appendix/03-roslin-build.md)

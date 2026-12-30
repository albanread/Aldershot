# Files

A BASIC program reads and writes files through channels. A channel is a number that the operating system returns when a file is opened, and every other file statement takes it after `#`. This chapter describes opening and closing files, reading and writing bytes, lines and values, and moving around in a file. File names follow RISC OS's rules, which [files and RISC OS names](../riscos/03-files-and-names.md) explains for ROSLIN.

## Channels

`OPENIN`, `OPENOUT` and `OPENUP` return a channel. Keep it in an integer variable and pass it to the other statements:

```basic
f% = OPENOUT("HostFS::home.$.Documents.notes")
PRINT#f%, "first", 2, 3.5
CLOSE#f%
```

- A channel follows `#` as a single operand, so `BGET#f%+1` is `(BGET#f%)+1`. Use brackets for an expression, as in `BGET#(f%+1)`.
- Without the `#`, BASIC raises error 45, `Missing #`.
- A channel that is not open raises the filing system's error, such as `Channel` or `Handle is either illegal or has been closed`.
- An error does not close files, and BASIC does not close them when a program ends. Close every file you open. In alone mode, the files close when the engine ends.

## Opening and closing

### OPENIN

```basic
OPENIN filename
```

`OPENIN` opens an existing file for reading and returns its channel. If the file does not exist, it returns 0 and raises no error, so test the result.

```basic
f% = OPENIN(name$)
IF f% = 0 THEN PRINT "No such file" : END
```

Writing to a file opened with `OPENIN` raises an error, `Not open for update`.

See also: [OPENOUT](#openout), [OPENUP](#openup), [CLOSE#](#close).

### OPENOUT

```basic
OPENOUT filename
```

`OPENOUT` creates a file, or empties an existing one, and opens it for reading and writing. It returns the channel. It never returns 0. When the file cannot be created, it raises the filing system's error.

```basic
out% = OPENOUT("<Choices$Write>.Scores")
```

The name `printer:` opens a print job, as [printing a page](../riscos/02-swis.md#printing-a-page) describes.

See also: [OPENIN](#openin).

### OPENUP

```basic
OPENUP filename
```

`OPENUP` opens an existing file for reading and writing, with its contents kept, and returns its channel. If the file does not exist, it returns 0.

```basic
f% = OPENUP(log$)
IF f% THEN PTR#f% = EXT#f% : BPUT#f%, "Started" : CLOSE#f%
```

See also: [OPENIN](#openin), [PTR#](#ptr).

The argument of the three open functions is a single operand, so a name built from parts needs brackets, as in `OPENIN(dir$ + ".data")`.

### CLOSE#

```basic
CLOSE#channel
CLOSE#0
```

`CLOSE#` closes a channel. The filing system writes out any data it still holds for the file, and the channel number may be allocated again.

`CLOSE#0` closes every file open on the current filing system, including files that other parts of the program, or other programs, opened. Use it with care.

See also: [OPENIN](#openin).

## Bytes and lines

### BPUT#

```basic
BPUT#channel, number
BPUT#channel, string [;]
```

`BPUT#` writes to a file at its pointer.

- With a number, it writes one byte, the low eight bits of the number.
- With a string, it writes the bytes of the string followed by a linefeed (10), which makes a line of a text file. With a `;` after the string, it writes no linefeed.

```basic
BPUT#f%, 65                   : REM the byte "A"
BPUT#f%, "A line of text"     : REM the text and a linefeed
BPUT#f%, "No newline";
```

See also: [BGET#](#bget), [GET$#](#get).

### BGET#

```basic
BGET#channel
```

`BGET#` reads the byte at the file's pointer, as a number from 0 to 255, and moves the pointer on by one.

At the end of the file, the first `BGET#` returns without an error and leaves the pointer where it is. The next one raises error 223, `End of file`. Test `EOF#` before reading to avoid both.

```basic
WHILE NOT EOF#f%
  b% = BGET#f%
  sum% += b%
ENDWHILE
```

See also: [EOF#](#eof), [BPUT#](#bput).

### GET$#

```basic
GET$#channel
```

`GET$#` reads a line of text from the file and returns it without its line end. It stops at a linefeed (10) or a carriage return (13), at the end of the file, or after 255 bytes. A file with carriage return and linefeed pairs gives an empty string after each line, so files written by `BPUT#`, with linefeeds only, read back most simply.

```basic
f% = OPENIN(name$)
WHILE NOT EOF#f%
  PRINT GET$#f%
ENDWHILE
CLOSE#f%
```

See also: [BPUT#](#bput), [EOF#](#eof).

## Position and length

### PTR#

```basic
PTR#channel
PTR#channel = position
```

`PTR#` is the file's pointer, which is the position, counting from 0, of the next byte to be read or written. Assigning to it moves the pointer. On a file opened for writing, a position past the end makes the file longer, filled with zero bytes. On a file opened with `OPENIN`, a position past the end raises error 183, `Outside file`.

```basic
PTR#f% = 0                    : REM back to the start
PTR#f% = EXT#f%               : REM to the end, to add to the file
```

See also: [EXT#](#ext).

### EXT#

```basic
EXT#channel
EXT#channel = length
```

`EXT#` is the length of the file in bytes. Assigning to it makes the file shorter or longer. A longer file is filled with zero bytes.

```basic
PRINT "The file holds "; EXT#f%; " bytes"
```

See also: [PTR#](#ptr).

### EOF#

```basic
EOF#channel
```

`EOF#` returns `TRUE` when the file's pointer is at its end, and `FALSE` otherwise. It is `TRUE` immediately for an empty file.

See also: [BGET#](#bget).

## Values

`PRINT#` and `INPUT#` write and read BASIC values in their own format, which keeps the kind of each value. A file written by `PRINT#` is read back exactly by `INPUT#`, but it is not a text file.

### PRINT#

```basic
PRINT#channel, value [, value ...]
```

`PRINT#` writes each value to the file:

| Value | Bytes written |
|---|---|
| An integer | &40, then the four bytes of the integer, most significant first |
| A real | &88, then the eight bytes of the double, high word first, each word least significant byte first |
| A string | &00, then its length in one byte, then its bytes in reverse order |

The values must be separated by commas.

```basic
f% = OPENOUT(name$)
PRINT#f%, count%, total, name$
CLOSE#f%
```

To write plain text, use `BPUT#` instead.

See also: [INPUT#](#input), [BPUT#](#bput).

### INPUT#

```basic
INPUT#channel, variable [, variable ...]
```

`INPUT#` reads values written by `PRINT#` into variables. An integer or a real can be read into either kind of numeric variable. It also reads reals written by older versions of BASIC in five bytes, which start with &80.

```basic
f% = OPENIN(name$)
INPUT#f%, count%, total, name$
CLOSE#f%
```

Errors: 6, `Type mismatch`, when the next value in the file is a string and the variable is numeric, or the reverse; 223, `End of file`.

See also: [PRINT#](#print), [GET$#](#get).

## A worked example

This program keeps a list of names in a text file, one to a line, and adds a name to it:

```basic
REM > AddName
file$ = "<Choices$Write>.Names"
INPUT "Name to add: " new$
f% = OPENUP(file$)
IF f% = 0 THEN f% = OPENOUT(file$)
PTR#f% = EXT#f%
BPUT#f%, new$
PTR#f% = 0
PRINT "The list:"
WHILE NOT EOF#f%
  PRINT "  "; GET$#f%
ENDWHILE
CLOSE#f%
```

## See also

- [Files and RISC OS names](../riscos/03-files-and-names.md), for the names of files and the places a program can reach.
- [Star commands](../riscos/01-star-commands.md#files-and-directories), for copying, renaming and deleting files.
- [SWIs](../riscos/02-swis.md), for `OS_File` and the other file SWIs.

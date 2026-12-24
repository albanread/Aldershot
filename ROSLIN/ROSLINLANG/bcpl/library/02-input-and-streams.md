# Input and streams

BCPL reads and writes through streams, in the classic way. A stream is a small number. A program selects one stream for input and one for output, and `RDCH`, `WRCH`, `WRITES`, `WRITEF` and the other routines use the selected streams. This chapter describes `RDCH` and the routines that open, select and close streams.

## Streams

| Stream | What it is |
|---|---|
| 1 | The keyboard: the console's input |
| 2 | The screen: the console's output |
| 3 and above | Files, opened by `FINDINPUT`, `FINDOUTPUT` and `FINDAPPEND` |

At the start of a run, stream 1 is selected for input and stream 2 for output. When the program ends, every file stream is closed, and anything written to it is saved.

Files are opened through RISC OS, by their RISC OS names. A file stream reads or writes through a buffer of 4096 bytes. See [files and names](../riscos/03-files-and-names.md) for how names are written.

```mermaid
flowchart LR
    prog["WRITES, WRITEF, WRCH ..."] --> sel["The selected output stream"]
    sel --> con["2: the console"]
    sel --> file["3 and above: a file"]
```

### RDCH

```bcpl
c := RDCH()
```

`RDCH` reads one character from the selected input stream and returns its code, from 0 to 255. At the end of the input it returns -1, which `libhdr` names `ENDSTREAMCH`.

From the console, input arrives a line at a time. The first `RDCH` waits until a whole line has been typed and Return pressed. The line's characters are then returned one by one, followed by the new-line character, 10. Once the console's input has ended, every later `RDCH` returns -1.

From a file, `RDCH` returns the file's bytes in order and then -1. `RDCH` on a stream that was opened for output returns -1.

```bcpl
GET "libhdr"

LET START() BE $(
    LET c, lines = RDCH(), 0
    UNTIL c = ENDSTREAMCH DO $(
        IF c = '*N' DO lines := lines + 1
        c := RDCH()
    $)
    WRITEF("%d lines*N", lines)
$)
```

See also: [WRCH](01-output.md#wrch), [ENDSTREAMCH](07-library-modules.md#endstreamch).

### FINDINPUT

```bcpl
s := FINDINPUT(name)
```

`FINDINPUT` opens the file `name` for reading and returns its stream number, or 0 if it cannot be opened, for example because it is not there. It does not select the stream. Call `SELECTINPUT` to do that.

| Parameter | Meaning |
|---|---|
| `name` | The file's name, as a string: a RISC OS name such as `<Wimp$ScrapDir>.Notes` |

See also: [SELECTINPUT](#selectinput), [ENDREAD](#endread).

### FINDOUTPUT

```bcpl
s := FINDOUTPUT(name)
```

`FINDOUTPUT` creates the file `name`, or empties it if it exists, opens it for writing and returns its stream number. It returns 0 if the file cannot be created. It does not select the stream.

See also: [SELECTOUTPUT](#selectoutput), [ENDWRITE](#endwrite).

### FINDAPPEND

```bcpl
s := FINDAPPEND(name)
```

`FINDAPPEND` opens the file `name` for writing at its end, so that what the program writes follows what the file already contains. If the file does not exist, it creates it. It returns the stream number, or 0.

### SELECTINPUT

```bcpl
SELECTINPUT(s)
```

`SELECTINPUT` makes stream `s` the selected input stream, and returns `s`. It returns 0 and changes nothing if `s` is not a stream that can be read: 1, or an open file stream made by `FINDINPUT`.

### SELECTOUTPUT

```bcpl
SELECTOUTPUT(s)
```

`SELECTOUTPUT` makes stream `s` the selected output stream, and returns `s`. It returns 0 and changes nothing if `s` is not a stream that can be written: 2, or an open file stream made by `FINDOUTPUT` or `FINDAPPEND`.

### INPUT

```bcpl
s := INPUT()
```

`INPUT` returns the number of the selected input stream.

### OUTPUT

```bcpl
s := OUTPUT()
```

`OUTPUT` returns the number of the selected output stream. A program can save it and restore it later:

```bcpl
LET old = OUTPUT()
SELECTOUTPUT(log)
WRITES("logged*N")
SELECTOUTPUT(old)
```

### ENDREAD

```bcpl
ENDREAD()
```

`ENDREAD` closes the selected input stream, if it is a file, and selects the keyboard, stream 1. It does nothing when the keyboard is selected.

### ENDWRITE

```bcpl
ENDWRITE()
```

`ENDWRITE` closes the selected output stream, if it is a file, and selects the screen, stream 2. What was written is saved to the file.

### ENDSTREAM

```bcpl
ENDSTREAM(s)
```

`ENDSTREAM` closes the file stream `s`, saving what was written to it. If `s` was selected for input or output, the keyboard or the screen is selected in its place. It does nothing for streams 1 and 2, or for a stream that is not open.

## An example

This program writes a file and reads it back. It is the `Files` example in `!BCPL`, without the line that reports the file's name.

```bcpl
GET "libhdr"

LET START() BE $(
    LET name = "<Wimp$ScrapDir>.BCPLDemo"
    LET out = FINDOUTPUT(name)
    LET inp, c, lines = 0, 0, 0
    IF out = 0 DO $( WRITES("Cannot write "); WRITES(name); NEWLINE(); RETURN $)
    SELECTOUTPUT(out)
    FOR i = 1 TO 5 DO WRITEF("Line %d of the file*N", i)
    ENDWRITE()
    inp := FINDINPUT(name)
    SELECTINPUT(inp)
    c := RDCH()
    UNTIL c = ENDSTREAMCH DO $(
        IF c = '*N' DO lines := lines + 1
        WRCH(c)
        c := RDCH()
    $)
    ENDREAD()
    WRITEF("%d lines read back*N", lines)
$)
```

## See also

- [Output](01-output.md)
- [Files and names](../riscos/03-files-and-names.md)

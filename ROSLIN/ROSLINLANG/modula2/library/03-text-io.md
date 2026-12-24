# Text input and output

The ISO library performs input and output through [channels](../glossary.md#c). A channel is a source or destination of data, which may be the terminal, a file or the program's arguments. The modules whose names start with `S`, such as `STextIO`, work on the default channels, which are the program's standard input and output. The modules without the `S`, such as `TextIO`, take a channel as their first parameter. This chapter describes the text modules and the read results.

## How text input works

Input is divided into lines. A read procedure takes characters from the current line and never passes its end. At the end of a line it stops and sets the read result to `endOfLine`. `SkipLine` moves past the end of the line to the next one. At the end of all input the read result is `endOfInput`.

After each read, the read result of the channel shows what happened. `SIOResult.ReadResult()` returns it for the default input channel, and `IOResult.ReadResult(cid)` returns it for any channel.

```modula2
MODULE Lines;
FROM STextIO IMPORT ReadString, SkipLine, WriteString, WriteLn;
IMPORT SIOResult, IOConsts;
VAR line: ARRAY [0..255] OF CHAR; n: CARDINAL;
BEGIN
  n := 0;
  LOOP
    ReadString(line);
    IF SIOResult.ReadResult() = IOConsts.endOfInput THEN EXIT END;
    SkipLine; INC(n);
    WriteString("> "); WriteString(line); WriteLn
  END
END Lines.
```

## IOConsts

### IOConsts.ReadResults

```
TYPE ReadResults = (notKnown, allRight, outOfRange, wrongFormat, endOfLine, endOfInput);
```

The results of a read operation.

| Value | Meaning |
|---|---|
| `notKnown` | No read has set a result yet |
| `allRight` | The data was read as expected |
| `outOfRange` | The data was well-formed but could not be held, for example a number too large or a string too long for its variable |
| `wrongFormat` | The data was not in the expected form, for example letters where a number was expected |
| `endOfLine` | The end of the line was reached before the expected data |
| `endOfInput` | The end of the input was reached before the expected data |

## SIOResult

### SIOResult.ReadResult

```
PROCEDURE ReadResult (): ReadResults;
```

Returns the result of the last read on the default input channel.

```modula2
ReadInt(n);
IF SIOResult.ReadResult() # IOConsts.allRight THEN SkipLine; WriteString("not a number") END
```

`SIOResult.ReadResults` is the same type as `IOConsts.ReadResults`.

## IOResult

### IOResult.ReadResult

```
PROCEDURE ReadResult (cid: IOChan.ChanId): ReadResults;
```

Returns the result of the last read on the channel `cid`.

```modula2
TextIO.ReadString(cid, line);
IF IOResult.ReadResult(cid) # IOConsts.allRight THEN ... END
```

## STextIO

`STextIO` reads and writes characters and strings on the default channels.

### STextIO.ReadChar

```
PROCEDURE ReadChar (VAR ch: CHAR);
```

Removes one character from the default input and assigns it to `ch`. The read result is `allRight`, or `endOfLine` or `endOfInput` if there was no character to read, in which case `ch` is `0C`.

```modula2
WriteString("Press Return"); ReadChar(ch)
```

See also: [STextIO.SkipLine](#stextioskipline).

### STextIO.ReadRestLine

```
PROCEDURE ReadRestLine (VAR s: ARRAY OF CHAR);
```

Removes the rest of the current line from the default input, up to but not including the line mark, and copies as much of it as fits into `s`. If the line is longer than `s`, the rest is discarded, and the read result is `outOfRange`. Otherwise it is `allRight`, `endOfLine` or `endOfInput`.

### STextIO.ReadString

```
PROCEDURE ReadString (VAR s: ARRAY OF CHAR);
```

Removes characters from the current line of the default input, as many as fit into `s` and no further than the line mark, and copies them to `s`. A `0C` follows them if there is room. The read result is `allRight`, `endOfLine` or `endOfInput`.

```modula2
ReadString(name); SkipLine
```

### STextIO.ReadToken

```
PROCEDURE ReadToken (VAR s: ARRAY OF CHAR);
```

Skips spaces, then removes the characters up to the next space or line mark and copies them to `s`. If the token is longer than `s`, the read result is `outOfRange`.

```modula2
ReadToken(word)
```

### STextIO.SkipLine

```
PROCEDURE SkipLine;
```

Removes the rest of the current line from the default input, including its line mark. The read result is `allRight`, or `endOfInput` at the end of the input.

### STextIO.WriteChar

```
PROCEDURE WriteChar (ch: CHAR);
```

Writes the character `ch` to the default output.

### STextIO.WriteLn

```
PROCEDURE WriteLn;
```

Writes a line mark, which is a linefeed, to the default output.

### STextIO.WriteString

```
PROCEDURE WriteString (s: ARRAY OF CHAR);
```

Writes the string in `s`, up to its first `0C`, to the default output.

```modula2
WriteString("Hello"); WriteLn
```

## TextIO

`TextIO` has the same procedures as `STextIO`, with a channel as the first parameter. Use it with the files of `SeqFile`, `StreamFile` and `RndFile`, with `ProgramArgs.ArgChan()`, and with the channels of `StdChans`.

```modula2
MODULE Copy;
IMPORT SeqFile, TextIO, IOResult, IOConsts;
FROM ChanConsts IMPORT OpenResults;
VAR inF, outF: SeqFile.ChanId; res: OpenResults; line: ARRAY [0..1023] OF CHAR;
BEGIN
  SeqFile.OpenRead(inF, "Source", SeqFile.read, res);
  IF res # SeqFile.opened THEN HALT(1) END;
  SeqFile.OpenWrite(outF, "Dest", SeqFile.write, res);
  IF res # SeqFile.opened THEN HALT(1) END;
  LOOP
    TextIO.ReadString(inF, line);
    IF IOResult.ReadResult(inF) = IOConsts.endOfInput THEN EXIT END;
    TextIO.SkipLine(inF);
    TextIO.WriteString(outF, line); TextIO.WriteLn(outF)
  END;
  SeqFile.Close(inF); SeqFile.Close(outF)
END Copy.
```

### TextIO.ReadChar

```
PROCEDURE ReadChar (cid: IOChan.ChanId; VAR ch: CHAR);
```

As [STextIO.ReadChar](#stextioreadchar), on the channel `cid`.

### TextIO.ReadRestLine

```
PROCEDURE ReadRestLine (cid: IOChan.ChanId; VAR s: ARRAY OF CHAR);
```

As [STextIO.ReadRestLine](#stextioreadrestline), on the channel `cid`.

### TextIO.ReadString

```
PROCEDURE ReadString (cid: IOChan.ChanId; VAR s: ARRAY OF CHAR);
```

As [STextIO.ReadString](#stextioreadstring), on the channel `cid`.

### TextIO.ReadToken

```
PROCEDURE ReadToken (cid: IOChan.ChanId; VAR s: ARRAY OF CHAR);
```

As [STextIO.ReadToken](#stextioreadtoken), on the channel `cid`.

### TextIO.SkipLine

```
PROCEDURE SkipLine (cid: IOChan.ChanId);
```

As [STextIO.SkipLine](#stextioskipline), on the channel `cid`.

### TextIO.WriteChar

```
PROCEDURE WriteChar (cid: IOChan.ChanId; ch: CHAR);
```

Writes the character `ch` to the channel `cid`.

### TextIO.WriteLn

```
PROCEDURE WriteLn (cid: IOChan.ChanId);
```

Writes a line mark to the channel `cid`.

### TextIO.WriteString

```
PROCEDURE WriteString (cid: IOChan.ChanId; s: ARRAY OF CHAR);
```

Writes the string in `s` to the channel `cid`.

## Characters on the way out

A `CHAR` is a 16-bit code unit, but the terminal and RISC OS files hold bytes. Text written to the terminal is converted to Latin-1, with `?` for a character above 255. [Character set](../appendix/05-character-set.md) describes the conversions.

## See also

- [Number input and output](04-number-io.md)
- [Channels and files](05-channels-and-files.md)
- [Running programs](../guide/05-running-programs.md#input)

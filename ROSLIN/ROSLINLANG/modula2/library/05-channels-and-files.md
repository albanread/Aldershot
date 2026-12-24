# Channels and files

A channel is the ISO library's connection to a source or destination of data. The text and number modules read and write channels, and the modules in this chapter open and close them. `ChanConsts` defines the flags and results of opening, `IOChan` is the general interface to an open channel, and `SeqFile`, `StreamFile`, `RndFile`, `TermFile`, `StdChans` and `ProgramArgs` create channels of different kinds.

## Files on ROSLIN

The file modules open files through RISC OS's `OS_Find`, read and write them through `OS_GBPB` and move in them through `OS_Args`. A file name is therefore a RISC OS name, such as `<Wimp$ScrapDir>.Notes` or `$.Documents.Letter`, and may use system variables and paths. [Files, names and system variables](../riscos/02-files-and-system-variables.md) describes RISC OS names.

The text procedures write a `CHAR` to a file in UTF-8, and read UTF-8 back into `CHAR`s, so text survives a round trip whatever its characters. Raw procedures move bytes unchanged. A file that the program has written has the type the filing system gives a new file. Set its type with `OS_File` 18 if it matters.

Opening a file for writing does not shorten it. `SeqFile.OpenWrite`, `SeqFile.Rewrite` and `StreamFile.Open` write over an existing file from its start, and bytes beyond the end of the new contents remain. To replace a file, use `RndFile.OpenClean`, which empties it, or delete the file first with `OS_File` 6.

When the program ends, files it left open are closed.

## ChanConsts

### ChanConsts.ChanFlags

```
TYPE ChanFlags = (readFlag, writeFlag, oldFlag, textFlag, rawFlag, interactiveFlag, echoFlag);
TYPE FlagSet = SET OF ChanFlags;
```

The flags that a program passes when it opens a channel, and that `IOChan.CurrentFlags` reports.

| Flag | Constant | Meaning |
|---|---|---|
| `readFlag` | `read` | Input is wanted |
| `writeFlag` | `write` | Output is wanted |
| `oldFlag` | `old` | The file must exist already |
| `textFlag` | `text` | Text operations are wanted |
| `rawFlag` | `raw` | Raw operations are wanted |
| `interactiveFlag` | `interactive` | Interactive use |
| `echoFlag` | `echo` | Input is echoed |

The constants are one-element `FlagSet`s, which are combined with `+`, for example `SeqFile.write + SeqFile.old`. `SeqFile`, `StreamFile`, `RndFile` and `TermFile` export the same constants.

### ChanConsts.OpenResults

```
TYPE OpenResults = (opened, wrongNameFormat, wrongFlags, tooManyOpen, outOfChans,
                    wrongPermissions, noRoomOnDevice, noSuchFile, fileExists, wrongFileType,
                    noTextOperations, noRawOperations, noMixedOperations, alreadyOpen, otherProblem);
```

The result of an open. `opened` means success. In this library a file that cannot be opened, for any reason, is reported as `noSuchFile`, and a channel that cannot be created as `noRoomOnDevice`.

## SeqFile

`SeqFile` opens files for sequential reading or writing. A channel can be turned round to read what it has written, or to write again from the start.

### SeqFile.OpenWrite

```
PROCEDURE OpenWrite (VAR cid: ChanId; name: ARRAY OF CHAR; flags: FlagSet; VAR res: OpenResults);
```

Opens the file `name` for writing, from its start. Without `old` in `flags`, a file that does not exist is created. With `old`, the file must exist. `res` is `opened` on success, and `cid` is then the channel.

```modula2
SeqFile.OpenWrite(cid, "<Wimp$ScrapDir>.M2Files", SeqFile.write, res);
IF res # SeqFile.opened THEN WriteString("cannot write"); WriteLn; HALT(1) END
```

### SeqFile.OpenAppend

```
PROCEDURE OpenAppend (VAR cid: ChanId; name: ARRAY OF CHAR; flags: FlagSet; VAR res: OpenResults);
```

Opens the file `name` for writing at its end. A file that does not exist is created unless `flags` includes `old`.

### SeqFile.OpenRead

```
PROCEDURE OpenRead (VAR cid: ChanId; name: ARRAY OF CHAR; flags: FlagSet; VAR res: OpenResults);
```

Opens the existing file `name` for reading from its start.

```modula2
SeqFile.OpenRead(cid, "<Wimp$ScrapDir>.M2Files", SeqFile.read, res)
```

### SeqFile.IsSeqFile

```
PROCEDURE IsSeqFile (cid: ChanId): BOOLEAN;
```

`TRUE` if `cid` is a channel opened by `SeqFile`.

### SeqFile.Reread

```
PROCEDURE Reread (cid: ChanId);
```

Flushes the channel, moves to the start of the file and makes the channel an input channel.

### SeqFile.Rewrite

```
PROCEDURE Rewrite (cid: ChanId);
```

Moves to the start of the file and makes the channel an output channel. The file is not shortened.

### SeqFile.Close

```
PROCEDURE Close (VAR cid: ChanId);
```

Closes the file and sets `cid` to an invalid channel.

## StreamFile

### StreamFile.Open

```
PROCEDURE Open (VAR cid: ChanId; name: ARRAY OF CHAR; flags: FlagSet; VAR res: OpenResults);
```

Opens the file `name` as a stream, for reading if `flags` includes `read` and for writing if it includes `write`. A file opened for writing without `old` is created if it does not exist.

```modula2
StreamFile.Open(cid, "Log", StreamFile.write + StreamFile.text, res)
```

### StreamFile.IsStreamFile

```
PROCEDURE IsStreamFile (cid: ChanId): BOOLEAN;
```

`TRUE` if `cid` is a channel opened by `StreamFile`.

### StreamFile.Close

```
PROCEDURE Close (VAR cid: ChanId);
```

Closes the stream.

## RndFile

`RndFile` opens files for random access, so the program can move to any position and read or write there.

### RndFile.OpenOld

```
PROCEDURE OpenOld (VAR cid: ChanId; name: ARRAY OF CHAR; flags: FlagSet; VAR res: OpenResults);
```

Opens the existing file `name`, for reading and, if `flags` includes `write`, for writing.

### RndFile.OpenClean

```
PROCEDURE OpenClean (VAR cid: ChanId; name: ARRAY OF CHAR; flags: FlagSet; VAR res: OpenResults);
```

Opens the file `name`, creating it if it does not exist, and empties it.

```modula2
RndFile.OpenClean(cid, "Data", RndFile.write + RndFile.raw, res)
```

### RndFile.IsRndFile

```
PROCEDURE IsRndFile (cid: ChanId): BOOLEAN;
```

`TRUE` if `cid` is a channel opened by `RndFile`.

### RndFile.IsRndFileException

```
PROCEDURE IsRndFileException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `RndFile`.

### RndFile.FilePos

```
CONST FilePosSize = 8;
TYPE FilePos = ARRAY [1..FilePosSize] OF SYSTEM.LOC;
```

A position in a file. Its contents are private, so obtain positions from `StartPos`, `CurrentPos`, `EndPos` and `NewPos`.

### RndFile.StartPos

```
PROCEDURE StartPos (cid: ChanId): FilePos;
```

The position of the start of the file.

### RndFile.CurrentPos

```
PROCEDURE CurrentPos (cid: ChanId): FilePos;
```

The current position in the file.

### RndFile.EndPos

```
PROCEDURE EndPos (cid: ChanId): FilePos;
```

The position just after the last byte of the file.

### RndFile.NewPos

```
PROCEDURE NewPos (cid: ChanId; chunks: INTEGER; chunkSize: CARDINAL; from: FilePos): FilePos;
```

The position `chunks * chunkSize` bytes after `from`, or before it if `chunks` is negative. A position before the start of the file is treated as the start.

```modula2
RndFile.SetPos(cid, RndFile.NewPos(cid, n, SIZE(Record), RndFile.StartPos(cid)))
```

### RndFile.SetPos

```
PROCEDURE SetPos (cid: ChanId; pos: FilePos);
```

Moves to the position `pos`.

### RndFile.Close

```
PROCEDURE Close (VAR cid: ChanId);
```

Closes the file.

## TermFile

### TermFile.Open

```
PROCEDURE Open (VAR cid: ChanId; flags: FlagSet; VAR res: OpenResults);
```

Opens a channel to the terminal, which is the program's standard input and output.

### TermFile.IsTermFile

```
PROCEDURE IsTermFile (cid: ChanId): BOOLEAN;
```

`TRUE` if `cid` is a channel opened by `TermFile`.

### TermFile.Close

```
PROCEDURE Close (VAR cid: ChanId);
```

Closes the channel.

## StdChans

`StdChans` provides the standard channels, which are fixed, and the default channels, which the `S` modules use and a program may change.

### StdChans.StdInChan

```
PROCEDURE StdInChan (): ChanId;
```

The standard input channel.

### StdChans.StdOutChan

```
PROCEDURE StdOutChan (): ChanId;
```

The standard output channel.

### StdChans.StdErrChan

```
PROCEDURE StdErrChan (): ChanId;
```

The standard error channel.

### StdChans.NullChan

```
PROCEDURE NullChan (): ChanId;
```

A channel that discards output and supplies no input.

### StdChans.InChan

```
PROCEDURE InChan (): ChanId;
```

The default input channel, which `STextIO`, `SWholeIO` and the other `S` modules read. It is initially the standard input.

### StdChans.OutChan

```
PROCEDURE OutChan (): ChanId;
```

The default output channel. It is initially the standard output.

### StdChans.ErrChan

```
PROCEDURE ErrChan (): ChanId;
```

The default error channel. It is initially the standard error channel.

### StdChans.SetInChan

```
PROCEDURE SetInChan (cid: ChanId);
```

Makes `cid` the default input channel. After this, `STextIO.ReadString` reads from `cid`.

### StdChans.SetOutChan

```
PROCEDURE SetOutChan (cid: ChanId);
```

Makes `cid` the default output channel. This sends the output of `STextIO` and `SWholeIO` to a file, for example:

```modula2
SeqFile.OpenWrite(log, "Report", SeqFile.write, res);
StdChans.SetOutChan(log);
WriteString("this goes to the file"); WriteLn;
StdChans.SetOutChan(StdChans.StdOutChan());
SeqFile.Close(log)
```

### StdChans.SetErrChan

```
PROCEDURE SetErrChan (cid: ChanId);
```

Makes `cid` the default error channel.

### StdChans.Synchronize

```
PROCEDURE Synchronize (): BOOLEAN;
```

Returns `TRUE`. It exists for compatibility.

## ProgramArgs

`ProgramArgs` reads the program's command-line arguments as a channel. The channel holds one argument at a time.

### ProgramArgs.ArgChan

```
PROCEDURE ArgChan (): ChanId;
```

The channel that holds the current argument. Read it with `TextIO`.

### ProgramArgs.IsArgPresent

```
PROCEDURE IsArgPresent (): BOOLEAN;
```

`TRUE` if there is a current argument to read.

### ProgramArgs.NextArg

```
PROCEDURE NextArg ();
```

Moves the channel to the next argument.

```modula2
WHILE ProgramArgs.IsArgPresent() DO
  TextIO.ReadToken(ProgramArgs.ArgChan(), a);
  WriteString(a); WriteLn;
  ProgramArgs.NextArg()
END
```

The first argument is the first word after the file name on the `*Modula2` command line.

## IOChan

`IOChan` is the general interface to a channel, which every kind of channel supports. The text and number modules are built on it.

### IOChan.ChanId

```
TYPE ChanId;
```

An opaque channel identifier. `SeqFile.ChanId` and the others are the same type.

### IOChan.InvalidChan

```
PROCEDURE InvalidChan (): ChanId;
```

A value that is not a channel.

### IOChan.Look

```
PROCEDURE Look (cid: ChanId; VAR ch: CHAR; VAR res: IOConsts.ReadResults);
```

Returns the next character of the input without removing it, together with the read result.

### IOChan.Skip

```
PROCEDURE Skip (cid: ChanId);
```

Removes the next character, or the line mark, from the input.

### IOChan.SkipLook

```
PROCEDURE SkipLook (cid: ChanId; VAR ch: CHAR; VAR res: IOConsts.ReadResults);
```

Removes the next character and returns the one after it without removing it.

### IOChan.WriteLn

```
PROCEDURE WriteLn (cid: ChanId);
```

Writes a line mark.

### IOChan.TextRead

```
PROCEDURE TextRead (cid: ChanId; to: SYSTEM.ADDRESS; maxChars: CARDINAL; VAR charsRead: CARDINAL);
```

Reads up to `maxChars` characters of the current line to the address `to`, and returns the number read.

### IOChan.TextWrite

```
PROCEDURE TextWrite (cid: ChanId; from: SYSTEM.ADDRESS; charsToWrite: CARDINAL);
```

Writes `charsToWrite` characters from the address `from`.

### IOChan.RawRead

```
PROCEDURE RawRead (cid: ChanId; to: SYSTEM.ADDRESS; maxLocs: CARDINAL; VAR locsRead: CARDINAL);
```

Reads up to `maxLocs` bytes to the address `to`, and returns the number read.

### IOChan.RawWrite

```
PROCEDURE RawWrite (cid: ChanId; from: SYSTEM.ADDRESS; locsToWrite: CARDINAL);
```

Writes `locsToWrite` bytes from the address `from`.

### IOChan.GetName

```
PROCEDURE GetName (cid: ChanId; VAR s: ARRAY OF CHAR);
```

The name of the channel's file, up to 255 characters.

### IOChan.Reset

```
PROCEDURE Reset (cid: ChanId);
```

Returns the channel to its state after opening.

### IOChan.Flush

```
PROCEDURE Flush (cid: ChanId);
```

Writes any buffered output.

### IOChan.SetReadResult

```
PROCEDURE SetReadResult (cid: ChanId; res: IOConsts.ReadResults);
```

Sets the channel's read result.

### IOChan.ReadResult

```
PROCEDURE ReadResult (cid: ChanId): IOConsts.ReadResults;
```

The channel's read result.

### IOChan.CurrentFlags

```
PROCEDURE CurrentFlags (cid: ChanId): ChanConsts.FlagSet;
```

The flags of the channel, which show whether it reads, writes and so on.

### IOChan.ChanExceptions

```
TYPE ChanExceptions = (wrongDevice, notAvailable, skipAtEnd, softDeviceError,
                       hardDeviceError, textParseError, notAChannel);
```

The exceptions that channel operations raise, for example `notAvailable` for an operation that the channel does not support.

### IOChan.IsChanException

```
PROCEDURE IsChanException (): BOOLEAN;
```

`TRUE` in a handler for a channel exception.

### IOChan.ChanException

```
PROCEDURE ChanException (): ChanExceptions;
```

The channel exception that is being handled.

### IOChan.DeviceError

```
TYPE DeviceErrNum = INTEGER;
PROCEDURE DeviceError (cid: ChanId): DeviceErrNum;
```

The error number of the channel's device after a device error.

## IOLink

`IOLink` is for writing new kinds of channel. A device module allocates a device identifier, creates channels with it and fills each channel's device table with procedures. Most programs do not need it.

### IOLink.DeviceId

```
TYPE DeviceId;
```

An opaque identifier of a device module.

### IOLink.AllocateDeviceId

```
PROCEDURE AllocateDeviceId (VAR did: DeviceId);
```

Allocates a new device identifier.

### IOLink.MakeChan

```
PROCEDURE MakeChan (did: DeviceId; VAR cid: IOChan.ChanId);
```

Creates a channel for the device `did`, with a device table whose procedures do nothing.

### IOLink.UnMakeChan

```
PROCEDURE UnMakeChan (did: DeviceId; VAR cid: IOChan.ChanId);
```

Removes a channel created by `MakeChan`.

### IOLink.DeviceTable

```
TYPE DeviceTablePtr = POINTER TO DeviceTable;
     DeviceTable = RECORD
       cd: DeviceData; did: DeviceId; cid: IOChan.ChanId;
       result: IOConsts.ReadResults; errNum: IOChan.DeviceErrNum; flags: ChanConsts.FlagSet;
       doLook: LookProc; doSkip: SkipProc; doSkipLook: SkipLookProc; doLnWrite: WriteLnProc;
       doTextRead: TextReadProc; doTextWrite: TextWriteProc;
       doRawRead: RawReadProc; doRawWrite: RawWriteProc;
       doGetName: GetNameProc; doReset: ResetProc; doFlush: FlushProc; doFree: FreeProc
     END;
```

The table of a channel. `cd` holds the device's own data. Each `do` field is a procedure of the matching type, which `IOChan` calls for the operation of that name.

### IOLink.DeviceTablePtrValue

```
PROCEDURE DeviceTablePtrValue (cid: IOChan.ChanId; did: DeviceId; x: DevExceptionRange;
                               s: ARRAY OF CHAR): DeviceTablePtr;
```

The device table of `cid`, if the channel belongs to the device `did`. Otherwise it raises the exception `x` with the message `s`.

### IOLink.IsDevice

```
PROCEDURE IsDevice (cid: IOChan.ChanId; did: DeviceId): BOOLEAN;
```

`TRUE` if the channel belongs to the device `did`.

### IOLink.RAISEdevException

```
PROCEDURE RAISEdevException (cid: IOChan.ChanId; did: DeviceId; x: DevExceptionRange; s: ARRAY OF CHAR);
```

Raises the channel exception `x` with the message `s`.

### IOLink.IsIOException

```
PROCEDURE IsIOException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised through `IOLink`.

### IOLink.IOException

```
PROCEDURE IOException (): IOChan.ChanExceptions;
```

The exception that is being handled.

## See also

- [Text input and output](03-text-io.md)
- [Number input and output](04-number-io.md)
- [Files, names and system variables](../riscos/02-files-and-system-variables.md)

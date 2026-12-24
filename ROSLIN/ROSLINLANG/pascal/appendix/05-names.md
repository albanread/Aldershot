# Every name

These are all the names that a program can use without declaring them. The [reserved words](../language/01-lexical-structure.md#names) are not included.

## System

They need no `uses`.

| Name | Is | See |
|---|---|---|
| `Abs` | a number without its sign | [Numbers](../library/04-numbers.md) |
| `Append` | opens a text file at its end | [Files](../library/02-files.md) |
| `ArcTan` | the angle with this tangent | [Numbers](../library/04-numbers.md) |
| `Assign` | gives a file its name | [Files](../library/02-files.md) |
| `BlockRead`, `BlockWrite` | read and write bytes | [Files](../library/02-files.md#files-of-bytes) |
| `Boolean` | the type of truth values | [Simple types](../language/03-simple-types.md#boolean) |
| `Byte`, `UInt8` | numbers from 0 to 255 | [Simple types](../language/03-simple-types.md) |
| `Cardinal`, `LongWord`, `UInt32` | 32 bits without a sign | [Simple types](../language/03-simple-types.md) |
| `Char` | the type of characters | [Simple types](../language/03-simple-types.md#char) |
| `Chr` | the character with a code | [Numbers](../library/04-numbers.md#ordinal-values) |
| `Close` | closes a file | [Files](../library/02-files.md) |
| `Concat`, `Copy` | join strings, and take a part | [Strings](../library/03-strings.md) |
| `Cos` | the cosine | [Numbers](../library/04-numbers.md) |
| `Dec`, `Inc` | count a variable down and up | [Numbers](../library/04-numbers.md#ordinal-values) |
| `Delete` | removes a part from a string | [Strings](../library/03-strings.md#delete-and-insert) |
| `Dispose` | frees memory | [Memory](../library/05-memory-and-the-program.md) |
| `Double`, `Extended`, `Float64`, `Real` | real numbers of 8 bytes | [Simple types](../language/03-simple-types.md#real-numbers) |
| `Eof`, `Eoln` | whether the end of the file, or the line, is there | [Files](../library/02-files.md#text-files) |
| `Erase` | removes a file | [Files](../library/02-files.md#removing-and-renaming) |
| `ErrorAddr`, `ExitCode`, `ExitProc` | the procedure called at the end | [Memory](../library/05-memory-and-the-program.md#exit-procedures) |
| `Exit` | leaves a procedure | [Statements](../language/06-statements.md#exit) |
| `Exp` | e to a power | [Numbers](../library/04-numbers.md) |
| `False`, `True` | the truth values | [Simple types](../language/03-simple-types.md#boolean) |
| `FilePos`, `FileSize` | the position in a file, and its size | [Files](../library/02-files.md#files-of-values) |
| `FillChar` | sets bytes to a value | [Memory](../library/05-memory-and-the-program.md#fillchar-and-move) |
| `Float32`, `Single` | real numbers of 4 bytes | [Simple types](../language/03-simple-types.md#real-numbers) |
| `Flush` | writes out data held in memory | [Files](../library/02-files.md) |
| `Frac`, `Int` | the fraction and the whole part | [Numbers](../library/04-numbers.md) |
| `FreeMem`, `GetMem` | free and allocate a number of bytes | [Memory](../library/05-memory-and-the-program.md#getmem-and-freemem) |
| `Halt` | ends the program | [Memory](../library/05-memory-and-the-program.md#halt) |
| `Hi`, `Lo`, `Swap` | the bytes of a number | [Numbers](../library/04-numbers.md#parts-of-a-number) |
| `HeapOrg` | an unused variable | [Memory](../library/05-memory-and-the-program.md#names-without-use) |
| `HiWord`, `LoWord`, `SwapWord` | the halves of a `LongInt` | [Numbers](../library/04-numbers.md#parts-of-a-number) |
| `Include`, `Omit` | a string with a part inserted, or omitted | [Strings](../library/03-strings.md#omit-and-include) |
| `Input`, `Output` | the files of what is typed and of the screen | [Writing and reading](../library/01-writing-and-reading.md) |
| `Insert` | inserts a part in a string | [Strings](../library/03-strings.md#delete-and-insert) |
| `Int16`, `Integer` | numbers of 16 bits | [Simple types](../language/03-simple-types.md) |
| `Int32`, `LongInt` | numbers of 32 bits | [Simple types](../language/03-simple-types.md) |
| `Int64` | numbers of 64 bits | [Simple types](../language/03-simple-types.md) |
| `Int8`, `ShortInt` | numbers of 8 bits | [Simple types](../language/03-simple-types.md) |
| `IOResult` | the last error of a file | [Files](../library/02-files.md#when-it-goes-wrong) |
| `Length` | of a string | [Strings](../library/03-strings.md) |
| `Ln` | the natural logarithm | [Numbers](../library/04-numbers.md) |
| `Mark`, `Ptr`, `Release` | errors | [Limits](02-limits.md) |
| `MaxAvail`, `MemAvail` | how much memory is left | [Memory](../library/05-memory-and-the-program.md#how-much-there-is) |
| `MaxCardinal`, `MaxInt`, `MaxInt64`, `MaxLongInt` | the largest numbers | [Simple types](../language/03-simple-types.md) |
| `Move` | copies bytes | [Memory](../library/05-memory-and-the-program.md#fillchar-and-move) |
| `New` | creates a value | [Pointers](../language/08-pointers.md) |
| `Odd` | whether a number is odd | [Numbers](../library/04-numbers.md) |
| `Ord`, `Ord4` | the number of a value | [Numbers](../library/04-numbers.md#ordinal-values) |
| `Page` | starts a page | [Writing and reading](../library/01-writing-and-reading.md#page) |
| `ParamCount`, `ParamStr` | the arguments | [Memory](../library/05-memory-and-the-program.md#paramcount-and-paramstr) |
| `Pi` | 3.14159... | [Numbers](../library/04-numbers.md) |
| `Pointer` | a pointer to anything | [Pointers](../language/08-pointers.md) |
| `Pos` | the position of a string in another | [Strings](../library/03-strings.md) |
| `Pred`, `Succ` | the value before and after | [Numbers](../library/04-numbers.md#ordinal-values) |
| `Random`, `Randomize`, `RandSeed` | random numbers | [Numbers](../library/04-numbers.md#random-numbers) |
| `Read`, `Readln` | read | [Writing and reading](../library/01-writing-and-reading.md#read-and-readln) |
| `Rename` | gives a file another name | [Files](../library/02-files.md#removing-and-renaming) |
| `Reset`, `Rewrite` | open a file, and create one | [Files](../library/02-files.md) |
| `Round`, `Trunc` | a whole number from a real | [Numbers](../library/04-numbers.md#round-and-trunc) |
| `Seek` | moves to a position in a file | [Files](../library/02-files.md#files-of-values) |
| `SeekEof`, `SeekEoln` | as `Eof` and `Eoln`, after spaces | [Files](../library/02-files.md#text-files) |
| `Sin` | the sine | [Numbers](../library/04-numbers.md) |
| `SizeOf` | the number of bytes something occupies | [Memory](../library/05-memory-and-the-program.md#sizeof) |
| `Sqr`, `Sqrt` | the square and the square root | [Numbers](../library/04-numbers.md) |
| `Str`, `Val` | a number to a string, and back | [Strings](../library/03-strings.md#str) |
| `Text` | the type of text files | [Files](../library/02-files.md) |
| `Truncate` | truncates a file | [Files](../library/02-files.md#files-of-values) |
| `UInt16`, `Word` | numbers from 0 to 65535 | [Simple types](../language/03-simple-types.md) |
| `UpCase` | an upper case letter | [Strings](../library/03-strings.md) |
| `ValidReal` | whether a real is a number | [Numbers](../library/04-numbers.md) |
| `Write`, `Writeln` | write | [Writing and reading](../library/01-writing-and-reading.md) |

## The unit Crt

[The unit Crt](../library/06-crt.md) describes them.

| Names | Are |
|---|---|
| `Black`, `Blue`, `Green`, `Cyan`, `Red`, `Magenta`, `Brown`, `LightGray`, `DarkGray`, `LightBlue`, `LightGreen`, `LightCyan`, `LightRed`, `LightMagenta`, `Yellow`, `White`, `Blink` | colours |
| `TextColor`, `TextBackground`, `HighVideo`, `NormVideo`, `LowVideo` | set them |
| `ClrScr`, `ClrEol`, `ClrEos`, `InsLine`, `DelLine` | clear and change the screen |
| `GotoXY`, `WhereX`, `WhereY`, `WindMin`, `WindMax` | the cursor and the screen's size |
| `KeyPressed`, `ReadKey` | keys |
| `Delay`, `AssignCrt` | wait, and a file that is the screen |

## The unit Dos

[The unit Dos](../library/07-dos.md) describes them.

| Names | Are |
|---|---|
| `DosError` | the last error |
| `GetDir`, `ChDir`, `MkDir`, `RmDir`, `FExpand`, `FSplit` | directories and names |
| `FindFirst`, `FindNext`, `StopFindFirst`, `SearchRec` | look through a directory |
| `GetFAttr`, `SetFAttr`, `GetFTime`, `SetFTime` | a file's attributes and time |
| `ReadFlag`, `WriteFlag`, `ExecuteFlag`, `DeleteFlag`, `Directory`, `AnyFile` | attributes |
| `Archive`, `PureFlag`, `ScriptFlag`, `InfoFlag`, `VolumeID`, `ReadOnly`, `Hidden`, `SysFile`, `DirFlags` | attributes that mean nothing here |
| `GetDate`, `GetTime`, `PackTime`, `UnpackTime`, `DateTime`, `PackedTime` | dates and times |
| `SetDate`, `SetTime`, `SetDateTime` | do nothing, and set `DosError` |
| `GetEnv`, `EnvCount`, `EnvStr` | the environment |
| `Exec`, `DosExitCode` | other programs |
| `ComStr`, `PathStr`, `DirStr`, `NameStr`, `ExtStr` | types of strings |
| `LockAlertWindow` | does nothing |

## The unit Graph

[Graphics](../riscos/02-graphics.md) describes them.

| Names | Are |
|---|---|
| `InitGraph`, `CloseGraph`, `ClearDevice`, `GetMaxX`, `GetMaxY` | begin, end, clear, and the size |
| `GraphResult`, `GraphErrorMsg` | the last error |
| `grOk`, `grNoInitGraph`, `grNotDetected` | errors |
| `grFileNotFound`, `grInvalidDriver`, `grNoLoadMem`, `grNoScanMem`, `grNoFloodMem`, `grFontNotFound`, `grNoFontMem`, `grInvalidMode`, `grError`, `grIOError`, `grInvalidFont`, `grInvalidFontNum` | errors that do not happen here |
| `Detect`, `VGA`, `VGAHi` | the driver and the mode there is |
| `CGA`, `MCGA`, `EGA`, `EGA64`, `EGAMono`, `IBM8514`, `HercMono`, `ATT400`, `PC3270`, `VGALo`, `VGAMed` | others, which are not available |
| `Black`, `Blue`, `Green`, `Cyan`, `Red`, `Magenta`, `Brown`, `LightGray`, `DarkGray`, `LightBlue`, `LightGreen`, `LightCyan`, `LightRed`, `LightMagenta`, `Yellow`, `White`, `MaxColors` | colours |
| `SetColor`, `GetColor`, `SetBkColor`, `GetBkColor`, `GetMaxColor`, `SetRGBPalette`, `SetFillStyle` | set them |
| `MoveTo`, `MoveRel`, `GetX`, `GetY` | the current point |
| `Line`, `LineTo`, `LineRel`, `Rectangle`, `PutPixel`, `GetPixel`, `DrawPoly`, `PointType` | lines and dots. `GetPixel` is always 0 |
| `Circle`, `Arc`, `Ellipse` | round lines |
| `Bar`, `Bar3D`, `FillEllipse`, `PieSlice`, `FillPoly`, `FloodFill` | filled shapes |
| `OutText`, `OutTextXY`, `TextWidth`, `TextHeight`, `SetTextJustify` | text |
| `LeftText`, `CenterText`, `RightText`, `BottomText`, `TopText` | where text is positioned |
| `EmptyFill`, `SolidFill`, `LineFill`, `LtSlashFill`, `SlashFill`, `BkSlashFill`, `LtBkSlashFill`, `HatchFill`, `XHatchFill`, `InterleaveFill`, `WideDotFill`, `CloseDotFill`, `UserFill` | patterns. All but the first are solid |
| `SetLineStyle`, `SolidLn`, `DottedLn`, `CenterLn`, `DashedLn`, `UserBitLn`, `NormWidth`, `ThickWidth` | line styles, which do nothing |
| `SetTextStyle`, `DefaultFont`, `HorizDir`, `VertDir` | text styles, which do nothing |

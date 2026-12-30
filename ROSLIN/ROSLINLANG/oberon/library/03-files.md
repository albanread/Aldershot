# Files

A `File` is the file. A `Rider` is a position in it, at which it is read and written, and one file can have several.

| | |
|---|---|
| `Old(name)` | opens a file, or returns `NIL` |
| `New(name)` | creates a new file, which receives its name when it is registered |
| `Register(f)` | gives it its name, and writes it out |
| `Close(f)` | writes it out, and finishes with it |
| `Save(f, res)` | `Register` and `Close`, for a program that continues when the disc is full. `res` is 0, or the system's error number, in which case the old file is unchanged. The other two trap |
| `ErrorText(res, s)` | what that number means, such as `No space left on device` |
| `Length(f)` | in bytes |
| `Delete(name, res)`, `Rename(old, new, res)` | res is 0 if it succeeded |
| `Set(r, f, pos)` | places a rider in a file |
| `Pos(r)`, `Base(r)` | where it is, and in which file |
| `r.eof` | `TRUE` after a read past the end |
| `FullName(name, path)` | Linux's full name for a file |
| `ReadAll(name)` | all of a text file, as a `Strings.Text`, or `NIL` if it cannot be read |
| `WriteAll(name, text, res)` | makes a file that contains this text. An old one of that name remains until the new one is complete |
| `Names(directory)` | what is in a directory, one name to a line, with a `/` after the name of a directory. `NIL` if there is no such directory |
| `MakeDirectory(name, res)` | creates a directory |

Because a new file receives its name only when it is registered, the old file remains until then, and still remains if the program fails. If part of the new file could not be written, as on a full disc, `Register` causes a trap and the old file is unchanged.

A file returned by `Old` is changed in place. If part of the changes could not be written, `Close` causes a trap and the file has only some of the changes. Therefore write an important file afresh, with `New` and `Register`.

| Reads, and the same with `Write` | |
|---|---|
| `Read(r, b)` | a `BYTE` |
| `ReadBytes(r, a, n)` | n of them. `r.res` is the number that could not be read |
| `ReadShort`, `ReadInt32`, `ReadInt` | 2, 4 and 8 bytes, least significant first |
| `ReadShortReal`, `ReadReal`, `ReadSet`, `ReadBool` | 4, 8, 8 and 1 |
| `ReadNum` | an integer in as few bytes as it needs |
| `ReadString` | text with a `0X` after it |

Text is in UTF-8, and is read and written with `ReadChar`, `ReadLine`, `WriteChar`, `WriteText` and `WriteLn`. `ReadLine` omits what does not fit in its array, and continues with the next line. `ReadRest(r)` returns all the text from that position to the end, however long, as a `Strings.Text`.

```oberon
MODULE Notes;
  IMPORT Out, Files;
  VAR f: Files.File; r: Files.Rider; line: ARRAY 80 OF CHAR; n, res: INTEGER;
BEGIN
  f := Files.New("/tmp/OberonBook"); Files.Set(r, f, 0);
  Files.WriteText(r, "Bread"); Files.WriteLn(r);
  Files.WriteText(r, "Käse"); Files.WriteLn(r);
  Files.Register(f);
  f := Files.Old("/tmp/OberonBook"); Files.Set(r, f, 0); n := 0;
  Files.ReadLine(r, line);
  WHILE ~r.eof DO
    INC(n); Out.Int(n, 0); Out.Char(" "); Out.String(line); Out.Ln;
    Files.ReadLine(r, line)
  END;
  Files.Delete("/tmp/OberonBook", res)
END Notes.
```

```text
1 Bread
2 Käse
```

## If the disc is full

`Save(f, res)` is for a program that continues. It does the work of `Register` and `Close`, and `res` is not 0 if any of the file could not be written. `ErrorText(res, s)` returns the message. Call it once, when everything has been written.

To find out sooner, look at `r.res` after a write. It is 0, or another number if the write failed. A program that checks it can continue:

- With a new file, call `Close` without `Register`. The new file is discarded, the old one is unchanged, and there is no trap.
- With a file from `Old`, do not call `Close` or `Register`, because each would cause a trap. Release the file and its riders, for example by setting the variable to `NIL`. The file is closed for you later, and no error is reported.

Written data is first held in memory for a while. `r.res` may therefore be 0 for the last of it, although the disc has no room. Only `Save`, `Register` and `Close` detect that, and the last two cause a trap.

## Names

A name is in RISC OS form, such as `HostFS::Home.$.Notes`, or in Linux form, with or without the file's type. In a program built with `-static` it is in Linux form.

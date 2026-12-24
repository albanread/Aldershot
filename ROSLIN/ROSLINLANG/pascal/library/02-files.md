# Files

A file variable is given a name with `Assign`, then opened, then read or written, and then closed.

| Type | Is |
|---|---|
| `Text` | a file of lines |
| `file of TYPE` | a file of values of one type, stored as they are in memory |
| `file` | a file of bytes |

Names are Linux names, or full desktop names. [Files and their names](../riscos/01-files-and-names.md) describes them, and also explains how a file gets its type.

## Opening and closing

| Call | Does |
|---|---|
| `Assign(F, NAME)` | gives the variable a name |
| `Rewrite(F)` | creates the file, or empties it, and opens it |
| `Reset(F)` | opens the file at its beginning. A `Text` file can then only be read |
| `Append(F)` | opens a `Text` file to write at its end. The file must exist |
| `Close(F)` | closes it |
| `Flush(F)` | writes out any data held in memory |

`Rewrite`, `Reset` and `Append` also accept the name as a second argument, and then need no `Assign`. An empty name means what is typed, or the screen.

Close a file that has been written. All files are closed when the program ends, even after a run-time error.

## Text files

`Write`, `Writeln`, `Read` and `Readln` with the file as the first argument work [as without it](01-writing-and-reading.md).

| Function | Is true when |
|---|---|
| `Eof(F)` | nothing is left |
| `Eoln(F)` | nothing is left of the line |
| `SeekEof(F)`, `SeekEoln(F)` | the same, after spaces are skipped, and for `SeekEof` line ends too |

```pascal
program TextFile;
var
  f: Text;
  line: string;
  n: Integer;
begin
  Assign(f, 'notes,fff');
  Rewrite(f);
  Writeln(f, 'milk');
  Writeln(f, 'bread');
  Close(f);

  Append(f);
  Writeln(f, 'tea');
  Close(f);

  Reset(f);
  n := 0;
  while not Eof(f) do begin
    Readln(f, line);
    n := n + 1;
    Writeln(n, ' ', line)
  end;
  Close(f)
end.
```

```text
1 milk
2 bread
3 tea
```

Lines end with the character 10. Files whose lines end with 13, or with both, can also be read.

A line longer than 255 characters does not fit a string. `Readln` returns the first 255 and skips the rest.

## Files of values

`Read(F, V)` and `Write(F, V)` read and write one value. The file can be read and written at any position. The first value has the number 0.

| Call | Does |
|---|---|
| `Seek(F, N)` | moves to the value with the number N |
| `FilePos(F)` | is the number of the next one |
| `FileSize(F)` | is how many there are |
| `Truncate(F)` | truncates the file at this position |

```pascal
program Records;
type
  Entry = record
    Name: string[10];
    Score: LongInt
  end;
var
  f: file of Entry;
  e: Entry;
  i: Integer;
begin
  Assign(f, 'scores');
  Rewrite(f);
  for i := 1 to 3 do begin
    e.Name := Chr(64 + i);
    e.Score := i * 100;
    Write(f, e)
  end;

  Seek(f, 1);
  Read(f, e);
  e.Score := 999;
  Seek(f, FilePos(f) - 1);
  Write(f, e);

  Seek(f, 0);
  while not Eof(f) do begin
    Read(f, e);
    Write(e.Name, '=', e.Score, ' ')
  end;
  Writeln('(', FileSize(f), ' entries)');
  Close(f)
end.
```

```text
A=100 B=999 C=300 (3 entries)
```

To add at the end, use `Seek(F, FileSize(F))`.

Such a file uses the program's own layout of the record, so only a program with the same type can read it.

## Files of bytes

```
BlockRead(F, V, COUNT)
BlockRead(F, V, COUNT, DONE)
BlockWrite(F, V, COUNT)
```

They read the given number of **bytes** into V, or write them from it. `DONE` is an integer variable that receives how many there were. Without it, too few is an error. V can be any variable, and it is not checked that V is large enough.

```pascal
program Copy2;
var
  f, g: file;
  buffer: array[1..4096] of Byte;
  n: Integer;
  t: Text;
  s: string;
begin
  Assign(t, 'from');
  Rewrite(t);
  Writeln(t, 'the text');
  Close(t);

  Assign(f, 'from');
  Reset(f, 1);
  Assign(g, 'to');
  Rewrite(g, 1);
  repeat
    BlockRead(f, buffer, SizeOf(buffer), n);
    BlockWrite(g, buffer, n)
  until n = 0;
  Close(f);
  Close(g);

  Reset(t, 'to');
  Readln(t, s);
  Writeln(s);
  Close(t)
end.
```

```text
the text
```

The second argument of `Reset` and `Rewrite` is the size in which `Seek`, `FilePos` and `FileSize` count. It is 1 if it is omitted. `BlockRead` and `BlockWrite` always count bytes.

## Removing and renaming

`Erase(F)` removes the file that F was assigned to, which must be closed. `Rename(F, NAME)` gives it another name. Both also accept a string in place of F.

## When it goes wrong

If a file does not exist, or cannot be written, the program ends with a run-time error.

```pascal
program NotThere;
var f: Text;
begin
  Assign(f, 'nothing');
  Reset(f)
end.
```

```text
Runtime error 205 (object not found) at NotThere:5
```

With `{$I-}` the program continues, and `IOResult` returns the error's number, or 0. Calling it resets it to 0.

```pascal
program Exists;
var f: Text;

function FileExists(name: string): Boolean;
var f: Text;
begin
  {$I-}
  Assign(f, name);
  Reset(f);
  {$I+}
  if IOResult = 0 then begin
    Close(f);
    FileExists := True
  end else
    FileExists := False
end;

begin
  Writeln(FileExists('nothing'));
  Assign(f, 'something');
  Rewrite(f);
  Close(f);
  Writeln(FileExists('something'))
end.
```

```text
FALSE
TRUE
```

**Ask for `IOResult` after each call that may fail.** Until then, all reading and writing does nothing, even on the screen:

```pascal
program Silent;
var
  f: Text;
  e: Integer;
begin
  {$I-}
  Reset(f, 'nothing');
  Writeln('this is not written');
  e := IOResult;
  Writeln('the error was ', e)
end.
```

```text
the error was 205
```

Therefore do not write `Writeln(IOResult)` when there may be an error. Store it in a variable first.

| Number | Is |
|---|---|
| 60 | the file is not open |
| 61, 62 | it is not open for reading, for writing |
| 64 | less was read than requested, or another error |
| 65 | there is no number there |
| 202 | it is in use. `Erase` returns it for an open file |
| 203 | something with that name already exists |
| 204 | a part of the name is not a directory |
| 205 | it does not exist |
| 210 | the name is too long |
| 212 | it is a directory |
| 214 | the disc cannot be written |
| 215 | it would go to another disc. `Rename` does not move a file there |
| 216 | the directory is not empty |
| 219 | there is no such position in the file |
| 221 | the disc is full |
| 223 | you are not permitted to read or write it |

These are the numbers that the Amiga used, so programs that test for them still work.

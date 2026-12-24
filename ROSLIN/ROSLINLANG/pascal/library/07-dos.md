# The unit Dos

`Dos` gives access to the program's surroundings: directories, dates, the environment and other programs. Write `uses Dos;` to use it. It keeps the name it had on the PC, and its constants are those of the Amiga.

Names are [as elsewhere](../riscos/01-files-and-names.md), either Linux names or full desktop names. Names that the unit returns are Linux names.

## DosError

Each of these calls sets the variable `DosError` to 0 if it succeeded, or otherwise to [a number](02-files.md#when-it-goes-wrong). None of them ends the program, so check it.

## Directories

| Call | Does |
|---|---|
| `GetDir(0, S)` | stores the current directory in S |
| `ChDir(NAME)` | changes to another |
| `MkDir(NAME)`, `RmDir(NAME)` | create one, and remove an empty one |
| `FExpand(NAME)` | is the full name of a file, from the root |
| `FSplit(NAME, DIR, LEAF, EXT)` | splits a name into its parts |

```pascal
program Split;
uses Dos;
var
  d: DirStr;
  n: NameStr;
  e: ExtStr;
begin
  FSplit('/home/user/Notes.txt', d, n, e);
  Writeln(d, ' ', n, ' ', e);
  Writeln(FExpand('/home/user/../Shared/a'));
  ChDir('/no/such/place');
  Writeln(DosError)
end.
```

```text
/home/user/ Notes .txt
/home/Shared/a
205
```

The types `PathStr`, `DirStr` and `ComStr` are strings of 127 characters, `NameStr` has 31 and `ExtStr` has 15. Anything longer is truncated.

## Looking through a directory

`FindFirst(PATTERN, ATTR, S)` finds the first file whose name matches, and `FindNext(S)` finds the next. `DosError` is not 0 when there are no more. `StopFindFirst(S)` abandons the rest.

In the pattern, `*` matches any characters and `?` matches any one. Upper and lower case letters are distinct there. The files are returned in name order.

```pascal
program List;
uses Dos;
var
  s: SearchRec;
  f: Text;
begin
  MkDir('listed');
  Rewrite(f, 'listed/one.txt');
  Writeln(f, 'twelve bytes');
  Close(f);
  Rewrite(f, 'listed/two.txt');
  Close(f);
  Rewrite(f, 'listed/three');
  Close(f);

  FindFirst('listed/*.txt', 0, s);
  while DosError = 0 do begin
    Writeln(s.Name, ' ', s.Size);
    FindNext(s)
  end
end.
```

```text
one.txt 13
two.txt 0
```

The fields of a `SearchRec` are `Name`, `Size`, `Time` and `Attr`. A name of more than 31 characters is truncated. Directories are found only if `Directory` is included in `ATTR`, as it is in `AnyFile`.

Names have [their type](../riscos/01-files-and-names.md#types) at the end, as in `Notes,fff`.

## Attributes

`GetFAttr(F, A)` and `SetFAttr(F, A)` read and set what may be done with the file that F is assigned to. A is a `Word` that is the sum of these flags: `ReadFlag`, `WriteFlag`, `ExecuteFlag`, `DeleteFlag` and `Directory`. The unit's other flags are names only.

## Dates and times

| Call | Does |
|---|---|
| `GetDate(YEAR, MONTH, DAY, WEEKDAY)` | the date. Sunday is 0 |
| `GetTime(HOUR, MINUTE, SECOND, HUNDREDTH)` | the time |
| `GetFTime(F, T)`, `SetFTime(F, T)` | when a file was changed, packed in a `LongInt` |
| `PackTime(DT, T)`, `UnpackTime(T, DT)` | convert between that and a `DateTime` |

The variables of `GetDate` and `GetTime` are `Word`s. A `DateTime` is a record with `Year`, `Month`, `Day`, `Hour`, `Min`, `Sec`, `Sec100` and `DayOfWeek`. A packed time covers the years from 1980 to 2107, and every second second.

```pascal
program Packed2;
uses Dos;
var
  dt: DateTime;
  a, b: LongInt;
begin
  dt.Year := 2026; dt.Month := 12; dt.Day := 8;
  dt.Hour := 9; dt.Min := 30; dt.Sec := 0;
  PackTime(dt, a);
  dt.Day := 9;
  PackTime(dt, b);
  Writeln(b > a);
  UnpackTime(a, dt);
  Writeln(dt.Day, '.', dt.Month, '.', dt.Year)
end.
```

```text
TRUE
8.12.2026
```

A later time is a larger number, until 2043.

`SetDate`, `SetTime` and `SetDateTime` do not set the clock. `DosError` is then 223.

## The environment

`GetEnv(NAME)` is the value of a Linux environment variable, such as `HOME`, or an empty string. `EnvCount` is the number of variables, and `EnvStr(N)` is one of them, in the form `NAME=VALUE`. RISC OS's system variables are not included.

## Other programs

`Exec(PATH, ARGUMENTS)` runs another program and waits for it to finish. `DosExitCode` is then its status. Its output goes to the same place as your program's.

```pascal
program Other;
uses Dos;
begin
  Exec('no-such-program', 'a "b c"');
  Writeln(DosError)
end.
```

```text
205
```

The path is the name of a Linux program, such as one [you have built](../guide/02-the-pascal-command.md#building). Without a directory, it is looked for in the current one, and then among Linux's programs. The arguments are separated by spaces, and an argument that contains spaces is enclosed in double quotes. The path is not a `*` command, and there is no shell, so `>` and `*` have no special meaning.

`LockAlertWindow` does nothing.

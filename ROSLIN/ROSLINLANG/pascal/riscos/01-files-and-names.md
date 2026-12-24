# Files and their names

## Two kinds of name

`Assign`, `Reset`, the unit `Dos` and the others accept Linux names and full desktop names.

| | On the desktop | In Linux |
|---|---|---|
| a file | `HostFS::Home.$.Documents.Notes` | `/home/user/Documents/Notes,fff` |
| between the parts | `.` | `/` |
| a dot in a name | `notes/txt` | `notes.txt` |
| the type | is stored separately | is at the end, after a comma |
| capitals | do not matter | matter |

A name is treated as a desktop name only if it begins with `HostFS::Home.$`, `HostFS::Host.$` or `$.`. The last two are the root of Linux's files. Any other name is a Linux name, so `Documents.Notes` is **a file with a dot in its name**, as `notes.txt` is.

Names with variables, such as `<Wimp$ScrapDir>.Notes` and `Choices:Notes`, are not understood, and neither are names on discs other than Home.

## Where files go

A name that does not begin with `/` is relative to the current directory. That depends on how the program was started, so use full names for files you want to find again. Your Home is `HostFS::Home.$`, and in Linux it is the value of `GetEnv('HOME')`.

```pascal
program Home;
uses Dos;
var
  f: Text;
  name: string;
begin
  name := GetEnv('HOME') + '/scores,fff';
  Assign(f, name);
  Writeln(Copy(name, Pos('scores', name), 10))
end.
```

```text
scores,fff
```

## Types

A file's desktop type is part of its Linux name, as a comma and three hexadecimal digits. Include it when you create a file.

| Write | For |
|---|---|
| `notes,fff` | a Text file, which a double-click opens in `!Edit` |
| `table,dfe` | a file of comma-separated values, for a spreadsheet |
| `notes.txt` | also a Text file, because of its ending |
| `notes` | Data, which has no application |

A `Text` file that is created with a desktop name is given the type Text.

If no file has the name given, one with that name and a type is used. `notes` therefore finds `notes,fff`, for `Reset`, `Rewrite`, `Erase` and all the others, and `Rename` keeps the type if the new name has none.

```pascal
program Typed;
var
  f: Text;
  s: string;
begin
  Rewrite(f, 'message,fff');
  Writeln(f, 'found');
  Close(f);
  Reset(f, 'message');
  Readln(f, s);
  Close(f);
  Writeln(s);
  Erase('message')
end.
```

```text
found
```

## Letters

Pascal's characters occupy one byte each. `!Pascal`'s editor and most of RISC OS use the Latin 1 alphabet, in which an accented letter is one byte. In a file from another system it may be two, and `Length` then counts both.

# Windows and system calls

A Pascal program on ROSLIN has a text screen, or the screen that [Graph](02-graphics.md) provides. It is a Linux program, and these parts of ROSLIN are not yet available to it:

| What | In Pascal |
|---|---|
| desktop windows, icons and menus, through the Wimp or Declaritive | no |
| SWIs, the calls of RISC OS | no |
| `*` commands, and system variables | no |
| the game pane, sprites and the mouse | no |
| sound, except for the beep of `Write(#7)` in `!GraphTask` | no |
| C's functions and other libraries | no |
| an application, with an icon and a `!Run` | no. [A program](../guide/02-the-pascal-command.md#building) can be built |

Units are planned for some of these. Until then, use another language for a desktop program. [Programming for ROSLIN](../../programming/README.md) describes what each can do. Modula-2 is the closest to Pascal, and it has windows, SWIs and the game pane.

## What works

| You want | Do |
|---|---|
| to use what is typed | [`Readln`](../library/01-writing-and-reading.md#read-and-readln), or `Crt`'s [`ReadKey`](../library/06-crt.md#keys) |
| text with colours and positioning | [Crt](../library/06-crt.md), in a task window |
| a picture | [Graph](02-graphics.md), in `!GraphTask` |
| to pass data to an application | write a file with the right [type](01-files-and-names.md#types), and double-click it |
| to be controlled by another program | accept [arguments](../guide/02-the-pascal-command.md#arguments), and return a status with `Halt` |

A spreadsheet opens a file like this one:

```pascal
program Table;
var
  f: Text;
  i: Integer;
begin
  Rewrite(f, 'squares,dfe');
  Writeln(f, 'number,square');
  for i := 1 to 5 do Writeln(f, i, ',', i * i);
  Close(f);
  Writeln('squares is written')
end.
```

```text
squares is written
```

## Drawing with VDU codes

A program in `!GraphTask` can also write RISC OS's screen codes itself, with `Write` and `Chr`. They are described in [Programming for ROSLIN](../../programming/graphtask/02-drawing-with-vdu-codes.md). Do not mix them with `Graph`.

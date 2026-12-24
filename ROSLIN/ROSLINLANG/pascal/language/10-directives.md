# Directives

A directive is a comment that begins with `$`, and gives the compiler an instruction. There is no space between the `{` and the `$`.

## Switches

A switch is a letter with `+` for on or `-` for off. It applies from its position to the end of the file, or until it is changed. Several may appear in one directive, as in `{$R+,I-}`.

| Switch | Default | Does |
|---|---|---|
| `{$R+}` | off | checks ranges |
| `{$I+}` | on | ends the program when reading or writing fails |
| `{$S+}` | on | checks that there is room for a procedure's variables |

`B`, `D`, `E`, `F`, `L`, `N` and `V` are accepted and ignored, because old programs contain them. Any other letter is an error.

### Range checks

With `{$R+}`, an index outside its array or string, or a value outside the type it is assigned to, ends the program with run-time error 51. This applies to assignments, to the values passed to a procedure, and to the bounds of a `for`. Put it at the top of a program while you write it.

```pascal
{$R+}
program Ranges;
var
  a: array[1..3] of Integer;
  i: Integer;
begin
  for i := 1 to 4 do
    a[i] := i
end.
```

```text
Runtime error 51 (range check) at Ranges:8
```

It does not detect a sum that is too large for its size, so `i := i + 1` still goes from 32767 to -32768. However, `Inc(i)` is checked.

### Input and output checks

With `{$I-}`, a program continues when a file is missing or a number is wrong, and calls `IOResult` to find out what happened, as [Files](../library/02-files.md#when-it-goes-wrong) explains.

## Including a file

`{$I NAME}`, with a space, includes another file at this point. The name is a Linux name, and the file is looked for beside the file that contains the directive. If the name has no ending, `.pas` is also tried, and so is the name with the type of a Pascal or a Text file.

```pascal file colours.inc
const
  Background = 'blue';
```

```pascal
program Include2;
{$I colours.inc}
begin
  Writeln('The background is ', Background)
end.
```

```text
The background is blue
```

## Leaving parts out

```
{$IFDEF NAME} ... {$ENDIF}
{$IFNDEF NAME} ... {$ELSE} ... {$ENDIF}
```

The text between them is compiled only if the name is defined, or, with `IFNDEF`, if it is not. They may be nested. `{$DEFINE NAME}` defines a name, and `{$UNDEF NAME}` removes it. These names are separate from the program's own.

| Name | Is defined |
|---|---|
| `ROSLIN`, `HSPASCAL` | always |
| `CPUARM64`, `CPUAARCH64` | on a machine with an Arm processor |
| `CPUX64`, `CPUX86_64` | on one with an Intel or AMD processor |

```pascal
program Parts;
{$DEFINE TESTING}
begin
  {$IFDEF TESTING}
  Writeln('This is a test');
  {$ENDIF}
  {$IFNDEF ROSLIN}
  Writeln('This is not ROSLIN');
  {$ELSE}
  Writeln('This is ROSLIN')
  {$ENDIF}
end.
```

```text
This is a test
This is ROSLIN
```

A name that the program defines is not defined in the units it uses.

`{$L NAME}`, which linked an object file, is accepted and ignored.

# Memory and the program

## New and Dispose

`New(P)` creates a value of the type that P points to, and makes P point to it. The value is all zeros. `Dispose(P)` frees its memory but leaves P unchanged, so do not use P after that. [Pointers](../language/08-pointers.md) describes both.

## GetMem and FreeMem

`GetMem(P, SIZE)` allocates that many bytes, and makes P point to them. `FreeMem(P, SIZE)` frees them, and needs the same size.

They are for an array whose length is known only when the program runs. Its type is declared with the greatest length it could ever have.

```pascal
program Length2;
type
  Numbers = array[1..1000000] of LongInt;
var
  a: ^Numbers;
  n, i: LongInt;
  sum: Int64;
begin
  n := 1000;
  GetMem(a, n * SizeOf(LongInt));
  for i := 1 to n do a^[i] := i;
  sum := 0;
  for i := 1 to n do sum := sum + a^[i];
  FreeMem(a, n * SizeOf(LongInt));
  Writeln(sum)
end.
```

```text
500500
```

An index beyond what was allocated is not detected, even with `{$R+}`.

## How much there is

`MemAvail` is the number of bytes left, and so is `MaxAvail`. A program has 16 MB, unless [`PASCAL_HEAP`](../guide/02-the-pascal-command.md#options-for-testing) sets another amount. When the memory is used up, the program ends with run-time error 56.

```pascal
program Left;
var p: Pointer;
begin
  Writeln(MemAvail);
  GetMem(p, 1000);
  Writeln(MemAvail);
  FreeMem(p, 1000);
  Writeln(MemAvail)
end.
```

```text
16777216
16776216
16777216
```

The program's own variables and those of its procedures are not included.

## SizeOf

`SizeOf(X)` is the number of bytes a type or a variable occupies.

```pascal
SizeOf(Integer)             { => 2 }
SizeOf(Real)                { => 8 }
SizeOf(Pointer)             { => 8 }
```

In a record, each field begins at a place that suits its size, so there may be gaps.

## FillChar and Move

`FillChar(V, COUNT, X)` sets that many bytes to X, which is a number or a character. `Move(FROM, TO, COUNT)` copies bytes from one variable to another, and works correctly even when the two overlap. It is not checked that the variables are large enough.

```pascal
program Fill;
var
  a, b: array[1..5] of Char;
begin
  FillChar(a, SizeOf(a), '*');
  a[1] := '(';
  Move(a, b, SizeOf(a));
  Writeln(b);
  b := 'abcde';
  Move(b[1], b[2], 4);
  Writeln(b)
end.
```

```text
(****
aabcd
```

## Halt

`Halt` ends the program, and `Halt(N)` ends it with the status N, from 0 to 255. Files are closed.

```pascal exit 3
program Stops;
begin
  Writeln('stopping');
  Halt(3);
  Writeln('never')
end.
```

```text
stopping
```

## ParamCount and ParamStr

`ParamCount` is the number of arguments the program was given, and `ParamStr(N)` is one of them. `ParamStr(0)` is the name of the program's file. An argument that does not exist is an empty string. [The *Pascal command](../guide/02-the-pascal-command.md#arguments) has an example.

## Exit procedures

A program can have a procedure called when it ends, however it ends: at the last `end.`, by `Halt` or by a run-time error. Store the address of a procedure without parameters in the variable `ExitProc`.

```pascal exit 3
program Tidy;

procedure Done;
begin
  Writeln('tidied up, with ', ExitCode)
end;

begin
  ExitProc := @Done;
  Writeln('working');
  Halt(3)
end.
```

```text
working
tidied up, with 3
```

The procedure must belong to the program or a unit, and must not be declared inside another.

| Variable | Is, when it is called |
|---|---|
| `ExitCode` | the number the program ends with: that of `Halt`, or of the error, or 0. It may be changed |
| `ErrorAddr` | `nil` if there was no error. Otherwise its value has no meaning |
| `ExitProc` | `nil` |

An error's message is written after the procedure returns. If the procedure sets `ErrorAddr` to `nil`, no message is written.

```pascal
program Deal;
var
  zero: Integer;

procedure Sorry;
begin
  if ErrorAddr <> nil then begin
    Writeln('Sorry, that was error ', ExitCode);
    ErrorAddr := nil;
    ExitCode := 0
  end
end;

begin
  ExitProc := @Sorry;
  zero := 0;
  Writeln(1 div zero)
end.
```

```text
Sorry, that was error 55
```

To have several exit procedures, save the old value and restore it in the procedure. A unit does this, so that each unit's procedure is called, the last one's first.

```pascal
unit Bell;
interface

implementation
var
  before: Pointer;

procedure Ring;
begin
  ExitProc := before;
  Writeln('the unit''s')
end;

begin
  before := ExitProc;
  ExitProc := @Ring
end.
```

```pascal
program Two;
uses Bell;
var
  before: Pointer;

procedure Mine;
begin
  ExitProc := before;
  Writeln('the program''s')
end;

begin
  before := ExitProc;
  ExitProc := @Mine
end.
```

```text
the program's
the unit's
```

They are not called when the program is stopped from outside, for example by Escape in the editor. They are also not called after an error 52 without a line, if the memory was corrupted so that nothing can be trusted.

## Names without use

`HeapOrg` is a variable that old programs use. It can be assigned a value, but the value is ignored. `Mark`, `Release` and `Ptr` are recognised, and using them is an error.

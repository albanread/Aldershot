# Procedures and functions

A procedure performs an action. A function calculates a value.

```
procedure NAME(PARAMETERS);
DECLARATIONS
begin
  STATEMENTS
end;

function NAME(PARAMETERS): TYPE;
DECLARATIONS
begin
  STATEMENTS
end;
```

They are declared before the statements of the program. Without parameters there are no brackets, either here or in a call.

```pascal
program Calls;

procedure Line(n: Integer);
var i: Integer;
begin
  for i := 1 to n do Write('-');
  Writeln
end;

function Twice(x: Integer): Integer;
begin
  Twice := 2 * x
end;

begin
  Line(10);
  Writeln(Twice(21))
end.
```

```text
----------
42
```

## The result of a function

The result is the value assigned to the function's name. The assignment does not end the function, and may be made more than once, in which case the last one is used. On the right of `:=` the name is a call of the function, so keep a sum in a separate variable.

The result is an ordinal value, a number, a string or a pointer. For an array or a record, use a `var` parameter.

```pascal wrong
program Result;
type Point = record X, Y: Integer end;
function Origin: Point;
begin end;
begin end.
```

```text
3:23: error: Invalid result type
```

A function may be called as a statement, and its value is then discarded. This is not allowed for the library's own functions.

## Parameters

A parameter is the procedure's own copy of the value passed to it. With `var`, it is the variable itself, and the procedure can change it.

```pascal
program Parameters;
var a, b: Integer;

procedure Try2(x: Integer; var y: Integer);
begin
  x := x + 1;
  y := y + 1
end;

begin
  a := 10;
  b := 10;
  Try2(a, b);
  Writeln(a, ' ', b)
end.
```

```text
10 11
```

Parameters of one type are written together, as in `(a, b: Integer)`, and the groups are separated by semicolons. The type must be a name, so declare a name for an array or record type first.

A `var` parameter accepts a variable of exactly its type. For strings the length also matters, so a `var s: string` does not accept a `string[20]`.

```pascal wrong
program Lengths;
var name: string[20];
procedure Fill(var s: string);
begin s := 'filled' end;
begin
  Fill(name)
end.
```

```text
6:12: error: Type mismatch: a var parameter needs a variable of the same type
```

A large array or record is copied each time it is passed by value. Use `var` where that takes too long. A file is always a `var` parameter.

### Parameters of any type

A `var` parameter without a type accepts any variable. The procedure states how to treat it with a type's name, or with `absolute`.

```pascal
program AnyType;
type
  Bytes = array[0..1000] of Byte;
var
  n: LongInt;
  s: string[3];

function Sum(var x; size: Integer): Integer;
var i, total: Integer;
begin
  total := 0;
  for i := 0 to size - 1 do total := total + Bytes(x)[i];
  Sum := total
end;

begin
  n := $010203;
  s := 'AB';
  Writeln(Sum(n, SizeOf(n)), ' ', Sum(s, 3))
end.
```

```text
6 133
```

## Procedures that call themselves

```pascal
program Hanoi;
var moves: Integer;

procedure Move2(n: Integer; a, b, c: Char);
begin
  if n > 0 then begin
    Move2(n - 1, a, c, b);
    if n = 3 then Writeln('the largest goes from ', a, ' to ', b);
    moves := moves + 1;
    Move2(n - 1, c, b, a)
  end
end;

begin
  moves := 0;
  Move2(3, 'A', 'B', 'C');
  Writeln(moves, ' moves')
end.
```

```text
the largest goes from A to B
7 moves
```

There are 64 MB for the variables of procedures that have not ended. A procedure that never stops calling itself ends the program with run-time error 50. The message gives the line on which the procedure begins.

```pascal
program Endless;

procedure Down(n: LongInt);
begin
  Down(n + 1)
end;

begin
  Down(1)
end.
```

```text
Runtime error 50 (stack overflow) at Endless:3
```

## Procedures in procedures

A procedure may declare others, which only it can call. They can use its variables.

```pascal
program Inside;

procedure Report(total: Integer);

  procedure Part(name: string; percent: Integer);
  begin
    Writeln(name:6, total div 100 * percent:6)
  end;

begin
  Part('rent', 60);
  Part('food', 40)
end;

begin
  Report(2000)
end.
```

```text
  rent  1200
  food   800
```

## forward

Two procedures that call each other cannot both come first. `forward` declares one before its body.

```pascal
program Turns;

function Odd2(n: Integer): Boolean; forward;

function Even(n: Integer): Boolean;
begin
  if n = 0 then Even := True else Even := Odd2(n - 1)
end;

function Odd2;
begin
  if n = 0 then Odd2 := False else Odd2 := Even(n - 1)
end;

begin
  Writeln(Even(10), ' ', Even(7))
end.
```

```text
TRUE FALSE
```

The parameters may be repeated at the body, but they are not checked there.

## What there is not

A procedure cannot be passed to another as a parameter, or stored in a variable, and there are no `const` parameters or arrays of any length. [Limits](../appendix/02-limits.md) has the list.

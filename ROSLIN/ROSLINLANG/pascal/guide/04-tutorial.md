# A tutorial

This chapter develops a program that stores marks and reports on them. Each step is a complete program. Type it in `!Pascal`'s window and press F5, or edit the previous one.

## A loop that adds

```pascal
program Marks;
const
  Count = 5;
var
  i, sum: Integer;
begin
  sum := 0;
  for i := 1 to Count do
    sum := sum + i * 10;
  Writeln('The sum is ', sum);
  Writeln('The mean is ', sum / Count:0:1)
end.
```

```text
The sum is 150
The mean is 30.0
```

A program begins with its name. Its constants and variables follow, and then its statements, between `begin` and `end.` with a full stop.

`:=` assigns a value to a variable, and `=` tests whether two values are equal. The semicolon separates statements, so the last one before an `end` does not need one. `/` always gives a number with a fraction, and `:0:1` after it asks for one digit after the point.

## An array

The marks should be real ones. An array holds several values of one type, and a typed constant supplies them.

```pascal
program Marks;
const
  Count = 5;
  Marks: array[1..Count] of Integer = (61, 48, 75, 90, 33);
var
  i, sum, best: Integer;
begin
  sum := 0;
  best := 1;
  for i := 1 to Count do begin
    sum := sum + Marks[i];
    if Marks[i] > Marks[best] then best := i
  end;
  Writeln('Mean ', sum / Count:0:1, ', best ', Marks[best], ' (number ', best, ')')
end.
```

Pascal ignores the case of letters, so `Marks` the program and `Marks` the array are the same name. The program's own name is not used for anything, and may be declared again.

```text
Mean 61.4, best 90 (number 4)
```

`begin` and `end` combine several statements into one, which the `for` then repeats.

## Records and a function

Marks belong to people. A record keeps values of different types together, and a function calculates a value from others.

```pascal
program Marks;
type
  Person = record
    Name: string[20];
    Mark: Integer
  end;
const
  Count = 3;
  Class: array[1..Count] of Person = (
    (Name: 'Ada'; Mark: 90),
    (Name: 'Niklaus'; Mark: 75),
    (Name: 'Grace'; Mark: 48));
var
  i: Integer;

function Grade(mark: Integer): Char;
begin
  case mark of
    70..100: Grade := 'A';
    50..69: Grade := 'B'
  else
    Grade := 'C'
  end
end;

begin
  for i := 1 to Count do
    with Class[i] do
      Writeln(Name:10, Mark:5, '  ', Grade(Mark))
end.
```

```text
       Ada   90  A
   Niklaus   75  A
     Grace   48  C
```

A function's result is the value assigned to its name. `with` saves writing `Class[i].` before each field. A number after a colon is a width, and the value is right-aligned in it.

## Putting them in order

A procedure performs an action and has no value. `var` before a parameter lets the procedure change the variable passed to it.

```pascal
program Marks;
const
  Count = 5;
type
  List = array[1..Count] of Integer;
const
  Start: List = (61, 48, 75, 90, 33);
var
  marks: List;
  i: Integer;

procedure Swap2(var a, b: Integer);
var t: Integer;
begin
  t := a; a := b; b := t
end;

procedure Sort(var l: List);
var i, j: Integer;
begin
  for i := 1 to Count - 1 do
    for j := i + 1 to Count do
      if l[j] < l[i] then Swap2(l[i], l[j])
end;

begin
  marks := Start;
  Sort(marks);
  for i := 1 to Count do Write(marks[i], ' ');
  Writeln
end.
```

```text
33 48 61 75 90 
```

`marks := Start` copies the whole array.

## Asking for the marks

`Readln` reads what is typed. This program accepts marks until an empty line is entered, and rejects anything that is not a number.

```pascal reads
program Ask;
var
  line: string;
  mark, code, sum, n: Integer;
begin
  sum := 0;
  n := 0;
  repeat
    Write('Mark? ');
    Readln(line);
    if line <> '' then begin
      Val(line, mark, code);
      if code <> 0 then
        Writeln('That is not a number')
      else begin
        sum := sum + mark;
        n := n + 1
      end
    end
  until line = '';
  if n > 0 then Writeln('Mean of ', n, ': ', sum / n:0:1)
end.
```

If you type `60`, `sixty`, `71` and an empty line:

```text
60
sixty
71

```

it writes this, with what you type between:

```text
Mark? Mark? That is not a number
Mark? Mark? Mean of 2: 65.5
```

`Val` converts a string to a number, and returns in its last argument the position where it failed, or 0.

## Keeping them in a file

```pascal
program Keep;
var
  f: Text;
  mark, sum, n: Integer;
begin
  Assign(f, 'marks,fff');
  Rewrite(f);
  Writeln(f, 61);
  Writeln(f, 48);
  Writeln(f, 75);
  Close(f);

  Reset(f);
  sum := 0;
  n := 0;
  while not Eof(f) do begin
    Readln(f, mark);
    sum := sum + mark;
    n := n + 1
  end;
  Close(f);
  Writeln(n, ' marks, sum ', sum)
end.
```

```text
3 marks, sum 184
```

`Assign` gives a file variable its name, `Rewrite` creates the file and `Reset` opens it for reading. The `,fff` makes it a Text file on the desktop, as [Files and their names](../riscos/01-files-and-names.md) explains.

## Where to go from here

- [Statements](../language/06-statements.md) describes all the loops, and [Simple types](../language/03-simple-types.md) gives the sizes of numbers. Read about `Integer` there before you add up anything large, because its largest value is 32767.
- [Graphics](../riscos/02-graphics.md) describes drawing.
- [Units](../language/09-units.md) are for programs that grow.

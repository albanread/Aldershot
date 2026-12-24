# Programs and declarations

## The parts of a program

```
program NAME;
uses UNITS;
DECLARATIONS
begin
  STATEMENTS
end.
```

The first line may be omitted. It may have a list of files after the name, as in `program Copy(Input, Output);`, which is ignored here. `uses` names the [units](09-units.md) the program needs, if any.

The smallest program is `begin end.`, and it does nothing.

Anything after the last full stop is ignored.

## Declarations

A name must be declared before it is used. There are these kinds of declaration, which may appear in any order and more than once:

| Word | Declares |
|---|---|
| `label` | places to [`goto`](06-statements.md#goto) |
| `const` | constants, and variables with an initial value |
| `type` | [types](03-simple-types.md#types-of-your-own) |
| `var` | variables |
| `procedure`, `function` | [procedures and functions](07-procedures-and-functions.md) |

A name cannot be declared twice in the same place, but a procedure may declare a name from outside again, and then uses its own.

## Constants

```
const
  NAME = VALUE;
```

The value can be calculated from other constants, with operators and with functions such as `Chr`, `Ord`, `Length` and `Sqrt`.

```pascal
const
  Width = 8;
  Cells = Width * Width;
  Title = 'Board ' + 'of ' + 'squares';
  Letter = Chr(Ord('A') + 2);

Cells           { => 64 }
Title           { => Board of squares }
Letter          { => C }
```

## Variables

```
var
  NAME, NAME: TYPE;
```

The program's variables start as 0, `False` or an empty string. A procedure's variables start with whatever the memory contains, so give them a value before you use them.

```pascal
var
  i, j: Integer;
  name: string[20];
  done: Boolean;

i                   { => 0 }
done                { => FALSE }
Length(name)        { => 0 }
```

## Typed constants

A constant with a type is a variable with an initial value. It can be changed.

```
const
  NAME: TYPE = VALUE;
```

An array's values are written in round brackets. There may be fewer values than elements, and the remaining elements are 0. A record's values are written as the fields' names, each with a colon, and semicolons between them.

```pascal
type
  Point = record X, Y: Integer end;

const
  Primes: array[1..5] of Integer = (2, 3, 5, 7);
  Origin: Point = (X: 10; Y: 20);
  Vowels: set of Char = ['a', 'e', 'i', 'o', 'u'];
  Days: array[1..3] of string[3] = ('Mon', 'Tue', 'Wed');
  Grid: array[1..2, 1..3] of Byte = ((1, 2, 3), (4, 5, 6));

Primes[4]               { => 7 }
Primes[5]               { => 0 }
Origin.Y                { => 20 }
'e' in Vowels           { => TRUE }
Days[2]                 { => Tue }
Grid[2, 1]              { => 4 }
```

In a procedure, a typed constant is given its value once, when the program starts, and keeps any value assigned to it from one call to the next.

```pascal
program Counter;

function Next: Integer;
const last: Integer = 0;
begin
  last := last + 1;
  Next := last
end;

begin
  Write(Next, ' ');
  Write(Next, ' ');
  Writeln(Next)
end.
```

```text
1 2 3
```

## absolute

`absolute` places a variable at the same address as another, so a change to one changes both.

```pascal
program Bytes;
var
  n: LongInt;
  b: array[0..3] of Byte absolute n;
begin
  n := $01020304;
  Writeln(b[0], ' ', b[1], ' ', b[2], ' ', b[3])
end.
```

The lowest byte comes first, on both of ROSLIN's processors:

```text
4 3 2 1
```

Only the name of a variable may follow the word. A number, meaning a machine address, is an error.

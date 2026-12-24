# Arrays, strings, records and sets

## Arrays

```
array[INDEX] of TYPE
array[INDEX, INDEX] of TYPE
```

The index is a subrange, or the name of an ordinal type. The elements can be of any type. An array's size is fixed when the program is compiled.

```pascal
type
  Day = (Mon, Tue, Wed);

var
  row: array[1..10] of Integer;
  board: array['a'..'h', 1..8] of Char;
  hours: array[Day] of Integer;
  copy2: array[1..10] of Integer;

row[3] := 7;
board['e', 4] := 'K';
hours[Tue] := 8;
row[3]                  { => 7 }
board['e'][4]           { => K }
hours[Tue]              { => 8 }
SizeOf(board)           { => 64 }
```

`board['e', 4]` and `board['e'][4]` are the same.

A whole array can be assigned to another of the same type, and for that the type needs a name. Arrays cannot be compared, except arrays of characters.

```pascal
type
  Row3 = array[1..3] of Integer;

var
  a, b: Row3;

a[2] := 5;
b := a;
a[2] := 6;
b[2]                    { => 5 }
```

An index outside the array is not detected unless [`{$R+}`](10-directives.md#range-checks) is on. Otherwise the program reads or changes whatever is there. Turn the check on while you write a program.

### Arrays of characters

An array of characters that begins at 1 can be assigned a string of exactly its length, compared with one, and written.

```pascal
var
  code: packed array[1..3] of Char;
  s: string;

code := 'GBP';
code                    { => GBP }
code = 'GBP'            { => TRUE }
s := code;
Length(s)               { => 3 }
```

`packed` has no other effect, and may be omitted.

## Strings

`string[N]` holds up to N characters, and N is at most 255. `string` alone is `string[255]`. A string that is too long is truncated to fit, and no error is reported.

```pascal
var
  s: string[5];
  t: string;

s := 'abcdefgh';
s                       { => abcde }
t := s + '!';
t                       { => abcde! }
Length(t)               { => 6 }
```

The characters are numbered from 1. `s[0]` is the length, as a character.

```pascal
var
  s: string;

s := 'cat';
s[1] := 'b';
s                       { => bat }
Ord(s[0])               { => 3 }
```

A character after the end of the string can be read and changed, but is not part of it. To make a string longer, use `+` or `Insert`.

Strings are compared by their characters' codes, so upper case letters come before lower case. A string that is the beginning of another comes before it.

```pascal
'abc' < 'abd'           { => TRUE }
'Zoo' < 'ant'           { => TRUE }
'ab' < 'abc'            { => TRUE }
```

[Strings](../library/03-strings.md) describes the procedures and functions for them.

## Records

```
record
  FIELD, FIELD: TYPE;
  FIELD: TYPE
end
```

A record holds values of different types, each with its own name.

```pascal
type
  Person = record
    Name: string[20];
    Born: Integer;
    Home: record Street, Town: string[30] end
  end;

var
  p, q: Person;

p.Name := 'Ada';
p.Born := 1815;
p.Home.Town := 'London';
q := p;
q.Name                  { => Ada }
q.Home.Town             { => London }
```

A whole record can be assigned to another of the same type. Records cannot be compared. [`with`](06-statements.md#with) saves writing the record's name.

### Variants

A record can end with a part that has several forms, which share the same storage.

```
case TAG: TYPE of
  VALUE: (FIELDS);
  VALUE: (FIELDS)
```

```pascal
program Variants;
type
  Kind = (Round1, Square);
  Shape = record
    X, Y: Integer;
    case K: Kind of
      Round1: (Radius: Integer);
      Square: (Side: Integer)
  end;
var
  s: Shape;
begin
  s.K := Round1;
  s.Radius := 5;
  Writeln(s.Side)
end.
```

The tag is an ordinary field that indicates which form is in use. It is not checked, so the other form can also be read:

```text
5
```

The tag's name may be omitted, as in `case Boolean of`.

## Sets

A set holds some of the values of an ordinal type, each once. The type's values must have numbers from 0 to 255, so a set of `Integer` is not possible, but `set of 1..100` is.

```pascal
type
  Letters = set of Char;

var
  s: Letters;

s := ['a'..'c', 'x'];
'b' in s                    { => TRUE }
'd' in s                    { => FALSE }
s := s + ['d'] - ['x'];
s = ['a'..'d']              { => TRUE }
s * ['c'..'z'] = ['c', 'd'] { => TRUE }
['a', 'b'] <= s             { => TRUE }
```

| Operator | Is |
|---|---|
| `A + B` | what is in either |
| `A - B` | what is in A and not in B |
| `A * B` | what is in both |
| `A = B`, `A <> B` | whether they are equal |
| `A <= B`, `A >= B` | whether all of A is in B, or all of B in A |
| `X in A` | whether X is in A |

`[]` is the empty set. To step through a set, test each value.

```pascal
program Through;
var
  s: set of 1..20;
  i: Integer;
begin
  s := [2, 3, 5, 7];
  for i := 1 to 20 do
    if i in s then Write(i, ' ');
  Writeln
end.
```

```text
2 3 5 7 
```

## Files

`Text` is a file of lines, `file of TYPE` is a file of values of one type, and `file` is a file of bytes. [Files](../library/02-files.md) describes them.

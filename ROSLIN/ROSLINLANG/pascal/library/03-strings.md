# Strings

The characters of a string are numbered from 1. [Strings](../language/04-structured-types.md#strings) explains what a string is, and how to join and compare strings.

## Functions

### Length

`Length(S)` is the number of characters.

### Copy

`Copy(S, FROM, COUNT)` is a part of the string. If fewer characters are available, the result is shorter.

### Pos

`Pos(PART, S)` is the position at which PART begins in S, or 0 if it is not found.

### Concat

`Concat(S, S, ...)` joins strings, as `+` does.

### UpCase

`UpCase(C)` is the upper case form of a letter from `a` to `z`. Other characters, including accented letters, are unchanged.

```pascal
Length('Pascal')                { => 6 }
Copy('Pascal', 2, 3)            { => asc }
Copy('Pascal', 5, 100)          { => al }
Pos('cal', 'Pascal')            { => 4 }
Pos('x', 'Pascal')              { => 0 }
Concat('a', 'b', 'c')           { => abc }
UpCase('q')                     { => Q }
```

### Omit and Include

`Omit(S, FROM, COUNT)` is the string without that part. `Include(PART, S, AT)` is the string with PART inserted before the character AT. They change nothing, unlike `Delete` and `Insert`.

```pascal
Omit('Pascal', 2, 3)            { => Pal }
Include('--', 'abc', 2)         { => a--bc }
```

There is no function that converts a whole string to upper case. This is one:

```pascal
program Capitals;

function Upper(s: string): string;
var i: Integer;
begin
  for i := 1 to Length(s) do s[i] := UpCase(s[i]);
  Upper := s
end;

begin
  Writeln(Upper('Pascal'))
end.
```

```text
PASCAL
```

## Procedures

### Delete and Insert

`Delete(S, FROM, COUNT)` removes a part from the variable S. `Insert(PART, S, AT)` inserts PART before the character AT, or at the end if S is shorter than that.

```pascal
var
  s: string;

s := 'Pascal';
Delete(s, 1, 3);
s                               { => cal }
Insert('lo', s, 3);
s                               { => calol }
Insert('!', s, 100);
s                               { => calol! }
```

### Str

`Str(X, S)` stores a number in the string S, as `Write` would write it. A width and digits can follow the number.

```pascal
var
  s: string;

Str(42, s);
s + '!'                         { => 42! }
Str(3.14159:0:2, s);
s                               { => 3.14 }
```

### Val

`Val(S, X, CODE)` converts a string to a number. X is an integer or a real variable. CODE is 0 if the string was a number, and otherwise the position of the first wrong character. In that case X is unchanged.

```pascal
var
  n, code: Integer;
  r: Real;

Val('1234', n, code);
n                               { => 1234 }
code                            { => 0 }
Val('12x4', n, code);
code                            { => 3 }
n                               { => 1234 }
Val('$FF', n, code);
n                               { => 255 }
Val('2.5E3', r, code);
r:0:1                           { => 2500.0 }
```

Spaces are allowed before the number but not after it. A number that is too large for the variable is reported as wrong at its last character.

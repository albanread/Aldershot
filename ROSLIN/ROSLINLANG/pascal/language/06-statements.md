# Statements

Statements are separated by semicolons. An extra one is harmless, except before an `else`.

## Assignment

```
VARIABLE := VALUE
```

## begin

```
begin STATEMENT; STATEMENT end
```

Combines several statements into one. Each of the forms below takes one statement, and needs this when there are more.

## if

```
if TEST then STATEMENT
if TEST then STATEMENT else STATEMENT
```

The test is a `Boolean`. An `else` belongs to the nearest `if` that has none.

```pascal
program Ifs;
var n: Integer;
begin
  for n := 1 to 3 do
    if n = 1 then
      Write('one ')
    else if n = 2 then
      Write('two ')
    else
      Writeln('more')
end.
```

```text
one two more
```

**No semicolon goes before `else`.** It would end the `if`.

```pascal wrong
program Semicolon;
begin
  if 2 > 1 then
    Writeln('yes');
  else
    Writeln('no')
end.
```

```text
5:3: error: END expected
```

## case

```
case VALUE of
  CONSTANT, CONSTANT: STATEMENT;
  CONSTANT..CONSTANT: STATEMENT
else
  STATEMENTS
end
```

Executes the statement whose constants include the value. The value is ordinal. If no statement matches, the statements after `else` are executed, or nothing if there is no `else`. `otherwise` may be written instead of `else`.

```pascal
program Cases;
var c: Char;
begin
  for c := '8' to 'B' do
    case c of
      '0'..'9': Write('digit ');
      'A', 'E', 'I', 'O', 'U': Write('vowel ');
      'B'..'D', 'F'..'H': Write('consonant ')
    else
      Write('? ')
    end;
  Writeln
end.
```

```text
digit digit ? ? ? ? ? ? ? vowel consonant 
```

## for

```
for VARIABLE := FIRST to LAST do STATEMENT
for VARIABLE := FIRST downto LAST do STATEMENT
```

Executes the statement for each value. If the first is beyond the last, it is not executed at all, also when the last is less than the variable could be. The two values are evaluated once, at the start.

```pascal
program Fors;
var
  i: Integer;
  c: Char;
begin
  for i := 5 downto 1 do Write(i, ' ');
  for c := 'a' to 'e' do Write(c);
  for i := 2 to 1 do Write('never');
  Writeln
end.
```

```text
5 4 3 2 1 abcde
```

The step is always one. For other steps, calculate the value, or use `while`.

The variable is ordinal, and must belong to the procedure itself or to the program. It cannot be an element of an array, a field, or a `var` parameter. Do not change it in the loop, and do not rely on its value afterwards.

## while

```
while TEST do STATEMENT
```

Repeats the statement as long as the test is true. The test is made first, so the statement may not be executed at all.

## repeat

```
repeat
  STATEMENTS
until TEST
```

Repeats the statements until the test is true. The test is made after them, so they are executed at least once. They need no `begin`.

```pascal
program Loops;
var n, steps: Integer;
begin
  n := 27;
  steps := 0;
  while n <> 1 do begin
    if Odd(n) then n := 3 * n + 1 else n := n div 2;
    steps := steps + 1
  end;
  Writeln(steps, ' steps');
  repeat
    Write(n, ' ');
    n := n * 2
  until n > 100;
  Writeln
end.
```

```text
111 steps
1 2 4 8 16 32 64 
```

There is no `Break` or `Continue`. Put the condition that should end the loop in its test, or use [`goto`](#goto).

## with

```
with RECORD do STATEMENT
with RECORD, RECORD do STATEMENT
```

Within the statement, the record's fields can be written without its name. The last record named is searched first.

```pascal
program Withs;
var
  p: record X, Y: Integer end;
begin
  with p do begin
    X := 3;
    Y := X * 2
  end;
  Writeln(p.X, ' ', p.Y)
end.
```

```text
3 6
```

The record is located once, when the statement begins. If it is an element of an array, changing the index inside does not change the record.

## goto

```
goto LABEL
LABEL: STATEMENT
```

Continues at the label, which is a number or a name declared with `label`. The label must be in the same procedure, or in the program itself if the `goto` is there.

```pascal
program Search;
label Found;
var i, j: Integer;
begin
  for i := 2 to 20 do
    for j := 2 to 20 do
      if i * j = 91 then goto Found;
  Writeln('none');
  Exit;
Found:
  Writeln(i, ' times ', j)
end.
```

```text
7 times 13
```

## Exit

Leaves the procedure or function. In the program itself it ends the program. [`Halt`](../library/05-memory-and-the-program.md#halt) ends the program from anywhere.

A function returns the result that was assigned earlier.

```pascal
program Exits;

function Find(c: Char; s: string): Integer;
var i: Integer;
begin
  Find := 0;
  for i := 1 to Length(s) do
    if s[i] = c then begin
      Find := i;
      Exit
    end
end;

begin
  Writeln(Find('s', 'Pascal'), ' ', Find('x', 'Pascal'))
end.
```

```text
3 0
```

`Exit` takes no value in brackets.

## asm

`asm ... end` contains processor instructions, which [The assembler](11-assembler.md) describes.

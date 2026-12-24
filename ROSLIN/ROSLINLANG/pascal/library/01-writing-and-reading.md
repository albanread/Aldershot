# Writing and reading

## Write and Writeln

```
Write(VALUE, VALUE, ...)
Writeln(VALUE, VALUE, ...)
Write(FILE, VALUE, ...)
```

They write numbers, characters, strings and `Boolean` values, with nothing between them. `Writeln` then starts a new line. Without values it needs no brackets. If the first argument is a `Text` file, they write to that file.

```pascal
program Writes;
begin
  Write('one', 2, ' ');
  Writeln(True, ' ', 'c');
  Writeln;
  Writeln(7 > 5)
end.
```

```text
one2 TRUE c

TRUE
```

### Widths

`VALUE:WIDTH` writes the value right-aligned in at least that many places. A value that needs more uses more.

`VALUE:WIDTH:DIGITS`, for a real number, writes it with that many digits after the point. Use the width 0 for as few places as possible.

```pascal
program Widths;
begin
  Writeln('[', 42:6, ']', '[', -42:6, ']', '[', 'ab':6, ']');
  Writeln('[', 3.14159:8:2, ']', '[', 3.14159:0:3, ']', '[', 'abcdef':2, ']')
end.
```

```text
[    42][   -42][    ab]
[    3.14][3.142][abcdef]
```

### Real numbers

Without the digits, a real number is written with one digit before the point, and a power of ten after `E`.

```pascal
1.5                     { => 1.50000000000000E+0000 }
-0.001                  { => -1.00000000000000E-0003 }
100.0:12                { => 1.000E+0002 }
```

A positive number has a space before it, in place of the sign. A number that lies exactly halfway between two is written with an even last digit, so `2.5:0:0` is `2` and `3.5:0:0` is `4`. `Round` behaves in [another way](04-numbers.md#round-and-trunc).

Numbers that are too large, and results that are not numbers, are written `+Inf`, `-Inf` and `Nan`.

## Read and Readln

```
Read(VARIABLE, VARIABLE, ...)
Readln(VARIABLE, VARIABLE, ...)
Read(FILE, VARIABLE, ...)
```

They read into the variables. `Readln` then moves to the next line, and the rest of the current line is discarded. Without variables it waits for Return.

| Variable | Reads |
|---|---|
| a number | past spaces and line ends, and then up to the next space or line end |
| a string | the rest of the line, but not its end |
| a `Char` | one character. The end of a line is also a character, `#10`, and the end of the input is `#26` |

```pascal reads
program Reads;
var
  a, b: Integer;
  name: string;
begin
  Readln(a, b);
  Readln(name);
  Writeln(name, ': ', a + b)
end.
```

With this typed:

```text
17 25
Blaise
```

it writes:

```text
Blaise: 42
```

**Read strings with `Readln`.** `Read` stops before the end of the line, so a second `Read` of a string reads an empty one.

A word where a number is expected ends the program with run-time error 65. To avoid this, read a string and use [`Val`](03-strings.md#val).

At the end of the input, a number is read as 0 and a string as empty. `Eof` reports whether the end has been reached. Calling it waits until something has been typed.

```pascal reads
program Total;
var
  x, sum: Real;
begin
  sum := 0;
  while not Eof do begin
    Readln(x);
    sum := sum + x
  end;
  Writeln(sum:0:2)
end.
```

```text
1.25
2.50
```

```text
3.75
```

## Page

`Page` writes the character 12, which starts a new page on a printer.

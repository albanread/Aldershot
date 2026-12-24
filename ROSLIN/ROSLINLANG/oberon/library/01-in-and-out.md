# In and Out

## Out

This module writes text to the screen, or to wherever the program's output is sent.

| | |
|---|---|
| `Char(c)`, `String(s)`, `Ln` | |
| `Int(i, width)` | right-aligned in that many columns, or in as many as it needs |
| `Hex(i, digits)` | with at least that many digits |
| `Real(x, width)`, `LongReal` | the shortest number that gives this value when it is read again |
| `Flush` | shows immediately what has been written |
| `Open` | does nothing, but other systems require it |

## In

This module reads what is typed, or the program's input.

| | |
|---|---|
| `Char(c)` | the next character |
| `Int(i)`, `LongInt(i)`, `Real(x)`, `LongReal(x)` | a number, after any spaces |
| `Name(s)` | up to a space |
| `String(s)` | in quotes |
| `Line(s)` | the rest of the line |
| `Done` | `TRUE` while every read has found what it wanted |
| `Open` | sets `Done` to `TRUE` again |

```oberon
MODULE Numbers;
  IMPORT In, Out;
  VAR i, sum: INTEGER;
BEGIN
  In.Int(i);
  WHILE In.Done DO INC(sum, i); In.Int(i) END;
  Out.String("the sum is "); Out.Int(sum, 0); Out.Ln
END Numbers.
```

Given the numbers 10, 20 and 12, and then the end of the input (Ctrl-D), it writes

```input
10 20
12
```

```text
the sum is 42
```

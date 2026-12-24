# Statements

`:=` assigns a value to a variable. `;` separates statements.

## Choosing

```oberon
MODULE Choose;
  IMPORT Out;

  PROCEDURE Size (n: INTEGER);
  BEGIN
    IF n < 10 THEN Out.String("small")
    ELSIF n < 100 THEN Out.String("middling")
    ELSE Out.String("large")
    END;
    Out.Ln
  END Size;

  PROCEDURE Kind (c: CHAR);
  BEGIN
    CASE c OF
    | "a", "e", "i", "o", "u": Out.String("vowel")
    | "0" .. "9": Out.String("digit")
    ELSE Out.String("something else")
    END;
    Out.Ln
  END Kind;

BEGIN
  Size(5); Size(50); Size(500);
  Kind("e"); Kind("7"); Kind("x")
END Choose.
```

```text
small
middling
large
vowel
digit
something else
```

If no part of a `CASE` matches the value and there is no `ELSE`, a trap occurs.

## Repeating

```oberon
MODULE Repeat;
  IMPORT Out;
  VAR i: INTEGER;
BEGIN
  FOR i := 10 TO 1 BY -3 DO Out.Int(i, 3) END; Out.Ln;
  i := 1;
  WHILE i < 100 DO i := i * 3 END;
  Out.Int(i, 0); Out.Ln;
  REPEAT i := i DIV 2 UNTIL i < 10;
  Out.Int(i, 0); Out.Ln;
  LOOP
    INC(i);
    IF i MOD 5 = 0 THEN EXIT END
  END;
  Out.Int(i, 0); Out.Ln
END Repeat.
```

```text
 10  7  4  1
243
7
10
```

The step of a `FOR` is a constant. `EXIT` leaves the `LOOP` that contains it.

## The others

| | |
|---|---|
| `RETURN`, `RETURN x` | leaves a procedure |
| `INC(i)`, `INC(i, n)`, `DEC` | |
| `INCL(s, i)`, `EXCL(s, i)` | add a number to a set, and remove it |
| `NEW(p)` | [creates an object](07-pointers.md) |
| `ASSERT(x)`, `ASSERT(x, n)` | cause a trap if x is not `TRUE`, with a number |
| `HALT(n)` | ends the program |

`WITH` is described in [Extending records](08-extending-records.md).

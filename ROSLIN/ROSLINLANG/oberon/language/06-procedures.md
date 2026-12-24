# Procedures

| A parameter | The procedure |
|---|---|
| `x: T` | has a copy, and may change that |
| `VAR x: T` | changes the caller's variable |
| `IN x: T` | reads the caller's variable, and cannot change it |
| `OUT x: T` | assigns a value to the caller's variable, and cannot rely on what it contained |

`IN` is for large arrays and records that need no copy.

```oberon
MODULE Params;
  IMPORT Out;
  VAR a, b: INTEGER; s: ARRAY 8 OF CHAR;

  PROCEDURE Swap (VAR x, y: INTEGER);
    VAR t: INTEGER;
  BEGIN
    t := x; x := y; y := t
  END Swap;

  PROCEDURE Count (IN s: ARRAY OF CHAR; c: CHAR): INTEGER;
    VAR i, n: INTEGER;
  BEGIN
    n := 0;
    FOR i := 0 TO LEN(s$) - 1 DO
      IF s[i] = c THEN INC(n) END
    END;
    RETURN n
  END Count;

BEGIN
  a := 1; b := 2; Swap(a, b);
  Out.Int(a, 0); Out.Int(b, 3); Out.Ln;
  s := "banana"; Out.Int(Count(s, "a"), 0); Out.Ln
END Params.
```

```text
2  1
3
```

A procedure with a result ends with `RETURN`. Reaching its end without one causes a trap. A call of such a procedure with no parameters still needs the brackets, as in `x := Next()`.

## Within another

A procedure can be declared within another, and can use its variables.

## As values

A variable can hold a procedure, provided that the procedure is declared at module level.

```oberon
MODULE Functions;
  IMPORT Out, Math;
  TYPE F = PROCEDURE (x: REAL): REAL;

  PROCEDURE Square (x: REAL): REAL;
  BEGIN
    RETURN x * x
  END Square;

  PROCEDURE Table (f: F);
    VAR i: INTEGER;
  BEGIN
    FOR i := 1 TO 3 DO Out.Real(f(i), 0); Out.Char(" ") END; Out.Ln
  END Table;

BEGIN
  Table(Square); Table(Math.sqrt)
END Functions.
```

```text
1.0 4.0 9.0 
1.0 1.4142135623730951 1.7320508075688772 
```

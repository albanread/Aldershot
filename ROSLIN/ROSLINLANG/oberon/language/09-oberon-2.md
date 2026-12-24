# Oberon-2 modules

A module that begins `MODULE [oberon2] Name;` is compiled by the rules of Oberon-2. Old programs need only that word, provided that they rely on nothing in the list below. Such modules and others can import each other.

- Every record can be extended, and bound procedures have neither `NEW` nor `EXTENSIBLE`.
- Sums of small integers have their small type.
- `LONGREAL` is `REAL`, and a real may have the scale `D`, as in `1.5D1`.
- `COPY(a, b)` copies a string, and truncates it if it does not fit.
- `OUT`, `CLOSE`, `EMPTY`, `LIMITED`, `ABSTRACT` and `EXTENSIBLE` are ordinary names.

```oberon
MODULE [oberon2] Old;
  IMPORT Out;
  TYPE
    Shape = RECORD x: LONGREAL END;
    Box = RECORD (Shape) y: LONGREAL END;
  VAR b: Box; s: ARRAY 6 OF CHAR;

  PROCEDURE (VAR s: Shape) Area (): LONGREAL;
  BEGIN
    RETURN 0
  END Area;

  PROCEDURE (VAR b: Box) Area (): LONGREAL;
  BEGIN
    RETURN b.x * b.y
  END Area;

BEGIN
  b.x := 1.5D1; b.y := 2; Out.Real(b.Area(), 0); Out.Ln;
  COPY("Oberon-2", s); Out.String(s); Out.Ln
END Old.
```

```text
30.0
Obero
```

An `INTEGER` has 64 bits and a `CHAR` has 32. A program must therefore be changed if it relies on sums of 16 bits wrapping round, or reads a file's bytes into `CHAR`s. The [Files](../library/03-files.md) module here has `ReadShort` and `ReadInt32` where other systems have `ReadInt` and `ReadLInt`.

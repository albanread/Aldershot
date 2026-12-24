# Types

## The basic ones

| | Bits | |
|---|---:|---|
| `BOOLEAN` | | `TRUE` and `FALSE` |
| `BYTE` | 8 | -128 to 127 |
| `SHORTINT` | 16 | -32768 to 32767 |
| `INT32` | 32 | for files and C |
| `INTEGER`, `LONGINT` | 64 | |
| `SHORTREAL`, `REAL` | 32, 64 | |
| `SHORTCHAR` | 8 | the characters up to 0FFX |
| `CHAR` | 32 | any character |
| `SET` | 64 | some of the numbers 0 to 63 |

A number is converted to a larger type automatically, in the order `BYTE`, `SHORTINT`, `INT32`, `INTEGER`, `SHORTREAL`, `REAL`. Conversion to a smaller type must be requested, and a number that does not fit causes a trap.

```oberon
MODULE Sizes;
  IMPORT Out;
  VAR b: BYTE; i: INTEGER; x: REAL;
BEGIN
  b := 100; i := b; x := i;
  Out.Real(x, 0); Out.Ln;
  i := ENTIER(2.7); Out.Int(i, 0); Out.Ln;
  i := ENTIER(-2.7); Out.Int(i, 0); Out.Ln;
  Out.Int(MAX(BYTE), 0); Out.Int(MIN(SHORTINT), 8); Out.Ln
END Sizes.
```

```text
100.0
2
-3
127  -32768
```

## Arrays

`ARRAY 10 OF INTEGER` has the elements 0 to 9. The length is part of the type. An array of arrays can be written `ARRAY 3, 4 OF REAL`, and its elements are written `a[i, j]`.

`ARRAY OF T`, without a length, is used for parameters and for the target of a pointer. `LEN(a)` is the length of such an array, and `LEN(a, 1)` is the length of its second dimension.

```oberon
MODULE Arrays;
  IMPORT Out;
  TYPE Table = POINTER TO ARRAY OF ARRAY OF INTEGER;
  VAR t: Table; i, j: INTEGER;

  PROCEDURE Sum (IN a: ARRAY OF INTEGER): INTEGER;
    VAR i, s: INTEGER;
  BEGIN
    s := 0;
    FOR i := 0 TO LEN(a) - 1 DO INC(s, a[i]) END;
    RETURN s
  END Sum;

BEGIN
  NEW(t, 3, 4);
  FOR i := 0 TO LEN(t, 0) - 1 DO
    FOR j := 0 TO LEN(t, 1) - 1 DO t[i, j] := i * j END
  END;
  Out.Int(Sum(t[2]), 0); Out.Ln
END Arrays.
```

```text
12
```

An index outside the array always causes a trap.

## Strings

A string is held in an array of `CHAR`, and ends with the character `0X`. Therefore `ARRAY 32 OF CHAR` holds at most 31 characters. Where the string is meant and not the whole array, a `$` is written after it.

```oberon
MODULE Text;
  IMPORT Out;
  VAR name, hello: ARRAY 32 OF CHAR;
BEGIN
  name := "Wörld";
  hello := "Hello, " + name + "!";
  Out.String(hello); Out.Ln;
  Out.Int(LEN(hello), 0); Out.Int(LEN(hello$), 4); Out.Ln;
  Out.Char(name[1]); Out.Ln
END Text.
```

```text
Hello, Wörld!
32  13
ö
```

A string that does not fit causes a trap. The module [Strings](../library/02-strings.md) has procedures that omit what does not fit.

## Records

```oberon
MODULE Records;
  IMPORT Out;
  TYPE
    Date = RECORD day, month, year: INTEGER END;
  VAR a, b: Date;
BEGIN
  a.day := 7; a.month := 12; a.year := 2026;
  b := a; b.day := 8;
  Out.Int(a.day, 0); Out.Int(b.day, 3); Out.Ln
END Records.
```

```text
7  8
```

`b := a` copies the whole record. Records that [extend](08-extending-records.md) others have their own chapter, and so do [pointers](07-pointers.md).

## Which types are the same

Two types are the same if they have the same name, or one is declared equal to the other. Two records with the same fields are not the same type. However, arrays with the same elements and no length are the same type, and so are procedures with the same parameters.

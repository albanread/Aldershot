# Calling C and RISC OS

A C procedure is declared with `[ccall]` and its C name, and has no statements.

```oberon
MODULE FromC;
  IMPORT Out, SYSTEM;
  TYPE
    String = POINTER [untagged] TO ARRAY [untagged] OF SHORTCHAR;
    Compare = PROCEDURE [ccall] (a, b: INTEGER): INT32;
  VAR a: ARRAY 5 OF INTEGER; i: INTEGER; s: ARRAY 20 OF CHAR;

  PROCEDURE [ccall] strlen ["strlen"] (IN s: ARRAY OF SHORTCHAR): INTEGER;
  PROCEDURE [ccall] strdup ["strdup"] (IN s: ARRAY OF SHORTCHAR): String;
  PROCEDURE [ccall] qsort ["qsort"] (VAR a: ARRAY OF INTEGER; n, size: INTEGER; c: Compare);

  PROCEDURE [ccall] Less (a, b: INTEGER): INT32;
    VAR x, y: INTEGER;
  BEGIN
    SYSTEM.GET(a, x); SYSTEM.GET(b, y);
    IF x < y THEN RETURN -1 ELSIF x > y THEN RETURN 1 ELSE RETURN 0 END
  END Less;

BEGIN
  Out.Int(strlen("eight..."), 0); Out.Ln;
  s := strdup("a string of C's")$; Out.String(s); Out.Ln;
  FOR i := 0 TO 4 DO a[i] := (i * 7 + 3) MOD 5 END;
  qsort(a, LEN(a), SIZE(INTEGER), Less);
  FOR i := 0 TO 4 DO Out.Int(a[i], 2) END; Out.Ln
END FromC.
```

```text
8
a string of C's
 0 1 2 3 4
```

| In Oberon | In C |
|---|---|
| `BYTE`, `SHORTINT`, `INT32`, `INTEGER` | `int8_t`, `int16_t`, `int32_t`, `int64_t` |
| `SHORTCHAR`, `CHAR`, `SET` | `unsigned char`, `uint32_t`, `uint64_t` |
| `BOOLEAN`, `SHORTREAL`, `REAL` | `_Bool`, `float`, `double` |
| `VAR x: T`, an array, `POINTER [untagged] TO T` | `T *` |
| `RECORD [untagged]`, `[noalign]`, `[union]` | a structure, a packed structure and a union, also by value |
| `PROCEDURE [ccall]` | a pointer to a function |

## Libraries

A module that begins `MODULE Name ["lib"]` is linked with `liblib.a`, which is in a directory `aarch64` or `x86_64` beside the module. The name `"roslin"` refers to ROSLIN's own library, through which a program reaches RISC OS. [The RiscOS module](03-the-riscos-module.md) already has the calls that are wanted most.

## The collector and C

The collector cannot see what only C holds. An object that you pass to C must stay in an Oberon variable for as long as C has it. It may also be moved, if only other objects point to it. Give C the address of a variable, or of memory that `SYSTEM.NEW` allocated.

## SYSTEM

`ADR`, `BIT`, `GET`, `LSH`, `MOVE`, `NEW`, `PUT`, `ROT`, `TYP` and `VAL` are for working on memory and bits directly. With them, and with C, nothing is checked for you. A module that uses them declares this with `IMPORT SYSTEM`.

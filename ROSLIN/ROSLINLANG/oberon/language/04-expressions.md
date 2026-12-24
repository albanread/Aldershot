# Expressions

The operators are evaluated in this order, from first to last:

| | |
|---|---|
| `~` | not |
| `*` `/` `DIV` `MOD` `&` | |
| `+` `-` `OR` | |
| `=` `#` `<` `<=` `>` `>=` `IN` `IS` | |

There are only these four levels, so a comparison within `&` or `OR` is enclosed in round brackets: `(a < b) & (b < c)`.

## Numbers

`/` returns a `REAL`. `DIV` and `MOD` are for integers and round downwards, so the result of `MOD` is never below 0 when the number on the right is above it.

```oberon
MODULE Divide;
  IMPORT Out;
BEGIN
  Out.Real(7 / 2, 0); Out.Ln;
  Out.Int(7 DIV 2, 0); Out.Int(7 MOD 2, 4); Out.Ln;
  Out.Int((-7) DIV 2, 0); Out.Int((-7) MOD 2, 4); Out.Ln;
  Out.Int(-7 DIV 2, 0); Out.Ln
END Divide.
```

```text
3.5
3   1
-4   1
-3
```

The last is -(7 DIV 2), because a leading minus applies to the whole product.

A sum of integers is an `INTEGER`, whatever their sizes. A sum that is too large for 64 bits wraps round. Division by 0 causes a trap for integers, and returns `INF` for reals.

## TRUE and FALSE

`&` and `OR` do not evaluate the right-hand side if the left-hand side decides the result. This is therefore safe when `p` is `NIL`: `(p # NIL) & (p.count > 0)`.

## Sets

`{1, 3, 5 .. 8}` is a set. `+` returns the elements of both sets, `*` those that are in both, `-` those that are in the first only, and `/` those that are in one but not the other. `i IN s` tests for membership.

```oberon
MODULE Sets;
  IMPORT Out;
  VAR s: SET; i: INTEGER;
BEGIN
  s := {1, 3, 5 .. 8} * {0 .. 6};
  INCL(s, 40); EXCL(s, 3);
  FOR i := 0 TO MAX(SET) DO
    IF i IN s THEN Out.Int(i, 3) END
  END;
  Out.Ln
END Sets.
```

```text
  1  5  6 40
```

## Strings

`+` joins strings, and the comparisons use the characters' numbers.

## Procedures that are there without a module

| | |
|---|---|
| `ABS(x)` | x without its sign |
| `ASH(x, n)` | x times 2 to the power n, rounded downwards |
| `BITS(i)`, `ORD(s)` | an integer's bits as a set, and back |
| `CAP(c)` | a letter in upper case |
| `CHR(i)`, `ORD(c)` | a character by its number, and back |
| `ENTIER(x)` | the whole number at or below a real |
| `LEN(a)`, `LEN(a, n)` | an array's length. `LEN(s$)` is a string's |
| `LONG(x)`, `SHORT(x)` | the next larger and smaller type |
| `MAX(T)`, `MIN(T)` | the greatest and least values of a type. `MAX(a, b)` does the same for two numbers |
| `ODD(i)` | whether i is odd |
| `SIZE(T)` | the number of bytes that a type occupies |

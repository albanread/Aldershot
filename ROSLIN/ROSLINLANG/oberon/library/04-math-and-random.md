# Math and Random

## Math

This module is for `REAL`s, with angles in radians. An operation with no answer, such as `sqrt(-1)`, causes a trap.

| | |
|---|---|
| `pi`, `e` | |
| `sqrt(x)`, `power(base, exp)`, `exp(x)`, `ln(x)`, `log(x, base)` | |
| `round(x)` | the nearest integer, or the one above if two are equally near |
| `sin`, `cos`, `tan`, `arcsin`, `arccos`, `arctan` | |
| `arctan2(y, x)` | the angle of a point, from -pi to pi |
| `sinh`, `cosh`, `tanh`, `arcsinh`, `arccosh`, `arctanh` | |

`MathL` is the same, for Oberon-2 programs that import it.

```oberon
MODULE UseMath;
  IMPORT Out, Math;
BEGIN
  Out.Real(Math.sqrt(2), 0); Out.Ln;
  Out.Real(Math.power(2, 10), 0); Out.Ln;
  Out.Int(Math.round(2.5), 0); Out.Int(Math.round(-2.5), 4); Out.Ln
END UseMath.
```

```text
1.4142135623730951
1024.0
3  -2
```

## Random

| | |
|---|---|
| `Int(n)` | from 0 to n - 1 |
| `Real()` | from 0 up to, but never reaching, 1 |
| `Seed(n)` | after it the numbers are always the same |
| `Randomise` | seeds from the time, so that the numbers differ each time |

Without either of the last two, a program gets the same numbers each time it runs.

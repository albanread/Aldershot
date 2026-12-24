# Arrays and matrices

An **array** is a numbered set of values of one type, held under one name. This chapter describes how to declare arrays, how subscripts work, how to change an array's size, and the statements that work on whole arrays and matrices at once. The functions that sum, sort and search arrays are in [array and matrix functions](../library/05-array-functions.md).

## DIM for arrays

```
DIM name(upper) [AS type]
DIM name(rows, columns) [AS type]
DIM name(upper) AS ClassName(arguments)
```

`DIM` with bounds in brackets creates an array. Each bound is the highest subscript, and the lowest is always 0. Therefore `DIM a(10)` creates eleven elements, `a(0)` to `a(10)`.

| Form | Elements |
|---|---|
| `DIM v(100) AS INTEGER` | `v(0)` to `v(100)`, all 0 |
| `DIM grid(8, 8) AS DOUBLE` | `grid(0, 0)` to `grid(8, 8)`, all 0 |
| `DIM names(20) AS STRING` | `names(0)` to `names(20)`, all empty |
| `DIM pts(50) AS TPoint` | 51 values of the user-defined type `TPoint` |
| `DIM pets(3) AS Dog("Rex")` | four `Dog` objects, each made with the argument `"Rex"` |

The bounds may be expressions, so an array's size can be calculated while the program runs.

```fasterbasic
INPUT "How many? "; n$
n = VAL(n$)
DIM scores(n) AS DOUBLE
```

Arrays have one or two dimensions. An array of three or more dimensions is an error: `Array 'NAME' has 3 dimensions: an array has one or two`.

Declaring the same array twice gives the error `Array already declared`.

### The 1-based convention

Element 0 exists, but much of the language treats an array as running from subscript 1 to its upper bound:

- [FOR EACH](04-control-flow.md#for-each) visits elements 1 to the upper bound;
- the [reduction functions](../library/05-array-functions.md#sum) such as `SUM` and `AVG` work on elements 1 to the upper bound;
- [QSORT](../library/05-array-functions.md#qsort) and [INDEX](../library/05-array-functions.md#index) sort elements 1 to the upper bound.

Whole-array assignments, described below, cover every element including element 0. A program that stores its data in elements 1 to N, with `DIM a(N)`, works the same way with all of these.

```fasterbasic
DIM v(3) AS DOUBLE
v(0) = 100                  ' element 0 exists, but SUM leaves it out
v(1) = 1 : v(2) = 2 : v(3) = 3
PRINT SUM(v())              ' prints 6
```

See also: [DIM for arrays](#dim-for-arrays), [SUM](../library/05-array-functions.md#sum).

## Bounds and subscripts

A subscript is any numeric expression, and a double is truncated to an integer. Each subscript should be from 0 to the dimension's upper bound. What happens to a subscript outside that range depends on the [optimisation level](../guide/01-the-application.md#the-optimisation-levels):

| Level | A subscript out of range |
|---|---|
| `-O0` | stops the program with a fault |
| `-O1` | is moved to the nearest bound |
| `-O2`, `-O3` | is not checked, so the program reads or writes outside the array |

Use `-O0` while you develop a program that indexes arrays in complicated ways.

## Two-dimensional arrays

A two-dimensional array is stored row by row, with the elements `m(0, 0)`, `m(0, 1)` and so on first, then the next row.

```fasterbasic
DIM m(3, 3) AS DOUBLE
FOR r = 1 TO 3
    FOR c = 1 TO 3
        m(r, c) = r * 10 + c
    NEXT c
NEXT r
PRINT m(2, 3)               ' prints 23
```

## Arrays in procedures

A procedure uses a global array only after naming it with [SHARED](02-types-and-variables.md#shared), without brackets. An array can also be passed as a [BYREF array parameter](05-procedures.md#array-parameters).

## Changing an array's size

An array keeps the size that `DIM` gives it until `REDIM` or `ERASE` changes it.

### REDIM

```
REDIM [PRESERVE] name(bounds) [, name(bounds) ...]
```

`REDIM` gives an existing array new bounds. Without `PRESERVE` the elements are cleared. With `PRESERVE` the elements that fit in the new size keep their values.

```fasterbasic
DIM buf(10) AS INTEGER
buf(1) = 99
REDIM PRESERVE buf(100)
PRINT buf(1)                ' prints 99
```

Errors: `Expected array name after REDIM`, `Expected '(' after array name in REDIM`, `Expected ')' after REDIM dimensions`.

See also: [DIM for arrays](#dim-for-arrays), [ERASE](#erase).

### ERASE

```
ERASE name [, name ...]
```

`ERASE` frees an array's elements. Use `REDIM` to give it elements again.

```fasterbasic
DIM big(100000) AS DOUBLE
big(1) = 3.5
ERASE big
REDIM big(10)
PRINT big(1)                ' prints 0
```

Errors: `Expected array name after ERASE`.

See also: [REDIM](#redim).

## Whole-array expressions

An array name followed by empty brackets, `a()`, stands for the whole array in an assignment. The statement then acts on every element.

| Statement | Effect |
|---|---|
| `c() = a() + b()` | Each element of `c` is the sum of the elements of `a` and `b` with the same subscript. `-`, `*` and `/` work the same way. |
| `b() = a()` | Copies every element. |
| `b() = a() * 2.0` | Applies a number to every element. The number may be on either side. |
| `a() = 0` | Sets every element to one value. |
| `b() = -a()` | Negates every element. |
| `d() = a() + b() * c()` | Multiplies and adds, element by element. |
| `b() = SQR(a())` | Applies a function to every element: `ABS`, `SQR`, `EXP`, `LOG`, `SIN`, `COS`, `TAN`, `ATAN`, `SINH`, `COSH`, `TANH`. |
| `c() = POW(a(), b())` | Raises element to element. Either argument may be a number. `ATAN2` and `HYPOT` work the same way. |
| `c() = CLAMP(a(), lo, hi)` | Limits each element to the range from `lo` to `hi`. |

The arrays should have the same size and type. Integer division of two integer arrays gives integer quotients.

```fasterbasic
DIM a(4) AS DOUBLE, b(4) AS DOUBLE, c(4) AS DOUBLE
FOR i = 1 TO 4 : a(i) = i : b(i) = 10 * i : NEXT
c() = a() + b() * 0.5
PRINT c(4)                  ' prints 24
```

## Matrix statements

The `MAT` statement treats a whole array as a matrix.

### MAT

```
MAT target = ZER
MAT target = CON(value)
MAT target = IDN
MAT target = a + b
MAT target = a - b
MAT target = a * number
MAT target = a * b
MAT target = TRN(a)
MAT target = INV(a)
```

`MAT` assigns to a whole matrix, which is a one- or two-dimensional array. The arrays are named without brackets. The arrays must be `DOUBLE`, `INTEGER` or `COMPLEX` arrays, already declared with `DIM`.

| Form | Effect |
|---|---|
| `ZER` | Every element 0. |
| `CON(value)` | Every element `value`. |
| `IDN` | The identity matrix: 1 on the diagonal and 0 elsewhere. The target must be square, or the error is `IDN requires a square destination array`. |
| `a + b`, `a - b` | Element-by-element sum or difference. |
| `a * number` | Every element multiplied by a number. |
| `a * b` | The matrix product. The columns of `a` must equal the rows of `b`. |
| `TRN(a)` | The transpose: rows become columns. |
| `INV(a)` | The inverse of a square matrix. |

MAT counts rows and columns from subscript 1, so a matrix declared `DIM m(3, 3)` is a 3 by 3 matrix in `m(1, 1)` to `m(3, 3)`.

```fasterbasic
DIM a(2, 3) AS DOUBLE, b(3, 2) AS DOUBLE, p(2, 2) AS DOUBLE
MAT a = CON(1)
MAT b = CON(2)
MAT p = a * b
PRINT p(1, 1)               ' prints 6
DIM t(3, 2) AS DOUBLE
MAT t = TRN(a)
```

The compiler checks the shapes it can see. Its messages include `MAT shape mismatch: destination is 2x2, source 'a' is 2x3`, `MATMUL requires columns of a to equal rows of b`, `TRN result must be 3x2`, `INV requires a square matrix`, `INV result must be 3x3` and `MAT array 'm' must be DOUBLE, INTEGER, or COMPLEX`.

Errors: `Expected matrix target after MAT`, `MAT target must be a whole array (no indices)`, `Expected '=' in MAT statement`.

See also: [MATMUL](../library/05-array-functions.md#matmul).

## See also

- [Array and matrix functions](../library/05-array-functions.md)
- [User-defined types](08-user-defined-types.md#arrays-of-a-type)
- [Lists and hashmaps](10-lists-and-hashmaps.md)

# Array and matrix functions

This chapter describes the built-in functions that work on whole arrays: the bounds, the reductions that turn an array into one number, sorting and searching, and matrix multiplication. An array argument is written with empty brackets, `a()`, except where an entry says otherwise. Statements that assign to whole arrays are described in [arrays and matrices](../language/06-arrays.md#whole-array-expressions).

Unless an entry says otherwise, these functions use the elements from subscript 1 to the upper bound, following the [1-based convention](../language/06-arrays.md#the-1-based-convention).

## Bounds

### UBOUND

```
UBOUND(name)
```

`UBOUND` returns the upper bound of an array, which is the number given to `DIM`. Write the array's name without brackets.

```fasterbasic
DIM a(25) AS INTEGER
PRINT UBOUND(a)                 ' 25
FOR i = 1 TO UBOUND(a) : a(i) = i : NEXT
```

See also: [LBOUND](#lbound), [DIM for arrays](../language/06-arrays.md#dim-for-arrays).

### LBOUND

```
LBOUND(name)
```

`LBOUND` returns the lower bound of an array. In FasterBASIC the lower bound is always 0.

```fasterbasic
DIM a(10) AS INTEGER
PRINT LBOUND(a), UBOUND(a)          ' 0 10
```

See also: [UBOUND](#ubound).

## Reductions

### SUM

```
SUM(a())
```

`SUM` adds the elements together and returns the total.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT SUM(v()), AVG(v()), MAX(v())      ' 10 2.5 4
```

See also: [AVG](#avg), [PRODUCT](#product), [SUMSQ](#sumsq).

### AVG

```
AVG(a())
```

`AVG` returns the arithmetic mean of the elements.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT AVG(v())                      ' 2.5
```

See also: [SUM](#sum), [VARIANCE](#variance).

### MIN

```
MIN(a())
```

`MIN` returns the smallest element. With two numbers, `MIN(a, b)` is [the smaller of them](02-numeric-functions.md#min).

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT MIN(v())                      ' 1
```

See also: [MAX](#max), [RANGE](#range).

### MAX

```
MAX(a())
```

`MAX` returns the largest element. With two numbers, `MAX(a, b)` is [the larger of them](02-numeric-functions.md#max).

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT MAX(v())                      ' 4
```

See also: [MIN](#min), [RANGE](#range), [MAXROW](#maxrow).

### PRODUCT

```
PRODUCT(a())
```

`PRODUCT` multiplies the elements together and returns the result.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT PRODUCT(v())                  ' 24
```

See also: [SUM](#sum).

### COUNT

```
COUNT(a())
```

`COUNT` returns the number of elements from subscript 1 to the upper bound.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT COUNT(v())                    ' 4
```

See also: [UBOUND](#ubound).

### SUMSQ

```
SUMSQ(a())
```

`SUMSQ` returns the sum of the squares of the elements.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT SUMSQ(v())                    ' 30
```

See also: [SUM](#sum), [NORM](#norm).

### RMS

```
RMS(a())
```

`RMS` returns the root mean square, which is the square root of the mean of the squares.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT RMS(v())                      ' 2.73861
```

See also: [NORM](#norm), [AVG](#avg).

### NORM

```
NORM(a())
```

`NORM` returns the Euclidean length, which is the square root of the sum of the squares.

```fasterbasic
DIM d(2) AS DOUBLE
d(1) = 3 : d(2) = 4
PRINT NORM(d())                     ' 5
```

See also: [SUMSQ](#sumsq), [DOT](#dot).

### RANGE

```
RANGE(a())
```

`RANGE` returns the largest element minus the smallest.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT RANGE(v())                    ' 3
```

See also: [MIN](#min), [MAX](#max).

### VARIANCE

```
VARIANCE(a())
```

`VARIANCE` returns the population variance, which is the mean of the squared differences from the mean.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT VARIANCE(v())                 ' 1.25
```

See also: [STDEV](#stdev), [AVG](#avg).

### STDEV

```
STDEV(a())
```

`STDEV` returns the population standard deviation, which is the square root of the variance.

```fasterbasic
DIM v(4) AS DOUBLE
v(1) = 1 : v(2) = 2 : v(3) = 3 : v(4) = 4
PRINT STDEV(v())                    ' 1.11803
```

See also: [VARIANCE](#variance).

### ANY

```
ANY(a())
```

`ANY` returns 1 if any element is not zero, and 0 otherwise.

```fasterbasic
DIM flags(3) AS INTEGER
flags(2) = 1
PRINT ANY(flags()), ALL(flags())    ' 1 0
```

See also: [ALL](#all).

### ALL

```
ALL(a())
```

`ALL` returns 1 if every element is not zero, and 0 otherwise.

```fasterbasic
DIM ok(3) AS INTEGER
ok() = 1
PRINT ALL(ok())                     ' 1
```

See also: [ANY](#any).

### DOT

```
DOT(a(), b())
```

`DOT` returns the dot product of two arrays, which is the sum of the products of elements with the same subscript.

```fasterbasic
DIM a(3) AS DOUBLE, b(3) AS DOUBLE
a(1) = 1 : a(2) = 2 : a(3) = 3
b(1) = 4 : b(2) = 5 : b(3) = 6
PRINT DOT(a(), b())                 ' 32
```

See also: [NORM](#norm), [MATMUL](#matmul).

## Rows and columns

These functions take a two-dimensional array and a row or column number.

### SUMROW

```
SUMROW(m(), row)
```

`SUMROW` returns the sum of the elements of one row.

```fasterbasic
DIM m(2, 3) AS DOUBLE
FOR r = 1 TO 2
    FOR c = 1 TO 3
        m(r, c) = r * 10 + c
    NEXT c
NEXT r
PRINT SUMROW(m(), 1)                ' 36
```

See also: [SUMCOL](#sumcol), [MAXROW](#maxrow).

### SUMCOL

```
SUMCOL(m(), column)
```

`SUMCOL` returns the sum of the elements of one column.

```fasterbasic
DIM m(2, 3) AS DOUBLE
FOR r = 1 TO 2
    FOR c = 1 TO 3
        m(r, c) = r * 10 + c
    NEXT c
NEXT r
PRINT SUMCOL(m(), 2)                ' 34
```

See also: [SUMROW](#sumrow), [MAXCOL](#maxcol).

### MAXROW

```
MAXROW(m(), row)
```

`MAXROW` returns the largest element of one row.

```fasterbasic
DIM m(2, 3) AS DOUBLE
FOR r = 1 TO 2
    FOR c = 1 TO 3
        m(r, c) = r * 10 + c
    NEXT c
NEXT r
PRINT MAXROW(m(), 2)                ' 23
```

See also: [MAXCOL](#maxcol), [SUMROW](#sumrow).

### MAXCOL

```
MAXCOL(m(), column)
```

`MAXCOL` returns the largest element of one column.

```fasterbasic
DIM m(2, 3) AS DOUBLE
FOR r = 1 TO 2
    FOR c = 1 TO 3
        m(r, c) = r * 10 + c
    NEXT c
NEXT r
PRINT MAXCOL(m(), 1)                ' 21
```

See also: [MAXROW](#maxrow), [SUMCOL](#sumcol).

## Sorting and searching

### QSORT

```
QSORT(a())
QSORT(a(), DESCENDING)
```

`QSORT` sorts the elements of an integer, floating-point or string array in place, from subscript 1 to the upper bound. The order is ascending, or descending with `DESCENDING`. `ASCENDING` may also be written. `QSORT` is used as a statement.

```fasterbasic
DIM names(3) AS STRING
names(1) = "Carol" : names(2) = "Ada" : names(3) = "Bob"
QSORT(names())
FOR EACH n IN names()
    PRINT n
NEXT
```

See also: [INDEX](#index), [SORT](07-collection-methods.md#sort).

### INDEX

```
INDEX(source(), result())
INDEX(source(), result(), DESCENDING)
```

`INDEX` fills `result` with the subscripts of `source` in the order that would sort it, without moving the elements of `source`. `result(1)` is then the subscript of the smallest element, or of the largest with `DESCENDING`. `INDEX` is used as a statement. It is useful for sorting several arrays in step.

```fasterbasic
DIM score(3) AS DOUBLE, order(3) AS INTEGER
score(1) = 70 : score(2) = 95 : score(3) = 82
INDEX(score(), order(), DESCENDING)
PRINT "best is entry "; order(1)        ' 2
```

See also: [QSORT](#qsort).

### ASCENDING

`ASCENDING` stands for the ascending order in `QSORT` and `INDEX`, which is also the order used when none is given.

```fasterbasic
DIM n(3) AS INTEGER
n(1) = 3 : n(2) = 1 : n(3) = 2
QSORT(n(), ASCENDING)
PRINT n(1); n(2); n(3)              ' 123
```

See also: [DESCENDING](#descending), [QSORT](#qsort).

### DESCENDING

`DESCENDING` stands for the descending order in `QSORT` and `INDEX`.

```fasterbasic
DIM n(3) AS INTEGER
n(1) = 3 : n(2) = 1 : n(3) = 2
QSORT(n(), DESCENDING)
PRINT n(1); n(2); n(3)              ' 321
```

See also: [ASCENDING](#ascending), [INDEX](#index).

## Matrices

### MATMUL

```
c() = MATMUL(a(), b(), m, n, k)
MAT c = a * b
```

`MATMUL` returns the matrix product of `a`, of `m` rows by `k` columns, and `b`, of `k` rows by `n` columns. The `MAT` form works out the sizes from the arrays' bounds; see [MAT](../language/06-arrays.md#mat). The compiler reports `MATMUL expects two matrices` or `MATMUL arguments must be arrays` when the arguments are wrong.

```fasterbasic
DIM a(2, 3) AS DOUBLE, b(3, 2) AS DOUBLE, p(2, 2) AS DOUBLE
MAT a = CON(1)
MAT b = CON(2)
MAT p = a * b
PRINT p(2, 2)                       ' 6
```

See also: [MAT](../language/06-arrays.md#mat), [DOT](#dot).

### ZER

`ZER` is used only in `MAT target = ZER`, which sets every element to 0. See [MAT](../language/06-arrays.md#mat).

```fasterbasic
DIM g(3, 3) AS DOUBLE
MAT g = ZER
```

See also: [CON](#con), [IDN](#idn).

### CON

`CON(value)` is used only in `MAT target = CON(value)`, which sets every element to `value`.

```fasterbasic
DIM g(3, 3) AS DOUBLE
MAT g = CON(0.5)
PRINT g(3, 3)                       ' 0.5
```

See also: [ZER](#zer).

### IDN

`IDN` is used only in `MAT target = IDN`, which makes the identity matrix.

```fasterbasic
DIM e(3, 3) AS DOUBLE
MAT e = IDN
PRINT e(2, 2), e(2, 3)              ' 1 0
```

See also: [ZER](#zer), [INV](#inv).

### TRN

`TRN(a)` is used only in `MAT target = TRN(a)`, which gives the transpose of `a`.

```fasterbasic
DIM a(2, 3) AS DOUBLE, t(3, 2) AS DOUBLE
a(1, 3) = 7
MAT t = TRN(a)
PRINT t(3, 1)                       ' 7
```

See also: [MAT](../language/06-arrays.md#mat).

### INV

`INV(a)` is used only in `MAT target = INV(a)`, which gives the inverse of the square matrix `a`.

```fasterbasic
DIM a(2, 2) AS DOUBLE, b(2, 2) AS DOUBLE
a(1, 1) = 2 : a(2, 2) = 4
MAT b = INV(a)
PRINT b(1, 1), b(2, 2)              ' 0.5 0.25
```

See also: [IDN](#idn), [MATMUL](#matmul).

## See also

- [Arrays and matrices](../language/06-arrays.md)
- [Numeric functions](02-numeric-functions.md)
- [List and hashmap routines](07-collection-methods.md)

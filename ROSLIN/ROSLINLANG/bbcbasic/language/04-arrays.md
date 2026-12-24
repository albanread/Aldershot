# Arrays

An array is a named set of values of one kind, selected by one or more subscripts. This chapter describes how arrays are made with `DIM`, how their elements are used, the statements that work on a whole array at once, and the functions `SUM`, `SUMLEN`, `MOD` and `DIM(` that read a whole array.

## Making an array

### DIM

```basic
DIM name(last)
DIM name(last1, last2, ...)
DIM name1(...), name2(...), ...
```

`DIM` with a bracket after the name makes an array. Each number in the brackets is the last subscript of one dimension. Subscripts start at 0, so `DIM a(9)` makes ten elements, `a(0)` to `a(9)`.

| Part | Meaning |
|---|---|
| `name` | The array's name. Its ending determines its kind: `%` for integers, `$` for strings, nothing for reals. |
| `last` | An expression giving the last subscript of a dimension, 0 or more |

- An array can have any number of dimensions, as far as memory allows. `DIM grid%(7,7)` makes 64 integers, and `DIM cube(2,2,2)` makes 27 reals.
- New elements are 0, or the empty string for a string array.
- One `DIM` statement may make several arrays, and may mix arrays with memory blocks.
- An existing array cannot be made again with a different size. A second `DIM` of the same name raises error 10, `Arrays cannot be redimensioned`. A local array is the exception, because a procedure can make its local array a different size on each call, as [procedures and functions](07-procedures-and-functions.md#local-arrays) describes.
- `DIM` without a bracket after the name reserves a block of memory instead of making an array. [Memory and indirection](10-memory-and-indirection.md#dim-blocks) describes that form.

```basic
DIM name$(4), score%(4), table(3,5)
name$(0) = "Ann"
score%(0) = 71
table(3,5) = 1.5
```

Errors:

| Error | Cause |
|---|---|
| 10, `Arrays cannot be redimensioned` | The array already exists |
| 10, `Bad DIM statement` | The statement is not a valid `DIM` |
| 10, `Impossible dimension` | A last subscript below 0 |
| 11, `No room for this DIM` | Not enough memory |

See also: [DIM(](#dim-1), [LOCAL](07-procedures-and-functions.md#local), [DIM blocks](10-memory-and-indirection.md#dim-blocks).

## Using elements

An element is written as the array's name followed by its subscripts in brackets, with no space between them, as in `score%(2)` and `table(i%, j%)`. An element can be used wherever a variable of its kind can: in expressions, as the target of `=`, `+=` and `-=`, in `INPUT`, `READ`, `SWAP`, `FOR` and as a `RETURN` parameter.

- A subscript is an expression. A real subscript is truncated to an integer.
- A subscript below 0 or above the last raises error 15, `Subscript out of range`.
- The wrong number of subscripts raises error 15, `Incorrect number of subscripts`.
- Using an array that has not been made raises error 14, `Unknown array`.

```basic
DIM sq%(10)
FOR i% = 0 TO 10 : sq%(i%) = i% * i% : NEXT
PRINT sq%(7)      : REM prints 49
```

## Whole-array operations

An array name followed by empty brackets, such as `a()`, means the whole array. A whole array can be the target of an assignment, an argument of a procedure or function, a `LOCAL` item and an operand of `SWAP`, `SUM`, `SUMLEN` and `MOD`.

### Assigning to a whole array

| Statement | Each element of `a` becomes |
|---|---|
| `a() = f` | the value `f` |
| `a() = f, e2, e3, ...` | the values in turn, as [lists of values](#lists-of-values) describes |
| `a() = b()` | the element of `b` in the same position |
| `a() = b() op c()` | the elements of `b` and `c` combined with `op` |
| `a() = b() op f` | the element of `b` combined with `f` |
| `a() += e` | itself plus `e` |
| `a() -= e` | itself minus `e` |
| `a() = b() . c()` | an element of the matrix product of `b` and `c` |

`op` is one of `+`, `-`, `*` and `/`, applied to each pair of elements. `f` is a single operand: a number, a variable, an element, a function or an expression in brackets. `e` may be a whole expression.

- The arrays must be of the same kind and the same shape, that is, the same number of dimensions and the same last subscripts. Arrays of different kinds raise error 6, `Type mismatch between arrays`, and arrays of different shapes raise error 6, `Can't assign to array of this size`.
- On an integer array, `/` divides as `DIV` does, truncating towards zero, and `f` is converted to an integer first.
- On a string array, only setting, copying and `+` are allowed. `+` joins the strings.

```basic
DIM a(2), b(2), c(2)
a() = 1, 2, 3
b() = 10
c() = a() + b()        : REM 11, 12, 13
c() = a() * a()        : REM 1, 4, 9
c() = a() * 2          : REM 2, 4, 6
c() += 1               : REM 3, 5, 7
```

### Lists of values

`a() = v1, v2, v3, ...` stores the values in the elements in storage order, starting with the first element. In an array of several dimensions the last subscript changes fastest, so `DIM m(1,2) : m() = 1,2,3,4,5,6` sets `m(0,0)` to 1, `m(0,1)` to 2, `m(0,2)` to 3 and `m(1,0)` to 4. Elements after the last value keep their values. More values than elements raise error 15, `Subscript out of range`.

### The matrix product

`a() = b() . c()` sets `a` to the matrix product of `b` and `c`. Each element `a(i,k)` is the sum over `j` of `b(i,j) * c(j,k)`. The arrays must be numeric and of the same kind, and their shapes must fit together. The number of columns of `b` must equal the number of rows of `c`, and `a` must have the rows of `b` and the columns of `c`. `a` may be the same array as `b` or `c`.

```basic
DIM m(1,1), n(1,1), p(1,1)
m() = 1, 2, 3, 4
n() = 1, 0, 0, 1
p() = m() . n()
PRINT p(0,0); p(0,1); p(1,0); p(1,1)
```

## Reading a whole array

### SUM

```basic
SUM array()
```

`SUM` adds every element of a numeric array and returns the total. For a string array it joins every element in storage order and returns the string.

| Parameter | Meaning |
|---|---|
| `array()` | A numeric or string array |

```basic
DIM s%(4) : s%() = 71, 64, 88, 59, 80
PRINT SUM s%() / 5      : REM the average, 72.4
```

Errors: 14, `Unknown array`, for an array that does not exist; 19, `String too long`, when the joined strings exceed 255 bytes; 20, `Number too big`, when a real sum overflows.

See also: [SUMLEN](#sumlen), [MOD](#mod).

### SUMLEN

```basic
SUMLEN array$()
```

`SUMLEN` returns the total length of all the strings in a string array, as an integer. It is not limited to 255.

```basic
DIM w$(2) : w$() = "one", "two", "three"
PRINT SUMLEN w$()        : REM prints 11
```

Errors: 6, `Type mismatch: string array needed`, for a numeric array.

See also: [SUM](#sum).

### MOD

```basic
MOD array()
```

`MOD` at the start of an operand, followed by an array, returns the modulus of the array, which is the square root of the sum of the squares of its elements. This is the length of the array taken as a vector. Between two numbers `MOD` is the remainder operator instead, as [expressions and operators](05-expressions-and-operators.md#mod) describes.

```basic
DIM v(1) : v() = 3, 4
PRINT MOD v()            : REM prints 5
```

Errors: 6, `Type mismatch: numeric array needed`, for a string array.

See also: [SUM](#sum).

### DIM(

```basic
DIM(array())
DIM(array(), n)
```

As a function, `DIM` reads the shape of an array. With one argument it returns the number of dimensions. With two arguments it returns the last subscript of dimension `n`, counting from 1.

```basic
DIM t(3,4)
PRINT DIM(t())           : REM prints 2
PRINT DIM(t(), 1), DIM(t(), 2)   : REM prints 3 and 4
```

Errors:

| Error | Cause |
|---|---|
| 10, `DIM() function needs an array` | The argument is not a whole array |
| 14, `Unknown array in DIM() function` | The array does not exist |
| 15, `Incorrect number of subscripts` | `n` is greater than the number of dimensions |

See also: [DIM](#dim).

## Arrays as parameters

A procedure or function can take a whole array as a parameter, written with empty brackets in both the definition and the call. The routine works on the caller's array itself, not a copy, so a change it makes to an element is seen by the caller.

```basic
DIM d(9)
PROCfill(d(), 7)
PRINT d(9)
END

DEF PROCfill(a(), v)
a() = v
ENDPROC
```

[Procedures and functions](07-procedures-and-functions.md#array-parameters) gives the rules.

## See also

- [Variables](03-variables.md), for simple variables.
- [Memory and indirection](10-memory-and-indirection.md), for blocks of memory made with `DIM`.
- [Error messages](../appendix/01-error-messages.md), for every array error.

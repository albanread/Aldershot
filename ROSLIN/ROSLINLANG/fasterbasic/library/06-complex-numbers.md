# Complex numbers

FasterBASIC has a built-in `COMPLEX` type for complex numbers, which have a real part and an imaginary part, each held as a double. This chapter describes the type, its arithmetic and the functions that create complex values and extract their parts.

## The COMPLEX type

```fasterbasic
DIM z AS COMPLEX
DIM w AS COMPLEX
z = CMPLX(1, 2)             ' 1 + 2i
w = CMPLX(3, 4)
```

A `COMPLEX` variable starts as 0. A complex value has no suffix, so declare complex variables with `AS COMPLEX`. Arrays of complex numbers are declared the same way: `DIM a(100) AS COMPLEX`.

## Arithmetic

`+`, `-`, `*` and `/` work on complex values with the usual rules: `(a + bi)(c + di)` is `(ac - bd) + (ad + bc)i`.

A plain number used with a complex value is treated as a complex number with an imaginary part of 0, on either side of the operator.

```fasterbasic
DIM z AS COMPLEX, u AS COMPLEX
z = CMPLX(1, 2)
u = z * CMPLX(3, 4)
PRINT REAL(u); " "; IMAG(u)       ' -5 10
u = z + 2
PRINT REAL(u); " "; IMAG(u)       ' 3 2
```

Complex arrays work in [whole-array expressions](../language/06-arrays.md#whole-array-expressions) and in [MAT](../language/06-arrays.md#mat) statements.

```fasterbasic
DIM a(4) AS COMPLEX, c(4) AS COMPLEX
FOR i = 1 TO 4 : a(i) = CMPLX(i, 1) : NEXT
c() = a() * a()
PRINT REAL(c(2)); " "; IMAG(c(2))  ' 3 4
```

## Functions

### CMPLX

```
CMPLX(real, imaginary)
```

`CMPLX` returns the complex number with the given real and imaginary parts.

```fasterbasic
DIM z AS COMPLEX
z = CMPLX(1.5, -2)
PRINT REAL(z); " "; IMAG(z)         ' 1.5 -2
```

See also: [REAL](#real), [IMAG](#imag), [POLAR](#polar).

### REAL

```
REAL(z)
```

`REAL` returns the real part of `z`, as a double.

```fasterbasic
DIM z AS COMPLEX
z = CMPLX(3, 4)
PRINT REAL(z)                       ' 3
```

See also: [IMAG](#imag), [CMPLX](#cmplx).

### IMAG

```
IMAG(z)
```

`IMAG` returns the imaginary part of `z`, as a double.

```fasterbasic
DIM z AS COMPLEX
z = CMPLX(3, 4)
PRINT IMAG(z)                       ' 4
```

See also: [REAL](#real), [CMPLX](#cmplx).

### CONJ

```
CONJ(z)
```

`CONJ` returns the complex conjugate of `z`, which has the same real part and the imaginary part negated.

```fasterbasic
DIM z AS COMPLEX
z = CONJ(CMPLX(3, 4))
PRINT REAL(z); " "; IMAG(z)         ' 3 -4
```

See also: [CMPLX](#cmplx), [ABSZ](#absz).

### ABSZ

```
ABSZ(z)
```

`ABSZ` returns the magnitude of `z`, which is `SQR(REAL(z) ^ 2 + IMAG(z) ^ 2)`.

```fasterbasic
PRINT ABSZ(CMPLX(3, 4))           ' 5
```

See also: [ARG](#arg), [HYPOT](02-numeric-functions.md#hypot).

### ARG

```
ARG(z)
```

`ARG` returns the phase angle of `z` in radians, from -pi to pi. It is `ATAN2(IMAG(z), REAL(z))`.

```fasterbasic
pi = 4 * ATN(1)
PRINT ARG(CMPLX(0, 1)) * 180 / pi   ' 90
```

See also: [ABSZ](#absz), [POLAR](#polar), [ATAN2](02-numeric-functions.md#atan2).

### POLAR

```
POLAR(magnitude, angle)
```

`POLAR` returns the complex number with the given magnitude and phase angle. The angle is in radians.

```fasterbasic
DIM z AS COMPLEX
z = POLAR(2, 4 * ATN(1) / 2)      ' 2 at 90 degrees
PRINT REAL(z); " "; IMAG(z)       ' close to 0 and 2
```

See also: [ABSZ](#absz), [ARG](#arg), [CMPLX](#cmplx).

## An example: the Mandelbrot set

`FOR` counts in integers, so the loops below count rows and columns and scale them to the plane.

```fasterbasic
DIM c AS COMPLEX, z AS COMPLEX
FOR yi = -10 TO 10
    y = yi / 10
    line$ = ""
    FOR xi = -40 TO 10
        x = xi / 20
        c = CMPLX(x, y)
        z = CMPLX(0, 0)
        n = 0
        WHILE n < 50 AND ABSZ(z) < 2
            z = z * z + c
            n = n + 1
        WEND
        line$ = line$ + IIF(n = 50, "#", " ")
    NEXT xi
    PRINT line$
NEXT yi
```

## See also

- [Numeric functions](02-numeric-functions.md)
- [Arrays and matrices](../language/06-arrays.md)

# Library modules

The application's `lib` directory contains BCPL modules that programs use by name. This chapter describes `libhdr`, `maths` and `geom`. The modules that reach RISC OS have their own chapters: [riscos](../riscos/02-the-riscos-module.md), [declaritive](../riscos/04-declaritive.md), [gamepane](../riscos/05-gamepane.md) and [gamepad](../riscos/05-gamepane.md#game-controllers). [Modules and GET](../language/11-modules-and-get.md) explains how a module is linked.

## libhdr

```bcpl
GET "libhdr"
```

`libhdr` is the classic BCPL library header, in a small modern form. It declares one constant. The routines that classic `libhdr` declared, such as `WRITES` and `RDCH`, are built into this compiler and need no declaration. `GET "libhdr.h"` finds the same file.

#### ENDSTREAMCH

```bcpl
MANIFEST $( ENDSTREAMCH = -1 $)
```

`ENDSTREAMCH` is -1, the value that [`RDCH`](02-input-and-streams.md#rdch) returns at the end of the input.

```bcpl
GET "libhdr"

LET START() BE $(
    LET n, c = 0, RDCH()
    UNTIL c = ENDSTREAMCH DO $( n := n + 1; c := RDCH() $)
    WRITEF("%d characters*N", n)
$)
```

`TRUE` and `FALSE` are keywords of the language, so `libhdr` does not define them.

## maths

The `maths` module contains small integer routines. It is also an example of a module, and it uses the `geom` module, so a program that uses `maths` links both.

#### maths_sq

```bcpl
maths_sq(x)
```

Returns `x * x`.

#### maths_cube

```bcpl
maths_cube(x)
```

Returns `x * x * x`.

#### maths_abs2

```bcpl
maths_abs2(x)
```

Returns the absolute value of `x`.

#### maths_max2

```bcpl
maths_max2(a, b)
```

Returns the larger of `a` and `b`.

#### maths_min2

```bcpl
maths_min2(a, b)
```

Returns the smaller of `a` and `b`.

#### maths_clamp

```bcpl
maths_clamp(x, lo, hi)
```

Returns `lo` if `x` is below `lo`, `hi` if it is above `hi`, and `x` otherwise.

#### maths_sum_to

```bcpl
maths_sum_to(n)
```

Returns the sum of the integers from 1 to `n`, or 0 when `n` is less than 1.

#### maths_hypot_squared

```bcpl
maths_hypot_squared(a, b)
```

Returns `a * a + b * b`, the square of the hypotenuse of a right-angled triangle with sides `a` and `b`. It uses `geom_area_of_square`.

```bcpl
LET START() BE $(
    WRITEF("%d %d %d*N", maths_sq(12), maths_clamp(150, 0, 100), maths_sum_to(10))
    WRITEF("%d*N", maths_hypot_squared(3, 4))     // 25
$)
```

## geom

The `geom` module contains routines for rectangles and squares. It uses `maths`.

#### geom_area_of_square

```bcpl
geom_area_of_square(side)
```

Returns `side * side`.

#### geom_area_of_rect

```bcpl
geom_area_of_rect(w, h)
```

Returns `w * h`.

#### geom_perimeter_of_rect

```bcpl
geom_perimeter_of_rect(w, h)
```

Returns `2 * (w + h)`.

## See also

- [Modules and GET](../language/11-modules-and-get.md)
- [The application](../guide/01-the-application.md#the-library-directory)

# Numbers

A number is an integer or a float. The two can be mixed, and the result is then a float.

## Integers

An `<integer>` is a whole number from `$minimum-integer` to `$maximum-integer`.

```dylan
$maximum-integer                // => 4611686018427387903
$minimum-integer                // => -4611686018427387904
```

A calculation that exceeds either limit wraps round to the other, and no error is reported. `^` returns a float instead when the result is too large. There are no larger integers and no fractions.

```dylan
$maximum-integer + 1            // => -4611686018427387904
2 ^ 10                          // => 1024
2 ^ 70                          // => 1.1805916207174113e21
```

## Floats

A `<float>` has 64 bits, which is about 16 digits. `<double-float>` and `<single-float>` are the same type, and so is a number written with `s` or `d` as its exponent.

Dividing a float by 0 gives `+{infinity}`. Dividing an integer by the integer 0 is an error.

```dylan
0.1 + 0.2                       // => 0.30000000000000004
1.0 / 0                         // => +{infinity}
1 / 0                           // error: division by zero
```

`$double-pi` and `$double-e` are π and e.

## Dividing

Each of these returns two values, the whole number and the remainder. They differ in the direction of rounding.

| Function | Rounds |
|---|---|
| `floor/(a, b)` | down |
| `ceiling/(a, b)` | up |
| `truncate/(a, b)` | towards 0 |
| `round/(a, b)` | to the nearest, and to the even one if two are equally near |
| `modulo(a, b)` | the second value of `floor/` |
| `remainder(a, b)` | the second value of `truncate/` |

`floor(x)`, `ceiling(x)`, `truncate(x)` and `round(x)` round one number in the same way, and convert a float to an integer.

```dylan
let (whole, rest) = floor/(-7, 2);
list(whole, rest)               // => #(-4, 1)
let (whole, rest) = truncate/(-7, 2);
list(whole, rest)               // => #(-3, -1)
modulo(-7, 3)                   // => 2
remainder(-7, 3)                // => -1
round(2.5)                      // => 2
round(3.5)                      // => 4
truncate(3.7)                   // => 3
```

## Arithmetic

| Function | Returns |
|---|---|
| `abs(x)` | the number without its sign |
| `negative(x)` | the same as `-x` |
| `x ^ y` | x to the power y |
| `sqrt(x)` | the square root, a float |
| `isqrt(n)` | the square root of an integer, without its fractional part |
| `gcd(a, b)`, `lcm(a, b)` | the greatest common divisor, the least common multiple |
| `exp(x)`, `log(x)` | e to the power x, and the natural logarithm |
| `log2(x)`, `log10(x)`, `logn(x, base)` | the logarithm in other bases |
| `sin(x)`, `cos(x)`, `tan(x)` | the sine, cosine and tangent of an angle in radians |
| `asin(x)`, `acos(x)`, `atan(x)`, `atan2(y, x)` | the angle |
| `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh` | the hyperbolic functions |
| `hypot(x, y)` | the hypotenuse of a right-angled triangle |

```dylan
sqrt(2)                         // => 1.4142135623730951
isqrt(17)                       // => 4
gcd(12, 18)                     // => 6
log10(1000)                     // => 3.0
hypot(3, 4)                     // => 5.0
```

## Asking about a number

The tests are `even?`, `odd?`, `zero?`, `positive?`, `negative?` and `integral?` (the number has no fractional part).

```dylan
even?(4)                        // => #t
integral?(4.0)                  // => #t
choose(odd?, #(1, 2, 3))        // => #(1, 3)
```

## Bits

| Function | Returns |
|---|---|
| `logand(a, b)`, `logior(a, b)`, `logxor(a, b)`, `lognot(a)` | and, or, exclusive or, not |
| `ash(n, count)` | the bits shifted left by count, or right if it is negative |
| `logbit?(i, n)` | whether bit i is set |
| `integer-length(n)` | the number of bits it needs |

```dylan
logand(12, 10)                  // => 8
ash(1, 10)                      // => 1024
logbit?(1, 2)                   // => #t
integer-length(255)             // => 8
```

## Numbers and strings

### integer-to-string

`integer-to-string(N, base: 10, size: #f, fill: '0')` returns the digits. `size:` is the minimum number of characters, and `fill:` is the character added before the digits to reach it.

### string-to-integer

`string-to-integer(S, base: 10, default: D)` returns the number at the start of the string. Leading spaces are ignored. If there is no number, the result is the default, or an error if there is no default.

### string-to-float, float-to-string

`string-to-float(S)` returns the float in the string, and `float-to-string(X)` does the reverse.

```dylan
integer-to-string(255, base: 16)            // => "FF"
integer-to-string(7, size: 3)               // => "007"
string-to-integer("ff", base: 16)           // => 255
string-to-integer("42 pounds")              // => 42
string-to-integer("pounds", default: 0)     // => 0
string-to-float("3.5e2")                    // => 350.0
```

There is no function for random numbers. A program that needs them can define its own:

```dylan
define variable *seed* :: <integer> = 12345;

// a number from 0 to n - 1
define function random-below (n :: <integer>) => (r :: <integer>)
  *seed* := modulo(*seed* * 1103515245 + 12345, 2147483648);
  modulo(truncate/(*seed*, 65536), n)
end function;

every?(method (x) x >= 0 & x < 6 end, map(random-below, make(<vector>, size: 100, fill: 6)))      // => #t
```

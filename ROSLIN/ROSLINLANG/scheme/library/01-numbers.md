# Numbers

Chez Scheme's numbers form a tower: exact integers of any size, exact ratios, inexact reals (flonums, IEEE 754 doubles) and complex numbers. Exact arithmetic never rounds and never overflows. An operation returns an inexact result only when an argument is inexact, or when the exact result cannot be represented, as for `(sqrt 2)`. The [lexical syntax chapter](../language/01-lexical-syntax.md#numbers) shows how numbers are written, and [Fixnums and flonums](02-fixnums-and-flonums.md) describes the faster operations limited to one representation.

The procedures here accept any numbers of the kinds their arguments name: `z` is any number, `x` a real number, `q` a rational, `n` an integer, and `int` an exact integer.

## Number predicates

### `number?`

```scheme
(number? obj)
```

`number?` returns `#t` when `obj` is a number of any kind, whether exact or inexact, real or complex.

Returns `#t` or `#f`.

```scheme
(number? 3/4)                        ; => #t
(number? "3")                        ; => #f
```

See also: [`complex?`](#complex), [`real?`](#real), [`integer?`](#integer).

### `complex?`

```scheme
(complex? obj)
```

`complex?` returns `#t` when `obj` is a number. Every number in Chez Scheme is a complex number, so it is the same as `number?`.

Returns `#t` or `#f`.

```scheme
(complex? 1+2i)                      ; => #t
```

See also: [`number?`](#number), [`real?`](#real).

### `real?`

```scheme
(real? obj)
```

`real?` returns `#t` when `obj` is a real number, that is, one whose imaginary part is exact zero. An inexact complex number such as `1.0+0.0i` is not real.

Returns `#t` or `#f`.

```scheme
(real? 1.5)                          ; => #t
(real? 1+0.0i)                       ; => #f
```

See also: [`real-valued?`](#real-valued), [`rational?`](#rational).

### `rational?`

```scheme
(rational? obj)
```

`rational?` returns `#t` when `obj` is a rational number. Every finite real is rational, but infinities and NaNs are not.

Returns `#t` or `#f`.

```scheme
(rational? 0.5)                      ; => #t
(rational? +inf.0)                   ; => #f
```

See also: [`integer?`](#integer), [`real?`](#real).

### `integer?`

```scheme
(integer? obj)
```

`integer?` returns `#t` when `obj` is an integer, exact or inexact. `2.0` is an integer.

Returns `#t` or `#f`.

```scheme
(integer? 2.0)                       ; => #t
(integer? 5/2)                       ; => #f
```

See also: [`fixnum?`](02-fixnums-and-flonums.md#fixnum), [`rational?`](#rational), [`exact?`](#exact).

### `real-valued?`

```scheme
(real-valued? obj)
```

`real-valued?` returns `#t` when `obj` is a number whose imaginary part is zero, exact or inexact.

Returns `#t` or `#f`.

```scheme
(real-valued? 1+0.0i)                ; => #t
```

See also: [`real?`](#real).

### `rational-valued?`

```scheme
(rational-valued? obj)
```

`rational-valued?` returns `#t` when `obj` is a number whose imaginary part is zero and whose real part is rational.

Returns `#t` or `#f`.

```scheme
(rational-valued? 0.5+0.0i)          ; => #t
```

See also: [`rational?`](#rational).

### `integer-valued?`

```scheme
(integer-valued? obj)
```

`integer-valued?` returns `#t` when `obj` is a number whose imaginary part is zero and whose real part is an integer.

Returns `#t` or `#f`.

```scheme
(integer-valued? 3.0+0.0i)           ; => #t
```

See also: [`integer?`](#integer).

### `exact?`

```scheme
(exact? z)
```

`exact?` returns `#t` when the number `z` is exact, that is, an exact integer or ratio, or a complex number with exact parts.

Returns `#t` or `#f`.

```scheme
(exact? 1/3)                         ; => #t
(exact? 0.5)                         ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`inexact?`](#inexact), [`exact`](#exact-1).

### `inexact?`

```scheme
(inexact? z)
```

`inexact?` returns `#t` when the number `z` is inexact, that is, a flonum or a complex number with flonum parts.

Returns `#t` or `#f`.

```scheme
(inexact? 1e10)                      ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact?`](#exact).

### `bignum?`

```scheme
(bignum? obj)
```

`bignum?` returns `#t` when `obj` is an exact integer too large to be a fixnum.

Returns `#t` or `#f`.

```scheme
(bignum? (expt 2 100))               ; => #t
(bignum? 5)                          ; => #f
```

See also: [`fixnum?`](02-fixnums-and-flonums.md#fixnum), [`ratnum?`](#ratnum).

### `ratnum?`

```scheme
(ratnum? obj)
```

`ratnum?` returns `#t` when `obj` is an exact ratio that is not an integer, such as `1/3`.

Returns `#t` or `#f`.

```scheme
(ratnum? 1/3)                        ; => #t
```

See also: [`bignum?`](#bignum).

### `cflonum?`

```scheme
(cflonum? obj)
```

`cflonum?` returns `#t` when `obj` is a flonum or an inexact complex number with flonum parts.

Returns `#t` or `#f`.

```scheme
(cflonum? 1.0+2.0i)                  ; => #t
```

See also: [`flonum?`](02-fixnums-and-flonums.md#flonum).

## Exactness

### `exact`

```scheme
(exact z)
```

`exact` returns the exact number equal to `z`. Every finite flonum has an exact value, which may be a ratio with a large power of two as its denominator.

Returns an exact number.

```scheme
(exact 0.5)                          ; => 1/2
(exact 2.0)                          ; => 2
```

Errors: An infinity or NaN has no exact value, and raises a condition of type `&assertion`.

See also: [`inexact`](#inexact-1), [`inexact->exact`](#inexact-exact), [`rationalize`](#rationalize).

### `inexact`

```scheme
(inexact z)
```

`inexact` returns the inexact number closest to `z`.

Returns an inexact number.

```scheme
(inexact 1/3)                        ; => 0.3333333333333333
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact`](#exact-1), [`exact->inexact`](#exact-inexact).

### `exact->inexact`

```scheme
(exact->inexact z)
```

`exact->inexact` is the older name of `inexact`.

Returns an inexact number.

```scheme
(exact->inexact 1/4)                 ; => 0.25
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`inexact`](#inexact-1).

### `inexact->exact`

```scheme
(inexact->exact z)
```

`inexact->exact` is the older name of `exact`.

Returns an exact number.

```scheme
(inexact->exact 0.25)                ; => 1/4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact`](#exact-1).

## Comparison

#### `=`

```scheme
(= z1 z2 ...)
```

`=` returns `#t` when all its arguments are numerically equal. Exact and inexact numbers compare by value, so `(= 1 1.0)` is true. Chez Scheme allows one argument, although R6RS requires two.

Returns `#t` or `#f`.

```scheme
(= 1 1.0 2/2)                        ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`<`](#-1), [`eqv?`](../language/02-data-types.md#eqv).

#### `<`

```scheme
(< x1 x2 ...)
```

`<` returns `#t` when its real arguments are strictly increasing.

Returns `#t` or `#f`.

```scheme
(< 1 2 3)                            ; => #t
(< 1 3 2)                            ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`<=`](#-2), [`>`](#-3), [`=`](#).

#### `<=`

```scheme
(<= x1 x2 ...)
```

`<=` returns `#t` when its real arguments are non-decreasing.

Returns `#t` or `#f`.

```scheme
(<= 1 1 2)                           ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`<`](#-1), [`>=`](#-4).

#### `>`

```scheme
(> x1 x2 ...)
```

`>` returns `#t` when its real arguments are strictly decreasing.

Returns `#t` or `#f`.

```scheme
(> 3 2 1)                            ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`>=`](#-4), [`<`](#-1).

#### `>=`

```scheme
(>= x1 x2 ...)
```

`>=` returns `#t` when its real arguments are non-increasing.

Returns `#t` or `#f`.

```scheme
(>= 3 3 1)                           ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`>`](#-3), [`<=`](#-2).

### `zero?`

```scheme
(zero? z)
```

`zero?` returns `#t` when `z` is zero, exact or inexact.

Returns `#t` or `#f`.

```scheme
(zero? 0.0)                          ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`positive?`](#positive), [`negative?`](#negative).

### `positive?`

```scheme
(positive? x)
```

`positive?` returns `#t` when the real number `x` is greater than zero.

Returns `#t` or `#f`.

```scheme
(positive? -0.0)                     ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`negative?`](#negative), [`nonnegative?`](#nonnegative).

### `negative?`

```scheme
(negative? x)
```

`negative?` returns `#t` when the real number `x` is less than zero.

Returns `#t` or `#f`.

```scheme
(negative? -5)                       ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`positive?`](#positive), [`nonpositive?`](#nonpositive).

### `nonnegative?`

```scheme
(nonnegative? x)
```

`nonnegative?` returns `#t` when the real number `x` is zero or greater.

Returns `#t` or `#f`.

```scheme
(nonnegative? 0)                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`nonpositive?`](#nonpositive), [`positive?`](#positive).

### `nonpositive?`

```scheme
(nonpositive? x)
```

`nonpositive?` returns `#t` when the real number `x` is zero or less.

Returns `#t` or `#f`.

```scheme
(nonpositive? -1)                    ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`nonnegative?`](#nonnegative).

### `odd?`

```scheme
(odd? n)
```

`odd?` returns `#t` when the integer `n` is odd.

Returns `#t` or `#f`.

```scheme
(odd? 7)                             ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`even?`](#even).

### `even?`

```scheme
(even? n)
```

`even?` returns `#t` when the integer `n` is even.

Returns `#t` or `#f`.

```scheme
(even? 0)                            ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`odd?`](#odd).

### `finite?`

```scheme
(finite? x)
```

`finite?` returns `#t` when the real number `x` is neither an infinity nor a NaN.

Returns `#t` or `#f`.

```scheme
(finite? 1e308)                      ; => #t
(finite? (/ 1.0 0.0))                  ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`infinite?`](#infinite), [`nan?`](#nan).

### `infinite?`

```scheme
(infinite? x)
```

`infinite?` returns `#t` when `x` is `+inf.0` or `-inf.0`.

Returns `#t` or `#f`.

```scheme
(infinite? -inf.0)                   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`finite?`](#finite), [`nan?`](#nan).

### `nan?`

```scheme
(nan? x)
```

`nan?` returns `#t` when `x` is a NaN, the flonum that stands for an undefined result.

Returns `#t` or `#f`.

```scheme
(nan? (/ 0.0 0.0))                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`finite?`](#finite).

### `max`

```scheme
(max x1 x2 ...)
```

`max` returns the largest of its real arguments. When any argument is inexact, the result is inexact.

Returns a real number.

```scheme
(max 1 5 3)                          ; => 5
(max 1 2.0)                          ; => 2.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`min`](#min).

### `min`

```scheme
(min x1 x2 ...)
```

`min` returns the smallest of its real arguments. When any argument is inexact, the result is inexact.

Returns a real number.

```scheme
(min 4 -2 7)                         ; => -2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`max`](#max).

## Arithmetic

#### `+`

```scheme
(+ z ...)
```

`+` returns the sum of its arguments. With none it returns `0`. Exact arguments give an exact result of any size, so integers never overflow.

Returns a number.

```scheme
(+ 1 2 3)                            ; => 6
(+ 1/2 0.5)                          ; => 1.0
(+ (expt 2 62) (expt 2 62))          ; => 9223372036854775808
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`-`](#-), [`*`](#-6), [`fx+`](02-fixnums-and-flonums.md#fx-10), [`fl+`](02-fixnums-and-flonums.md#fl-10).

### `-`

```scheme
(- z)
(- z1 z2 ...)
```

With one argument, `-` returns its negation. With more, it subtracts the rest from the first, from left to right.

Returns a number.

```scheme
(- 5)                                ; => -5
(- 10 3 2)                           ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`+`](#-5), [`sub1`](#sub1).

#### `*`

```scheme
(* z ...)
```

`*` returns the product of its arguments. With none it returns `1`.

Returns a number.

```scheme
(* 2 3 4)                            ; => 24
(*)                                  ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`+`](#-5), [`/`](#-7), [`expt`](#expt).

#### `/`

```scheme
(/ z)
(/ z1 z2 ...)
```

With one argument, `/` returns its reciprocal. With more, it divides the first by the rest, from left to right. Dividing exact integers gives an exact ratio, not a truncated result.

Returns a number.

```scheme
(/ 7 2)                              ; => 7/2
(/ 7.0 2)                            ; => 3.5
(/ 2)                                ; => 1/2
```

Errors: Dividing an exact number by exact zero raises a condition: `Exception in /: undefined for 0`.

See also: [`quotient`](#quotient), [`div`](#div), [`*`](#-6).

### `abs`

```scheme
(abs x)
```

`abs` returns the absolute value of the real number `x`.

Returns a real number.

```scheme
(abs -7/2)                           ; => 7/2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`magnitude`](#magnitude).

### `1+`

```scheme
(1+ z)
```

`1+` returns `z` plus 1.

Returns a number.

```scheme
(1+ 41)                              ; => 42
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`add1`](#add1), [`1-`](#1-), [`-1+`](#-1).

### `add1`

```scheme
(add1 z)
```

`add1` returns `z` plus 1. It is the same as `1+`.

Returns a number.

```scheme
(map add1 '(1 2 3))                  ; => (2 3 4)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sub1`](#sub1), [`1+`](#1).

### `1-`

```scheme
(1- z)
```

`1-` returns `z` minus 1.

Returns a number.

```scheme
(1- 10)                              ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sub1`](#sub1), [`-1+`](#-1).

### `-1+`

```scheme
(-1+ z)
```

`-1+` returns `z` minus 1. It is the same as `1-`.

Returns a number.

```scheme
(-1+ 10)                             ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`1-`](#1-).

### `sub1`

```scheme
(sub1 z)
```

`sub1` returns `z` minus 1.

Returns a number.

```scheme
(sub1 0)                             ; => -1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`add1`](#add1).

## Integer division

### `div`

```scheme
(div x1 x2)
```

`div` returns the integer quotient of `x1` by `x2`, chosen so that the remainder returned by `mod` is from 0 to less than `|x2|`. For a positive divisor it rounds down.

Returns a real number.

```scheme
(div 17 5)                           ; => 3
(div -17 5)                          ; => -4
```

Errors: A divisor of zero raises a condition of type `&assertion`.

See also: [`mod`](#mod), [`div0`](#div0), [`quotient`](#quotient).

### `mod`

```scheme
(mod x1 x2)
```

`mod` returns the remainder that corresponds to `div`, which is a number from 0 up to, but not including, `|x2|`.

Returns a real number.

```scheme
(mod -17 5)                          ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div`](#div), [`modulo`](#modulo).

### `div-and-mod`

```scheme
(div-and-mod x1 x2)
```

`div-and-mod` returns two values, the integer quotient and remainder of `x1` by `x2`, as `div` and `mod` return them.

Returns two values, both real numbers.

```scheme
(div-and-mod 17 -5)                  ; returns -3 and 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div`](#div), [`mod`](#mod), [`div0-and-mod0`](#div0-and-mod0).

### `div0`

```scheme
(div0 x1 x2)
```

`div0` returns the quotient of `x1` by `x2` rounded so that the remainder returned by `mod0` lies in the range from `-|x2|/2` up to, but not including, `|x2|/2`.

Returns a real number.

```scheme
(div0 18 5)                          ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mod0`](#mod0), [`div`](#div).

### `mod0`

```scheme
(mod0 x1 x2)
```

`mod0` returns the remainder that corresponds to `div0`.

Returns a real number.

```scheme
(mod0 18 5)                          ; => -2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div0`](#div0).

### `div0-and-mod0`

```scheme
(div0-and-mod0 x1 x2)
```

`div0-and-mod0` returns two values, the quotient and remainder of `x1` by `x2`, as `div0` and `mod0` return them.

Returns two values, both real numbers.

```scheme
(div0-and-mod0 17 5)                 ; returns 3 and 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div0`](#div0), [`mod0`](#mod0).

### `quotient`

```scheme
(quotient n1 n2)
```

`quotient` returns the quotient of two integers truncated towards zero.

Returns a real number.

```scheme
(quotient -17 5)                     ; => -3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remainder`](#remainder), [`modulo`](#modulo), [`div`](#div).

### `remainder`

```scheme
(remainder n1 n2)
```

`remainder` returns the remainder of the truncated division of two integers. It has the sign of the dividend.

Returns an integer.

```scheme
(remainder -17 5)                    ; => -2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`quotient`](#quotient), [`modulo`](#modulo).

### `modulo`

```scheme
(modulo n1 n2)
```

`modulo` returns the remainder of the floored division of two integers. It has the sign of the divisor.

Returns a real number.

```scheme
(modulo -17 5)                       ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remainder`](#remainder), [`mod`](#mod).

### `gcd`

```scheme
(gcd n ...)
```

`gcd` returns the greatest common divisor of its integer arguments, which is never negative. With none it returns `0`.

Returns an integer.

```scheme
(gcd 12 18)                          ; => 6
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`lcm`](#lcm).

### `lcm`

```scheme
(lcm n ...)
```

`lcm` returns the least common multiple of its integer arguments, which is never negative. With none it returns `1`.

Returns a real number.

```scheme
(lcm 4 6)                            ; => 12
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`gcd`](#gcd).

## Fractions and rounding

### `numerator`

```scheme
(numerator q)
```

`numerator` returns the numerator of the rational number `q` in lowest terms.

Returns an integer.

```scheme
(numerator 6/4)                      ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`denominator`](#denominator).

### `denominator`

```scheme
(denominator q)
```

`denominator` returns the denominator of the rational number `q` in lowest terms. The denominator of an integer is 1.

Returns an integer.

```scheme
(denominator 6/4)                    ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`numerator`](#numerator).

### `floor`

```scheme
(floor x)
```

`floor` returns the largest integer not greater than `x`. The result is exact for an exact argument.

Returns a real number.

```scheme
(floor -2.5)                         ; => -3.0
(floor 7/2)                          ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ceiling`](#ceiling), [`round`](#round), [`truncate`](#truncate).

### `ceiling`

```scheme
(ceiling x)
```

`ceiling` returns the smallest integer not less than `x`.

Returns a real number.

```scheme
(ceiling 2.1)                        ; => 3.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`floor`](#floor).

### `truncate`

```scheme
(truncate x)
```

`truncate` returns the integer nearest to `x` whose absolute value is not greater than that of `x`. It discards the fraction.

Returns a real number.

```scheme
(truncate -2.7)                      ; => -2.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`floor`](#floor), [`round`](#round).

### `round`

```scheme
(round x)
```

`round` returns the integer nearest to `x`. A value exactly halfway between two integers rounds to the even one.

Returns a real number.

```scheme
(round 2.5)                          ; => 2.0
(round 7/2)                          ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`floor`](#floor), [`truncate`](#truncate).

### `rationalize`

```scheme
(rationalize x1 x2)
```

`rationalize` returns the simplest rational number that differs from `x1` by no more than `x2`. The simplest rational has the smallest denominator.

Returns a real number.

```scheme
(rationalize 3/10 1/10)              ; => 1/3
(rationalize .3 1/10)                ; => 0.3333333333333333
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact`](#exact-1).

## Powers, roots and logarithms

### `exp`

```scheme
(exp z)
```

`exp` returns e raised to the power `z`.

Returns a number.

```scheme
(exp 1)                              ; => 2.718281828459045
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`log`](#log), [`expt`](#expt).

### `log`

```scheme
(log z)
(log z base)
```

With one argument, `log` returns the natural logarithm of `z`. With two, it returns the logarithm of `z` to the base `base`. The logarithm of a negative real is complex.

Returns a number.

```scheme
(log 100 10)                         ; => 2.0
(log -1)                             ; => 0.0+3.141592653589793i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exp`](#exp).

### `expt`

```scheme
(expt z1 z2)
```

`expt` returns `z1` raised to the power `z2`. An exact base raised to an exact integer power gives an exact result.

Returns a number.

```scheme
(expt 2 10)                          ; => 1024
(expt 2 0.5)                         ; => 1.4142135623730951
(expt 2/3 2)                         ; => 4/9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exp`](#exp), [`expt-mod`](#expt-mod), [`sqrt`](#sqrt).

### `expt-mod`

```scheme
(expt-mod n1 n2 n3)
```

`expt-mod` returns `n1` raised to the power `n2`, modulo `n3`, computed without creating the large intermediate number. `n2` must be non-negative.

Returns an exact integer.

```scheme
(expt-mod 7 1000 13)                 ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expt`](#expt), [`modulo`](#modulo).

### `sqrt`

```scheme
(sqrt z)
```

`sqrt` returns the principal square root of `z`. The square root of an exact perfect square, or of an exact ratio of squares, is exact. The square root of a negative number is imaginary.

Returns a number.

```scheme
(sqrt 16)                            ; => 4
(sqrt 2)                             ; => 1.4142135623730951
(sqrt -4)                            ; => 0+2i, written as `write` writes it
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact-integer-sqrt`](#exact-integer-sqrt), [`isqrt`](#isqrt), [`expt`](#expt).

### `exact-integer-sqrt`

```scheme
(exact-integer-sqrt int)
```

`exact-integer-sqrt` returns two values for a non-negative exact integer `n`: the largest integer `s` with `s*s` not more than `n`, and the remainder `n - s*s`.

Returns two values, both exact integers.

```scheme
(exact-integer-sqrt 17)              ; returns 4 and 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`isqrt`](#isqrt), [`sqrt`](#sqrt).

### `isqrt`

```scheme
(isqrt n)
```

`isqrt` returns the largest exact integer whose square is not greater than the non-negative integer `n`.

Returns an integer.

```scheme
(isqrt 99)                           ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact-integer-sqrt`](#exact-integer-sqrt).

## Trigonometric and hyperbolic functions

### `sin`

```scheme
(sin z)
```

`sin` returns the sine of `z`, an angle in radians.

Returns a number.

```scheme
(sin 0.0)                            ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cos`](#cos), [`tan`](#tan), [`asin`](#asin).

### `cos`

```scheme
(cos z)
```

`cos` returns the cosine of `z`, an angle in radians.

Returns a number.

```scheme
(cos 0.0)                            ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sin`](#sin).

### `tan`

```scheme
(tan z)
```

`tan` returns the tangent of `z`, an angle in radians.

Returns a number.

```scheme
(tan 0.5)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`atan`](#atan).

### `asin`

```scheme
(asin z)
```

`asin` returns the arcsine of `z`, in radians.

Returns a number.

```scheme
(asin 1)                             ; => 1.5707963267948966
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sin`](#sin), [`acos`](#acos).

### `acos`

```scheme
(acos z)
```

`acos` returns the arccosine of `z`, in radians.

Returns a number.

```scheme
(acos 1.0)                           ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cos`](#cos), [`asin`](#asin).

### `atan`

```scheme
(atan z)
(atan y x)
```

With one argument, `atan` returns the arctangent of `z`. With two reals, it returns the angle of the point (`x`, `y`), from -pi to pi, which takes the signs of both into account.

Returns a number.

```scheme
(atan 1 -1)                          ; => 2.356194490192345
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`tan`](#tan), [`angle`](#angle).

### `sinh`

```scheme
(sinh z)
```

`sinh` returns the hyperbolic sine of `z`.

Returns a number.

```scheme
(sinh 0.0)                           ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cosh`](#cosh), [`tanh`](#tanh), [`asinh`](#asinh).

### `cosh`

```scheme
(cosh z)
```

`cosh` returns the hyperbolic cosine of `z`.

Returns a number.

```scheme
(cosh 0.0)                           ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sinh`](#sinh).

### `tanh`

```scheme
(tanh z)
```

`tanh` returns the hyperbolic tangent of `z`.

Returns a number.

```scheme
(tanh 0.0)                           ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sinh`](#sinh), [`atanh`](#atanh).

### `asinh`

```scheme
(asinh z)
```

`asinh` returns the inverse hyperbolic sine of `z`.

Returns a number.

```scheme
(asinh 0.0)                          ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sinh`](#sinh).

### `acosh`

```scheme
(acosh z)
```

`acosh` returns the inverse hyperbolic cosine of `z`.

Returns a number.

```scheme
(acosh 1.0)                          ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cosh`](#cosh).

### `atanh`

```scheme
(atanh z)
```

`atanh` returns the inverse hyperbolic tangent of `z`.

Returns a number.

```scheme
(atanh 0.0)                          ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`tanh`](#tanh).

## Complex numbers

### `make-rectangular`

```scheme
(make-rectangular x1 x2)
```

`make-rectangular` returns the complex number with real part `x1` and imaginary part `x2`.

Returns a number.

```scheme
(make-rectangular 1 2)               ; => 1+2i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-polar`](#make-polar), [`real-part`](#real-part).

### `make-polar`

```scheme
(make-polar x1 x2)
```

`make-polar` returns the complex number with magnitude `x1` and angle `x2`, in radians.

Returns a number.

```scheme
(make-polar 2.0 (/ 3.141592653589793 2))   ; about 0.0+2.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-rectangular`](#make-rectangular), [`magnitude`](#magnitude), [`angle`](#angle).

### `real-part`

```scheme
(real-part z)
```

`real-part` returns the real part of `z`.

Returns a real number.

```scheme
(real-part 3+4i)                     ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`imag-part`](#imag-part).

### `imag-part`

```scheme
(imag-part z)
```

`imag-part` returns the imaginary part of `z`, which is `0` for a real number.

Returns a real number.

```scheme
(imag-part 3+4i)                     ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`real-part`](#real-part).

### `magnitude`

```scheme
(magnitude z)
```

`magnitude` returns the magnitude of `z`, which is its distance from zero.

Returns a real number.

```scheme
(magnitude 3+4i)                     ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`angle`](#angle), [`abs`](#abs), [`magnitude-squared`](#magnitude-squared).

### `magnitude-squared`

```scheme
(magnitude-squared z)
```

`magnitude-squared` returns the square of the magnitude of `z`, without taking a square root.

Returns a number.

```scheme
(magnitude-squared 3+4i)             ; => 25
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`magnitude`](#magnitude).

### `angle`

```scheme
(angle z)
```

`angle` returns the angle of `z`, in radians, from -pi to pi.

Returns a real number.

```scheme
(angle +i)                           ; => 1.5707963267948966
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`magnitude`](#magnitude), [`make-polar`](#make-polar).

### `conjugate`

```scheme
(conjugate z)
```

`conjugate` returns the complex conjugate of `z`, which is the number with the sign of its imaginary part reversed.

Returns a number.

```scheme
(conjugate 3+4i)                     ; => 3-4i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`imag-part`](#imag-part).

## Number to text and back

### `number->string`

```scheme
(number->string z)
(number->string z radix)
(number->string z radix precision)
```

`number->string` returns the external representation of `z` as a string. `radix` is 2, 8, 10 or 16 for inexact numbers, and any base from 2 to 36 for exact ones. The default is 10. The third argument is accepted for compatibility and does not change the result.

Returns a string.

```scheme
(number->string 255 16)              ; => "FF"
(number->string 1/3 2)               ; => "1/11"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string->number`](#string-number), [`print-radix`](10-reading-and-writing.md#print-radix).

### `string->number`

```scheme
(string->number string)
(string->number string radix)
```

`string->number` reads a number from `string`, in `radix` (default 10) unless the string has a prefix such as `#x`. It returns `#f` when the string is not a valid number.

Returns a number, or `#f`.

```scheme
(string->number "1e3")               ; => 1000.0
(string->number "ff" 16)             ; => 255
(string->number "twelve")            ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`number->string`](#number-string).

## Bitwise operations

Exact integers can be treated as bit strings in two's complement, infinitely extended to the left. The R6RS names start with `bitwise-`, and Chez Scheme's older names start with `log`.

### `bitwise-not`

```scheme
(bitwise-not int)
```

`bitwise-not` returns the bitwise complement of the exact integer `int`.

Returns an exact integer.

```scheme
(bitwise-not 5)                      ; => -6
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`lognot`](#lognot).

### `bitwise-and`

```scheme
(bitwise-and int ...)
```

`bitwise-and` returns the bitwise AND of its exact integer arguments. With none it returns `-1`.

Returns an exact integer.

```scheme
(bitwise-and #b1100 #b1010)          ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logand`](#logand), [`bitwise-ior`](#bitwise-ior).

### `bitwise-ior`

```scheme
(bitwise-ior int ...)
```

`bitwise-ior` returns the bitwise inclusive OR of its exact integer arguments. With none it returns `0`.

Returns an exact integer.

```scheme
(bitwise-ior 1 4)                    ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logior`](#logior).

### `bitwise-xor`

```scheme
(bitwise-xor int ...)
```

`bitwise-xor` returns the bitwise exclusive OR of its exact integer arguments. With none it returns `0`.

Returns an exact integer.

```scheme
(bitwise-xor 5 1)                    ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logxor`](#logxor).

### `bitwise-if`

```scheme
(bitwise-if mask int1 int2)
```

`bitwise-if` merges two integers under a mask. Each result bit comes from `int1` where `mask` has a 1, and from `int2` where it has a 0.

Returns an exact integer.

```scheme
(bitwise-if #b1100 #b1010 #b0101)    ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-and`](#bitwise-and).

### `bitwise-bit-count`

```scheme
(bitwise-bit-count int)
```

`bitwise-bit-count` returns the number of 1 bits in a non-negative integer. For a negative integer it returns minus one minus the number of 0 bits.

Returns an exact integer.

```scheme
(bitwise-bit-count 7)                ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpopcount`](02-fixnums-and-flonums.md#fxpopcount).

### `bitwise-length`

```scheme
(bitwise-length int)
```

`bitwise-length` returns the number of bits needed to represent `int`, without a sign bit.

Returns a non-negative exact integer.

```scheme
(bitwise-length 8)                   ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`integer-length`](#integer-length).

### `bitwise-first-bit-set`

```scheme
(bitwise-first-bit-set int)
```

`bitwise-first-bit-set` returns the index of the lowest 1 bit of `int`, or -1 when `int` is 0.

Returns an exact integer.

```scheme
(bitwise-first-bit-set 12)           ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-bit-set?`](#bitwise-bit-set).

### `bitwise-bit-set?`

```scheme
(bitwise-bit-set? int index)
```

`bitwise-bit-set?` returns `#t` when bit `index` of `int` is 1.

Returns `#t` or `#f`.

```scheme
(bitwise-bit-set? 5 0)               ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logbit?`](#logbit).

### `bitwise-copy-bit`

```scheme
(bitwise-copy-bit int index bit)
```

`bitwise-copy-bit` returns `int` with bit `index` replaced by `bit`, which is 0 or 1.

Returns an exact integer.

```scheme
(bitwise-copy-bit 0 3 1)             ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-copy-bit-field`](#bitwise-copy-bit-field).

### `bitwise-bit-field`

```scheme
(bitwise-bit-field int start end)
```

`bitwise-bit-field` returns the bits of `int` from `start` up to, but not including, `end`, shifted down to bit 0.

Returns a non-negative exact integer.

```scheme
(bitwise-bit-field #b110110 1 4)     ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-copy-bit-field`](#bitwise-copy-bit-field).

### `bitwise-copy-bit-field`

```scheme
(bitwise-copy-bit-field int start end from)
```

`bitwise-copy-bit-field` returns `int` with the bits from `start` up to `end` replaced by the low bits of `from`.

Returns an exact integer.

```scheme
(bitwise-copy-bit-field 0 4 8 #b1111)   ; => 240
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-bit-field`](#bitwise-bit-field).

### `bitwise-arithmetic-shift`

```scheme
(bitwise-arithmetic-shift int count)
```

`bitwise-arithmetic-shift` shifts `int` left by `count` bits, or right when `count` is negative, rounding towards minus infinity.

Returns an exact integer.

```scheme
(bitwise-arithmetic-shift 3 4)       ; => 48
(bitwise-arithmetic-shift -9 -1)     ; => -5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ash`](#ash).

### `bitwise-arithmetic-shift-left`

```scheme
(bitwise-arithmetic-shift-left int count)
```

`bitwise-arithmetic-shift-left` shifts `int` left by the non-negative `count`.

Returns an exact integer.

```scheme
(bitwise-arithmetic-shift-left 1 8)  ; => 256
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-arithmetic-shift`](#bitwise-arithmetic-shift).

### `bitwise-arithmetic-shift-right`

```scheme
(bitwise-arithmetic-shift-right int count)
```

`bitwise-arithmetic-shift-right` shifts `int` right by the non-negative `count`, keeping the sign.

Returns an exact integer.

```scheme
(bitwise-arithmetic-shift-right 256 4)   ; => 16
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-arithmetic-shift`](#bitwise-arithmetic-shift).

### `bitwise-rotate-bit-field`

```scheme
(bitwise-rotate-bit-field int start end count)
```

`bitwise-rotate-bit-field` rotates the bits of `int` from `start` up to `end` left by `count` places within that field.

Returns an exact integer.

```scheme
(bitwise-rotate-bit-field #b0110 0 4 1)   ; => 12
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-reverse-bit-field`](#bitwise-reverse-bit-field).

### `bitwise-reverse-bit-field`

```scheme
(bitwise-reverse-bit-field int start end)
```

`bitwise-reverse-bit-field` reverses the order of the bits of `int` from `start` up to `end`.

Returns an exact integer.

```scheme
(bitwise-reverse-bit-field #b0011 0 4)   ; => 12
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-rotate-bit-field`](#bitwise-rotate-bit-field).

### `logand`

```scheme
(logand int ...)
```

`logand` returns the bitwise AND of its exact integer arguments, which are treated as infinite two's-complement bit strings. With none it returns `-1`.

Returns an exact integer.

```scheme
(logand 12 10)                       ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logior`](#logior), [`logxor`](#logxor), [`bitwise-and`](#bitwise-and).

### `logior`

```scheme
(logior int ...)
```

`logior` returns the bitwise inclusive OR of its exact integer arguments. With none it returns `0`.

Returns an exact integer.

```scheme
(logior 12 10)                       ; => 14
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logand`](#logand), [`logor`](#logor).

### `logor`

```scheme
(logor int ...)
```

`logor` is another name for `logior`.

Returns an exact integer.

```scheme
(logor 1 2 4)                        ; => 7
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logior`](#logior).

### `logxor`

```scheme
(logxor int ...)
```

`logxor` returns the bitwise exclusive OR of its exact integer arguments. With none it returns `0`.

Returns an exact integer.

```scheme
(logxor 12 10)                       ; => 6
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logand`](#logand).

### `lognot`

```scheme
(lognot int)
```

`lognot` returns the bitwise complement of the exact integer `int`, which is `-1 - int`.

Returns an exact integer.

```scheme
(lognot 0)                           ; => -1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logand`](#logand).

### `logtest`

```scheme
(logtest int1 int2)
```

`logtest` returns `#t` when the two exact integers have at least one 1 bit in common.

Returns `#t` or `#f`.

```scheme
(logtest 12 3)                       ; => #f
(logtest 12 4)                       ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logand`](#logand).

### `logbit?`

```scheme
(logbit? index int)
```

`logbit?` returns `#t` when bit `index` of the exact integer `int` is 1. Bit 0 is the least significant.

Returns `#t` or `#f`.

```scheme
(logbit? 2 5)                        ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logbit0`](#logbit0), [`logbit1`](#logbit1).

### `logbit0`

```scheme
(logbit0 index int)
```

`logbit0` returns `int` with bit `index` cleared.

Returns an exact integer.

```scheme
(logbit0 0 7)                        ; => 6
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logbit1`](#logbit1), [`logbit?`](#logbit).

### `logbit1`

```scheme
(logbit1 index int)
```

`logbit1` returns `int` with bit `index` set.

Returns an exact integer.

```scheme
(logbit1 3 0)                        ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logbit0`](#logbit0).

### `ash`

```scheme
(ash int count)
```

`ash` shifts the exact integer `int` left by `count` bits when `count` is positive, and right, keeping the sign, when it is negative.

Returns an exact integer.

```scheme
(ash 1 10)                           ; => 1024
(ash -16 -2)                         ; => -4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-arithmetic-shift`](#bitwise-arithmetic-shift), [`fxsll`](02-fixnums-and-flonums.md#fxsll).

### `integer-length`

```scheme
(integer-length int)
```

`integer-length` returns the number of bits needed to represent the exact integer `int`, not counting a sign bit.

Returns a non-negative exact integer.

```scheme
(integer-length 255)                 ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-length`](#bitwise-length).

## Random numbers

### `random`

```scheme
(random limit)
```

`random` returns a pseudo-random number from 0 up to, but not including, `limit`. An exact positive integer limit gives an exact integer, and an inexact positive real gives a flonum. The sequence comes from the generator seeded by `random-seed`.

Returns a number.

```scheme
(random 6)                           ; => an integer from 0 to 5
(random 1.0)                         ; => a flonum below 1.0
```

Errors: A limit that is not positive raises a condition: `Exception in random: invalid argument 0`.

See also: [`random-seed`](#random-seed), [`make-pseudo-random-generator`](#make-pseudo-random-generator).

### `random-seed`

```scheme
(random-seed)
(random-seed n)
```

`random-seed` is a parameter. It sets the seed of the generator that `random` uses, a 32-bit integer from 1 to 4294967295. Setting the same seed gives the same sequence again.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(random-seed 12345)
(random 100)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`random`](#random).

### `make-pseudo-random-generator`

```scheme
(make-pseudo-random-generator)
```

`make-pseudo-random-generator` creates a new pseudo-random generator, separate from the one `random` uses. Its state starts from a fixed seed.

Returns a pseudo-random generator.

```scheme
(define g (make-pseudo-random-generator))
(pseudo-random-generator-next! g 10)
```

See also: [`pseudo-random-generator-next!`](#pseudo-random-generator-next), [`pseudo-random-generator-seed!`](#pseudo-random-generator-seed).

### `pseudo-random-generator?`

```scheme
(pseudo-random-generator? obj)
```

`pseudo-random-generator?` returns `#t` when `obj` is a pseudo-random generator.

Returns `#t` or `#f`.

```scheme
(pseudo-random-generator? (make-pseudo-random-generator))   ; => #t
```

See also: [`make-pseudo-random-generator`](#make-pseudo-random-generator).

### `pseudo-random-generator-next!`

```scheme
(pseudo-random-generator-next! prng)
(pseudo-random-generator-next! prng limit)
```

`pseudo-random-generator-next!` advances the generator and returns its next number. With no limit it returns a flonum from 0.0 up to 1.0. With an exact positive integer `limit`, it returns an integer below the limit.

Returns a number.

```scheme
(define g (make-pseudo-random-generator))
(pseudo-random-generator-next! g 100)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-pseudo-random-generator`](#make-pseudo-random-generator), [`random`](#random).

### `pseudo-random-generator-seed!`

```scheme
(pseudo-random-generator-seed! prng n)
```

`pseudo-random-generator-seed!` sets the state of a generator from the non-negative integer `n`.

Returns an unspecified value.

```scheme
(define g (make-pseudo-random-generator))
(pseudo-random-generator-seed! g 2026)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pseudo-random-generator-next!`](#pseudo-random-generator-next).

### `pseudo-random-generator->vector`

```scheme
(pseudo-random-generator->vector prng)
```

`pseudo-random-generator->vector` returns the state of a generator as a vector, which `vector->pseudo-random-generator` can convert back into a generator.

Returns a vector.

```scheme
(pseudo-random-generator->vector (make-pseudo-random-generator))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector->pseudo-random-generator`](#vector-pseudo-random-generator).

### `vector->pseudo-random-generator`

```scheme
(vector->pseudo-random-generator vector)
```

`vector->pseudo-random-generator` creates a generator from a state vector returned by `pseudo-random-generator->vector`.

Returns a pseudo-random generator.

```scheme
(define g (make-pseudo-random-generator))
(define g2 (vector->pseudo-random-generator (pseudo-random-generator->vector g)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`pseudo-random-generator->vector`](#pseudo-random-generator-vector).

### `vector->pseudo-random-generator!`

```scheme
(vector->pseudo-random-generator! prng vector)
```

`vector->pseudo-random-generator!` sets the state of an existing generator from a state vector.

Returns an unspecified value.

```scheme
(vector->pseudo-random-generator! g saved-state)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector->pseudo-random-generator`](#vector-pseudo-random-generator).

## Floating-point representation

### `decode-float`

```scheme
(decode-float fl)
```

`decode-float` returns a vector of three exact integers for a flonum: the mantissa, the exponent and the sign (1 or -1), such that the flonum is sign times mantissa times 2 to the exponent.

Returns a vector.

```scheme
(decode-float 1.5)                   ; => #(6755399441055744 -52 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exact`](#exact-1).

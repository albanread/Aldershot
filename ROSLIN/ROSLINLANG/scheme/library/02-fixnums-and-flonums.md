# Fixnums and flonums

A fixnum is an exact integer small enough to fit in a machine word with a few tag bits. On ROSLIN's 64-bit machines a fixnum has 61 bits, from -1152921504606846976 to 1152921504606846975. A flonum is an IEEE 754 double-precision number. The procedures in this chapter work only on fixnums, or only on flonums. Because they do not need to check for other kinds of number, the compiler makes them faster than the generic ones in [Numbers](01-numbers.md).

The `fx` procedures raise a condition when a result does not fit in a fixnum, except those whose names end in `/wraparound`, which wrap round as machine arithmetic does. The `fl` procedures follow IEEE rules, so dividing by zero gives an infinity or a NaN, not an error.

## Fixnum range

### `fixnum?`

```scheme
(fixnum? obj)
```

`fixnum?` returns `#t` when `obj` is a fixnum, that is, an exact integer small enough to be held directly in a machine word. On ROSLIN's 64-bit machines a fixnum has 61 bits, from -1152921504606846976 to 1152921504606846975.

Returns `#t` or `#f`.

```scheme
(fixnum? 1000)                       ; => #t
(fixnum? (expt 2 61))                ; => #f
```

See also: [`fixnum-width`](#fixnum-width), [`most-positive-fixnum`](#most-positive-fixnum), [`bignum?`](01-numbers.md#bignum).

### `fixnum-width`

```scheme
(fixnum-width)
```

`fixnum-width` returns the number of bits in a fixnum, including the sign bit. On ROSLIN this is 61.

Returns a fixnum.

```scheme
(fixnum-width)                       ; => 61
```

See also: [`greatest-fixnum`](#greatest-fixnum).

### `greatest-fixnum`

```scheme
(greatest-fixnum)
```

`greatest-fixnum` returns the largest fixnum, 1152921504606846975.

Returns a fixnum.

```scheme
(greatest-fixnum)                    ; => 1152921504606846975
```

See also: [`least-fixnum`](#least-fixnum), [`most-positive-fixnum`](#most-positive-fixnum).

### `least-fixnum`

```scheme
(least-fixnum)
```

`least-fixnum` returns the smallest fixnum, -1152921504606846976.

Returns a fixnum.

```scheme
(least-fixnum)                       ; => -1152921504606846976
```

See also: [`greatest-fixnum`](#greatest-fixnum).

### `most-positive-fixnum`

```scheme
(most-positive-fixnum)
```

`most-positive-fixnum` is Chez Scheme's name for `greatest-fixnum`.

Returns a positive fixnum.

```scheme
(most-positive-fixnum)               ; => 1152921504606846975
```

See also: [`greatest-fixnum`](#greatest-fixnum).

### `most-negative-fixnum`

```scheme
(most-negative-fixnum)
```

`most-negative-fixnum` is Chez Scheme's name for `least-fixnum`.

Returns a negative fixnum.

```scheme
(most-negative-fixnum)               ; => -1152921504606846976
```

See also: [`least-fixnum`](#least-fixnum).

## Fixnum comparison

### `fx=?`

```scheme
(fx=? fx1 fx2 ...)
```

`fx=?` returns `#t` when its arguments, all fixnums, are all equal, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(fx=? 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<?`](#fx-1), [`fx<=?`](#fx-2), [`fx>?`](#fx-3), [`fx>=?`](#fx-4).

### `fx<?`

```scheme
(fx<? fx1 fx2 ...)
```

`fx<?` returns `#t` when its arguments, all fixnums, are strictly increasing, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(fx<? 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<=?`](#fx-2), [`fx=?`](#fx), [`fx>?`](#fx-3), [`fx>=?`](#fx-4).

### `fx<=?`

```scheme
(fx<=? fx1 fx2 ...)
```

`fx<=?` returns `#t` when its arguments, all fixnums, are non-decreasing, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(fx<=? 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<?`](#fx-1), [`fx=?`](#fx), [`fx>?`](#fx-3), [`fx>=?`](#fx-4).

### `fx>?`

```scheme
(fx>? fx1 fx2 ...)
```

`fx>?` returns `#t` when its arguments, all fixnums, are strictly decreasing, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(fx>? 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<?`](#fx-1), [`fx<=?`](#fx-2), [`fx=?`](#fx), [`fx>=?`](#fx-4).

### `fx>=?`

```scheme
(fx>=? fx1 fx2 ...)
```

`fx>=?` returns `#t` when its arguments, all fixnums, are non-increasing, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(fx>=? 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<?`](#fx-1), [`fx<=?`](#fx-2), [`fx=?`](#fx), [`fx>?`](#fx-3).

### `fx=`

```scheme
(fx= fx1 fx2 ...)
```

`fx=` returns `#t` when its arguments, all fixnums, are all equal, and `#f` otherwise.

This is Chez Scheme's name. The R6RS name is `fx=?`, which needs at least two arguments.

Returns `#t` or `#f`.

```scheme
(fx= 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<`](#fx-6), [`fx<=`](#fx-7), [`fx>`](#fx-8), [`fx>=`](#fx-9).

### `fx<`

```scheme
(fx< fx1 fx2 ...)
```

`fx<` returns `#t` when its arguments, all fixnums, are strictly increasing, and `#f` otherwise.

This is Chez Scheme's name. The R6RS name is `fx<?`, which needs at least two arguments.

Returns `#t` or `#f`.

```scheme
(fx< 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<=`](#fx-7), [`fx=`](#fx-5), [`fx>`](#fx-8), [`fx>=`](#fx-9).

### `fx<=`

```scheme
(fx<= fx1 fx2 ...)
```

`fx<=` returns `#t` when its arguments, all fixnums, are non-decreasing, and `#f` otherwise.

This is Chez Scheme's name. The R6RS name is `fx<=?`, which needs at least two arguments.

Returns `#t` or `#f`.

```scheme
(fx<= 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<`](#fx-6), [`fx=`](#fx-5), [`fx>`](#fx-8), [`fx>=`](#fx-9).

### `fx>`

```scheme
(fx> fx1 fx2 ...)
```

`fx>` returns `#t` when its arguments, all fixnums, are strictly decreasing, and `#f` otherwise.

This is Chez Scheme's name. The R6RS name is `fx>?`, which needs at least two arguments.

Returns `#t` or `#f`.

```scheme
(fx> 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<`](#fx-6), [`fx<=`](#fx-7), [`fx=`](#fx-5), [`fx>=`](#fx-9).

### `fx>=`

```scheme
(fx>= fx1 fx2 ...)
```

`fx>=` returns `#t` when its arguments, all fixnums, are non-increasing, and `#f` otherwise.

This is Chez Scheme's name. The R6RS name is `fx>=?`, which needs at least two arguments.

Returns `#t` or `#f`.

```scheme
(fx>= 1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx<`](#fx-6), [`fx<=`](#fx-7), [`fx=`](#fx-5), [`fx>`](#fx-8).

### `fxzero?`

```scheme
(fxzero? fx)
```

`fxzero?` returns `#t` when the fixnum is 0.

Returns `#t` or `#f`.

```scheme
(fxzero? 0)                          ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpositive?`](#fxpositive).

### `fxpositive?`

```scheme
(fxpositive? fx)
```

`fxpositive?` returns `#t` when the fixnum is greater than 0.

Returns `#t` or `#f`.

```scheme
(fxpositive? 3)                      ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxnegative?`](#fxnegative).

### `fxnegative?`

```scheme
(fxnegative? fx)
```

`fxnegative?` returns `#t` when the fixnum is less than 0.

Returns `#t` or `#f`.

```scheme
(fxnegative? -3)                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpositive?`](#fxpositive).

### `fxnonnegative?`

```scheme
(fxnonnegative? fx)
```

`fxnonnegative?` returns `#t` when the fixnum is 0 or more.

Returns `#t` or `#f`.

```scheme
(fxnonnegative? 0)                   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxnonpositive?`](#fxnonpositive).

### `fxnonpositive?`

```scheme
(fxnonpositive? fx)
```

`fxnonpositive?` returns `#t` when the fixnum is 0 or less.

Returns `#t` or `#f`.

```scheme
(fxnonpositive? 0)                   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxnonnegative?`](#fxnonnegative).

### `fxeven?`

```scheme
(fxeven? fx)
```

`fxeven?` returns `#t` when the fixnum is even.

Returns `#t` or `#f`.

```scheme
(fxeven? 4)                          ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxodd?`](#fxodd).

### `fxodd?`

```scheme
(fxodd? fx)
```

`fxodd?` returns `#t` when the fixnum is odd.

Returns `#t` or `#f`.

```scheme
(fxodd? 4)                           ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxeven?`](#fxeven).

### `fxmax`

```scheme
(fxmax fx1 fx2 ...)
```

`fxmax` returns the largest of its fixnum arguments.

Returns a fixnum.

```scheme
(fxmax 3 9 4)                        ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxmin`](#fxmin), [`max`](01-numbers.md#max).

### `fxmin`

```scheme
(fxmin fx1 fx2 ...)
```

`fxmin` returns the smallest of its fixnum arguments.

Returns a fixnum.

```scheme
(fxmin 3 9 4)                        ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxmax`](#fxmax).

## Fixnum arithmetic

### `fx+`

```scheme
(fx+ fx ...)
```

`fx+` returns the sum of its fixnum arguments. The result must also be a fixnum. In Chez Scheme it takes any number of arguments, but R6RS takes exactly two.

Returns a fixnum.

```scheme
(fx+ 1 2 3)                          ; => 6
```

Errors: A result that is not a fixnum raises a condition of type `&implementation-restriction`, with a message such as `fixnum overflow with arguments 1152921504606846975 and 1`.

See also: [`fx+/wraparound`](#fxwraparound), [`+`](01-numbers.md#-5), [`fx-`](#fx-).

### `fx-`

```scheme
(fx- fx)
(fx- fx1 fx2 ...)
```

`fx-` negates one fixnum, or subtracts the rest from the first. The result must be a fixnum.

Returns a fixnum.

```scheme
(fx- 10 4)                           ; => 6
```

Errors: A result that is not a fixnum raises a condition of type `&implementation-restriction`.

See also: [`fx+`](#fx-10), [`fx-/wraparound`](#fx-wraparound).

### `fx*`

```scheme
(fx* fx ...)
```

`fx*` returns the product of its fixnum arguments. The result must be a fixnum.

Returns a fixnum.

```scheme
(fx* 6 7)                            ; => 42
```

Errors: A result that is not a fixnum raises a condition of type `&implementation-restriction`.

See also: [`fx*/wraparound`](#fxwraparound-1), [`*`](01-numbers.md#-6).

### `fx/`

```scheme
(fx/ fx1 fx2 ...)
```

`fx/` is Chez Scheme's name for truncating fixnum division, the same as `fxquotient`.

Returns a fixnum.

```scheme
(fx/ 17 5)                           ; => 3
```

Errors: Division by zero raises a condition of type `&assertion`.

See also: [`fxquotient`](#fxquotient), [`fxdiv`](#fxdiv).

### `fx1+`

```scheme
(fx1+ fx)
```

`fx1+` adds 1 to a fixnum.

Returns a fixnum.

```scheme
(fx1+ 9)                             ; => 10
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx1-`](#fx1-), [`add1`](01-numbers.md#add1).

### `fx1-`

```scheme
(fx1- fx)
```

`fx1-` subtracts 1 from a fixnum.

Returns a fixnum.

```scheme
(fx1- 9)                             ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx1+`](#fx1).

### `fxabs`

```scheme
(fxabs fx)
```

`fxabs` returns the absolute value of a fixnum.

Returns a fixnum.

```scheme
(fxabs -5)                           ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`abs`](01-numbers.md#abs).

### `fx+/wraparound`

```scheme
(fx+/wraparound fx1 fx2)
```

`fx+/wraparound` adds two fixnums and wraps the result round to the fixnum range, as machine arithmetic does, instead of raising an error.

Returns a fixnum.

```scheme
(fx+/wraparound (most-positive-fixnum) 1)   ; => -1152921504606846976
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx+`](#fx-10), [`fx-/wraparound`](#fx-wraparound).

### `fx-/wraparound`

```scheme
(fx-/wraparound fx)
(fx-/wraparound fx1 fx2)
```

`fx-/wraparound` negates one fixnum, or subtracts the second from the first, wrapping round to the fixnum range.

Returns a fixnum.

```scheme
(fx-/wraparound (most-negative-fixnum) 1)   ; => 1152921504606846975
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx-`](#fx-), [`fx+/wraparound`](#fxwraparound).

### `fx*/wraparound`

```scheme
(fx*/wraparound fx1 fx2)
```

`fx*/wraparound` multiplies two fixnums, wrapping round to the fixnum range.

Returns a fixnum.

```scheme
(fx*/wraparound (expt 2 40) (expt 2 40))   ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx*`](#fx-11).

### `fxquotient`

```scheme
(fxquotient fx1 fx2 ...)
```

`fxquotient` divides the first fixnum by the rest, truncating towards zero.

Returns a fixnum.

```scheme
(fxquotient -17 5)                   ; => -3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxremainder`](#fxremainder), [`quotient`](01-numbers.md#quotient).

### `fxremainder`

```scheme
(fxremainder fx1 fx2)
```

`fxremainder` returns the remainder of the truncated division of two fixnums.

Returns a fixnum.

```scheme
(fxremainder -17 5)                  ; => -2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxquotient`](#fxquotient), [`fxmodulo`](#fxmodulo).

### `fxmodulo`

```scheme
(fxmodulo fx1 fx2)
```

`fxmodulo` returns the remainder of the floored division of two fixnums, with the sign of the divisor.

Returns a fixnum.

```scheme
(fxmodulo -17 5)                     ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxremainder`](#fxremainder), [`modulo`](01-numbers.md#modulo).

### `fxdiv`

```scheme
(fxdiv fx1 fx2)
```

`fxdiv` returns the quotient of two fixnums as `div` defines it.

Returns a fixnum.

```scheme
(fxdiv -17 5)                        ; => -4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div`](01-numbers.md#div), [`fxmod`](#fxmod).

### `fxmod`

```scheme
(fxmod fx1 fx2)
```

`fxmod` returns the remainder of two fixnums as `mod` defines it.

Returns a fixnum.

```scheme
(fxmod -17 5)                        ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mod`](01-numbers.md#mod), [`fxdiv`](#fxdiv).

### `fxdiv-and-mod`

```scheme
(fxdiv-and-mod fx1 fx2)
```

`fxdiv-and-mod` returns two values, as `div-and-mod` does, for fixnums.

Returns two values, both fixnums.

```scheme
(fxdiv-and-mod -17 5)                ; returns -4 and 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div-and-mod`](01-numbers.md#div-and-mod).

### `fxdiv0`

```scheme
(fxdiv0 fx1 fx2)
```

`fxdiv0` returns the quotient of two fixnums as `div0` defines it.

Returns a fixnum.

```scheme
(fxdiv0 18 5)                        ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div0`](01-numbers.md#div0).

### `fxmod0`

```scheme
(fxmod0 fx1 fx2)
```

`fxmod0` returns the remainder of two fixnums as `mod0` defines it.

Returns a fixnum.

```scheme
(fxmod0 18 5)                        ; => -2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mod0`](01-numbers.md#mod0).

### `fxdiv0-and-mod0`

```scheme
(fxdiv0-and-mod0 fx1 fx2)
```

`fxdiv0-and-mod0` returns two values, as `div0-and-mod0` does, for fixnums.

Returns two values, both fixnums.

```scheme
(fxdiv0-and-mod0 18 5)               ; returns 4 and -2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div0-and-mod0`](01-numbers.md#div0-and-mod0).

### `fx+/carry`

```scheme
(fx+/carry fx1 fx2 fx3)
```

`fx+/carry` adds three fixnums and returns two values: the sum's low part, which fits in a fixnum, and the carry. It is a building block for arithmetic on numbers larger than a fixnum.

Returns two values, both fixnums.

```scheme
(fx+/carry (greatest-fixnum) 1 0)    ; returns -1152921504606846976 and 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx-/carry`](#fx-carry), [`fx*/carry`](#fxcarry-1).

### `fx-/carry`

```scheme
(fx-/carry fx1 fx2 fx3)
```

`fx-/carry` computes `fx1 - fx2 - fx3` and returns its low part and the borrow, as two fixnums.

Returns two values, both fixnums.

```scheme
(fx-/carry 0 1 0)                    ; returns -1 and 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx+/carry`](#fxcarry).

### `fx*/carry`

```scheme
(fx*/carry fx1 fx2 fx3)
```

`fx*/carry` computes `fx1 * fx2 + fx3` and returns its low part and its high part, as two fixnums.

Returns two values, both fixnums.

```scheme
(fx*/carry 3 4 1)                    ; returns 13 and 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fx+/carry`](#fxcarry).

## Fixnum bit operations

### `fxnot`

```scheme
(fxnot fx)
```

`fxnot` returns the bitwise complement of a fixnum.

Returns a fixnum.

```scheme
(fxnot 0)                            ; => -1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlognot`](#fxlognot).

### `fxand`

```scheme
(fxand fx ...)
```

`fxand` returns the bitwise AND of its fixnum arguments.

Returns a fixnum.

```scheme
(fxand 12 10)                        ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogand`](#fxlogand).

### `fxior`

```scheme
(fxior fx ...)
```

`fxior` returns the bitwise inclusive OR of its fixnum arguments.

Returns a fixnum.

```scheme
(fxior 12 10)                        ; => 14
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogior`](#fxlogior).

### `fxxor`

```scheme
(fxxor fx ...)
```

`fxxor` returns the bitwise exclusive OR of its fixnum arguments.

Returns a fixnum.

```scheme
(fxxor 12 10)                        ; => 6
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogxor`](#fxlogxor).

### `fxif`

```scheme
(fxif mask fx1 fx2)
```

`fxif` merges two fixnums under a mask, as `bitwise-if` does.

Returns a fixnum.

```scheme
(fxif 12 10 5)                       ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-if`](01-numbers.md#bitwise-if).

### `fxbit-count`

```scheme
(fxbit-count fx)
```

`fxbit-count` returns the number of 1 bits in a non-negative fixnum, as `bitwise-bit-count` does.

Returns a fixnum.

```scheme
(fxbit-count 7)                      ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpopcount`](#fxpopcount).

### `fxlength`

```scheme
(fxlength fx)
```

`fxlength` returns the number of bits needed to represent a fixnum, without a sign bit.

Returns a fixnum.

```scheme
(fxlength 255)                       ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-length`](01-numbers.md#bitwise-length).

### `fxfirst-bit-set`

```scheme
(fxfirst-bit-set fx)
```

`fxfirst-bit-set` returns the index of the lowest 1 bit of a fixnum, or -1 for 0.

Returns a fixnum.

```scheme
(fxfirst-bit-set 8)                  ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-first-bit-set`](01-numbers.md#bitwise-first-bit-set).

### `fxbit-set?`

```scheme
(fxbit-set? fx index)
```

`fxbit-set?` returns `#t` when bit `index` of the fixnum is 1.

Returns `#t` or `#f`.

```scheme
(fxbit-set? 5 2)                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogbit?`](#fxlogbit).

### `fxcopy-bit`

```scheme
(fxcopy-bit fx index bit)
```

`fxcopy-bit` returns the fixnum with bit `index` replaced by `bit`, which is 0 or 1.

Returns a fixnum.

```scheme
(fxcopy-bit 0 2 1)                   ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-copy-bit`](01-numbers.md#bitwise-copy-bit).

### `fxbit-field`

```scheme
(fxbit-field fx start end)
```

`fxbit-field` returns bits `start` up to `end` of the fixnum, shifted down to bit 0.

Returns a fixnum.

```scheme
(fxbit-field #b110110 1 4)           ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-bit-field`](01-numbers.md#bitwise-bit-field).

### `fxcopy-bit-field`

```scheme
(fxcopy-bit-field fx start end from)
```

`fxcopy-bit-field` returns the fixnum with bits `start` up to `end` replaced by the low bits of `from`.

Returns a fixnum.

```scheme
(fxcopy-bit-field 0 4 8 15)          ; => 240
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-copy-bit-field`](01-numbers.md#bitwise-copy-bit-field).

### `fxarithmetic-shift`

```scheme
(fxarithmetic-shift fx count)
```

`fxarithmetic-shift` shifts a fixnum left by `count` bits, or right when `count` is negative.

Returns a fixnum.

```scheme
(fxarithmetic-shift 1 4)             ; => 16
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-arithmetic-shift`](01-numbers.md#bitwise-arithmetic-shift), [`fxsll`](#fxsll), [`fxsra`](#fxsra).

### `fxarithmetic-shift-left`

```scheme
(fxarithmetic-shift-left fx count)
```

`fxarithmetic-shift-left` shifts a fixnum left by `count` bits. The result must be a fixnum.

Returns a fixnum.

```scheme
(fxarithmetic-shift-left 3 2)        ; => 12
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxsll`](#fxsll).

### `fxarithmetic-shift-right`

```scheme
(fxarithmetic-shift-right fx count)
```

`fxarithmetic-shift-right` shifts a fixnum right by `count` bits, keeping the sign.

Returns a fixnum.

```scheme
(fxarithmetic-shift-right -16 2)     ; => -4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxsra`](#fxsra).

### `fxrotate-bit-field`

```scheme
(fxrotate-bit-field fx start end count)
```

`fxrotate-bit-field` rotates bits `start` up to `end` of the fixnum left by `count` places.

Returns a fixnum.

```scheme
(fxrotate-bit-field 6 0 4 1)         ; => 12
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-rotate-bit-field`](01-numbers.md#bitwise-rotate-bit-field).

### `fxreverse-bit-field`

```scheme
(fxreverse-bit-field fx start end)
```

`fxreverse-bit-field` reverses the order of bits `start` up to `end` of the fixnum.

Returns a fixnum.

```scheme
(fxreverse-bit-field 3 0 4)          ; => 12
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bitwise-reverse-bit-field`](01-numbers.md#bitwise-reverse-bit-field).

### `fxsll`

```scheme
(fxsll fx count)
```

`fxsll` shifts a fixnum left by `count` bits. The result must be a fixnum.

Returns a fixnum.

```scheme
(fxsll 1 10)                         ; => 1024
```

Errors: A result that does not fit raises a condition of type `&implementation-restriction`.

See also: [`fxsra`](#fxsra), [`fxsrl`](#fxsrl), [`fxsll/wraparound`](#fxsllwraparound).

### `fxsll/wraparound`

```scheme
(fxsll/wraparound fx count)
```

`fxsll/wraparound` shifts a fixnum left by `count` bits, discarding the bits shifted out at the top.

Returns a fixnum.

```scheme
(fxsll/wraparound 1 60)              ; => -1152921504606846976
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxsll`](#fxsll).

### `fxsra`

```scheme
(fxsra fx count)
```

`fxsra` shifts a fixnum right by `count` bits, copying the sign bit into the top.

Returns a fixnum.

```scheme
(fxsra -8 1)                         ; => -4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxsrl`](#fxsrl), [`fxsll`](#fxsll).

### `fxsrl`

```scheme
(fxsrl fx count)
```

`fxsrl` shifts a fixnum right by `count` bits, filling the top with zeros. For a negative fixnum the result is a large positive one.

Returns a fixnum.

```scheme
(fxsrl 16 2)                         ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxsra`](#fxsra).

### `fxlogand`

```scheme
(fxlogand fx ...)
```

`fxlogand` returns the bitwise AND of its fixnum arguments, as `fxand` does.

Returns a fixnum.

```scheme
(fxlogand 7 12)                      ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxand`](#fxand), [`logand`](01-numbers.md#logand).

### `fxlogior`

```scheme
(fxlogior fx ...)
```

`fxlogior` returns the bitwise inclusive OR of its fixnum arguments, as `fxior` does.

Returns a fixnum.

```scheme
(fxlogior 1 2)                       ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxior`](#fxior).

### `fxlogor`

```scheme
(fxlogor fx ...)
```

`fxlogor` is another name for `fxlogior`.

Returns a fixnum.

```scheme
(fxlogor 4 1)                        ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogior`](#fxlogior).

### `fxlogxor`

```scheme
(fxlogxor fx ...)
```

`fxlogxor` returns the bitwise exclusive OR of its fixnum arguments.

Returns a fixnum.

```scheme
(fxlogxor 7 2)                       ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxxor`](#fxxor).

### `fxlognot`

```scheme
(fxlognot fx)
```

`fxlognot` returns the bitwise complement of a fixnum.

Returns a fixnum.

```scheme
(fxlognot 5)                         ; => -6
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxnot`](#fxnot).

### `fxlogtest`

```scheme
(fxlogtest fx1 fx2)
```

`fxlogtest` returns `#t` when the two fixnums share at least one 1 bit.

Returns `#t` or `#f`.

```scheme
(fxlogtest 8 7)                      ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`logtest`](01-numbers.md#logtest).

### `fxlogbit?`

```scheme
(fxlogbit? index fx)
```

`fxlogbit?` returns `#t` when bit `index` of the fixnum is 1. Note the order of the arguments, which is that of `logbit?`.

Returns `#t` or `#f`.

```scheme
(fxlogbit? 0 3)                      ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxbit-set?`](#fxbit-set), [`logbit?`](01-numbers.md#logbit).

### `fxlogbit0`

```scheme
(fxlogbit0 index fx)
```

`fxlogbit0` returns the fixnum with bit `index` cleared.

Returns a fixnum.

```scheme
(fxlogbit0 1 3)                      ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogbit1`](#fxlogbit1).

### `fxlogbit1`

```scheme
(fxlogbit1 index fx)
```

`fxlogbit1` returns the fixnum with bit `index` set.

Returns a fixnum.

```scheme
(fxlogbit1 2 0)                      ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxlogbit0`](#fxlogbit0).

### `fxpopcount`

```scheme
(fxpopcount fx)
```

`fxpopcount` returns the number of 1 bits in a non-negative fixnum.

Returns a fixnum.

```scheme
(fxpopcount 255)                     ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpopcount32`](#fxpopcount32), [`fxbit-count`](#fxbit-count).

### `fxpopcount32`

```scheme
(fxpopcount32 fx)
```

`fxpopcount32` returns the number of 1 bits in a non-negative fixnum that fits in 32 bits. It can be faster than `fxpopcount`.

Returns a fixnum.

```scheme
(fxpopcount32 #xFFFF)                ; => 16
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpopcount`](#fxpopcount).

### `fxpopcount16`

```scheme
(fxpopcount16 fx)
```

`fxpopcount16` returns the number of 1 bits in a non-negative fixnum that fits in 16 bits.

Returns a fixnum.

```scheme
(fxpopcount16 #xF0)                  ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxpopcount`](#fxpopcount).

## Conversion

### `fixnum->flonum`

```scheme
(fixnum->flonum fx)
```

`fixnum->flonum` returns the flonum nearest to the fixnum.

Returns a flonum.

```scheme
(fixnum->flonum 3)                   ; => 3.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flonum->fixnum`](#flonum-fixnum), [`real->flonum`](#real-flonum).

### `flonum->fixnum`

```scheme
(flonum->fixnum fl)
```

`flonum->fixnum` truncates a flonum to an integer and returns it as a fixnum.

Returns a fixnum.

```scheme
(flonum->fixnum 3.9)                 ; => 3
```

Errors: A flonum whose integer part is not in the fixnum range raises a condition of type `&assertion`.

See also: [`fixnum->flonum`](#fixnum-flonum).

### `real->flonum`

```scheme
(real->flonum x)
```

`real->flonum` returns the flonum nearest to the real number `x`.

Returns a flonum.

```scheme
(real->flonum 1/3)                   ; => 0.3333333333333333
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`inexact`](01-numbers.md#inexact-1), [`fixnum->flonum`](#fixnum-flonum).

## Flonum predicates

### `flonum?`

```scheme
(flonum? obj)
```

`flonum?` returns `#t` when `obj` is a flonum, that is, an inexact real number held as an IEEE 754 double.

Returns `#t` or `#f`.

```scheme
(flonum? 1.0)                        ; => #t
(flonum? 1)                          ; => #f
```

See also: [`real->flonum`](#real-flonum), [`cflonum?`](01-numbers.md#cflonum).

### `flinteger?`

```scheme
(flinteger? fl)
```

`flinteger?` returns `#t` when the flonum has no fractional part.

Returns `#t` or `#f`.

```scheme
(flinteger? 2.0)                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`integer?`](01-numbers.md#integer).

### `flzero?`

```scheme
(flzero? fl)
```

`flzero?` returns `#t` when the flonum is `0.0` or `-0.0`.

Returns `#t` or `#f`.

```scheme
(flzero? -0.0)                       ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flpositive?`](#flpositive).

### `flpositive?`

```scheme
(flpositive? fl)
```

`flpositive?` returns `#t` when the flonum is greater than zero.

Returns `#t` or `#f`.

```scheme
(flpositive? 0.5)                    ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flnegative?`](#flnegative).

### `flnegative?`

```scheme
(flnegative? fl)
```

`flnegative?` returns `#t` when the flonum is less than zero. `-0.0` is not negative.

Returns `#t` or `#f`.

```scheme
(flnegative? -0.0)                   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flpositive?`](#flpositive).

### `flnonnegative?`

```scheme
(flnonnegative? fl)
```

`flnonnegative?` returns `#t` when the flonum is zero or greater.

Returns `#t` or `#f`.

```scheme
(flnonnegative? 0.0)                 ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flnonpositive?`](#flnonpositive).

### `flnonpositive?`

```scheme
(flnonpositive? fl)
```

`flnonpositive?` returns `#t` when the flonum is zero or less.

Returns `#t` or `#f`.

```scheme
(flnonpositive? -1.0)                ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flnonnegative?`](#flnonnegative).

### `flodd?`

```scheme
(flodd? fl)
```

`flodd?` returns `#t` when an integral flonum is odd.

Returns `#t` or `#f`.

```scheme
(flodd? 3.0)                         ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fleven?`](#fleven).

### `fleven?`

```scheme
(fleven? fl)
```

`fleven?` returns `#t` when an integral flonum is even.

Returns `#t` or `#f`.

```scheme
(fleven? 4.0)                        ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flodd?`](#flodd).

### `flfinite?`

```scheme
(flfinite? fl)
```

`flfinite?` returns `#t` when the flonum is neither infinite nor a NaN.

Returns `#t` or `#f`.

```scheme
(flfinite? 1.0)                      ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`finite?`](01-numbers.md#finite).

### `flinfinite?`

```scheme
(flinfinite? fl)
```

`flinfinite?` returns `#t` when the flonum is `+inf.0` or `-inf.0`.

Returns `#t` or `#f`.

```scheme
(flinfinite? +inf.0)                 ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`infinite?`](01-numbers.md#infinite).

### `flnan?`

```scheme
(flnan? fl)
```

`flnan?` returns `#t` when the flonum is a NaN.

Returns `#t` or `#f`.

```scheme
(flnan? +nan.0)                      ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`nan?`](01-numbers.md#nan).

## Flonum comparison

### `fl=?`

```scheme
(fl=? fl1 fl2 ...)
```

`fl=?` returns `#t` when its arguments, all flonums, are all equal, and `#f` otherwise.

Any comparison with a NaN returns `#f`.

Returns `#t` or `#f`.

```scheme
(fl=? 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<?`](#fl-1), [`fl<=?`](#fl-2), [`fl>?`](#fl-3), [`fl>=?`](#fl-4).

### `fl<?`

```scheme
(fl<? fl1 fl2 ...)
```

`fl<?` returns `#t` when its arguments, all flonums, are strictly increasing, and `#f` otherwise.

Any comparison with a NaN returns `#f`.

Returns `#t` or `#f`.

```scheme
(fl<? 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<=?`](#fl-2), [`fl=?`](#fl), [`fl>?`](#fl-3), [`fl>=?`](#fl-4).

### `fl<=?`

```scheme
(fl<=? fl1 fl2 ...)
```

`fl<=?` returns `#t` when its arguments, all flonums, are non-decreasing, and `#f` otherwise.

Any comparison with a NaN returns `#f`.

Returns `#t` or `#f`.

```scheme
(fl<=? 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<?`](#fl-1), [`fl=?`](#fl), [`fl>?`](#fl-3), [`fl>=?`](#fl-4).

### `fl>?`

```scheme
(fl>? fl1 fl2 ...)
```

`fl>?` returns `#t` when its arguments, all flonums, are strictly decreasing, and `#f` otherwise.

Any comparison with a NaN returns `#f`.

Returns `#t` or `#f`.

```scheme
(fl>? 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<?`](#fl-1), [`fl<=?`](#fl-2), [`fl=?`](#fl), [`fl>=?`](#fl-4).

### `fl>=?`

```scheme
(fl>=? fl1 fl2 ...)
```

`fl>=?` returns `#t` when its arguments, all flonums, are non-increasing, and `#f` otherwise.

Any comparison with a NaN returns `#f`.

Returns `#t` or `#f`.

```scheme
(fl>=? 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<?`](#fl-1), [`fl<=?`](#fl-2), [`fl=?`](#fl), [`fl>?`](#fl-3).

### `fl=`

```scheme
(fl= fl1 fl2 ...)
```

`fl=` returns `#t` when its arguments, all flonums, are all equal, and `#f` otherwise.

This is Chez Scheme's name, which accepts one or more arguments. The R6RS name is `fl=?`.

Returns `#t` or `#f`.

```scheme
(fl= 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<`](#fl-6), [`fl<=`](#fl-7), [`fl>`](#fl-8), [`fl>=`](#fl-9).

### `fl<`

```scheme
(fl< fl1 fl2 ...)
```

`fl<` returns `#t` when its arguments, all flonums, are strictly increasing, and `#f` otherwise.

This is Chez Scheme's name, which accepts one or more arguments. The R6RS name is `fl<?`.

Returns `#t` or `#f`.

```scheme
(fl< 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<=`](#fl-7), [`fl=`](#fl-5), [`fl>`](#fl-8), [`fl>=`](#fl-9).

### `fl<=`

```scheme
(fl<= fl1 fl2 ...)
```

`fl<=` returns `#t` when its arguments, all flonums, are non-decreasing, and `#f` otherwise.

This is Chez Scheme's name, which accepts one or more arguments. The R6RS name is `fl<=?`.

Returns `#t` or `#f`.

```scheme
(fl<= 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<`](#fl-6), [`fl=`](#fl-5), [`fl>`](#fl-8), [`fl>=`](#fl-9).

### `fl>`

```scheme
(fl> fl1 fl2 ...)
```

`fl>` returns `#t` when its arguments, all flonums, are strictly decreasing, and `#f` otherwise.

This is Chez Scheme's name, which accepts one or more arguments. The R6RS name is `fl>?`.

Returns `#t` or `#f`.

```scheme
(fl> 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<`](#fl-6), [`fl<=`](#fl-7), [`fl=`](#fl-5), [`fl>=`](#fl-9).

### `fl>=`

```scheme
(fl>= fl1 fl2 ...)
```

`fl>=` returns `#t` when its arguments, all flonums, are non-increasing, and `#f` otherwise.

This is Chez Scheme's name, which accepts one or more arguments. The R6RS name is `fl>=?`.

Returns `#t` or `#f`.

```scheme
(fl>= 1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl<`](#fl-6), [`fl<=`](#fl-7), [`fl=`](#fl-5), [`fl>`](#fl-8).

### `flmax`

```scheme
(flmax fl1 fl2 ...)
```

`flmax` returns the largest of its flonum arguments.

Returns a flonum.

```scheme
(flmax 1.0 3.5)                      ; => 3.5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`max`](01-numbers.md#max).

### `flmin`

```scheme
(flmin fl1 fl2 ...)
```

`flmin` returns the smallest of its flonum arguments.

Returns a flonum.

```scheme
(flmin 1.0 3.5)                      ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`min`](01-numbers.md#min).

## Flonum arithmetic

### `fl+`

```scheme
(fl+ fl ...)
```

`fl+` returns the sum of its flonum arguments, or `0.0` with none.

Returns a flonum.

```scheme
(fl+ 0.1 0.2)                        ; => 0.30000000000000004
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`+`](01-numbers.md#-5), [`fl*`](#fl-11).

### `fl-`

```scheme
(fl- fl1 fl2 ...)
```

`fl-` negates one flonum, or subtracts the rest from the first.

Returns a flonum.

```scheme
(fl- 1.0)                            ; => -1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`-`](01-numbers.md#-).

### `fl*`

```scheme
(fl* fl ...)
```

`fl*` returns the product of its flonum arguments, or `1.0` with none.

Returns a flonum.

```scheme
(fl* 2.0 4.0)                        ; => 8.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`*`](01-numbers.md#-6).

### `fl/`

```scheme
(fl/ fl1 fl2 ...)
```

`fl/` returns the reciprocal of one flonum, or divides the first by the rest. Dividing by `0.0` gives an infinity or a NaN, not an error.

Returns a flonum.

```scheme
(fl/ 1.0 0.0)                        ; => +inf.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`/`](01-numbers.md#-7).

### `flabs`

```scheme
(flabs fl)
```

`flabs` returns the absolute value of a flonum.

Returns a flonum.

```scheme
(flabs -2.5)                         ; => 2.5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`abs`](01-numbers.md#abs).

### `fldiv`

```scheme
(fldiv fl1 fl2)
```

`fldiv` returns the quotient of two flonums as `div` defines it.

Returns a flonum.

```scheme
(fldiv -7.0 2.0)                     ; => -4.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div`](01-numbers.md#div).

### `flmod`

```scheme
(flmod fl1 fl2)
```

`flmod` returns the remainder of two flonums as `mod` defines it.

Returns a flonum.

```scheme
(flmod -7.0 2.0)                     ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mod`](01-numbers.md#mod).

### `fldiv-and-mod`

```scheme
(fldiv-and-mod fl1 fl2)
```

`fldiv-and-mod` returns the two values of `div-and-mod` for flonums.

Returns two values, both flonums.

```scheme
(fldiv-and-mod 7.0 2.0)              ; returns 3.0 and 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div-and-mod`](01-numbers.md#div-and-mod).

### `fldiv0`

```scheme
(fldiv0 fl1 fl2)
```

`fldiv0` returns the quotient of two flonums as `div0` defines it.

Returns a flonum.

```scheme
(fldiv0 7.0 2.0)                     ; => 4.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div0`](01-numbers.md#div0).

### `flmod0`

```scheme
(flmod0 fl1 fl2)
```

`flmod0` returns the remainder of two flonums as `mod0` defines it.

Returns a flonum.

```scheme
(flmod0 7.0 2.0)                     ; => -1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mod0`](01-numbers.md#mod0).

### `fldiv0-and-mod0`

```scheme
(fldiv0-and-mod0 fl1 fl2)
```

`fldiv0-and-mod0` returns the two values of `div0-and-mod0` for flonums.

Returns two values, both flonums.

```scheme
(fldiv0-and-mod0 7.0 2.0)            ; returns 4.0 and -1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`div0-and-mod0`](01-numbers.md#div0-and-mod0).

### `flnumerator`

```scheme
(flnumerator fl)
```

`flnumerator` returns the numerator of a flonum's exact value in lowest terms, as a flonum.

Returns a flonum.

```scheme
(flnumerator 0.5)                    ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`numerator`](01-numbers.md#numerator).

### `fldenominator`

```scheme
(fldenominator fl)
```

`fldenominator` returns the denominator of a flonum's exact value in lowest terms, as a flonum.

Returns a flonum.

```scheme
(fldenominator 0.5)                  ; => 2.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`denominator`](01-numbers.md#denominator).

### `flfloor`

```scheme
(flfloor fl)
```

`flfloor` rounds a flonum down to an integral flonum.

Returns a flonum.

```scheme
(flfloor -1.5)                       ; => -2.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`floor`](01-numbers.md#floor).

### `flceiling`

```scheme
(flceiling fl)
```

`flceiling` rounds a flonum up to an integral flonum.

Returns a flonum.

```scheme
(flceiling 1.2)                      ; => 2.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ceiling`](01-numbers.md#ceiling).

### `fltruncate`

```scheme
(fltruncate fl)
```

`fltruncate` discards the fractional part of a flonum.

Returns a flonum.

```scheme
(fltruncate -1.7)                    ; => -1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`truncate`](01-numbers.md#truncate).

### `flround`

```scheme
(flround fl)
```

`flround` rounds a flonum to the nearest integral flonum, rounding halves to even.

Returns a flonum.

```scheme
(flround 0.5)                        ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`round`](01-numbers.md#round).

## Flonum functions

### `flexp`

```scheme
(flexp fl)
```

`flexp` returns e raised to the power of a flonum.

Returns a flonum.

```scheme
(flexp 0.0)                          ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exp`](01-numbers.md#exp).

### `fllog`

```scheme
(fllog fl)
(fllog fl base)
```

`fllog` returns the natural logarithm of a flonum, or its logarithm to `base`. The logarithm of a negative flonum is a NaN.

Returns a flonum.

```scheme
(fllog 8.0 2.0)                      ; => 3.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`log`](01-numbers.md#log).

### `flexpt`

```scheme
(flexpt fl1 fl2)
```

`flexpt` raises the first flonum to the power of the second.

Returns a flonum.

```scheme
(flexpt 2.0 0.5)                     ; => 1.4142135623730951
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expt`](01-numbers.md#expt).

### `flsqrt`

```scheme
(flsqrt fl)
```

`flsqrt` returns the square root of a flonum. The square root of a negative flonum is a NaN.

Returns a flonum.

```scheme
(flsqrt 2.0)                         ; => 1.4142135623730951
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sqrt`](01-numbers.md#sqrt).

### `flsin`

```scheme
(flsin fl)
```

`flsin` returns the sine of a flonum angle in radians.

Returns a flonum.

```scheme
(flsin 0.0)                          ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sin`](01-numbers.md#sin).

### `flcos`

```scheme
(flcos fl)
```

`flcos` returns the cosine of a flonum angle in radians.

Returns a flonum.

```scheme
(flcos 0.0)                          ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cos`](01-numbers.md#cos).

### `fltan`

```scheme
(fltan fl)
```

`fltan` returns the tangent of a flonum angle in radians.

Returns a flonum.

```scheme
(fltan 0.0)                          ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`tan`](01-numbers.md#tan).

### `flasin`

```scheme
(flasin fl)
```

`flasin` returns the arcsine of a flonum, in radians.

Returns a flonum.

```scheme
(flasin 1.0)                         ; => 1.5707963267948966
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`asin`](01-numbers.md#asin).

### `flacos`

```scheme
(flacos fl)
```

`flacos` returns the arccosine of a flonum, in radians.

Returns a flonum.

```scheme
(flacos 1.0)                         ; => 0.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`acos`](01-numbers.md#acos).

### `flatan`

```scheme
(flatan fl)
(flatan y x)
```

`flatan` returns the arctangent of a flonum, or with two flonums the angle of the point (`x`, `y`).

Returns a flonum.

```scheme
(flatan 1.0 1.0)                     ; => 0.7853981633974483
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`atan`](01-numbers.md#atan).

## Flonum representation

### `flsingle`

```scheme
(flsingle fl)
```

`flsingle` rounds a flonum to the nearest value that an IEEE single-precision number can hold, and returns it as a flonum.

Returns a flonum.

```scheme
(flsingle 0.1)                       ; => 0.10000000149011612
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bytevector-ieee-single-set!`](07-bytevectors.md#bytevector-ieee-single-set).

### `fllp`

```scheme
(fllp fl)
```

`fllp` returns a 12-bit integer made up of a flonum's 11-bit exponent followed by the highest bit of its mantissa. The sign is ignored. It gives a quick approximation of the number's base-2 logarithm.

Returns a non-negative fixnum.

```scheme
(fllp 1.0)                           ; => 2046
(fllp 1.5)                           ; => 2047
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flbit-field`](#flbit-field).

### `flbit-field`

```scheme
(flbit-field fl start end)
```

`flbit-field` returns the bits from `start` up to `end` of a flonum's 64-bit IEEE representation, as an exact integer. Bit 0 is the least significant bit of the mantissa, and bit 63 is the sign.

Returns a non-negative exact integer.

```scheme
(flbit-field -1.0 63 64)             ; => 1
(flbit-field 1.0 52 63)              ; => 1023
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`decode-float`](01-numbers.md#decode-float).

## Inexact complex numbers

### `fl-make-rectangular`

```scheme
(fl-make-rectangular fl1 fl2)
```

`fl-make-rectangular` creates an inexact complex number from two flonums, the real and imaginary parts.

Returns an inexact complex number.

```scheme
(fl-make-rectangular 1.0 2.0)        ; => 1.0+2.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-rectangular`](01-numbers.md#make-rectangular).

### `cfl+`

```scheme
(cfl+ cfl ...)
```

`cfl+` adds flonums and inexact complex numbers.

Returns a flonum or an inexact complex number.

```scheme
(cfl+ 1.0+1.0i 2.0)                  ; => 3.0+1.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cfl*`](#cfl-1), [`fl+`](#fl-10).

### `cfl-`

```scheme
(cfl- cfl1 cfl2 ...)
```

`cfl-` negates, or subtracts, flonums and inexact complex numbers.

Returns a flonum or an inexact complex number.

```scheme
(cfl- 1.0+1.0i 1.0)                  ; => 0.0+1.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cfl+`](#cfl).

### `cfl*`

```scheme
(cfl* cfl ...)
```

`cfl*` multiplies flonums and inexact complex numbers.

Returns a flonum or an inexact complex number.

```scheme
(cfl* 0.0+1.0i 0.0+1.0i)             ; => -1.0+0.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cfl/`](#cfl-2).

### `cfl/`

```scheme
(cfl/ cfl1 cfl2 ...)
```

`cfl/` divides flonums and inexact complex numbers.

Returns a flonum or an inexact complex number.

```scheme
(cfl/ 2.0+2.0i 2.0)                  ; => 1.0+1.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cfl*`](#cfl-1).

### `cfl=`

```scheme
(cfl= cfl1 cfl2 ...)
```

`cfl=` returns `#t` when its flonum or inexact complex arguments are all equal.

Returns `#t` or `#f`.

```scheme
(cfl= 1.0+0.0i 1.0+0.0i)             ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fl=`](#fl-5).

### `cfl-real-part`

```scheme
(cfl-real-part cfl)
```

`cfl-real-part` returns the real part of a flonum or inexact complex number.

Returns a flonum.

```scheme
(cfl-real-part 3.0+4.0i)             ; => 3.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`real-part`](01-numbers.md#real-part).

### `cfl-imag-part`

```scheme
(cfl-imag-part cfl)
```

`cfl-imag-part` returns the imaginary part of a flonum or inexact complex number, which is `0.0` for a flonum.

Returns a flonum.

```scheme
(cfl-imag-part 3.0+4.0i)             ; => 4.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`imag-part`](01-numbers.md#imag-part).

### `cfl-magnitude-squared`

```scheme
(cfl-magnitude-squared cfl)
```

`cfl-magnitude-squared` returns the square of the magnitude of a flonum or inexact complex number.

Returns a flonum.

```scheme
(cfl-magnitude-squared 3.0+4.0i)     ; => 25.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`magnitude-squared`](01-numbers.md#magnitude-squared).

### `cfl-conjugate`

```scheme
(cfl-conjugate cfl)
```

`cfl-conjugate` returns the complex conjugate of a flonum or inexact complex number.

Returns a flonum or an inexact complex number.

```scheme
(cfl-conjugate 3.0+4.0i)             ; => 3.0-4.0i
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`conjugate`](01-numbers.md#conjugate).

# Floating point

Forth keeps floating-point numbers on their own stack, the float stack, which is separate from the data stack. Each number is an IEEE 754 double, 64 bits wide, so a float takes one cell when it is stored in memory. In stack comments the float stack is shown after `F:`, as in `( F: r1 r2 -- r3 )`.

In the source, `1.5`, `2e`, `1e3`, `-0.25` and `6.02e23` are floats. A float is a number with an `e` or `E`, or with digits after its point. A trailing `e` with no exponent means `e0`. A number that ends with its point, such as `1.`, is a double number and not a float. Floats are read only while the base is 10. See [Lexical rules](../language/01-lexical-rules.md#floating-point-numbers).

```forth
1.5e 2e f* f.   \ prints 3.
2e fsqrt f.     \ prints 1.4142135623730951
```

A comparison of floats takes its operands from the float stack and leaves its flag on the data stack.

## Float stack words

### fdup

```forth
fdup ( F: r -- r r )
```

Copies the top float.

```forth
3e0 fdup f* f.    \ prints 9.
```

See also: [`fdrop`](#fdrop), [`fover`](#fover).

### fdrop

```forth
fdrop ( F: r -- )
```

Removes the top float.

```forth
1e0 2e0 fdrop f.    \ prints 1.
```

See also: [`fdup`](#fdup).

### fswap

```forth
fswap ( F: r1 r2 -- r2 r1 )
```

Exchanges the top two floats.

```forth
1e0 2e0 fswap f. f.    \ prints 1. 2.
```

See also: [`fover`](#fover).

### fover

```forth
fover ( F: r1 r2 -- r1 r2 r1 )
```

Copies the second float to the top.

```forth
1e0 2e0 fover f. f. f.    \ prints 1. 2. 1.
```

See also: [`fswap`](#fswap).

### frot

```forth
frot ( F: r1 r2 r3 -- r2 r3 r1 )
```

Moves the third float to the top.

```forth
1e 2e 3e frot f. f. f.    \ prints 1. 3. 2.
```

See also: [`fswap`](#fswap).

### fnip

```forth
fnip ( F: r1 r2 -- r2 )
```

Removes the second float.

```forth
1e 2e fnip f.    \ prints 2.
```

See also: [`fdrop`](#fdrop).

### 2fdup

```forth
2fdup ( F: r1 r2 -- r1 r2 r1 r2 )
```

Copies the top two floats.

```forth
3e 4e 2fdup f+ f.  f* f.    \ prints 7. 12.
```

See also: [`fdup`](#fdup), [`fover`](#fover).

### fdepth

```forth
fdepth ( -- n )
```

Returns the number of floats on the float stack.

```forth
1e 2e fdepth .   \ prints 2
```

See also: [`depth`](01-stack-words.md#depth).

### bits>f

```forth
bits>f ( x -- ) ( F: -- r )
```

Moves a cell from the data stack to the float stack without converting it, so the 64 bits of `x` become the bits of `r`. It is useful for floats that SWIs or files supply as raw bits.

```forth
$3FF8000000000000 bits>f f.    \ prints 1.5
```

See also: [`f>bits`](#fbits), [`s>f`](#sf), [`f@`](#f-11).

### f>bits

```forth
f>bits ( -- x ) ( F: r -- )
```

Moves a float to the data stack without converting it. It is the reverse of `bits>f`.

```forth
1.5e f>bits hex.    \ prints 3FF8000000000000
```

See also: [`bits>f`](#bitsf).

### flit

```forth
flit ( x -- ) ( F: -- r )
```

Another name for `bits>f`.

```forth
$4000000000000000 flit f.    \ prints 2.
```

See also: [`bits>f`](#bitsf).

## Arithmetic

### f+

```forth
f+ ( F: r1 r2 -- r3 )
```

Adds two floats.

```forth
1.5e0 2.25e0 f+ f.    \ prints 3.75
```

See also: [`f-`](#f-).

### f-

```forth
f- ( F: r1 r2 -- r3 )
```

Subtracts `r2` from `r1`.

```forth
5e0 1.5e0 f- f.    \ prints 3.5
```

See also: [`f+`](#f).

### f*

```forth
f* ( F: r1 r2 -- r3 )
```

Multiplies two floats.

```forth
1.5e0 4e0 f* f.    \ prints 6.
```

See also: [`f/`](#f-2).

### f/

```forth
f/ ( F: r1 r2 -- r3 )
```

Divides `r1` by `r2`. Division by zero is not an error. It returns an infinity or a NaN, as IEEE 754 specifies.

```forth
1e0 4e0 f/ f.    \ prints 0.25
```

See also: [`f*`](#f-1).

### fnegate

```forth
fnegate ( F: r -- -r )
```

Changes the sign of a float.

```forth
2.5e0 fnegate f.    \ prints -2.5
```

See also: [`fabs`](#fabs).

### fabs

```forth
fabs ( F: r -- |r| )
```

Returns the absolute value.

```forth
-2.5e0 fabs f.    \ prints 2.5
```

See also: [`fnegate`](#fnegate).

### fmax

```forth
fmax ( F: r1 r2 -- r3 )
```

Returns the larger of two floats.

```forth
1e0 3e0 fmax f.    \ prints 3.
```

See also: [`fmin`](#fmin).

### fmin

```forth
fmin ( F: r1 r2 -- r3 )
```

Returns the smaller of two floats.

```forth
1e0 3e0 fmin f.    \ prints 1.
```

See also: [`fmax`](#fmax).

### f2*

```forth
f2* ( F: r -- r*2 )
```

Doubles a float.

```forth
1.25e0 f2* f.    \ prints 2.5
```

See also: [`f2/`](#f2-1).

### f2/

```forth
f2/ ( F: r -- r/2 )
```

Halves a float.

```forth
5e0 f2/ f.    \ prints 2.5
```

See also: [`f2*`](#f2).

### fsqrt

```forth
fsqrt ( F: r -- r' )
```

Returns the square root.

```forth
2e0 fsqrt f.    \ prints 1.4142135623730951
```

See also: [`f**`](#f-3).

### f**

```forth
f** ( F: r1 r2 -- r3 )
```

Raises `r1` to the power `r2`.

```forth
2e 10e f** f.   \ prints 1024.
```

See also: [`fexp`](#fexp), [`falog`](#falog).

## Rounding

### floor

```forth
floor ( F: r -- r' )
```

Rounds towards minus infinity.

```forth
-2.5e floor f.   \ prints -3.
```

See also: [`fround`](#fround), [`ftrunc`](#ftrunc).

### fround

```forth
fround ( F: r -- r' )
```

Rounds to the nearest whole number. A value halfway between two whole numbers is rounded to the even one, so 2.5 gives 2 and 3.5 gives 4.

```forth
2.5e fround f.  3.5e fround f.    \ prints 2. 4.
```

See also: [`floor`](#floor).

### ftrunc

```forth
ftrunc ( F: r -- r' )
```

Rounds towards zero.

```forth
-3.7e0 ftrunc f.    \ prints -3.
```

See also: [`floor`](#floor), [`f>d`](#fd).

## Functions

All angles are in radians.

### fsin

```forth
fsin ( F: r -- sin r )
```

Returns the sine.

```forth
0e0 fsin f.    \ prints 0.
```

See also: [`fcos`](#fcos), [`fasin`](#fasin).

### fcos

```forth
fcos ( F: r -- cos r )
```

Returns the cosine.

```forth
0e0 fcos f.    \ prints 1.
```

See also: [`fsin`](#fsin).

### ftan

```forth
ftan ( F: r -- tan r )
```

Returns the tangent.

```forth
0e0 ftan f.    \ prints 0.
```

See also: [`fatan`](#fatan).

### fasin

```forth
fasin ( F: r -- r' )
```

Returns the arc sine.

```forth
1e0 fasin f2* f.    \ prints 3.141592653589793
```

See also: [`fsin`](#fsin).

### facos

```forth
facos ( F: r -- r' )
```

Returns the arc cosine.

```forth
1e0 facos f.    \ prints 0.
```

See also: [`fcos`](#fcos).

### fatan

```forth
fatan ( F: r -- r' )
```

Returns the arc tangent.

```forth
1e0 fatan 4e0 f* f.    \ prints 3.141592653589793
```

See also: [`fatan2`](#fatan2).

### fatan2

```forth
fatan2 ( F: y x -- r )
```

Returns the angle of the point (`x`, `y`) from the positive x axis, in the range minus pi to pi.

```forth
1e 1e fatan2 f.   \ prints 0.7853981633974483
```

See also: [`fatan`](#fatan).

### fexp

```forth
fexp ( F: r -- e^r )
```

Returns e to the power `r`.

```forth
1e0 fexp f.    \ prints 2.718281828459045
```

See also: [`fln`](#fln).

### fln

```forth
fln ( F: r -- ln r )
```

Returns the natural logarithm.

```forth
1e0 fexp fln f.    \ prints 1.
```

See also: [`fexp`](#fexp), [`flog`](#flog).

### flog

```forth
flog ( F: r -- log10 r )
```

Returns the logarithm to base 10.

```forth
1000e0 flog f.    \ prints 3.
```

See also: [`falog`](#falog), [`fln`](#fln).

### falog

```forth
falog ( F: r -- 10^r )
```

Returns 10 to the power `r`.

```forth
3e0 falog f.    \ prints 1000.
```

See also: [`flog`](#flog).

### fsincos

```forth
fsincos ( F: r -- rsin rcos )
```

Returns the sine and the cosine of `r`, with the cosine on top.

```forth
0e fsincos f. f.    \ prints 1. 0.
```

See also: [`fsin`](#fsin), [`fcos`](#fcos).

### fsinh

```forth
fsinh ( F: r -- r' )
```

Returns the hyperbolic sine.

```forth
0e fsinh f.    \ prints 0.
```

See also: [`fcosh`](#fcosh), [`fasinh`](#fasinh).

### fcosh

```forth
fcosh ( F: r -- r' )
```

Returns the hyperbolic cosine.

```forth
0e fcosh f.    \ prints 1.
```

See also: [`fsinh`](#fsinh), [`facosh`](#facosh).

### ftanh

```forth
ftanh ( F: r -- r' )
```

Returns the hyperbolic tangent.

```forth
0e ftanh f.    \ prints 0.
```

See also: [`fatanh`](#fatanh).

### fasinh

```forth
fasinh ( F: r -- r' )
```

Returns the inverse hyperbolic sine.

```forth
0e fasinh f.    \ prints 0.
```

See also: [`fsinh`](#fsinh).

### facosh

```forth
facosh ( F: r -- r' )
```

Returns the inverse hyperbolic cosine. An `r` less than 1 gives a NaN.

```forth
1e facosh f.    \ prints 0.
```

See also: [`fcosh`](#fcosh).

### fatanh

```forth
fatanh ( F: r -- r' )
```

Returns the inverse hyperbolic tangent.

```forth
0e fatanh f.    \ prints 0.
```

See also: [`ftanh`](#ftanh).

### fexpm1

```forth
fexpm1 ( F: r -- r' )
```

Returns e to the power `r`, minus 1. It is accurate for an `r` near 0, where `fexp 1e f-` is not.

```forth
0e fexpm1 f.  1e-20 fexpm1 1e-20 f= .    \ prints 0. -1
```

See also: [`fexp`](#fexp), [`flnp1`](#flnp1).

### flnp1

```forth
flnp1 ( F: r -- r' )
```

Returns the natural logarithm of `r` plus 1. It is accurate for an `r` near 0.

```forth
0e flnp1 f.  1e-20 flnp1 1e-20 f= .    \ prints 0. -1
```

See also: [`fln`](#fln), [`fexpm1`](#fexpm1).

## Comparisons

A comparison with a NaN is false, except `f<>`, which is true.

### f0=

```forth
f0= ( -- flag ) ( F: r -- )
```

True when `r` is zero.

```forth
0e0 f0= .  1e0 f0= .    \ prints -1 0
```

See also: [`f0<`](#f0-2), [`f0<>`](#f0-1).

### f0<>

```forth
f0<> ( -- flag ) ( F: r -- )
```

True when `r` is not zero.

```forth
0e0 f0<> .    \ prints 0
```

See also: [`f0=`](#f0).

### f0<

```forth
f0< ( -- flag ) ( F: r -- )
```

True when `r` is less than zero.

```forth
-1e0 f0< .    \ prints -1
```

See also: [`f0=`](#f0).

### f0>

```forth
f0> ( -- flag ) ( F: r -- )
```

True when `r` is greater than zero.

```forth
1e f0> .  0e f0> .    \ prints -1 0
```

See also: [`f0<`](#f0-2).

### f<

```forth
f< ( -- flag ) ( F: r1 r2 -- )
```

True when `r1` is less than `r2`.

```forth
1e0 2e0 f< .    \ prints -1
```

See also: [`f>`](#f-5), [`f<=`](#f-6).

### f>

```forth
f> ( -- flag ) ( F: r1 r2 -- )
```

True when `r1` is greater than `r2`.

```forth
1e0 2e0 f> .    \ prints 0
```

See also: [`f<`](#f-4).

### f<=

```forth
f<= ( -- flag ) ( F: r1 r2 -- )
```

True when `r1` is less than or equal to `r2`.

```forth
2e0 2e0 f<= .    \ prints -1
```

See also: [`f>=`](#f-7).

### f>=

```forth
f>= ( -- flag ) ( F: r1 r2 -- )
```

True when `r1` is greater than or equal to `r2`.

```forth
1e0 2e0 f>= .    \ prints 0
```

See also: [`f<=`](#f-6).

### f=

```forth
f= ( -- flag ) ( F: r1 r2 -- )
```

True when `r1` and `r2` are the same number. 0 and -0 are the same.

```forth
0.5e0 1e0 2e0 f/ f= .    \ prints -1
```

See also: [`f<>`](#f-9).

### f<>

```forth
f<> ( -- flag ) ( F: r1 r2 -- )
```

True when `r1` and `r2` differ.

```forth
1e0 2e0 f<> .    \ prints -1
```

See also: [`f=`](#f-8).

### f~

```forth
f~ ( -- flag ) ( F: r1 r2 r3 -- )
```

Compares `r1` and `r2`. `r3` sets how closely they must agree:

| `r3` | The flag is true when |
|---|---|
| Positive | `r1` and `r2` differ by less than `r3` |
| 0 | `r1` and `r2` have the same bits, so that 0 and -0 differ |
| Negative | `r1` and `r2` differ by less than the absolute value of `r3`, times the sum of their absolute values |

```forth
1e 1.001e 0.01e f~ .  1e 1.1e 0.01e f~ .    \ prints -1 0
1000e 1001e -0.001e f~ .    \ prints -1
```

See also: [`f=`](#f-8), [`fabs`](#fabs).

## Conversion, memory and output

### s>f

```forth
s>f ( n -- ) ( F: -- r )
```

Converts a single number to a float.

```forth
3 s>f 2e f/ f.   \ prints 1.5
```

See also: [`f>s`](#fs), [`d>f`](#df).

### f>s

```forth
f>s ( -- n ) ( F: r -- )
```

Converts a float to a single number, rounding towards zero. A float that is too large or too small for a cell gives `max-n` or `min-n`, and a NaN gives 0.

```forth
2.9e f>s .  -2.9e f>s .  1e30 f>s max-n = .   \ prints 2 -2 -1
```

See also: [`s>f`](#sf), [`f>d`](#fd), [`fround`](#fround).

### d>f

```forth
d>f ( d -- ) ( F: -- r )
```

Converts a double number to a float.

```forth
10. d>f f.   \ prints 10.
```

See also: [`f>d`](#fd), [`s>f`](#sf).

### f>d

```forth
f>d ( -- d ) ( F: r -- )
```

Converts a float to a double number, rounding towards zero. A float outside the range of a double number gives the nearest end of the range, and a NaN gives 0.

```forth
3.9e f>d d.  1e20 f>d d.   \ prints 3 100000000000000000000
```

See also: [`d>f`](#df), [`f>s`](#fs), [`ftrunc`](#ftrunc).

### f@

```forth
f@ ( addr -- ) ( F: -- r )
```

Fetches the float stored at `addr`.

```forth
fvariable g  9.81e0 g f!
g f@ f.    \ prints 9.81
```

See also: [`f!`](#f-12), [`fvariable`](#fvariable).

### f!

```forth
f! ( addr -- ) ( F: r -- )
```

Stores `r` at `addr`.

```forth
fvariable x
2.5e x f!  x f@ f.   \ prints 2.5
```

See also: [`f@`](#f-11).

### fvariable

```forth
fvariable name ( -- )
name ( -- addr )
```

Defines a word `name` that returns the address of one float in data space. The float is initially 0.

```forth
fvariable speed  12.5e0 speed f!
speed f@ 2e0 f* f.    \ prints 25.
```

See also: [`variable`](../language/05-defining-words.md#variable), [`f!`](#f-12).

### fconstant

```forth
fconstant name ( F: r -- )
name ( F: -- r )
```

Defines a word that returns the float `r`.

```forth
3.14159e fconstant pi
pi 2e f* f.    \ prints 6.28318
```

See also: [`constant`](../language/05-defining-words.md#constant), [`fvariable`](#fvariable), [`fvalue`](#fvalue).

### fvalue

```forth
fvalue name ( F: r -- )
name ( F: -- r )
```

Defines a value that holds a float. `to` stores a new float in it.

```forth
1.5e fvalue scale
scale 4e f* f.  2e to scale  scale f.    \ prints 6. 2.
```

See also: [`value`](../language/05-defining-words.md#value), [`to`](../language/05-defining-words.md#to), [`fconstant`](#fconstant).

### f,

```forth
f, ( F: r -- )
```

Stores a float at `here` and advances `here` by one float.

```forth
create constants  3.14159e f,  2.71828e f,
constants float+ f@ f.    \ prints 2.71828
```

See also: [`,`](04-memory.md#-comma), [`fvariable`](#fvariable).

### fliteral

```forth
fliteral ( F: r -- )
```

In a definition, takes `r` from the float stack and compiles it as a literal, so that the definition pushes `r` when it runs. It is used after `[ ... ]`.

```forth
: half ( F: -- r ) [ 1e 2e f/ ] fliteral ;
half f.    \ prints 0.5
```

See also: [`literal`](../language/03-interpreting-and-compiling.md#literal), [`[`](../language/03-interpreting-and-compiling.md#-left-bracket).

### hotfvariable

```forth
hotfvariable name ( -- )
name ( -- addr )
```

Another name for `fvariable`, for programs that were written with it.

```forth
hotfvariable heat
20.5e heat f!  heat f@ f.    \ prints 20.5
```

See also: [`fvariable`](#fvariable), [`hotvariable`](../language/05-defining-words.md#hotvariable).

### f.

```forth
f. ( F: r -- )
```

Prints `r` in full, followed by one space. The text is the shortest that reads back as the same float, and it always has a point. It has no exponent, so a very large or very small number is printed with all its zeros. Use `fs.` for such a number. An infinity is printed as `inf` or `-inf`, and a NaN as `nan`.

```forth
1e 3e f/ f.  0.25e f.  3e f.    \ prints 0.3333333333333333 0.25 3.
```

See also: [`fs.`](#fs-1), [`fe.`](#fe), [`f>$`](12-managed-data.md#f).

### fs.

```forth
fs. ( F: r -- )
```

Prints `r` in scientific form, followed by one space: one digit, a point, more digits, and the power of ten after an `E`. `set-precision` sets the number of digits.

```forth
3 set-precision
1500e fs.  0.00015e fs.    \ prints 1.50E3 1.50E-4
```

See also: [`fe.`](#fe), [`set-precision`](#set-precision).

### fe.

```forth
fe. ( F: r -- )
```

Prints `r` as `fs.` does, but with a power of ten that is a multiple of 3, and therefore with one, two or three digits before the point.

```forth
4 set-precision
15000e fe.  0.00015e fe.    \ prints 15.00E3 150.0E-6
```

See also: [`fs.`](#fs-1), [`set-precision`](#set-precision).

### precision

```forth
precision ( -- u )
```

Returns the number of digits that `fs.` and `fe.` print. The default is 15.

```forth
6 set-precision  precision .    \ prints 6
```

See also: [`set-precision`](#set-precision).

### set-precision

```forth
set-precision ( u -- )
```

Sets the number of digits that `fs.` and `fe.` print, from 1 to 17. A number outside that range is treated as the nearest end of it.

```forth
3 set-precision  2e 3e f/ fs.    \ prints 6.67E-1
15 set-precision
```

See also: [`precision`](#precision), [`fs.`](#fs-1).

### represent

```forth
represent ( c-addr u -- n flag1 flag2 ) ( F: r -- )
```

Stores the first `u` significant digits of `r` in the buffer at `c-addr`, with no point, for a program that prints floats in its own format.

| Result | Meaning |
|---|---|
| `n` | The power of ten: the number is 0.DIGITS times ten to the power `n` |
| `flag1` | True when `r` is negative |
| `flag2` | True when `r` is a number, and false for an infinity or a NaN |

```forth
create digits 5 allot
-12.5e digits 5 represent . . .  digits 5 type    \ prints -1 -1 2 12500
```

See also: [`f.`](#f-14), [`fs.`](#fs-1).

### >float

```forth
>float ( c-addr u -- flag ) ( F: -- r | )
```

Converts a string to a float. When the string is a valid number it pushes the float and returns true. Otherwise it returns false and pushes nothing. It accepts more forms than the interpreter does: `1.5`, `5`, `1E5`, `1D5` and `1+5` are all numbers to it. Spaces after the number are ignored, and an empty string, or one of spaces only, gives 0 and true.

```forth
s" 3.25" >float . f.   \ prints -1 3.25
```

See also: [`number?`](06-numbers-in-and-out.md#number-1).

## Floats of 32 bits

Some files and other programs keep floats in 32 bits. These words read and write them. On the stack every float has 64 bits.

### sf@

```forth
sf@ ( addr -- ) ( F: -- r )
```

Fetches the 32-bit float at `addr`.

```forth
create s 4 allot
0.1e s sf!  s sf@ f.    \ prints 0.10000000149011612
```

The example shows what is lost when 0.1 is stored in 32 bits.

See also: [`sf!`](#sf-2), [`f@`](#f-11).

### sf!

```forth
sf! ( addr -- ) ( F: r -- )
```

Stores `r` at `addr` as a 32-bit float, rounding it.

```forth
create s 4 allot
2.5e s sf!  s L@ hex.    \ prints 40200000
```

See also: [`sf@`](#sf-1).

### sfloats

```forth
sfloats ( n -- n*4 )
```

Returns the size of `n` 32-bit floats in bytes.

```forth
3 sfloats .    \ prints 12
```

See also: [`sfloat+`](#sfloat), [`floats`](04-memory.md#floats).

### sfloat+

```forth
sfloat+ ( addr -- addr+4 )
```

Adds the size of one 32-bit float.

```forth
pad sfloat+ pad - .    \ prints 4
```

See also: [`sfloats`](#sfloats).

### sfaligned

```forth
sfaligned ( addr -- addr' )
```

Rounds an address up to a multiple of 4.

```forth
13 sfaligned .    \ prints 16
```

See also: [`sfalign`](#sfalign).

### sfalign

```forth
sfalign ( -- )
```

Moves `here` up to a multiple of 4.

```forth
create rec 1 c, sfalign
here rec - .    \ prints 4
```

See also: [`sfaligned`](#sfaligned), [`align`](04-memory.md#align).

## Floats of 64 bits by name

The standard also has names for floats of 64 bits. A float has 64 bits, so these are alternative names for the plain words.

### df@

```forth
df@ ( addr -- ) ( F: -- r )
```

The same word as `f@`.

```forth
fvariable x  2.5e x f!
x df@ f.    \ prints 2.5
```

See also: [`f@`](#f-11).

### df!

```forth
df! ( addr -- ) ( F: r -- )
```

The same word as `f!`.

```forth
fvariable x
3.5e x df!  x f@ f.    \ prints 3.5
```

See also: [`f!`](#f-12).

### dfloats

```forth
dfloats ( n -- n*8 )
```

The same word as `floats`.

```forth
3 dfloats .    \ prints 24
```

See also: [`floats`](04-memory.md#floats).

### dfloat+

```forth
dfloat+ ( addr -- addr+8 )
```

The same word as `float+`.

```forth
pad dfloat+ pad - .    \ prints 8
```

See also: [`float+`](04-memory.md#float).

### dfaligned

```forth
dfaligned ( addr -- addr' )
```

The same word as `aligned`.

```forth
13 dfaligned .    \ prints 16
```

See also: [`aligned`](04-memory.md#aligned).

### dfalign

```forth
dfalign ( -- )
```

The same word as `align`.

```forth
dfalign here 8 mod .    \ prints 0
```

See also: [`align`](04-memory.md#align).

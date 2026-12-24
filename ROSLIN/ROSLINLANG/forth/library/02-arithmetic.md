# Arithmetic

Forth does integer arithmetic on 64-bit cells. A single number is one cell. A double number is two cells, which hold a 128-bit value with the high cell on top. Arithmetic on cells wraps around on overflow without an error. Two conditions are errors, which a program can catch:

- dividing by zero throws -10, `division by zero`;
- a quotient that does not fit in a cell throws -11, `result out of range`.

A double number is written with a point at its end, so `5.` and `-12.` are doubles. [Lexical rules](../language/01-lexical-rules.md#numbers) describes how numbers are read.

Floating-point arithmetic has its own words, described in [Floating point](07-floating-point.md).

## Single numbers

### + (plus)

```forth
+ ( n1 n2 -- n3 )
```

Adds `n1` and `n2`.

```forth
2 3 + .    \ prints 5
```

See also: [`-`](#-), [`+!`](#-plus-store), [`d+`](#d).

### -

```forth
- ( n1 n2 -- n3 )
```

Subtracts `n2` from `n1`.

```forth
10 4 - .   \ prints 6
```

See also: [`+`](#-plus), [`negate`](#negate).

### * (star)

```forth
* ( n1 n2 -- n3 )
```

Multiplies `n1` by `n2` and keeps the low 64 bits.

```forth
6 7 * .    \ prints 42
```

See also: [`m*`](#m-1), [`um*`](#um), [`*/`](#-star-slash).

### / (slash)

```forth
/ ( n1 n2 -- n3 )
```

Divides `n1` by `n2`. The quotient is rounded towards zero.

```forth
7 2 / .    \ prints 3
-7 2 / .   \ prints -3
```

Errors: `n2` of 0 throws -10. The only quotient that does not fit, `min-n -1`, throws -11.

See also: [`mod`](#mod), [`/mod`](#mod-1), [`fm/mod`](#fmmod).

### mod

```forth
mod ( n1 n2 -- n3 )
```

Returns the remainder of `n1` divided by `n2`. The remainder has the sign of `n1`.

```forth
7 3 mod .    \ prints 1
-7 2 mod .   \ prints -1
```

Errors: `n2` of 0 throws -10. `min-n -1 mod` throws -11, as `/mod` does.

See also: [`/`](#-slash), [`/mod`](#mod-1).

### /mod

```forth
/mod ( n1 n2 -- rem quot )
```

Divides `n1` by `n2` and returns the remainder and the quotient. The quotient is rounded towards zero.

```forth
10 3 /mod . .   \ prints 3 1
```

Errors: `n2` of 0 throws -10. The only quotient that does not fit, `min-n -1`, throws -11.

See also: [`mod`](#mod), [`sm/rem`](#smrem).

### u/mod

```forth
u/mod ( u1 u2 -- urem uquot )
```

Divides `u1` by `u2` as unsigned numbers, and returns the remainder and the quotient.

```forth
-1 10 u/mod u. u.   \ prints 1844674407370955161 5
```

Errors: `u2` of 0 throws -10.

See also: [`/mod`](#mod-1), [`um/mod`](#ummod).

### */ (star-slash)

```forth
*/ ( n1 n2 n3 -- n4 )
```

Multiplies `n1` by `n2` and divides the result by `n3`, rounding towards zero. The product is kept in two cells, so it may be larger than a cell. Use it to scale a value by a fraction.

```forth
1000 3 4 */ .   \ prints 750
max-n 2 2 */ max-n = .   \ prints -1
```

Errors: `n3` of 0 throws -10, and a quotient that does not fit in a cell throws -11.

See also: [`*/mod`](#mod-2), [`m*/`](#m-2).

### */mod

```forth
*/mod ( n1 n2 n3 -- rem quot )
```

Multiplies `n1` by `n2` into two cells, divides by `n3`, and returns the remainder and the quotient. The quotient is rounded towards zero, and the remainder has the sign of the product.

```forth
10 10 7 */mod . .   \ prints 14 2
```

Errors: as for `*/`.

See also: [`*/`](#-star-slash).

### negate

```forth
negate ( n -- -n )
```

Changes the sign of `n`.

```forth
5 negate .  -3 negate .    \ prints -5 3
```

See also: [`abs`](#abs), [`?negate`](#negate-1), [`dnegate`](#dnegate).

### ?negate

```forth
?negate ( n1 n2 -- n3 )
```

Negates `n1` when `n2` is negative, and leaves it unchanged otherwise. Use it to give one number the sign of another.

```forth
5 -1 ?negate .  5 1 ?negate .   \ prints -5 5
```

See also: [`negate`](#negate).

### abs

```forth
abs ( n -- u )
```

Returns the absolute value of `n`.

```forth
-12 abs .   \ prints 12
```

See also: [`negate`](#negate), [`dabs`](#dabs).

### min

```forth
min ( n1 n2 -- n3 )
```

Returns the smaller of two signed numbers.

```forth
3 7 min .  -2 -9 min .    \ prints 3 -9
```

See also: [`max`](#max), [`umin`](#umin).

### max

```forth
max ( n1 n2 -- n3 )
```

Returns the larger of two signed numbers.

```forth
3 7 max .  -2 -9 max .    \ prints 7 -2
```

See also: [`min`](#min), [`0max`](#0max).

### 0max

```forth
0max ( n -- n' )
```

Returns `n`, or 0 when `n` is negative.

```forth
-4 0max .  6 0max .    \ prints 0 6
```

See also: [`max`](#max).

### umin

```forth
umin ( u1 u2 -- u3 )
```

Returns the smaller of two unsigned numbers.

```forth
3 -1 umin .    \ prints 3
```

See also: [`min`](#min).

### umax

```forth
umax ( u1 u2 -- u3 )
```

Returns the larger of two unsigned numbers.

```forth
3 -1 umax -1 = .    \ prints -1
```

See also: [`max`](#max).

### under+

```forth
under+ ( n1 n2 n3 -- n1+n3 n2 )
```

Adds `n3` to the second item.

```forth
10 20 5 under+ . .   \ prints 20 15
```

See also: [`+`](#-plus).

## Shortcuts

These words do common small operations in one step. The compiler often turns them into single machine instructions.

### 1+

```forth
1+ ( n -- n+1 )
```

Adds 1.

```forth
41 1+ .    \ prints 42
```

See also: [`1-`](#1-), [`2+`](#2).

### 1-

```forth
1- ( n -- n-1 )
```

Subtracts 1.

```forth
43 1- .    \ prints 42
```

See also: [`1+`](#1).

### 2+

```forth
2+ ( n -- n+2 )
```

Adds 2.

```forth
40 2+ .    \ prints 42
```

See also: [`2-`](#2-).

### 2-

```forth
2- ( n -- n-2 )
```

Subtracts 2.

```forth
44 2- .    \ prints 42
```

See also: [`2+`](#2).

### 2*

```forth
2* ( n -- n*2 )
```

Shifts `n` left by one bit, which doubles it.

```forth
21 2* .    \ prints 42
```

See also: [`2/`](#2-2), [`lshift`](03-comparison-and-logic.md#lshift).

### 2/

```forth
2/ ( n -- n/2 )
```

Shifts `n` right by one bit, keeping the sign. For a negative odd `n` the result is rounded towards minus infinity, so `-3 2/` is -2.

```forth
-7 2/ .  7 2/ .    \ prints -4 3
```

See also: [`u2/`](#u2), [`arshift`](03-comparison-and-logic.md#arshift).

### u2/

```forth
u2/ ( u -- u/2 )
```

Shifts `u` right by one bit, filling with zero.

```forth
-1 u2/ max-n = .    \ prints -1
```

See also: [`2/`](#2-2), [`rshift`](03-comparison-and-logic.md#rshift).

### 3*

```forth
3* ( n -- n*3 )
```

Multiplies by 3.

```forth
14 3* .    \ prints 42
```

See also: [`5*`](#5), [`10*`](#10), [`*`](#-star).

### 5*

```forth
5* ( n -- n*5 )
```

Multiplies by 5.

```forth
9 5* .    \ prints 45
```

See also: [`3*`](#3), [`10*`](#10).

### 10*

```forth
10* ( n -- n*10 )
```

Multiplies by 10.

```forth
42 10* .    \ prints 420
```

See also: [`3*`](#3), [`5*`](#5).

### square

```forth
square ( n -- n*n )
```

Squares `n`.

```forth
7 square .    \ prints 49
```

See also: [`cube`](#cube).

### cube

```forth
cube ( n -- n*n*n )
```

Raises `n` to the power 3.

```forth
3 cube .    \ prints 27
```

See also: [`square`](#square).

### quad

```forth
quad ( n -- n^4 )
```

Raises `n` to the power 4.

```forth
2 quad .    \ prints 16
```

See also: [`square`](#square).

### sixth

```forth
sixth ( n -- n^6 )
```

Raises `n` to the power 6.

```forth
2 sixth .    \ prints 64
```

See also: [`cube`](#cube).

## Arithmetic in memory

### +! (plus-store)

```forth
+! ( n addr -- )
```

Adds `n` to the cell at `addr`.

```forth
variable total
5 total +!  3 total +!  total @ .   \ prints 8
```

See also: [`1+!`](#1-1), [`@+!`](#-fetch-plus-store), [`+to`](../language/05-defining-words.md#to-1).

### 1+!

```forth
1+! ( addr -- )
```

Adds 1 to the cell at `addr`.

```forth
variable count  5 count !
count 1+!  count @ .    \ prints 6
```

See also: [`1-!`](#1--1), [`+!`](#-plus-store).

### 1-!

```forth
1-! ( addr -- )
```

Subtracts 1 from the cell at `addr`.

```forth
variable count  5 count !
count 1-!  count @ .    \ prints 4
```

See also: [`1+!`](#1-1).

### @+! (fetch-plus-store)

```forth
@+! ( n addr -- old )
```

Adds `n` to the cell at `addr` and returns the previous value of the cell.

```forth
variable next-id
: new-id ( -- n ) 1 next-id @+! ;
new-id . new-id .    \ prints 0 1
```

See also: [`+!`](#-plus-store).

### c+!

```forth
c+! ( c addr -- )
```

Adds the low byte of `c` to the byte at `addr`, wrapping at 256.

```forth
create b 10 c,
5 b c+!  b c@ .    \ prints 15
```

See also: [`1+c!`](#1c).

### 1+c!

```forth
1+c! ( addr -- )
```

Adds 1 to the byte at `addr`.

```forth
create b 255 c,
b 1+c!  b c@ .    \ prints 0
```

See also: [`1-c!`](#1-c).

### 1-c!

```forth
1-c! ( addr -- )
```

Subtracts 1 from the byte at `addr`.

```forth
create b 10 c,
b 1-c!  b c@ .    \ prints 9
```

See also: [`1+c!`](#1c).

## Double numbers

A double number `d` is two cells, with the low cell below and the high cell on top. Its range is that of a signed 128-bit integer. `ud` is an unsigned double.

### s>d

```forth
s>d ( n -- d )
```

Converts a single number to a double number by extending its sign.

```forth
-5 s>d . .   \ prints -1 -5
```

See also: [`d>s`](#ds).

### d>s

```forth
d>s ( d -- n )
```

Drops the high cell of a double number.

```forth
-5. d>s .    \ prints -5
```

See also: [`s>d`](#sd).

### d+

```forth
d+ ( d1 d2 -- d3 )
```

Adds two double numbers.

```forth
1. 2. d+ d.    \ prints 3
```

See also: [`d-`](#d-), [`m+`](#m).

### d-

```forth
d- ( d1 d2 -- d3 )
```

Subtracts `d2` from `d1`.

```forth
10. 3. d- d.    \ prints 7
```

See also: [`d+`](#d).

### m+

```forth
m+ ( d n -- d' )
```

Adds a single number to a double number.

```forth
100. 23 m+ d.    \ prints 123
```

See also: [`d+`](#d).

### d+!

```forth
d+! ( d addr -- )
```

Adds `d` to the double number stored at `addr`. The layout in memory is that of `2!`.

```forth
2variable total
5. total d+!  7. total d+!  total 2@ d.    \ prints 12
```

See also: [`2!`](04-memory.md#2-1), [`+!`](#-plus-store).

### dnegate

```forth
dnegate ( d -- -d )
```

Changes the sign of a double number.

```forth
5. dnegate d.    \ prints -5
```

See also: [`negate`](#negate).

### dabs

```forth
dabs ( d -- ud )
```

Returns the absolute value of a double number.

```forth
-5. dabs d.    \ prints 5
```

See also: [`abs`](#abs).

### d2*

```forth
d2* ( d -- d*2 )
```

Shifts a double number left by one bit.

```forth
21. d2* d.    \ prints 42
```

See also: [`d2/`](#d2-1).

### d2/

```forth
d2/ ( d -- d/2 )
```

Shifts a double number right by one bit, keeping the sign.

```forth
-9. d2/ d.    \ prints -5
```

See also: [`d2*`](#d2).

### dmax

```forth
dmax ( d1 d2 -- d3 )
```

Returns the larger of two double numbers.

```forth
3. -8. dmax d.    \ prints 3
```

See also: [`dmin`](#dmin).

### dmin

```forth
dmin ( d1 d2 -- d3 )
```

Returns the smaller of two double numbers.

```forth
3. -8. dmin d.    \ prints -8
```

See also: [`dmax`](#dmax).

## Mixed precision

These words multiply two single numbers into a double result, or divide a double number by a single one. The whole of the double number is used.

### m*

```forth
m* ( n1 n2 -- d )
```

Multiplies two signed numbers and returns the full 128-bit product.

```forth
1 62 lshift 8 m* . .   \ prints 2 0
```

The product is 2 to the power 65. The high cell, 2, is printed first because it is on top.

See also: [`um*`](#um), [`*`](#-star).

### um*

```forth
um* ( u1 u2 -- ud )
```

Multiplies two unsigned numbers and returns the full 128-bit product.

```forth
-1 2 um* . .    \ prints 1 -2
```

See also: [`m*`](#m-1).

### um/mod

```forth
um/mod ( ud u -- urem uquot )
```

Divides the unsigned double number `ud` by `u`, and returns the remainder and the quotient, each one cell.

```forth
100. 7 um/mod . .   \ prints 14 2
```

Errors: `u` of 0 throws -10, and a quotient that does not fit in a cell throws -11.

See also: [`ud/mod`](#udmod), [`fm/mod`](#fmmod).

### fm/mod

```forth
fm/mod ( d n -- mod quot )
```

Divides the double number `d` by `n` with floored division, in which the quotient is rounded towards minus infinity and the remainder has the sign of `n`.

```forth
-7. 2 fm/mod . .   \ prints -4 1
```

Errors: `n` of 0 throws -10, and a quotient that does not fit in a cell throws -11.

See also: [`sm/rem`](#smrem).

### sm/rem

```forth
sm/rem ( d n -- rem quot )
```

Divides the double number `d` by `n` with symmetric division, in which the quotient is rounded towards zero and the remainder has the sign of `d`. `/` and `mod` divide this way too.

```forth
-7. 2 sm/rem . .   \ prints -3 -1
```

Errors: as for `fm/mod`.

See also: [`fm/mod`](#fmmod), [`/mod`](#mod-1).

### ud/mod

```forth
ud/mod ( ud u -- urem udquot )
```

Divides the unsigned double number `ud` by `u`, and returns a single remainder and a double quotient. Pictured numeric output uses it.

```forth
100. 7 ud/mod d. .    \ prints 14 2
```

Errors: `u` of 0 throws -10.

See also: [`um/mod`](#ummod), [`#`](06-numbers-in-and-out.md#-number-sign).

### m*/

```forth
m*/ ( d1 n1 n2 -- d2 )
```

Multiplies the double number `d1` by `n1`, giving a product of three cells, and divides it by `n2`, rounding towards zero.

```forth
1000000000000. 3 4 m*/ d.   \ prints 750000000000
```

Errors: `n2` of 0 throws -10.

See also: [`*/`](#-star-slash).

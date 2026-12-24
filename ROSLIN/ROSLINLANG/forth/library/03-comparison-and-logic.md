# Comparison and logic

A comparison leaves a flag. A flag is a cell that is true or false. True is -1, with every bit set, and false is 0. Any non-zero value counts as true when a word such as `if` or `until` tests it. The words [`true`](#true) and [`false`](#false) return the two flag values.

Because true has every bit set, the bitwise words `and`, `or`, `xor` and `invert` also work as logical operators on flags.

## Comparing numbers

### = (equals)

```forth
= ( n1 n2 -- flag )
```

True when `n1` equals `n2`.

```forth
3 3 = .   \ prints -1
```

See also: [`<>`](#not-equals), [`0=`](#0), [`d=`](#d).

### <> (not-equals)

```forth
<> ( n1 n2 -- flag )
```

True when `n1` is not equal to `n2`.

```forth
1 2 <> .  2 2 <> .    \ prints -1 0
```

See also: [`=`](#-equals).

### < (less-than)

```forth
< ( n1 n2 -- flag )
```

True when `n1` is less than `n2`, as signed numbers.

```forth
-1 0 < .   \ prints -1
```

See also: [`>`](#greater-than), [`u<`](#u).

### > (greater-than)

```forth
> ( n1 n2 -- flag )
```

True when `n1` is greater than `n2`, as signed numbers.

```forth
3 2 > .  2 3 > .    \ prints -1 0
```

See also: [`<`](#less-than), [`u>`](#u-1).

### <= (less-or-equal)

```forth
<= ( n1 n2 -- flag )
```

True when `n1` is less than or equal to `n2`, as signed numbers.

```forth
2 2 <= .  3 2 <= .    \ prints -1 0
```

See also: [`>=`](#-greater-or-equal).

### >= (greater-or-equal)

```forth
>= ( n1 n2 -- flag )
```

True when `n1` is greater than or equal to `n2`, as signed numbers.

```forth
2 2 >= .  2 3 >= .    \ prints -1 0
```

See also: [`<=`](#-less-or-equal).

### u<

```forth
u< ( u1 u2 -- flag )
```

True when `u1` is less than `u2`, as unsigned numbers. Use it to compare addresses.

```forth
-1 0 u< .   \ prints 0
```

See also: [`<`](#less-than), [`u>`](#u-1).

### u>

```forth
u> ( u1 u2 -- flag )
```

True when `u1` is greater than `u2`, as unsigned numbers.

```forth
-1 1 u> .  -1 1 > .    \ prints -1 0
```

See also: [`u<`](#u).

### u<=

```forth
u<= ( u1 u2 -- flag )
```

True when `u1` is less than or equal to `u2`, as unsigned numbers.

```forth
1 -1 u<= .    \ prints -1
```

See also: [`u>=`](#u-3).

### u>=

```forth
u>= ( u1 u2 -- flag )
```

True when `u1` is greater than or equal to `u2`, as unsigned numbers.

```forth
-1 1 u>= .    \ prints -1
```

See also: [`u<=`](#u-2).

### 0=

```forth
0= ( x -- flag )
```

True when `x` is zero. It also turns a flag into its opposite.

```forth
5 0= .   \ prints 0
```

See also: [`not`](#not), [`0<>`](#0-1), [`unless`](../language/04-control-structures.md#unless).

### not

```forth
not ( x -- flag )
```

The same word as `0=`: true when `x` is zero.

```forth
0 not .  5 not .    \ prints -1 0
```

See also: [`0=`](#0), [`invert`](#invert).

### 0<>

```forth
0<> ( x -- flag )
```

True when `x` is not zero.

```forth
5 0<> .  0 0<> .    \ prints -1 0
```

See also: [`0=`](#0).

### 0<

```forth
0< ( n -- flag )
```

True when `n` is negative.

```forth
-3 0< .  3 0< .    \ prints -1 0
```

See also: [`0>`](#0-3).

### 0>

```forth
0> ( n -- flag )
```

True when `n` is greater than zero.

```forth
3 0> .  0 0> .    \ prints -1 0
```

See also: [`0<`](#0-2).

### within

```forth
within ( n lo hi -- flag )
```

True when `lo` is less than or equal to `n` and `n` is less than `hi`. It works for signed and for unsigned numbers, and for addresses.

```forth
5 1 10 within .    \ prints -1
10 1 10 within .   \ prints 0
```

See also: [`<`](#less-than), [`min`](02-arithmetic.md#min).

### ?: (choose)

```forth
?: ( flag a b -- a | b )
```

Returns `a` when `flag` is true and `b` when it is false.

```forth
: sign-char ( n -- c ) 0< [char] - [char] + ?: ;
-3 sign-char emit   \ prints -
```

See also: [`if`](../language/04-control-structures.md#if).

### true

```forth
true ( -- -1 )
```

Returns the true flag.

```forth
true .    \ prints -1
```

See also: [`false`](#false).

### false

```forth
false ( -- 0 )
```

Returns the false flag.

```forth
false .    \ prints 0
```

See also: [`true`](#true).

## Comparing double numbers

### d=

```forth
d= ( d1 d2 -- flag )
```

True when two double numbers are equal.

```forth
5. 5. d= .  5. 6. d= .    \ prints -1 0
```

See also: [`d<>`](#d-1), [`=`](#-equals).

### d<>

```forth
d<> ( d1 d2 -- flag )
```

True when two double numbers differ.

```forth
5. 6. d<> .    \ prints -1
```

See also: [`d=`](#d).

### d<

```forth
d< ( d1 d2 -- flag )
```

True when `d1` is less than `d2`, as signed double numbers.

```forth
-1. 1. d< .    \ prints -1
```

See also: [`d>`](#d-3), [`du<`](#du).

### d>

```forth
d> ( d1 d2 -- flag )
```

True when `d1` is greater than `d2`, as signed double numbers.

```forth
-1. 1. d> .    \ prints 0
```

See also: [`d<`](#d-2).

### d<=

```forth
d<= ( d1 d2 -- flag )
```

True when `d1` is less than or equal to `d2`.

```forth
1. 1. d<= .    \ prints -1
```

See also: [`d>=`](#d-5).

### d>=

```forth
d>= ( d1 d2 -- flag )
```

True when `d1` is greater than or equal to `d2`.

```forth
1. 2. d>= .    \ prints 0
```

See also: [`d<=`](#d-4).

### du<

```forth
du< ( ud1 ud2 -- flag )
```

True when `ud1` is less than `ud2`, as unsigned double numbers.

```forth
-1. 1. du< .    \ prints 0
```

See also: [`du>`](#du-1), [`d<`](#d-2).

### du>

```forth
du> ( ud1 ud2 -- flag )
```

True when `ud1` is greater than `ud2`, as unsigned double numbers.

```forth
-1. 1. du> .    \ prints -1
```

See also: [`du<`](#du).

### du<=

```forth
du<= ( ud1 ud2 -- flag )
```

True when `ud1` is less than or equal to `ud2`.

```forth
1. 2. du<= .    \ prints -1
```

See also: [`du>=`](#du-3).

### du>=

```forth
du>= ( ud1 ud2 -- flag )
```

True when `ud1` is greater than or equal to `ud2`.

```forth
2. 1. du>= .  1. 1. du>= .    \ prints -1 -1
```

See also: [`du<=`](#du-2).

### d0=

```forth
d0= ( d -- flag )
```

True when both cells of `d` are zero.

```forth
0. d0= .  1. d0= .    \ prints -1 0
```

See also: [`d0<>`](#d0-1), [`0=`](#0).

### d0<>

```forth
d0<> ( d -- flag )
```

True when `d` is not zero.

```forth
0. d0<> .  1. d0<> .    \ prints 0 -1
```

See also: [`d0=`](#d0).

### d0<

```forth
d0< ( d -- flag )
```

True when `d` is negative.

```forth
-1. d0< .    \ prints -1
```

See also: [`d0>=`](#d0-5).

### d0>

```forth
d0> ( d -- flag )
```

True when `d` is greater than zero.

```forth
1. d0> .    \ prints -1
```

See also: [`d0<=`](#d0-4).

### d0<=

```forth
d0<= ( d -- flag )
```

True when `d` is zero or negative.

```forth
0. d0<= .    \ prints -1
```

See also: [`d0>`](#d0-3).

### d0>=

```forth
d0>= ( d -- flag )
```

True when `d` is zero or positive.

```forth
-1. d0>= .    \ prints 0
```

See also: [`d0<`](#d0-2).

## Bitwise operations

### and

```forth
and ( x1 x2 -- x3 )
```

The bitwise AND of two cells. With flags it is the logical AND.

```forth
$F0 $3C and hex. \ prints 30
```

See also: [`or`](#or), [`xor`](#xor).

### or

```forth
or ( x1 x2 -- x3 )
```

The bitwise OR of two cells.

```forth
$0F $F0 or .    \ prints 255
```

See also: [`and`](#and).

### xor

```forth
xor ( x1 x2 -- x3 )
```

The bitwise exclusive OR of two cells.

```forth
$FF $0F xor .    \ prints 240
```

See also: [`and`](#and), [`invert`](#invert).

### invert

```forth
invert ( x -- x' )
```

Inverts every bit. It turns `true` into `false` and back.

```forth
0 invert .    \ prints -1
```

See also: [`negate`](02-arithmetic.md#negate), [`0=`](#0).

### lshift

```forth
lshift ( x u -- x' )
```

Shifts `x` left by `u` bits, from 0 to 63, filling with zero.

```forth
1 10 lshift .   \ prints 1024
```

See also: [`rshift`](#rshift), [`2*`](02-arithmetic.md#2-1).

### rshift

```forth
rshift ( x u -- x' )
```

Shifts `x` right by `u` bits, from 0 to 63, filling with zero.

```forth
256 4 rshift .  -1 60 rshift .    \ prints 16 15
```

See also: [`arshift`](#arshift), [`lshift`](#lshift).

### arshift

```forth
arshift ( n u -- n' )
```

Shifts `n` right by `u` bits, from 0 to 63, copying the sign bit into the bits that are freed.

```forth
-16 2 arshift .   \ prints -4
```

See also: [`rshift`](#rshift), [`2/`](02-arithmetic.md#2-2).

### count-bits

```forth
count-bits ( x -- n )
```

Returns the number of bits that are set in `x`.

```forth
$FF count-bits .   \ prints 8
```

See also: [`msbit`](#msbit), [`lsbit`](#lsbit).

### msbit

```forth
msbit ( x -- n )
```

Returns the index of the highest bit that is set in `x`, counting the lowest bit as 0. It returns -1 when `x` is 0.

```forth
8 msbit .   \ prints 3
```

See also: [`lsbit`](#lsbit).

### lsbit

```forth
lsbit ( x -- n )
```

Returns the index of the lowest bit that is set in `x`. It returns -1 when `x` is 0.

```forth
12 lsbit .   \ prints 2
```

See also: [`msbit`](#msbit).

### on

```forth
on ( addr -- )
```

Stores true, -1, in the cell at `addr`.

```forth
variable ready  ready on  ready @ .   \ prints -1
```

See also: [`off`](#off).

### off

```forth
off ( addr -- )
```

Stores false, 0, in the cell at `addr`.

```forth
variable flag  true flag !
flag off  flag @ .    \ prints 0
```

See also: [`on`](#on).

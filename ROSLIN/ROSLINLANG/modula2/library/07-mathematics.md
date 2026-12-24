# Mathematics

The ISO mathematics modules provide the elementary functions of real and complex numbers, and access to the representation of real numbers. `RealMath` and `ComplexMath` work on `REAL` and `COMPLEX`, and `LongMath` and `LongComplexMath` on `LONGREAL` and `LONGCOMPLEX`. In this implementation `REAL` and `LONGREAL` are both IEEE double precision, so each pair gives the same results, apart from the precision of the constant `pi`.

The functions are computed by the machine's floating-point instructions and the LLVM intrinsics for them. A function whose argument is outside its domain raises an exception of its module.

## RealMath

### RealMath.pi

```
CONST pi = 3.141592;
```

An approximation of π to seven digits. For full precision, use `LongMath.pi` or `MathLib0.pi`.

### RealMath.exp1

```
CONST exp1 = 2.718281;
```

An approximation of e to seven digits. For full precision, use `LongMath.exp1`.

### RealMath.sqrt

```
PROCEDURE sqrt (x: REAL): REAL;
```

The square root of `x`. A negative `x` raises an exception with the message `sqrt: negative argument`.

```modula2
d := RealMath.sqrt(dx * dx + dy * dy)
```

### RealMath.exp

```
PROCEDURE exp (x: REAL): REAL;
```

e raised to the power `x`.

### RealMath.ln

```
PROCEDURE ln (x: REAL): REAL;
```

The natural logarithm of `x`. An `x` that is zero or negative raises an exception with the message `ln: negative or zero argument`.

### RealMath.sin

```
PROCEDURE sin (x: REAL): REAL;
```

The sine of `x`, an angle in radians.

### RealMath.cos

```
PROCEDURE cos (x: REAL): REAL;
```

The cosine of `x`, an angle in radians.

### RealMath.tan

```
PROCEDURE tan (x: REAL): REAL;
```

The tangent of `x`, an angle in radians.

### RealMath.arcsin

```
PROCEDURE arcsin (x: REAL): REAL;
```

The angle in radians whose sine is `x`. An `x` outside -1.0 to 1.0 raises an exception with the message `arcsin: argument is not in range -1.0 .. 1.0`.

### RealMath.arccos

```
PROCEDURE arccos (x: REAL): REAL;
```

The angle in radians whose cosine is `x`. An `x` outside -1.0 to 1.0 raises an exception with the message `arccos: argument is not in range -1.0 .. 1.0`.

### RealMath.arctan

```
PROCEDURE arctan (x: REAL): REAL;
```

The angle in radians whose tangent is `x`.

### RealMath.power

```
PROCEDURE power (base, exponent: REAL): REAL;
```

`base` raised to the power `exponent`. A `base` that is zero or negative raises an exception with the message `power: negative or zero base`.

```modula2
area := RealMath.power(r, 2.0) * LongMath.pi
```

### RealMath.round

```
PROCEDURE round (x: REAL): INTEGER;
```

The whole number nearest to `x`. A value halfway between two whole numbers is rounded away from zero, so `round(2.5)` is 3 and `round(-2.5)` is -3. A value outside the range of `INTEGER` raises an exception with the message `round: integer overflow`.

### RealMath.IsRMathException

```
PROCEDURE IsRMathException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `RealMath`. The exception's number identifies the function that raised it: 0 `sqrt`, 1 `ln`, 2 `arcsin`, 3 `arccos`, 4 `power`, 5 `round`.

## LongMath

`LongMath` has the same procedures as `RealMath`, for `LONGREAL`, with the same messages and numbers.

### LongMath.pi

```
CONST pi = 3.14159265358979;
```

### LongMath.exp1

```
CONST exp1 = 2.71828182845904;
```

### LongMath.sqrt

```
PROCEDURE sqrt (x: LONGREAL): LONGREAL;
```

As [RealMath.sqrt](#realmathsqrt).

### LongMath.exp

```
PROCEDURE exp (x: LONGREAL): LONGREAL;
```

As [RealMath.exp](#realmathexp).

### LongMath.ln

```
PROCEDURE ln (x: LONGREAL): LONGREAL;
```

As [RealMath.ln](#realmathln).

### LongMath.sin

```
PROCEDURE sin (x: LONGREAL): LONGREAL;
```

As [RealMath.sin](#realmathsin).

### LongMath.cos

```
PROCEDURE cos (x: LONGREAL): LONGREAL;
```

As [RealMath.cos](#realmathcos).

### LongMath.tan

```
PROCEDURE tan (x: LONGREAL): LONGREAL;
```

As [RealMath.tan](#realmathtan).

### LongMath.arcsin

```
PROCEDURE arcsin (x: LONGREAL): LONGREAL;
```

As [RealMath.arcsin](#realmatharcsin).

### LongMath.arccos

```
PROCEDURE arccos (x: LONGREAL): LONGREAL;
```

As [RealMath.arccos](#realmatharccos).

### LongMath.arctan

```
PROCEDURE arctan (x: LONGREAL): LONGREAL;
```

As [RealMath.arctan](#realmatharctan).

### LongMath.power

```
PROCEDURE power (base, exponent: LONGREAL): LONGREAL;
```

As [RealMath.power](#realmathpower).

### LongMath.round

```
PROCEDURE round (x: LONGREAL): INTEGER;
```

As [RealMath.round](#realmathround).

### LongMath.IsRMathException

```
PROCEDURE IsRMathException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `LongMath`.

## LowLong

`LowLong` describes the `LONGREAL` type, which is IEEE double precision, and gives access to the parts of its values.

### LowLong constants

| Constant | Value | Meaning |
|---|---|---|
| `radix` | 2 | The base of the representation |
| `places` | 64 | The number of bits declared for the type |
| `expoMin` | -1022 | The smallest exponent |
| `expoMax` | 1023 | The largest exponent |
| `large` | 1.79769313486231E+308 | The largest value |
| `small` | 2.22507385850721E-308 | The smallest normalised positive value |
| `IEEE` | `TRUE` | The type follows IEEE 754 |
| `ISO` | `FALSE` | |
| `rounds` | `TRUE` | Results are rounded |
| `gUnderflow` | `FALSE` | |
| `exception` | `TRUE` | |
| `extend` | `TRUE` | |
| `nModes` | 6 | The number of mode bits |

`TYPE Modes = PACKEDSET OF [0..nModes-1];`

### LowLong.exponent

```
PROCEDURE exponent (x: LONGREAL): INTEGER;
```

The exponent `e` such that `x = fraction(x) * 2^e`, with the fraction in the range 0.5 to 1.

### LowLong.fraction

```
PROCEDURE fraction (x: LONGREAL): LONGREAL;
```

The fraction of `x`, from 0.5 up to 1, such that `x = fraction(x) * 2^exponent(x)`.

### LowLong.sign

```
PROCEDURE sign (x: LONGREAL): LONGREAL;
```

-1.0 for a negative `x`, 0.0 for zero and 1.0 for a positive `x`.

### LowLong.succ

```
PROCEDURE succ (x: LONGREAL): LONGREAL;
```

`x` plus one unit in its last place.

### LowLong.pred

```
PROCEDURE pred (x: LONGREAL): LONGREAL;
```

`x` minus one unit in its last place.

### LowLong.ulp

```
PROCEDURE ulp (x: LONGREAL): LONGREAL;
```

One unit in the last place of `x`, which is 2 to the power `exponent(x) - 53`. For zero, it is the smallest positive subnormal number.

### LowLong.intpart

```
PROCEDURE intpart (x: LONGREAL): LONGREAL;
```

The whole-number part of `x`, towards zero.

### LowLong.fractpart

```
PROCEDURE fractpart (x: LONGREAL): LONGREAL;
```

The fractional part of `x`, with the sign of `x`.

### LowLong.scale

```
PROCEDURE scale (x: LONGREAL; n: INTEGER): LONGREAL;
```

`x` multiplied by 2 to the power `n`.

### LowLong.trunc

```
PROCEDURE trunc (x: LONGREAL; n: INTEGER): LONGREAL;
```

`x` with only `n` binary digits kept after the binary point and the rest cleared. An `n` of 0 or less raises an exception with the message `LowLong.lowException`. An `n` of 52 or more returns `x`.

### LowLong.round

```
PROCEDURE round (x: LONGREAL; n: INTEGER): LONGREAL;
```

The same as `trunc` in this implementation.

### LowLong.synthesize

```
PROCEDURE synthesize (expart: INTEGER; frapart: LONGREAL): LONGREAL;
```

`frapart` multiplied by 2 to the power `expart`, which is the inverse of `exponent` and `fraction`.

### LowLong.setMode

```
PROCEDURE setMode (m: Modes);
```

Records a set of mode bits. The bits do not change how arithmetic is done.

### LowLong.currentMode

```
PROCEDURE currentMode (): Modes;
```

The mode bits last recorded by `setMode`.

### LowLong.IsLowException

```
PROCEDURE IsLowException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `LowLong`.

## LowReal

`LowReal` has the procedures of `LowLong` for `REAL`. Its constants describe IEEE single precision (`places` 32, `expoMin` -126, `expoMax` 127, `large` 3.402823E+38, `small` 1.175494E-38), and its `ulp`, `succ` and `pred` work to single precision, although `REAL` values are double precision in this implementation. For the properties of `REAL` values, use `LowLong`.

### LowReal.exponent

```
PROCEDURE exponent (x: REAL): INTEGER;
```

As [LowLong.exponent](#lowlongexponent).

### LowReal.fraction

```
PROCEDURE fraction (x: REAL): REAL;
```

As [LowLong.fraction](#lowlongfraction).

### LowReal.sign

```
PROCEDURE sign (x: REAL): REAL;
```

As [LowLong.sign](#lowlongsign).

### LowReal.succ

```
PROCEDURE succ (x: REAL): REAL;
```

`x` plus one single-precision unit in the last place.

### LowReal.pred

```
PROCEDURE pred (x: REAL): REAL;
```

`x` minus one single-precision unit in the last place.

### LowReal.ulp

```
PROCEDURE ulp (x: REAL): REAL;
```

One single-precision unit in the last place of `x`.

### LowReal.intpart

```
PROCEDURE intpart (x: REAL): REAL;
```

As [LowLong.intpart](#lowlongintpart).

### LowReal.fractpart

```
PROCEDURE fractpart (x: REAL): REAL;
```

As [LowLong.fractpart](#lowlongfractpart).

### LowReal.scale

```
PROCEDURE scale (x: REAL; n: INTEGER): REAL;
```

As [LowLong.scale](#lowlongscale).

### LowReal.trunc

```
PROCEDURE trunc (x: REAL; n: INTEGER): REAL;
```

As [LowLong.trunc](#lowlongtrunc), with the message `LowReal.lowException`.

### LowReal.round

```
PROCEDURE round (x: REAL; n: INTEGER): REAL;
```

As [LowLong.round](#lowlonground).

### LowReal.synthesize

```
PROCEDURE synthesize (expart: INTEGER; frapart: REAL): REAL;
```

As [LowLong.synthesize](#lowlongsynthesize).

### LowReal.setMode

```
PROCEDURE setMode (m: Modes);
```

As [LowLong.setMode](#lowlongsetmode).

### LowReal.currentMode

```
PROCEDURE currentMode (): Modes;
```

As [LowLong.currentMode](#lowlongcurrentmode).

### LowReal.IsLowException

```
PROCEDURE IsLowException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `LowReal`.

## ComplexMath

`ComplexMath` provides the elementary functions of `COMPLEX` numbers.

### ComplexMath constants

```
CONST i = CMPLX(0.0, 1.0); one = CMPLX(1.0, 0.0); zero = CMPLX(0.0, 0.0);
```

### ComplexMath.abs

```
PROCEDURE abs (z: COMPLEX): REAL;
```

The magnitude of `z`.

### ComplexMath.arg

```
PROCEDURE arg (z: COMPLEX): REAL;
```

The angle of `z` in radians, from -π to π. A `z` of zero raises an exception with the message `ComplexMath.arg: zero argument`.

### ComplexMath.conj

```
PROCEDURE conj (z: COMPLEX): COMPLEX;
```

The complex conjugate of `z`.

### ComplexMath.power

```
PROCEDURE power (base: COMPLEX; exponent: REAL): COMPLEX;
```

`base` raised to the real power `exponent`.

### ComplexMath.sqrt

```
PROCEDURE sqrt (z: COMPLEX): COMPLEX;
```

The principal square root of `z`.

### ComplexMath.exp

```
PROCEDURE exp (z: COMPLEX): COMPLEX;
```

e raised to the power `z`.

### ComplexMath.ln

```
PROCEDURE ln (z: COMPLEX): COMPLEX;
```

The principal natural logarithm of `z`.

### ComplexMath.sin

```
PROCEDURE sin (z: COMPLEX): COMPLEX;
```

The sine of `z`.

### ComplexMath.cos

```
PROCEDURE cos (z: COMPLEX): COMPLEX;
```

The cosine of `z`.

### ComplexMath.tan

```
PROCEDURE tan (z: COMPLEX): COMPLEX;
```

The tangent of `z`.

### ComplexMath.arcsin

```
PROCEDURE arcsin (z: COMPLEX): COMPLEX;
```

The principal arcsine of `z`.

### ComplexMath.arccos

```
PROCEDURE arccos (z: COMPLEX): COMPLEX;
```

The principal arccosine of `z`.

### ComplexMath.arctan

```
PROCEDURE arctan (z: COMPLEX): COMPLEX;
```

The principal arctangent of `z`.

### ComplexMath.polarToComplex

```
PROCEDURE polarToComplex (abs, arg: REAL): COMPLEX;
```

The complex number with magnitude `abs` and angle `arg`.

```modula2
z := ComplexMath.polarToComplex(1.0, LongMath.pi / 2.0)    (* about i *)
```

### ComplexMath.scalarMult

```
PROCEDURE scalarMult (scalar: REAL; z: COMPLEX): COMPLEX;
```

`z` multiplied by the real number `scalar`.

### ComplexMath.IsCMathException

```
PROCEDURE IsCMathException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `ComplexMath`.

## LongComplexMath

`LongComplexMath` has the procedures of `ComplexMath` for `LONGCOMPLEX`, with `LONGREAL` where `ComplexMath` has `REAL`. Its constants are `i`, `one` and `zero`, and its messages start with `LongComplexMath.`.

### LongComplexMath.abs

```
PROCEDURE abs (z: LONGCOMPLEX): LONGREAL;
```

### LongComplexMath.arg

```
PROCEDURE arg (z: LONGCOMPLEX): LONGREAL;
```

### LongComplexMath.conj

```
PROCEDURE conj (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.power

```
PROCEDURE power (base: LONGCOMPLEX; exponent: LONGREAL): LONGCOMPLEX;
```

### LongComplexMath.sqrt

```
PROCEDURE sqrt (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.exp

```
PROCEDURE exp (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.ln

```
PROCEDURE ln (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.sin

```
PROCEDURE sin (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.cos

```
PROCEDURE cos (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.tan

```
PROCEDURE tan (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.arcsin

```
PROCEDURE arcsin (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.arccos

```
PROCEDURE arccos (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.arctan

```
PROCEDURE arctan (z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.polarToComplex

```
PROCEDURE polarToComplex (abs, arg: LONGREAL): LONGCOMPLEX;
```

### LongComplexMath.scalarMult

```
PROCEDURE scalarMult (scalar: LONGREAL; z: LONGCOMPLEX): LONGCOMPLEX;
```

### LongComplexMath.IsCMathException

```
PROCEDURE IsCMathException (): BOOLEAN;
```

Each `LongComplexMath` procedure behaves as the `ComplexMath` procedure of the same name.

## See also

- [The PIM modules](09-pim-modules.md) for `MathLib0` and `Builtins`
- [SpecialReals](11-data-utilities.md#specialreals) for infinities and NaNs
- [Types](../language/03-types.md#real)

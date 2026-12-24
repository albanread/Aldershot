# Numbers

## Functions

| Function | Is |
|---|---|
| `Abs(X)` | X without its sign |
| `Sqr(X)` | X times X |
| `Sqrt(X)` | the square root |
| `Sin(X)`, `Cos(X)`, `ArcTan(X)` | with angles in radians |
| `Exp(X)`, `Ln(X)` | e to the power of X, and the natural logarithm |
| `Int(X)`, `Frac(X)` | the whole part, and the fraction, as reals |
| `Pi` | 3.14159..., a constant |
| `Odd(N)` | whether a whole number is odd |

`Abs` and `Sqr` of a whole number are whole numbers, of the size [that a sum has](../language/05-expressions.md#the-size-of-a-sum). `Sqr` of an `Integer` is therefore wrong from 182 upwards. The others accept any number and return a real.

```pascal
Abs(-5)                     { => 5 }
Sqr(1.5):0:2                { => 2.25 }
Sqrt(2):0:6                 { => 1.414214 }
Sin(Pi / 6):0:3             { => 0.500 }
Exp(1):0:5                  { => 2.71828 }
Int(-2.7):0:1               { => -2.0 }
Frac(2.75):0:2              { => 0.75 }
Odd(7)                      { => TRUE }
```

The root of a negative number, and its logarithm, are not numbers, and the program continues with `Nan`. `ValidReal(X)` is false for such a value, and for a number that has become too large.

```pascal
var
  r: Real;

r := -1;
r := Sqrt(r);
r                           { => Nan }
ValidReal(r)                { => FALSE }
ValidReal(1.5)              { => TRUE }
```

### Round and Trunc

`Round(X)` is the nearest whole number, and the one further from 0 if X lies halfway between two. `Trunc(X)` discards the fraction.

```pascal
Round(2.5)                  { => 3 }
Round(-2.5)                 { => -3 }
Trunc(2.9)                  { => 2 }
Trunc(-2.9)                 { => -2 }
```

Their result is a `LongInt`. Where it is assigned to an `Int64` or a `Cardinal`, passed to `Write`, or added to one of them, it is an `Int64`. A number that is too large ends the program with run-time error 51, with or without `{$R+}`.

```pascal
program Large;
var
  r: Real;
  h: Int64;
  l: LongInt;
begin
  r := 3E9;
  h := Trunc(r);
  Writeln(h);
  l := Trunc(r);
  Writeln(l)
end.
```

```text
3000000000
Runtime error 51 (range check) at Large:10
```

### Powers

There is no operator and no function for them. Copy one of these:

```pascal
program Powers;

function Power(x, y: Real): Real;         { for x above 0 }
begin
  Power := Exp(y * Ln(x))
end;

function IntPower(x: Real; n: Integer): Real;
var r: Real;
begin
  r := 1;
  while n > 0 do begin
    if Odd(n) then r := r * x;
    x := x * x;
    n := n div 2
  end;
  IntPower := r
end;

begin
  Writeln(Power(2, 0.5):0:6);
  Writeln(IntPower(2, 40):0:0)
end.
```

```text
1.414214
1099511627776
```

Other functions can be made from these. For example, the tangent is `Sin(X) / Cos(X)`, and the logarithm to the base 10 is `Ln(X) / Ln(10)`.

## Ordinal values

| Call | Does |
|---|---|
| `Ord(X)` | is the value's number |
| `Chr(N)` | is the character with the code N |
| `Succ(X)`, `Pred(X)` | are the next value and the previous one |
| `Inc(V)`, `Dec(V)` | change the variable to the next value, or the previous one |
| `Inc(V, N)`, `Dec(V, N)` | change it by N |

`Ord4` is the same as `Ord`.

```pascal
var
  i: Integer;
  c: Char;

i := 5;
Inc(i);
Dec(i, 4);
i                           { => 2 }
c := 'a';
Inc(c);
c                           { => b }
Succ('x')                   { => y }
Pred(10)                    { => 9 }
Ord('A')                    { => 65 }
```

## Parts of a number

| Function | Is |
|---|---|
| `Lo(N)`, `Hi(N)` | the lowest byte, and the one above it |
| `Swap(N)` | N with these two exchanged. A `Byte` becomes an `Integer` |
| `LoWord(L)`, `HiWord(L)` | the lower and upper 16 bits, as `Integer`s |
| `SwapWord(L)` | L with these two exchanged |

```pascal
Lo($1234)                   { => 52 }
Hi($1234)                   { => 18 }
Swap($1234) = $3412         { => TRUE }
HiWord($00050007)           { => 5 }
LoWord($00050007)           { => 7 }
```

## Random numbers

`Random(N)` is a whole number from 0 to N - 1. `Random` alone is a real number from 0 up to 1, but not including 1.

`Randomize` makes them different each time the program runs. Call it once, at the start. Without it they are the same each time, which is useful when you are looking for a mistake. The numbers are generated from the variable `RandSeed`, so assigning a value to it selects a sequence.

```pascal
program Dice;
var i: Integer;
begin
  RandSeed := 1;
  for i := 1 to 8 do Write(Random(6) + 1, ' ');
  Writeln
end.
```

The sequence is the same on every machine:

```text
1 6 2 2 5 2 1 3 
```

These numbers are suitable for games, but not for secrets.

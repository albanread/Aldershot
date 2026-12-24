# Expressions

## Operators

Operators higher in the table are applied first. Within a row, they are applied from left to right.

| Operators | Are for |
|---|---|
| `@`, `not` | one value: its address, its opposite |
| `*`, `/`, `div`, `mod`, `and`, `shl`, `shr` | multiplication and similar operations |
| `+`, `-`, `or`, `xor` | addition and similar operations |
| `=`, `<>`, `<`, `<=`, `>`, `>=`, `in` | comparison |

**Put brackets around comparisons** that are joined with `and` or `or`. Both of those are applied before `=`.

```pascal
var
  age: Integer;

age := 30;
(age > 17) and (age < 65)       { => TRUE }
2 + 3 * 4                       { => 14 }
(2 + 3) * 4                     { => 20 }
10 - 3 - 2                      { => 5 }
```

Without the brackets, `17 and age` would be evaluated first.

```pascal wrong
program Brackets;
var age: Integer;
begin
  if age > 17 and age < 65 then Writeln('yes')
end.
```

```text
4:23: error: THEN expected
```

A sign comes before a sum, not inside one, so write `5 * (-3)`.

## Sums

| Operator | Is |
|---|---|
| `+`, `-`, `*` | a whole number if both are, or else a real |
| `/` | always a real |
| `div` | the quotient of whole numbers, without the fraction |
| `mod` | the remainder. It has the sign of the first number |

```pascal
7 / 2:0:2               { => 3.50 }
7 div 2                 { => 3 }
7 mod 2                 { => 1 }
-7 div 2                { => -3 }
-7 mod 2                { => -1 }
```

Division by zero ends the program with [run-time error 55](../appendix/01-error-messages.md#while-it-runs), and this applies to `/` too.

There is no operator for powers. [Numbers](../library/04-numbers.md#powers) has a function that you can copy.

## The size of a sum

A sum of whole numbers is calculated in a size determined by its two values, regardless of where the result is stored.

| Values | Calculated as |
|---|---|
| `ShortInt`, `Byte`, `Integer` | `Integer`, with 16 bits |
| `Word` with `Byte` or `Word` | `Word`, with 16 bits and no sign |
| a `Word` with one that may be negative | `LongInt` |
| one of them a `LongInt` | `LongInt`, with 32 bits |
| `Cardinal` with `Byte`, `Word` or `Cardinal` | `Cardinal` |
| one of them an `Int64`, or a `Cardinal` with one that may be negative | `Int64` |

A number written in the program has the first of the types `Integer`, `Word`, `LongInt` and `Int64` that can hold it.

The first of these is therefore wrong, although there is room for the result. Make one of the two values longer.

```pascal
var
  i: Integer;
  l: LongInt;

i := 200;
l := i * 200;
l                       { => -25536 }
l := LongInt(i) * 200;
l                       { => 40000 }
```

## Bits

On whole numbers, `and`, `or`, `xor` and `not` operate on the bits. `shl` shifts them to the left and `shr` to the right.

```pascal
6 and 3                 { => 2 }
6 or 3                  { => 7 }
6 xor 3                 { => 5 }
not 0                   { => -1 }
1 shl 4                 { => 16 }
256 shr 2               { => 64 }
```

## Truth values

On `Boolean` values, `and`, `or`, `xor` and `not` have their usual meanings. **Both sides are always worked out**, even when the first has decided the result.

```pascal
program Both;

function Say(s: string; b: Boolean): Boolean;
begin
  Write(s, ' ');
  Say := b
end;

begin
  Writeln(Say('first', True) or Say('second', True))
end.
```

```text
first second TRUE
```

The test `(p <> nil) and (p^.Mark > 5)` therefore reads `p^` when `p` is `nil`, which [ends the program](08-pointers.md#nil). Write two `if`s instead. Turbo Pascal stops at the first, and programs written for it may rely on that.

## The order

The parts of an expression are evaluated from left to right, and so are the arguments of a call. In an assignment the destination is evaluated before the value. The order matters only when a function in the expression changes a variable that the expression also uses.

```pascal
program Order;
var
  s: string;

function Change: string;
begin
  s := 'new';
  Change := '!'
end;

begin
  s := 'old';
  Writeln(s + Change);
  Writeln(s)
end.
```

```text
old!
new
```

## Comparing

`=`, `<>`, `<`, `<=`, `>` and `>=` compare numbers, ordinal values of one type, and strings. Pointers have `=` and `<>` only, and sets have [their own](04-structured-types.md#sets). The result is a `Boolean`.

Reals are seldom exactly equal. Test whether they are close instead.

```pascal
var
  r: Real;

r := 0.1 + 0.2;
r = 0.3                         { => FALSE }
Abs(r - 0.3) < 1E-9             { => TRUE }
```

## Strings

`+` joins strings and characters. A result longer than 255 characters is truncated.

```pascal
'un' + 'cut'                    { => uncut }
'A' + 'B' + 'C'                 { => ABC }
```

## Addresses

`@X` is the address of a variable, a procedure or a function, as a `Pointer`.

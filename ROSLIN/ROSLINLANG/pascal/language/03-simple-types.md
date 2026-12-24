# Simple types

## Whole numbers

| Type | Also | From | To | Bytes |
|---|---|---|---|---|
| `ShortInt` | `Int8` | -128 | 127 | 1 |
| `Byte` | `UInt8` | 0 | 255 | 1 |
| `Integer` | `Int16` | -32768 | 32767 | 2 |
| `Word` | `UInt16` | 0 | 65535 | 2 |
| `LongInt` | `Int32` | -2147483648 | 2147483647 | 4 |
| `Cardinal` | `LongWord`, `UInt32` | 0 | 4294967295 | 4 |
| `Int64` | | -9223372036854775808 | 9223372036854775807 | 8 |

`MaxInt`, `MaxLongInt`, `MaxCardinal` and `MaxInt64` are the largest values of four of these types.

**`Integer` is small.** It has 16 bits, as it had when these programs were written. A sum that exceeds 32767 wraps round to the other end, and no error is reported. Use `LongInt` for anything that may grow, and `Int64` where that is not enough.

```pascal
var
  i: Integer;
  l: LongInt;
  h: Int64;

i := MaxInt;
i := i + 1;
i                       { => -32768 }
l := MaxLongInt;
h := l;
h := h + 1;
h                       { => 2147483648 }
```

[The size of a sum](05-expressions.md#the-size-of-a-sum) explains how the types combine, and why a sum of two `Integer`s may be wrong in a `LongInt`.

## Real numbers

| Type | Also | Digits | To | Bytes |
|---|---|---|---|---|
| `Real` | `Double`, `Extended`, `Float64` | 15 to 16 | 1.8E308 | 8 |
| `Single` | `Float32` | 7 | 3.4E38 | 4 |

A whole number can be assigned to a real variable. The reverse needs [`Round` or `Trunc`](../library/04-numbers.md#round-and-trunc).

## Boolean

`Boolean` has the values `False` and `True`. `False` comes before `True`.

```pascal
3 > 2               { => TRUE }
Ord(True)           { => 1 }
False < True        { => TRUE }
```

## Char

`Char` is one character, with a code from 0 to 255. `Ord` returns the code and `Chr` returns the character.

```pascal
Ord('A')            { => 65 }
Chr(97)             { => a }
'a' < 'b'           { => TRUE }
```

## Types of your own

### Enumerations

A type can be a list of names. The names are ordered, and the first has the number 0.

```pascal
type
  Colour = (Red, Green, Blue);

var
  shade: Colour;

shade := Green;
Ord(shade)              { => 1 }
shade = Green           { => TRUE }
Succ(shade) = Blue      { => TRUE }
Colour(2) = Blue        { => TRUE }
```

`Write` cannot write such a name, so use an array of strings.

```pascal
program Names;
type
  Colour = (Red, Green, Blue);
const
  Word: array[Colour] of string[5] = ('red', 'green', 'blue');
var
  c1: Colour;
begin
  for c1 := Red to Blue do Write(Word[c1], ' ');
  Writeln
end.
```

```text
red green blue 
```

The names belong to the program, like any others. Because case is ignored, a variable `red` cannot be declared beside the colour `Red`.

### Subranges

A type can be a part of another, written as its first and last values with `..` between them.

```pascal
type
  Month = 1..12;
  Letter = 'a'..'z';

SizeOf(Month)           { => 1 }
```

It occupies as few bytes as are needed. A value outside it is reported as an error where the compiler can detect it. While the program runs, it is checked only with [`{$R+}`](10-directives.md#range-checks).

```pascal wrong
program TooMany;
var m: 1..12;
begin
  m := 13
end.
```

```text
4:8: error: Constant out of range
```

## What can be counted

Whole numbers, `Char`, `Boolean`, enumerations and their subranges are the **ordinal** types. Their values can be counted, so they can be the index of an array, the variable of a `for` and the value of a `case`, and [`Ord`, `Succ` and `Pred`](../library/04-numbers.md#ordinal-values) accept them.

## Which types fit

A value fits a variable of the same type. Two types are the same when they have the same name, or when one was declared as `type New = Old`. Two records with identical declarations are still two types.

In addition, all whole numbers fit each other, a whole number fits a real, a subrange fits its type, and a character fits a string.

```pascal wrong
program Fit;
var
  i: Integer;
begin
  i := 2.5
end.
```

```text
5:8: error: Type mismatch
```

## Changing the type

The name of a type, used as a function, converts a value to that type. This works for ordinal values and pointers.

```pascal
Char(65)                { => A }
Integer('A')            { => 65 }
Byte(300)               { => 44 }
LongInt(200) * 200      { => 40000 }
```

With a variable in the brackets, and on the left of `:=`, it refers to the variable's own storage as another type. The two types must have the same size.

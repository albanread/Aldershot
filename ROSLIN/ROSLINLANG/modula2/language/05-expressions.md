# Expressions

An expression computes a value from operands and operators. This chapter describes the operands, the operators and their precedence, and the constructors that build set, record and array values.

## Operands

An operand is one of these:

- A literal: a number, a character or a string.
- A constant, variable or parameter, named by a designator.
- A function call: `f(x, y)`, or `f()` for a function with no parameters.
- A constructor: `{1, 2}`, `Days{Mon..Fri}`, `Point{3, 4}`.
- An expression in parentheses.

### Designators

A designator names a variable, or part of one:

| Form | Meaning |
|---|---|
| `x` | The variable `x` |
| `M.x` | `x` exported by module `M` |
| `a[i]` | Element `i` of array `a` |
| `a[i, j]` | The same as `a[i][j]` |
| `r.f` | Field `f` of record `r` |
| `p^` | The variable that pointer `p` points to |
| `p^.f`, `p.f` | Field `f` of the record that `p` points to. The `^` may be omitted. |
| `obj.m` | Field or method `m` of an object |

Selectors combine from left to right: `table[i].next^.name[0]`.

A function call may also be followed by selectors: `Lookup(k)^.value`.

## Operators and precedence

The operators have four levels of precedence. Operators on the same level are applied from left to right.

| Level | Operators | Kind |
|---|---|---|
| 1, highest | `NOT`, `~`, `BNOT` | Unary |
| 2 | `*`, `/`, `DIV`, `MOD`, `REM`, `AND`, `&`, `BAND`, `BOR`, `BXOR`, `SHL`, `SHR` | Multiplying |
| 3 | `+`, `-`, `OR`, and a sign `+` or `-` before the first term | Adding |
| 4, lowest | `=`, `#`, `<>`, `<`, `<=`, `>`, `>=`, `IN` | Relational |

Some consequences of this table:

- `NOT a = b` means `(NOT a) = b`. Write `NOT (a = b)`.
- `a < b AND c < d` means `a < (b AND c) < d` and is an error. Write `(a < b) AND (c < d)`.
- `-a * b` means `-(a * b)`.
- The bit operators `BAND`, `BOR` and `BXOR` are all on the multiplying level, so `a BOR b * c` means `(a BOR b) * c`. Use parentheses.

```modula2
ok := (x >= 0) & (x < Width) & NOT blocked[x];
n := (a + b) DIV 2;
```

## Arithmetic operators

| Operator | Operands | Result |
|---|---|---|
| `+` | Numbers | Sum |
| `-` | Numbers | Difference |
| `*` | Numbers | Product |
| `/` | Real numbers | Quotient |
| `DIV` | Whole numbers | Quotient, rounded towards minus infinity |
| `MOD` | Whole numbers | Remainder of `DIV` |
| `REM` | Whole numbers | Remainder of division rounded towards zero |
| `-` (sign) | A number | The negated value |
| `+` (sign) | A number | The value |

For `INTEGER` operands, `DIV` and `MOD` follow Wirth's definition, in which the quotient is rounded down and `MOD` has the sign of the divisor. `REM` has the sign of the dividend.

| Expression | Value |
|---|---|
| `7 DIV 2` | 3 |
| `-7 DIV 2` | -4 |
| `-7 MOD 2` | 1 |
| `-7 REM 2` | -1 |

For `CARDINAL` operands, `DIV`, `MOD` and the comparisons are unsigned.

Use `/` for real numbers only. On whole numbers it divides as unsigned numbers, so it gives wrong answers for negative operands. Use `DIV` instead.

Division by zero with `DIV`, `MOD`, `REM` or `/` on whole numbers raises the language exception `wholeDivException`. Division of real numbers by zero follows IEEE 754 and produces an infinity or a NaN.

The compiler converts a whole-number operand to `REAL` when the other operand is real. [Type compatibility](03-types.md#type-compatibility) gives the rules for mixed operands.

### Operator +

```
a + b
```

Adds two numbers, or forms the union of two sets.

### Operator -

```
a - b
-a
```

Subtracts `b` from `a`, forms the difference of two sets, or negates a number.

### Operator *

```
a * b
```

Multiplies two numbers, or forms the intersection of two sets.

### Operator /

```
a / b
```

Divides two real numbers, or forms the symmetric difference of two sets.

### DIV

```
a DIV b
```

Divides two whole numbers and rounds the quotient down. Raises `wholeDivException` if `b` is 0.

```modula2
minutes := seconds DIV 60;
```

### MOD

```
a MOD b
```

The remainder of `a DIV b`. For a positive `b` the result is from 0 to `b - 1`. Raises `wholeDivException` if `b` is 0.

```modula2
IF year MOD 4 = 0 THEN ... END;
```

### REM

```
a REM b
```

The remainder of a division rounded towards zero, with the sign of `a`. Raises `wholeDivException` if `b` is 0.

## Logical operators

| Operator | Meaning |
|---|---|
| `AND`, `&` | True if both operands are true |
| `OR` | True if either operand is true |
| `NOT`, `~` | True if the operand is false |

The operands must be `BOOLEAN`. `AND` and `OR` are evaluated from left to right and stop as soon as the result is known. For example, in `(p # NIL) AND (p^.value > 0)`, the second operand is not evaluated when `p` is `NIL`.

### AND

```
a AND b
a & b
```

Logical conjunction, evaluated left to right with the second operand skipped when the first is `FALSE`.

### OR

```
a OR b
```

Logical disjunction, evaluated left to right with the second operand skipped when the first is `TRUE`.

### NOT

```
NOT a
~a
```

Logical negation.

## Bit operators

These operators work on the bits of whole numbers. They are extensions to standard Modula-2.

| Operator | Meaning |
|---|---|
| `a BAND b` | Bitwise and |
| `a BOR b` | Bitwise or |
| `a BXOR b` | Bitwise exclusive or |
| `BNOT a` | Bitwise complement |
| `a SHL n` | `a` shifted left by `n` bits |
| `a SHR n` | `a` shifted right by `n` bits |

```modula2
flags := flags BOR 4;
low := value BAND 0FFH;
high := value SHR 8;
```

The operands must be whole numbers, or the message `bitwise operators require integer-family operands` is reported. `SYSTEM.SHIFT` and `SYSTEM.ROTATE` are the standard forms of shifting.

### BAND

```
a BAND b
```

The bitwise and of two whole numbers.

### BOR

```
a BOR b
```

The bitwise or of two whole numbers.

### BXOR

```
a BXOR b
```

The bitwise exclusive or of two whole numbers.

### BNOT

```
BNOT a
```

The bitwise complement of a whole number.

### SHL

```
a SHL n
```

`a` shifted left by `n` bits, with zeros shifted in on the right.

### SHR

```
a SHR n
```

`a` shifted right by `n` bits.

## Relational operators

| Operator | Meaning |
|---|---|
| `=` | Equal |
| `#`, `<>` | Not equal |
| `<` | Less than |
| `<=` | Less than or equal |
| `>` | Greater than |
| `>=` | Greater than or equal |
| `IN` | Is an element of a set |

The result is `BOOLEAN`. Numbers, characters, enumerations and the other ordinal types can be compared in every way. Pointers, addresses, procedures, sets, complex numbers and objects can be compared with `=` and `#`. Arrays and records cannot be compared with these operators. Compare strings with [`Strings.Compare`](../library/06-strings-and-conversions.md#stringscompare).

### IN

```
element IN set
```

`TRUE` if `element` is in `set`. The element must be compatible with the set's base type.

```modula2
IF ch IN Chars{ORD("0")..ORD("9")} THEN ... END;
IF Sat IN weekend THEN ... END
```

## Set operators

| Operator | Meaning |
|---|---|
| `s + t` | Union: the elements in either set |
| `s - t` | Difference: the elements of `s` that are not in `t` |
| `s * t` | Intersection: the elements in both sets |
| `s / t` | Symmetric difference: the elements in one set but not both |
| `x IN s` | Membership |
| `s = t`, `s # t` | Equality |

The two sets must be of compatible types. `INCL(s, x)` and `EXCL(s, x)` add and remove one element. To test whether `s` is a subset of `t`, write `s * t = s`.

```modula2
work := Days{Mon..Sun} - weekend;
both := swim * gym;
```

## Constructors

### Set constructors

```
[SetType] { element {, element} }
element = expression | expression .. expression
```

A set constructor lists elements and ranges of elements. Without a type name it is a `BITSET`.

```modula2
digits := Chars{ORD("0")..ORD("9")};
flags := {0, 3, 5..7};
empty := Days{};
```

The elements need not be constants.

### Record constructors

```
RecordType { value {, value} }
```

Builds a record value from the values of its fields, in the order of their declaration.

```modula2
TYPE Point = RECORD x, y: INTEGER END;
VAR p: Point;
p := Point{3, 4};
```

### Array constructors

```
ArrayType { value {, value} }
```

Builds an array value from its elements in order.

```modula2
TYPE Triple = ARRAY [0..2] OF INTEGER;
VAR t: Triple;
t := Triple{1, 2, 3};
```

A [vector type](03-types.md#vector-types) has a constructor of the same form.

## Function calls

```
designator ( [expression {, expression}] )
```

Calls a function procedure and returns its result. A function with no parameters still needs the parentheses: `Attach()`, not `Attach`. Without them, the name is the procedure itself, as a value of a procedure type.

The arguments are matched with the parameters in order. [Procedures](07-procedures.md#parameters) describes how each kind of parameter receives its argument.

## Constant expressions

An expression whose operands are all constants is computed by the compiler. It can be used in a `CONST` declaration, as an array bound, as a `CASE` label and as a `FOR` step. [CONST](04-declarations.md#const) lists the standard functions that a constant expression may use.

## Errors

| Message | Cause |
|---|---|
| `arithmetic operators require numeric operands` | `+`, `-`, `*` or `/` on something that is not a number or a set |
| `logical operators require BOOLEAN operands` | `AND` or `OR` on non-`BOOLEAN` values |
| `NOT requires a BOOLEAN operand` | `NOT` on a non-`BOOLEAN` value |
| `bitwise operators require integer-family operands` | A bit operator on a non-whole number |
| `set operators require compatible set operands` | Two sets of different base types |
| `unary +/- requires a numeric operand` | A sign before something that is not a number |
| `indexing requires ARRAY or open ARRAY` | `[ ]` after something that is not an array |
| `array index must be ordinal` | An index that is not an ordinal value |
| `array index N out of bounds [LO..HI]` | A constant index outside the array |
| `field selection requires RECORD or POINTER TO RECORD` | `.f` after something that is not a record |
| `record has no field 'f'` | A field name that the record does not have |
| `'^' requires POINTER` | `^` after something that is not a pointer |

## See also

- [Types](03-types.md)
- [Statements](06-statements.md)
- [Standard identifiers](../library/01-standard-identifiers.md)

# Expressions and operators

An **expression** computes a value from literals, variables, function calls and operators. This chapter lists the operators, their precedence, and the rules for the types of their results.

## Precedence

Operators with higher precedence are applied first. Operators of the same precedence are applied from left to right. Brackets change the order.

| Precedence | Operators | Kind |
|---|---|---|
| 1 (lowest) | `IMP` | Bitwise implication |
| 2 | `EQV` | Bitwise equivalence |
| 3 | `OR`, `ORELSE`, `BOR` | Logical or bitwise OR |
| 4 | `XOR`, `BXOR` | Logical or bitwise exclusive OR |
| 5 | `AND`, `ANDALSO`, `BAND` | Logical or bitwise AND |
| 6 | `NOT`, `BNOT` | Logical or bitwise NOT, applied to one comparison |
| 7 | `=`, `<>`, `!=`, `<`, `<=`, `>`, `>=`, `IS` | Comparison and type test |
| 8 | `+`, `-`, `&` | Addition, subtraction, joining strings |
| 9 | `*`, `/`, `\`, `MOD` | Multiplication, division, integer division, remainder |
| 10 | unary `-`, unary `+` | Negation |
| 11 | `^` | Power |
| 12 (highest) | `.` | Member access and method call |

This has some consequences:

- `-2 ^ 2` is -4, because `^` is applied before negation.
- `2 ^ 3 ^ 2` is 64, because operators of the same level are applied from left to right.
- `NOT a = b` is `NOT (a = b)`.
- `a < b AND c < d` compares first and then combines.
- `x BAND 255 = 0` is `x BAND (255 = 0)`, because `BAND` is below `=`. Write `(x BAND 255) = 0`.

```mermaid
flowchart LR
    imp["IMP"] --> eqv["EQV"] --> or["OR BOR"] --> xor["XOR BXOR"] --> and["AND BAND"] --> not["NOT BNOT"] --> cmp["comparisons"] --> add["add and join"] --> mul["multiply and divide"] --> neg["negation"] --> pow["^"]
```

## Arithmetic

| Operator | Result |
|---|---|
| `a + b` | The sum. An integer when both are integers, otherwise a double. |
| `a - b` | The difference, typed as for `+`. |
| `a * b` | The product, typed as for `+`. |
| `a / b` | The quotient, always a double: `7 / 2` is 3.5. |
| `a \ b` | Integer division. Both operands are converted to integers by truncation, and the quotient is truncated towards zero: `7 \ 2` is 3, `-7 \ 2` is -3. |
| `a MOD b` | The remainder. For two integers, an integer with the sign of `a`: `-7 MOD 3` is -1. If either is a double, the floating-point remainder. |
| `a ^ b` | `a` raised to the power `b`, always a double. |
| `-a` | The negation. |

Integer arithmetic is 64-bit and wraps round on overflow without an error. Division by zero is not checked. A double divided by zero gives an infinity or a NaN, and an integer division by zero gives a result that depends on the processor.

## Joining strings

`+` and `&` both join two strings:

```fasterbasic
full$ = "Ada" + " " & "Lovelace"
```

Both operands must be strings. To join a number, convert it first with [STR$](../library/04-conversion-and-bits.md#str).

## Comparisons

| Operator | True when |
|---|---|
| `=` | equal |
| `<>` or `!=` | not equal |
| `<` | less than |
| `<=` | less than or equal |
| `>` | greater than |
| `>=` | greater than or equal |

A comparison gives 1 when it is true and 0 when it is false.

- Two numbers are compared as numbers. If one is a double, both are compared as doubles.
- Two strings are compared character by character, by character code, so `"B" < "a"` is true and the comparison is case-sensitive. A shorter string that matches the start of a longer one is less than it.
- Two values of the same [user-defined type](08-user-defined-types.md) can be compared with `=` and `<>`, field by field.

### IS

```
object IS ClassName
object IS NOTHING
```

`IS NOTHING` gives 1 when an object variable holds no object, and 0 otherwise. `IS ClassName` gives 1 when an object belongs to a class or to a class that extends it at any depth, and 0 otherwise. `NOTHING` belongs to no class. To choose between several classes, use [MATCH TYPE](10-lists-and-hashmaps.md#match-type).

```fasterbasic
CLASS Node
    Value AS INTEGER
END CLASS

GLOBAL head AS Node
IF head IS NOTHING THEN PRINT "The list is empty"
head = NEW Node()
IF NOT (head IS NOTHING) THEN PRINT "The list has a node"
IF head IS Node THEN PRINT "and it is a Node"
```

Errors: `IS works on an object, not on ...`, `IS needs the name of a CLASS or NOTHING: 'NAME' is not one`, `Expected type name or NOTHING after IS`.

See also: [Classes and objects](09-classes.md#testing-an-objects-class).

## Truth values

A condition, such as the one after `IF` or `WHILE`, is true when its value is not zero. Comparisons give 1 for true. `NOT` gives -1 for true. Both count as true in a condition.

## Logical operators

`AND`, `OR` and `XOR` combine truth values. Each operand is true when it is not zero. The result is 1 for true and 0 for false.

| Operator | True when |
|---|---|
| `a AND b` | both are true |
| `a OR b` | either is true |
| `a XOR b` | exactly one is true |
| `NOT a` | `a` is false. `NOT` gives -1 for true and 0 for false. |

`ANDALSO` is another spelling of `AND`, and `ORELSE` of `OR`. Both operands are evaluated in every case. When the second operand must not be evaluated, test the first with a separate `IF`.

```fasterbasic
IF n > 0 AND total / n > 10 THEN PRINT "high average"
```

## Bitwise operators

The bitwise operators work on the 64 bits of integers. A double operand is first truncated to an integer.

| Operator | Result |
|---|---|
| `a BAND b` | Each bit set where both have it set. |
| `a BOR b` | Each bit set where either has it set. |
| `a BXOR b` | Each bit set where exactly one has it set. |
| `BNOT a` | Every bit inverted: `BNOT 0` is -1. |
| `a EQV b` | Each bit set where the two bits are the same: `BNOT (a BXOR b)`. |
| `a IMP b` | `(BNOT a) BOR b`. |

```fasterbasic
flags% = 0
flags% = flags% BOR 4          ' set bit 2
IF (flags% BAND 4) <> 0 THEN PRINT "bit 2 is set"
```

The bit functions such as `BITGET` and `POPCNT` are in [conversion and bit functions](../library/04-conversion-and-bits.md).

## Conditional values

An expression can choose between two values with the function `IIF`.

### IIF

```
IIF(condition, value_if_true, value_if_false)
```

`IIF` returns `value_if_true` when the condition is true, and `value_if_false` otherwise. Both values are evaluated, whatever the condition. If one value is a double, the result is a double.

```fasterbasic
n = 3
PRINT IIF(n = 1, "item", "items")
PRINT IIF(n > 2, 10, 0.5)        ' prints 10
```

Errors: `Expected '(' after IIF`, `Expected ',' after IIF condition`, `Expected ',' after IIF true value`, `Expected ')' after IIF`.

See also: [IF](04-control-flow.md#if), [SELECT CASE](04-control-flow.md#select-case).

## Function calls

A function is called by its name and its arguments in brackets: `SQR(2)`, `LEFT$(s$, 3)`, `MyFunction(a, b)`. A function with no arguments is called with empty brackets, as in `TIMER()` and `ERR()`. The [library reference](../library/02-numeric-functions.md) describes the built-in functions, and [procedures and functions](05-procedures.md) describes your own.

A name followed by brackets that is neither a function nor an array is an error: `Array 'NAME' is not dimensioned`, or `FUNCTION 'NAME' is not defined` for a word that is a function of another build. A function that this build lacks gives an error of the form `Error: the box's runtime has no NAME`.

## Member access

A dot selects a field or method of a structure, object, list or hashmap:

```fasterbasic
TYPE TSpot
    x AS INTEGER
END TYPE
DIM p AS TSpot, names AS LIST OF STRING
p.x = 3
names.APPEND("Ada")
PRINT p.x; " "; names.LENGTH()      ' prints 3 1
```

See [user-defined types](08-user-defined-types.md), [classes](09-classes.md) and [lists and hashmaps](10-lists-and-hashmaps.md).

## See also

- [Types and variables](02-types-and-variables.md)
- [Numeric functions](../library/02-numeric-functions.md)
- [String functions](../library/03-string-functions.md)

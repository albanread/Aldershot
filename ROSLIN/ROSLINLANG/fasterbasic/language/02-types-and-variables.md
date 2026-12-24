# Types and variables

Every value in FasterBASIC has a type: a number of some kind, a string, a structure, an object or a collection. This chapter describes the types, how a variable gets its type, how variables are declared and where they can be seen.

## The types

| Type name | Suffix | Holds | Stored as |
|---|---|---|---|
| `BYTE` | `@` | A small integer | A 64-bit signed integer |
| `SHORT` | `^` | A small integer | A 64-bit signed integer |
| `INTEGER` | `%` | An integer | A 64-bit signed integer |
| `LONG` | `&` | An integer | A 64-bit signed integer |
| `UBYTE`, `USHORT`, `UINTEGER`, `ULONG` | none | Unsigned integers | See below |
| `SINGLE` | `!` | A floating-point number | A 64-bit IEEE double |
| `DOUBLE` | `#` | A floating-point number | A 64-bit IEEE double |
| `STRING` | `$` | Text | A reference to a managed string |
| `COMPLEX` | none | A complex number | Two doubles |
| `HASHMAP` | none | A table of values indexed by strings | A reference |
| `LIST` | none | An ordered list of values | A reference |
| `MARSHALLED` | none | A packed copy of data for a [worker](12-workers.md) | A reference |
| A `TYPE` name | none | A [user-defined type](08-user-defined-types.md) | The fields, by value |
| A `CLASS` name | none | A reference to an [object](09-classes.md) | A reference |

In this compiler all the integer types are held as 64-bit signed integers, and `SINGLE` and `DOUBLE` are both held as 64-bit floating-point numbers. The names still record what a variable is for, and select integer or floating-point arithmetic. A 64-bit integer holds whole numbers from -9223372036854775808 to 9223372036854775807. A double holds about 15 significant decimal digits.

The unsigned names `UBYTE`, `USHORT`, `UINTEGER` and `ULONG` are accepted after `AS`, and a variable declared with one of them is an integer. They are not unsigned in arithmetic. Prefer the signed names, and do not use the unsigned names for the fields of a `TYPE`, where only the signed names are recognised.

### The default type

A variable whose name has no suffix, and which is not declared with `AS`, is a `DOUBLE`, unless the first value it is given is not a number: see [Creating variables](#creating-variables). The loop variable of a `FOR` statement is always an integer. See [FOR](04-control-flow.md#for).

```fasterbasic
x = 7 / 2          ' x has no suffix, so it is a DOUBLE: 3.5
n% = 7 / 2         ' n% is an INTEGER: 3
PRINT x, n%
```

See also: [type suffixes](#type-suffixes), [DIM](#dim).

## Type suffixes

A **type suffix** is a character at the end of a variable's name that gives its type.

| Suffix | Type |
|---|---|
| `%` | `INTEGER` |
| `&` | `LONG` |
| `^` | `SHORT` |
| `@` | `BYTE` |
| `!` | `SINGLE` |
| `#` | `DOUBLE` |
| `$` | `STRING` |

```fasterbasic
count% = 10
ratio# = 0.75
name$ = "Ada"
```

A suffix is part of how the variable is written. Write it the same way each time, because `t%` and `t` are best treated as different variables.

### Suffixes that are operators too

`^`, `&` and `!` are suffixes and also operators, or part of one. The compiler tells which by what stands directly after the character:

- `^` before a letter, a digit, a point or a string is the power: `x^2`, `x^n`. So it is before a bracket or a sign, as in `x^(1/3)` and `x^-1`, unless the program has a `SHORT` of that name.
- `&` before a letter, a digit or a string joins two strings: `a$&b$`, `name&"!"`.
- `!` before an equals sign is part of `!=`, not equal: `IF x!=5 THEN`. Where a statement stores a value, it is the suffix: `s!=2.5` stores 2.5 in `s!`.
- Anywhere else the character is the suffix: `t^ = 5`, `n& + 1`, `n&(2)`.

With spaces round an operator there is no doubt: `x ^ 2`, `x != 5`, `a & b`.

## Creating variables

A variable is created in one of two ways.

1. **Implicitly**, the first time a value is assigned to it. Its type comes from its suffix. Without a suffix, it comes from that first value: a number makes the variable a `DOUBLE`, a string makes it a `STRING`, and an object, a list or a value of a `TYPE` makes it a variable of that type.
2. **Explicitly**, with `DIM`, `LOCAL` or `GLOBAL`, which can specify a type with `AS` and a starting value. With neither `AS` nor a suffix, the variable is a `DOUBLE`.

The first value is the first in the order of the program's lines, in the program or in the `SUB`, `FUNCTION` or `METHOD` that the variable belongs to. The variable keeps that type, and a later value of another type is an error when the program is compiled. `READ` and `INPUT` do not decide a type.

```fasterbasic
s = "text"         ' the first value of s is a string, so s is a STRING
s = s + "s"
PRINT s; LEN(s)
```

After that, `s = 1` gives the error `'s' is a string: it cannot be given a number`.

In a new program, prefer a suffix or `AS` for every string, so that the type can be seen where the variable is used.

A numeric variable that has not been assigned a value is 0. A string variable is the empty string. An object variable is `NOTHING`, unless `DIM` creates its object: see [NOTHING](09-classes.md#nothing).

### DIM

```
DIM name [AS type] [= expression] [, name [AS type] [= expression] ...]
DIM name(bounds) [AS type] [, ...]
```

`DIM` declares variables and arrays. With `AS` the variable takes that type whatever its name. With `= expression` it starts with that value.

| Part | Meaning |
|---|---|
| `name` | The variable's name, with or without a suffix. |
| `AS type` | A type name from the table above, a `TYPE` name, a `CLASS` name, `LIST OF type` or `HASHMAP`. |
| `= expression` | The starting value. |
| `(bounds)` | Creates an array. See [DIM for arrays](06-arrays.md#dim-for-arrays). |

```fasterbasic
DIM total AS INTEGER
DIM rate AS DOUBLE = 0.05, label AS STRING = "Rate"
DIM names AS LIST OF STRING = LIST("Ada", "Alan")
DIM table AS HASHMAP
```

A class variable can be declared with its constructor's arguments, which is the same as assigning `NEW`:

```fasterbasic
CLASS Greeter
    Name AS STRING
    CONSTRUCTOR(n AS STRING)
        Name = n
    END CONSTRUCTOR
END CLASS

DIM g AS Greeter("World")
PRINT g.Name                ' prints World
```

A `DIM` of a single variable can be followed by a `WITH` block that sets its fields. See [WITH](08-user-defined-types.md#with).

Errors: `Expected variable name after DIM`, `Expected type name after AS`, `Array already declared`.

See also: [LOCAL](#local), [GLOBAL](#global), [DIM for arrays](06-arrays.md#dim-for-arrays).

### LET

```
[LET] variable = expression
```

`LET` assigns a value. The word `LET` is optional: `LET x = 1` and `x = 1` are the same. The variable may be a plain variable, an array element, a field (`p.x = 3`) or a field of an element (`pts(2).y = 0`).

A numeric value assigned to a variable of another numeric type is converted, and a floating-point value assigned to an integer variable is truncated towards zero. A string is never converted to a number by assignment, nor a number to a string. Use [VAL](../library/04-conversion-and-bits.md#val) and [STR$](../library/04-conversion-and-bits.md#str) to convert.

```fasterbasic
LET a% = 7.9     ' a% is 7
b$ = STR$(a%)    ' "7"
```

Errors: `Expected '=' in assignment`, `Expected variable name in assignment`.

See also: [DIM](#dim), [SWAP](#swap).

### CONSTANT

```
CONSTANT name = value
```

`CONSTANT` gives a name to a fixed number or string. The name can be used wherever its value could be written. The value may be an expression of literals, other constants declared above it, and operators, and it is worked out when the program is compiled, by the rules the same expression has when the program runs. So `CONSTANT HALF = 1 / 2` is 0.5, and a comparison is 1 or 0.

A constant is known in every procedure, without `SHARED`. A parameter, a variable or an array that a procedure declares with the constant's name is that procedure's own, and hides the constant there.

```fasterbasic
CONSTANT DOZEN = 12
CONSTANT GREETING = "hello"
CONSTANT NEG_FIVE = -5
CONSTANT GROSS = DOZEN * DOZEN
PRINT GREETING; " "; DOZEN * 2; " "; GROSS     ' prints hello 24 144
```

A constant cannot be declared twice. The error is `Duplicate CONSTANT declaration`. It cannot be given another value either: `'DOZEN' is a CONSTANT: it cannot be given a value`.

Errors: `Expected constant name after CONSTANT`, `Expected '=' after constant name`.

See also: [DIM](#dim), [LET](#let).

## Scope

A variable's **scope** is the part of the program that can use it.

- A variable created at the top level of the program, outside every `SUB`, `FUNCTION`, `WORKER` and `CLASS`, is a **global** variable.
- A variable created inside a `SUB`, `FUNCTION` or method is **local** to it. Each call has its own copy, which is discarded when the call returns.
- A parameter is local to its procedure.

A procedure or method cannot read or change a global variable or array unless it names it with `SHARED`, or the variable is declared with [GLOBAL](#global). Each procedure names its own. Using one without `SHARED` gives the error `Accessing global variable without SHARED inside SUB/FUNCTION`, or for an array `Using a global array without SHARED inside SUB/FUNCTION`.

A [worker](12-workers.md) cannot use global variables at all.

### SHARED

```
SHARED name [AS type] [, name [AS type] ...]
```

Inside a `SUB`, `FUNCTION` or method, `SHARED` gives the procedure access to global variables and arrays. An array is named without brackets.

```fasterbasic
DIM hits AS INTEGER
DIM grid(10, 10) AS INTEGER

SUB Mark(r AS INTEGER, c AS INTEGER)
    SHARED hits, grid
    grid(r, c) = 1
    hits = hits + 1
END SUB

Mark 3, 4
PRINT hits
```

`SHARED` is not allowed inside a worker. The error is `SHARED not allowed inside a WORKER (workers are isolated)`.

See also: [GLOBAL](#global).

### LOCAL

```
LOCAL name [AS type] [= expression] [, ...]
```

`LOCAL` declares a variable that belongs to the current procedure, even when a global variable has the same name. The global variable is not changed.

```fasterbasic
DIM total AS INTEGER
total = 50

SUB Work()
    LOCAL total AS INTEGER
    total = 77      ' the procedure's own total
END SUB

Work
PRINT total         ' prints 50
```

See also: [DIM](#dim), [SHARED](#shared).

### GLOBAL

```
GLOBAL name [AS type] [= expression] [, ...]
```

`GLOBAL` declares a program-wide variable at the top level. Every `SUB`, `FUNCTION` and `METHOD` can use it, and need not name it with `SHARED`, as they must any other variable of the program.

```fasterbasic
GLOBAL gCounter AS INTEGER

FUNCTION Bump() AS INTEGER
    gCounter = gCounter + 1
    Bump = gCounter
END FUNCTION

PRINT Bump(); Bump()    ' prints 12
```

`GLOBAL` is not allowed inside a worker. The error is `GLOBAL not allowed inside a WORKER (workers are isolated)`.

See also: [SHARED](#shared), [LOCAL](#local).

## Changing variables

### SWAP

```
SWAP variable1, variable2
```

`SWAP` exchanges the values of two variables of the same type. Either may be an array element or a field.

```fasterbasic
a = 1 : b = 2
SWAP a, b
PRINT a; b          ' prints 21
```

Errors: `Expected variable name after SWAP`, `Expected ',' between SWAP variables`, `Expected second variable name in SWAP`.

See also: [LET](#let), [INC](#inc).

### INC

```
INC variable [, amount]
```

`INC` adds 1, or `amount`, to a numeric variable.

```fasterbasic
n% = 10
INC n%
INC n%, 5
PRINT n%            ' prints 16
```

Errors: `Expected variable name after INC`.

See also: [DEC](#dec).

### DEC

```
DEC variable [, amount]
```

`DEC` subtracts 1, or `amount`, from a numeric variable.

```fasterbasic
n% = 10
DEC n%, 3
PRINT n%            ' prints 7
```

Errors: `Expected variable name after DEC`.

See also: [INC](#inc).

## Unused variables

The compiler warns about a variable that is declared but never used:

```
Warning at line 3, column 5: Variable declared but never used
```

A warning does not stop the program from running.

## See also

- [Expressions and operators](03-expressions.md)
- [Arrays and matrices](06-arrays.md)
- [User-defined types](08-user-defined-types.md)
- [Classes and objects](09-classes.md)

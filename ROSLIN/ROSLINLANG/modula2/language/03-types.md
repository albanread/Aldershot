# Types

Every constant, variable, parameter and expression in Modula-2 has a type. The type determines the values it can hold and the operations allowed on it. This chapter describes the predefined types, the ways to define new types, and the rules for when two types are compatible.

## Type declarations

A type declaration gives a type a name:

```
TYPE name = type;
```

```modula2
TYPE
  Count  = CARDINAL;
  Colour = (Red, Green, Blue);
  Grid   = ARRAY [0..7], [0..7] OF CHAR;
  Node   = POINTER TO NodeRec;
  NodeRec = RECORD value: INTEGER; next: Node END;
```

A pointer type may name a record type that is declared later in the same `TYPE` section, as `Node` does here. A type declared with no `=` part in a definition module is an [opaque type](#opaque-types).

## The predefined types

These types are predefined in every module. Their sizes are the sizes in this implementation, which is a 64-bit one.

| Type | Size | Values |
|---|---|---|
| `BOOLEAN` | 1 byte | `FALSE`, `TRUE` |
| `CHAR` | 2 bytes | Character codes 0 to 0FFFFH (UTF-16 code units) |
| `ACHAR` | 1 byte | Character codes 0 to 255 |
| `UCHAR` | 2 bytes | Character codes 0 to 0FFFFH |
| `INTEGER` | 8 bytes | -9223372036854775808 to 9223372036854775807 |
| `CARDINAL` | 8 bytes | 0 to 18446744073709551615 |
| `LONGINT` | 8 bytes | As `INTEGER` |
| `LONGCARD` | 8 bytes | As `CARDINAL` |
| `SHORTINT` | 2 bytes | -32768 to 32767 |
| `SHORTCARD` | 2 bytes | 0 to 65535 |
| `INTEGER8`, `INTEGER16`, `INTEGER32`, `INTEGER64` | 1, 2, 4, 8 bytes | Signed whole numbers of that width |
| `CARDINAL8`, `CARDINAL16`, `CARDINAL32`, `CARDINAL64` | 1, 2, 4, 8 bytes | Unsigned whole numbers of that width |
| `REAL` | 8 bytes | IEEE 754 double precision |
| `LONGREAL` | 8 bytes | IEEE 754 double precision |
| `SHORTREAL` | 4 bytes | IEEE 754 single precision |
| `COMPLEX` | 16 bytes | A pair of `REAL` |
| `LONGCOMPLEX` | 16 bytes | A pair of `LONGREAL` |
| `SHORTCOMPLEX` | 16 bytes | As `COMPLEX` |
| `BITSET` | 32 bytes | Sets of the numbers 0 to 255 |
| `PROC` | 8 bytes | Procedures with no parameters and no result |
| `BYTE` | 1 byte | 0 to 255 |
| `WORD` | 2 bytes | 0 to 0FFFFH |
| `DWORD` | 4 bytes | 0 to 0FFFFFFFFH |
| `QWORD` | 8 bytes | 0 to 0FFFFFFFFFFFFFFFFH |
| `ADDRESS` | 8 bytes | Machine addresses |
| `ADRINT` | 8 bytes | Signed address differences |
| `ADRCARD` | 8 bytes | Unsigned address values |
| `PROTECTION` | 8 bytes | As `CARDINAL` |
| `DWORDBOOL` | 4 bytes | As `CARDINAL32` |
| `BOOL8`, `BYTEBOOL` | 1 byte | As `CARDINAL8` |
| `WORDBOOL`, `BITSET16` | 2 bytes | As `CARDINAL16` |
| `REAL64X2` | 16 bytes | Two `REAL` lanes, a [vector type](#vector-types) |
| `REAL32X4` | 16 bytes | Four `SHORTREAL` lanes, a vector type |

The module `SYSTEM` defines further low-level types, such as `LOC` and `SYSTEM.WORD`. [SYSTEM and COROUTINES](../library/02-system-and-coroutines.md#the-types-of-system) lists them. The predefined `WORD` is 2 bytes, whereas `SYSTEM.WORD` is 8 bytes.

### BOOLEAN

The type of truth values, `FALSE` and `TRUE`. `ORD(FALSE)` is 0 and `ORD(TRUE)` is 1. Conditions in `IF`, `WHILE`, `REPEAT` and `EXIT` must have this type. The operators `AND`, `OR` and `NOT` take and return `BOOLEAN` values.

```modula2
VAR done: BOOLEAN;
done := (count = 10) OR finished;
```

See also: [Expressions](05-expressions.md#logical-operators).

### CHAR

A character, held as a 16-bit code unit. A string is an array of `CHAR`. `ORD(c)` returns the code and `CHR(n)` the character. Character literals and the octal form `nnnC` have this type.

`CHAR`, `ACHAR` and `UCHAR` are compatible with each other, so a value of one can be assigned to a variable of another.

```modula2
VAR c: CHAR;
c := "A"; c := CHR(ORD(c) + 1);   (* c is "B" *)
```

See also: [Character set](../appendix/05-character-set.md).

### ACHAR

An 8-bit character, as used in RISC OS strings. Use `ARRAY OF ACHAR` for a buffer that a SWI reads or writes as bytes. A literal with the suffix `A`, such as `"x"A`, has this type. `VAL(ACHAR, n)` creates one from a number.

### UCHAR

A 16-bit character. It has the same size and range as `CHAR`. A literal with the suffix `U` has this type.

### INTEGER

A signed whole number of 64 bits. Whole-number literals are compatible with `INTEGER` when their value fits. Arithmetic on `INTEGER` is not checked for overflow.

```modula2
VAR i: INTEGER;
i := -5; i := i * 3 DIV 2;   (* -8: DIV rounds down *)
```

See also: [Arithmetic operators](05-expressions.md#arithmetic-operators).

### CARDINAL

An unsigned whole number of 64 bits. Comparisons and division on `CARDINAL` values are unsigned. `CARDINAL - 1` at 0 wraps around to `MAX(CARDINAL)`.

`HIGH`, `SIZE`, `ORD` and `LENGTH` return `CARDINAL` results.

### LONGINT

The same as `INTEGER`. It is a separate name for programs written for systems where `INTEGER` is shorter.

### LONGCARD

The same as `CARDINAL`.

### SHORTINT

A signed whole number of 16 bits.

### SHORTCARD

An unsigned whole number of 16 bits.

### INTEGER8

A signed whole number of 8 bits. `INTEGER16`, `INTEGER32` and `INTEGER64` are the 16, 32 and 64-bit forms. In arithmetic, a narrow signed value is widened to 64 bits with its sign.

### CARDINAL8

An unsigned whole number of 8 bits. `CARDINAL16`, `CARDINAL32` and `CARDINAL64` are the 16, 32 and 64-bit forms. Use these types for the fields of a record or block that another program, or RISC OS, lays out with fixed sizes.

```modula2
VAR time5: ARRAY [0..7] OF CARDINAL8;   (* RISC OS's five-byte time, and room *)
```

### REAL

A real number in IEEE 754 double precision, which gives about 15 significant decimal digits and magnitudes up to about 1.8E308. `REAL` and `LONGREAL` are the same size and are compatible with each other.

```modula2
VAR x: REAL;
x := 2.0 * 3.14159 * r;
```

See also: [Mathematics](../library/07-mathematics.md).

### LONGREAL

The same as `REAL`: IEEE 754 double precision.

### SHORTREAL

A real number in IEEE 754 single precision. It is a distinct type, so a `SHORTREAL` value must be converted before it is assigned to a `REAL`. A real literal can be assigned to it directly.

### COMPLEX

A complex number, a pair of `REAL` values. `CMPLX(re, im)` builds one, and `RE(z)` and `IM(z)` return its parts. `COMPLEX` and `LONGCOMPLEX` share one representation and are compatible.

```modula2
VAR z: COMPLEX;
z := CMPLX(1.0, -2.0);
WriteFixed(RE(z), 1, 0)
```

See also: [ComplexMath](../library/07-mathematics.md#complexmath).

### LONGCOMPLEX

A complex number, a pair of `LONGREAL` values.

### SHORTCOMPLEX

The same as `COMPLEX`.

### BITSET

A set of numbers from 0 to 255. Set constructors with no type name, such as `{1, 3}`, have this type, and it is compatible with every set type.

```modula2
VAR flags: BITSET;
flags := {0, 4}; INCL(flags, 7);
IF 4 IN flags THEN ... END
```

See also: [Set types](#set-types).

### PROC

The type of a procedure with no parameters and no result. A procedure name used as a value is compatible with `PROC` and with any procedure type.

### BYTE

An unsigned 8-bit value, from 0 to 255. An `ARRAY OF BYTE` parameter accepts raw bytes, as used by the `Base64`, `Hex` and `Utf8` modules.

### WORD

An unsigned 16-bit value. For the machine word, use `SYSTEM.WORD`.

### DWORD

An unsigned 32-bit value.

### QWORD

An unsigned 64-bit value.

### ADDRESS

A machine address of 64 bits. `ADDRESS` is compatible with every pointer type and with `NIL`, and `ADR(v)` returns the address of a variable. Arithmetic on addresses is done with the operators of whole numbers or with `SYSTEM.ADDADR`.

```modula2
FROM SYSTEM IMPORT ADR;
VAR buf: ARRAY [0..255] OF ACHAR; a: ADDRESS;
a := ADR(buf);
```

See also: [Low-level programming](12-low-level.md).

### ADRINT

A signed whole number of address size, for differences between addresses.

### ADRCARD

An unsigned whole number of address size.

### PROTECTION

An interrupt protection level, the size of `CARDINAL`. It is the type of the optional fifth argument of `NEWCOROUTINE`.

### DWORDBOOL

A 32-bit truth value as used by C programs, the same as `CARDINAL32`. `BOOL8` and `BYTEBOOL` are the 8-bit form and `WORDBOOL` the 16-bit form. `BITSET16` is the same as `CARDINAL16`.

## Enumerations

An enumeration lists the values of a new type by name:

```
TYPE name = (ident, ident, ...);
```

```modula2
TYPE Day = (Mon, Tue, Wed, Thu, Fri, Sat, Sun);
VAR d: Day;
d := Wed;
IF d > Fri THEN ... END;          (* the order is the order of declaration *)
d := VAL(Day, (ORD(d) + 1) MOD 7) (* the next day *)
```

The first value has ordinal 0, the next 1, and so on. `MIN(Day)` is `Mon` and `MAX(Day)` is `Sun`. Each enumeration is a distinct type, but two enumerations with exactly the same names are treated as the same type.

A member may be given an explicit ordinal, as in C: `(ok = 0, retry = 5, fail = 9)`.

## Subranges

A subrange is a contiguous part of an ordinal type:

```
TYPE name = [low .. high];
TYPE name = hostType [low .. high];
```

```modula2
TYPE Digit = [0..9];
     Letter = ["A".."Z"];
     Small = INTEGER [-10..10];
```

The bounds are constant expressions. A subrange is compatible with its host type. Assignments to a subrange variable are not checked against its bounds at run time.

## Array types

### ARRAY

An array has a fixed number of elements, all of one type, selected by an index of an ordinal type:

```
TYPE name = ARRAY indexType {, indexType} OF elementType;
```

```modula2
TYPE Row = ARRAY [1..10] OF REAL;
     Board = ARRAY [0..7], [0..7] OF CHAR;       (* the same as ARRAY [0..7] OF ARRAY [0..7] OF CHAR *)
     Counts = ARRAY Day OF CARDINAL;
VAR b: Board;
b[3, 4] := "Q"; b[3][4] := "Q";                   (* two ways to write the same element *)
```

Each index is checked when the program runs. An index outside the bounds raises the language exception `indexException`.

An array of `CHAR` holds a string. The string ends at the first `0C`, or at the end of the array if the string fills it.

```modula2
VAR name: ARRAY [0..31] OF CHAR;
name := "Ada";
```

### Open arrays

An open array type, `ARRAY OF T`, has no bounds. It may be used only as the type of a parameter. It accepts an array of any length whose elements are of type `T`, and its indexes run from 0 to `HIGH(a)`.

```modula2
PROCEDURE Sum (a: ARRAY OF INTEGER): INTEGER;
VAR i: CARDINAL; s: INTEGER;
BEGIN
  s := 0;
  FOR i := 0 TO HIGH(a) DO s := s + a[i] END;
  RETURN s
END Sum;
```

See also: [Procedures](07-procedures.md#open-array-parameters).

## Record types

### RECORD

A record groups fields of different types:

```
TYPE name = RECORD
  fieldList {; fieldList}
END;

fieldList = ident {, ident} : type
```

```modula2
TYPE Point = RECORD x, y: INTEGER END;
     Person = RECORD
       name: ARRAY [0..39] OF CHAR;
       born: CARDINAL;
       home: Point
     END;
VAR p: Person;
p.born := 1815; p.home.x := 3;
```

A record type may have a variant part, which contains different fields according to a tag:

```modula2
TYPE ShapeKind = (circle, rect);
     Shape = RECORD
       x, y: INTEGER;
       CASE kind: ShapeKind OF
         circle: radius: INTEGER
       | rect:   width, height: INTEGER
       END
     END;
```

The tag field `kind` is an ordinary field. The form `CASE : ShapeKind OF` has no tag field. An `ELSE` arm may follow the labelled arms. Fields may follow the variant part. In this implementation the fields of the different arms do not overlap in memory, because each arm has its own space in the record. A program therefore cannot use one arm to read the bits of another.

A record constructor builds a record value from its fields in order: `Point{3, 4}`.

## Set types

### SET

A set type holds any subset of the values of an ordinal base type:

```
TYPE name = SET OF baseType;
TYPE name = PACKEDSET OF baseType;
```

```modula2
TYPE Days = SET OF Day;
     Chars = SET OF [0..127];
VAR weekend: Days;
weekend := Days{Sat, Sun};
IF Mon IN weekend THEN ... END
```

Every set is held as 256 bits, so the ordinals of its base type must lie from 0 to 255. `PACKEDSET` is accepted and has the same representation. `BITSET` is the predefined set of 0 to 255.

A set constructor names the type and lists elements and ranges: `Days{Mon..Fri}`. [Expressions](05-expressions.md#set-operators) describes the set operators.

### PACKEDSET

```
TYPE name = PACKEDSET OF baseType;
```

Declares a packed set type. In this implementation it has the same 256-bit representation as `SET OF`, and the same operations. `LowLong.Modes` is declared this way.

## Pointer types

### POINTER

A pointer refers to a variable allocated on the heap:

```
TYPE name = POINTER TO type;
```

```modula2
TYPE List = POINTER TO Cell;
     Cell = RECORD value: INTEGER; next: List END;
VAR l: List;
NEW(l); l^.value := 1; l^.next := NIL;
DISPOSE(l)
```

`p^` is the variable that `p` points to. `p^.field` may be written `p.field`. `NIL` points to nothing and is compatible with every pointer type. Dereferencing `NIL` raises the language exception `invalidLocation`.

The memory of a pointer's variable is not collected automatically. `DISPOSE` frees a variable, and a variable that is never freed stays allocated until the program ends. The objects of a [`TRACED` class](10-classes.md#the-collector) are collected.

See also: [NEW](../library/01-standard-identifiers.md#new), [DISPOSE](../library/01-standard-identifiers.md#dispose).

## Procedure types

A procedure type describes procedures by their parameters and result. A variable of a procedure type holds a procedure, which can then be called through it.

```
TYPE name = PROCEDURE [( [VAR] type {, [VAR] type} )] [: resultType];
```

```modula2
TYPE Compare = PROCEDURE (INTEGER, INTEGER): BOOLEAN;
VAR less: Compare;

PROCEDURE Ascending (a, b: INTEGER): BOOLEAN;
BEGIN RETURN a < b END Ascending;

less := Ascending;
IF less(1, 2) THEN ... END
```

Standard Modula-2 requires a procedure assigned to a procedure variable to be declared at the outer level of a module, not inside another procedure. Keep to that rule. The procedure's parameters must match the type's in number, mode and type, and its result type must be the same.

## Class types

A `CLASS` declaration creates a type whose values are references to objects. A class may have types of its own, which are written `ClassName.TypeName` outside it. [Classes](10-classes.md) describes classes.

## Vector types

`REAL64X2` and `REAL32X4` are vectors of real numbers that fit one 128-bit machine register: two `REAL` lanes and four `SHORTREAL` lanes. The operators `+`, `-`, `*` and `/` work lane by lane. A real number combined with a vector is used in every lane.

```modula2
VAR a, b: REAL32X4; s: SHORTREAL;
a := REAL32X4{1.0, 2.0, 3.0, 4.0};
b := REAL32X4{0.5};               (* one value: every lane *)
a := a * b + a;
s := SUM(a);                       (* the lanes added together *)
s := a[2];                         (* one lane *)
```

A vector constructor takes one value, used in every lane, or one value for each lane. `SUM`, `DOT` and `FMA` are the standard functions on vectors. See [Standard identifiers](../library/01-standard-identifiers.md#sum).

## Opaque types

A definition module may declare a type by name only:

```modula2
DEFINITION MODULE Queues;
TYPE Queue;
PROCEDURE New (): Queue;
END Queues.
```

The implementation module then declares it in full, as a pointer type. Other modules can declare variables of the type, assign them, compare them and pass them as parameters, but cannot see inside them. This is how a module hides its data.

## Type compatibility

Two types are the same type when they are the same named type, or one is declared as the other's name (`TYPE Count = CARDINAL`). Beyond that, the compiler groups the basic types into families. Values of types in the same family can be assigned to each other and mixed in expressions:

| Family | Types |
|---|---|
| Unsigned whole numbers | `CARDINAL`, `LONGCARD`, `CARDINAL8` to `CARDINAL64` |
| Signed whole numbers | `INTEGER`, `LONGINT`, `INTEGER8` to `INTEGER64` |
| Real numbers | `REAL`, `LONGREAL` |
| Complex numbers | `COMPLEX`, `LONGCOMPLEX` |
| Characters | `CHAR`, `ACHAR`, `UCHAR` |
| Addresses | `ADDRESS`, `ADRINT`, `ADRCARD`, `SYSTEM.ADDRESS`, and `NIL` |

The rules of assignment in this implementation are more lenient than PIM's:

- Any whole-number value can be assigned to any whole-number variable, signed or unsigned, of any width. The value is not checked against the range of the target.
- An expression that mixes whole-number families produces a whole number, of the type of the first operand that is not a literal.
- An expression that mixes a whole number and a real number produces a `REAL`.
- A real literal can be assigned to any real type, including `SHORTREAL`.
- A subrange is compatible with its host type.
- Any set value is compatible with `BITSET`, and two set types are compatible when their base types are.
- `ADDRESS` is compatible with every pointer type and every class type.
- A pointer is compatible with another pointer type whose base type is compatible.
- A value of a class can be assigned to a variable of that class or of a class it inherits from.

To convert between families, use `VAL(T, x)`, or the conversion functions `ORD`, `CHR`, `INT`, `FLOAT`, `LFLOAT` and `TRUNC`. [Standard identifiers](../library/01-standard-identifiers.md) describes them.

## See also

- [Declarations and scope](04-declarations.md)
- [Standard identifiers](../library/01-standard-identifiers.md)
- [Limits and sizes](../appendix/02-limits.md)

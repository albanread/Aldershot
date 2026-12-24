# Standard identifiers

The standard identifiers are declared in a scope that surrounds every module, so a program uses them without importing anything. They are the predefined types, three constants and a set of procedures and functions that the compiler treats specially. Some take a type as an argument, some take arguments of any of several types, and most are computed in line rather than called.

## Types

The predefined types are described in [Types](../language/03-types.md#the-predefined-types):

`ACHAR`, `ADDRESS`, `ADRCARD`, `ADRINT`, `BITSET`, `BITSET16`, `BOOL8`, `BOOLEAN`, `BYTE`, `BYTEBOOL`, `CARDINAL`, `CARDINAL8`, `CARDINAL16`, `CARDINAL32`, `CARDINAL64`, `CHAR`, `COMPLEX`, `DWORD`, `DWORDBOOL`, `INTEGER`, `INTEGER8`, `INTEGER16`, `INTEGER32`, `INTEGER64`, `LONGCARD`, `LONGCOMPLEX`, `LONGINT`, `LONGREAL`, `PROC`, `PROTECTION`, `QWORD`, `REAL`, `REAL32X4`, `REAL64X2`, `SHORTCARD`, `SHORTCOMPLEX`, `SHORTINT`, `SHORTREAL`, `UCHAR`, `WORD`, `WORDBOOL`.

## Constants

### TRUE

```
TRUE
```

The `BOOLEAN` value true. `ORD(TRUE)` is 1.

### FALSE

```
FALSE
```

The `BOOLEAN` value false. `ORD(FALSE)` is 0.

### NIL

```
NIL
```

The pointer value that points to nothing. It is compatible with every pointer type, with `ADDRESS` and with every procedure and class type. Its address is 0.

```modula2
IF p = NIL THEN NEW(p) END
```

See also: [EMPTY](#empty), [Pointer types](../language/03-types.md#pointer-types).

### EMPTY

```
EMPTY
```

The reference to no object, for variables of class types. See [Classes](../language/10-classes.md#empty).

## Storage procedures

### NEW

```
NEW(VAR p: pointer or object)
```

Allocates a new variable of the type that `p` points to, and stores its address in `p`. The memory is set to zero. For an object it does what [`CREATE`](#create) does.

| Parameter | Meaning |
|---|---|
| `p` | A variable of a pointer type or a class type |

Further arguments, which some dialects use for the tags of variant records, are accepted and ignored.

```modula2
TYPE Node = POINTER TO RECORD value: INTEGER; next: Node END;
VAR n: Node;
NEW(n); n^.value := 7; n^.next := NIL
```

#### Errors

- `NEW requires a pointer argument`
- `NEW requires a variable designator`
- `NEW requires a POINTER or class argument`

See also: [DISPOSE](#dispose), [Storage.ALLOCATE](08-exceptions-and-storage.md#storageallocate).

### DISPOSE

```
DISPOSE(VAR p: pointer or object)
```

Frees the variable that `p` points to, and sets `p` to `NIL`. For an object it does what [`DESTROY`](#destroy) does, and nothing if `p` is `EMPTY`. Free only memory that `NEW` allocated. Memory from `Storage.ALLOCATE` is freed with `Storage.DEALLOCATE`.

```modula2
DISPOSE(n)
```

#### Errors

- `DISPOSE requires a pointer argument`, `DISPOSE requires a variable designator`, `DISPOSE requires a POINTER or class argument`

See also: [NEW](#new), [DESTROY](#destroy).

### CREATE

```
CREATE(VAR obj: object)
CREATE(VAR obj: object; ClassName)
```

Makes an object of the variable's class, or of the class named, which inherits it. The class's `BEGIN` parts run. If there is no memory, `obj` is `EMPTY`. [Classes](../language/10-classes.md#create) describes it. A program may have a procedure `CREATE` of its own, which is then the one meant.

### DESTROY

```
DESTROY(VAR obj: object)
```

Runs the `FINALLY` parts of the object's class, frees the object and sets `obj` to `EMPTY`. It is not for the objects of `TRACED` classes. `EMPTY` raises `emptyException`.

## Ordinal procedures and functions

### INC

```
INC(VAR v: ordinal)
INC(VAR v: ordinal; n: whole number)
```

Adds 1, or `n`, to `v`. For an enumeration or a character, it moves `v` to the next value, or `n` values on.

```modula2
INC(count); INC(total, price); INC(ch)
```

#### Errors

- `INC expects 1 or 2 arguments`, `INC requires a variable designator`

See also: [DEC](#dec).

### DEC

```
DEC(VAR v: ordinal)
DEC(VAR v: ordinal; n: whole number)
```

Subtracts 1, or `n`, from `v`. On a `CARDINAL` at 0 it wraps around to `MAX(CARDINAL)`.

```modula2
DEC(s^.top)
```

#### Errors

- `DEC expects 1 or 2 arguments`, `DEC requires a variable designator`

See also: [INC](#inc).

### ORD

```
ORD(x: ordinal): CARDINAL
```

The ordinal number of `x`, which is the code of a character, 0 or 1 for a `BOOLEAN`, or the position of an enumeration value.

```modula2
ORD("A")        (* 65 *)
ORD(Wed)        (* 2, if Wed is the third value *)
```

See also: [CHR](#chr), [VAL](#val).

### CHR

```
CHR(n: whole number): CHAR
```

The character whose code is `n`.

```modula2
nl[0] := CHR(10)
```

See also: [ORD](#ord).

### VAL

```
VAL(T: type; x: expression): T
```

Converts `x` to type `T`. It converts between whole-number types, between whole and real numbers, and from a number to a character or an enumeration value.

| Example | Value |
|---|---|
| `VAL(INTEGER, r[1])` | A `CARDINAL64` register as an `INTEGER` |
| `VAL(Day, 3)` | The fourth value of `Day` |
| `VAL(ACHAR, 65)` | The 8-bit character `A` |
| `VAL(REAL, 7)` | 7.0 |
| `VAL(INTEGER, 7.9)` | 7 |
| `VAL(ADDRESS, n)` | The address held in the number `n` |

`VAL` converts the value. To reinterpret bits, use [`SYSTEM.CAST`](02-system-and-coroutines.md#cast).

See also: [ORD](#ord), [INT](#int), [FLOAT](#float).

### ODD

```
ODD(x: whole number): BOOLEAN
```

`TRUE` if `x` is odd.

```modula2
IF ODD(n) THEN ... END
```

### CAP

```
CAP(c: CHAR): CHAR
```

The capital form of a lower-case letter `a` to `z`. Any other character is returned unchanged, including letters outside ASCII.

```modula2
IF CAP(answer) = "Y" THEN ... END
```

### MIN

```
MIN(T: type): T
```

The smallest value of an ordinal or real type. For a set type, the smallest value of its base type.

```modula2
MIN(INTEGER)     (* -9223372036854775808 *)
MIN(Day)         (* Mon *)
```

#### Errors

- `MIN expects 1 argument`, `builtin type argument must name a type`

See also: [MAX](#max).

### MAX

```
MAX(T: type): T
```

The largest value of an ordinal or real type. For a set type, the largest value of its base type.

```modula2
MAX(CARDINAL)    (* 18446744073709551615 *)
ORD(MAX(Day)) + 1  (* the number of days *)
```

See also: [MIN](#min).

## Conversion functions

### FLOAT

```
FLOAT(x: number): REAL
```

Converts a whole number to `REAL`. A real argument is returned unchanged.

```modula2
average := FLOAT(total) / FLOAT(count)
```

See also: [LFLOAT](#lfloat), [TRUNC](#trunc).

### LFLOAT

```
LFLOAT(x: number): LONGREAL
```

Converts a whole number to `LONGREAL`. A real argument is returned unchanged.

### TRUNC

```
TRUNC(x: real): CARDINAL
```

The whole-number part of a real number, rounded towards zero. The result type is `CARDINAL`, so use `INT` for a value that may be negative.

```modula2
TRUNC(3.99)      (* 3 *)
```

See also: [INT](#int), [ENTIER](#entier).

### INT

```
INT(x: number): INTEGER
```

Converts a number to `INTEGER`. A real number is rounded towards zero.

```modula2
INT(-2.5)        (* -2 *)
INT(c)           (* a CARDINAL as an INTEGER *)
```

### ENTIER

```
ENTIER(x: real): LONGINT
```

Converts a real number to a whole number. In ISO Modula-2, `ENTIER` rounds down, towards minus infinity. In this implementation it uses the same conversion as `INT` and rounds towards zero, so `ENTIER(-2.5)` is -2. For rounding down, use [`MathLib0.entier`](09-pim-modules.md#mathlib0entier), which returns -3.

See also: [INT](#int).

## Array and string functions

### HIGH

```
HIGH(a: array): CARDINAL
```

The highest index of an array. For an open array parameter, whose indexes start at 0, it is one less than the number of elements.

```modula2
FOR i := 0 TO HIGH(a) DO s := s + a[i] END
```

See also: [LEN](#len), [Open arrays](../language/03-types.md#open-arrays).

### LEN

```
LEN(a: array): CARDINAL
```

The number of elements of an array, which is `HIGH(a) + 1` for an open array.

### LENGTH

```
LENGTH(s: ARRAY OF CHAR): CARDINAL
```

The length of the string in `s`, which is the number of characters before the first `0C`, or the size of the array if there is none. For a string literal the compiler computes it.

```modula2
IF LENGTH(name) = 0 THEN WriteString("(no name)") END
```

See also: [Strings.Length](06-strings-and-conversions.md#stringslength).

## Size functions

### SIZE

```
SIZE(x: variable or type): CARDINAL
```

The size in bytes of a variable or a type. It is a constant.

```modula2
SIZE(INTEGER)    (* 8 *)
SIZE(buffer)     (* the size of the array *)
```

#### Errors

- `SIZE requires a type name or a variable`

See also: [TSIZE](#tsize).

### TSIZE

```
TSIZE(T: type): CARDINAL
```

The size in bytes of a type. It is also exported by `SYSTEM`.

## Set procedures

### INCL

```
INCL(VAR s: set; x: element)
```

Adds the element `x` to the set `s`.

```modula2
INCL(gym, Fri)
```

#### Errors

- `INCL expects 2 arguments`, `INCL requires a SET variable designator`, `INCL element type is incompatible with the set's base type`

See also: [EXCL](#excl).

### EXCL

```
EXCL(VAR s: set; x: element)
```

Removes the element `x` from the set `s`.

```modula2
EXCL(gym, Sun)
```

See also: [INCL](#incl).

## Number functions

### ABS

```
ABS(x: number): same type
```

The absolute value of a whole or real number.

```modula2
ABS(-7)          (* 7 *)
ABS(x - y) < 1.0E-9
```

#### Errors

- `ABS expects 1 argument`

## Complex number functions

### CMPLX

```
CMPLX(re, im: real): COMPLEX
```

Builds a complex number from its real and imaginary parts. With `LONGREAL` arguments the result is `LONGCOMPLEX`.

```modula2
CONST i = CMPLX(0.0, 1.0);
```

#### Errors

- `CMPLX expects 2 arguments`

### RE

```
RE(z: COMPLEX): REAL
```

The real part of a complex number. For a `LONGCOMPLEX` the result is `LONGREAL`.

### IM

```
IM(z: COMPLEX): REAL
```

The imaginary part of a complex number.

## Program control

### HALT

```
HALT
HALT(code: whole number)
```

Ends the program. The module finalisers run, and the program then exits with status 1, or with `code` AND 255. No `EXCEPT` part runs.

```modula2
IF res # SeqFile.opened THEN WriteString("cannot write"); WriteLn; HALT(1) END
```

Do not use the codes -1, -3, -4, -5 or -6, which the `*Modula2` command interprets as its own results. [Ending a program](../guide/05-running-programs.md#ending-a-program) gives the details.

#### Errors

- `HALT expects 0 or 1 arguments`

See also: [How a program ends](../language/09-exceptions.md#how-a-program-ends).

### ASSERT

```
ASSERT(condition: BOOLEAN)
ASSERT(condition: BOOLEAN; value)
```

Raises an exception if `condition` is `FALSE`. The second argument is accepted and ignored. An unhandled assertion is reported as `failed ASSERT`.

```modula2
ASSERT(count <= Max)
```

`ASSERT(...);` may also appear as a declaration, between other declarations. There it is accepted and has no effect.

#### Errors

- `ASSERT expects 1 or 2 arguments`

## Class functions

### ISMEMBER

```
ISMEMBER(x, T): BOOLEAN
```

`TRUE` if the object `x` is of class `T` or of a class that inherits from `T`. Either argument may be an object or a class name. [Classes](../language/10-classes.md#ismember) describes it.

```modula2
IF ISMEMBER(figs[i], Box) THEN ... END
```

## Vector functions

These functions work on the [vector types](../language/03-types.md#vector-types) `REAL64X2` and `REAL32X4`.

### SUM

```
SUM(v: vector): lane type
```

The sum of the lanes of a vector.

```modula2
total := SUM(REAL64X2{1.5, 2.5})     (* 4.0 *)
```

#### Errors

- `SUM expects 1 argument`, `SUM requires a SIMD vector argument`

### DOT

```
DOT(a, b: vector): lane type
```

The dot product of two vectors of the same type, which is the sum of the products of their lanes.

#### Errors

- `DOT expects 2 arguments`, `DOT requires two SIMD vector arguments`, `DOT requires two vectors of the same type`

### FMA

```
FMA(a, b, c: vector): vector
```

`a * b + c`, lane by lane, with one rounding.

#### Errors

- `FMA expects 3 arguments`, `FMA requires SIMD vector arguments`, `FMA requires three vectors of the same type`

## Result-code functions

### SUCCEEDED

```
SUCCEEDED(code: whole number): BOOLEAN
```

`TRUE` if bit 31 of `code` is clear. This is the test for a Windows result code, and is kept for compatibility.

### FAILED

```
FAILED(code: whole number): BOOLEAN
```

`TRUE` if bit 31 of `code` is set.

## See also

- [Types](../language/03-types.md)
- [SYSTEM and COROUTINES](02-system-and-coroutines.md)
- [Expressions](../language/05-expressions.md)

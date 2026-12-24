# User-defined types

A **user-defined type** groups several named values, its **fields**, into one value. You declare it with `TYPE`, create values of it with `CREATE`, and access its fields with a dot. A user-defined type is a value, so assigning it copies all its fields. For values that are shared by reference and have methods, use a [class](09-classes.md) instead.

## Declaring a type

`TYPE` declares the fields of a type. Values of the type are then declared with `DIM` or created with `CREATE`.

### TYPE

```
TYPE name
    field AS type
    ...
END TYPE
```

`TYPE` declares a type. Each line inside it declares one field. The block ends with `END TYPE` or `ENDTYPE`.

| Field type | Notes |
|---|---|
| `INTEGER`, `LONG`, `SHORT`, `BYTE` | Held as a 64-bit integer. |
| `DOUBLE`, `SINGLE` | Held as a 64-bit floating-point number. |
| `STRING` | A managed string. |
| Another `TYPE` | A nested value, held inside this one. |

Each field occupies 8 bytes.

```fasterbasic
TYPE TPoint
    X AS INTEGER
    Y AS INTEGER
END TYPE

TYPE TPerson
    Name AS STRING
    Age AS INTEGER
END TYPE

TYPE TRect
    TopLeft AS TPoint
    BottomRight AS TPoint
END TYPE
```

Field names are matched without regard to case. Starting type names with `T` is a convention that distinguishes them from variables and keywords.

Errors: `Expected type name after TYPE`, `Expected AS after field name in TYPE declaration`, `Expected type name after AS in field declaration`, `Expected a field or END TYPE in a TYPE`, `Duplicate TYPE declaration`.

See also: [CREATE](#create), [WITH](#with), [CLASS](09-classes.md#class).

## Declaring values

```fasterbasic
DIM p AS TPoint
p.X = 10
p.Y = 20
PRINT p.X + p.Y
```

A new value has every numeric field 0 and every string field empty.

### CREATE

```
CREATE TypeName(value, value, ...)
CREATE TypeName(Field := value, Field := value, ...)
CREATE TypeName()
```

`CREATE` creates a value of a type in one expression.

- With **positional** arguments, the values are assigned to the fields in the order in which they are declared, and there must be one for each field.
- With **named** arguments, each is written `Field := value`, in any order. Fields that are not named are 0 or empty.
- With no arguments, every field is 0 or empty.

A call cannot mix positional and named arguments.

```fasterbasic
DIM a AS TPoint = CREATE TPoint(10, 20)
DIM b AS TPerson = CREATE TPerson(Age := 30, Name := "Ada")
DIM o AS TPoint = CREATE TPoint()
DIM r AS TRect
r.TopLeft = CREATE TPoint(0, 0)
```

Errors: `Expected type name after CREATE`, `Expected '(' after CREATE type name`, `Expected field name in named CREATE`, `Expected ':' in ':=' assignment`, `Expected ')' after CREATE arguments`, `Undefined TYPE in CREATE expression`.

See also: [NEW](09-classes.md#new).

## Fields

A field is written `value.field`. Fields of nested types and of array elements are accessed in the same way.

```fasterbasic
DIM r AS TRect
r.BottomRight.X = 640
r.BottomRight.Y = 480
PRINT r.BottomRight.X * r.BottomRight.Y
```

## Copying and comparing

Assigning one value of a type to another copies every field. Later changes to one do not affect the other.

```fasterbasic
DIM a AS TPoint = CREATE TPoint(1, 2)
DIM b AS TPoint
b = a
b.X = 99
PRINT a.X                   ' prints 1
```

Two values of the same type can be compared with `=` and `<>`. They are equal when every field is equal. String fields are compared by their text, and nested types field by field.

```fasterbasic
DIM a AS TPoint = CREATE TPoint(1, 2)
IF a = CREATE TPoint(1, 2) THEN PRINT "same"
```

## Arithmetic on types

When every field of a type is numeric and of the same kind, `+`, `-`, `*` and `/` work on whole values, field by field.

```fasterbasic
TYPE TVec3
    X AS DOUBLE
    Y AS DOUBLE
    Z AS DOUBLE
END TYPE
DIM u AS TVec3 = CREATE TVec3(1, 2, 3)
DIM v AS TVec3 = CREATE TVec3(10, 20, 30)
DIM w AS TVec3
w = u + v
PRINT w.X; " "; w.Y; " "; w.Z     ' prints 11 22 33
```

## Arrays of a type

```fasterbasic
DIM pts(100) AS TPoint
FOR i = 1 TO 100
    pts(i) = CREATE TPoint(i * 10, i * 20)
NEXT i
pts(5).X = 0
PRINT pts(6).Y              ' prints 120
```

## Types as parameters

A parameter whose type is a user-defined type refers to the caller's value, so a procedure can change its fields. A function can also return a value of a type.

```fasterbasic
SUB MoveRight(p AS TPoint, amount AS INTEGER)
    p.X = p.X + amount
END SUB

DIM here AS TPoint = CREATE TPoint(10, 20)
MoveRight here, 5
PRINT here.X                ' prints 15
```

## Setting several fields at once

A `WITH` block names a value once and then sets or reads several of its fields.

### WITH

```
WITH target
    .field = expression
    .method(arguments)
    statements
END WITH

DIM name AS type [= value] WITH
    .field = expression
END WITH
```

`WITH` lets you write `.field` for `target.field` inside its block. The target can be a variable, an object, an array element such as `pts(3)`, or a field such as `car.Motor`. Lines that start with a dot set a field or call a method of the target. In an expression, `.field` is the value of a field: `.y = .x + 1`. Both may stand inside an `IF`, a loop or any other block within the `WITH`. When one `WITH` is inside another, a dot means the target of the inner one. Other statements may be mixed with them. The block ends with `END WITH`.

A single-variable `DIM` can carry a `WITH` block, which runs immediately after the variable is created.

```fasterbasic
DIM p AS TPerson WITH
    .Name = "Grace"
    .Age = 45
END WITH

DIM pts(10) AS TPoint
WITH pts(3)
    .X = 7
    .Y = 8
END WITH
```

Errors: `Expected variable name after WITH`, `Expected member name after '.'`, `Expected '=' or '(' after member name in WITH block`, `WITH without END WITH`.

See also: [WITH and classes](09-classes.md#initialising-with-with).

## Packing a type for a worker

A value of a type can be packed with `MARSHALL` and sent to a [worker](12-workers.md), which unpacks it with `UNMARSHALL`.

## See also

- [Classes and objects](09-classes.md)
- [Types and variables](02-types-and-variables.md)
- [Workers](12-workers.md)

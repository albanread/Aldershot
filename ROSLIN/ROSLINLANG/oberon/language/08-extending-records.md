# Extending records

A record can be derived from another, with more fields. A variable of the first type, if it is a pointer, can then point to objects of either type.

| Before `RECORD` | |
|---|---|
| nothing | it cannot be extended |
| `EXTENSIBLE` | it can be extended |
| `ABSTRACT` | it can be extended, and there are no objects of this type itself |
| `LIMITED` | only the module that declares it can create objects of it |

## Procedures bound to a type

A procedure with a name and a type before its own name belongs to that type. The procedure that is called depends on the actual type of the object.

| After it | |
|---|---|
| `NEW` | the base type has no procedure of this name |
| nothing | it replaces the base type's, and cannot itself be replaced |
| `EXTENSIBLE` | it may be replaced |
| `ABSTRACT` | it has no statements, and must be replaced |
| `EMPTY` | it has no statements, and may be replaced |

```oberon
MODULE Shapes;
  IMPORT Out, Math;

  TYPE
    Shape = POINTER TO ABSTRACT RECORD next: Shape END;
    Square = POINTER TO RECORD (Shape) side: REAL END;
    Circle = POINTER TO RECORD (Shape) radius: REAL END;

  VAR all, s: Shape; q: Square; c: Circle;

  PROCEDURE (s: Shape) Area (): REAL, NEW, ABSTRACT;

  PROCEDURE (s: Square) Area (): REAL;
  BEGIN
    RETURN s.side * s.side
  END Area;

  PROCEDURE (c: Circle) Area (): REAL;
  BEGIN
    RETURN Math.pi * c.radius * c.radius
  END Area;

BEGIN
  NEW(q); q.side := 3; q.next := all; all := q;
  NEW(c); c.radius := 1; c.next := all; all := c;
  s := all;
  WHILE s # NIL DO
    Out.Real(s.Area(), 0);
    WITH s: Square DO Out.String(" a square of side "); Out.Real(s.side, 0)
    ELSE Out.String(" something round")
    END;
    Out.Ln; s := s.next
  END
END Shapes.
```

```text
3.141592653589793 something round
9.0 a square of side 3.0
```

`s.Area^()` within a procedure that replaces another calls the one that was replaced.

## What is it really?

| | |
|---|---|
| `s IS Square` | tests the type |
| `s(Square)` | the same pointer, as a `Square`, or a trap if it is not one |
| `WITH s: Square DO ... \| s: Circle DO ... ELSE ... END` | selects the first type that s has, and within that part s has that type |

A `WITH` without an `ELSE` causes a trap if s is none of them.

`ANYPTR` is a pointer to any record, and `ANYREC` is the type that every record extends.

## A record that is a parameter

Bound procedures can also belong to records that are not referred to by pointers. The first parameter then has `VAR` or `IN`: `PROCEDURE (VAR l: List) Add*`.

## The mistakes it finds

```oberon
MODULE Wrong2;
  TYPE
    Shape = POINTER TO ABSTRACT RECORD END;
    Square = POINTER TO RECORD (Shape) END;
  PROCEDURE (s: Shape) Area (): REAL, NEW, ABSTRACT;
END Wrong2.
```

```error
line 4: Square^ is not ABSTRACT, and has no Area of its own
```

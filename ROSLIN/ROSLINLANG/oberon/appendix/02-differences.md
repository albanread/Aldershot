# Differences

## From the report

The language is that of the Component Pascal language report, with these sizes:

- `INTEGER` and `LONGINT` both have 64 bits. In the report `INTEGER` has 32.
- `CHAR` has 32 bits, so that it can hold any character. In the report it has 16.
- `SET` has 64 elements. In the report it has 32.
- `INT32` is new, for files and C.

Where the report leaves something open:

- A sum that is too large wraps round. `SHORT`, and `INC` and `DEC` of a smaller type, cause a trap when a number does not fit.
- `NIL IS T` is `FALSE`. `NIL(T)` causes a trap.
- A procedure can be called, and a type named, before its declaration.
- Operands and parameters are evaluated from left to right.
- All variables are initialised to 0, and pointers to `NIL`.

## From BlackBox

The language is the same, but nothing else is. There is no framework, and there are no documents and no commands that run while the system does. Instead, a program is built, runs and ends. The library's modules are different.

## From Oberon-2

[Oberon-2 modules](../language/09-oberon-2.md) describes what such a program needs. `SYSTEM.CC`, `GETREG` and `PUTREG`, and the types `SYSTEM.BYTE` and `SYSTEM.PTR`, are not provided.

## From Modula-2

- A module is one file, not two, with marks for what others may use.
- There are no enumerations, subranges or variant records. Constants, checks and extended records replace them.
- `CARDINAL` is not provided. All integers are signed.
- Nothing is freed by hand.

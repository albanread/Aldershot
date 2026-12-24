# Low-level programming

Modula-2 hides the machine in ordinary code, but lets a program reach it when it must build a block of memory for a system call, read a structure that another program wrote, or work on the bits of a value. The facilities for this are in the module `SYSTEM`, which the compiler provides. This chapter explains how to use them. [SYSTEM and COROUTINES](../library/02-system-and-coroutines.md) lists every item of `SYSTEM`.

## Importing SYSTEM

`SYSTEM` is imported like any module, but it has no file:

```modula2
FROM SYSTEM IMPORT ADR, ADDRESS, CAST;
IMPORT SYSTEM;
```

A module that imports `SYSTEM` depends on the machine. Keep such code in a few small modules, so the rest of the program stays portable.

## Addresses

An `ADDRESS` is a 64-bit machine address. `ADR(v)` returns the address of a variable, and an `ADDRESS` can be assigned to and from any pointer type.

```modula2
FROM SYSTEM IMPORT ADR, ADDRESS;
TYPE Words = POINTER TO ARRAY [0..9] OF CARDINAL32;
VAR block: ARRAY [0..9] OF CARDINAL32; a: ADDRESS; w: Words;
a := ADR(block);
w := a;               (* now w^[i] is block[i] *)
```

Address arithmetic is done with the procedures `ADDADR`, `SUBADR` and `DIFADR`, or with the whole-number operators on an address converted with `VAL(CARDINAL, a)`:

```modula2
next := SYSTEM.ADDADR(a, 16);          (* 16 bytes further on *)
gap  := SYSTEM.DIFADR(b, a);           (* a signed number of bytes *)
```

A pointer to an address that the program received as a number, such as a register from a SWI, is created with `VAL`:

```modula2
VAR p: POINTER TO ARRAY [0..9] OF CARDINAL32; ev: CARDINAL64;
p := VAL(ADDRESS, ev);
```

`NIL` is the address 0. Dereferencing a pointer that is `NIL` raises `invalidLocation`, and dereferencing any other address that is not mapped causes a fault.

## Sizes

`SIZE(T)` and `TSIZE(T)` return the size of a type, or of a variable's type, in bytes. `TBITSIZE(T)` returns it in bits. They are constants that the compiler computes.

```modula2
r[5] := SIZE(dir);                      (* the size of a buffer, for a SWI *)
Storage.ALLOCATE(a, TSIZE(Node));
```

## Converting and reinterpreting

There are two ways to turn a value of one type into another:

| Form | What it does |
|---|---|
| `VAL(T, x)` | Converts the value. `VAL(INTEGER, 3.7)` is 3, `VAL(REAL, 3)` is 3.0, `VAL(Day, 2)` is the third value of the enumeration. |
| `CAST(T, x)` | Reinterprets the bits of `x` as a value of `T`, with no conversion. `CAST(CARDINAL64, 1.0)` is 3FF0000000000000H. |

`CAST` is from `SYSTEM`. Use it only when the two types have the same size and you mean the bits, as in this function, which tests the sign bit of a real number:

```modula2
FROM SYSTEM IMPORT CAST;
PROCEDURE IsNegative (x: REAL): BOOLEAN;
BEGIN
  RETURN CAST(CARDINAL64, x) >= 8000000000000000H
END IsNegative;
```

A constant can be built with `CAST`. For example, the module `SpecialReals` declares `Infinity = CAST(REAL, 7FF0000000000000H)`.

## Bytes, words and locations

| Type | Size | Use |
|---|---|---|
| `SYSTEM.LOC` | 1 byte | The smallest addressable unit. `ARRAY OF LOC` accepts raw data. |
| `SYSTEM.BYTE` | 1 byte | A byte of storage |
| `SYSTEM.WORD` | 8 bytes | A machine word |
| `SYSTEM.ADDRESS` | 8 bytes | An address |

The constants `SYSTEM.BITSPERLOC` (8), `SYSTEM.LOCSPERBYTE` (1) and `SYSTEM.LOCSPERWORD` (8) describe them.

For a buffer that RISC OS reads or writes, use `ARRAY OF ACHAR` for text and `ARRAY OF CARDINAL8` for bytes. RISC OS's blocks of 32-bit words are `ARRAY OF CARDINAL32`. The [SWIs](../riscos/01-swis.md) chapter shows this.

## Bits

`SYSTEM.SHIFT(x, n)` shifts the bits of `x` left by `n`, or right if `n` is negative. `SYSTEM.ROTATE(x, n)` rotates them. The result has the type of `x`. The operators `SHL`, `SHR`, `BAND`, `BOR`, `BXOR` and `BNOT` work on whole numbers too. See [Bit operators](05-expressions.md#bit-operators).

A set is another view of bits. `BITSET` holds 256 bits, and `INCL`, `EXCL` and `IN` work on single bits.

```modula2
IF ODD(flags) THEN ... END;               (* bit 0 *)
mask := SYSTEM.SHIFT(VAL(CARDINAL, 1), 12);
```

## Memory layout

- A record's fields are laid out in their order of declaration, each aligned to its size, as a C compiler on the same machine would lay out the same fields.
- An array's elements follow each other with no gaps.
- Whole numbers and real numbers are little-endian on both `aarch64` and `x86_64`.
- The fields of the arms of a variant record do not overlap.
- A set occupies 32 bytes, whatever its base type.

When a structure must match a layout defined elsewhere, such as a RISC OS block, declare it with the sized types `CARDINAL8`, `CARDINAL16`, `CARDINAL32` and `INTEGER32`, and check `SIZE` of the result.

## Assembly language

### ASM

```
PROCEDURE name ( formalParameters ) [ : ResultType ] ;
ASM
  assembly-language instructions
END name ;
```

A procedure's body may be written in the assembly language of the machine. The parameters are passed in registers according to the machine's calling convention, and the body must return with the machine's return instruction. On an `aarch64` machine the body is in the GNU assembler's AArch64 syntax, and on an `x86_64` machine it is in Intel syntax.

```modula2
PROCEDURE Add3 (a, b, c: CARDINAL): CARDINAL;
ASM
  add x0, x0, x1
  add x0, x0, x2
  ret
END Add3;
```

An `ASM` body works only on the machine it is written for. The library module `BigNum` has bodies in AArch64 assembly, and so it can be used on `aarch64` machines only.

## Run-time procedures

A procedure in a definition module can be declared with a link name, `["NM2.SWI.Call" EXTERNAL]`, to bind it to a procedure of the run-time system. Only the names that the run-time system provides can be bound. [External procedures](07-procedures.md#external-procedures) describes the form, and [Run-time modules](../library/13-runtime-modules.md) lists the modules that use it.

## See also

- [SYSTEM and COROUTINES](../library/02-system-and-coroutines.md)
- [SWIs](../riscos/01-swis.md)
- [Types](03-types.md)

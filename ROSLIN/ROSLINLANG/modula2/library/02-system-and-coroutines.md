# SYSTEM and COROUTINES

`SYSTEM` and `COROUTINES` are modules that the compiler provides itself. They have no definition module in the library. Import them in the usual way: `IMPORT SYSTEM;` or `FROM SYSTEM IMPORT ADR, ADDRESS;`. [Low-level programming](../language/12-low-level.md) explains how to use `SYSTEM`, and [Coroutines](../language/11-coroutines.md) explains coroutines.

## SYSTEM

### The types of SYSTEM

| Type | Size | Meaning |
|---|---|---|
| `ADDRESS` | 8 bytes | A machine address, compatible with every pointer type |
| `LOC` | 1 byte | The smallest addressable unit |
| `BYTE` | 1 byte | A byte of storage |
| `WORD` | 8 bytes | A machine word. The predefined `WORD`, without `SYSTEM.`, is 2 bytes. |
| `WORD16`, `WORD32`, `WORD64` | 2, 4, 8 bytes | Unsigned words of that width |
| `BITSET` | 32 bytes | A set of 0 to 255 |
| `ADRINT` | 8 bytes | A signed address difference |
| `ADRCARD`, `MACHINEWORD` | 8 bytes | An unsigned address value |
| `CARD8`, `CARD16`, `CARD32`, `CARD64` | 1, 2, 4, 8 bytes | The same as `CARDINAL8` to `CARDINAL64` |
| `INT8`, `INT16`, `INT32`, `INT64` | 1, 2, 4, 8 bytes | The same as `INTEGER8` to `INTEGER64` |
| `REAL64` | 8 bytes | The same as `REAL` |
| `REAL32` | 4 bytes | IEEE single precision, the same as `SHORTREAL` |
| `REAL16` | 2 bytes | IEEE half precision |
| `COMPLEX32`, `COMPLEX64` | 16 bytes | The same as `COMPLEX` |
| `BITSET32` | 4 bytes | The same as `CARDINAL32` |
| `CSIZE_T` | 8 bytes | The same as `CARDINAL64` |
| `COFF_T` | 8 bytes | The same as `INTEGER64` |
| `PROTECTION` | 8 bytes | A protection level |
| `VA_LIST`, `FUNC` | 8 bytes | Address-sized types for C interfaces |
| `PROCESS` | 8 bytes | A coroutine handle for `NEWPROCESS` and `TRANSFER` |

### The constants of SYSTEM

| Constant | Value | Meaning |
|---|---|---|
| `BITSPERLOC` | 8 | Bits in a `LOC` |
| `LOCSPERBYTE` | 1 | `LOC`s in a byte |
| `LOCSPERWORD` | 8 | `LOC`s in a `SYSTEM.WORD` |

### ADR

```
ADR(VAR v: any type): ADDRESS
```

The address of the variable `v`.

```modula2
FROM SYSTEM IMPORT ADR;
r[1] := SWI.Addr(ADR(buf))
```

See also: [Addresses](../language/12-low-level.md#addresses).

### CAST

```
CAST(T: type; x: expression): T
```

Reinterprets the bits of `x` as a value of type `T`, without conversion. `T` and the type of `x` should have the same size.

```modula2
FROM SYSTEM IMPORT CAST;
bits := CAST(CARDINAL64, 1.0);       (* 3FF0000000000000H *)
p := CAST(Node, a)                   (* an ADDRESS as a pointer *)
```

See also: [VAL](01-standard-identifiers.md#val).

### TSIZE

```
TSIZE(T: type): CARDINAL
```

The size of a type in bytes. It is also a standard identifier. See [TSIZE](01-standard-identifiers.md#tsize).

### TBITSIZE

```
TBITSIZE(T: type): CARDINAL
```

The size of a type in bits. For example, `TBITSIZE(CARDINAL32)` is 32.

### ADDADR

```
ADDADR(a: ADDRESS; n: whole number): ADDRESS
```

The address `n` bytes after `a`.

```modula2
next := SYSTEM.ADDADR(base, 16)
```

#### Errors

- `ADDADR/SUBADR expect 2 arguments`

### SUBADR

```
SUBADR(a: ADDRESS; n: whole number): ADDRESS
```

The address `n` bytes before `a`.

### DIFADR

```
DIFADR(a, b: ADDRESS): ADRINT
```

The number of bytes from `b` to `a`, that is `a - b`, as a signed number.

#### Errors

- `DIFADR expects 2 arguments`

### MAKEADR

```
MAKEADR(v: whole number): ADDRESS
```

Converts a number to an address.

```modula2
a := SYSTEM.MAKEADR(0)
```

#### Errors

- `MAKEADR expects at least 1 argument`

### SHIFT

```
SHIFT(x: whole number or set; n: INTEGER): type of x
```

Shifts the bits of `x` by `n` places, to the left if `n` is positive and to the right if it is negative. Bits shifted out are lost and zeros are shifted in. The width is the width of `x`'s type.

```modula2
mask := SYSTEM.SHIFT(VAL(CARDINAL32, 1), 5)    (* 32 *)
```

#### Errors

- `SHIFT expects 2 arguments`

See also: [ROTATE](#rotate), [SHL](../language/05-expressions.md#shl).

### ROTATE

```
ROTATE(x: whole number or set; n: INTEGER): type of x
```

Rotates the bits of `x` by `n` places, to the left if `n` is positive and to the right if it is negative. Bits shifted out at one end re-enter at the other. The width is the width of `x`'s type.

#### Errors

- `ROTATE expects 2 arguments`

### THROW

```
THROW(n: whole number)
```

Raises the language exception of `M2EXCEPTION` with the ordinal `n`. In a handler, `M2EXCEPTION.IsM2Exception()` is `TRUE`.

```modula2
IF x < 0 THEN SYSTEM.THROW(1) END     (* rangeException *)
```

#### Errors

- `THROW requires one argument`

### SYSTEM.NEWPROCESS

```
NEWPROCESS(body: PROC; workspace: ADDRESS; size: CARDINAL; VAR p: PROCESS)
```

Creates a coroutine. See [NEWPROCESS](../language/11-coroutines.md#newprocess).

### SYSTEM.TRANSFER

```
TRANSFER(VAR from: PROCESS; to: PROCESS)
```

Passes control from one coroutine to another. See [TRANSFER](../language/11-coroutines.md#transfer).

### SYSTEM.IOTRANSFER

```
IOTRANSFER(VAR from: PROCESS; to: PROCESS; vector: CARDINAL)
```

The PIM transfer on an interrupt. A call produces the compile error `Not yet implemented`.

### GetCurrentCoroutineId

A call produces the compile error `Not yet implemented`. Use `COROUTINES.CURRENT()`.

### Other names of SYSTEM

`SYSTEM` also declares these names, which other builds of the compiler use. This manual does not define their behaviour on ROSLIN, and programs should not call them: `PIN`, `UNPIN`, `GC_REGISTER`, `COLLECT`, `GCREPORT`, `OFFS`, `UNREFERENCED_PARAMETER`, `ASSERT`, `VA_START`, `VA_END`, `VA_ARG`, `PUSHREGISTERS`, `POPREGISTERS`, `SWAPENDIAN` and `BIGENDIAN`. `SYSTEM.ASSERT` is the same as the standard [ASSERT](01-standard-identifiers.md#assert).

## COROUTINES

### The types of COROUTINES

| Type | Meaning |
|---|---|
| `COROUTINE` | A coroutine handle, the same size as an address. It holds the same values as `SYSTEM.PROCESS`. |
| `INTERRUPTSOURCE` | An interrupt source, the size of a `CARDINAL` |

### COROUTINES.NEWCOROUTINE

```
NEWCOROUTINE(body: PROC; workspace: ADDRESS; size: CARDINAL; VAR c: COROUTINE [; prot: PROTECTION])
```

Creates a coroutine. See [NEWCOROUTINE](../language/11-coroutines.md#newcoroutine).

### COROUTINES.TRANSFER

```
TRANSFER(VAR from: COROUTINE; to: COROUTINE)
```

Passes control from one coroutine to another, as `SYSTEM.TRANSFER` does.

### COROUTINES.CURRENT

```
CURRENT(): COROUTINE
```

The coroutine that is running. See [CURRENT](../language/11-coroutines.md#current).

### COROUTINES.IOTRANSFER

A call produces the compile error `Not yet implemented`.

### ATTACH

```
ATTACH(source: INTERRUPTSOURCE)
```

A call produces the compile error `Not yet implemented`.

### DETACH

```
DETACH(source: INTERRUPTSOURCE)
```

A call produces the compile error `Not yet implemented`.

### IsATTACHED

```
IsATTACHED(source: INTERRUPTSOURCE): BOOLEAN
```

A call produces the compile error `Not yet implemented`.

### HANDLER

```
HANDLER(source: INTERRUPTSOURCE): COROUTINE
```

A call produces the compile error `Not yet implemented`.

### LISTEN

```
LISTEN(prot: PROTECTION)
```

A call produces the compile error `Not yet implemented`.

### PROT

```
PROT(): PROTECTION
```

A call produces the compile error `Not yet implemented`.

### COROUTINEDONE

A call produces the compile error `Not yet implemented`.

## See also

- [Low-level programming](../language/12-low-level.md)
- [Coroutines](../language/11-coroutines.md)
- [Standard identifiers](01-standard-identifiers.md)

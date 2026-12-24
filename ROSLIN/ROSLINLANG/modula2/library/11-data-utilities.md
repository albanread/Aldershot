# Data utilities

These modules from the shared library provide data structures and numerical tools that the ISO library lacks: a growable array, a hash map, sorting, hashing and checksums, large and exact numbers, money, the special values of real numbers, block memory operations and a memory allocator.

## Vector

A `Vector` is an array of `CARDINAL` cells that grows as needed. A cell can hold any 64-bit value, such as a count, an index or a pointer converted with `SYSTEM.CAST`. The vector owns only its cells, not what they point to. Reading out of range returns 0 and writing out of range is ignored.

### Vector.Vector

```
TYPE Vector;
```

An opaque vector. `Create` never returns `NIL`.

### Vector.Create

```
PROCEDURE Create (): Vector;
```

An empty vector.

### Vector.CreateCap

```
PROCEDURE CreateCap (cap: CARDINAL): Vector;
```

An empty vector with room for `cap` cells.

### Vector.Dispose

```
PROCEDURE Dispose (VAR v: Vector);
```

Frees the vector.

### Vector.Length

```
PROCEDURE Length (v: Vector): CARDINAL;
```

The number of cells in use.

### Vector.Capacity

```
PROCEDURE Capacity (v: Vector): CARDINAL;
```

The number of cells it has room for.

### Vector.IsEmpty

```
PROCEDURE IsEmpty (v: Vector): BOOLEAN;
```

`TRUE` if the length is 0.

### Vector.Reserve

```
PROCEDURE Reserve (v: Vector; cap: CARDINAL);
```

Makes room for at least `cap` cells.

### Vector.Clear

```
PROCEDURE Clear (v: Vector);
```

Sets the length to 0 but keeps the allocated cells.

### Vector.Push

```
PROCEDURE Push (v: Vector; x: CARDINAL);
```

Adds `x` at the end.

### Vector.Pop

```
PROCEDURE Pop (v: Vector): CARDINAL;
```

Removes and returns the last cell, or 0 if the vector is empty.

### Vector.Last

```
PROCEDURE Last (v: Vector): CARDINAL;
```

The last cell, or 0 if the vector is empty.

### Vector.Get

```
PROCEDURE Get (v: Vector; i: CARDINAL): CARDINAL;
```

Cell `i`, counting from 0, or 0 if `i` is out of range.

### Vector.Set

```
PROCEDURE Set (v: Vector; i, x: CARDINAL);
```

Sets cell `i` to `x`. Ignored if `i` is out of range.

### Vector.Insert

```
PROCEDURE Insert (v: Vector; i, x: CARDINAL);
```

Inserts `x` before cell `i`. If `i` equals the length, the value is added at the end.

### Vector.Remove

```
PROCEDURE Remove (v: Vector; i: CARDINAL): CARDINAL;
```

Removes cell `i`, moves the later cells down, and returns the removed value.

### Vector.Swap

```
PROCEDURE Swap (v: Vector; i, j: CARDINAL);
```

Exchanges cells `i` and `j`.

```modula2
v := Vector.Create();
FOR i := 1 TO 10 DO Vector.Push(v, i * i) END;
WriteCard(Vector.Get(v, 3), 1);     (* 16 *)
Vector.Dispose(v)
```

## StrMap

`StrMap` is a hash map from text keys to `CARDINAL` values. It copies and owns its keys, but does not own anything that its values may point to.

### StrMap.StrMap

```
TYPE StrMap; Iterator = CARDINAL;
```

An opaque map, and a position in a walk through it.

### StrMap.Create

```
PROCEDURE Create (): StrMap;
```

An empty map.

### StrMap.Dispose

```
PROCEDURE Dispose (VAR m: StrMap);
```

Frees the map and its keys.

### StrMap.Count

```
PROCEDURE Count (m: StrMap): CARDINAL;
```

The number of entries.

### StrMap.Clear

```
PROCEDURE Clear (m: StrMap);
```

Removes every entry.

### StrMap.Put

```
PROCEDURE Put (m: StrMap; key: ARRAY OF CHAR; value: CARDINAL);
```

Adds an entry, or changes the value of an existing key.

### StrMap.Get

```
PROCEDURE Get (m: StrMap; key: ARRAY OF CHAR; VAR value: CARDINAL): BOOLEAN;
```

Supplies the value of `key` and returns `TRUE`, or returns `FALSE` if the key is not present.

### StrMap.Has

```
PROCEDURE Has (m: StrMap; key: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if the key is present.

### StrMap.Remove

```
PROCEDURE Remove (m: StrMap; key: ARRAY OF CHAR): BOOLEAN;
```

Removes the key. Returns `TRUE` if it was present.

### StrMap.Iterate

```
PROCEDURE Iterate (m: StrMap): Iterator;
```

Starts a walk through the entries.

### StrMap.Next

```
PROCEDURE Next (m: StrMap; VAR it: Iterator; VAR key: ARRAY OF CHAR; VAR value: CARDINAL): BOOLEAN;
```

Supplies the next entry's key and value and returns `TRUE`, or returns `FALSE` when there are no more. Do not add or remove entries during a walk.

```modula2
m := StrMap.Create();
StrMap.Put(m, "width", 640); StrMap.Put(m, "height", 360);
it := StrMap.Iterate(m);
WHILE StrMap.Next(m, it, key, val) DO WriteString(key); WriteCard(val, 6); WriteLn END;
StrMap.Dispose(m)
```

## SortLib

`SortLib` sorts any sequence that can be reached by index. The program supplies procedures that compare, exchange or copy elements by their indexes, so the same sort works on arrays, parallel arrays or a file of records. Elements are numbered from 1 to `numItems`.

| Procedure | Callbacks | Extra slots | Stable |
|---|---|---|---|
| `QuickSort` | `lessEq`, `swap` | None | No |
| `HeapSort` | `lessEq`, `swap` | None | No |
| `ShellSort` | `lessEq`, `assign` | Index 0 as a temporary | No |
| `BinaryInsertSort` | `lessEq`, `assign` | Index 0 as a temporary | Yes |
| `MergeSort` | `lessEq`, `assign` | Indexes `numItems + 1` to `2 * numItems` | Yes |

The program must provide the extra slots. A sort that writes to a slot that does not exist corrupts memory.

### SortLib.LessEqProc

```
TYPE LessEqProc = PROCEDURE (CARDINAL, CARDINAL, BOOLEAN): BOOLEAN;
     SwapProc   = PROCEDURE (CARDINAL, CARDINAL);
     AssignProc = PROCEDURE (CARDINAL, CARDINAL);
```

`lessEq(a, b, eqAlso)` returns whether element `a` is less than element `b`, or less than or equal if `eqAlso` is `TRUE`. `swap(a, b)` exchanges two elements. `assign(a, b)` copies element `b` into element `a`.

### SortLib.QuickSort

```
PROCEDURE QuickSort (numItems: CARDINAL; lessEq: LessEqProc; swap: SwapProc);
```

Sorts by quicksort with a median pivot.

### SortLib.HeapSort

```
PROCEDURE HeapSort (numItems: CARDINAL; lessEq: LessEqProc; swap: SwapProc);
```

Sorts by heapsort.

### SortLib.ShellSort

```
PROCEDURE ShellSort (numItems: CARDINAL; lessEq: LessEqProc; assign: AssignProc);
```

Sorts by Shell's method with gaps of the form 3h+1.

### SortLib.BinaryInsertSort

```
PROCEDURE BinaryInsertSort (numItems: CARDINAL; lessEq: LessEqProc; assign: AssignProc);
```

Sorts by insertion, finding each place by binary search.

### SortLib.MergeSort

```
PROCEDURE MergeSort (numItems: CARDINAL; lessEq: LessEqProc; assign: AssignProc);
```

Sorts by merging.

```modula2
VAR a: ARRAY [1..100] OF INTEGER;

PROCEDURE Less (i, j: CARDINAL; eq: BOOLEAN): BOOLEAN;
BEGIN IF eq THEN RETURN a[i] <= a[j] END; RETURN a[i] < a[j] END Less;

PROCEDURE Swap (i, j: CARDINAL);
VAR t: INTEGER;
BEGIN t := a[i]; a[i] := a[j]; a[j] := t END Swap;

SortLib.QuickSort(100, Less, Swap)
```

## Hashing

### Hashing.FNV1a

```
PROCEDURE FNV1a (s: ARRAY OF CHAR): CARDINAL;
```

The 64-bit FNV-1a hash of the characters of `s` up to its `0C`. It is intended for hash tables and data checks, not for security.

### Hashing.FNV1aBytes

```
PROCEDURE FNV1aBytes (a: ADDRESS; n: CARDINAL): CARDINAL;
```

The FNV-1a hash of `n` bytes at address `a`.

## GenCRC

`GenCRC` computes the 32-bit CRC used by Zip, gzip, PNG and Ethernet (polynomial 0EDB88320H, reflected). Start with `CrcPrecondition`, fold in the data, and finish with `CrcPostcondition`.

### GenCRC.Crc32

```
TYPE Crc32 = CARDINAL;
CONST CrcPrecondition = 0FFFFFFFFH;
```

A CRC value, held in the low 32 bits, and the starting value.

### GenCRC.CrcByte

```
PROCEDURE CrcByte (b: BYTE; crc: Crc32): Crc32;
```

Folds one byte into the CRC.

### GenCRC.CrcBlock

```
PROCEDURE CrcBlock (data: ARRAY OF BYTE; crc: Crc32): Crc32;
```

Folds a whole array of bytes into the CRC.

### GenCRC.CrcBytes

```
PROCEDURE CrcBytes (data: ADDRESS; numBytes: CARDINAL; crc: Crc32): Crc32;
```

Folds `numBytes` bytes at address `data` into the CRC.

### GenCRC.CrcPostcondition

```
PROCEDURE CrcPostcondition (crc: Crc32): Crc32;
```

Finishes the CRC by inverting its bits.

### GenCRC.GenCRC

```
PROCEDURE GenCRC (data: ADDRESS; numBytes: CARDINAL): Crc32;
```

The CRC of `numBytes` bytes at `data`, in one call.

```modula2
crc := GenCRC.GenCRC(ADR(buf), n)
```

## BigNum

`BigNum` provides whole numbers of up to 10240 bits (`BigInt`) and exact fractions (`BigRat`). Its inner loops are written in AArch64 assembly language, so it can be used only on `aarch64` machines.

A result variable may be the same as an operand. For example, `Add(x, x, y)` is allowed.

### BigNum.BigInt

```
CONST Limbs = 160;
TYPE BigInt = RECORD neg: BOOLEAN; n: CARDINAL; d: ARRAY [0..Limbs-1] OF CARDINAL END;
     BigRat = RECORD num, den: BigInt END;
```

A `BigInt` is a sign and up to 160 64-bit digits. A `BigRat` is a fraction kept in lowest terms with a positive denominator.

### BigNum.SetCard

```
PROCEDURE SetCard (VAR x: BigInt; v: CARDINAL);
```

`x := v`.

### BigNum.Copy

```
PROCEDURE Copy (VAR dst: BigInt; VAR src: BigInt);
```

`dst := src`.

### BigNum.Cmp

```
PROCEDURE Cmp (VAR a, b: BigInt): INTEGER;
```

-1, 0 or 1 as `a` is less than, equal to or greater than `b`.

### BigNum.Add

```
PROCEDURE Add (VAR r, a, b: BigInt);
```

`r := a + b`.

### BigNum.Sub

```
PROCEDURE Sub (VAR r, a, b: BigInt);
```

`r := a - b`.

### BigNum.Mul

```
PROCEDURE Mul (VAR r, a, b: BigInt);
```

`r := a * b`.

### BigNum.MulCard

```
PROCEDURE MulCard (VAR x: BigInt; m: CARDINAL);
```

`x := x * m`.

### BigNum.DivMod

```
PROCEDURE DivMod (VAR q, r, a, b: BigInt);
```

`q := a DIV b` and `r := a MOD b`.

### BigNum.Div

```
PROCEDURE Div (VAR q, a, b: BigInt);
```

`q := a DIV b`, rounded towards zero.

### BigNum.Gcd

```
PROCEDURE Gcd (VAR g, a, b: BigInt);
```

The greatest common divisor of the magnitudes of `a` and `b`.

### BigNum.Print

```
PROCEDURE Print (VAR x: BigInt);
```

Writes `x` in decimal to the standard output.

### BigNum.RatSetCard

```
PROCEDURE RatSetCard (VAR r: BigRat; num: INTEGER; den: CARDINAL);
```

`r := num / den`.

### BigNum.RatSet

```
PROCEDURE RatSet (VAR r: BigRat; VAR num, den: BigInt);
```

`r := num / den`.

### BigNum.RatAdd

```
PROCEDURE RatAdd (VAR r, x, y: BigRat);
```

`r := x + y`.

### BigNum.RatMul

```
PROCEDURE RatMul (VAR r, x, y: BigRat);
```

`r := x * y`.

### BigNum.RatPrint

```
PROCEDURE RatPrint (VAR r: BigRat);
```

Writes `r` as `num` or `num/den`.

```modula2
VAR f: BigNum.BigInt; i: CARDINAL;
BigNum.SetCard(f, 1);
FOR i := 2 TO 50 DO BigNum.MulCard(f, i) END;
BigNum.Print(f)                  (* 50 factorial *)
```

## Money

`Money` does exact arithmetic on amounts of money with four decimal places. A `Money` value is an `INTEGER` holding the amount multiplied by 10000, so the rounding errors of binary fractions do not arise. The range is about plus or minus 922337203685477.

### Money.Money

```
CONST DecPlaces = 4; Scale = 10000; Half = 5000;
TYPE Money = INTEGER; Fraction = [0..Scale-1];
```

An amount of money, and a part of a unit in ten-thousandths.

### Money.IntToMoney

```
PROCEDURE IntToMoney (intVal: INTEGER): Money;
```

A whole number of units as money.

### Money.MoneyToInt

```
PROCEDURE MoneyToInt (num: Money): INTEGER;
```

The whole units, rounded towards zero.

### Money.MakeFraction

```
PROCEDURE MakeFraction (fract: Fraction): Money;
```

An amount of `fract` ten-thousandths of a unit.

### Money.GetFraction

```
PROCEDURE GetFraction (num: Money): Fraction;
```

The ten-thousandths of the magnitude of `num`.

### Money.MakeMoney

```
PROCEDURE MakeMoney (whole: INTEGER; fract: Fraction): Money;
```

The amount `whole.fract`, with the sign of `whole`.

### Money.RealToMoney

```
PROCEDURE RealToMoney (fltVal: REAL): Money;
```

A real number as money, truncated.

### Money.MoneyToReal

```
PROCEDURE MoneyToReal (num: Money): REAL;
```

Money as a real number.

### Money.Add

```
PROCEDURE Add (a, b: Money): Money;
```

`a + b`.

### Money.AddInt

```
PROCEDURE AddInt (a: Money; intVal: INTEGER): Money;
```

`a` plus a whole number of units.

### Money.Sub

```
PROCEDURE Sub (a, b: Money): Money;
```

`a - b`.

### Money.SubInt

```
PROCEDURE SubInt (a: Money; intVal: INTEGER): Money;
```

`a` minus a whole number of units.

### Money.Mul

```
PROCEDURE Mul (a, b: Money): Money;
```

`a * b`, rounded half up, through a 128-bit intermediate so that large values do not overflow.

### Money.MulInt

```
PROCEDURE MulInt (a: Money; intVal: INTEGER): Money;
```

`a` times a whole number.

### Money.Div

```
PROCEDURE Div (a, b: Money): Money;
```

`a / b`, rounded towards zero. If `b` is zero, the result is 0.

### Money.DivInt

```
PROCEDURE DivInt (a: Money; intVal: INTEGER): Money;
```

`a` divided by a whole number.

### Money.Neg

```
PROCEDURE Neg (a: Money): Money;
```

`-a`.

### Money.Abs

```
PROCEDURE Abs (a: Money): Money;
```

The absolute value.

### Money.Percent

```
PROCEDURE Percent (m: Money; fract: Fraction): Money;
```

`m * fract / 10000`.

### Money.MoneyToString

```
PROCEDURE MoneyToString (num: Money; places: CARDINAL; VAR str: ARRAY OF CHAR): BOOLEAN;
```

Writes `num` with `places` decimal places, at most 4, rounded half up. Returns `FALSE` if `str` is too small.

### Money.StringToMoney

```
PROCEDURE StringToMoney (str: ARRAY OF CHAR; VAR num: Money): BOOLEAN;
```

Reads an amount with an optional sign and an optional decimal part. Digits beyond the fourth decimal place are rounded half up. Returns `TRUE` only if the whole string is an amount.

```modula2
IF Money.StringToMoney("19.99", price) THEN
  total := Money.MulInt(price, 3);
  IF Money.MoneyToString(total, 2, s) THEN WriteString(s) END   (* 59.97 *)
END
```

## SpecialReals

`SpecialReals` provides the special values of IEEE double precision and tests for them.

### SpecialReals constants

| Constant | Value |
|---|---|
| `Infinity` | Positive infinity |
| `MinusInfinity` | Negative infinity |
| `NaN`, `QNaN` | A quiet NaN, with all fraction bits set |
| `SNaN` | A signalling NaN |
| `MinusZero` | -0.0 |

### SpecialReals.IsFinite

```
PROCEDURE IsFinite (R: REAL): BOOLEAN;
```

`TRUE` unless `R` is an infinity or a NaN.

### SpecialReals.IsNaN

```
PROCEDURE IsNaN (R: REAL): BOOLEAN;
```

`TRUE` if `R` is a NaN.

### SpecialReals.IsQNaN

```
PROCEDURE IsQNaN (R: REAL): BOOLEAN;
```

`TRUE` if `R` is a quiet NaN.

### SpecialReals.IsSNaN

```
PROCEDURE IsSNaN (R: REAL): BOOLEAN;
```

`TRUE` if `R` is a signalling NaN.

### SpecialReals.IsInfinity

```
PROCEDURE IsInfinity (R: REAL): BOOLEAN;
```

`TRUE` if `R` is an infinity of either sign.

### SpecialReals.IsPositiveInfinity

```
PROCEDURE IsPositiveInfinity (R: REAL): BOOLEAN;
```

`TRUE` if `R` is positive infinity.

### SpecialReals.IsNegativeInfinity

```
PROCEDURE IsNegativeInfinity (R: REAL): BOOLEAN;
```

`TRUE` if `R` is negative infinity.

### SpecialReals.IsMinusZero

```
PROCEDURE IsMinusZero (R: REAL): BOOLEAN;
```

`TRUE` if `R` has exactly the bits of -0.0.

## MemUtils

`MemUtils` fills, copies, searches and compares blocks of memory. The program is responsible for every address and length. Counts are in elements, which are bytes, 16-bit words, 32-bit words or 64-bit words as the name indicates. A count of 0 does nothing.

### MemUtils.FillMemBYTE

```
PROCEDURE FillMemBYTE (dest: ADDRESS; numBytes: CARDINAL; db: BYTE);
```

Fills `numBytes` bytes with `db`.

### MemUtils.FillMemWORD

```
PROCEDURE FillMemWORD (dest: ADDRESS; numWords: CARDINAL; dw: CARDINAL);
```

Fills `numWords` 16-bit words with the low 16 bits of `dw`.

### MemUtils.FillMemDWORD

```
PROCEDURE FillMemDWORD (dest: ADDRESS; numDwords: CARDINAL; dd: CARDINAL);
```

Fills 32-bit words.

### MemUtils.FillMemQWORD

```
PROCEDURE FillMemQWORD (dest: ADDRESS; numQwords: CARDINAL; dq: CARDINAL);
```

Fills 64-bit words.

### MemUtils.ZeroMem

```
PROCEDURE ZeroMem (dest: ADDRESS; numBytes: CARDINAL);
```

Sets `numBytes` bytes to zero.

### MemUtils.MoveMem

```
PROCEDURE MoveMem (dest, src: ADDRESS; numBytes: CARDINAL);
```

Copies `numBytes` bytes from `src` to `dest`. The blocks may overlap.

### MemUtils.MoveMemForward

```
PROCEDURE MoveMemForward (dest, src: ADDRESS; numBytes: CARDINAL);
```

Copies from the first byte up. Use it only when `dest` is not after `src`, or the blocks do not overlap.

### MemUtils.MoveMemBackward

```
PROCEDURE MoveMemBackward (dest, src: ADDRESS; numBytes: CARDINAL);
```

Copies from the last byte down. Use it only when `dest` is not before `src`, or the blocks do not overlap.

### MemUtils.ScanMemBYTE

```
PROCEDURE ScanMemBYTE (dest: ADDRESS; numBytes: CARDINAL; db: BYTE): CARDINAL;
```

The index of the first byte equal to `db`, or `numBytes` if there is none.

### MemUtils.ScanMemNeBYTE

```
PROCEDURE ScanMemNeBYTE (dest: ADDRESS; numBytes: CARDINAL; db: BYTE): CARDINAL;
```

The index of the first byte not equal to `db`, or `numBytes`.

### MemUtils.ScanMemWORD

```
PROCEDURE ScanMemWORD (dest: ADDRESS; numWords: CARDINAL; dw: CARDINAL): CARDINAL;
```

As `ScanMemBYTE`, for 16-bit words. `ScanMemNeWORD` is the "not equal" form.

### MemUtils.ScanMemNeWORD

```
PROCEDURE ScanMemNeWORD (dest: ADDRESS; numWords: CARDINAL; dw: CARDINAL): CARDINAL;
```

### MemUtils.ScanMemDWORD

```
PROCEDURE ScanMemDWORD (dest: ADDRESS; numDwords: CARDINAL; dd: CARDINAL): CARDINAL;
```

As `ScanMemBYTE`, for 32-bit words. `ScanMemNeDWORD` is the "not equal" form.

### MemUtils.ScanMemNeDWORD

```
PROCEDURE ScanMemNeDWORD (dest: ADDRESS; numDwords: CARDINAL; dd: CARDINAL): CARDINAL;
```

### MemUtils.ScanMemQWORD

```
PROCEDURE ScanMemQWORD (dest: ADDRESS; numQwords: CARDINAL; dq: CARDINAL): CARDINAL;
```

As `ScanMemBYTE`, for 64-bit words. `ScanMemNeQWORD` is the "not equal" form.

### MemUtils.ScanMemNeQWORD

```
PROCEDURE ScanMemNeQWORD (dest: ADDRESS; numQwords: CARDINAL; dq: CARDINAL): CARDINAL;
```

### MemUtils.CompMem

```
PROCEDURE CompMem (dest, src: ADDRESS; numBytes: CARDINAL): CARDINAL;
```

The index of the first byte at which the two blocks differ, or `numBytes` if they are the same.

### MemUtils.SecureZeroMem

```
PROCEDURE SecureZeroMem (dest: ADDRESS; numBytes: CARDINAL);
```

Sets the bytes to zero in a way that the optimiser does not remove. Use it to wipe passwords and keys.

### MemUtils.EqualCT

```
PROCEDURE EqualCT (a, b: ADDRESS; numBytes: CARDINAL): BOOLEAN;
```

`TRUE` if the two blocks are equal. It takes the same time whatever the contents, so it does not reveal where secrets differ.

## Heap

`Heap` is a memory allocator written in Modula-2. `Storage.ALLOCATE` and `Storage.DEALLOCATE` use it. Blocks are zeroed when allocated and aligned to 16 bytes, and each records its own size.

### Heap.Allocate

```
PROCEDURE Allocate (VAR p: ADDRESS; size: CARDINAL);
```

Allocates at least `size` bytes, set to zero. `p` is `NIL` if no memory is available.

### Heap.Deallocate

```
PROCEDURE Deallocate (VAR p: ADDRESS; size: CARDINAL);
```

Frees the block and sets `p` to `NIL`. `size` is not needed.

### Heap.Alloc

```
PROCEDURE Alloc (size: CARDINAL): ADDRESS;
```

A zeroed block of at least `size` bytes, or `NIL`.

### Heap.Free

```
PROCEDURE Free (p: ADDRESS);
```

Frees a block. `NIL` is ignored.

### Heap.BytesInUse

```
PROCEDURE BytesInUse (): CARDINAL;
```

The number of bytes currently allocated, including the headers of the blocks.

### Heap.Validate

```
PROCEDURE Validate (): BOOLEAN;
```

Checks the structure of the heap. Returns `TRUE` if it is intact.

## See also

- [Text utilities](10-text-utilities.md)
- [Exceptions, storage and processes](08-exceptions-and-storage.md#storage)
- [Low-level programming](../language/12-low-level.md)

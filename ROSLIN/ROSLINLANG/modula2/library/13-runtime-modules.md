# Run-time modules

The modules in this chapter are the foundations of the library. Their procedures are implemented by the run-time system inside `bin/modula2`, or turned by the compiler into machine instructions, and they are declared in definition modules with no implementation module. The ISO modules are written on top of them. Programs should use the ISO modules instead, which check their arguments and report errors. These modules are described so that their names are known and so that the few useful ones can be used with care.

## NM2Math

`NM2Math` provides the mathematical functions that the compiler turns into machine instructions or LLVM intrinsics. They do no checking. For example, `NM2Math.sqrt(-1.0)` returns a NaN, whereas `RealMath.sqrt` raises an exception. Each function exists in a `REAL` form and a `LONGREAL` form whose name starts with `L`, such as `sin` and `Lsin`.

### NM2Math constants

| Constant | Value |
|---|---|
| `pi` | 3.14159265358979323846 |
| `tau` | 6.28318530717958647693 |
| `piOver2` | 1.57079632679489661923 |
| `piOver4` | 0.78539816339744830962 |
| `e` | 2.71828182845904523536 |
| `sqrt2` | 1.41421356237309504880 |
| `sqrt1_2` | 0.70710678118654752440 |
| `ln2` | 0.69314718055994530942 |
| `ln10` | 2.30258509299404568402 |
| `log2e` | 1.44269504088896340736 |
| `log10e` | 0.43429448190325182765 |

### NM2Math functions

| `REAL` form | `LONGREAL` form | Result |
|---|---|---|
| `sin(x)`, `cos(x)`, `tan(x)` | `Lsin`, `Lcos`, `Ltan` | Trigonometric functions of an angle in radians |
| `arcsin(x)`, `arccos(x)`, `arctan(x)` | `Larcsin`, `Larccos`, `Larctan` | Inverse trigonometric functions |
| `arctan2(y, x)` | `Larctan2` | The angle of the point (x, y), from -π to π |
| `sqrt(x)` | `Lsqrt` | Square root |
| `exp(x)` | `Lexp` | e to the power x |
| `ln(x)` | `Lln` | Natural logarithm |
| `lg(x)` | `Llg` | Logarithm to base 2 |
| `log10(x)` | `Llog10` | Logarithm to base 10 |
| `log(x, base)` | `Llog` | Logarithm to any base |
| `pow(base, exponent)` | `Lpow` | Power |
| `exp2(x)` | `Lexp2` | 2 to the power x |
| `cbrt(x)` | `Lcbrt` | Cube root, also of a negative x |
| `expm1(x)` | `Lexpm1` | e to the power x, minus 1, accurate near 0 |
| `log1p(x)` | `Llog1p` | ln(1 + x), accurate near 0 |
| `sinh(x)`, `cosh(x)`, `tanh(x)` | `Lsinh`, `Lcosh`, `Ltanh` | Hyperbolic functions |
| `arcsinh(x)`, `arccosh(x)`, `arctanh(x)` | `Larcsinh`, `Larccosh`, `Larctanh` | Inverse hyperbolic functions |
| `floor(x)` | `Lfloor` | The largest whole number not above x, as a real |
| `ceil(x)` | `Lceil` | The smallest whole number not below x, as a real |
| `round(x)` | `Lround` | The nearest whole number, halves away from zero, as a real |
| `trunc(x)` | `Ltrunc` | The whole-number part, towards zero, as a real |
| `truncToInt(x)` | `LtruncToInt` | The whole-number part as an `INTEGER` |
| `truncToCard(x)` | `LtruncToCard` | The whole-number part as a `CARDINAL` |
| `hypot(x, y)` | `Lhypot` | The square root of x² + y², without overflow |
| `fmod(x, y)` | `Lfmod` | The remainder of x / y, with the sign of x |
| `copysign(x, y)` | `Lcopysign` | The magnitude of x with the sign of y |
| `sign(x)` | `Lsign` | -1, 0 or 1 |
| `min(x, y)`, `max(x, y)` | `Lmin`, `Lmax` | The lesser and the greater, ignoring a NaN |
| `degrees(x)` | `Ldegrees` | Radians to degrees |
| `radians(x)` | `Lradians` | Degrees to radians |

`Frexp(x, VAR e)`, `Ldexp(x, n)` and `Modf(x, VAR i)` split and build real numbers, as the C functions of those names do.

```modula2
IMPORT NM2Math;
angle := NM2Math.degrees(NM2Math.arctan2(dy, dx))
```

## NM2LowMath

`NM2LowMath` declares `Frexp`, `Ldexp` and `Modf` for `LONGREAL`, as `NM2Math` does. `LowReal` and `LowLong` use it.

## NM2RT

`NM2RT` is the run-time system's interface to exceptions and termination. `EXCEPTIONS`, `M2EXCEPTION` and `TERMINATION` are written on top of it. Its procedures are `AllocateExceptionSource`, `Raise`, `Reraise`, `CurrentExceptionNumber`, `CurrentExceptionSource`, `M2Source`, `IsCurrentExceptionSource`, `IsExceptionalExecution`, `ExceptionHandled`, `GetExceptionMessage`, `SortInts`, `HasHalted` and `IsTerminating`. It also declares `ComInit`, `ComUninit`, `ComGetMalloc`, `GuidEq` and `ComDrive`, which belong to Windows and are of no use on ROSLIN.

## NM2IO

`NM2IO` writes text and bytes to the standard output and error streams and reads the standard input. `StdChans` and `TermFile` are written on top of it. Its procedures are `WriteText`, `WriteErrText`, `WriteBytes`, `Flush`, `FlushErr`, `PeekChar`, `ConsumeChar` and `ReadText`.

## NM2File

`NM2File` opens, reads, writes and seeks in files by handle. `SeqFile`, `StreamFile` and `RndFile` are written on top of it. Its procedures are `Open`, `Close`, `Read`, `Write`, `Seek`, `Tell`, `Size`, `Flush`, `WriteText` and `ReadText`, and its open flags are `ReadFlag` (1), `WriteFlag` (2), `OldFlag` (4) and `NewFlag` (8). On ROSLIN the files are RISC OS files, reached through `OS_Find`, `OS_GBPB` and `OS_Args`.

## NM2ProgramArgs

`NM2ProgramArgs` provides the command-line arguments. `ProgramArgs` is written on top of it.

| Procedure | Result |
|---|---|
| `Count(): CARDINAL` | The number of arguments, with the program's name as argument 0 |
| `Copy(idx: CARDINAL; addr: ADDRESS; max: CARDINAL): CARDINAL` | Copies argument `idx` to the address `addr`, at most `max` bytes, and returns the number copied, or 0 if there is no such argument |

## NM2Storage

`NM2Storage` declares `Allocate` and `Deallocate`, which allocate and free memory in the run-time system.

## NM2SysClock

`NM2SysClock` declares one procedure.

### NM2SysClock.Now

```
PROCEDURE Now ["NM2.SysClock.Now" EXTERNAL] (dtAddr: SYSTEM.ADDRESS);
```

Fills a record at `dtAddr` with the current date and time, in UTC. The record has nine fields of 8 bytes each: year, month, day, hour, minute, second, hundredths of a second, the time zone (always 0) and a summer-time flag (always `FALSE`). A program can declare such a record itself:

```modula2
IMPORT NM2SysClock;
FROM SYSTEM IMPORT ADR;
TYPE Clock = RECORD year, month, day, hour, minute, second, fractions: CARDINAL;
                    zone: INTEGER; summer: BOOLEAN END;
VAR now: Clock;
NM2SysClock.Now(ADR(now))
```

On RISC OS the usual way to read the time is through SWIs. See [System recipes](../riscos/06-system-recipes.md#the-time-and-date).

## libc

`libc` declares two procedures with the names of C functions. They are provided by the run-time system, not by a C library.

### libc.printf

```
PROCEDURE printf ["libc.printf" EXTERNAL] (format: ARRAY OF CHAR; ...): INTEGER;
```

Writes `format` to the standard output. The further arguments are accepted but not inserted into the text, so `%d` and the other conversions are written unchanged. Use `STextIO` and `SWholeIO`, or `FormatString`, instead.

### libc.exit

```
PROCEDURE exit ["libc.exit" EXTERNAL] (code: INTEGER);
```

Ends the program with exit status `code`.

## XReal

`XReal` is the engine that formats real numbers for `RealStr`, `LongStr`, `RealConv` and `LongConv`. Its procedures are `power10`, `to_float`, `to_fixed`, `to_any` and `strcpy`, and its string type is `STR = ARRAY [0..63] OF CHAR`.

### XReal.power10

```
PROCEDURE power10 (e: CARDINAL; VAR ovr: BOOLEAN): LONGREAL;
```

10 to the power `e`. On overflow `ovr` is `TRUE` and the result is `MAX(LONGREAL)`.

### XReal.to_float

```
PROCEDURE to_float (r: LONGREAL; digs, round, max: INTEGER; exp: CHAR; tail, esig: BOOLEAN; VAR str: STR);
```

Formats `r` in scientific form with `digs` significant digits and an exponent that is a multiple of `round`, introduced by the letter `exp`. `tail` keeps trailing zeros, `esig` writes `+` in a positive exponent, and `max` is the largest number of significant digits.

### XReal.to_fixed

```
PROCEDURE to_fixed (r: LONGREAL; place, max: INTEGER; VAR str: STR);
```

Formats `r` in fixed-point form, rounded to `place` digits after the point.

### XReal.to_any

```
PROCEDURE to_any (r: LONGREAL; max: INTEGER; VAR str: STR; len: INTEGER);
```

Formats `r` in fixed-point form if it fits in `len` characters, and in scientific form otherwise.

### XReal.strcpy

```
PROCEDURE strcpy (fr: STR; VAR to: ARRAY OF CHAR);
```

Copies a formatted string into `to`.

## System_Memory

`System_Memory` declares `VirtualAlloc` and `VirtualFree`, two procedures with Windows names that the run-time system provides so that `Heap` can obtain memory for its blocks. On ROSLIN the run-time system implements them itself, and no Windows code is involved.

### System_Memory.VirtualAlloc

```
PROCEDURE VirtualAlloc (lpAddress: ADDRESS; dwSize: ADRCARD; flAllocationType: DWORD; flProtect: DWORD): ADDRESS;
```

Maps `dwSize` bytes of new memory that can be read and written, and returns its address, or `NIL` if the memory cannot be obtained. A `dwSize` of 0 returns `NIL`. The run-time system ignores `lpAddress`, `flAllocationType` and `flProtect`, which exist for the Windows form of the call.

```modula2
FROM System_Memory IMPORT VirtualAlloc, VirtualFree;
p := VirtualAlloc(NIL, 65536, 0, 0);
IF p # NIL THEN ok := VirtualFree(p, 0, 0) END
```

See also [System_Memory.VirtualFree](#system_memoryvirtualfree).

### System_Memory.VirtualFree

```
PROCEDURE VirtualFree (lpAddress: ADDRESS; dwSize: ADRCARD; dwFreeType: DWORD): INTEGER32;
```

Frees the whole block that `VirtualAlloc` returned at `lpAddress`. Returns 1 when the block is freed, and 0 when `lpAddress` is not the start of a block from `VirtualAlloc`. `dwSize` and `dwFreeType` are ignored.

See also [System_Memory.VirtualAlloc](#system_memoryvirtualalloc).

## See also

- [Mathematics](07-mathematics.md)
- [Low-level programming](../language/12-low-level.md)

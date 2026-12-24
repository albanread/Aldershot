# Differences from the standards

This appendix lists where Modula-2 on ROSLIN differs from the language of Wirth's fourth edition (PIM 4), from the ISO standard (ISO/IEC 10514-1), from MacModula2 on macOS and Windows, and from Modula-2 on BOX. A program written for another compiler usually needs only the changes listed here.

## Sizes and representations

| Item | This implementation | Usual elsewhere |
|---|---|---|
| `INTEGER`, `CARDINAL` | 64 bits | 16 or 32 bits |
| `CHAR` | 16 bits, a UTF-16 code unit | 8 bits |
| `REAL` | IEEE double precision, the same as `LONGREAL` | Single precision |
| `BITSET` and other sets | 256 bits, elements 0 to 255 | The machine word |
| Predefined `WORD` | 2 bytes | The machine word; `SYSTEM.WORD` is 8 bytes here |
| Variant record arms | Do not overlap | Overlap |

## Language rules that are more lenient

- Any whole-number value can be assigned to any whole-number variable, signed or unsigned, without `VAL`. The value is not checked against the target's range.
- An expression may mix `INTEGER` and `CARDINAL` operands, and whole and real operands, in which case the whole operand is converted to `REAL`.
- `EXIT` ends the innermost `WHILE`, `REPEAT` or `FOR` loop as well as `LOOP`.
- A pointer's field may be written `p.f` as well as `p^.f`.
- Enumerations with exactly the same members are the same type, and so are arrays with the same bounds and elements.
- `NIL` and `EMPTY` are one value, and either may be written for the other.
- A local module sees the names outside it without `IMPORT`.
- A function may be called as a statement, and its result is lost.

## Language rules that differ

- `/` on whole numbers is an unsigned division, which gives wrong results for negative operands. Use `DIV` for whole numbers.
- `DIV` rounds towards minus infinity and `MOD` has the sign of the divisor, as in PIM. `REM` has the sign of the dividend.
- `TRUNC` returns a `CARDINAL`. Use `INT` for a result that may be negative.
- `ENTIER` rounds towards zero, as `INT` does, not towards minus infinity. Use `MathLib0.entier` to round down.
- `CAP` changes only the letters `a` to `z`.
- Sets cannot be compared with `<=` and `>=` for inclusion. Write `s * t = s` to test that `s` is a subset of `t`.
- A `CONST` declaration cannot name a type, and a `VAR` declaration cannot give an initial value.
- `NEW` does not call a procedure `ALLOCATE` that is in scope, as PIM describes. It always uses the run-time system's allocator. `Storage.ALLOCATE` is a separate allocator.

- An open array of open arrays, `ARRAY OF ARRAY OF T`, is not supported. Give the inner array a type of its own: `ARRAY OF Row`.
- In a procedure an array passed by value is copied only if the procedure may change it, or something else may while it runs.

## Checks at run time

The compiler checks array indexes, `CASE` selectors without `ELSE`, division of whole numbers by zero and the dereferencing of `NIL`, and raises the matching ISO exception. It does not check:

- assignments to subrange variables, which ISO checks with `rangeException`;
- overflow of whole-number arithmetic, which ISO checks with `wholeValueException`;
- conversions with `VAL` that lose information.

## Exceptions

- A handler that reaches the end of its `EXCEPT` part, without `RETURN` or `RETRY`, has handled the exception, so the procedure returns normally. ISO passes the exception on in that case. End handlers with `RETURN` for code that behaves the same everywhere.
- The `EXCEPT` part cannot be divided into arms for particular exceptions. Names before a `:` are accepted but not tested, and every arm runs.
- `ASSERT` ignores its second argument and reports `failed ASSERT` with no message.
- `HALT` does not run the `FINALLY` parts of the procedures it leaves, but it does run the module finalisers.
- `EXCEPTIONS.CurrentNumber` returns the current exception's number for any source passed to it.

## Coroutines

- The workspace given to `NEWPROCESS` and `NEWCOROUTINE` is not used. Each coroutine has its own stack of the size requested, or of 64 KB if that is larger.
- `IOTRANSFER`, `ATTACH`, `DETACH`, `IsATTACHED`, `HANDLER`, `LISTEN`, `PROT`, `COROUTINEDONE` and `SYSTEM.GetCurrentCoroutineId` are compile errors, reported as `Not yet implemented`.
- The ISO module `Processes` has no implementation, and `Semaphores` never suspends, so `Claim` on a count of 0 raises an exception.

## Extensions

These features are not in PIM or ISO Modula-2:

- Classes, which are those of ISO/IEC 10514-3. [What is ours](../language/10-classes.md#what-is-ours) lists where they differ from it.
- The bit operators `BAND`, `BOR`, `BXOR`, `BNOT`, `SHL` and `SHR`.
- `FUNC` to call a function and discard its result.
- Line comments starting with `//`.
- Binary literals ending in `A`, such as `0101A`.
- Conditional compilation with `%IF`, `%ELSIF`, `%ELSE` and `%END`.
- Record and array constructors, such as `Point{3, 4}`.
- The vector types `REAL64X2` and `REAL32X4`, and `SUM`, `DOT` and `FMA`.
- The character types `ACHAR` and `UCHAR`, the literal suffixes `A` and `U`, and the exact-width types `INTEGER8` to `CARDINAL64`.
- `FROM M IMPORT *` and `IMPORT Local := M`.
- `CONST` parameters, and `OUT` and `INOUT` as spellings of `VAR`.
- `__LINE__`, `__FILE__` and `__FUNCTION__`.
- `ASM` bodies in the machine's assembly language.
- Enumeration members with explicit values, such as `(ok = 0, fail = 5)`.

## The library on ROSLIN

- `SysClock` does not compile, because its implementation needs Win32 modules. Read the time through SWIs.
- `WavFile` and `SmfFile` do not compile, because their implementations need the macOS module `Proc`.
- `FIO` sends every file to the console.
- `InOut.Done` is always `TRUE`.
- `StdIO.PushOutput` and the other redirections have no effect.
- `NumberIO.CardToStr`, `FpuIO.RealToStr` and `FpuIO.LongIntToStr` ignore their width parameters.
- `RealMath.pi` and `RealMath.exp1` have seven digits. `LongMath.pi` and `MathLib0.pi` have full precision.
- `LowReal` describes single precision, although `REAL` is double precision here. Use `LowLong` for `REAL` values.
- `LowLong.round` and `LowReal.round` truncate.
- `SeqFile.OpenWrite`, `SeqFile.Rewrite` and `StreamFile.Open` do not shorten an existing file.
- `libc.printf` does not substitute its arguments.
- `BigNum` works only on `aarch64` machines.
- `PathStr` handles Windows paths, not RISC OS names.

## Differences from MacModula2 on macOS and Windows

ROSLIN's compiler is MacModula2 built for 64-bit Linux, with the run-time system linked into `bin/modula2`. These parts of the upstream compiler are not available:

- Cocoa and Objective-C: message sends written `[receiver selector: argument]`, classes that are Objective-C classes, `CLASS PROCEDURE` methods and the `cocoa` and `selector` pragmas.
- COM interfaces: `INTERFACE`, `IMPLEMENTS` and interface IIDs.
- The Win32 binding modules and the `library/NewM2` definition modules.
- The driver `newm2` and its options. The `*Modula2` command has [its own options](../guide/02-the-modula2-command.md), and [builds programs](../guide/10-applications-and-the-wimp-library.md#building-a-program) with `-build` and `-app`.

The predefined directive names `WINDOWS` and `AMD64` are true on ROSLIN, because the compiler's base settings are those of 64-bit Windows. Test `RISCOS` instead, as [Predefined names](../language/02-conditional-compilation.md#predefined-names) describes.

## Differences from Modula-2 on BOX

The same compiler runs on BOX, ROSLIN's sister system, with these differences:

| Item | BOX | ROSLIN |
|---|---|---|
| `SWI.Regs` | Ten `CARDINAL32` | Ten `CARDINAL64` |
| Addresses for SWIs | Must be below 4 GB; `SWI.Addr` checks | Any address; `SWI.Addr` does not check |
| Program memory | A dynamic area | The process's heap |
| `SWI.Flags` | N, Z, C and V | V only |
| The Modula-2 shell, `*Modula2 -edit` | Present | Not present; the IDE replaces it |
| Where VDU graphics appear | The screen | GraphTask |

A program that passes addresses with `SWI.Addr(ADR(x))` and strings with `SWI.Str` runs on both.

## See also

- [Types](../language/03-types.md)
- [Exceptions and termination](../language/09-exceptions.md)
- [Reserved words and symbols](04-reserved-words.md)

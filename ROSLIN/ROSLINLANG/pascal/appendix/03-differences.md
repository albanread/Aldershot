# Differences

A program written for Turbo Pascal 5, or for HighSpeed Pascal on the Amiga, usually compiles unchanged, provided it does not use the machine directly. These are the places where it may not compile, or where it behaves differently. [Limits](02-limits.md) lists what is missing.

## From Turbo Pascal on the PC

| Turbo Pascal | ROSLIN |
|---|---|
| `and` and `or` stop when the result is known | Both sides are always evaluated, as with `{$B+}` |
| `Real` has 6 bytes, and `Extended` 10 | Both have 8 |
| A real is written with 10 digits and `E+00` | With 15 and `E+0000`, as `Double` was |
| Small sets take fewer bytes | All take 32 |
| `Seg`, `Ofs`, `Mem`, `Port`, `Intr`, `MsDos` | Not there |
| The `Crt` unit has `Window`, `Sound` and `TextMode` | Not there |
| `BlockRead` counts records of 128 bytes | It counts bytes |
| `Erase` and `Rename` take a file variable | Also a name |
| `IOResult` returns DOS's numbers, such as 2 | It returns the Amiga's, such as 205 |
| Run-time errors are 200 to 216 | They are 50 to 65. Division by zero is 55 |
| Names are `C:\DIR\FILE.TXT` | [Linux names, or the desktop's](../riscos/01-files-and-names.md) |
| Later versions have objects | Not there |

## From HighSpeed Pascal on the Amiga

| The Amiga | ROSLIN |
|---|---|
| The highest byte of a number comes first in memory | The lowest does. A variant record or a file of numbers shows the difference |
| A pointer has 4 bytes, and fits a `LongInt` | It has 8, and does not |
| `asm` contains instructions of the 68000 | Those of Arm or Intel |
| The units of the Amiga's own libraries | Not there |
| `Graph` draws on the Amiga's screen | In `!GraphTask` |

## From Free Pascal and Delphi

Those have developed a long way from this dialect. A program written for them must be reduced to what Turbo Pascal had: no classes, no `Break`, `const` parameters, `Result`, dynamic arrays, long strings, `//` comments or exceptions, and `Integer` has 16 bits here.

## ROSLIN's own

These are ROSLIN's additions: `Int64`, `Cardinal`, `LongWord`, the names with their size (`Int8` to `Int32`, `UInt8` to `UInt32`, `Float32`, `Float64`), `MaxInt64` and `MaxCardinal`, hexadecimal numbers of more than eight digits, and `DC.Q`. A program that is to run elsewhere should avoid them.

```pascal
program Where;
begin
  {$IFDEF ROSLIN}
  Writeln('on ROSLIN')
  {$ELSE}
  Writeln('somewhere else')
  {$ENDIF}
end.
```

```text
on ROSLIN
```

# The PIM modules

These modules provide the library interfaces of classic Modula-2, as used in Wirth's books and many older programs. They are small modules written on top of the ISO library, so they read and write the same default channels. New programs should prefer the ISO modules, which report errors more fully.

## ASCII

`ASCII` names control characters.

### ASCII constants

| Constant | Value | Character |
|---|---|---|
| `nul` | `CHR(0)` | Null, the string terminator |
| `bs` | `CHR(8)` | Backspace |
| `tab` | `CHR(9)` | Horizontal tab |
| `lf`, `nl`, `EOL` | `CHR(10)` | Linefeed, the line mark |
| `ff` | `CHR(12)` | Form feed |
| `cr` | `CHR(13)` | Carriage return |
| `nak` | `CHR(21)` | Negative acknowledge |
| `esc` | `CHR(27)` | Escape |
| `del` | `CHR(127)` | Delete |
| `eof` | `CHR(4)` | End of transmission, used as an end-of-file mark |

```modula2
FROM ASCII IMPORT tab;
WriteChar(tab)
```

## InOut

`InOut` is the console module of PIM.

### InOut.Done

```
VAR Done: BOOLEAN;
```

Set after each read. In this library it is always `TRUE`, so use `SIOResult.ReadResult()` to find out whether a read succeeded.

### InOut.termCH

```
VAR termCH: CHAR;
```

The character that the last `Read` read.

### InOut.EOL

```
CONST EOL = CHR(10);
```

The line mark.

### InOut.Read

```
PROCEDURE Read (VAR ch: CHAR);
```

Reads one character, as `STextIO.ReadChar` does.

### InOut.ReadString

```
PROCEDURE ReadString (VAR s: ARRAY OF CHAR);
```

Reads a string, as `STextIO.ReadString` does.

### InOut.ReadInt

```
PROCEDURE ReadInt (VAR n: INTEGER);
```

Reads a signed whole number, as `SWholeIO.ReadInt` does.

### InOut.ReadCard

```
PROCEDURE ReadCard (VAR n: CARDINAL);
```

Reads an unsigned whole number, as `SWholeIO.ReadCard` does.

### InOut.Write

```
PROCEDURE Write (ch: CHAR);
```

Writes one character.

### InOut.WriteLn

```
PROCEDURE WriteLn;
```

Writes a line mark.

### InOut.WriteString

```
PROCEDURE WriteString (s: ARRAY OF CHAR);
```

Writes a string.

### InOut.WriteInt

```
PROCEDURE WriteInt (n: INTEGER; w: CARDINAL);
```

Writes a signed whole number in a field of at least `w` characters.

### InOut.WriteCard

```
PROCEDURE WriteCard (n: CARDINAL; w: CARDINAL);
```

Writes an unsigned whole number in a field of at least `w` characters.

### InOut.WriteOct

```
PROCEDURE WriteOct (n: CARDINAL; w: CARDINAL);
```

Writes `n` in octal, right-aligned in a field of at least `w` characters.

### InOut.WriteHex

```
PROCEDURE WriteHex (n: CARDINAL; w: CARDINAL);
```

Writes `n` in hexadecimal with the capital digits `A` to `F`, right-aligned in a field of at least `w` characters, with no suffix.

```modula2
InOut.WriteHex(255, 4)     (* "  FF" *)
```

## StrIO

### StrIO.WriteString

```
PROCEDURE WriteString (s: ARRAY OF CHAR);
```

Writes a string to the default output.

### StrIO.WriteLn

```
PROCEDURE WriteLn;
```

Writes a line mark.

### StrIO.ReadString

```
PROCEDURE ReadString (VAR s: ARRAY OF CHAR);
```

Reads a string from the default input, as `STextIO.ReadString` does.

## StrLib

### StrLib.StrEqual

```
PROCEDURE StrEqual (a, b: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if the two strings are the same.

### StrLib.StrLen

```
PROCEDURE StrLen (s: ARRAY OF CHAR): CARDINAL;
```

The length of the string.

### StrLib.StrCopy

```
PROCEDURE StrCopy (src: ARRAY OF CHAR; VAR dest: ARRAY OF CHAR);
```

Copies `src` to `dest`.

## NumberIO

### NumberIO.WriteCard

```
PROCEDURE WriteCard (card: CARDINAL; width: CARDINAL);
```

Writes an unsigned whole number in a field of at least `width` characters.

### NumberIO.WriteInt

```
PROCEDURE WriteInt (int: INTEGER; width: CARDINAL);
```

Writes a signed whole number in a field of at least `width` characters.

### NumberIO.CardToStr

```
PROCEDURE CardToStr (card: CARDINAL; width: CARDINAL; VAR str: ARRAY OF CHAR);
```

Converts `card` to decimal text. The `width` is not used, so the text has no padding.

## FpuIO

`FpuIO` reads and writes real numbers and long whole numbers.

### FpuIO.ReadReal

```
PROCEDURE ReadReal (VAR x: REAL);
```

Reads a real number from the default input.

### FpuIO.WriteReal

```
PROCEDURE WriteReal (x: REAL; TotalWidth, FractionWidth: CARDINAL);
```

Writes `x` in fixed-point form with `FractionWidth` digits after the point, in a field of at least `TotalWidth` characters.

```modula2
FpuIO.WriteReal(3.14159, 8, 3)    (* "   3.142" *)
```

### FpuIO.RealToStr

```
PROCEDURE RealToStr (x: REAL; TotalWidth, FractionWidth: CARDINAL; VAR str: ARRAY OF CHAR);
```

Converts `x` to fixed-point text with `FractionWidth` digits after the point. `TotalWidth` is not used.

### FpuIO.StrToReal

```
PROCEDURE StrToReal (str: ARRAY OF CHAR; VAR x: REAL);
```

Converts the text in `str` to a real number.

### FpuIO.ReadLongReal

```
PROCEDURE ReadLongReal (VAR x: LONGREAL);
```

Reads a `LONGREAL` from the default input.

### FpuIO.WriteLongReal

```
PROCEDURE WriteLongReal (x: LONGREAL; TotalWidth, FractionWidth: CARDINAL);
```

As `WriteReal`, for `LONGREAL`.

### FpuIO.LongRealToStr

```
PROCEDURE LongRealToStr (x: LONGREAL; TotalWidth, FractionWidth: CARDINAL; VAR str: ARRAY OF CHAR);
```

As `RealToStr`, for `LONGREAL`.

### FpuIO.StrToLongReal

```
PROCEDURE StrToLongReal (str: ARRAY OF CHAR; VAR x: LONGREAL);
```

As `StrToReal`, for `LONGREAL`.

### FpuIO.WriteLongInt

```
PROCEDURE WriteLongInt (x: LONGINT; TotalWidth: CARDINAL);
```

Writes a `LONGINT` in a field of at least `TotalWidth` characters.

### FpuIO.LongIntToStr

```
PROCEDURE LongIntToStr (x: LONGINT; TotalWidth: CARDINAL; VAR str: ARRAY OF CHAR);
```

Converts `x` to decimal text. `TotalWidth` is not used.

### FpuIO.StrToLongInt

```
PROCEDURE StrToLongInt (str: ARRAY OF CHAR; VAR x: LONGINT);
```

Converts the text in `str` to a `LONGINT`.

## MathLib0

### MathLib0.pi

```
CONST pi = 3.1415926535897932384626433832795028841972;
```

π, to the full precision of `REAL`.

### MathLib0.sqrt

```
PROCEDURE sqrt (x: REAL): REAL;
```

As [RealMath.sqrt](07-mathematics.md#realmathsqrt).

### MathLib0.exp

```
PROCEDURE exp (x: REAL): REAL;
```

As [RealMath.exp](07-mathematics.md#realmathexp).

### MathLib0.ln

```
PROCEDURE ln (x: REAL): REAL;
```

As [RealMath.ln](07-mathematics.md#realmathln).

### MathLib0.sin

```
PROCEDURE sin (x: REAL): REAL;
```

As [RealMath.sin](07-mathematics.md#realmathsin).

### MathLib0.cos

```
PROCEDURE cos (x: REAL): REAL;
```

As [RealMath.cos](07-mathematics.md#realmathcos).

### MathLib0.tan

```
PROCEDURE tan (x: REAL): REAL;
```

As [RealMath.tan](07-mathematics.md#realmathtan).

### MathLib0.arctan

```
PROCEDURE arctan (x: REAL): REAL;
```

As [RealMath.arctan](07-mathematics.md#realmatharctan).

### MathLib0.entier

```
PROCEDURE entier (x: REAL): INTEGER;
```

The largest whole number not greater than `x`. For example, `entier(2.5)` is 2 and `entier(-2.5)` is -3.

## Builtins

`Builtins` provides a few mathematical functions under their C names.

### Builtins.sqrt

```
PROCEDURE sqrt (x: REAL): REAL;
```

The square root, as `RealMath.sqrt`.

### Builtins.exp

```
PROCEDURE exp (x: REAL): REAL;
```

e to the power `x`.

### Builtins.log

```
PROCEDURE log (x: REAL): REAL;
```

The natural logarithm, as `RealMath.ln`.

### Builtins.log10

```
PROCEDURE log10 (x: REAL): REAL;
```

The logarithm to base 10.

### Builtins.sin

```
PROCEDURE sin (x: REAL): REAL;
```

The sine.

### Builtins.cos

```
PROCEDURE cos (x: REAL): REAL;
```

The cosine.

### Builtins.tan

```
PROCEDURE tan (x: REAL): REAL;
```

The tangent.

### Builtins.fabs

```
PROCEDURE fabs (x: REAL): REAL;
```

The absolute value.

### Builtins.pow

```
PROCEDURE pow (base, exponent: REAL): REAL;
```

`base` to the power `exponent`, as `RealMath.power`.

### Builtins.sqrtl

```
PROCEDURE sqrtl (x: LONGREAL): LONGREAL;
```

The `LONGREAL` forms `sqrtl`, `expl`, `logl`, `log10l`, `sinl`, `cosl`, `tanl`, `fabsl` and `powl` behave as the forms without `l` do, and use `LongMath`.

### Builtins.expl

```
PROCEDURE expl (x: LONGREAL): LONGREAL;
```

### Builtins.logl

```
PROCEDURE logl (x: LONGREAL): LONGREAL;
```

### Builtins.log10l

```
PROCEDURE log10l (x: LONGREAL): LONGREAL;
```

### Builtins.sinl

```
PROCEDURE sinl (x: LONGREAL): LONGREAL;
```

### Builtins.cosl

```
PROCEDURE cosl (x: LONGREAL): LONGREAL;
```

### Builtins.tanl

```
PROCEDURE tanl (x: LONGREAL): LONGREAL;
```

### Builtins.fabsl

```
PROCEDURE fabsl (x: LONGREAL): LONGREAL;
```

### Builtins.powl

```
PROCEDURE powl (base, exponent: LONGREAL): LONGREAL;
```

## FIO

`FIO` declares a file interface, but in this library every file is the console. `OpenToRead` returns `StdIn` and `OpenToWrite` returns `StdOut`, whatever the name, and the write procedures write to the default output. Use [SeqFile](05-channels-and-files.md#seqfile) for real files.

### FIO.File

```
TYPE File = CARDINAL;
VAR StdIn, StdOut, StdErr: File;
```

A file handle. `StdIn` is 0, `StdOut` is 1 and `StdErr` is 2.

### FIO.WriteChar

```
PROCEDURE WriteChar (f: File; ch: CHAR);
```

Writes a character to the default output.

### FIO.WriteString

```
PROCEDURE WriteString (f: File; s: ARRAY OF CHAR);
```

Writes a string to the default output.

### FIO.WriteLine

```
PROCEDURE WriteLine (f: File);
```

Writes a line mark.

### FIO.WriteCardinal

```
PROCEDURE WriteCardinal (f: File; c: CARDINAL);
```

Writes an unsigned whole number with no padding.

### FIO.FlushBuffer

```
PROCEDURE FlushBuffer (f: File);
```

Does nothing, because output is not buffered.

### FIO.Close

```
PROCEDURE Close (f: File);
```

Does nothing.

### FIO.IsNoError

```
PROCEDURE IsNoError (f: File): BOOLEAN;
```

Returns `TRUE`.

### FIO.EOF

```
PROCEDURE EOF (f: File): BOOLEAN;
```

Returns `TRUE`.

### FIO.OpenToWrite

```
PROCEDURE OpenToWrite (fname: ARRAY OF CHAR): File;
```

Returns `StdOut`.

### FIO.OpenToRead

```
PROCEDURE OpenToRead (fname: ARRAY OF CHAR): File;
```

Returns `StdIn`.

## StdIO

### StdIO.Read

```
PROCEDURE Read (VAR ch: CHAR);
```

Reads one character from the default input.

### StdIO.Write

```
PROCEDURE Write (ch: CHAR);
```

Writes one character to the default output.

### StdIO.PushOutput

```
TYPE ProcWrite = PROCEDURE (CHAR);
PROCEDURE PushOutput (p: ProcWrite);
```

Accepted, but has no effect, because `Write` always writes to the default output.

### StdIO.PopOutput

```
PROCEDURE PopOutput;
```

Has no effect.

### StdIO.PushInput

```
TYPE ProcRead = PROCEDURE (VAR CHAR);
PROCEDURE PushInput (p: ProcRead);
```

Has no effect.

### StdIO.PopInput

```
PROCEDURE PopInput;
```

Has no effect.

## M2RTS

### M2RTS.Length

```
PROCEDURE Length (a: ARRAY OF CHAR): CARDINAL;
```

The length of the string.

### M2RTS.Halt

```
PROCEDURE Halt (message: ARRAY OF CHAR; file: ARRAY OF CHAR; function: ARRAY OF CHAR; line: CARDINAL);
```

Ends the program as `HALT` does. The message, file, function and line are not printed.

### M2RTS.ExitOnHalt

```
PROCEDURE ExitOnHalt (code: INTEGER);
```

Has no effect.

## See also

- [Text input and output](03-text-io.md)
- [Mathematics](07-mathematics.md)

# Number input and output

These ISO modules read and write numbers as text, and raw data as bytes. As with the text modules, the modules whose names start with `S` work on the default channels and the others take a channel as their first parameter.

| Default channels | Any channel | Values |
|---|---|---|
| `SWholeIO` | `WholeIO` | `INTEGER` and `CARDINAL` |
| `SRealIO` | `RealIO` | `REAL` |
| `SLongIO` | `LongIO` | `LONGREAL` |
| `SRawIO` | `RawIO` | Raw bytes |

## Field widths

The write procedures take a `width`, which is the minimum number of characters to write. A shorter number is padded with spaces on the left, so it is right-aligned in its field. A number that needs more characters than `width` is written in full.

The whole-number procedures write no padding when `width` is 0 or 1. The real-number procedures write one space before the number when `width` is 0, so give them a width of 1 to write the number with no padding.

```modula2
WriteInt(42, 6)      (* "    42" *)
WriteInt(42, 0)      (* "42" *)
WriteFixed(2.5, 1, 0)  (* " 2.5" *)
```

## The forms of numbers

A whole number is read in this form, after any leading spaces:

```
[ "+" | "-" ] digit { digit }
```

A `CARDINAL` has no sign. A real number is read in this form:

```
[ "+" | "-" ] digit { digit } [ "." { digit } ] [ "E" [ "+" | "-" ] digit { digit } ]
```

A read stops at the first character that cannot continue the number, and leaves it to be read next. The read result is then `allRight`, `outOfRange` if the value cannot be held, `wrongFormat` if the characters are not a number, or `endOfLine` or `endOfInput` if there was nothing to read. On `wrongFormat` the characters are not removed, so call `SkipLine` before reading again.

## SWholeIO

### SWholeIO.ReadInt

```
PROCEDURE ReadInt (VAR int: INTEGER);
```

Skips spaces, then reads a signed whole number from the default input into `int`. The read result is set as described in [the forms of numbers](#the-forms-of-numbers).

```modula2
ReadInt(guess);
IF SIOResult.ReadResult() # allRight THEN SkipLine; WriteString("That is not a number.") END
```

### SWholeIO.WriteInt

```
PROCEDURE WriteInt (int: INTEGER; width: CARDINAL);
```

Writes `int` in decimal to the default output, in a field of at least `width` characters.

### SWholeIO.ReadCard

```
PROCEDURE ReadCard (VAR card: CARDINAL);
```

Skips spaces, then reads an unsigned whole number from the default input into `card`.

### SWholeIO.WriteCard

```
PROCEDURE WriteCard (card: CARDINAL; width: CARDINAL);
```

Writes `card` in decimal to the default output, in a field of at least `width` characters.

```modula2
WriteString("The box has been up for "); WriteCard(r[0] DIV 100, 1); WriteString(" s")
```

## WholeIO

### WholeIO.ReadInt

```
PROCEDURE ReadInt (cid: IOChan.ChanId; VAR int: INTEGER);
```

As [SWholeIO.ReadInt](#swholeioreadint), on the channel `cid`.

### WholeIO.WriteInt

```
PROCEDURE WriteInt (cid: IOChan.ChanId; int: INTEGER; width: CARDINAL);
```

As [SWholeIO.WriteInt](#swholeiowriteint), on the channel `cid`.

### WholeIO.ReadCard

```
PROCEDURE ReadCard (cid: IOChan.ChanId; VAR card: CARDINAL);
```

As [SWholeIO.ReadCard](#swholeioreadcard), on the channel `cid`.

### WholeIO.WriteCard

```
PROCEDURE WriteCard (cid: IOChan.ChanId; card: CARDINAL; width: CARDINAL);
```

As [SWholeIO.WriteCard](#swholeiowritecard), on the channel `cid`.

## Writing real numbers

Real numbers are written in one of four forms.

| Procedure | Form | Parameters |
|---|---|---|
| `WriteFixed` | Fixed point, such as `3.14` | `place`: the number of digits after the point. A negative `place` rounds to the left of the point. |
| `WriteFloat` | Scientific, with one digit before the point and an exponent after `E` | `sigFigs`: the number of significant digits |
| `WriteEng` | Engineering: as `WriteFloat`, with an exponent that is a multiple of three and one to three digits before the point | `sigFigs` |
| `WriteReal` | Fixed point if the number fits in `width`, otherwise scientific | |

An infinite value is written as `+inf.` or `-inf.`. The procedures use the same conversions as `RealStr`. See [Strings and conversions](06-strings-and-conversions.md#realstr).

```modula2
FROM SRealIO IMPORT WriteFixed;
WriteFixed(3.14159, 2, 0)        (* "3.14" *)
WriteFixed(2.5, 0, 6)            (* the value rounded to a whole number, in 6 characters *)
```

## SRealIO

### SRealIO.ReadReal

```
PROCEDURE ReadReal (VAR real: REAL);
```

Skips spaces, then reads a real number from the default input into `real`.

### SRealIO.WriteFloat

```
PROCEDURE WriteFloat (real: REAL; sigFigs: CARDINAL; width: CARDINAL);
```

Writes `real` in scientific form with `sigFigs` significant digits, in a field of at least `width` characters.

### SRealIO.WriteEng

```
PROCEDURE WriteEng (real: REAL; sigFigs: CARDINAL; width: CARDINAL);
```

Writes `real` in engineering form with `sigFigs` significant digits, in a field of at least `width` characters.

### SRealIO.WriteFixed

```
PROCEDURE WriteFixed (real: REAL; place: INTEGER; width: CARDINAL);
```

Writes `real` in fixed-point form, rounded to `place` digits after the point, in a field of at least `width` characters.

```modula2
WriteString("Average "); WriteFixed(Mean(total, count), 2, 1)
```

### SRealIO.WriteReal

```
PROCEDURE WriteReal (real: REAL; width: CARDINAL);
```

Writes `real` in fixed-point form if it fits in `width` characters, and otherwise in scientific form.

## RealIO

### RealIO.ReadReal

```
PROCEDURE ReadReal (cid: IOChan.ChanId; VAR real: REAL);
```

As [SRealIO.ReadReal](#srealioreadreal), on the channel `cid`.

### RealIO.WriteFloat

```
PROCEDURE WriteFloat (cid: IOChan.ChanId; real: REAL; sigFigs: CARDINAL; width: CARDINAL);
```

As [SRealIO.WriteFloat](#srealiowritefloat), on the channel `cid`.

### RealIO.WriteEng

```
PROCEDURE WriteEng (cid: IOChan.ChanId; real: REAL; sigFigs: CARDINAL; width: CARDINAL);
```

As [SRealIO.WriteEng](#srealiowriteeng), on the channel `cid`.

### RealIO.WriteFixed

```
PROCEDURE WriteFixed (cid: IOChan.ChanId; real: REAL; place: INTEGER; width: CARDINAL);
```

As [SRealIO.WriteFixed](#srealiowritefixed), on the channel `cid`.

### RealIO.WriteReal

```
PROCEDURE WriteReal (cid: IOChan.ChanId; real: REAL; width: CARDINAL);
```

As [SRealIO.WriteReal](#srealiowritereal), on the channel `cid`.

## SLongIO

`SLongIO` has the procedures of `SRealIO` for `LONGREAL` values. Because `REAL` and `LONGREAL` are the same in this implementation, the two modules produce the same results.

### SLongIO.ReadReal

```
PROCEDURE ReadReal (VAR real: LONGREAL);
```

Reads a real number from the default input.

### SLongIO.WriteFloat

```
PROCEDURE WriteFloat (real: LONGREAL; sigFigs: CARDINAL; width: CARDINAL);
```

Writes `real` in scientific form to the default output.

### SLongIO.WriteEng

```
PROCEDURE WriteEng (real: LONGREAL; sigFigs: CARDINAL; width: CARDINAL);
```

Writes `real` in engineering form to the default output.

### SLongIO.WriteFixed

```
PROCEDURE WriteFixed (real: LONGREAL; place: INTEGER; width: CARDINAL);
```

Writes `real` in fixed-point form to the default output.

### SLongIO.WriteReal

```
PROCEDURE WriteReal (real: LONGREAL; width: CARDINAL);
```

Writes `real` in fixed-point or scientific form to the default output.

## LongIO

### LongIO.ReadReal

```
PROCEDURE ReadReal (cid: IOChan.ChanId; VAR real: LONGREAL);
```

Reads a real number from the channel `cid`.

### LongIO.WriteFloat

```
PROCEDURE WriteFloat (cid: IOChan.ChanId; real: LONGREAL; sigFigs: CARDINAL; width: CARDINAL);
```

Writes `real` in scientific form to the channel `cid`.

### LongIO.WriteEng

```
PROCEDURE WriteEng (cid: IOChan.ChanId; real: LONGREAL; sigFigs: CARDINAL; width: CARDINAL);
```

Writes `real` in engineering form to the channel `cid`.

### LongIO.WriteFixed

```
PROCEDURE WriteFixed (cid: IOChan.ChanId; real: LONGREAL; place: INTEGER; width: CARDINAL);
```

Writes `real` in fixed-point form to the channel `cid`.

### LongIO.WriteReal

```
PROCEDURE WriteReal (cid: IOChan.ChanId; real: LONGREAL; width: CARDINAL);
```

Writes `real` in fixed-point or scientific form to the channel `cid`.

## Raw input and output

Raw operations move bytes without interpreting them as text. Use them with files opened with the `raw` flag.

### SRawIO.Read

```
PROCEDURE Read (VAR to: ARRAY OF SYSTEM.LOC);
```

Reads bytes from the default input into `to`, as many as it holds.

### SRawIO.Write

```
PROCEDURE Write (from: ARRAY OF SYSTEM.LOC);
```

Writes the bytes of `from` to the default output.

### RawIO.Read

```
PROCEDURE Read (cid: IOChan.ChanId; VAR to: ARRAY OF SYSTEM.LOC);
```

Reads bytes from the channel `cid` into `to`.

```modula2
VAR header: ARRAY [0..15] OF SYSTEM.LOC;
RawIO.Read(cid, header)
```

### RawIO.Write

```
PROCEDURE Write (cid: IOChan.ChanId; from: ARRAY OF SYSTEM.LOC);
```

Writes the bytes of `from` to the channel `cid`.

## See also

- [Text input and output](03-text-io.md)
- [Strings and conversions](06-strings-and-conversions.md)
- [Channels and files](05-channels-and-files.md)

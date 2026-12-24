# Strings and conversions

A string in Modula-2 is an array of `CHAR`. Its value runs up to the first `0C`, or to the end of the array if there is no `0C`. The ISO module `Strings` copies, joins, searches and compares strings in such arrays, `CharClass` classifies characters, and the conversion modules convert numbers to strings and back.

All the procedures that write a string into a `VAR` array truncate the string if the array is too small, and add a `0C` if there is room. Each has a `Can...All` partner in `Strings` that reports in advance whether the whole string will fit.

## Strings

### Strings.String1

```
TYPE String1 = ARRAY [0..0] OF CHAR;
```

A one-character string, for passing a single `CHAR` value where a string is expected:

```modula2
VAR one: Strings.String1;
one[0] := ch; Strings.Append(one, word)
```

### Strings.Length

```
PROCEDURE Length (stringVal: ARRAY OF CHAR): CARDINAL;
```

The number of characters in the string, as returned by the standard function `LENGTH`.

```modula2
IF Strings.Length(name) > 20 THEN ... END
```

### Strings.Assign

```
PROCEDURE Assign (source: ARRAY OF CHAR; VAR destination: ARRAY OF CHAR);
```

Copies `source` to `destination`.

```modula2
Strings.Assign("Nothing to do", msg)
```

### Strings.Extract

```
PROCEDURE Extract (source: ARRAY OF CHAR; startIndex, numberToExtract: CARDINAL;
                   VAR destination: ARRAY OF CHAR);
```

Copies at most `numberToExtract` characters of `source`, starting at index `startIndex`, to `destination`.

```modula2
Strings.Extract("Modula-2", 0, 6, s)     (* s = "Modula" *)
```

### Strings.Delete

```
PROCEDURE Delete (VAR stringVar: ARRAY OF CHAR; startIndex, numberToDelete: CARDINAL);
```

Removes at most `numberToDelete` characters from `stringVar`, starting at `startIndex`.

### Strings.Insert

```
PROCEDURE Insert (source: ARRAY OF CHAR; startIndex: CARDINAL; VAR destination: ARRAY OF CHAR);
```

Inserts `source` into `destination` before the character at `startIndex`.

```modula2
s := "Modula"; Strings.Insert("-2", 6, s)   (* "Modula-2" *)
```

### Strings.Replace

```
PROCEDURE Replace (source: ARRAY OF CHAR; startIndex: CARDINAL; VAR destination: ARRAY OF CHAR);
```

Copies `source` over the characters of `destination` from `startIndex` onwards. It stops at the end of `source` or at the end of the string in `destination`, so it never lengthens the string.

### Strings.Append

```
PROCEDURE Append (source: ARRAY OF CHAR; VAR destination: ARRAY OF CHAR);
```

Adds `source` to the end of `destination`.

```modula2
IntToStr(count, opts); Strings.Append(" to do", opts)
```

### Strings.Concat

```
PROCEDURE Concat (source1, source2: ARRAY OF CHAR; VAR destination: ARRAY OF CHAR);
```

Joins `source1` and `source2` and copies the result to `destination`. `destination` may be the same variable as `source1`.

```modula2
Concat("Hello, ", e.value, t); Concat(t, "!", t)
```

### Strings.CanAssignAll

```
PROCEDURE CanAssignAll (sourceLength: CARDINAL; VAR destination: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if a string of `sourceLength` characters fits in `destination`.

### Strings.CanExtractAll

```
PROCEDURE CanExtractAll (sourceLength, startIndex, numberToExtract: CARDINAL;
                         VAR destination: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `Extract` with these values would copy all `numberToExtract` characters.

### Strings.CanDeleteAll

```
PROCEDURE CanDeleteAll (stringLength, startIndex, numberToDelete: CARDINAL): BOOLEAN;
```

`TRUE` if `Delete` with these values would remove all `numberToDelete` characters.

### Strings.CanInsertAll

```
PROCEDURE CanInsertAll (sourceLength, startIndex: CARDINAL; VAR destination: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `Insert` would insert the whole source without truncation.

### Strings.CanReplaceAll

```
PROCEDURE CanReplaceAll (sourceLength, startIndex: CARDINAL; VAR destination: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `Replace` would copy the whole source.

### Strings.CanAppendAll

```
PROCEDURE CanAppendAll (sourceLength: CARDINAL; VAR destination: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `Append` would add the whole source.

### Strings.CanConcatAll

```
PROCEDURE CanConcatAll (source1Length, source2Length: CARDINAL; VAR destination: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `Concat` would fit both strings in `destination`.

### Strings.CompareResults

```
TYPE CompareResults = (less, equal, greater);
```

The result of `Compare`.

### Strings.Compare

```
PROCEDURE Compare (stringVal1, stringVal2: ARRAY OF CHAR): CompareResults;
```

Compares two strings character by character, by their codes. A string that is a prefix of the other is the lesser.

```modula2
IF Strings.Compare(a, b) = Strings.less THEN ... END
```

### Strings.Equal

```
PROCEDURE Equal (stringVal1, stringVal2: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if the two strings are the same.

```modula2
IF Strings.Equal(command, "quit") THEN done := TRUE END
```

### Strings.FindNext

```
PROCEDURE FindNext (pattern, stringToSearch: ARRAY OF CHAR; startIndex: CARDINAL;
                    VAR patternFound: BOOLEAN; VAR posOfPattern: CARDINAL);
```

Searches `stringToSearch` for `pattern`, forwards from `startIndex`. If it is found, `patternFound` is `TRUE` and `posOfPattern` is its index.

```modula2
Strings.FindNext(",", line, 0, found, at);
IF found THEN Strings.Extract(line, 0, at, first) END
```

### Strings.FindPrev

```
PROCEDURE FindPrev (pattern, stringToSearch: ARRAY OF CHAR; startIndex: CARDINAL;
                    VAR patternFound: BOOLEAN; VAR posOfPattern: CARDINAL);
```

Searches backwards from `startIndex` for `pattern`.

### Strings.FindDiff

```
PROCEDURE FindDiff (stringVal1, stringVal2: ARRAY OF CHAR;
                    VAR differenceFound: BOOLEAN; VAR posOfDifference: CARDINAL);
```

Finds the first index at which the two strings differ.

### Strings.Capitalize

```
PROCEDURE Capitalize (VAR stringVar: ARRAY OF CHAR);
```

Changes the letters `a` to `z` in the string to capitals.

## CharClass

`CharClass` classifies characters. Its tests cover the ASCII range only, so an accented letter is not classed as a letter.

### CharClass.IsNumeric

```
PROCEDURE IsNumeric (ch: CHAR): BOOLEAN;
```

`TRUE` for `0` to `9`.

### CharClass.IsLetter

```
PROCEDURE IsLetter (ch: CHAR): BOOLEAN;
```

`TRUE` for `A` to `Z` and `a` to `z`.

### CharClass.IsUpper

```
PROCEDURE IsUpper (ch: CHAR): BOOLEAN;
```

`TRUE` for `A` to `Z`.

### CharClass.IsLower

```
PROCEDURE IsLower (ch: CHAR): BOOLEAN;
```

`TRUE` for `a` to `z`.

### CharClass.IsControl

```
PROCEDURE IsControl (ch: CHAR): BOOLEAN;
```

`TRUE` for the control characters, which are codes 0 to 31 and 128 to 159.

### CharClass.IsWhiteSpace

```
PROCEDURE IsWhiteSpace (ch: CHAR): BOOLEAN;
```

`TRUE` for the space and the tab.

## ConvTypes

### ConvTypes.ConvResults

```
TYPE ConvResults = (strAllRight, strOutOfRange, strWrongFormat, strEmpty);
```

The result of converting a string to a number.

| Value | Meaning |
|---|---|
| `strAllRight` | The string is a number of the right form, and the value can be held |
| `strOutOfRange` | The string has the right form but the value cannot be held |
| `strWrongFormat` | The string is not a number of the right form |
| `strEmpty` | The string contains only spaces |

### ConvTypes.ScanClass

```
TYPE ScanClass = (padding, valid, invalid, terminator);
```

The class of a character in a scan, reported by the `Scan...` procedures of the conversion modules.

### ConvTypes.ScanState

```
TYPE ScanState = PROCEDURE (CHAR, VAR ScanClass, VAR ScanState);
```

A state of a scanner. Call it with the next character, and it returns the character's class and the next state.

## WholeStr

### WholeStr.StrToInt

```
PROCEDURE StrToInt (str: ARRAY OF CHAR; VAR int: INTEGER; VAR res: ConvResults);
```

Skips leading spaces and converts a signed whole number in `str` to `int`. `res` reports whether the conversion succeeded.

```modula2
StrToInt(text, n, res);
IF res = strAllRight THEN ... END
```

### WholeStr.IntToStr

```
PROCEDURE IntToStr (int: INTEGER; VAR str: ARRAY OF CHAR);
```

Converts `int` to decimal text in `str`, with a `-` if it is negative.

```modula2
IntToStr(clicks, n); Declaritive.Set(w, "count", "text", n)
```

### WholeStr.StrToCard

```
PROCEDURE StrToCard (str: ARRAY OF CHAR; VAR card: CARDINAL; VAR res: ConvResults);
```

Skips leading spaces and converts an unsigned whole number in `str` to `card`.

### WholeStr.CardToStr

```
PROCEDURE CardToStr (card: CARDINAL; VAR str: ARRAY OF CHAR);
```

Converts `card` to decimal text in `str`.

## WholeConv

`WholeConv` is the low-level layer under `WholeStr`.

### WholeConv.ScanInt

```
PROCEDURE ScanInt (inputCh: CHAR; VAR chClass: ConvTypes.ScanClass; VAR nextState: ConvTypes.ScanState);
```

The start state of a scanner for signed whole numbers.

### WholeConv.FormatInt

```
PROCEDURE FormatInt (str: ARRAY OF CHAR): ConvResults;
```

The result that converting `str` to an `INTEGER` would give.

### WholeConv.ValueInt

```
PROCEDURE ValueInt (str: ARRAY OF CHAR): INTEGER;
```

The value of the signed whole number in `str`. If `str` is not well-formed, it raises an exception with the message `WholeConv.Exception`.

### WholeConv.LengthInt

```
PROCEDURE LengthInt (int: INTEGER): CARDINAL;
```

The number of characters in the decimal form of `int`.

### WholeConv.ScanCard

```
PROCEDURE ScanCard (inputCh: CHAR; VAR chClass: ConvTypes.ScanClass; VAR nextState: ConvTypes.ScanState);
```

The start state of a scanner for unsigned whole numbers.

### WholeConv.FormatCard

```
PROCEDURE FormatCard (str: ARRAY OF CHAR): ConvResults;
```

The result that converting `str` to a `CARDINAL` would give.

### WholeConv.ValueCard

```
PROCEDURE ValueCard (str: ARRAY OF CHAR): CARDINAL;
```

The value of the unsigned whole number in `str`, or the exception `WholeConv.Exception`.

### WholeConv.LengthCard

```
PROCEDURE LengthCard (card: CARDINAL): CARDINAL;
```

The number of characters in the decimal form of `card`.

### WholeConv.IsWholeConvException

```
PROCEDURE IsWholeConvException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `WholeConv`.

## RealStr

`RealStr` converts between `REAL` values and text. The real input and output modules use it.

### RealStr.StrToReal

```
PROCEDURE StrToReal (str: ARRAY OF CHAR; VAR real: REAL; VAR res: ConvResults);
```

Skips leading spaces and converts a real number in `str` to `real`. The number may have a sign, a fraction and an exponent, for example `-12`, `3.5` or `6.02E23`.

```modula2
StrToReal(t, x, res);
RETURN res = strAllRight
```

### RealStr.RealToFloat

```
PROCEDURE RealToFloat (real: REAL; sigFigs: CARDINAL; VAR str: ARRAY OF CHAR);
```

Converts `real` to scientific form with `sigFigs` significant digits, with one digit before the point and an exponent after `E`.

### RealStr.RealToEng

```
PROCEDURE RealToEng (real: REAL; sigFigs: CARDINAL; VAR str: ARRAY OF CHAR);
```

Converts `real` to engineering form, which is as `RealToFloat` but with one to three digits before the point and an exponent that is a multiple of three.

### RealStr.RealToFixed

```
PROCEDURE RealToFixed (real: REAL; place: INTEGER; VAR str: ARRAY OF CHAR);
```

Converts `real` to fixed-point form, rounded to `place` digits after the point.

```modula2
RealToFixed(x, 4, t)        (* four places after the point *)
```

### RealStr.RealToStr

```
PROCEDURE RealToStr (real: REAL; VAR str: ARRAY OF CHAR);
```

Converts `real` to fixed-point form if that fits in `str`, and to scientific form otherwise.

An infinite value is converted to `+inf.` or `-inf.` by all four procedures.

## LongStr

`LongStr` has the procedures of `RealStr` for `LONGREAL`. In this implementation `REAL` and `LONGREAL` are the same.

### LongStr.StrToReal

```
PROCEDURE StrToReal (str: ARRAY OF CHAR; VAR real: LONGREAL; VAR res: ConvResults);
```

As [RealStr.StrToReal](#realstrstrtoreal).

### LongStr.RealToFloat

```
PROCEDURE RealToFloat (real: LONGREAL; sigFigs: CARDINAL; VAR str: ARRAY OF CHAR);
```

As [RealStr.RealToFloat](#realstrrealtofloat).

### LongStr.RealToEng

```
PROCEDURE RealToEng (real: LONGREAL; sigFigs: CARDINAL; VAR str: ARRAY OF CHAR);
```

As [RealStr.RealToEng](#realstrrealtoeng).

### LongStr.RealToFixed

```
PROCEDURE RealToFixed (real: LONGREAL; place: INTEGER; VAR str: ARRAY OF CHAR);
```

As [RealStr.RealToFixed](#realstrrealtofixed).

### LongStr.RealToStr

```
PROCEDURE RealToStr (real: LONGREAL; VAR str: ARRAY OF CHAR);
```

As [RealStr.RealToStr](#realstrrealtostr).

## RealConv

`RealConv` is the low-level layer under `RealStr`.

### RealConv.ScanReal

```
PROCEDURE ScanReal (inputCh: CHAR; VAR chClass: ConvTypes.ScanClass; VAR nextState: ConvTypes.ScanState);
```

The start state of a scanner for real numbers.

### RealConv.FormatReal

```
PROCEDURE FormatReal (str: ARRAY OF CHAR): ConvResults;
```

The result that converting `str` to a real number would give.

### RealConv.ValueReal

```
PROCEDURE ValueReal (str: ARRAY OF CHAR): REAL;
```

The value of the real number in `str`. If `str` is not well-formed, it raises an exception with the message `RealConv.Exception`.

### RealConv.LengthFloatReal

```
PROCEDURE LengthFloatReal (real: REAL; sigFigs: CARDINAL): CARDINAL;
```

The number of characters that `RealToFloat` would produce.

### RealConv.LengthEngReal

```
PROCEDURE LengthEngReal (real: REAL; sigFigs: CARDINAL): CARDINAL;
```

The number of characters that `RealToEng` would produce.

### RealConv.LengthFixedReal

```
PROCEDURE LengthFixedReal (real: REAL; place: INTEGER): CARDINAL;
```

The number of characters that `RealToFixed` would produce.

### RealConv.IsRConvException

```
PROCEDURE IsRConvException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `RealConv`.

## LongConv

`LongConv` has the procedures of `RealConv` for `LONGREAL`.

### LongConv.ScanReal

```
PROCEDURE ScanReal (inputCh: CHAR; VAR chClass: ConvTypes.ScanClass; VAR nextState: ConvTypes.ScanState);
```

As [RealConv.ScanReal](#realconvscanreal).

### LongConv.FormatReal

```
PROCEDURE FormatReal (str: ARRAY OF CHAR): ConvResults;
```

As [RealConv.FormatReal](#realconvformatreal).

### LongConv.ValueReal

```
PROCEDURE ValueReal (str: ARRAY OF CHAR): LONGREAL;
```

As [RealConv.ValueReal](#realconvvaluereal).

### LongConv.LengthFloatReal

```
PROCEDURE LengthFloatReal (real: LONGREAL; sigFigs: CARDINAL): CARDINAL;
```

As [RealConv.LengthFloatReal](#realconvlengthfloatreal).

### LongConv.LengthEngReal

```
PROCEDURE LengthEngReal (real: LONGREAL; sigFigs: CARDINAL): CARDINAL;
```

As [RealConv.LengthEngReal](#realconvlengthengreal).

### LongConv.LengthFixedReal

```
PROCEDURE LengthFixedReal (real: LONGREAL; place: INTEGER): CARDINAL;
```

As [RealConv.LengthFixedReal](#realconvlengthfixedreal).

### LongConv.IsRConvException

```
PROCEDURE IsRConvException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `LongConv`.

## See also

- [Text utilities](10-text-utilities.md) for `ExStrings`, `StrUtil`, `StrBuf` and other string modules
- [Number input and output](04-number-io.md)
- [Character set](../appendix/05-character-set.md)

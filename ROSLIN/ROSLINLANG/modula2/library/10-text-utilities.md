# Text utilities

These modules come from the shared library of the compiler, in `lib.shareddef` and `lib.utildef`. They fill gaps in the ISO string handling: case-insensitive comparison, trimming and splitting, a string that grows, formatted output, number conversion in any base, and conversions to UTF-8, Base64 and hexadecimal. They are written in Modula-2 and work in the same way on every system.

Unless an entry says otherwise, a procedure that writes a string into a `VAR` array always ends it with `0C`, truncating it if the array is too small.

## ExStrings

### ExStrings.CompareResults

```
TYPE CompareResults = (less, equal, greater);
```

The result of `CompareI`.

### ExStrings.Length

```
PROCEDURE Length (s: ARRAY OF CHAR): CARDINAL;
```

The index of the first `0C`, or the size of the array if there is none.

### ExStrings.CompareI

```
PROCEDURE CompareI (s1, s2: ARRAY OF CHAR): CompareResults;
```

Compares two strings without regard to the case of the letters `a` to `z`.

### ExStrings.EqualI

```
PROCEDURE EqualI (s1, s2: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if the strings are the same apart from the case of letters.

```modula2
IF ExStrings.EqualI(answer, "yes") THEN ... END
```

### ExStrings.FindNextI

```
PROCEDURE FindNextI (pattern, stringToSearch: ARRAY OF CHAR; startIndex: CARDINAL;
                     VAR patternFound: BOOLEAN; VAR posOfPattern: CARDINAL);
```

Searches forwards from `startIndex` for `pattern`, without regard to case. An empty pattern is not found.

### ExStrings.AssignNullTerm

```
PROCEDURE AssignNullTerm (source: ARRAY OF CHAR; VAR destination: ARRAY OF CHAR);
```

Copies `source` to `destination` and always ends it with `0C`, truncating it if it does not fit.

### ExStrings.NullTerminate

```
PROCEDURE NullTerminate (VAR str: ARRAY OF CHAR);
```

Stores `0C` in the last element of `str`.

### ExStrings.Lowercase

```
PROCEDURE Lowercase (VAR str: ARRAY OF CHAR);
```

Converts the letters `A` to `Z` to lower case.

### ExStrings.Uppercase

```
PROCEDURE Uppercase (VAR str: ARRAY OF CHAR);
```

Converts the letters `a` to `z` to capitals.

### ExStrings.AppendChar

```
PROCEDURE AppendChar (ch: CHAR; VAR str: ARRAY OF CHAR);
```

Adds `ch` to the end of `str`, if there is room for it and the terminator.

### ExStrings.AppendCharCond

```
PROCEDURE AppendCharCond (ch: CHAR; VAR str: ARRAY OF CHAR);
```

Adds `ch` only if `str` is not empty and does not already end with `ch`. This is useful for adding a separator.

### ExStrings.AppendNum

```
PROCEDURE AppendNum (num: CARDINAL; VAR str: ARRAY OF CHAR);
```

Adds `num` in decimal.

### ExStrings.AppendHex

```
PROCEDURE AppendHex (num, digits: CARDINAL; VAR str: ARRAY OF CHAR);
```

Adds exactly `digits` hexadecimal digits of `num`, with leading zeros.

```modula2
s := "&"; ExStrings.AppendHex(0A7BH, 3, s)    (* "&A7B" *)
```

### ExStrings.FindAndReplace

```
PROCEDURE FindAndReplace (find, replace: ARRAY OF CHAR; VAR str: ARRAY OF CHAR): BOOLEAN;
```

Replaces the first occurrence of `find` in `str` with `replace`. Returns `TRUE` if a replacement was made.

### ExStrings.FindAndReplaceI

```
PROCEDURE FindAndReplaceI (find, replace: ARRAY OF CHAR; VAR str: ARRAY OF CHAR): BOOLEAN;
```

As `FindAndReplace`, searching without regard to case.

## StrUtil

### StrUtil.TrimLeft

```
PROCEDURE TrimLeft (s: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

`s` without its leading white space.

### StrUtil.TrimRight

```
PROCEDURE TrimRight (s: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

`s` without its trailing white space.

### StrUtil.Trim

```
PROCEDURE Trim (s: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

`s` without white space at either end.

```modula2
StrUtil.Trim("  hello  ", t)     (* "hello" *)
```

### StrUtil.IndexOf

```
PROCEDURE IndexOf (s, sub: ARRAY OF CHAR; from: CARDINAL): INTEGER;
```

The index of the first occurrence of `sub` in `s` at or after `from`, or -1.

### StrUtil.Contains

```
PROCEDURE Contains (s, sub: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `sub` occurs in `s`.

### StrUtil.StartsWith

```
PROCEDURE StartsWith (s, prefix: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `s` begins with `prefix`.

### StrUtil.EndsWith

```
PROCEDURE EndsWith (s, suffix: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` if `s` ends with `suffix`.

### StrUtil.Count

```
PROCEDURE Count (s, sub: ARRAY OF CHAR): CARDINAL;
```

The number of occurrences of `sub` in `s` that do not overlap.

### StrUtil.ReplaceAll

```
PROCEDURE ReplaceAll (s, from, to: ARRAY OF CHAR; VAR out: ARRAY OF CHAR): BOOLEAN;
```

Copies `s` to `out` with every occurrence of `from` replaced by `to`. Returns `FALSE`, instead of truncating, if `out` is too small.

### StrUtil.SplitCount

```
PROCEDURE SplitCount (s, sep: ARRAY OF CHAR): CARDINAL;
```

The number of parts that `s` has when divided at each `sep`. It is at least 1.

### StrUtil.SplitPart

```
PROCEDURE SplitPart (s, sep: ARRAY OF CHAR; index: CARDINAL; VAR part: ARRAY OF CHAR): BOOLEAN;
```

Copies part number `index`, counting from 0, to `part`. Returns `FALSE` if there is no such part.

```modula2
n := StrUtil.SplitCount("a,b,c", ",");          (* 3 *)
IF StrUtil.SplitPart("a,b,c", ",", 1, p) THEN ... END   (* p = "b" *)
```

## StrBuf

`StrBuf` is a string that grows as text is added to it. It is kept on the heap and always ends with `0C`.

### StrBuf.StrBuf

```
TYPE StrBuf;
```

An opaque string buffer.

### StrBuf.Create

```
PROCEDURE Create (): StrBuf;
```

Creates an empty buffer.

### StrBuf.Dispose

```
PROCEDURE Dispose (VAR b: StrBuf);
```

Frees the buffer.

### StrBuf.Clear

```
PROCEDURE Clear (b: StrBuf);
```

Empties the buffer.

### StrBuf.Length

```
PROCEDURE Length (b: StrBuf): CARDINAL;
```

The number of characters in the buffer.

### StrBuf.Append

```
PROCEDURE Append (b: StrBuf; s: ARRAY OF CHAR);
```

Adds a string.

### StrBuf.AppendCh

```
PROCEDURE AppendCh (b: StrBuf; c: CHAR);
```

Adds a character.

### StrBuf.AppendCard

```
PROCEDURE AppendCard (b: StrBuf; v: CARDINAL);
```

Adds an unsigned whole number in decimal.

### StrBuf.AppendInt

```
PROCEDURE AppendInt (b: StrBuf; v: INTEGER);
```

Adds a signed whole number in decimal.

### StrBuf.AppendBuf

```
PROCEDURE AppendBuf (b, other: StrBuf);
```

Adds the contents of another buffer.

### StrBuf.CharAt

```
PROCEDURE CharAt (b: StrBuf; i: CARDINAL): CHAR;
```

The character at index `i`, or `0C` if `i` is out of range.

### StrBuf.Ptr

```
PROCEDURE Ptr (b: StrBuf): ADDRESS;
```

The address of the buffer's text. It is valid until the buffer is next changed.

### StrBuf.ToStr

```
PROCEDURE ToStr (b: StrBuf; VAR s: ARRAY OF CHAR): BOOLEAN;
```

Copies the text to `s`. Returns `FALSE` if `s` is too small.

```modula2
b := StrBuf.Create();
StrBuf.Append(b, "x="); StrBuf.AppendCard(b, 42); StrBuf.AppendCh(b, ";");
IF StrBuf.ToStr(b, line) THEN WriteString(line) END;
StrBuf.Dispose(b)
```

## Conversions

`Conversions` converts whole numbers to text and back, in decimal or in any base from 2 to 16. The parsers skip leading spaces, accept a leading `+` (and `-` for signed numbers), stop at the first character that is not a digit, and never overflow, because a number that is too large is reported as a failure. The formatters right-align with spaces and never truncate a number.

### Conversions.StringToCard

```
PROCEDURE StringToCard (str: ARRAY OF CHAR; VAR pos: CARDINAL; VAR num: CARDINAL; VAR done: BOOLEAN);
```

Reads an unsigned number from `str` starting at index `pos`, and advances `pos` past it.

### Conversions.StrToCard

```
PROCEDURE StrToCard (buf: ARRAY OF CHAR; VAR num: CARDINAL): BOOLEAN;
```

Reads an unsigned number from the whole string.

### Conversions.CardToString

```
PROCEDURE CardToString (num, size: CARDINAL; VAR str: ARRAY OF CHAR; VAR pos: CARDINAL; VAR done: BOOLEAN);
```

Writes `num` into `str` at index `pos`, in a field of at least `size` characters, and advances `pos`.

### Conversions.CardToStr

```
PROCEDURE CardToStr (num: CARDINAL; VAR str: ARRAY OF CHAR): BOOLEAN;
```

Converts `num` to decimal text.

### Conversions.StringToInt

```
PROCEDURE StringToInt (str: ARRAY OF CHAR; VAR pos: CARDINAL; VAR num: INTEGER; VAR done: BOOLEAN);
```

Reads a signed number from `str` starting at index `pos`.

### Conversions.StrToInt

```
PROCEDURE StrToInt (buf: ARRAY OF CHAR; VAR num: INTEGER): BOOLEAN;
```

Reads a signed number from the whole string.

### Conversions.IntToString

```
PROCEDURE IntToString (num: INTEGER; size: CARDINAL; VAR str: ARRAY OF CHAR; VAR pos: CARDINAL; VAR done: BOOLEAN);
```

Writes `num` into `str` at index `pos`, in a field of at least `size` characters.

### Conversions.IntToStr

```
PROCEDURE IntToStr (num: INTEGER; VAR str: ARRAY OF CHAR): BOOLEAN;
```

Converts `num` to decimal text.

### Conversions.StrBaseToCard

```
PROCEDURE StrBaseToCard (str: ARRAY OF CHAR; base: CARDINAL; VAR num: CARDINAL): BOOLEAN;
```

Reads an unsigned number in the given base, from 2 to 16.

### Conversions.CardBaseToStr

```
PROCEDURE CardBaseToStr (num, base: CARDINAL; VAR str: ARRAY OF CHAR): BOOLEAN;
```

Converts `num` to text in the given base.

```modula2
IF Conversions.CardBaseToStr(255, 2, s) THEN WriteString(s) END   (* 11111111 *)
```

## FormatString

`FormatString` formats text in the manner of C's `printf`. Instead of a variable argument list, the program builds an array of arguments with the `Arg` procedures.

### FormatString.FormatArg

```
CONST MaxArgs = 32; MaxWidth = 256;
TYPE ArgKind = (argCard, argInt, argHex, argBool, argChar, argStr);
     FormatArg = RECORD kind: ArgKind; num: CARDINAL; str: ADDRESS END;
     ArgList = ARRAY [0..MaxArgs-1] OF FormatArg;
```

One argument for `Format`.

### FormatString.ArgCard

```
PROCEDURE ArgCard (n: CARDINAL): FormatArg;
```

An unsigned whole-number argument.

### FormatString.ArgInt

```
PROCEDURE ArgInt (n: INTEGER): FormatArg;
```

A signed whole-number argument.

### FormatString.ArgHex

```
PROCEDURE ArgHex (n: CARDINAL): FormatArg;
```

A whole-number argument meant for `%x`.

### FormatString.ArgBool

```
PROCEDURE ArgBool (b: BOOLEAN): FormatArg;
```

A `BOOLEAN` argument.

### FormatString.ArgChar

```
PROCEDURE ArgChar (c: CHAR): FormatArg;
```

A character argument.

### FormatString.ArgStr

```
PROCEDURE ArgStr (VAR s: ARRAY OF CHAR): FormatArg;
```

A string argument. The string is not copied, so it must still exist when `Format` is called.

### FormatString.Format

```
PROCEDURE Format (fmt: ARRAY OF CHAR; VAR dest: ARRAY OF CHAR; args: ARRAY OF FormatArg; argCount: CARDINAL): BOOLEAN;
```

Writes `fmt` to `dest`, replacing each conversion with the next argument. Returns `FALSE` if `dest` was too small, or a conversion had no argument.

A conversion has the form `%[flags][width]type`:

| Part | Values |
|---|---|
| flags | `-` aligns left, and `0` pads a number with zeros |
| width | Decimal digits, at most 256 |
| type | `d` or `i` signed, `u` unsigned, `x` or `X` hexadecimal in lower-case or capital letters, `b` a `BOOLEAN`, `c` a character, `s` a string, `%%` a `%` |

The escapes `\n`, `\t`, `\r`, `\\` and `\"` are recognised in `fmt`. `\n` produces a carriage return and a linefeed, as in Windows text. For RISC OS output, end lines with `WriteLn` instead.

```modula2
VAR args: FormatString.ArgList; name: ARRAY [0..15] OF CHAR; out: ARRAY [0..79] OF CHAR;
name := "disc";
args[0] := FormatString.ArgStr(name);
args[1] := FormatString.ArgInt(-42);
args[2] := FormatString.ArgHex(255);
IF FormatString.Format("%-6s|%5d|%04X", out, args, 3) THEN WriteString(out) END
(* "disc  |  -42|00FF" *)
```

## Utf8

`Utf8` converts between strings of `CHAR`, which are UTF-16, and UTF-8 bytes. Surrogate pairs are handled, so every Unicode character survives a round trip.

### Utf8.Length

```
PROCEDURE Length (wide: ARRAY OF CHAR): CARDINAL;
```

The number of UTF-8 bytes that the string needs, not counting a terminator.

### Utf8.Encode

```
PROCEDURE Encode (wide: ARRAY OF CHAR; VAR utf8: ARRAY OF BYTE; VAR n: CARDINAL): BOOLEAN;
```

Encodes the string as UTF-8 into `utf8`, and sets `n` to the number of bytes. Returns `FALSE` if `utf8` is too small.

### Utf8.Decode

```
PROCEDURE Decode (utf8: ARRAY OF BYTE; n: CARDINAL; VAR wide: ARRAY OF CHAR): BOOLEAN;
```

Decodes `n` UTF-8 bytes into a string. Returns `FALSE` if `wide` is too small or the bytes are not valid UTF-8.

## Base64

### Base64.EncodedLength

```
PROCEDURE EncodedLength (n: CARDINAL): CARDINAL;
```

The number of characters that `n` bytes need in Base64, not counting a terminator.

### Base64.Encode

```
PROCEDURE Encode (data: ARRAY OF BYTE; n: CARDINAL; VAR text: ARRAY OF CHAR): BOOLEAN;
```

Encodes `n` bytes of `data` in standard Base64 (RFC 4648), with `=` padding. Returns `FALSE` if `text` is too small.

### Base64.Decode

```
PROCEDURE Decode (text: ARRAY OF CHAR; VAR data: ARRAY OF BYTE; VAR n: CARDINAL): BOOLEAN;
```

Decodes Base64 text into bytes and sets `n` to their number. White space is skipped and `=` ends the data. Returns `FALSE` if `data` is too small or the text contains a character that is not Base64.

## Hex

### Hex.Encode

```
PROCEDURE Encode (data: ARRAY OF BYTE; n: CARDINAL; upper: BOOLEAN; VAR text: ARRAY OF CHAR): BOOLEAN;
```

Writes `n` bytes as two hexadecimal digits each, in capitals if `upper` is `TRUE`. Returns `FALSE` if `text` is too small.

### Hex.Decode

```
PROCEDURE Decode (text: ARRAY OF CHAR; VAR data: ARRAY OF BYTE; VAR n: CARDINAL): BOOLEAN;
```

Reads hexadecimal digits in either case, skipping white space, into bytes. Returns `FALSE` if `data` is too small, a digit is not valid, or there is an odd number of digits.

## TextRope

`TextRope` is a rope, which is a balanced tree of short pieces of text of the kind a text editor uses for its document. Insertion and deletion take time proportional to the logarithm of the length, so editing a long text remains quick.

The editing procedures consume the rope they are given and return a new one, so the usual form is `doc := TextRope.Insert(doc, 5, ",")`. Do not use a rope after passing it to `Concat`, `Insert`, `Append` or `DeleteRange`. The empty rope is `NIL`.

### TextRope.Rope

```
TYPE Rope;
```

An opaque rope.

### TextRope.Empty

```
PROCEDURE Empty (): Rope;
```

The empty rope.

### TextRope.FromString

```
PROCEDURE FromString (s: ARRAY OF CHAR): Rope;
```

A rope containing the string.

### TextRope.Length

```
PROCEDURE Length (r: Rope): CARDINAL;
```

The number of characters.

### TextRope.CharAt

```
PROCEDURE CharAt (r: Rope; i: CARDINAL): CHAR;
```

The character at index `i`, counting from 0, or `0C` if `i` is out of range.

### TextRope.Sub

```
PROCEDURE Sub (r: Rope; i, n: CARDINAL; VAR out: ARRAY OF CHAR);
```

Copies up to `n` characters from index `i` to `out`.

### TextRope.ToString

```
PROCEDURE ToString (r: Rope; VAR out: ARRAY OF CHAR);
```

Copies the whole rope to `out`, truncated to fit.

### TextRope.Concat

```
PROCEDURE Concat (a, b: Rope): Rope;
```

The rope `a` followed by `b`. Consumes both.

### TextRope.Insert

```
PROCEDURE Insert (r: Rope; i: CARDINAL; s: ARRAY OF CHAR): Rope;
```

`r` with `s` inserted before index `i`. Consumes `r`.

### TextRope.Append

```
PROCEDURE Append (r: Rope; s: ARRAY OF CHAR): Rope;
```

`r` with `s` added at the end. Consumes `r`.

### TextRope.DeleteRange

```
PROCEDURE DeleteRange (r: Rope; i, n: CARDINAL): Rope;
```

`r` without the `n` characters from index `i`. Consumes `r`.

### TextRope.Balance

```
PROCEDURE Balance (VAR r: Rope);
```

Rebuilds the tree in balance.

### TextRope.Free

```
PROCEDURE Free (VAR r: Rope);
```

Frees the whole tree and sets `r` to `NIL`.

### TextRope.Depth

```
PROCEDURE Depth (r: Rope): CARDINAL;
```

The length of the longest path from the root to a leaf.

### TextRope.Leaves

```
PROCEDURE Leaves (r: Rope): CARDINAL;
```

The number of pieces of text.

### TextRope.Nodes

```
PROCEDURE Nodes (r: Rope): CARDINAL;
```

The number of nodes in the tree.

```modula2
doc := TextRope.FromString("hello world");
doc := TextRope.Insert(doc, 5, ",");
TextRope.ToString(doc, line);       (* "hello, world" *)
TextRope.Free(doc)
```

## See also

- [Strings and conversions](06-strings-and-conversions.md)
- [Data utilities](11-data-utilities.md)
- [Character set](../appendix/05-character-set.md)

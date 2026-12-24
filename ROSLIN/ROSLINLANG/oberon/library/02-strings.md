# Strings

This module is for strings in arrays of `CHAR`. The first character is at position 0. What does not fit in an array is omitted, whereas the language's own `:=` causes a trap.

| | |
|---|---|
| `Length(s)` | the same as `LEN(s$)` |
| `Insert(source, pos, dest)` | inserts source into dest |
| `Append(extra, dest)` | adds extra at the end |
| `Delete(s, pos, n)` | deletes n characters |
| `Replace(source, pos, dest)` | writes source over what is there |
| `Extract(s, pos, n, to)` | n characters from pos onwards |
| `Pos(pattern, s, pos)` | the first position of pattern, from pos onwards, or -1 |
| `Upper(c)`, `Lower(c)`, `ToUpper(s)`, `ToLower(s)`, `Cap(s)` | for any alphabet |
| `Trim(s)` | removes the spaces from both ends |
| `FromInt(i, s)`, `FromReal(x, s)` | a number as text |
| `FromFixed(x, places, s)` | with that many digits after the point, as in `12.50` |
| `ToInt(s, i, ok)`, `ToReal(s, x, ok)` | and back. ok reports whether all of s was a number |

```oberon
MODULE UseStrings;
  IMPORT Out, Strings;
  VAR s, t: ARRAY 40 OF CHAR; i: INTEGER; ok: BOOLEAN;
BEGIN
  s := "modules and types";
  Out.Int(Strings.Pos("and", s, 0), 0); Out.Ln;
  Strings.Extract(s, 0, 7, t); Out.String(t); Out.Ln;
  Strings.Insert("records, ", 0, s); Strings.ToUpper(s); Out.String(s); Out.Ln;
  Strings.ToInt(" 42 ", i, ok);
  IF ok THEN Out.Int(i + 1, 0); Out.Ln END
END UseStrings.
```

```text
8
modules
RECORDS, MODULES AND TYPES
43
```

## Text that grows

An array has a fixed length. A `Buffer` grows to hold whatever is added to it.

```oberon
MODULE Grows;
  IMPORT Out, Strings;
  VAR b: Strings.Buffer; i: INTEGER;
BEGIN
  FOR i := 1 TO 5 DO b.Int(i * i); b.Add(", ") END;
  b.Add("and so on"); Out.String(b.t^); Out.Int(b.n, 4); Out.Ln
END Grows.
```

```text
1, 4, 9, 16, 25, and so on  26
```

It has `Char(ch)`, `Add(s)`, `Int(i)`, `Real(x)`, `Ln` and `Clear`. `b.t^` is the text and `b.n` is its length. `Strings.Text` is the type of `b.t`, a pointer to an array of characters.

`ToUtf8(s, bytes, n)` and `FromUtf8(bytes, from, n, s)` are for text as bytes, and `AddUtf8` appends such bytes to a `Buffer`.

# Words, numbers and strings

Upper and lower case letters are distinct, and the reserved words are in upper case. A name is made of letters, digits and `_`, and begins with a letter or `_`.

A comment is between `(*` and `*)`, and comments may be nested.

## Numbers

| | |
|---|---|
| `1997` | a whole number |
| `0FFH` | in hexadecimal, of 32 bits, so `0FFFFFFFFH` is -1 |
| `0FFFFFFFFL` | in hexadecimal, of 64 bits |
| `2.5`, `4.567E8` | real numbers |

A hexadecimal number begins with a digit, so `FFH` is written `0FFH`.

## Characters and strings

| | |
|---|---|
| `"a"`, `'a'` | a character, or a string of one |
| `41X`, `0AX` | a character by its number, in hexadecimal |
| `"it's"`, `'say "so"'` | strings. A quote cannot be written within quotes of the same kind |

```oberon
MODULE Literals;
  IMPORT Out;
BEGIN
  Out.Int(0FFH, 0); Out.Ln;
  Out.Int(0FFFFFFFFH, 0); Out.Ln;
  Out.Int(0FFFFFFFFL, 0); Out.Ln;
  Out.String("A is " + 41X); Out.Ln
END Literals.
```

```text
255
-1
4294967295
A is A
```

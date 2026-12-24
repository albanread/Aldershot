# Character set

BCPL on ROSLIN works in bytes. Source text, strings and characters all use one byte for each character, and the byte's meaning is that of ISO 8859-1, Latin-1, which is RISC OS's alphabet. This appendix gives the details.

## Source text

| Bytes | Where they may appear |
|---|---|
| Printable ASCII, 32 to 126 | Anywhere |
| Tab, line feed, carriage return and form feed | Anywhere, as white space; a line feed ends a line |
| 128 to 255, 127 and the other control characters, vertical tab among them | Only in strings and comments |

A UTF-8 byte-order mark at the start of a file is skipped. A file saved as UTF-8 can contain accented letters in strings and comments. Each such letter is two or more bytes, and those bytes pass through to the output unchanged, so a terminal that shows UTF-8 shows the letter. However, `LEN` counts the bytes, and such a letter cannot be a character constant. Neither can a byte from 128 to 255 in a Latin-1 file, because the compiler reads each such byte as a character that takes two bytes internally, so `'é'` gives ``character literal missing closing `'` ``. Write the code instead, such as 233.

## Escapes

Inside strings and character constants, `*` starts an escape. The letter may be in either case.

| Escape | Code | Name |
|---|---|---|
| `*N` | 10 | Line feed, the new line |
| `*T` | 9 | Horizontal tab |
| `*S` | 32 | Space |
| `*B` | 8 | Backspace |
| `*P` | 12 | Form feed |
| `*C` | 13 | Carriage return |
| `*"` | 34 | Double quote |
| `*'` | 39 | Single quote, in character constants only |
| `**` | 42 | Asterisk |

In a string, `*` followed by any other character keeps both characters. In a character constant, it gives the second character's code.

## Characters at run time

| Value | Use |
|---|---|
| 0 | Ends a string. `CSTR` also stops at it. |
| 1 to 31 | Control characters. On the console and in GraphTask they are VDU codes, such as 10 for a new line, 12 to clear the text window and 13 for a carriage return. `CSTR` stops at any of them. |
| 32 to 126 | Printable ASCII |
| 127 | Delete |
| 128 to 159 | Latin-1 control range; RISC OS assigns its own symbols to some of them |
| 160 to 255 | Latin-1 letters and signs, such as 233 for é |

`WRCH` and `WRITEC` write any value from 0 to 255 as one byte, and any other value as `?`. `RDCH` returns bytes from 0 to 255, and -1 at the end of the input.

## Upper and lower case

Keywords must be in capitals. Names are case-sensitive. The built-in routines can be called by their capital names or by the same names in lower case. There is no built-in routine for changing case. For letters A to Z, add or subtract 32:

```bcpl
LET upper(c) = 'a' <= c & c <= 'z' -> c - 32, c
LET lower(c) = 'A' <= c & c <= 'Z' -> c + 32, c
```

## See also

- [Lexical elements](../language/01-lexical-elements.md)
- [Strings and characters](../language/08-strings-and-characters.md)

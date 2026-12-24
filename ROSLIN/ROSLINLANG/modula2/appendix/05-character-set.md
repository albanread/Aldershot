# Character set

Modula-2 on ROSLIN uses three character sets together: UTF-8 in source files and text files, UTF-16 inside the program, and Latin-1 at the terminal and in RISC OS strings. This appendix describes the character types and the conversions between them.

## The character types

| Type | Size | Contains |
|---|---|---|
| `CHAR` | 16 bits | A UTF-16 code unit: a character of the Basic Multilingual Plane, or half of a surrogate pair |
| `UCHAR` | 16 bits | The same as `CHAR` |
| `ACHAR` | 8 bits | A byte, as used in RISC OS strings and files |

The three are compatible, so a value of one can be assigned to a variable of another, and `ORD` and `CHR` convert between characters and numbers. `VAL(ACHAR, n)` converts a number to an `ACHAR`.

A string literal is a string of `CHAR`. With the suffix `A` it is a string of `ACHAR`, as in `"text"A`, and with `U` a string of `UCHAR`. A character literal is a `CHAR`, or an `ACHAR` or `UCHAR` with a suffix.

## Source text

Source files are read as UTF-8. ASCII is a subset of UTF-8, so a program written in ASCII needs no care. A character outside ASCII in a string or comment must be written in UTF-8. A byte that is not valid UTF-8, such as a Latin-1 letter from an older editor, becomes the replacement character U+FFFD.

Identifiers and reserved words use ASCII letters, digits and `_` only.

## Output to the terminal

Text written with `STextIO`, `SWholeIO` and the other default-channel modules is sent to the task window, the IDE's output pane or GraphTask as bytes. Each `CHAR` from 0 to 255 is written as the Latin-1 byte of the same value, and a character above 255 is written as `?`. RISC OS's own text is in Latin-1, so accented Latin letters appear correctly.

```modula2
WriteChar(CHR(0E9H))     (* é, the Latin-1 byte E9 *)
WriteChar(CHR(20ACH))    (* the euro sign is above 255: written as ? *)
```

## Input from the terminal

Input bytes become `CHAR`s of the same value, so a Latin-1 byte produces the matching character.

## Text files

The text procedures of `TextIO` on a file channel write each `CHAR` as UTF-8, and decode UTF-8 when they read, with surrogate pairs for characters beyond U+FFFF. A file written by a Modula-2 program is therefore UTF-8. To write Latin-1 bytes to a file instead, use `RawIO.Write` with an `ARRAY OF ACHAR`.

## RISC OS strings

SWIs take and return strings of bytes. `SWI.Str` converts a string of `CHAR` to Latin-1, with `?` for a character above 255. `SWI.GetStr` converts bytes back, one byte to each `CHAR`, and stops at a control character. `Declaritive` and `GamePane` convert in the same way.

For a buffer that a SWI fills, use `ARRAY OF ACHAR`.

## Conversions in the library

| Module | Converts |
|---|---|
| [Utf8](../library/10-text-utilities.md#utf8) | Strings of `CHAR` to and from UTF-8 bytes |
| [Base64](../library/10-text-utilities.md#base64) | Bytes to and from Base64 text |
| [Hex](../library/10-text-utilities.md#hex) | Bytes to and from hexadecimal text |

## Classification

`CharClass`, `CAP`, `Strings.Capitalize` and the case-insensitive procedures of `ExStrings` recognise only the ASCII letters. They do not treat an accented letter as a letter, and do not change its case.

## Control characters

The module [ASCII](../library/09-pim-modules.md#ascii) names the control characters. The line mark is the linefeed, `CHR(10)`.

| Code | Name | Meaning |
|---|---|---|
| 0 | `nul` | The end of a string |
| 8 | `bs` | Backspace |
| 9 | `tab` | Tab |
| 10 | `lf`, `nl`, `EOL` | Linefeed, the line mark |
| 12 | `ff` | Form feed; in a VDU stream, clears the text window |
| 13 | `cr` | Carriage return |
| 27 | `esc` | Escape |
| 127 | `del` | Delete |

## See also

- [Types](../language/03-types.md#char)
- [SWIs](../riscos/01-swis.md#addresses-and-strings)
- [Text input and output](../library/03-text-io.md)

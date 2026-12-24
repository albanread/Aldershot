# Characters and text encoding

This appendix describes how FasterBASIC on ROSLIN reads the characters of a source file, how strings store characters, and how characters are written out and passed to RISC OS.

## The source file

The compiler reads a source file as bytes.

- Keywords, names, numbers and symbols are made of ASCII characters: letters `A` to `Z` and `a` to `z`, digits, underscore and the symbols of the [lexical structure](../language/01-lexical-structure.md#symbols).
- A line ends with a line feed (byte 10). A carriage return (byte 13) is treated as a space, so carriage return and line feed endings also work.
- Tabs and spaces separate symbols.
- Inside strings and comments any byte may appear. A string literal that contains bytes from 128 is read as UTF-8 text.

RISC OS text files often use the Latin-1 character set, in which a byte from 128 is one character, such as `£` as byte 163. Such a byte inside a string literal is not valid UTF-8. Write characters from 128 with `CHR$`, as in `CHR$(163)` for `£`, to be sure of the result.

## Characters in strings

A string is a sequence of Unicode code points.

| Content | How it is stored |
|---|---|
| Only codes 0 to 127 | One byte per character |
| Any code from 128 | Four bytes per character |

The choice is made by the runtime and does not change how a program uses a string: `LEN`, `MID$`, `INSTR` and the other functions count characters in either form.

## Writing characters out

| Where | How characters are written |
|---|---|
| `PRINT`, `CONSOLE` | As UTF-8. Codes 0 to 127 are one byte each; higher codes are two to four bytes. A character with code 0 ends the text written. |
| `SYS` string arguments | One byte per character for codes 0 to 255, and `?` for higher codes, with a zero byte at the end. |
| `DRAWTEXT` | One byte per character for codes 0 to 255, and `?` for higher codes. On the game pane, characters below 32 are skipped. |
| `SYS "OS_WriteC", n` | The single byte `n BAND 255`. |

A task window shows each byte from 32 as one column, so a character written as two UTF-8 bytes takes two columns there. `!GraphTask` reads output as [VDU codes](../glossary.md#v), in which every byte below 32 is a control code and each byte from 32 is a character of RISC OS's system font.

## Reading characters in

| Where | How characters are read |
|---|---|
| `INPUT`, `LINE INPUT` | A line of bytes, read as UTF-8 text. |
| `SYS ... TO s$`, `PEEK$` | Bytes up to the first byte below 32, each byte one character from 0 to 255. |
| `GINKEY()` | A key code. In a terminal, a byte; Return gives 13. On the game pane, a RISC OS key code. |

## Character codes

`CHR$(n)` returns the character with a given code, and `ASC(s$)` returns the code of the first character. Codes 0 to 127 are ASCII:

| Codes | Characters |
|---|---|
| 0 to 31 | Control codes: 7 bell, 8 backspace, 9 tab, 10 line feed, 12 form feed, 13 carriage return, 27 escape |
| 32 | Space |
| 48 to 57 | `0` to `9` |
| 65 to 90 | `A` to `Z` |
| 97 to 122 | `a` to `z` |
| 127 | Delete |

Codes 128 to 255 are the Latin-1 characters, and higher codes are the rest of Unicode.

## See also

- [Strings](../language/07-strings.md)
- [Conversion and bit functions](../library/04-conversion-and-bits.md)
- [Console input and output](../library/01-console-io.md)

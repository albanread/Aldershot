# Character set

Forth treats a character as one byte, from 0 to 255. A UTF-8 letter such as `é` is treated as two bytes by `count`, `type` and the other string words, and `emit` writes one byte at a time. Only the [managed strings](../library/12-managed-data.md) understand UTF-8. This appendix lists the codes that matter to a Forth program on ROSLIN.

## Printable characters

The codes from 32 to 126 are the printable ASCII characters. `char A` and `'A'` return the code of a character, and `emit` prints the character with a given code.

| Codes | Characters |
|---|---|
| 32 | space (`bl`) |
| 33 to 47 | `! " # $ % & ' ( ) * + , - . /` |
| 48 to 57 | the digits `0` to `9` |
| 58 to 64 | `: ; < = > ? @` |
| 65 to 90 | the capital letters `A` to `Z` |
| 91 to 96 | `` [ \ ] ^ _ ` `` |
| 97 to 122 | the lower-case letters `a` to `z` |
| 123 to 126 | `{ \| } ~` |

The words for the case of letters, `upc`, `lowc`, `upper`, `lower`, `uppercase`, `lowercase`, `icompare` and `istr=`, work on the letters 65 to 90 and 97 to 122 only.

Forth assigns no meaning to the codes from 128 to 255. In a UTF-8 source file they are the parts of characters beyond ASCII; see [Lexical rules](../language/01-lexical-rules.md#lines-and-files).

## Control codes

The codes from 0 to 31 and 127 are control codes. When written with `emit` or `type`, they pass through Forth unchanged, and their effect depends on where the output is sent. Under `!GraphTask` they are VDU commands, described in [Graphics and the game pane](../riscos/05-graphics-and-the-game-pane.md#vdu-codes). In the Forth shell, a tab moves to the next multiple of 8 columns, a line feed starts a new line, and the other control codes are not shown.

| Code | Name | `s\"` escape | Common use |
|---|---|---|---|
| 0 | NUL | `\0`, `\z` | Ends a zero-terminated string |
| 7 | BEL | `\a` | The bell |
| 8 | BS | `\b` | Backspace; a key code from `key` |
| 9 | HT | `\t` | Tab |
| 10 | LF | `\n`, `\l` | Ends a line; written by `cr` |
| 11 | VT | `\v` | |
| 12 | FF | `\f` | VDU 12, clears the text area; written by `page` |
| 13 | CR | `\r` | Return, as read by `key` |
| 17 | | | VDU 17, sets the text colour |
| 18 | | | VDU 18, sets the graphics colour |
| 22 | | | VDU 22, changes the screen mode |
| 25 | | | VDU 25, plots |
| 27 | ESC | `\e` | The Escape key |
| 31 | | | VDU 31, moves the text cursor; written by `at-xy` |
| 127 | DEL | | The Delete key |

`s\"` also has `\m`, which produces 13 and 10, `\q` and `\"` for 34, `\\` for 92, and `\xHH` for any byte by its hexadecimal value.

## Keys

`key` returns the code of the key pressed, as a byte:

- A printable key gives its character.
- Return gives 13. In a task window a line feed from the terminal is also returned as 13.
- Backspace gives 8 and Delete 127.
- In the Forth shell, Escape makes `key` return -1. In a task window, Escape ends the program.
- In the Forth shell, keys whose RISC OS key codes are above 255, such as the function keys and the arrow keys, are not passed to the program.

`key?` reports whether a key is waiting, without reading it.

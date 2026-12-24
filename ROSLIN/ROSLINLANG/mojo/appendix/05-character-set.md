# Character set

Mojo's text is Unicode, encoded as UTF-8, in source files and in strings. RISC OS's text is bytes in the machine's alphabet, terminated by a control character. This appendix describes both, and how a program moves text between them on ROSLIN.

## Source files

A Mojo source file is read as UTF-8, without a byte-order mark. A file that starts with the mark (&EF &BB &BF) is refused with `unexpected character` at line 1, column 1.

Characters outside ASCII may appear in comments and in string literals. In a string literal they may also be written as escapes: `\xHH` for a character from &00 to &FF, and `\uHHHH` for any character in the Basic Multilingual Plane. See [escape sequences](../language/01-lexical-structure.md#escape-sequences).

## Strings in Mojo

A `String` holds UTF-8. A character outside ASCII occupies two to four bytes, so these lengths differ:

| Text | `byte_length()` | `count_codepoints()` |
|---|---|---|
| `"RISC OS"` | 7 | 7 |
| `"café"` | 5 | 4 |
| `"€100"` | 6 | 4 |

The standard library works on code points and grapheme clusters where text is concerned (`codepoints()`, `graphemes()`, `upper()`, `lower()`), and on bytes where positions are concerned (`find`, `s[byte=a:b]`). A byte slice must not cut a character in two. See [strings](../library/03-strings.md).

## RISC OS strings

RISC OS keeps a string in memory as bytes terminated by a control character, which is any byte below 32. The usual terminators are 0, 10 (line feed) and 13 (carriage return). The riscos package follows this rule:

- [`get_string`](../riscos/02-swi.md#get_string) reads up to the first byte below 32, or a limit of 4096 bytes by default.
- [`copy_string`](../riscos/02-swi.md#copy_string), [`put_string`](../riscos/02-swi.md#put_string) and [`Regs.set_string`](../riscos/02-swi.md#regsset_string) write the string's bytes and a zero.
- [`string_at`](../riscos/02-swi.md#string_at) reads a given number of bytes, including control characters.

A Mojo string with a control character inside it, such as a tab, is truncated there when RISC OS reads it.

## The alphabet

RISC OS's alphabet determines which characters bytes above 127 represent. OS_Byte 71 reads it, and the number 111 means UTF-8 and 101 means Latin1. A Mojo string's bytes pass to RISC OS unchanged, whatever the alphabet.

[`desktop.text_cut`](../riscos/07-desktop-applications.md#text_cut) cuts text to fit a buffer. Under UTF-8 it does not cut in the middle of a character, but under another alphabet each byte is a character. The desktop module uses it for window titles, icon texts and error messages. ROSLIN's OS_Byte 71 reports alphabet 101, Latin1, so on ROSLIN `text_cut` cuts at a byte, and text cut to fit a buffer can end with part of a UTF-8 character. Keep text that may be cut to ASCII, or cut it with `String`'s own methods first.

## Line ends

| Where | A line ends with |
|---|---|
| RISC OS text files | A line feed (10) |
| `print` | A line feed (10), by default |
| VDU output, such as `os.write0` and `riscos.vdu.write` | A carriage return and a line feed, `"\r\n"`, to return to the start of the next line |
| `File.read_line` | Accepts 10, 13, or 13 followed by 10 |
| `String.splitlines` | Accepts 10, 13, or 13 followed by 10, and other Unicode line ends |

A task window shows a line feed alone as a new line. `!GraphTask`'s screen follows the VDU drivers' rules, where 10 moves down and 13 moves to the start of the line.

## File names

A RISC OS file name uses `.` between directories and may contain `/` in a leaf name. A Linux path uses `/` between directories and may contain `.` in a name. ROSLIN swaps the two when it converts one into the other, so the RISC OS leaf `Hello/mojo` is the Linux file `Hello.mojo`. A file type is kept in the Linux name as a suffix, `,xxx` in hexadecimal, which RISC OS names do not show. See [RISC OS names and Linux paths](../riscos/03-files.md#risc-os-names-and-linux-paths).

ROSLIN ignores the case of a name when it looks for a typed file, and wildcards in [`files.read_dir`](../riscos/03-files.md#read_dir) match letters in either case.

## Keys

A key read by [`system.get_key`](../riscos/04-system.md#get_key) or [`system.inkey`](../riscos/04-system.md#inkey) is one byte of the program's standard input. A character outside ASCII arrives as its UTF-8 bytes, one call each. Escape is 27. In a Wimp program, [`WimpApp.key`](../riscos/07-desktop-applications.md#wimpappkey) receives the Wimp's key codes, in which function and cursor keys have codes above &100.

## See also

- [Lexical structure](../language/01-lexical-structure.md)
- [Strings](../library/03-strings.md)
- [riscos.swi](../riscos/02-swi.md#memory-and-strings)

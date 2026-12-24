# Character set

Python's strings are sequences of Unicode characters, and Python reads source files, file names and its standard streams as UTF-8. RISC OS uses an 8-bit character set, Latin-1, in its system font and many of its files. This appendix describes the characters Python accepts, how text is encoded on ROSLIN, and how to move text between the two.

## Characters in source files

A source file is read as UTF-8 unless it declares another encoding in its first two lines, as [Encoding declarations](../language/01-lexical-structure.md#encoding-declarations) describes.

| Where | Characters allowed |
|---|---|
| Names | Letters and digits of any script, and `_`, not starting with a digit. Names are compared after NFKC normalisation. |
| Keywords, operators, delimiters | ASCII only |
| String literals | Any character; bytes literals ASCII only |
| Comments | Any character |
| Whitespace between tokens | Space, tab and form feed |

```python
größe = 3
π = 3.14159
print(f"{größe * π:.2f}")
```

## Unicode strings

A `str` holds code points from 0 to `0x10FFFF`. `len()` counts code points, not bytes. `ord()` and `chr()` convert between characters and code points, and `unicodedata` provides each character's name and category.

```python
import unicodedata
s = "£5 café"
print(len(s), len(s.encode("utf-8")))          # 7 9
print(unicodedata.name("£"), hex(ord("é")))     # POUND SIGN 0xe9
print(unicodedata.normalize("NFD", "é") == "é")    # True
```

## Encodings on ROSLIN

| What | Encoding |
|---|---|
| Source files | UTF-8 |
| File names | UTF-8, with `surrogateescape` for bytes that are not valid UTF-8 |
| `open()` in text mode, when no encoding is given | UTF-8 |
| Standard input, output and error | UTF-8 |
| `str.encode()` and `bytes.decode()` by default | UTF-8 |

`sys.getfilesystemencoding()` and `sys.getdefaultencoding()` both return `'utf-8'`.

## Text in each place a program runs

| Place | How text appears |
|---|---|
| A task window | The terminal model takes one column for each byte. A character that UTF-8 encodes in several bytes, such as `é` (2 bytes) or `€` (3 bytes), takes several columns, and is shown as separate characters. Plain ASCII is shown exactly. |
| GraphTask | Each byte is drawn as one character of the RISC OS system font, which follows Latin-1 for codes 160 to 255. Write Latin-1 bytes to draw those characters. |
| The game pane | `Pane.text()` encodes its text as Latin-1, and draws any character outside Latin-1 as `?`. |

To print a character outside ASCII under GraphTask, encode it as Latin-1 and write the bytes:

```python
import sys
sys.stdout.buffer.write("Price: £5\r\n".encode("latin-1"))
sys.stdout.flush()
```

## Moving text between RISC OS and Python

Files written by RISC OS programs, such as Text files from Edit, are usually in Latin-1. Read them with that encoding:

```python
with open("/home/Documents/Notes,fff", encoding="latin-1") as f:
    text = f.read()
```

Their lines may end in a line feed alone, which Python reads in the usual way. To write a file that RISC OS programs will read, choose the encoding they expect, and replace any character that it cannot represent:

```python
with open("/home/Documents/Out,fff", "w", encoding="latin-1", errors="replace") as f:
    f.write("Total: £42 — done\n")      # the dash becomes ?
```

| Codec name | Characters | Notes |
|---|---|---|
| `utf-8` | All of Unicode | Python's default |
| `latin-1`, also `iso-8859-1` | Codes 0 to 255, one byte each | Every byte decodes, so it never fails on reading |
| `cp1252` | Latin-1 with letters and signs in 128 to 159 | Windows text |
| `ascii` | Codes 0 to 127 | Fails on anything else |
| `utf-16`, `utf-32` | All of Unicode | With a byte order mark |

`codecs.lookup(name)` finds a codec, and `encodings.aliases.aliases` lists the other names each codec accepts.

## Control characters

| Code | Name | Python escape | In a task window | Under GraphTask |
|---|---|---|---|---|
| 7 | Bell | `\a` | Beeps | Beeps |
| 8 | Backspace | `\b` | Cursor left | Cursor left |
| 9 | Tab | `\t` | Next multiple of 8 | Cursor right one place |
| 10 | Line feed | `\n` | Start of the next line | Next line, same column |
| 12 | Form feed | `\f` | Clears the text | Clears the text window |
| 13 | Carriage return | `\r` | Start of the line | Start of the line |
| 27 | Escape | `\x1b` | Starts a terminal code | Not a VDU code; avoid |
| 127 | Delete | `\x7f` | Ignored | Deletes the last character |

Under GraphTask every code below 32 is a VDU code, and many take parameter bytes after them, so a stray control character can swallow the text that follows. [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md#the-control-codes) lists them.

## See also

- [Strings](../library/04-strings.md)
- [Bytes and buffers](../library/05-bytes-and-buffers.md)
- [Lexical structure](../language/01-lexical-structure.md)

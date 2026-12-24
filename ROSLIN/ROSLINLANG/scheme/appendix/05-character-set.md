# Character set

Scheme's characters are Unicode scalar values, and its strings may contain any of them. RISC OS's desktop works in Latin-1, ISO 8859-1, in which each character is one byte from 0 to 255. This appendix describes where text is converted between the two, and what is lost.

## Where text is converted

```mermaid
flowchart LR
    K["Keys and pasted text, Latin-1"] -->|"to UTF-8"| E["Engine, UTF-8"]
    E -->|"to Latin-1"| W["Window titles, status, clipboard"]
    E -->|"drawn as Unicode"| P["The IDE picture"]
    F["Files"] -->|"through the port transcoder"| E
    E -->|"through the port transcoder"| F
```

- Keys typed in the window and text pasted from the clipboard are Latin-1, and the front end converts them to UTF-8 for the engine. Every Latin-1 character has a Unicode equivalent, so nothing is lost.
- The engine's lines to the front end, such as the window title, the status and copied text, are converted to Latin-1. A character outside Latin-1 becomes `?`.
- The editor and the REPL are drawn by the engine, with the DejaVu fonts, so they show Unicode text unchanged, within the fonts' coverage.
- Files are read and written through each port's transcoder, which is UTF-8 by default, or Latin-1 with `(make-transcoder (latin-1-codec))`.
- The `riscos` module sends strings to SWIs as Latin-1, with a character beyond Latin-1 as `?`, and reads buffers back as Latin-1.
- The game pane's text is drawn in the system font, from the 8 by 8 glyphs of characters 32 to 255, and control characters are omitted. The engine writes the text to its output as UTF-8, and the pane draws each byte as one glyph, so a character beyond ASCII appears as two or more Latin-1 glyphs. Keep game pane text to ASCII.

## Latin-1

Latin-1 contains ASCII, characters 32 to 126, the control characters below 32 and from 127 to 159, and the accented letters and symbols of Western European languages from 160 to 255, such as `£` (163), `©` (169), `é` (233) and `ß` (223). In Scheme, `(char->integer #\é)` is 233 in both Latin-1 and Unicode, because Unicode's first 256 code points are Latin-1's.

## Unicode in Scheme

Scheme's character procedures follow Unicode: [`char-upcase`](../library/05-characters-and-strings.md#char-upcase) and [`string-upcase`](../library/05-characters-and-strings.md#string-upcase) use Unicode's case mappings, [`char-alphabetic?`](../library/05-characters-and-strings.md#char-alphabetic) its properties, and [`string-normalize-nfc`](../library/05-characters-and-strings.md#string-normalize-nfc) its normal forms. [`string-grapheme-count`](../library/05-characters-and-strings.md#string-grapheme-count) counts what a reader sees as characters. The reader accepts any Unicode character in identifiers, strings and character literals, and `#\x` and `\x...;` escapes name any scalar value.

# Keys and characters

This appendix lists the codes that keys return to `GET`, `INKEY` and `INPUT`, the negative numbers with which `INKEY` tests keys held down, and the character set that BASIC prints.

## Key codes

`GET`, `GET$`, `INKEY(time)` and `INKEY$(time)` return a code for each key pressed. Keys that type a character return its code. In a `!BASIC` window, the other keys return these codes:

| Key | Code | With Shift | With Ctrl |
|---|---|---|---|
| Return | 13 | 13 | 13 |
| Escape | 27, or the error `Escape` | | |
| Backspace | 8 | | |
| Delete | 127 | | |
| Home | 30 | | |
| Tab | &8A | &9A | &AA |
| Print | &80 | &90 | &A0 |
| F1 to F9 | &81 to &89 | &91 to &99 | &A1 to &A9 |
| End (Copy) | &8B | &9B | &AB |
| Left arrow | &8C | &9C | &AC |
| Right arrow | &8D | &9D | &AD |
| Down arrow | &8E | &9E | &AE |
| Up arrow | &8F | &9F | &AF |
| Page Down | &9E | | |
| Page Up | &9F | | |

These are the desktop's key codes for the special keys, &180 to &1AF, with &100 subtracted. F10, F11, F12 and Insert have desktop codes outside that range, and do not reach BASIC in a `!BASIC` window. Escape normally raises error 17 rather than returning a code, as [errors](../language/09-errors.md#escape) describes.

In alone mode, the keys come from the terminal or task window as the characters it sends, with each linefeed converted to a carriage return.

```basic
REPEAT
  k% = GET
  CASE k% OF
    WHEN &8C : x% -= 1
    WHEN &8D : x% += 1
    WHEN &8F : y% += 1
    WHEN &8E : y% -= 1
  ENDCASE
  PRINT TAB(0, 0); x%, y%; "   "
UNTIL k% = 13
```

## INKEY numbers

`INKEY` with a number from -1 to -255 tests whether one key is held down at that moment, and returns `TRUE` or `FALSE`. Each key has its number, which is minus one more than RISC OS's internal number for the key. The numbers do not depend on Shift or Caps Lock. For example, -66 is the A key, whether it would type `a` or `A`.

`INKEY(-1)`, `INKEY(-2)` and `INKEY(-3)` test either Shift key, either Ctrl key and either Alt key, as RISC OS numbers them. The others are:

| Key | INKEY | Key | INKEY | Key | INKEY |
|---|---|---|---|---|---|
| A | -66 | 6 | -53 | Return | -74 |
| B | -101 | 7 | -37 | Right Alt | -9 |
| C | -83 | 8 | -22 | Right Ctrl | -8 |
| D | -51 | 9 | -39 | Right Shift | -7 |
| E | -35 | F1 | -114 | Right arrow | -122 |
| F | -68 | F2 | -115 | Scroll Lock | -32 |
| G | -84 | F3 | -116 | Space | -99 |
| H | -85 | F4 | -21 | Tab | -97 |
| I | -38 | F5 | -117 | Up arrow | -58 |
| J | -70 | F6 | -118 | ' (apostrophe) | -80 |
| K | -71 | F7 | -23 | , (comma) | -103 |
| L | -87 | F8 | -119 | - (minus) | -24 |
| M | -102 | F9 | -120 | . (full stop) | -104 |
| N | -86 | F10 | -31 | / (slash) | -105 |
| O | -55 | F11 | -29 | ; (semicolon) | -88 |
| P | -56 | F12 | -30 | = (equals) | -25 |
| Q | -17 | Backspace | -48 | [ (left bracket) | -57 |
| R | -52 | Caps Lock | -65 | \ (backslash) | -121 |
| S | -82 | Delete | -90 | ] (right bracket) | -89 |
| T | -36 | Down arrow | -42 | \` (backquote) | -46 |
| U | -54 | End (Copy) | -106 | Keypad * | -92 |
| V | -100 | Escape | -113 | Keypad + | -59 |
| W | -34 | Home | -63 | Keypad - | -60 |
| X | -67 | Insert | -62 | Keypad . | -77 |
| Y | -69 | Left Alt | -6 | Keypad / | -75 |
| Z | -98 | Left Ctrl | -5 | Keypad 0 | -107 |
| 0 | -40 | Left Shift | -4 | Keypad 1 | -108 |
| 1 | -49 | Left arrow | -26 | Keypad 2 | -125 |
| 2 | -50 | Num Lock | -78 | Keypad 3 | -109 |
| 3 | -18 | Page Down | -79 | Keypad 4 | -123 |
| 4 | -19 | Page Up | -64 | Keypad 5 | -124 |
| 5 | -20 | Print | -33 | Keypad Enter | -61 |

In a `!BASIC` window, held keys are detected only while the window has the caret.

```basic
REM move a spot with the arrow keys, until Escape is held
MODE 28 : x% = 640 : y% = 480
REPEAT
  IF INKEY(-26) THEN x% -= 8
  IF INKEY(-122) THEN x% += 8
  IF INKEY(-58) THEN y% += 8
  IF INKEY(-42) THEN y% -= 8
  CLG : CIRCLE FILL x%, y%, 20
  WAIT
UNTIL INKEY(-113)
```

## The character set

BASIC's strings are bytes, and the VDU drivers print them in RISC OS's Latin-1 character set:

| Codes | Characters |
|---|---|
| 0 to 31 | VDU control codes, as [the screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-codes) lists, not printed as characters |
| 32 to 126 | ASCII: space, digits, letters and punctuation |
| 127 | Delete: removes the character before the cursor |
| 128 to 159 | RISC OS's extra characters, such as the euro sign at 128, quotation marks and dashes |
| 160 to 255 | ISO 8859-1, Latin-1: accented letters, `£` at 163, `©` at 169, `°` at 176 and others |

`VDU 23` redefines the shape of any character from 32 to 255, as [the screen and VDU codes](../riscos/07-the-screen-and-vdu.md#vdu-23) describes.

A BASIC program file is read byte by byte. Outside strings and comments, a byte from 127 to 255 is read as a keyword's token, so characters from that range belong only in strings, `REM` and `DATA`. A text program saved by an editor in UTF-8 keeps its accented characters as two or more bytes each, which BASIC prints as separate Latin-1 characters. Save programs in Latin-1 when their strings contain such characters.

## See also

- [Keyboard input](../library/05-keyboard-input.md), for `GET`, `INKEY` and `INPUT`.
- [String functions](../library/03-string-functions.md#asc), for `ASC` and `CHR$`.

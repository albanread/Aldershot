# GraphTask and the VDU

`!GraphTask` gives a program its own RISC OS screen, in a desktop window. Everything the program writes to standard output and standard error is treated as a **VDU stream**: the bytes that RISC OS's screen drivers accept, in which printable characters are drawn as text and control codes move the cursor, set colours, change the screen mode and plot graphics. The keys typed in the window become the program's standard input. This chapter describes how a Python program uses that screen directly, without the `gamepane` module.

## Running a program under GraphTask

Drag a Python file onto `!GraphTask`'s window or its icon bar icon, or choose GraphTask as `!Code`'s run place. GraphTask starts `!Python3/bin/python3` with the file's path, with these connections:

| Stream | Connected to |
|---|---|
| Standard input | A pipe carrying the codes of the keys typed in the window, from 1 to 255 |
| Standard output | The VDU stream |
| Standard error | The same VDU stream, so tracebacks appear on the screen |

The environment variable `ROSLIN_TARGET` is `graphtask`. The screen starts in MODE 28, which is 640 by 480 pixels in 256 colours, with text in cells of 8 by 8 pixels, giving 80 columns and 60 rows.

When the program ends, the screen stays as the program left it. When you drop another file on the window, or close it, GraphTask sends `SIGTERM` to a program that is still running, and closes its pipes. A program that has not ended receives `SIGTERM` again after about 1 s, and `SIGKILL` after about 2 s.

## Writing VDU codes

Standard output is a pipe here, so Python buffers it in blocks. Write bytes through `sys.stdout.buffer`, and flush after each frame or each piece of output, or run Python with `-u`.

```python
import sys

out = sys.stdout.buffer

def vdu(*codes):
    """Writes VDU codes, each a byte."""
    out.write(bytes(c & 255 for c in codes))

def vdu16(*values):
    """Writes 16-bit values, low byte first, as VDU parameters."""
    for v in values:
        out.write(bytes((v & 255, (v >> 8) & 255)))

def plot(k, x, y):
    """PLOT k, x, y: VDU 25 with the plot code and two 16-bit coordinates."""
    vdu(25, k)
    vdu16(x, y)

vdu(22, 28)                 # MODE 28
plot(4, 0, 0)               # move to the bottom left
plot(5, 1279, 959)          # draw a line to the top right
out.flush()
```

Coordinates are in **OS units**, RISC OS's measure for the screen. In MODE 28 one pixel is 2 OS units each way, so the screen runs from (0, 0) at the bottom left to (1279, 959) at the top right. Unlike in the game pane, y grows upwards.

## The control codes

GraphTask's drivers act on these codes. A code's parameters follow it as single bytes, or as pairs of bytes for coordinates.

| Code | Parameters | Action |
|---|---|---|
| 4 | none | Text is written at the text cursor |
| 5 | none | Text is written at the graphics cursor, as graphics |
| 7 | none | Sounds the bell |
| 8, 9, 10, 11 | none | Move the text cursor left, right, down and up, scrolling at the edges |
| 12 | none | Clears the text window, or the graphics window after VDU 5 |
| 13 | none | Moves the text cursor to the start of its line |
| 16 | none | Clears the graphics window |
| 17 | colour | Sets the text colour |
| 18 | action, colour | Sets the graphics colour and how it is combined with the screen |
| 19 | entry, type, red, green, blue | Sets a palette entry; type 16 takes the red, green and blue values |
| 20 | none | Restores the default colours and palette |
| 22 | mode | Selects a screen mode |
| 23 | 9 bytes | Defines a character, or sets cursors, patterns, tints and character sizes |
| 24 | left, bottom, right, top (16-bit each) | Sets the graphics window |
| 25 | plot code, x, y (16-bit each) | Plots: see [PLOT codes](#plot-codes) |
| 26 | none | Restores the default windows, origin and cursors |
| 28 | left, bottom, right, top (bytes) | Sets the text window, in character cells |
| 29 | x, y (16-bit each) | Sets the graphics origin |
| 30 | none | Moves the text cursor to the top left |
| 31 | column, row | Moves the text cursor to a column and row |
| 127 | none | Deletes the character before the cursor |

Every byte from 32 to 126, and from 128 to 255, is a printable character, drawn in the system font. A text window set with VDU 28 is ignored unless it lies within the screen and its left is not beyond its right and its top not below its bottom.

The drivers support the screen modes 0, 1, 2, 4, 5, 8, 9, 10, 12, 13, 15, 16, 18 to 21, and 24 to 32, all with at most 256 colours.

## PLOT codes

The plot code chooses a shape and how its coordinates are taken. Its low two bits choose the colour: 0 none, 1 the graphics foreground, 2 inverted, 3 the background. If bit 2 is set the coordinates are absolute, and if it is clear they are relative to the last point. The code divided by 8 chooses the shape:

| Codes | Shape |
|---|---|
| 0 to 63 | Lines, dotted or solid, with or without their end points |
| 64 to 71 | A point |
| 72 to 79, 88 to 95, 104 to 111, 120 to 127 | Horizontal line fills |
| 80 to 87 | A filled triangle, with the last two points |
| 96 to 103 | A filled rectangle, with the last point as the opposite corner |
| 112 to 119 | A filled parallelogram, with the last two points |
| 128 to 143 | Flood fills |
| 144 to 151 | A circle outline, centred on the last point |
| 152 to 159 | A filled circle, centred on the last point |
| 160 to 167 | An arc |
| 168 to 175 | A segment |
| 176 to 183 | A sector |
| 184 to 191 | Block copy or move |
| 192 to 199 | An ellipse outline |
| 200 to 207 | A filled ellipse |

The codes most used are these:

| Code | Action |
|---|---|
| 4 | Move to the point |
| 5 | Draw a line to the point in the foreground colour |
| 69 | Plot a point in the foreground colour |
| 85 | Fill a triangle with the last two points |
| 101 | Fill a rectangle to the point |
| 149 | Draw a circle outline through the point, centred on the last point |
| 157 | Fill a circle through the point, centred on the last point |

```python
plot(4, 640, 480)        # the centre
plot(157, 640 + 200, 480)    # a filled circle of radius 200 OS units
out.flush()
```

## Colours in 256 colours

In a 256-colour mode, a colour number from 0 to 255 is passed to VDU 18 or 17 in two parts: six bits of colour and two bits of **tint**, which VDU 23,17 sets. This function, which follows the `gamepane` module's own, sets the graphics colour to colour number `p` of the standard palette:

```python
def gcol256(p):
    """Sets the graphics foreground to colour p, 0 to 255."""
    p &= 255
    c = (((p >> 2) & 1) | ((p >> 4) & 1) << 1 | ((p >> 5) & 1) << 2 |
         ((p >> 6) & 1) << 3 | ((p >> 3) & 1) << 4 | ((p >> 7) & 1) << 5)
    vdu(18, 0, c)                               # GCOL 0, colour bits
    vdu(23, 17, 2, (p & 3) << 6, 0, 0, 0, 0, 0, 0)   # the graphics tint
```

To give a colour number an exact colour of your own, set its palette entry first with VDU 19 and type 16:

```python
def palette(p, r, g, b):
    vdu(19, p, 16, r, g, b)

palette(1, 255, 160, 0)    # colour 1 is orange
gcol256(1)
plot(4, 100, 100); plot(101, 400, 300)    # an orange rectangle
out.flush()
```

[The gamepane module](04-gamepane.md#coordinates-and-colours) describes the standard palette.

## Text output

`print()` writes text into the VDU stream, so it appears on the screen at the text cursor. Two things differ from a terminal:

- A line feed, code 10, moves the cursor down one line without moving it back to the left. Python's `print()` ends each line with a line feed alone, so the text would step to the right. End each line with a carriage return as well: `print(text, end="\r\n")`.
- Text is drawn in the system font, one character for each byte. Characters outside ASCII reach the screen as their UTF-8 bytes, each drawn as a separate character. Encode text as Latin-1 to draw the RISC OS characters for codes 128 to 255.

The simplest way to make every `print()` suit the screen is to give standard output a new line end:

```python
import sys
sys.stdout.reconfigure(newline="\r\n")    # "\n" is written as CR LF from now on
print("Hello, GraphTask")
print("Second line")
sys.stdout.flush()
```

Tracebacks are written to standard error, which has its own line ends. Reconfigure it in the same way to keep an error message readable:

```python
sys.stderr.reconfigure(newline="\r\n")
```

To place text, move the text cursor with VDU 31, or draw text at the graphics cursor with VDU 5:

```python
vdu(31, 30, 10)               # column 30, row 10
out.write(b"Placed text")
vdu(5)                        # text at the graphics cursor
plot(4, 600, 200)
out.write(b"Graphics text")
vdu(4)                        # back to the text cursor
out.flush()
```

## Reading keys

Each key typed in the window arrives on standard input as one byte, for the codes from 1 to 255. The cursor keys and function keys, whose codes are above 255, are not passed on. The keys are not echoed, and Return arrives as a carriage return, code 13.

`input()` waits for a line feed, which the keyboard never sends here, so it does not suit GraphTask. Read the bytes yourself instead. This function waits for one key and returns its code:

```python
import os

def get_key():
    b = os.read(0, 1)
    return b[0] if b else None      # None at the end of input
```

To read keys without waiting, as a game does, test standard input first with `select`:

```python
import os, select

def key_waiting():
    """The next key's code, or 0 if none has been typed."""
    if select.select([0], [], [], 0)[0]:
        b = os.read(0, 1)
        return b[0] if b else 0
    return 0
```

A line of text can be read with your own echo:

```python
import os, sys

def read_line(prompt=""):
    out = sys.stdout.buffer
    out.write(prompt.encode("latin-1")); out.flush()
    chars = []
    while (b := os.read(0, 1)) and b[0] != 13:
        if b[0] in (8, 127):
            if chars:
                chars.pop()
                out.write(b"\x7f")          # VDU 127 deletes the last character
        elif b[0] >= 32:
            chars.append(b.decode("latin-1"))
            out.write(b)
        out.flush()
    out.write(b"\r\n"); out.flush()
    return "".join(chars)

name = read_line("Your name? ")
```

## A complete example

This program draws a pattern of coloured circles, then waits for a key.

```python
import math, os, sys

out = sys.stdout.buffer

def vdu(*codes):
    out.write(bytes(c & 255 for c in codes))

def plot(k, x, y):
    vdu(25, k, x & 255, (x >> 8) & 255, y & 255, (y >> 8) & 255)

def gcol256(p):
    c = (((p >> 2) & 1) | ((p >> 4) & 1) << 1 | ((p >> 5) & 1) << 2 |
         ((p >> 6) & 1) << 3 | ((p >> 3) & 1) << 4 | ((p >> 7) & 1) << 5)
    vdu(18, 0, c)
    vdu(23, 17, 2, (p & 3) << 6, 0, 0, 0, 0, 0, 0)

vdu(22, 28)                                    # MODE 28, which clears the screen
for i in range(1, 13):
    a = math.radians(i * 30)
    r, g, b = (int(127 + 127 * math.cos(a + k)) for k in (0, 2.1, 4.2))
    vdu(19, i, 16, r, g, b)                     # palette entry i
    gcol256(i)                                  # draw in colour i
    cx, cy = 640 + int(300 * math.cos(a)), 480 + int(300 * math.sin(a))
    plot(4, cx, cy)
    plot(157, cx + 100, cy)
vdu(31, 28, 58)
out.write(b"Press any key")
out.flush()
os.read(0, 1)
```

`gcol256()` turns each colour number into the colour bits and tint that select it, so each circle is drawn in the palette entry that VDU 19 set just before.

## See also

- [The gamepane module](04-gamepane.md), which draws on GraphTask's screen through simpler calls
- [Python on ROSLIN](01-python-on-roslin.md)
- [Task windows](../guide/04-task-windows.md)

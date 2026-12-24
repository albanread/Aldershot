# Input, frames and limits

This chapter describes how a GraphTask program reads the keyboard, how it shows smooth animation with two screen banks, and what GraphTask does not do.

## Keys

The keys typed in GraphTask's window are written to the program's standard input, one byte for each key, for the codes from 1 to 255. Click in the window first, so that it has the keyboard.

| Key | Code |
|---|---|
| Return | 13 |
| Escape | 27 |
| Space | 32 |
| Backspace | 8 |
| Delete | 127 |
| A letter or a digit | Its character code |

The cursor keys and function keys have codes of 256 and above, and do not reach the program. A game should use letters, such as Z and X, for movement.

A program reads a line, ending at Return, or one byte at a time, as it would from any pipe. A read blocks until a key is typed. A program that must not wait checks for input first, using `select` in Python, a `fileevent` in Tcl or `poll()` in C. The `gamepane` libraries of Python and Tcl, and libriscos's game pane calls in C, read keys without waiting.

The pipe holds the keys that the program has not read. When it is full, further keys are lost, so a program that never reads its input does not hold GraphTask up.

## Frames and screen banks

A program that animates by clearing and redrawing the screen shows each frame half drawn. RISC OS solves this with two screen banks. The program draws in one bank while the other is shown, then shows the finished bank. GraphTask has two banks, which a program uses through libriscos:

| Call | Meaning |
|---|---|
| `OS_Byte 112`, R1 the bank | Selects the bank drawn in, 1 or 2 |
| `OS_Byte 113`, R1 the bank | Selects the bank shown |
| `OS_Byte 19` | Waits for the next frame |

libriscos writes these calls into the stream as ROSLIN's own code, VDU 23,31,`R`,`L` followed by an operation and a value, so that GraphTask's drivers see them in order with the drawing. `OS_Byte 19` also paces the program to 50 frames a second, because each call returns 20 ms after the previous one. A program that does not link libriscos can write the code itself:

| Bytes | Meaning |
|---|---|
| 23, 31, 82, 76, 1, bank, 0, 0, 0, 0 | The bank drawn in |
| 23, 31, 82, 76, 2, bank, 0, 0, 0, 0 | The bank shown |
| 23, 31, 82, 76, 3, 0, 0, 0, 0, 0 | The end of a frame. It has no effect in the drivers |

82 and 76 are the letters `R` and `L`. Without libriscos the program paces itself, by sleeping between frames.

GraphTask shows a new frame when the shown screen has changed and the last frame has reached the window. Frames that a program draws faster than the window shows them are merged into one. Any mode change returns the drivers to a single bank.

A program that draws on the [game pane](../gamepane/01-what-the-game-pane-is.md) has its frames paced at 60 a second by the game pane calls, in GraphTask as in `!GamePane`.

## The bell

VDU 7 sounds the desktop's beep.

## Limits

| Item | Limit |
|---|---|
| Programs in a window | One at a time |
| Colours | 256 at most. There are no modes of 32 thousand, 64 thousand or 16 million colours |
| MODE 7 | Not available. MODE 28 is used |
| Largest modes | 800 by 600 and 1056 by 256 pixels |
| Screen banks | 2 |
| Plot codes 208 and above | Not drawn, so there are no fonts or sprites |
| VDU 23,7 and 23,8 | Not supported |
| Keys | Codes 1 to 255 only, with no modifier state |
| Frame pacing by `OS_Byte 19` | 20 ms, 50 frames a second |
| Saving and printing | Nothing in the window can be saved or printed |

A VDU feature that the drivers lack is reported once on the standard error of GraphTask's engine, and otherwise ignored.

## See also

- [What GraphTask is](01-what-graphtask-is.md)
- [Drawing with VDU codes](02-drawing-with-vdu-codes.md)
- [The game pane](../gamepane/01-what-the-game-pane-is.md)

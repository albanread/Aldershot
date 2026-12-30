# !FasterBASIC

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!FasterBASIC**

FasterBASIC is a BASIC with procedures, types, classes and lists, and without line numbers. Each program is compiled to machine code in a moment and then run, so it suits games, sums and anything that BBC BASIC does too slowly. !FasterBASIC is one window, with the program above and what it prints below.

![!FasterBASIC: a program that finds prime numbers, and its output below](pictures/fasterbasic.jpg)

## How to start

1. Open !FasterBASIC from the Languages tab of !Launch. The first time, a small program is there already.
2. Press F5. Its greeting appears in the lower pane.
3. Choose `File > New` and type this.

```fasterbasic
SCREEN 640, 480
FOR frame = 1 TO 600
    x = 320 + 200 * SIN(frame / 30)
    GCLS 0
    CIRCLEF x, 240, 30, &HFFC020
    DRAWTEXT 10, 10, "Swing", &HFFFFFF
    VSYNC
NEXT frame
```

4. Press F7. The bar at the top now says that F5 runs in GraphTask.
5. Press F5. A gold ball swings from side to side for about ten seconds, in a window of its own.

## Where F5 runs it

| Run in | For |
| --- | --- |
| Output pane | programs that print and ask questions |
| GraphTask | drawings and moving pictures, in a window |
| GamePane | games, with sprites |
| Wimp task | programs that open windows of the desktop |

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | check, and run nothing |
| F8, Shift-F8 | the next error, the one before |
| F7 | the next place to run in |
| F6 | build a program file for that place |
| F1 | help on the word at the caret |
| Ctrl-F, F3, F4 | find, find the next, replace |
| Ctrl-G, Ctrl-K | go to a line, delete the line |

## Files

Programs are FBasic files. A double-click runs one, and Shift with a double-click opens it here. A program that F6 builds is one file that runs without !FasterBASIC. It is written beside the source.

## Advice

- **Take an example apart.** `File > Examples` opens each as a new program without a name, so you cannot spoil the original. Harbour shows classes and lists, Sprites places sprites, and Tank keeps fish moving. The last two draw, so choose GraphTask first.
- **Name what a procedure shares.** Inside a `SUB` or `FUNCTION`, a variable of the main program is known only after a line such as `SHARED count`. If an error says `without SHARED`, that line is what to add.
- **Write colours above 255.** A number up to 255 is an entry in the palette, so `&H0000FF` is white and not blue. `&H0100FF` looks blue.
- **Use `VSYNC` once for each picture.** It shows what you have drawn and waits for the next, so the speed is the same on every machine.
- **Check an old listing against the manual.** Its appendix on this build says which statements of other BASICs work here, and what to use in place of the rest.

## More

- [The FasterBASIC book](../ROSLINLANG/fasterbasic/README.md) has a tutorial, the language and the graphics. [What this build provides](../ROSLINLANG/fasterbasic/appendix/03-roslin-build.md) is its appendix for old listings.
- [The article](../languages/FasterBASIC/README.md) introduces the language.
- [!GraphTask](graphtask.md) is the window that shows the drawings, and [!BASIC](basic.md) has BBC BASIC.

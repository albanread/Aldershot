# !GraphTask

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!GraphTask**

!GraphTask gives a program a RISC OS screen in a window. Programs that draw with VDU codes, as RISC OS programs do with MODE, GCOL and PLOT, show their pictures in it. It is for people who write such programs, or have some.

![!GraphTask: a rosette of coloured circles, drawn by a Logo program](pictures/graphtask.jpg)

## How to start

1. Open !GraphTask from Tools in !Launch. Its window shows how to use it.
2. In the Filer, open Apps and then Languages. Hold Shift and double-click !BCPL to look inside it, and open its Examples folder.
3. Drag the file Lines to the !GraphTask window. It draws moving lines for about ten seconds.

You can drop a file on the icon as well. Click in the window before you type to the program.

## What it runs

- **Sources** in FasterBASIC, BCPL, Modula-2, Pascal, Python, Tcl, Lua, Forth, Lisp, Scheme, Smalltalk and Logo. The language's application runs them.
- **Compiled programs** that write VDU codes, such as those made in C with [!Code](code.md).
- **A file of VDU codes** with the type Text, which it plays.

A BBC BASIC program goes to [!BASIC](basic.md), which draws in a window of its own.

## A first picture

Type this in [!FasterBASIC](fasterbasic.md), save it, and drop the file on !GraphTask.

```fasterbasic
GCLS 0                           ' black
RECT 100, 100, 300, 220, 23, 1   ' a red block
CIRCLE 420, 160, 60, 119, 1      ' a yellow disc
DRAWTEXT 100, 260, "My first picture", 255
```

## Advice

- **Know which way up you are.** The screen starts at 640 by 480 pixels. VDU codes count in OS units, two to a pixel, from the bottom left. FasterBASIC's statements count pixels from the top left.
- **Send your output before you wait.** In C, call `fflush(stdout)` after you draw. Without it the picture stays in the program's buffer.
- **Wait for a key at the end while you are testing.** It shows you that the program got there.
- **Choose [!GamePane](gamepane.md) for a game with sprites or tiles.** !GraphTask is for lines, shapes and text.
- **Run it from the editor.** In !Code, F7 changes where Run sends the program. Choose GraphTask once, and Ctrl-F5 does the rest.

## More

- [VDU codes in C](../ROSLINLANG/c/riscos/10-graphtask-and-the-game-pane.md), [in BCPL](../ROSLINLANG/bcpl/riscos/06-graphics-and-sound.md), [in Lua](../ROSLINLANG/luajit/riscos/06-graphtask-and-vdu.md), [in Python](../ROSLINLANG/python3/riscos/05-graphtask-and-vdu.md) and [in FasterBASIC](../ROSLINLANG/fasterbasic/riscos/03-graphics.md)
- [!TaskWin](taskwin.md) draws a program's picture among its commands

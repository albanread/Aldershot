# !GamePane

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!GamePane**

!GamePane runs small games and moving pictures that people write. It gives a program a pane of 640 by 360 pixels, with sprites, scrolling tiles, two sound chips, and up to 60 frames a second. Drop a program on it, and the program plays in its window.

![!GamePane: the Meteors sample: a ship among four drifting rocks](pictures/gamepane.jpg)

## How to start

1. Open !GamePane from Games in !Launch. Its icon appears on the icon bar.
2. In the Filer, open Documents, Samples, Languages, basic and then Meteors, in Home.
3. Hold Shift and double-click !Meteors to look inside it.
4. Drag the file Meteors to the !GamePane icon. A ship appears among drifting rocks.
5. Click in the window, so that it has the keys. Z and X turn the ship, Shift moves it, and Return fires.

## What it runs

Programs in BBC BASIC, FasterBASIC, BCPL, Modula-2, Python, Tcl, Lua, Forth, Scheme, Smalltalk, Logo and Dylan, and compiled programs, such as those made in C with [!Code](code.md). The language's own application runs each one.

## Advice

- **Read a game before you write one.** Meteors is there in BBC BASIC, C and C++, with the same rules. Its README says how each part works. Bounce and Sprites, in !FasterBASIC's Examples folder, are shorter.
- **Run it from the editor.** F7 in !FasterBASIC, !BCPL and !Modula2 changes where F5 runs a program. In !Code, F7 does the same for Ctrl-F5. Choose the game pane once.
- **Draw the whole frame each time.** Begin the frame, draw, present it, and wait. The wait keeps the game to the same speed on a fast machine and a slow one.
- **Close the window to pause.** The program stops at its next wait, and the sound with it. Open the window again to go on.

## More

- [What the game pane is](../ROSLINLANG/programming/gamepane/01-what-the-game-pane-is.md), in the book on programming, and [every call it has](../manuals/prm/vol3/08-gamepane.md), in the reference manual
- [Using game controllers](../ROSLINLANG/programming/gamepane/06-game-controllers.md)
- [!GraphTask](graphtask.md) is for lines, shapes and text, and for programs that use VDU codes
- [The games](../games/README.md) that come with ROSLIN

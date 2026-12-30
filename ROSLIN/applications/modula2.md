# !Modula2

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Modula2**

Modula-2 is Niklaus Wirth's language after Pascal: plain, strict, and built from modules that say what they offer. !Modula2 has our compiler and a small editor, in which one key compiles and runs the program. It has the ISO standard's library and classes.

![!Modula2: a program in two modules, and its output below](pictures/modula2.jpg)

## How to start

1. Open !Modula2 from the Languages tab of !Launch. The first time, a small program is there already.
2. Press F5. It is compiled and run, and its greeting appears in the lower pane.
3. Choose `File > New`, type this, and press F5.

```modula2
MODULE Squares;
FROM STextIO IMPORT WriteLn;
FROM SWholeIO IMPORT WriteInt;

VAR i: INTEGER;

BEGIN
  FOR i := 1 TO 10 DO
    WriteInt(i, 4); WriteInt(i * i, 6); WriteLn
  END
END Squares.
```

4. Put the caret on `WriteInt` and press F1. The lower pane explains it.

## Common tasks

| To do this | Do this |
| --- | --- |
| Try a program with a window | `File > Examples > Calc`, then F5 |
| Run a program that draws | `File > Examples > Bounce`, F7 until the bar at the top says GraphTask, then F5 |
| Make a program that runs without !Modula2 | F6 |
| Make an application to double-click | Ctrl-F6. It is written beside the program |

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | check, and run nothing |
| F8, Shift-F8 | the next error, the one before |
| F1 | help on the library's name at the caret |
| Ctrl-F, F3, F4 | find, find the next, replace |
| Ctrl-G, Ctrl-K | go to a line, delete the line |

## Files

A program, or the inside of a module, is a Modula2 file. What a module offers is an M2Def file. A double-click runs a program, and Shift with a double-click edits it here.

## Advice

- **Put reserved words in capitals.** `MODULE` and `BEGIN` are words of the language, and `Module` is a name. Capitals count in every name too.
- **Save the modules of a program in one folder.** The compiler looks for them beside the program. The save box offers the right name for each.
- **Press F5 in any module.** In a module that is not a program, it runs the program that you ran last, so you need not go back.
- **Let the compiler take you to the fault.** An error in another module opens that module, with the caret at the place.
- **Stop a program before you go on typing.** While it runs in the lower pane, your keys go to it and not to the text. Escape stops it.
- **Look inside !Modula2 for the rest of the examples.** The menu shows the first sixteen. Notes and Planner, two applications with windows, are in its Examples folder.
- **Move to [!ModulaIDE](modulaide.md) for the third module.** It keeps the files together, and helps with classes and windows.

## More

- [The Modula-2 book](../ROSLINLANG/modula2/README.md) has a tutorial, the language, the library and the desktop.
- [The article](../languages/Modula-2/README.md) introduces the language.
- [!Oberon](oberon.md) has Wirth's next language, and [!Pascal](pascal.md) the one before.

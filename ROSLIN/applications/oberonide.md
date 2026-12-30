# !OberonIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!OberonIDE**

!OberonIDE is for programs in [Oberon](oberon.md) that have several modules. It shows the modules at the left, the text in the middle, and a picture of the program's records at the right, each below the one that it extends. It is itself written in Oberon, and it uses the compiler in !Oberon.

![!OberonIDE: a drawing program, with its types as a diagram at the right](pictures/oberonide.jpg)

## How to start

1. Open !OberonIDE from the Languages tab of !Launch. The first time, it makes a small project of two modules.
2. Press F5. What the program writes is at the foot.
3. Click MENU and choose `Examples > Animals`. You have a copy of your own.
4. Look at the picture at the right. Dog and Cat are below Animal, which they extend. Click a box to go to its place in the text.
5. Press F5. The cat has nine lives.

Choose `New project` for a program of your own, or for an application with a window, a menu and documents. The new project runs before you have changed a word.

## Extend a record

Oberon wants you to say what may be extended. This is the form.

```oberon
Shape* = POINTER TO EXTENSIBLE RECORD name*: ARRAY 32 OF CHAR END;
Circle* = POINTER TO RECORD (Shape) radius*: REAL END;
PROCEDURE (s: Shape) Area* (): REAL, NEW, EXTENSIBLE;
PROCEDURE (c: Circle) Area* (): REAL;
```

`NEW` marks the first procedure of that name. If you leave out a word, the compiler says which.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F3 | save every module |
| F8, Shift-F8 | the next problem, the one before |
| F4, Ctrl-B | go to where the name at the caret is declared, and back |
| Shift-F4, F2 | where the name is used, rename it everywhere |
| Ctrl-F, Ctrl-G | find in all the modules, the next |
| Ctrl-E | open the program's window in !Glazier |
| Ctrl-F9 | build an application |

## Files

A project is a folder of Oberon files. Those that you make here are in Programs in Home. Drop any other folder of modules on the icon to open it.

## Advice

- **Press F4, look, and press Ctrl-B.** You can read a procedure in another module, or in the library, and be back where you were.
- **Mend every mistake before you rename.** F2 needs a program that compiles. It changes nothing if the new name would mean something else somewhere.
- **Hide the picture on a small screen.** `Show types` takes it away, and the text has the room.
- **Stay in the module that you are changing.** F5 runs the program, whichever of its modules is shown.
- **Read the reason beside a trap.** A program that uses a NIL pointer or goes past the end of an array stops, and its line is shown.
- **Give away what Ctrl-F9 builds.** The application has a program for Arm and one for Intel, and needs no !Oberon.

## More

- [The chapter on the IDE](../ROSLINLANG/oberon/guide/05-the-ide.md) has every key, in [the Oberon book](../ROSLINLANG/oberon/README.md).
- [Windows and programs](../ROSLINLANG/oberon/desktop/05-windows-and-programs.md) shows a window drawn in [!Glazier](glazier.md) and used from Oberon.

# !Oberon

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Oberon**

Oberon is the language that Niklaus Wirth made after Pascal and Modula-2, and he made it smaller than Modula-2. !Oberon has Component Pascal, its later form, and takes modules written in Oberon-2 as well. You never free memory yourself, and a program can open windows on the desktop. !Launch is written in it.

![!Oberon: a drawing program running in front of its source](pictures/oberon.jpg)

## How to start

1. Open !Oberon from the Languages tab of !Launch. The first time, a small program is there already.
2. Press F5. Its greeting appears in the lower pane.
3. Choose `File > New`, type this, and press F5.

```oberon
MODULE Words1;
  IMPORT Out;

  TYPE
    Word = POINTER TO RECORD
      text: ARRAY 32 OF CHAR;
      next: Word
    END;

  VAR first, w: Word;

  PROCEDURE Add (text: ARRAY OF CHAR);
    VAR w: Word;
  BEGIN
    NEW(w); w.text := text$; w.next := first; first := w
  END Add;

BEGIN
  Add("pear"); Add("apple"); Add("plum");
  w := first;
  WHILE w # NIL DO Out.String(w.text); Out.Ln; w := w.next END
END Words1.
```

It writes plum, apple and pear: the last word added comes first.

4. Now choose `File > Examples > Planner` and press F5. An empty room opens. Click Table or Chair to put one in, and drag it about.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F8, Shift-F8 | the next mistake, the one before |
| F1 | what the name at the caret is |
| F6 | build a program that runs without !Oberon |
| Ctrl-F6 | build an application, for Arm and for Intel |
| Ctrl-L | open the layout beside the program in !Glazier |
| Ctrl-F, F3, F4 | find, find the next, replace |

## Files

Programs are Oberon files. A double-click runs one in a task window, and Shift with a double-click edits it here.

## Advice

- **Stop typing, and read the line at the foot.** The program is checked as you write, so a red mark by a line tells you before you run it.
- **Give the file the module's name.** `MODULE Words` belongs in a file called Words, beside the program that imports it. Otherwise it is not found.
- **Put a star after what others may use.** `Add*` can be called from another module. Without the star, nobody outside sees it.
- **Put semicolons between statements.** The last statement before `END` needs none.
- **Read the library.** It is inside !Oberon, in lib, in Oberon.
- **Use [!OberonIDE](oberonide.md) for more than two modules.** !Oberon is the quicker for one.

## More

- [The Oberon book](../ROSLINLANG/oberon/README.md) has a tutorial, the language and [a first window](../ROSLINLANG/oberon/desktop/01-a-first-window.md).
- [!Modula2](modula2.md) and [!Pascal](pascal.md) have the languages that came before.
- [!Code](code.md) has Oberon too, and completes names as you type them.

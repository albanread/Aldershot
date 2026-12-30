# !Glazier

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Glazier**

!Glazier draws the windows of programs. You drag buttons, fields and lists into a window and try it, and !Glazier makes a program that opens it. It writes for BBC BASIC, WimpBASIC, C++, Python, Lisp, Logo, Modula-2, Oberon and Beef.

![!Glazier: a shopping list being designed, and being tried at the right](pictures/glazier.jpg)

## How to start

This makes a window, and a Python program for it.

1. Open !Glazier from the Editors tab of !Launch, and click its icon. The editor and an empty window open.
2. Click `window1`, at the top of the tree in the middle. At the right, change **Name** to `greet` and **Title** to `Greeting`. Press Return after each.
3. Click **Body** in the tree. Double-click **Field** in the parts at the left. Set its **Name** to `who` and its **Label** to `Your name`.
4. Double-click **Button**. Set its **Name** to `hello` and its **Text** to `Hello`.
5. Press F5 to try the window, and F5 again to stop.
6. Press F3, and drag the icon to a new folder. The name `Layout` will do.
7. Choose MENU > `Make files for > Python`. Two files appear beside the layout.
8. Open `greet.py` (the Filer shows `greet/py`) in [!Code](code.md). In place of `pass` under `def hello`, put this line, keep its indent, and save.

```python
self["who"] = "Hello, " + self["who"]
```

Double-click `greet.py`. Type your name and click the button.

## Common tasks

| To do this | Do this |
| --- | --- |
| Put two things side by side | drop one at the side of the other |
| Put buttons at the right | put them in a row, and set the row's **Across** to Right |
| Give the window a menu or a toolbar | choose the window in the tree, and tick it |
| Shade a button until a line of a list is chosen | click the list, and set **Shares its value as** to A new model; then click the button, and **New link** |
| See the window small, large and in other themes | MENU > `Proof sheet` |

## Keys

| Key | What it does |
| --- | --- |
| F3, F5 | save, try the window |
| Ctrl-Z, Ctrl-Y | undo, do again |
| Ctrl-K | delete what is chosen |
| Ctrl-U | clear the field you are typing in |

## Advice

- **Name things before you make the files.** The files and handlers take their names from the window and its buttons.
- **Arrange, do not measure.** Use rows, stacks and forms, and tick **Takes spare room** on what should grow.
- **Write only in your own file.** The one with `layout` in its name is written again each time. To yours, !Glazier only adds, and asks first.
- **Look at the proof sheet before you finish.** It says under each picture what does not fit. One has longer words, as another language may.
- **Give a table or a tree some sample rows.** You see them while you make and try the window, and never in your program.

## More

- [Declaritive and !Glazier](../ROSLINLANG/declaritive/README.md) is the book. [A first window](../ROSLINLANG/declaritive/glazier/02-a-first-window.md) makes a shopping list.
- [!Diorama](diorama.md) makes 3D scenes for a window to show.
- [!WimpBASIC](wimpbasic.md) has a window designer inside it.

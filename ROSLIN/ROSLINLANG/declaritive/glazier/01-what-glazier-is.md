# What !Glazier is

`!Glazier` draws the windows of programs. You drag buttons, fields, lists and other controls into a window, and see it as the program will show it. Nothing is positioned by measurement. Instead, you draw the arrangement of stacks, rows, forms and grids that [Arranging a window](../guide/02-arranging-a-window.md) describes.

![!Glazier with a new window: the editor on the left, the window being made on the right](../pictures/glazier-new.png)

## Layouts

`!Glazier` saves its work as a *layout*, which is a file of type Glazier (&A8B) that contains a window's [description](../guide/01-a-first-window.md#the-description) in JSON, and nothing else. Therefore:

- a layout typed by hand opens in `!Glazier`, and one that it created can be read and edited in a text editor;
- a program in any language with Declaritive can load it;
- `!Glazier` changes only the places in the file that you change. Comments, the order of items, and properties that it has no words for are preserved.

A program loads its layout when it starts. The window can be changed, or translated into another language, without rebuilding the program, provided that the controls the program uses keep their names.

## The program's files

`!Glazier` also creates the files of a program from a layout. One file loads the window and calls a procedure for each event. The other is yours, and has an empty procedure for each event for you to complete. `!Glazier` never changes what you have written there.

It creates them in nine languages: BBC BASIC, Beef, C++, Lisp (with functions or with classes), Logo, Modula-2, Oberon, Python and WimpBASIC. WimpBASIC needs only the second file, because its compiler reads the layout. See [The program's files](06-the-programs-files.md). In the other languages you write the program yourself and load the layout with one call, which [The calls in each language](../reference/01-the-calls-in-each-language.md) names.

## Its windows

| Window | What it is for |
|---|---|
| The window being made | It is the real window, drawn by Declaritive. Its title ends in "(being made)". Its controls are not live. A click chooses one and a drag moves it |
| The editor | It has the parts on its left, the tree of the window's contents in the middle, and the properties of the chosen item on its right. The line at the foot shows where the chosen item is, and what was last done |

Click SELECT on the icon on the icon bar for a new window. Double-click a layout, or drag it to the icon, to open it. Several can be open at once.

`!Glazier` can also be started from other editors. `!CppIDE` and `!OberonIDE` open a project's layout in it, and `!LogoIDE` and `!ModulaIDE` create applications whose windows are drawn in it.

## What it does not do

- A file of several windows is preserved in full, but only the first is shown.
- It has no words for some properties and types. An item that it does not recognise is shown if Declaritive can show it, can be moved and deleted, and keeps what the file specifies for it. To change it, edit the file.
- The pictures of tiles, the widths of a tree's columns and the items of a drawing are changed in the file, or by the program.

## See also

- [A first window in !Glazier](02-a-first-window.md)
- [Windows in files](../guide/06-menus-save-boxes-and-files.md#windows-in-files)

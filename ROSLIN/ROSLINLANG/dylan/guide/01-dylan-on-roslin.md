# Dylan on ROSLIN

There are two applications for Dylan, and either can be used for any program.

| Application | What it is |
|---|---|
| `!Dylan` | The language itself, with the `*Dylan` command and a simple editor. Use it to start with, and for programs of one file |
| `!DylanIDE` | A view of a whole program, showing its classes, functions and methods wherever they are in its files. Use it for programs of several files, to find your way around a program, and to change one while it runs. It needs `!Dylan` |

`!Code` supports Dylan too. It is an editor for many languages, and opens a Dylan project. It marks errors as you type, and F4 goes to a definition.

## Starting

Both are among the system's applications. Double-click `!Dylan` to open its editor, which contains a small program that can be run immediately. Double-click `!DylanIDE` to open the Projects window. Its icon stays on the icon bar until you quit from the icon's menu.

## Files

| Type | Name | What it is |
|---|---|---|
| &A88 | Dylan | A program, or a file of one. Double-click it to run it in a task window. Shift-double-click opens it in `!Dylan`'s editor |
| &A87 | DylanRef | The location of a definition, as saved by `!DylanIDE`. Double-click it to go there |
| &FFF | Text | A `.lid`, which names the files of a program: see [Libraries and modules](../language/10-libraries-and-modules.md#several-files) |

A file from another system has a name that ends in `.dylan`. The ending is shown as `/dylan` on the desktop, and the file works unchanged.

Dylan files had the type &A7D in the first releases. Such a file now appears to belong to another application, and `*SetType NAME A88` corrects it.

## Which way of running

| You want | Do |
|---|---|
| to try an expression | Type it in `!DylanIDE`'s listener, or after `*Dylan -e` |
| to run a program | Press F5 in either application, or double-click its file |
| to give it arguments | [`*Dylan NAME -- ARGUMENTS`](02-the-dylan-command.md) |
| to change it while it runs | [The listener](07-dylanide-listener.md) |
| to have it run quickly from the start, or on a machine without `!Dylan` | [Build it](../riscos/01-building-a-program.md) |

A program is compiled each time it is run from its source, which takes a second or two. It then runs as fast as one that was built.

## This book

Help in the menu of either application opens this book. The book is kept in `Home.Documents.ROSLINLANG`, with the books for the other languages, and `!ViewHelp` searches all of them.

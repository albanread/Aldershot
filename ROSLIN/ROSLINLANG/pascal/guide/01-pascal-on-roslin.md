# Pascal on ROSLIN

`!Pascal` is one of the system's applications. Double-click it to open the editor. The first time, it contains a small program that can be run immediately, and after that the program you loaded or saved last.

## What the application holds

| Item | What it is |
|---|---|
| `bin/pascal` | The compiler, which also runs the program. `*Pascal` runs this |
| `bin/ide` | [The editor](03-the-editor.md) |
| `Examples` | Programs to read and edit, listed in the editor's File menu |
| `Units` | Empty at first. A [unit](../language/09-units.md) you put here can be used by every program |
| `!Help` | A short help text |

The units `Crt`, `Dos` and `Graph` are built into the compiler.

## Files

| Type | Name | What it is |
|---|---|---|
| &A89 | Pascal | A program or a unit. Double-click a program to run it in a task window. Shift-double-click opens the file in the editor |

A file from another system usually has a name ending in `.pas`. It is shown as `/pas` on the desktop, is given the type Pascal because of that ending, and works unchanged.

## Which way of running

| You want | Do |
|---|---|
| to run a program | Press F5 in the editor, or double-click its file |
| to see its errors without running it | Press F9 in the editor, or `*Pascal -c NAME` |
| to give it arguments | [`*Pascal NAME ARGUMENTS`](02-the-pascal-command.md) |
| colours and the cursor, with the unit [Crt](../library/06-crt.md) | Double-click it. The lower part of the editor shows only its text |
| a program that runs without `!Pascal` | [Build it](02-the-pascal-command.md#building) |
| pictures, with the unit Graph | Run it [in `!GraphTask`](../riscos/02-graphics.md) |

A program is compiled each time it is run. That takes a moment, and then it runs as machine code.

## This book

Help, Manual in the editor opens this book. It is kept in `Home.Documents.ROSLINLANG`, with the books for the other languages, and `!ViewHelp` finds words in all of them.

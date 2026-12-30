# The editor

Double-click `!Pascal` to open its window. It contains the program that you loaded or saved last, or the first time a small example. The program is at the top, its output is below, and the last line shows the caret's position and what happened. ROSLIN's other languages use the same editor, so some of its menus have entries that Pascal does not use.

## Running

Press F5 to run the program. It is saved first, or written to a scratch file if it has no name yet. Keys you type while it runs are sent to it, and Escape stops it.

F9 compiles the program without running it.

An error moves the caret to its position and marks the line. The compiler stops at the first error, so correct it and press F9 again to find the next. Clicking the error in the lower part also moves to it.

A run-time error also moves the caret to its line, if the error is in this program and not in a unit.

## Where it runs

Run in, in the Run menu, sets where F5 runs the program, and F7 changes to the next place.

| Place | For |
|---|---|
| Output pane | programs that write and read text. This is the default |
| GraphTask | programs that draw, with the unit [Graph](../riscos/02-graphics.md) |

The output pane shows text only. A program that uses [Crt](../library/06-crt.md) for colours or to move the cursor writes its text there without them. Double-click its file to see it in full.

GamePane and Wimp task, which other languages use, are greyed out because a Pascal program cannot use them.

## Building

Build for, in the Run menu, creates a program that runs [without `!Pascal`](02-the-pascal-command.md#building). It is saved beside your program, and is named after it and the place it is built for, such as `Hello-Command`. The directory that contains it opens when it is ready. A program that has no file yet is built in `Programs` in your Home. F6 builds for the place where F5 runs the program.

| For | Then |
|---|---|
| Command | Double-click it |
| GraphTask | Drag it to `!GraphTask`, otherwise it draws nothing |

Build application is for other languages.

## Keys

| Key | |
|---|---|
| F5 | Run |
| F9 | Compile only |
| Escape | Stop the program |
| F6 | Build |
| F7 | The next place to run in |
| F8, Shift-F8 | The next error, the previous error |
| Ctrl-N, Ctrl-O, Ctrl-S, Ctrl-Q | New, open, save, quit |
| Ctrl-Z, Ctrl-Y | Undo, redo |
| Ctrl-X, Ctrl-C, Ctrl-V, Ctrl-A | Cut, copy, paste, select all |
| Ctrl-F, F3, F4 | Find, find the next, replace all |
| Ctrl-G, Ctrl-K | Go to a line, delete the line |
| Ctrl-Left, Ctrl-Right | The start and the end of the line |
| Ctrl-Up, Ctrl-Down | The start and the end of the program |

If another program changes the file while it is open here, as `!Code` or a script may, it is read again and the line at the foot reports this. Undo reverses it. If you have also changed it here, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

Shift with the cursor keys selects text, and so does dragging with SELECT.

## The menus

The menus are at the top of the window, and the Menu button also shows them.

| Menu | Has, in addition to what the keys do |
|---|---|
| File | Recent, the last eight programs. Examples, which opens each as a new program without a name, so that it can be edited freely. Save as |
| Edit | |
| Run | Run in, Build for |
| Help | Manual, which opens this book. Keys, which lists the keys. About |

Reserved words, the most used names, strings and `{ }` comments each have their own colour. Comments in `(* *)` are also valid, but are not coloured.

A name typed in the save box without a directory saves the program in `Home.Documents.Pascal`.

If the program has changes that are not saved, New, Open, Quit, closing the window and shutting down the desktop ask first. The choices are Save, Discard and Cancel. The editor also keeps a copy of unsaved changes while you work, about once a minute. After a fault or a power cut, it offers you that copy when you next start it.

## Examples

| Program | Shows |
|---|---|
| Hello | writing, and reading a name |
| Primes | an array, loops, and numbers in columns |
| Queens | a procedure that calls itself, a set, and eight queens that leave each other alone |

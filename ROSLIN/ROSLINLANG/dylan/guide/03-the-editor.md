# The editor in !Dylan

Double-click `!Dylan`, and its window opens with a small program. The program is at the top, its output is below, and the last line shows the position of the caret and what happened.

![The program Shapes in the editor, after F5](../pictures/ide.jpg)

## Running

Press F5 to run the program. It is saved first, or written to a scratch file if it has no name yet. Keys you type while it runs are sent to it, and Escape stops it.

F9 compiles the program without running it.

An error moves the caret to its position and marks the line. F8 moves to the next error, and Shift-F8 to the previous one. Clicking an error in the lower part also moves to it.

![An error in line 4: a number is missing after the plus sign](../pictures/ide-error.jpg)

One mistake often causes several errors. Correct the first, and press F9 again.

## Keys

| Key | |
|---|---|
| F5 | Run |
| F9 | Compile only |
| Escape | Stop the program |
| F8, Shift-F8 | The next error, the previous error |
| F7 | The next place to run in: see [The menus](#the-menus) |
| F6 | Build the program for that place, as a file beside it |
| Ctrl-N, Ctrl-O, Ctrl-S, Ctrl-Q | New, open, save, quit |
| Ctrl-Z, Ctrl-Y | Undo, redo |
| Ctrl-X, Ctrl-C, Ctrl-V, Ctrl-A | Cut, copy, paste, select all |
| Ctrl-F, F3, F4 | Find, find the next, replace all |
| Ctrl-G, Ctrl-K | Go to a line, delete the line |
| Ctrl-L | Open the window layout beside the program in `!Glazier` |
| Ctrl-Left, Ctrl-Right | The start and the end of the line |
| Ctrl-Up, Ctrl-Down | The start and the end of the program |

If another program changes the file while it is open here, as `!Code` or a script may, it is read again, and the line at the foot tells you. Undo restores the previous text. If you have changed it here too, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

Shift with the cursor keys selects text, and so does dragging with SELECT.

## The menus

The menus are at the top of the window, and the Menu button also shows them.

| Menu | Contains, besides what the keys do |
|---|---|
| File | Recent, which lists the last eight programs. Examples, which opens each as a new program without a name, so that it can be changed freely. Save as |
| Edit | |
| Run | Run in, which sets where the program runs: in the lower part of the window, in `!GraphTask` or `!GamePane`, or as a desktop program. Dylan programs use the first, even when they have their own windows |
| Help | Manual, which opens this book. Keys |

Closing the window, opening another program or quitting asks what to do if the program is not saved: Save, Discard or Cancel.

`!Dylan` keeps a copy of a program that is changed and not saved. If it stops, or the machine does, it offers the program when you next start it, and opens it not saved, for you to look at.

## Examples

| Program | Shows |
|---|---|
| Hello | the smallest program |
| Shapes | classes, slots and a generic function |
| Conditions | `error`, `exception` and `cleanup` |
| Fib | a function that calls itself, and a `for` |
| Window | a desktop window: see [Windows](../riscos/02-windows.md) |

There are more in [The samples](08-samples.md).

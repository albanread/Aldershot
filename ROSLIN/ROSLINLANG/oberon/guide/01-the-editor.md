# The editor

Click on `!Oberon`. Its window shows the program above and its output below.

The editor checks the program while you type. Shortly after you stop, each line with a mistake has a red mark beside it, and the line at the foot of the window describes the first mistake.

![A mistake, marked as it was typed](../pictures/editor.png)

| Key | What it does |
|---|---|
| F5 | runs the program, and what you type is then sent to it |
| Escape | stops it |
| F8, Shift-F8 | move to the next mistake, and to the previous one |
| F1 | shows what the name at the caret is, and where it comes from |
| F6 | builds a program beside the source |
| Ctrl-F6 | builds an application there, for both kinds of computer |
| Ctrl-L | opens the program's window in `!Glazier`, if it has a [layout](../desktop/05-windows-and-programs.md) beside it |
| F9 | looks for mistakes without running it |
| Ctrl-S, Ctrl-O, Ctrl-N | save, open, new |
| Ctrl-F, F3, F4 | find, find again, replace |
| Ctrl-G | goes to a line |
| Ctrl-Z, Ctrl-Y | undo and redo |

If another program changes the file while it is open here, as `!Code` or a script may, the file is read again and the line at the foot reports this. Undo reverses the change. If you have changed it here too, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

The menus offer the same actions, and File also has Examples and Recent.

If the program ends with a trap, the caret moves to the line. A mistake in a module that yours imports is also in the list, and F8 or F5 opens that module at its line.

In a module that has no statements, F5 runs the program that you ran last, so you can stay in the module that you are changing.

## In !Code

`!Code` supports Oberon for programs of many modules, and does more. It completes names as you type them, goes to the declaration of a name (F4), lists where it is used (Shift-F4), and renames it everywhere. New project, on the Project menu, offers an Oberon program of two modules as a starting point.

# The Modula-2 IDE

The IDE is the editor that opens when you double-click `!Modula2`. It is laid out like the classic integrated environments, with one window that contains a menu bar, the program with line numbers and syntax colours, an output pane and a status line. F5 saves, compiles and runs the program, and the output appears in the pane below it. For a program of several modules, or an application with a window that you draw, [!ModulaIDE](11-modulaide.md) has more to offer. The same program, `bin/ide`, is also used for FasterBASIC, BCPL, Dylan, Pascal and Oberon. For Modula-2 it is started as `bin/ide -lang modula2`.

## Starting the IDE

- Double-click `!Modula2`. The IDE opens the program that you loaded or saved last. If there is none, it opens a new program that contains a short example.
- Use the Filer's edit action on a file of type &A7B. The IDE opens with that file.
- Drop a file on the IDE's window. The IDE loads files of type &A7B (Modula2), &A7C (M2Def) and &FFF (Text). Any other type produces the status `Not a Modula-2 program`.

When the program has unsaved changes, the IDE asks before it replaces or closes it. Discard abandons the changes, Cancel leaves everything unchanged, and Save saves the program first. Return is Save, and Escape is Cancel.

## The window

| Part | What it shows |
|---|---|
| The menu bar | The menus File, Edit, Run and Help. Click a title to open its menu. At the right it shows where F5 runs the program. |
| The program | The text, with line numbers in a gutter on the left. Reserved words, comments, strings and numbers have their own colours. The line of the last error is marked. |
| The output pane | Eight lines of the running program's output, on a dark background. The IDE keeps the last 500 lines. |
| The status line | The caret's line and column, and what the IDE is doing: `Running`, `Finished`, `Error at line 12, column 5: <message>`, and so on. |

The text is shown in the outline font `Corpus.Medium` at 12 point, or in the system font if that font is not available.

## The menus

A click with MENU anywhere outside the menu bar opens the File menu, unless a program is running.

| Menu | Item | Key | Action |
|---|---|---|---|
| File | New | Ctrl-N | Start a new program. |
| File | Open... | Ctrl-O | Open a window in which you type a file's name or drop a file from a Filer window. |
| File | Recent | | Open one of the last eight programs loaded or saved. |
| File | Examples | | Open one of the [examples](09-examples.md), by name, as a new, untitled program. They are in groups by the alphabet, such as Bench to Exceptions: move right from a group to its names. |
| File | Save | Ctrl-S | Save the program to its file. An untitled program opens the Save as box. |
| File | Save as... | | Open the Save as box. Drag its icon to a Filer window or type a name. |
| File | Quit | Ctrl-Q | Close the IDE. |
| Edit | Undo | Ctrl-Z | Undo the last change. |
| Edit | Redo | Ctrl-Y | Redo the change that was undone. |
| Edit | Cut, Copy, Paste | Ctrl-X, Ctrl-C, Ctrl-V | Use the desktop's clipboard. |
| Edit | Select all | Ctrl-A | Select all the text. |
| Edit | Delete line | Ctrl-K | Delete the line that contains the caret. |
| Edit | Find... | Ctrl-F | Find text. |
| Edit | Find next | F3 | Go to the next match. |
| Edit | Replace... | F4 | Replace every occurrence. |
| Edit | Go to line... | Ctrl-G | Move the caret to a line, by its number. |
| Run | Run | F5 | Save the program and run it where the Run in setting specifies. |
| Run | Check | F9 | Compile the program without running it. |
| Run | Stop | Escape | Stop the running program. |
| Run | Next error | F8 | Go to the next error. |
| Run | Previous error | Shift-F8 | Go to the error before. |
| Run | Run in | F7 | Choose where F5 runs the program: Output pane, GraphTask, GamePane or Wimp task. |
| Run | Build for | F6 | Write a bundle for Command, GraphTask, GamePane or Wimp task. |
| Run | Build application | Ctrl-F6 | Make the program a desktop application. |
| Run | Edit layout | Ctrl-L | Open the layout beside the program in `!Glazier`. |
| Help | Help on word | F1 | Explain the library name at the caret, in the output pane. |
| Help | Keys | | List the keys. |
| Help | Manual | | Open this book in `!Books`. |
| Help | About... | | Show what the IDE is. |

## Editing keys

| Key | Action |
|---|---|
| Left, Right | Move the caret one character. |
| Up, Down | Move the caret one line, keeping its column. |
| Page Up, Page Down | Move the caret one window of lines. |
| Home | Move the caret to the start of the line. |
| Copy (End) | Move the caret to the end of the line. |
| Return | Start a new line with the same indentation as the current one. |
| Tab, Ctrl-I | Insert two spaces. |
| Backspace | Delete the character before the caret. |
| Delete | Delete the character after the caret. |
| Shift-Left, Shift-Right | Extend the selection by one character. |
| Ctrl-A | Select all the text. |
| Ctrl-C | Copy the selection to the desktop's clipboard. |
| Ctrl-X | Cut the selection to the clipboard. |
| Ctrl-V | Paste from the clipboard. |
| Ctrl-F | Find. Type the text on the status line and press Return. The search starts at the caret and wraps to the top. Escape ends the search. |
| F3 | Find the next occurrence. |
| F4 | Replace. Type the text to find, Return, the new text and Return. Every occurrence is replaced, and one Ctrl-Z restores them all. |
| Ctrl-G | Go to a line. Type its number and press Return. |
| Ctrl-Left, Ctrl-Right | Move the caret to the start or end of the line. |
| Ctrl-Up, Ctrl-Down | Move the caret to the start or end of the program. |

A drag with SELECT selects text, and a click with ADJUST extends the selection. Typing replaces the selection.

## Running a program

F5 runs the program. What happens depends on the Run in setting.

### The output pane

With Run in set to Output pane, the default, F5 performs these steps:

1. The IDE decides which file to compile. A saved program with no changes is compiled from its file. A program with a file and unsaved changes is saved first. An untitled program is written to a scratch file in a temporary directory, named after the module in its `MODULE` line and given type &A7B. The directory is created under `/tmp` and removed when the IDE quits.
2. It starts `bin/modula2` with the file, on a pseudo-terminal of 100 columns and 8 rows, with `TERM` set to `dumb`.
3. The status line shows `Running`, and the program's output appears in the output pane. Carriage returns and other control characters are discarded, backspace and delete erase, and tabs become spaces.
4. Keys that you type while the program runs are sent to the program. Return ends a line of input.
5. Each error line that the compiler prints, in the form `file:line:column: error: text`, is kept in a list. The first moves the caret to that place and sets the status to `Error at line N, column C: <message>`, or `Error 1 of 3, line N, column C: <message>` when there are several. F8 and Shift-F8 step through the rest, and a click on an error in the output pane goes to it. An error in a module that the program imports opens that module at the place, if its file is beside the program.
6. When the program ends, the status shows `Finished`, or `Finished, exit code N` if the exit status is not 0. A program ended by a signal shows 128 plus the signal's number. After an error, the status names the error.

Pressing Escape while the program runs stops it, because the IDE then sends it the signal `SIGTERM`. The status then shows `Stopped`.

### GraphTask and the game pane

With Run in set to GraphTask or GamePane, F5 saves the program in the same way and compiles it first, so that its errors are shown in the output pane. If there are none, it starts `!GraphTask` or `!GamePane` with the program's file, and the status shows `Running in GraphTask` or `Running in GamePane`. The application then runs `bin/modula2` on the file itself. [Run targets and bundles](06-run-targets-and-bundles.md) describes these targets.

The application is the one that the Filer has seen, or the one beside `!Modula2`. If the application cannot be started, the status shows `Cannot start GraphTask: ...` with the error.

## Build for

Build for writes a [bundle](../glossary.md#b), which is one executable file that contains `bin/modula2`, the program's source, your own modules that it uses and the whole standard library. F6 builds for the current Run in setting (Command for the output pane). The Build for submenu also offers Wimp task.

The bundle is written beside the program, or in `Programs` in your home directory if the program has no file. Its name is the program's name, a hyphen and the target, with spaces replaced by underscores, and its type is &FE6. For the program `Hello`:

| Target | Bundle |
|---|---|
| Command | `Hello-Command` |
| GraphTask | `Hello-GraphTask` |
| GamePane | `Hello-GamePane` |
| Wimp task | `Hello-Wimp_task` |

The status shows `Built for GraphTask: Hello-GraphTask`. [Run targets and bundles](06-run-targets-and-bundles.md#bundles) describes how a bundle runs.

## Saving

Save writes the text to a new file beside the old one and then renames it over the old one, so a failed save never leaves half a file. A name typed in the Save as box without a directory saves the program in `Home.Documents.Modula-2`.

If the program has changes that are not saved, New, Open, Quit, closing the window and shutting down the desktop ask first. The IDE also keeps a copy of unsaved changes while you work, about once a minute. After a fault or a power cut, it offers you that copy when you next start it.

If another program changes the file while it is open here, as `!Code` or a script may, the IDE reads it again and the line at the foot reports this. Undo restores the previous text. If you have also changed it here, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

## Messages

| Status | Meaning |
|---|---|
| `Running` | A program is running in the output pane. |
| `Finished` | The program ended with exit status 0. |
| `Finished, exit code N` | The program ended with exit status N. |
| `Stopped` | You stopped the program with Escape. |
| `Checked: no errors` | F9 compiled the program and found nothing wrong. |
| `Error at line N, column C: ...` | The compiler reported an error there. The caret is at that place. |
| `Not run in GamePane: it did not compile` | F5 found an error before it started the application. |
| `F5 runs it in: GraphTask` | F7 or the Run in menu changed the setting. |
| `Cannot make a pseudo-terminal` | The IDE could not start the program. |
| `Cannot write the program to run it` | The scratch copy could not be written. |
| `Cannot start GamePane: ...` | The application could not be started. |
| `Not a Modula-2 program` | A file of another type was dropped on the window. |
| `Cannot save <file>` | The file could not be written. |
| `Built for <target>: <name>` | Build for wrote a bundle. |
| `Cannot write <file>` | Build for could not write the bundle. |

## See also

- [Running programs](05-running-programs.md)
- [Run targets and bundles](06-run-targets-and-bundles.md)
- [Modula-2 in Code and Make](07-code-and-make.md)

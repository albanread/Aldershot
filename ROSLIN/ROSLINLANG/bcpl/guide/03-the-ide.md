# The IDE

The IDE is a single-window editor for BCPL programs. It is the same program that edits FasterBASIC, Modula-2, Dylan, Pascal and Oberon, started with `-lang bcpl`. One window contains a menu bar, the program with line numbers and syntax colours, an output pane and a status line. F5 runs the program, and its output appears in the pane below it.

## Starting the IDE

The IDE starts when you double-click `!BCPL`, or when you use the filer's edit action on a BCPL file. The command that starts it is:

```text
<BCPL$Dir>.bin.ide -lang bcpl [<file>]
```

With no file, the IDE opens the program that you loaded or saved last. If there is none, it opens a new program that contains a short example:

```bcpl
// A BCPL program: F5 runs it
LET START() BE WRITES("Hello from BCPL on ROSLIN*N")
```

## The window

```mermaid
flowchart TD
    bar["Menu bar: File, Edit, Run, Help"]
    text["The program, with line numbers and colours"]
    out["Output pane: what the program prints"]
    status["Status line: what the IDE did last"]
    bar --> text --> out --> status
```

- **The menu bar** contains the File, Edit, Run and Help menus. Click a menu's name to open it. The MENU button anywhere else opens the File menu. At the right the bar shows where F5 runs the program, such as `F5 runs in Output pane  Esc stops`.
- **The program** is shown with a line number at the start of each line. BCPL's keywords, comments (`//` to the end of the line, and `/*` to `*/`) and strings and characters (in `"` and `'`) have their own colours.
- **The output pane** shows the last 500 lines that the running program wrote. The program runs on a pseudo-terminal 100 columns wide and 8 rows high.
- **The status line** shows the caret's line and column, and reports what happened, such as `Running`, `Finished`, `Stopped`, `Error at line 12, column 5: <message>` or `F5 runs it in: GraphTask`.

The IDE uses the font `Corpus.Medium` at 12 point, or the system font if that font is missing.

## Keys

| Key | Action |
|---|---|
| F5 | Run the program |
| F9 | Check the program: compile it only, with `-c` |
| Escape | Stop the running program |
| F7 | Choose the next place to run in: the output pane, GraphTask, GamePane or a Wimp task |
| F6 | Build a bundle for the place the program runs in |
| F8, Shift-F8 | Go to the next error, or the previous one |
| F1 | Help on the name at the caret, which may be a builtin or a library module's routine |
| F3 | Find the next match of the text last searched for |
| F4 | Replace: type the text to find, Return, the replacement text, Return |
| Ctrl-N | A new program |
| Ctrl-O | Open a program |
| Ctrl-S | Save the program |
| Ctrl-Q | Quit |
| Ctrl-Z | Undo |
| Ctrl-Y | Redo |
| Ctrl-K | Delete the line |
| Ctrl-G | Go to a line |
| Ctrl-A | Select all |
| Ctrl-C, Ctrl-X, Ctrl-V | Copy, cut and paste, through the desktop's clipboard |
| Ctrl-F | Find: type the text on the status line, then press Return |
| Tab | Insert two spaces |
| Shift-Left, Shift-Right | Extend the selection |
| Page Up, Page Down | Move by a screenful |
| Ctrl-Left, Ctrl-Right | Go to the start or end of the line |
| Ctrl-Up, Ctrl-Down | Go to the start or end of the program |

A drag with SELECT selects text, and ADJUST extends the selection. While a program runs, the keys you type are sent to the program instead of the editor, except Escape, which stops it.

## Menus

| Menu | Items |
|---|---|
| File | New (Ctrl-N), Open... (Ctrl-O), Recent, Examples, Save (Ctrl-S), Save as..., Quit (Ctrl-Q) |
| Edit | Undo (Ctrl-Z), Redo (Ctrl-Y), Cut, Copy, Paste, Select all, Delete line (Ctrl-K), Find... (Ctrl-F), Find next (F3), Replace... (F4), Go to line... (Ctrl-G) |
| Run | Run (F5), Check (F9), Stop (Esc), Next error (F8), Previous error (Shift-F8), Run in (F7), Build for (F6), Build application (Ctrl-F6), Edit layout (Ctrl-L) |
| Help | Help on word (F1), Keys, Manual, About... |

The Run in submenu offers Output pane, GraphTask, GamePane and Wimp task, and ticks the current choice. A Wimp task runs in the output pane too, with `ROSLIN_TARGET` set to `wimp`. The Build for submenu offers Command, GraphTask, GamePane and Wimp task. Recent lists the last eight programs loaded or saved. Examples lists the programs in `!BCPL`'s `Examples` directory, and each opens as a new, untitled program. Build application is for Modula-2 and Oberon. For BCPL it only reports that Build for makes a program. Edit layout opens a layout beside the program in `!Glazier`. Manual opens this book in `!Books`.

## Opening and saving

- **Open...** opens a box in which you type a file name or into which you drag a file from a filer window.
- **Save as...** opens the desktop's save box, with the BCPL file type &A76. Drag its icon to a Filer window, or type a name. A name alone saves the program in `Home.Documents.BCPL`.
- A file of type &A76 or &FFF dropped on the window is loaded. A file of any other type gives the message `Not a BCPL program`.

If the program has changes that are not saved, New, Open, Quit, closing the window and shutting down the desktop ask first. The choices are Save, Discard and Cancel. The IDE also keeps a copy of unsaved changes while you work, about once a minute. After a fault or a power cut, it offers you that copy when you next start it.

If another program changes the file while it is open here, as `!Code` or a script may, it is read again and the line at the foot reports this. Undo restores the earlier text. If you have changed it here too, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

## Running a program

F5 runs the program in the place that Run in names.

1. The IDE saves the program to a file. If the program has never been saved, it writes a scratch copy in a temporary directory.
2. For the output pane, it starts `<BCPL$Dir>.bin.bcpl` with that file on a pseudo-terminal. The status line shows `Running`.
3. What the program prints appears in the output pane. Carriage returns and other control characters are dropped, backspace and delete erase, and tabs become spaces.
4. Each line of output that names an error line, `file:N: error: ...`, is kept in a list of errors. The first moves the caret to line N and sets the status `Error at line N, column C: <text>`, or `Error 1 of 3, line N, column C: <text>` when there are several. F8 and Shift-F8 step through the rest, and clicking an error in the output pane moves to it.
5. When the program ends, the status line shows `Finished`, or `Finished, exit code N` for a non-zero [exit status](02-the-bcpl-command.md#exit-status).

Keys typed while the program runs are sent to it. Return is sent as a carriage return, which the terminal turns into a new line, and Backspace and Delete erase the last character. A program that reads a line with `RDCH` therefore receives what you type in the output pane.

Escape ends the running program. The IDE sends it a termination signal, and the status line then shows `Stopped`.

### Running in GraphTask or the game pane

When Run in names GraphTask or GamePane, F5 first compiles the program in the output pane, with `-c`, so that its errors are reported against their lines. If it compiles, F5 starts that application with the saved program, and the status line shows `Running in GamePane`. The application finds the BCPL compiler from the file type and runs the program in its own window. The output pane is not used. See [run targets](04-running-programs.md#run-targets).

## Building a bundle

F6, or an item of the Build for submenu, writes a [bundle](04-running-programs.md#bundles): one executable file that contains the compiler, the program and the library. Its name is the program's name, a hyphen and the target, for example `Hello-GraphTask`. A space in the target's name becomes an underscore, so the Wimp task target gives `Hello-Wimp_task`. It is written beside the program, or in a directory `Programs` in your home directory if the program has never been saved. The file type is &FE6. The status line then shows `Built for <target>: <name>`.

F6 builds for the current Run in place. The Wimp task target is chosen from the Build for submenu.

## IDE messages

| Message | Cause |
|---|---|
| `Cannot make a pseudo-terminal` | The IDE could not create the terminal on which the program runs. |
| `Cannot write the program to run it` | The scratch copy of the program could not be written. |
| `Cannot start <App>: <error>` | Running in GraphTask or the game pane failed. |
| `Not a BCPL program` | A file of another type was dropped on the window. |
| `BCPL: cannot run <program> (<error>)` | The compiler could not be started. |
| `Cannot read <program>` | Build for could not read the compiler. |
| `Cannot write <file>` | Build for could not write the bundle. |

## See also

- [Running programs](04-running-programs.md)
- [The *BCPL command](02-the-bcpl-command.md)
- [A tutorial](05-tutorial.md)

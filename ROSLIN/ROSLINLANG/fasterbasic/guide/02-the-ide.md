# The IDE

The IDE is the editor that `!FasterBASIC` starts. It is one program, `bin/ide`, shared by FasterBASIC, Modula-2, BCPL, Dylan, Pascal and Oberon, and it is started for FasterBASIC with `ide -lang fasterbasic [<file>]`. Its window contains a menu bar, the program text with line numbers and syntax colours, an output pane and a status line. This chapter describes how to edit, run and build programs with it.

## The window

```mermaid
flowchart TD
    bar["Menu bar: File, Edit, Run, Help"] --> text["Program text with line numbers"]
    text --> out["Output pane: eight rows"]
    out --> status["Status line"]
```

| Part | What it shows |
|---|---|
| Menu bar | The menus File, Edit, Run and Help, and at the right where F5 runs the program, such as `F5 runs in Output pane  Esc stops`. |
| Program text | The program, with a gutter of line numbers. Keywords, strings, numbers and comments have their own colours. |
| Output pane | Eight rows of what the running program prints. It keeps the last 500 lines, and the mouse's wheel over it scrolls back through them. |
| Status line | The caret's line and column, and what the IDE is doing: `Running`, `Finished`, an error line, a find string, or the result of a build. |

The IDE uses the font Corpus.Medium at 12 point, or the system font when that font is missing.

### Syntax colours

The IDE colours FasterBASIC's most used keywords and functions, in any mixture of upper and lower case. The list is only for colouring. The compiler's own keyword list is longer, and is given in the [keyword table](../appendix/05-keywords.md). Some coloured words, such as `CONST`, `TRUE` and `FALSE`, are not FasterBASIC keywords.

A comment starts with `'` or `REM` and runs to the end of the line. A string is enclosed in double quotes.

## Editing

You type into the program text at the caret. The following keys are available.

| Key | Action |
|---|---|
| Return | Start a new line, with the same indent as the line above. |
| Tab | Insert two spaces. |
| Backspace, Delete | Delete the character before or after the caret. |
| Left, Right, Up, Down | Move the caret. |
| Page Up, Page Down | Move by a window's height. |
| Home, Ctrl-Left | Move to the start of the line. |
| Copy (End), Ctrl-Right | Move to the end of the line. |
| Ctrl-Up, Ctrl-Down | Move to the start or the end of the program. |
| Shift with a cursor key | Select, or extend the selection. |
| Ctrl-A | Select all. |
| Ctrl-C, Ctrl-X, Ctrl-V | Copy, cut and paste, through the desktop's clipboard. |
| Ctrl-K | Delete the line that contains the caret. |
| Ctrl-Z, Ctrl-Y | Undo and redo. |
| Ctrl-F | Find. Type the text on the status line and press Return. |
| F3 | Find the next occurrence. |
| F4 | Replace. Type the text to find, Return, the text to put in its place, and Return. Every occurrence is replaced, and Ctrl-Z reverses that in one step. |
| Ctrl-G | Go to a line, by its number. |
| F1 | Show help on the word at the caret. |
| Ctrl-L | Open the [window layout](../riscos/04-desktop.md) beside the program in `!Glazier`. |
| Ctrl-N | Start a new program. |
| Ctrl-O | Open a file. |
| Ctrl-S | Save. |
| Ctrl-Q | Quit. |

You can also select by dragging with SELECT, and extend a selection with ADJUST. Typing replaces the selection.

A find searches forwards from the caret and wraps round to the top of the program. Capitals do not matter. Escape ends a find without searching.

F1 on a keyword shows its form on the status line. On the name of a SWI, such as `OS_ReadVarVal`, it shows what the SWI does and its registers in the output pane.

## Files

- **Open**: Ctrl-O or File, Open opens a box into which you type a file name, or drag a file from a Filer window.
- **Save**: Ctrl-S saves to the program's file. An untitled program is saved through Save as.
- **Save as**: File, Save as opens the desktop's save box. Drag its icon to a Filer window, or type a full name.
- **Recent**: File, Recent lists the last eight programs that you loaded or saved.
- **Examples**: File, Examples opens an example as a new program without a file name, so that you can change it freely.
- **Loading by dragging**: a FasterBASIC file or a text file (&FFF) dropped on the window is loaded. A file of any other type produces the status `Not a FasterBASIC program`.

If another program changes the file while it is open here, as `!Code` or a script may, the IDE reads it again and reports this on the line at the foot. Undo reverses this. If you have also changed it here, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

If the program has changes that are not saved, New, Open, Quit, closing the window and shutting down the desktop ask first. The choices are Save, Discard and Cancel. The IDE also keeps a copy of unsaved changes while you work, about once a minute. After a fault or a power cut, it offers you that copy when you next start it.

## Running a program

Press F5, or choose Run, Run. The IDE saves the program first. An untitled program is written to a scratch file in a directory of the form `/tmp/ide-XXXXXX`, named `Program`.

The IDE then runs `bin/fasterbasic` with the program's file, on a [pseudo-terminal](../glossary.md#p) of 100 columns by 8 rows. While the program runs:

- what it prints appears in the output pane;
- keys you type in the window are sent to the program, so `INPUT` reads what you type;
- Escape stops the program;
- the status line shows `Running`.

When the program ends, the status line shows `Stopped` if you stopped it, `Finished`, or `Finished, exit code N` when its exit status is not 0.

The output pane shows plain text. Carriage returns and other control characters are discarded, Backspace and Delete erase, and tabs become spaces. It does not obey cursor movement or colour codes. Run the program in a task window or in `!GraphTask` when it needs those.

### Errors

When the compiler reports an error, the first error line names a line number, for example `Error at line 4, column 9 (parse): Expected THEN after IF condition`. The IDE moves the caret to that line and column, marks the line, and shows the error on the status line. F8 and Shift-F8 move to the next error and the previous one, and a click on an error in the output pane moves to its line.

F9 compiles the program without running it, so it is the quick way to look for errors. If there are none, the status line shows `Checked: no errors`.

[Messages and error numbers](../appendix/01-messages.md) lists the compiler's messages.

## Where F5 runs the program

The Run menu's **Run in** submenu chooses where F5 runs the program. F7 moves to the next choice.

| Choice | What F5 does |
|---|---|
| Output pane | Runs the program in the IDE, as described above. |
| GraphTask | Compiles the program, and if there are no errors starts `!GraphTask` with its file. The program's text and graphics appear in GraphTask's window. |
| GamePane | Compiles the program, and if there are no errors starts `!GamePane` with its file. The program's graphics appear on the game pane. |
| Wimp task | Runs the program in the IDE, as Output pane does, with the Wimp task as its [run target](03-running-programs.md#run-targets). |

The IDE finds `!GraphTask` and `!GamePane` where the filer has seen them, or in the same directory as `!FasterBASIC`. The status line shows `Running in GraphTask` or `Running in GamePane`, or `Cannot start <App>: <error>`. [Running programs](03-running-programs.md#run-targets) describes the targets.

## Building a runnable program

The Run menu's **Build for** submenu writes a [bundle](../glossary.md#b): one executable file that contains `bin/fasterbasic` and your program's source. F6 builds for the place chosen in Run in. When Run in is the output pane, F6 builds for Command.

| Target | Where the bundle draws its graphics |
|---|---|
| Command | Nowhere. The bundle is a plain command. |
| GraphTask | In `!GraphTask`, as VDU codes. |
| GamePane | On the game pane. |
| Wimp task | Nowhere. The bundle is meant to be a desktop task, such as a [Declaritive](../riscos/04-desktop.md) program. |

The bundle is written beside the program's file, named `<program>-<target>`, with file type &FE6 (UnixEx). Spaces in the target's name become underscores, so a Wimp task build of `Greeter` is `Greeter-Wimp_task`. An untitled program is built into `Programs` in your home directory. The status line shows `Built for <target>: <name>`.

[Bundles](03-running-programs.md#bundles) describes how a bundle runs.

## Menus

| Menu | Items |
|---|---|
| File | New (Ctrl-N), Open... (Ctrl-O), Recent, Examples, Save (Ctrl-S), Save as..., Quit (Ctrl-Q) |
| Edit | Undo (Ctrl-Z), Redo (Ctrl-Y), Cut (Ctrl-X), Copy (Ctrl-C), Paste (Ctrl-V), Select all (Ctrl-A), Delete line (Ctrl-K), Find... (Ctrl-F), Find next (F3), Replace... (F4), Go to line... (Ctrl-G) |
| Run | Run (F5), Check (F9), Stop (Esc), Next error (F8), Previous error (Shift-F8), Run in (F7), Build for (F6), Build application (Ctrl-F6), Edit layout (Ctrl-L) |
| Help | Help on word (F1), Keys, Manual, About... |

Build application is for Modula-2 and Oberon. For a FasterBASIC program, use Build for. Help, Manual opens this book, and Help, Keys lists the keys in the output pane.

Click MENU anywhere in the program text to open the File menu.

## Messages

| Status | Meaning |
|---|---|
| `F5 runs the program; its output appears below. F1 on a keyword helps` | The IDE has started. |
| `Your last program again. File > New starts another` | The IDE has started, and has opened the program you used last. |
| `Running`, `Finished`, `Finished, exit code N` | A run's progress. |
| `Error at line N: ...` | The compiler reported an error on line N. |
| `Checked: no errors` | F9 found no errors. |
| `Not run in <target>: it did not compile` | The program was not started in GraphTask or GamePane. |
| `!<App> is not found: open the directory that holds it, then F5 again` | The filer has not seen `!GraphTask` or `!GamePane`. |
| `Cannot make a pseudo-terminal` | The IDE could not start the program. |
| `Cannot write the program to run it` | The scratch copy could not be written. |
| `Cannot start <App>: ...` | `!GraphTask` or `!GamePane` could not be started. |
| `Not a FasterBASIC program` | A file of another type was dropped on the window. |
| `FasterBASIC: cannot run <prog> (<error>)` | The compiler program could not be started. This line appears in the output pane. |
| `Built for <target>: <name>` | A bundle was written. |
| `Cannot read <prog>`, `Cannot write <file>` | A bundle could not be built. |

## See also

- [Running programs](03-running-programs.md)
- [A first session](04-tutorial.md)
- [The !FasterBASIC application](01-the-application.md)

# The IDE

The IDE is the editor that `!FasterBASIC` starts. It is one program, `bin/ide`, shared by FasterBASIC, Modula-2 and BCPL, and it is started for FasterBASIC with `ide -lang fasterbasic [<file>]`. Its window contains a menu bar, the program text with line numbers and syntax colours, an output pane and a status line. This chapter describes how to edit, run and build programs with it.

## The window

```mermaid
flowchart TD
    bar["Menu bar: File, Edit, Run, Help"] --> text["Program text with line numbers"]
    text --> out["Output pane: eight rows"]
    out --> status["Status line"]
```

| Part | What it shows |
|---|---|
| Menu bar | The menus File, Edit, Run and Help, and the reminder `F5 Run  Esc Stop` at the right. |
| Program text | The program, with a gutter of line numbers. Keywords, strings, numbers and comments have their own colours. |
| Output pane | Eight rows of what the running program prints. It keeps the last 500 lines. |
| Status line | What the IDE is doing: `Running`, `Finished`, an error line, a find string, or the result of a build. |

The IDE uses the font Corpus.Medium at 12 point, or the system font when that font is missing.

### Syntax colours

The IDE colours these words as FasterBASIC keywords, in any mixture of upper and lower case:

`PRINT INPUT IF THEN ELSE ELSEIF END ENDIF FOR TO STEP NEXT WHILE WEND DO LOOP UNTIL REPEAT GOTO GOSUB RETURN DIM SUB FUNCTION CALL LET AND OR NOT MOD SYS SHARED LOCAL SELECT CASE EXIT CONST TYPE AS INTEGER LONG DOUBLE STRING DATA READ RESTORE TRUE FALSE BAND BOR BXOR`

The list is only for colouring. The compiler's own keyword list is longer, and is given in the [keyword table](../appendix/05-keywords.md). Some coloured words, such as `CONST`, `TRUE` and `FALSE`, are not FasterBASIC keywords.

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
| Home | Move to the start of the line. |
| Copy (End) | Move to the end of the line. |
| Shift-Left, Shift-Right | Select, or extend the selection. |
| Ctrl-A | Select all. |
| Ctrl-C, Ctrl-X, Ctrl-V | Copy, cut and paste, through the desktop's clipboard. |
| Ctrl-K | Delete the line that contains the caret. |
| Ctrl-Z, Ctrl-Y | Undo and redo. |
| Ctrl-F | Find. Type the text on the status line and press Return. |
| F3 | Find the next occurrence. |
| Ctrl-N | Start a new program. |
| Ctrl-O | Open a file. |
| Ctrl-S | Save. |

You can also select by dragging with SELECT, and extend a selection with ADJUST. Typing replaces the selection.

A find searches forwards from the caret and wraps round to the top of the program. Escape ends a find without searching.

## Files

- **Open**: Ctrl-O or File, Open opens a box into which you type a file name, or drag a file from a Filer window.
- **Save**: Ctrl-S saves to the program's file. An untitled program is saved through Save as.
- **Save as**: File, Save as opens the desktop's save box. Drag its icon to a Filer window, or type a full name.
- **Loading by dragging**: a FasterBASIC file or a text file (&FFF) dropped on the window is loaded. A file of any other type produces the status `Not a FasterBASIC program`.

If another program changes the file while it is open here, as `!Code` or a script may, the IDE reads it again and reports this on the line at the foot. Undo reverses this. If you have also changed it here, Save, Run and Build ask before anything is written. The choices are Keep mine, Take the file's, or Keep both, which takes the file's version and saves yours in a text file beside it, with `-mine` after its name. If the file has been deleted, Ctrl-S creates it again.

## Running a program

Press F5, or choose Run, Run. The IDE saves the program first. An untitled program is written to a scratch file in a directory of the form `/tmp/ide-XXXXXX`, named `Program`.

The IDE then runs `bin/fasterbasic` with the program's file, on a [pseudo-terminal](../glossary.md#p) of 100 columns by 8 rows. While the program runs:

- what it prints appears in the output pane;
- keys you type in the window are sent to the program, so `INPUT` reads what you type;
- Escape stops the program;
- the status line shows `Running`.

When the program ends, the status line shows `Finished`, or `Finished, exit code N` when its exit status is not 0.

The output pane shows plain text. Carriage returns and other control characters are discarded, Backspace and Delete erase, and tabs become spaces. It does not obey cursor movement or colour codes. Run the program in a task window or in `!GraphTask` when it needs those.

### Errors

When the compiler reports an error, the first error line names a line number, for example `Error at line 4, column 9 (parse): Expected THEN after IF condition`. The IDE moves the caret to that line, marks it and sets the status to `Error at line 4`. [Messages and error numbers](../appendix/01-messages.md) lists the compiler's messages.

## Where F5 runs the program

The Run menu's **Run in** submenu chooses where F5 runs the program. F7 moves to the next choice.

| Choice | What F5 does |
|---|---|
| Output pane | Runs the program in the IDE, as described above. |
| GraphTask | Starts `!GraphTask` with the program's file. The program's text and graphics appear in GraphTask's window. |
| GamePane | Starts `!GamePane` with the program's file. The program's graphics appear on the game pane. |

`!GraphTask` and `!GamePane` must be in the same directory as `!FasterBASIC`. The status line shows `Running in GraphTask` or `Running in GamePane`, or `Cannot start <App>: <error>`. [Running programs](03-running-programs.md#run-targets) describes the targets.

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
| File | New (Ctrl-N), Open... (Ctrl-O), Save (Ctrl-S), Save as..., Quit |
| Edit | Undo (Ctrl-Z), Redo (Ctrl-Y), Delete line (Ctrl-K) |
| Run | Run (F5), Stop (Esc), Run in, Build for |
| Help | About |

Click MENU anywhere in the program text to open the File menu.

## Messages

| Status | Meaning |
|---|---|
| `F5 runs the program; its output appears below` | The IDE has started. |
| `Running`, `Finished`, `Finished, exit code N` | A run's progress. |
| `Error at line N` | The compiler reported an error on line N. |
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

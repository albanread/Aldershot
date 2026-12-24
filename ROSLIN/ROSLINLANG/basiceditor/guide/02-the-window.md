# The window

```
+- BASIC: Shapes * -------------------------------------------------+
| [Save] | [Run] [Stop] | [Go to the error]                         |
+---------------------------------+---------------------------------+
|  1 REM Shapes                   |                                 |
|  2 CLS                          |      (the program's screen)     |
|  3 PROCbox(100, 100)            |                                 |
|  4 END                          |                                 |
|  5 DEF PROCbox(x%, y%)          | >PRINT x%                       |
|  6 RECTANGLE x%, y%, 200, 100   | No such variable                |
|  7 ENDPROC                      | >                               |
+---------------------------------+---------------------------------+
| RECTANGLE x, y, width [, height]                                  |
| Line 6, column 3                                                  |
+-------------------------------------------------------------------+
```

## Its parts

| Part | What it shows |
|---|---|
| The program | At the left: the program's lines, with keywords, strings, numbers, comments and `PROC` and `FN` names each in a different colour. The margin numbers the lines, and shows the breakpoints |
| The screen | At the right: BASIC's screen, with what the program prints and draws, and BASIC's `>` prompt between runs. Click on it to give it the input focus |
| The toolbar | Save, Run, Stop, and Go to the error. Stop is greyed out unless a program is running |
| The line of help | How the keyword at the caret is written and what it does ([Help while you type](05-help-while-typing.md)) |
| The variables | The program's variables and their values, shown only while the debugger has stopped the program ([The debugger](06-the-debugger.md)) |
| The status line | The caret's line and column, and what the editor has just done |

Drag the bar between the program and the screen to give either more room.

## Views

**View** in the menu chooses what the window shows:

| Entry | What it shows |
|---|---|
| **Editor and screen** | Both, side by side |
| **Screen alone** | The screen fills the window, and has the input focus |
| **Editor alone** | The program fills the window |
| **Screen in a window of its own** | The screen and the `>` prompt move to a second window, which can be as big as the desktop. The first window then shows only the program. Choose the entry again, or close the second window, to restore the screen |

While the program at the left has the input focus, F6 cycles through the first three views: from both to the screen alone, to the editor alone, and back to both. When the screen alone is shown it has the input focus and keys are sent to BASIC, so choose a view from the menu to change it.

## Line numbers

BASIC numbers every line, but a program needs to show the numbers only if it refers to lines by them. The editor hides the numbers of a program that does not. A program with a `GOTO`, `GOSUB`, `RESTORE` or `RESUME` and a line number shows its numbers at the start of each line, as you would type them at the prompt.

BASIC still numbers the hidden lines itself. Once the program has been run, the status line shows BASIC's number for the caret's line beside the editor's: `Line 12, column 5 (BASIC's 120)`. BASIC's error messages and its `>` prompt use BASIC's numbers, so this tells you which line is meant.

## The menu

Click MENU over the window.

### File

| Entry | What it does |
|---|---|
| **New program** | Opens a new window, with an empty program |
| **Save** (F3) | Saves the program to the file it was loaded from, as the same kind. For a new program, the editor asks for a name |
| **Save as...** | Saves the program under another name |
| **Save as BASIC text** | A tick. When it is ticked, the program is saved as BASIC text (&FD1), which other editors can read. Otherwise it is saved tokenised (&FFB), as BASIC stores it. See [Files](03-files.md) |
| **Close** (Ctrl-F2) | Closes the window. If there are unsaved changes, it asks first |

### Edit

The entries are Undo (Ctrl-Z), Redo (Ctrl-Y), Cut (Ctrl-X), Copy (Ctrl-C), Paste (Ctrl-V), Select all (Ctrl-A), then **Find...** (Ctrl-F), **Find next** (Ctrl-G) and **Go to line...** (Ctrl-J). Find asks for the text, and the **Find** button in its box searches for it after the caret, and then from the start. Find next searches again. If the text is not found, the status line reports it. Go to line asks for a number, and **Go** moves to that line. In a program that shows its numbers, the number is BASIC's. **Indent the program** indents every line according to the program's structure, with the body of each `DEF` one step in, and Undo reverses it.

A program with no indents is shown indented in that way when it opens. These indents belong to the editor and are not saved in the file. A program that has its own indents keeps them.

### The rest

| Entry | What it does |
|---|---|
| **Run** (F5) | Runs the program as the editor shows it, whether or not it is saved |
| **Debug**, **Debug** (Ctrl-F5) | Runs it in the debugger |
| **Debug**, **Step** (F10) | When the program is stopped, runs one line. When it is not running, starts it and stops at its first line |
| **Debug**, **Breakpoint here** | Sets a breakpoint at the caret's line, or removes it |
| **Debug**, **Condition for the breakpoint here...** | Sets a breakpoint that stops only when a condition is true, such as `i% = 3` |
| **Debug**, **Set a variable...** | When the program is stopped, sets a variable that it has created |
| **Debug**, **Watch the variable here** | Stops after any line that changes the variable at the caret. Choosing it again stops watching the variable |
| **Stop** (Escape) | Stops the program, as Escape in BASIC does |
| **Arguments...** | Sets the words that the program receives when it runs. **Keep** also keeps them for this program's later runs |
| **Go to the error** (F8) | Moves to the line where the program stopped with an error |
| **Procedures** | Lists the program's `PROC`s and `FN`s. Choose one to move to its `DEF` |
| **Renumber** | In a program that shows its numbers, renumbers the lines from 10 in tens |
| **View** | Chooses a view, as described above |
| **Help on word** (F1) | Opens the BBC BASIC manual in `!Books`, at the keyword at the caret |
| **BBC BASIC manual** | Opens the manual at its start |

## Dropping a file on the window

Drop a BASIC program on the window to open it there, in place of the one shown. If the program shown has unsaved changes, the editor keeps it and tells you. Save it first, or open the other program in a new window.

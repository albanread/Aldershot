# The editor

`!BASIC` has its own editor. The editor's window has three parts: the program at the left, BASIC's screen and its `>` prompt at the right, and a line of help at the foot. You write the program, run it with F5, and see it draw on the screen beside it. When it stops with an error, the caret moves to the line. When something is wrong and you cannot see why, you can stop the program at a line and examine its variables.

This chapter describes the editor: how to open it, how it keeps your files, how it runs a program, the help it provides while you type, and its debugger.

## Opening the editor

A double-click on a BASIC program still runs it, as on RISC OS. To edit a program instead, use one of these:

| To | Do this |
|---|---|
| Edit a program in the filer | Hold Shift and double-click it |
| Edit the program that runs in a `!BASIC` window | Choose **Program**, **Edit this program** from the window's menu |
| Start a new program | Choose **Program**, **New program in the editor** from a `!BASIC` window's menu, or **File**, **New program** in the editor |

Each program has its own editor window, with its own BASIC. Two editors never share variables or screens.

## The window

| Part | What it shows |
|---|---|
| The program | The program's lines, with keywords, strings, numbers, comments and `PROC` and `FN` names each in its own colour. The left margin numbers the lines. |
| The screen | BASIC's screen: what the program draws and prints, and BASIC's `>` prompt between runs. Click on it to type into it. |
| The line of help | The syntax of the keyword at the caret, and what it does |
| The calls | While the debugger has stopped the program: the `PROC` or `FN` it is in, the line that called it, and the calls before that |
| The variables | While the debugger has stopped the program: its variables and their current values |
| The status line | The caret's line and column, and what the editor has just done |

The title is the program's name, with a `*` while it has unsaved changes.

**View** in the menu chooses what the window shows. F6 cycles through the three choices: the screen alone, the editor alone, and both. **Screen in a window of its own** moves the screen to a second window, which can be as big as the desktop, and leaves the first window for the program.

### Indents

A program with no indents of its own is shown indented according to its structure. The body of each `DEF` is indented one step, with its last `ENDPROC` or `=` level with the `DEF`. The lines between `FOR` and `NEXT`, `REPEAT` and `UNTIL`, `WHILE` and `ENDWHILE`, `CASE` and `ENDCASE`, and an `IF ... THEN` over several lines and its `ENDIF`, are indented a further step, as `LISTO 2` shows them. These indents belong to the editor and are not saved in the file. A program that has its own indents keeps them unchanged.

**Edit**, **Indent the program** indents what you have typed in the same way. Undo reverses it.

### Line numbers

BASIC numbers every line, but the numbers do not need to be shown unless the program jumps to lines by number. The editor hides the numbers of a program that does not use them. A program that has a `GOTO`, `GOSUB`, `RESTORE` or `RESUME` with a line number shows its numbers, at the start of each line, as you would type them at the prompt.

Once the program has been run, the status line shows both numbers. For example, `Line 12, column 5 (BASIC's 120)` means that the caret is on the editor's twelfth line, which BASIC numbers 120. An error message gives BASIC's number, so this tells you which line it means.

## Files

The editor opens the two kinds of BASIC file and saves each in its original form:

| Type | Name | How the editor saves it |
|---|---|---|
| &FFB | BASIC | Tokenised, as `SAVE` writes it |
| &FD1 | BASICTxt | As text, as `TEXTSAVE` writes it, with its line numbers |

A program you open and save without a change is written back exactly as it was, byte for byte. A line you have not changed keeps its tokens and its number, so a program saved by another tool stays as that tool wrote it. **File**, **Save as BASIC text** changes a program's kind from then on.

F3 saves the program. A new program has no name yet, so F3 opens the save box. Type a name, or drag the icon to a filer window.

The editor asks before it closes a program that has unsaved changes. While you work, it also keeps a copy of a program that is not saved, and writes it again about once a minute. If the editor is stopped by a fault or a power cut, it offers you that copy when you next start it. Your own file is not changed until you save.

## Running a program

F5, or the run button, passes the program to BASIC as the editor shows it, saved or not, and runs it. The screen receives the keys, so a program that reads the keyboard reads what you type. Escape, or the stop button, stops it, as Escape does in BASIC.

When the program ends or is stopped, BASIC's `>` prompt appears on the screen and the program's variables are kept, so you can examine them:

```basic
>PRINT score%, name$
        88Cara
```

The prompt works on the program in the editor. `LIST` lists it and `RUN` runs it. A numbered line typed at the prompt changes the program, and the editor shows the change. Undo in the editor reverses it.

**Arguments...** gives the program words to read after its name, as `!BASIC FILE ARGS` does from a command line. The program reads them with `SYS "OS_GetEnv"`. The editor keeps them for the next run, and for the next time you open the program.

### When the program stops with an error

When a program stops with an error, the editor:

1. moves the caret to the line where it stopped,
2. shows BASIC's message under that line, in red,
3. shows the message in the status line, with both line numbers when they differ.

F8, or **Go to the error**, returns to that line. At the `>` prompt, the program's variables are still as they were when it stopped.

## Help while you type

### The line of help

The line at the foot of the window shows the syntax of the keyword at the caret and what it does, taken from this book. The part you are typing is in bold. For example, with the caret after `DRAW 100,` the line reads `DRAW x, y` with `y` in bold. Inside a function's brackets the line describes that function. On a `PROC` or `FN` of your program it shows the parameters of its `DEF`.

F1, or **Help on word**, opens the keyword's page of this book in `!Books`. **BBC BASIC manual** opens the book at its start.

### Completion

After two letters of a word the editor offers possible completions in a list under the caret:

- BBC BASIC's keywords, in capitals, whatever case you type, so `rep` offers `REPEAT`,
- your program's `PROC`s and `FN`s, with their parameters,
- the variables your program uses,
- after `SYS "`, the names of SWIs.

Return inserts the chosen item, and the up and down keys choose another. When a `PROC` is inserted from the list, the caret is placed between its brackets. Continue typing, or press Escape, to ignore the list.

### Keywords in full

BASIC lets you shorten a keyword with a dot, for example `P.` for `PRINT` and `REP.` for `REPEAT`. When the caret leaves a line, the editor writes its shortened keywords in full, as `LIST` would show them. Undo reverses that. Strings, comments and `DATA` are left alone.

### Notes

Half a second after you stop typing, the editor reads the program as BASIC will, and shows notes under lines that look wrong:

| Note | What it means |
|---|---|
| A `FOR` with no `NEXT` | Also `REPEAT` without `UNTIL`, `WHILE` without `ENDWHILE`, `CASE` without `ENDCASE`, and an `IF ... THEN` over several lines without `ENDIF`. A closer with no opener is noted too. |
| A string not closed | The line has an odd number of `"` |
| `PROCname is not defined in this program` | The program has no `DEF PROCname`. The note is not shown when the program loads a library, which may define it. |
| The wrong number of arguments | A `PROC` or `FN` is given more or fewer arguments than its `DEF` has |
| A keyword in small letters | `print` at the start of a statement is a variable to BASIC, not `PRINT` |
| A variable used only once | Often a mistyped name, such as `totl%` for `total%` |
| A keyword at the start of a name | `PRINTER = 1` is `PRINT ER = 1` to BASIC, which reads keywords inside names |

Notes are advisory. BASIC may know better when it runs, and a program with notes still runs unchanged.

### Finding your way

- **Procedures** in the menu lists the program's `PROC`s and `FN`s. Choose one to go to its `DEF`.
- Ctrl and a click on a `PROC` or `FN` name goes to its `DEF`.
- Ctrl-F finds text, Ctrl-G finds it again, and Ctrl-J goes to a line. In a program that shows its numbers, Ctrl-J accepts BASIC's number.
- **Renumber**, in a program that shows its numbers, renumbers the lines from 10 in tens. Every `GOTO`, `GOSUB`, `RESTORE` and `RESUME` is changed to match. If a line refers to a line that does not exist, the editor leaves it unchanged and reports which. Undo reverses the renumbering.

## The debugger

The debugger stops the program at a line, before BASIC runs it, so that you can see what the program has done so far.

1. Click in the margin at the left of a line. The red mark that appears is a breakpoint, and the program will stop when it reaches that line. Click again to remove it. **Debug**, **Breakpoint here** does the same for the caret's line.
2. Press Ctrl-F5, or choose **Debug**, **Debug**. The program runs, and stops at the first line with a breakpoint. An arrow marks the line and the caret moves to it.
3. The line of variables under the help shows the variables of the `PROC` or `FN` the program stopped in, or of the program's main part, with their values. A variable the program has not set yet shows `(not yet)`. In a `PROC`, a `LOCAL` variable or a parameter shows the `PROC`'s own value.
4. The line of calls above it shows where the program is. For example, `In FNtwice, called at line 6; from PROCshow, called at line 2` is a stop in `FNtwice`, which `PROCshow` called at line 6, which the program called at line 2. In the program's main part it shows `In the program, not in a PROC or FN`. The innermost call comes first.
5. Continue with one of these keys:

| Key | What it does |
|---|---|
| F10 | Runs one line, and stops at the next line BASIC reaches, inside a `PROC` or outside it |
| F5 | Continues to the next breakpoint |
| Escape | Stops the program, as Escape does. Its variables remain at the `>` prompt. |

When nothing is running, F10 starts the program and stops it at its first line. Ctrl-F5 with no breakpoints does the same. You can add and remove breakpoints while the program runs, and they move with their lines as you edit.

A program's own `TRACE` still works while you debug.

### Setting a variable

While the debugger has stopped the program, **Debug**, **Set a variable...** changes a variable the program has created. Type the variable, `=` and its new value, and click **Set**:

```basic
total% = 100
x = 2.25
name$ = "Al"
```

The line of variables shows the new value, and the program continues with it. An integer variable takes a whole number. A string can be made shorter, or kept the same length, but not longer. For a longer one, press Escape and set it at the `>` prompt. A variable the program has not created yet, or an array, cannot be set here.

### A breakpoint with a condition

Put the caret on a line and choose **Debug**, **Condition for the breakpoint here...**. Type the condition and click **Set**. The line is given a breakpoint, and the debugger stops there only when the condition is true. A condition is a variable, one of `=` `<>` `<` `>` `<=` `>=`, and a number, or a string in double quotes for a `$` variable:

```basic
i% = 3
x > 1.5
name$ = "Ada"
```

The debugger cannot evaluate a whole expression such as `i% MOD 2 = 0`, so give it one variable and one value. A variable the program has not made yet holds no condition. Set an empty condition to make the breakpoint stop every time again. Clicking the mark in the margin removes the breakpoint and its condition. The condition moves with its line as you edit.

### Watching a variable

Put the caret in a variable and choose **Debug**, **Watch the variable here**. While the debugger runs the program, it stops at the line after any line that changes the variable, and the status line reports what changed, for example `total% changed from 0 to 1 at line 3`. Creating the variable counts as a change, from `(not yet)`. A watched variable is always shown first on the line of variables, wherever the program stops. Choose the item again with the caret in the variable to stop watching it. Up to 16 variables can be watched.

### An example

Type this program into a new editor:

```basic
total% = 0
FOR i% = 1 TO 3
  total% = total% + i%
NEXT
PRINT total%
```

Click in the margin beside line 3 and press Ctrl-F5. The program stops at line 3, and the line of variables reads `total% = 0  i% = 1`. Press F5, and it stops there again, with `total% = 1  i% = 2`. Click the mark to remove it and press F5, and the program prints `6`.

## Keys

| Key | What it does |
|---|---|
| F1 | Open the keyword at the caret in this book |
| F3 | Save |
| F5 | Run, or continue when stopped by the debugger |
| Ctrl-F5 | Run in the debugger |
| F6 | The screen alone, the editor alone, or both |
| F8 | Go to the line of the error |
| F10, F11 | Run one line in the debugger |
| Escape | Stop the program |
| Ctrl-F, Ctrl-G | Find, find again |
| Ctrl-J | Go to a line |
| Ctrl-Z, Ctrl-Y | Undo, redo |
| Ctrl and a click | Go to the `DEF` of a `PROC` or `FN` |
| Ctrl-F2 | Close the window |

## See also

- [The BASIC editor](../../basiceditor/README.md), a separate book about the editor, with worked examples.
- [The !BASIC application](01-the-basic-application.md), for the window that runs programs from the filer.
- [The prompt](02-the-prompt.md), for what you can type at the `>` prompt beside the program.
- [Errors](../language/09-errors.md), for what BASIC's error messages mean.

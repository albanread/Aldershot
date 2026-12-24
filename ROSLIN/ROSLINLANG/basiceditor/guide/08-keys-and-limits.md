# Keys and limits

## Every key

| Key | What it does |
|---|---|
| F1 | Open the BBC BASIC manual at the keyword at the caret |
| F3 | Save |
| F5 | Run, or continue when the debugger has stopped the program |
| Ctrl-F5 | Run in the debugger |
| F6 | Show the screen alone, the editor alone, or both (while the program has the input focus) |
| F8 | Go to the line of the error |
| F10, F11 | Run one line in the debugger, or start the program and stop at its first line when it is not running |
| Escape | Stop the program |
| Ctrl-F, Ctrl-G | Find, find again |
| Ctrl-J | Go to a line |
| Ctrl-Z, Ctrl-Y | Undo, redo |
| Ctrl-X, Ctrl-C, Ctrl-V, Ctrl-A | Cut, copy, paste, select all |
| Ctrl and a click | Go to the `DEF` of a `PROC` or `FN` |
| Ctrl-F2 | Close the window |

While the screen has the input focus, keys are sent to the program, or to BASIC at the `>` prompt. Click in the program to return the input focus to the editor.

## What the editor does not do yet

- Evaluate a whole expression as a breakpoint's condition. A condition is one variable and one value.
- Make a string longer while the program is stopped. Press Escape and set it at the `>` prompt instead.
- Indent each line as you type it. **Edit**, **Indent the program** indents the whole program when you choose it. A program's own indents are kept unchanged when it is opened.
- Step over a `PROC` call without stopping in it, so F11 is the same as F10.

## Where to go next

- [The BBC BASIC manual](../../bbcbasic/README.md), which describes every keyword, with examples to try in the editor.
- [Running programs](../../bbcbasic/guide/03-running-programs.md), for `*BASIC` and running a program with no window.
- [The Task window](../../taskwindow/README.md), for running commands.

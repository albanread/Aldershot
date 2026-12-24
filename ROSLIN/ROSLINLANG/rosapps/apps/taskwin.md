# !TaskWin

!TaskWin is the Task window, in which you enter `*` commands, run programs and see the output of each. Each command is a block, which shows its line, its output, how long it took and whether it failed. Ctrl-F12 opens one, as does New task window on the Task Manager's menu.

## The first five minutes

1. Press Ctrl-F12. A Task window opens with a `*` prompt at the top, and the current directory on the line at its foot.
2. Type `Cat` and press Return. The line `*Cat` remains, in bold, and the catalogue follows it. `ok` at the right of the line shows that it succeeded.
3. Type `Help Copy` and press Return. The command's help appears as a separate block. Type a command that does not exist. Its block is marked `failed`, and contains the error.
4. Press Up to recall the last line, so that you can edit it and enter it again. Ctrl-R searches the earlier lines, starting from the newest.
5. Run a program that takes a while, such as a BASIC program. The line at the foot shows what is running, and Escape stops it.

## The window

- **The blocks**: each command's line, in bold, with its output under it. The right of the line shows the time taken if it was a second or more, then `ok`, `failed`, or `failed` and the program's return code. While the command runs, it shows `running` and the seconds.
- **The prompt**: under the last block. A long line wraps. Text pasted with several lines is shown with a `*` before each, and Return enters each in turn.
- **A screen**: a program that draws (MODE, PLOT, GCOL; a C program with RISC OS's library, a language's graphics) has its screen in its block, in its own shape. Anything it only prints is text, as in any other block. When it ends, its last picture remains.
- **BBC BASIC**: `*BASIC` shows BASIC's `>` prompt in its block, and `QUIT` ends it. `*BASIC -quit Prog`, or a BASIC program's name, runs the program there, and the block finishes when the program ends. Session > Stop ends BASIC at any time.
- **The list**: as you type a command's name, a file's or, after `<`, a variable's, the matching names are listed above the prompt. Up and Down choose a name, Tab inserts it, and Escape closes the list. While you type a line, the line at the foot shows its command's syntax.
- **The line at the foot**: the current directory, or what is running, or what Ctrl-R is looking for.

## The keys

| Key | At the prompt | While a command runs |
|---|---|---|
| Return | Enters the line | Sent to the program |
| Escape | Clears the line | Stops the program |
| Up, Down | Recall earlier lines; with the list open, choose its names | Sent to the program |
| Ctrl-R | Searches the earlier lines; Ctrl-R again searches further back | Sent to the program |
| Left, Right, Home, Copy | Move in the line; Ctrl with Left and Right moves by a word | Sent to the program |
| Backspace, Delete, Ctrl-K, Ctrl-U | Delete characters, or a word with Ctrl; Ctrl-K deletes what is after the caret, Ctrl-U the whole line | Sent to the program |
| Page Up, Page Down | Scroll through the earlier text | Sent to the program (Shift with them scrolls the text) |
| Ctrl-Shift-C, V, A, F | Copy, Paste, Select all, Find | The same |
| Tab | Inserts the name chosen in the list, or opens the list | Sent to the program |
| Shift-F11 | Makes the last screen fill the window, and restores it | The same |

A program that draws receives RISC OS's keys. The function and cursor keys return &81 to &8F, as after `*FX 4,2`.

## The menus

- **Session > Copy output**: copies to the clipboard the output of the block last clicked in, or otherwise of the last block.
- **Session > Run again**: enters that block's line again.
- **Session > Stop**: the same as Escape.
- **Session > Find... and Find again**: search for text in the whole session.
- **Session > Clear**: removes the text, but keeps the history.
- **Session > VDU output**: the output of what you run is treated as VDU codes, for a program that writes them and does not say so. `*VDUOutput On` and `Off` set the same tick.
- **Session > Fill the window**: the same as Shift-F11.
- **File > Save**: saves the whole session as text.

## Files

- `Choices.TaskWindow.History`: the last thousand lines entered, readable by you alone. A line that starts with a space is not kept, so start a line that contains a password with a space.

## Obey files

Shift and a double-click on an Obey file (or a TaskObey file) opens it in the Task window's Obey editor. A plain double-click still obeys it.

- Its commands are coloured. A first word that is not a command here (nor an alias, nor a file) is marked, with the reason under its line: it would be run as a program if one of that name were found.
- The line under the text describes the command containing the caret, with its syntax and what it does (F1). Typing a command's first letters offers the matching commands.
- **F5**, Run: the file is saved and obeyed in a Task window beside the editor. If a line fails, the editor marks it and moves the caret there, and the Task window shows why.
- **Shift-F5**, Run line: the line at the caret, or the selected lines, run in a Task window. `<Obey$Dir>` in them is the file's directory.
- **F6**, Step: the next line is obeyed in the editor itself, one at a time. Its output and the variables it set are shown under it, and the caret moves on. **Run > Step from the top** starts again. A line that runs a program waits for it, as Obey does.
- **Session > Make an Obey file**, in a Task window: the commands of the blocks you have chosen (select across them), or of all of them, open in the Obey editor as a new file.
- **File > New** starts a plain Obey file, an application's `!Run` or its `!Boot`. **Save as TaskObey** saves it as &FD7, which runs in a task window.

## Tips

- If you close a Task window while a command is running, it asks first. An application started from a Task window is a separate task, and remains when the window closes.
- `*TaskWindow "Cat"` (or any command), when no editor claims it, opens its own Task window with that command as its first block, and `-quit` closes it when the command ends. An editor's task window (Edit's, StrongED's) still belongs to the editor.

## More

The Task window has its own book in !Books, *The Task window*, with worked examples, every key and menu entry, and what it does not do yet.

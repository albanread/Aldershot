# The prompt and its history

## Changing the line

You can edit the line at the prompt until you press Return. These keys are available:

| Key | What it does |
|---|---|
| Left, Right | Move the caret by one character |
| Ctrl-Left, Ctrl-Right | Move the caret by one word |
| Home, or Ctrl-A | Moves to the start of the line |
| Copy (End), or Ctrl-E | Moves to the end of the line |
| Backspace | Deletes the character before the caret |
| Ctrl-Backspace | Deletes the word before the caret |
| Delete | Deletes the character at the caret |
| Ctrl-K | Deletes everything after the caret |
| Ctrl-U | Deletes the whole line |
| Escape | Deletes the whole line. If the line is empty, it does nothing |
| Return | Enters the line, wherever the caret is |

## The list of names

As you type the first word, the commands whose names match are listed above the prompt, starting with those that begin with what you typed. When you type a second word, the matching files and folders are listed instead, and after a `<` the system variables are listed. Up and Down choose a name, and the line at the foot shows the chosen command's syntax and a description, which you can read before you insert the name. Tab inserts the chosen name, and Escape closes the list.

When the list is closed, Tab opens it. After a folder's name and its `.`, the list shows the contents of the folder, so you can find a file without knowing how its name starts. A folder is inserted with its `.`, ready for the next name.

If no command starts with the word you typed, the line at the foot tells you. `*Help` lists the groups of commands, and `*Help Filing` (or another group's name) lists the commands in that group.

## The lines given before

The window remembers the lines you enter, and every Task window opened later remembers them too.

- **Up** recalls the previous line, and Up again recalls the one before that. **Down** moves in the other direction. After the newest line, Down restores what you had typed before you pressed Up.
- **Ctrl-R** searches the history. The line at the foot shows `Find in history:`. Type part of the line you want, and the newest line that contains it appears at the prompt. Ctrl-R again finds an older line with the same text. Backspace deletes a character from the search text. Return enters the line that was found. Escape leaves the search and restores what you had typed. Any other key, such as Left, leaves the search and keeps the line that was found, so that you can edit it.

The last 1,000 lines are kept in `Choices.TaskWindow.History` in your Home. The file is created so that only you can read it, and no other user of the computer can.

Two lines are not kept:

- **A line that starts with a space.** It is run, but not remembered. Start a line with a space when it contains something you do not want to be kept, such as a password.
- **The same line twice in a row.** It is kept once.

## Pasting

Paste with Ctrl-Shift-V, or **Edit**, **Paste**. Text pasted at the prompt is inserted into the line at the caret. Tabs become spaces.

Text with several lines is shown unchanged, with a `*` before each line, so that you can read it before anything is run. Return enters the first line, and each of the others follows in turn as the previous one finishes. Each line has its own block. Empty lines are omitted.

While a program is running, pasted text is sent to the program, as typed text is.

# Menus and keys

## The window's menu

Click MENU over the window.

### File

| Entry | What it does |
|---|---|
| **Save** | Saves all the text in the window, including every block, as a text file. If the window has not been saved before, the save box opens with the name `Session` |
| **Save as...** | Saves in the same way under a name you choose. Type the name, or drag the icon to a filer window |

### Edit

| Entry | What it does |
|---|---|
| **Copy** | Copies the selected text (also Ctrl-Shift-C) |
| **Paste** | Pastes at the prompt, or to the running program (also Ctrl-Shift-V) |
| **Select all** | Selects all the text (also Ctrl-Shift-A) |

Undo, Redo and Cut are greyed out, because the text of a Task window is a record and cannot be changed.

### View

| Entry | What it does |
|---|---|
| **Zoom in**, **Zoom out** | Make the text larger or smaller |
| **Actual size** | Restores the text to its normal size |

### Session

| Entry | What it does |
|---|---|
| **Copy output** | Copies a block's output, without its command line, to the clipboard. It uses the block you last clicked in, or the last block if you have not clicked in one |
| **Run again** | Enters that block's line again, as a new block. Available only at the prompt |
| **Stop** | Stops the running command, as Escape does |
| **Find...** | Asks for some text, and finds it in the window (also Ctrl-Shift-F) |
| **Find again** | Finds the next occurrence of the same text. If you have not used Find yet, it asks for the text |
| **Clear** | Clears the window. The text of the blocks is removed, but the history of lines is kept for Up and Ctrl-R |
| **VDU output** | While this is ticked, the output of what you run is treated as VDU codes. It is for a program that writes them and does not say so. `*VDUOutput On` and `*VDUOutput Off` set the same tick |
| **Fill the window** | Makes the last screen that a program drew fill the window, and restores it (also Shift-F11) |
| **Make an Obey file** | Opens the commands of the blocks you have selected, or of all the blocks, as a new file in the [Obey editor](07-limits.md#the-obey-editor) |

If the text is not found, a box reports it: `"text" is not in the text.`

## The icon's menu

Click MENU on `!TaskWin`'s icon on the icon bar. **New** opens another Task window. **Info**, **Help...** and **Quit** work as they do in other applications, and **Help...** shows the application's own help.

## Every key

### At the prompt

| Key | What it does |
|---|---|
| Return | Enters the line |
| Escape | Closes the list if it is open. Otherwise clears the line |
| Left, Right; with Ctrl | Move by a character; by a word |
| Home or Ctrl-A; Copy (End) or Ctrl-E | Move to the start; to the end |
| Backspace; with Ctrl | Deletes a character; a word |
| Delete | Deletes the character at the caret |
| Ctrl-K, Ctrl-U | Delete the text after the caret; the whole line |
| Up, Down | Recall earlier lines. With the list open, they choose a name in it |
| Tab | Inserts the name chosen in the list, or opens the list |
| Ctrl-R | Searches the earlier lines |
| Page Up, Page Down | Scroll through the earlier output |

### While a command runs

| Key | What it does |
|---|---|
| Escape | Stops it |
| Shift-Page Up, Shift-Page Down | Scroll through the earlier output |
| Any other key | Is sent to the program |

### At any time

| Key | What it does |
|---|---|
| Ctrl-Shift-C | Copy |
| Ctrl-Shift-V | Paste |
| Ctrl-Shift-A | Select all |
| Ctrl-Shift-F | Find... |
| Shift-F11 | Makes the last screen fill the window, and restores it |
| Shift-Page Up, Shift-Page Down | Scroll |

Without Shift, Ctrl-C, Ctrl-V and Ctrl-A do not belong to the window. At the prompt Ctrl-A moves to the start of the line, and while a program is running all three are sent to the program, as in a terminal, where Ctrl-C is the interrupt. This is why the window's own copy and paste keys need Shift as well.

### After the session has ended

| Key | What it does |
|---|---|
| Return | Starts a new command line in the window |

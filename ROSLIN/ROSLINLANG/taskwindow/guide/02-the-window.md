# The window

A Task window has three parts: the blocks, the prompt below them, and a line at the foot. Its title is `Task window:` followed by the full name of the current directory. For example, `HostFS::Home.$.Documents` is the folder `Documents` on your Home disc.

```
+- Task window: HostFS::Home.$.Documents ----------------------+
| *Cat                                                     ok   |
| Dir. Documents   ...                                          |
|   Letters   Notes                                             |
| *Copi                                                failed   |
| File 'Copi' not found                                         |
| *Help Copy                                               ok   |
| *Copy <source> <destination> [<options>]                      |
| ...                                                           |
| *_                                                            |
+---------------------------------------------------------------+
|  HostFS::Home.$.Documents    Ctrl-R: history                  |
+---------------------------------------------------------------+
```

## The blocks

Each line you enter becomes a block. Its first line is the line you entered, in bold, with a `*` before it. The command's output follows exactly as it was printed. It is in colour if the command used colours, and it is wrapped again to fit when you change the window's width.

The right-hand end of a block's first line shows its result:

| You see | It means |
|---|---|
| `ok`, in green | The command succeeded |
| `failed`, in red | The command reported an error. The error message is the last item in the block |
| `failed (3)`, in red | A program ended with the return code 3. Any return code other than 0 is a failure, even if the program printed no message |
| `running`, faint, and the seconds | The command has not finished yet |
| `12 s ok`, or `3:05 failed` | It took 12 seconds, or three minutes and five seconds. A block that took less than a second shows no time |

The result is shown only where the line leaves room for it, so a block whose first line reaches the right edge does not show one.

Clicking in a block selects it for **Copy output** and **Run again** in the Session menu.

## The prompt

The prompt is a `*` below the last block, followed by the caret. Whatever you type appears there. A long line wraps on to the next row, and the window keeps the prompt in view as blocks are added above it.

While a command is running there is no prompt, and whatever you type is sent to the program. When it has finished, the prompt returns below its block.

[The prompt and its history](04-the-prompt-and-history.md) explains how to edit a line, recall an earlier one, and paste several lines.

## The line at the foot

The line at the foot shows what the window is doing:

| It shows | When |
|---|---|
| `Starting the command line...` | The window has just opened |
| The current directory, then `Ctrl-R: history` | The prompt is waiting for you |
| `Find in history:` and what you have typed | You have pressed Ctrl-R |
| `Running *Cat    Escape stops it` | A command is running. Escape stops it |
| `The session has ended. Press Return to start another.` | The command line has ended, after `Quit` or `Exit` |

## What has gone by

The window keeps the last 20,000 rows of text. Older rows are discarded, so a program that prints endlessly cannot fill the memory. Scroll back with the scroll bar or the mouse wheel, or with Page Up and Page Down at the prompt. Shift with Page Up or Page Down scrolls at any time, even while a program is running and receiving the other keys.

## Letters larger or smaller

**View**, **Zoom in** and **Zoom out** make the text larger and smaller, and **Actual size** restores the normal size. The text and the prompt are laid out again for the new size.

## Selecting text

Drag across text to select it. A double-click selects a word, and a triple-click selects a line. Ctrl-Shift-C, or **Edit**, **Copy**, copies the selection to the clipboard.

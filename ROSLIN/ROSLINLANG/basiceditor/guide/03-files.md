# Files

## The two kinds of BASIC file

The editor opens both kinds of BASIC file and saves each as the same kind:

| Type | Name | How the editor saves it |
|---|---|---|
| &FFB | BASIC | Tokenised, as BASIC's `SAVE` writes it |
| &FD1 | BASICTxt | As text, as `TEXTSAVE` writes it, with its line numbers |

A tokenised program is the usual kind, in which BASIC stores keywords as single bytes and each line has a number. BASIC text is the program as you read it, and other editors and tools can read it too.

## Your program, kept as it was

- A program that you open and save without changing it is written back identically, byte for byte.
- A line that you have not changed keeps its tokens and its number. A program saved by another tool stays as that tool wrote it, except for the lines you changed.
- A line that you change or add is tokenised by RISC OS 5's own tokeniser, as BASIC would tokenise it if you typed it at the prompt. It is given a number between those of its neighbours. If there is no room between them, the lines from that line onwards are renumbered, using the program's existing step.

A program with a character in it that the editor cannot show (code 0, or a line break inside a line) is not opened, because a save would damage it. The status line gives the reason.

When the editor does not show a program's line numbers, do not type them. If you paste a line that begins with its own number, the editor marks the line and asks you to take the number off before it runs or saves the program.

## Saving

| To | Do this |
|---|---|
| Save to the file it was loaded from | F3, **File**, **Save**, or the toolbar's Save button |
| Save a new program | Press F3, and the save box opens. Type a name and press Return, or drag the icon to a filer window |
| Save under another name | **File**, **Save as...** |
| Change the kind | Tick or untick **File**, **Save as BASIC text**, then save. The program keeps that kind from then on |

When you close a window that has unsaved changes, the editor asks first, and can save them for you.

If the editor or the machine stops before you have saved, the editor offers the unsaved program back when you next start it. F3 then saves it. The last minute's changes can be missing.

## Opening another program

**File**, **New program** opens a new window. To edit an existing program, hold Shift and double-click it in the filer, and it opens in its own window. A program dropped on an editor window opens there, provided that the program shown has no unsaved changes.

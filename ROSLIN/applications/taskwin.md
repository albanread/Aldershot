# !TaskWin

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!TaskWin**

!TaskWin is the Task window, where you type commands and see what each printed. ROSLIN's commands are the star commands, named after RISC OS's, and Linux programs run here too. Each command has a block of its own, which says whether it worked, and how long it took if that was a second or more.

![!TaskWin: four commands, each with its answer and an ok](pictures/taskwin.jpg)

## How to start

1. Press Ctrl-F12. A Task window opens with a `*` prompt. (If !StrongED is running, it answers Ctrl-F12 itself. Then use Tools in !Launch.)
2. Type `Cat` and press Return. You see the files in the current directory, and `ok` at the right.
3. Type `Help Copy`. You see how to use `*Copy`.
4. Type `Copi`. It is marked `failed`, with the reason. Nothing is harmed.
5. Press Up to have an earlier line back, change it, and press Return.

## Common tasks

| To do this | Do this |
| --- | --- |
| Find a command | `Help` lists the groups, and `Help Filing` the commands for files |
| Finish a long name | type its beginning, choose with Up and Down, and press Tab |
| Find a line from last week | Ctrl-R, and some letters of it |
| Stop a program | Escape |
| Copy what a command printed | click in its block, then MENU > `Session > Copy output` |
| Keep everything in the window | `File > Save` |
| See a program's picture large | Shift-F11 |
| Turn what you did into a script | `Session > Make an Obey file` |

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-Shift-C, Ctrl-Shift-V | copy, paste |
| Ctrl-Shift-F | find in the window |
| Ctrl-U, Ctrl-K | delete the line, delete to its end |
| Page Up, Page Down | see what scrolled away |

## Obey files

An Obey file is a list of commands. Hold Shift and double-click one to edit it here. Its commands are coloured, and an unknown one is marked. F5 runs it, F6 does one line at a time, and Shift-F5 runs the line at the caret.

## Advice

- **Start a line with a space to keep it out of the history.** Do so when it holds a password. The last thousand others are kept.
- **Paste several lines at once.** You see them all first, and Return runs them in turn.
- **Watch the foot of the window.** While you type, it shows what the command expects next.
- **Hold Shift too for copy and paste.** Plain Ctrl-C belongs to the program that is running.
- **Use sh for Linux.** `sh -c "ls -l"` runs one line in the Linux shell. For a long session take [!Terminal](terminal.md).

## More

- [The Task window](../ROSLINLANG/taskwindow/README.md) is a book on it, with [worked examples](../ROSLINLANG/taskwindow/guide/06-worked-examples.md).
- [The short guide](../ROSLINLANG/rosapps/apps/taskwin.md) has every key and menu on one page.

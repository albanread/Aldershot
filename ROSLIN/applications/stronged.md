# !StrongED

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!StrongED**

!StrongED is a famous programmer's editor of RISC OS. It is the work of the StrongED developers, and ROSLIN has it written again in C. It colours programs in dozens of languages, keeps lists of what you search for, and has a key for nearly everything.

![!StrongED: the Game of Life in BBC BASIC, in colour](pictures/stronged.jpg)

## How to start

1. Open !StrongED from the Editors tab of !Launch. A fist appears on the icon bar.
2. In the Filer, open Home, then Documents, Samples and Examples. Drag the file Life onto the fist. It opens in colour, because StrongED knows BASIC.
3. Press F10. The program runs in a window of [!BASIC](basic.md).
4. Put the caret in a word such as `INKEY` and press F1. The manual opens at its page.
5. For a new text, click the fist with SELECT. Press F3 to save it.

## Common tasks

| To do this | Do this |
| --- | --- |
| Mark some text | drag over it, or press F6 at its start and again at its end |
| Copy or move it | F7 copies the block to the caret, and Shift-F7 moves it |
| Find as you type | F4 |
| Replace | Shift-F4 |
| See every line with a word in it | put the caret in the word and press Ctrl-F, then click a line in the list |
| See two parts of a file | Ctrl-W, then Ctrl-C |
| Change how it is coloured | MENU > `Mode > Change mode` |
| Check the spelling | MENU > `Misc > Spelling` |

## Keys

| Key | What it does |
| --- | --- |
| F3 | save |
| F5 | go to a line |
| F8, Ctrl-F8 | undo, do again |
| Ctrl-A | mark the word; press it twice for the line, three times for all |
| Ctrl-C, Ctrl-X, Ctrl-V | copy, cut, paste |
| Ctrl-N, Ctrl-P | the next one found, the one before |
| Ctrl-B | go to the bracket that matches |
| Shift-F9, F9 | learn some keys, play them back |
| Ctrl-L | list the windows |

## Advice

- **Press F3 often.** Work that you have not saved is lost if the program stops.
- **Ctrl-S does not save.** It swaps a letter between capital and small. Ctrl-Q closes the window.
- **Use Ctrl-F before you change a name.** The list shows every place, and stays open while you click through them.
- **Leave a mark before you wander off.** Ctrl-Shift-F1 marks the place and Ctrl-F1 returns to it. F2, F3 and F4 do the same for three more places.
- **Teach it a dull job once.** Press Shift-F9, do the job on one line, and press Shift-F9 again. Then F9 does it on the next.
- **Press F1 on anything you do not know.** It works on BASIC keywords, star commands and the names of system calls.

## More

- [!StrongHlp](stronghlp.md) shows the pages that F1 finds, and [!Manuals](manuals.md) holds them. For StrongED's own manual, hold Ctrl and Shift and click the **i** on its toolbar.
- [!NZap](nzap.md) is made after Zap, the other great editor of RISC OS, and [!Edit](edit.md) is the plain one.
- [!Code](code.md) suits a project of many files.

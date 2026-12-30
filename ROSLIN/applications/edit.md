# !Edit

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Edit**

RISC OS's own text editor, small and quick. Use it for notes, lists, settings files and short programs. It opens any text file when you double-click it, and it never adds fonts or layout to the file.

![!Edit: a list for the allotment](pictures/edit.jpg)

## How to start

1. Open !Edit from the Editors tab of !Launch. Its icon appears on the icon bar.
2. Click the icon with SELECT. An empty window opens.
3. Type a few lines.
4. Press F3. Type a name in place of the one shown, and drag the icon to a Filer window.
5. Double-click the file to open it again. From now on, F3 and Return saves it in its place.

## Common tasks

| To do this | Do this |
| --- | --- |
| Find and replace | F4, type both, and click **Go**. At each one found, click **Replace** or **Continue** |
| Count how often a word comes | put the caret at the top, press F4, type it, and click **Count** |
| Make a program or an Obey file | MENU on the icon bar icon, then `Create` |
| Change what kind of file it is | `Misc > Set type` |
| Put another file in here | drop it on the text |
| Put only its name in | hold down Shift as you drop it |
| See two parts of one file | `Misc > New view` |
| Change the letters or colours | `Display` |

`Create` has Text, BASIC, Obey and Command. In its last entry you can type another type, such as `Python` or `Lua`, and press Return.

## Keys

| Key | What it does |
| --- | --- |
| F3 | save |
| F4, F5 | find, go to a line |
| F8, F9 | undo, redo |
| Ctrl-A | select all |
| Ctrl-C, Ctrl-X, Ctrl-V | copy, cut, paste |
| Ctrl-Z | clear the selection |
| Ctrl-F5 | wrap lines as you type, or not |
| Ctrl-F6 | set the paragraph out again |
| Ctrl-F2 | close the window |

## Files

Text files, and any other file that is really text. It also opens BBC BASIC programs as text, and saves them as programs again.

## Advice

- **Go to the top before you search.** Find and Count both work from the caret to the end of the file.
- **Undo with F8.** Ctrl-Z here only clears the selection.
- **Do not press Ctrl-S to save.** It changes capitals to small letters, and small to capitals, in the selection. Press it again to put them back, and save with F3.
- **Save often.** !Edit asks before it closes a file that you have changed, but it keeps no copy if the power goes.
- **Hold down Shift and double-click to read any file as text.** A program then opens here in place of running, unless its type has an editor of its own.
- **Turn on `Misc > Column tab` for tables.** Tab then goes to the next column of eight. Otherwise it goes under the next word of the line above.
- **Keep the look you like.** Set the font and colours in `Display`, then choose `Save choices` from the icon bar menu.

## More

- [!Code](code.md) is for programs in many files, and [!StrongED](stronged.md) for long texts and heavy editing.
- [!Draft](draft.md) and [!Scribe](scribe.md) are for documents to be printed.
- [!BASIC](basic.md) runs the programs that you write here.

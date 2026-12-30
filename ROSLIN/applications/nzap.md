# !NZap

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!NZap**

!NZap is Zap made again: the RISC OS editor's keys, menus and modes, over a new engine of ours. It opens any file at all. Text, programs, and the bytes of a picture each have a way to be shown. It also compiles and runs programs in ROSLIN's languages.

![!NZap: the bytes of a sprite file, in hexadecimal and as characters](pictures/nzap.jpg)

## How to start

1. Open !NZap from the Editors tab of !Launch, and click its icon with SELECT.
2. Type this. It has a mistake in it.

```c
#include <stdio.h>
int main(void)
{
    printf("Hello from NZap\n")
    return 0;
}
```

3. Press F3, and save it as `hello/c` in a folder of its own. (The desktop writes the dot of `hello.c` as `/`.)
4. Press Ctrl-Shift-E, which compiles and runs. The Errors window opens, and the caret goes to the mistake.
5. Put a `;` at the end of that line and press Ctrl-Shift-E again. Output shows `Hello from NZap`.

## Common tasks

| To do this | Do this |
| --- | --- |
| Find out what a key does | Ctrl-\ opens the help menu |
| Change how a file is shown | MENU > `Mode`: text, a language, bytes, words or ARM code |
| Look inside any file | drag it to the icon, click in it, and press Ctrl-Shift-F2 for its bytes |
| Give a command by name | Ctrl-Escape, the command, and Return; Tab completes it |
| See the file in a second window | Ctrl-F4 |
| Enter star commands | Ctrl-F12 |

## Keys

| Key | What it does |
| --- | --- |
| F3, Ctrl-F3 | save with the box, save at once |
| F4, Shift-F4 | search, replace |
| F5 | go to a line |
| F8, F9 | undo, do again |
| Ctrl-X, Ctrl-Y | cut, paste |
| Ctrl-C | copy what is selected to the caret |
| Ctrl-2 | look for mistakes only |
| Ctrl-1, Ctrl-Shift-1 | the next mistake, the one before |

## Advice

- **Remember that Ctrl-C copies to the caret.** Select, click where the copy should go, and press it. Ctrl-E copies to the clipboard, and Ctrl-Y pastes.
- **Ctrl-S searches.** Save with Ctrl-F3.
- **Keep old versions with one empty folder.** Make a folder called `~` beside your files. A save then puts the old file in it first, unless you last saved within two minutes. Folders `~1`, `~2` and `~3` keep the last three.
- **Type BASIC in short.** In BASIC mode, `P.` becomes `PRINT` at the full stop.
- **Save your options yourself.** On the icon bar menu, set the font and colours in `Options > Display`, then choose `Options > Save options`. Otherwise they last until you quit.
- **If you know Emacs, use its keys.** MENU > `Misc > Keymap` changes to them.
- **After a crash, start !NZap again.** It offers you a copy of work that you had not saved.

## More

- [Programs in !NZap](../ROSLINLANG/programming/guide/05-programs-in-nzap.md) says what is compiled, and how projects are found.
- [!Code](code.md) suits a large project, with a debugger. [!StrongED](stronged.md) is the other famous RISC OS editor.

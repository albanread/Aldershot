# !Lem

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Lem**

!Lem is an editor in the manner of Emacs, written in Common Lisp by the Lem project. We put it in a desktop window, with menus, a toolbar, tabs and a list of files. Its keys are those of Emacs, or RISC OS's if you prefer.

![!Lem: a Lisp program in colour, with two tabs](pictures/lem.jpg)

## How to start

1. Open !Lem from the Editors tab of !Launch.
2. Drop a text file on its window. It opens in a tab.
3. Change something, and press Ctrl-X and then Ctrl-S. The file is saved.
4. Click the first of the two buttons at the right of the toolbar. The Files pane shows what is open, and the folder of the file in front.
5. Press Alt-X, type `describe-mode` and press Return. You can give any command by its name like this.

If the Emacs keys are new to you, click MENU on the icon and choose `Choices...`, then **Keys**, **RISC OS** and **Save**. F3 then saves your file, and Ctrl-C, Ctrl-X and Ctrl-V are as you expect.

## Keys

In the menus and in Lem's help, `C-` means hold Ctrl, and `M-` means hold Alt. Escape and then the key does the same as Alt.

| To do this | Emacs keys | RISC OS keys |
| --- | --- | --- |
| Open a file | C-x C-f | Ctrl-O, then double-click it in the Files pane |
| Save | C-x C-s | F3 |
| Close the tab | C-x k | Ctrl-W |
| Undo, do again | C-x u, C-/ | Ctrl-Z, Ctrl-Y |
| Cut, copy, paste | C-w, M-w, C-y | Ctrl-X, Ctrl-C, Ctrl-V |
| Find | C-s | Ctrl-F |
| Replace | M-% | `Replace...` in the menu |
| Go to a line | M-g | Ctrl-J |
| Split the window right, below | C-x 3, C-x 2 | `Window` in the full menu |
| Leave a command half given | C-g | Escape |

## Advice

- **Look in the menus for a key.** Each entry shows its own. MENU over the text has the common entries. Choose `Window menu`, the last, for the full menu.
- **Undo with C-x u.** C-/, which undoes in GNU Emacs, does a thing again here.
- **Ask what the keys are.** `Help > Keys of this mode`, in the full menu, lists them.
- **Press C-g when you are lost.** It ends any question at the foot of the window.
- **Put your settings in `.lemrc`.** !Lem reads that file from Home when it starts. It is written in Lisp.
- **Start !Lem again after a crash.** It offers you what you had not saved.

## More

- [!Lisp](lisp.md) uses this same editor as a workshop for Lisp programs, with a prompt beside the text. Its book is [Common Lisp on ROSLIN](../ROSLINLANG/lisp/README.md).
- [!Nvim](nvim.md) is for people who prefer vi, and [!NZap](nzap.md) for those who know Zap.

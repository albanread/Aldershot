# !Nvim

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Nvim**

!Nvim is Neovim, the modern form of the vi editor, in a desktop window. Neovim is the work of its contributors, and every key and command is its own. We add a toolbar, menus, tabs, a scroll bar and the desktop's clipboard, and none of them takes a key away.

![!Nvim: a C program in colour, with ROSLIN's toolbar and tabs](pictures/nvim.jpg)

## How to start

If you have not used vi before, know one thing first: keys are commands until you ask to type.

1. Open !Nvim from the Editors tab of !Launch.
2. Press `i`. The foot of the window says that you are inserting. Type some text.
3. Press Escape. Now keys are commands again.
4. Click **Save** on the toolbar, and drag the icon to a Filer window.
5. Choose MENU > `Help > Tutor`. It teaches the keys by practice.

If you know Neovim, drop a file on the window and go on as usual.

## Common tasks

| To do this | Do this |
| --- | --- |
| Open a file | drop it on the icon or the window |
| Open a recent one | MENU > `File > Recent` |
| Change to another file | click its tab |
| Copy to another program | select with the pointer, then MENU > `Edit > Copy`, or type `"+y` |
| Paste from another program | `Edit > Paste`, or `"+p` |
| Find and replace with a dialogue | `Edit > Find and replace...` |
| Change the font, its size and the colours | `View > Choices...` |

## A few keys to begin with

| Key | What it does |
| --- | --- |
| `i`, Escape | begin typing, stop typing |
| `u`, Ctrl-R | undo, do again |
| `dd`, `p` | cut a line, put it back below |
| `/` | find; `n` goes to the next |
| `:w` | save |
| `K` | help on the word at the cursor |

## Files

!Nvim edits any text file. A filled square on a tab marks a file with changes to save. Your own settings are read from `.config/nvim/init.lua` in Home, as on any Linux machine.

## Advice

- **When in doubt, press Escape.** It always brings you back to where keys are commands.
- **Learn the keys from the menus.** Each entry shows its command beside it: `Save` has `:w`, and `Split right` has `:vsplit`.
- **Use the pointer while you learn.** SELECT places the cursor and drags a selection, and the wheel scrolls. You can leave them behind later.
- **Your own menus appear too.** What you or a plug-in define with `:menu` is in MENU > `Neovim`.
- **Read long answers in their window.** The output of `:ls` or a `:!` command opens in Messages, and `View > Messages` brings the earlier ones back.

## More

- [!Lem](lem.md) is for people who think in Emacs, and [!Code](code.md) for projects with a debugger.
- MENU > `Help > User manual` opens Neovim's own manual.

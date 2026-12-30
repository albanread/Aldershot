# !Terminal

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Terminal**

A terminal for other computers. It connects by ssh to a server, a Raspberry Pi or any Unix machine, and runs what is there: a shell, vim, tmux, btop. It keeps your connections by name, and can look like an old green or amber screen.

![!Terminal: the Connections window, with a computer's details filled in](pictures/terminal.jpg)

## How to start

1. Open !Terminal from the Internet tab of !Launch. The Connections window opens.
2. In Computer, type your name on the other machine and its address, such as `me@example.org`. Add `:2222` for another port.
3. Type a Name, such as `Server`, and click Keep.
4. Click Connect.
5. The first time, you are shown the computer's fingerprint. If it is right, click Connect.
6. Type your password.

Next time, choose it from `Connections` in the icon bar menu.

## Connecting without a password

1. Click MENU on the window, choose `Connection > Make a key...` and give it a passphrase.
2. Connect with your password.
3. Choose `Connection > Put my key on this computer`.

## Common tasks

| To do this | Do this |
| --- | --- |
| Change the look | point at a theme in the `Theme` menu to try it, and click to keep it |
| Have two connections in one window | `Connection > New tab...` |
| Send F12 or another key the desktop uses | `Connection > Send key` |
| Keep what the computer writes | `Connection > Keep a log` |
| Use your OpenSSH settings | `Connection > Bring in ssh settings...` |
| Connect again after a break | press Return |

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-Shift-C, Ctrl-Shift-V | copy, paste |
| Ctrl-Shift-A, Ctrl-Shift-F | select all, find |
| Shift-Page Up, Shift-Page Down | look back, and return |

All other keys go to the program at the far end.

## Advice

- **Remember the Shift when you copy.** Ctrl-C alone stops the program that is running.
- **Give important machines a theme of their own.** `Use for this connection`, in the `Theme` menu, keeps it. You then see at a glance where you are about to type.
- **Put `tmux attach` in Command.** You go straight back to your work, even after the connection broke.
- **Use Through for a machine behind another.** Type the gateway's address there, such as `me@gate.example.org`.
- **Stop if the computer's key has changed.** !Terminal refuses to connect. Ask the machine's owner before you do anything else.
- **Hold Shift to select text in btop or vim.** Such programs take the mouse for themselves, and Shift gives it back.

## More

- [!TaskWin](taskwin.md) is for commands on this machine.
- [!Ferry](ferry.md) moves files between machines.

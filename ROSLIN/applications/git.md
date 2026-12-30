# !Git

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Git**

!Git keeps the history of a project: every version of its files, who changed them and why. It has the commands that Git's users know, typed in a window. If you prefer menus, [!Code](code.md) has the same work under its Git menu.

![!Git: a new repository, its first commit and the log](pictures/git.jpg)

## How to start

1. Open !Git from Tools in !Launch. A window opens with a `*` prompt.
2. Say who you are. You do this once.

   ```
   Git config --global user.name "Your Name"
   Git config --global user.email you@example.com
   ```

3. Go to Home, make a project there and go into it.

   ```
   Dir
   Git init Diary
   Dir Diary
   ```

4. Save a file or two in the Diary folder in Home with an editor.
5. Record them.

   ```
   Git add -A
   Git commit -m "The first page"
   Git log
   ```

To begin with a project from a server instead, type `Git clone` and its address.

## Every day

| To do this | Type this |
| --- | --- |
| see what has changed | `Git status`, then `Git diff` |
| record the changes to files it knows | `Git commit -a -m "What I did"` |
| record new files as well | `Git commit -A -m "What I did"` |
| read the history, a line each | `Git log --oneline` |
| look at one version | `Git show` and its number |
| bring a file back as it was recorded | `Git restore Page.txt` |
| try an idea on a branch | `Git switch -c idea`, and `Git switch main` to come back |
| get and send work | `Git pull`, `Git push` |

## Advice

- **Commit small and often.** A version that holds one change is easy to describe, and easy to go back to.
- **Read `Git diff` before each commit.** It takes a moment and finds the line you did not mean to leave in.
- **Take care with `Git restore`.** It replaces your file with the recorded one. Changes that you have not committed are lost.
- **Write names as Linux has them.** Git says `src/main.c` where the Filer shows `main/c` in the folder `src`. Copy the name from `Git status`.
- **Work on a folder from anywhere with -C.** `Git -C HostFS::Home.$.Diary status` takes the desktop's kind of name.
- **Keep your login in [!Keyring](keyring.md).** When a server needs a name and a password or token, !Git asks the keyring for it. Unlock it before a long clone.

## More

- [!Code](code.md), with Git in its menus, and [what they do](../ROSLINLANG/c/guide/05-code-ide.md)
- [!TaskWin](taskwin.md) and [the Task window's guide](../ROSLINLANG/taskwindow/README.md): every command here works at any `*` prompt

# !Code

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Code**

!Code is the editor for programs and projects, in every language that ROSLIN has. It builds and runs your program, takes you to each mistake, and keeps the project in Git. For C, C++, Mojo and several others it also marks mistakes as you type and completes names.

![!Code: a Python program, with the open files and the language at the right](pictures/code.jpg)

## How to start

1. Open !Code from the Editors tab of !Launch.
2. Press MENU over the text, and choose `Project > New from sample...`.
3. Choose a sample, say a game in C. The badge on each shows its language, and Find narrows the choice. Give it a name and click **Create**.
4. Click **Build**, the hammer in the palette. What the compiler says is in the Output tab.
5. Click **Run**, the green triangle.
6. Change a line and press Ctrl-F5, which builds the program and runs it again.

The project is your own copy, in `projects` in Home.

## Common tasks

| To do this | Do this |
| --- | --- |
| Open a file, or a project | Drop the file, or the project's folder, on !Code |
| Begin from nothing | `Project > New`, then a type |
| Find in every file | Ctrl-F, then **Search project** |
| Choose where the program runs | F7, or `Project > Run in GraphTask` and the others |
| Stop a program at a line | F9 on the line, then F5 (C, C++, Mojo, Beef, Modula-2, Python and Lua) |
| Make an application of it | `Project > Deploy to Apps` |

## Languages that you have removed, from rr41

[!Stowage](stowage.md) can take a language away to save space. !Code still opens, colours and saves its files. What would build or run them is shaded, and the line at the foot says that !Stowage puts the language back. When it is back, !Code offers it again in about a second.

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-Shift-B, Ctrl-F5 | build, run |
| F8, Shift-F8 | the next mistake, the one before |
| F1 | about the name at the caret |
| F4, Shift-F4 | where it is defined, where it is used |
| F2 | rename it everywhere |
| Ctrl-Space | complete the name |
| Ctrl-P, Ctrl-G | go to a file, to a line |
| Ctrl-D | select the word, then the next one like it |
| F10, F11 | in the debugger, step over, step into |

## Files

It opens program text of every language here, each coloured in its own way. From rr40 a new file gets its type from the end of its name: `hello.exs` is an Elixir script, and runs when you double-click it.

## Advice

- **Remember that F5 debugs and Ctrl-F5 runs.** F5 stops only at a breakpoint, so set one with F9 before you use it.
- **Mend the first mistake, then build again.** One missing bracket can cause twenty errors below it.
- **Look before you change every file.** Search project has **Preview changes**. Put the caret on a line there and press Delete to leave it out.
- **Copy a whole line without selecting it.** With nothing selected, Ctrl-C copies the line and Ctrl-X cuts it. Alt-Up and Alt-Down move it.
- **Commit before a large change.** `Git > Make a repository` starts the history, and `Git > Commit all...` records the files as they are. Bars beside the line numbers then show what you have changed, and `Git > Revert change` takes one back.
- **Stop a program with Escape.** It works from the text, once nothing is selected.

## More

- [The full guide to !Code](../ROSLINLANG/rosapps/apps/code.md) has every menu and key.
- [Programming for ROSLIN](../ROSLINLANG/programming/README.md) helps you choose a language and a place to run it.
- [!Git](git.md) shows a project's history, and [!Glazier](glazier.md) draws its windows.
- Some languages have an editor of their own, such as [!CppIDE](cppide.md) and [!OberonIDE](oberonide.md).
- [!Edit](edit.md) is quicker for one small file.

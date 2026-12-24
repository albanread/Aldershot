# Programs in !NZap

`!NZap` is a text editor with the keys and menus of Zap. It is an editor first, so it starts no compiler and opens no window for one until you ask. When you do, it builds and runs a program with the same compilers as `!Code`, and by the same rules. This chapter describes how. For editing itself, read `!NZap`'s `!Help`.

## The keys

When you open a program, `!NZap` chooses the mode for its language from its type or its name. To choose another, use Mode on the menu. These keys are then available:

| Key | Command | Action |
|---|---|---|
| Ctrl-2 | `CHECK` | Saves the file and runs the compiler to check for errors. No program is built |
| Ctrl-Shift-C | `COMPILE` | Saves the file and builds the program |
| Ctrl-Shift-E | `SAVEANDRUN` | Saves the file, builds the program and runs it |
| Ctrl-1 | `NEXTERROR` | Moves to the next error |
| Ctrl-Shift-1 | `LASTERROR` | Moves to the previous error |

The same commands are on the menu, at Misc, Programming, together with Stop, which ends a build or a running program, and Run in. Run in chooses where the program runs: a task window, `!GraphTask`, the game pane or the desktop.

The commands can also be typed in the minibuffer. Press Ctrl-Escape, type the command's name, and press Return.

## What is built

| The file | What is built |
|---|---|
| Is in a project with a makefile | The project, using its makefile. Modified files of the project are saved first |
| Is C, C++, assembler or Mojo, with no makefile | The file, with the files of its folder that it is linked with |
| Is in a language that is compiled by an application, such as Modula-2, Oberon, BCPL, Pascal, FasterBASIC, Dylan or Beef | The file, by that application's own command |
| Is in a language that is run and not compiled, such as BASIC, Lua, Python or Logo | Nothing. Ctrl-Shift-E runs the file |

A project created by `!Code` can be opened and built here unchanged. `!NZap` writes nothing in it that `!Code` would not.

Where a language has no way to check a file, or its compiler is not installed, a line in the minibuffer reports this.

## Output and errors

The compiler's output is shown in a window named Output, which the next build reuses. A program that runs in a task window also runs there, and you type in the window to answer it.

When there are errors, a window named Errors lists them, one file at a time, and the caret moves to the first error, at its line and column. Its message is shown in the minibuffer. Ctrl-1 and Ctrl-Shift-1 step through the others, opening their files if necessary. Double-click a line in Errors to go to that error. The error positions move with the text as you edit above them.

When you have corrected the program, press Ctrl-Shift-E again. In Output or Errors, the key rebuilds the last program, so you do not need to return to its window first.

## An example

1. Click SELECT on `!NZap`'s icon, and type this program, which contains an error:

```c
#include <stdio.h>
int main(void)
{
    printf("Hello from NZap\n")
    return 0;
}
```

2. Press Ctrl-F3 and save the file as `hello/c` in its own folder.
3. Press Ctrl-Shift-E. Errors opens, and the caret moves to line 4, where a `;` is missing.
4. Type `;` and press Ctrl-Shift-E again. Output shows `Hello from NZap`.

## !NZap or !Code

Use `!NZap` when you want a fast editor with Zap's keys and the program is a single file or a small project. Use [`!Code`](04-projects-in-code.md) when you want to create a project from a template, debug, complete names as you type, or package an application.

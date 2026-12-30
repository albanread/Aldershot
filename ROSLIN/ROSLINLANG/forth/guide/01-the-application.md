# The !Forth application

Forth is supplied as the application `!Forth`. Like every RISC OS application, it is a directory whose name starts with `!`, shown in the Filer as an icon, that contains the program and its resources. This chapter describes what is in it, what happens when the desktop first sees it, and the ways to start Forth.

Forth is an optimizing Forth. Each definition is compiled to native machine code as soon as it is read. The Forth is part of the two programs in the application, the `f66` program and the Forth shell, and is the same in both.

## What is in the application

| Item | What it is |
|---|---|
| `!Boot` | An Obey file that the Filer runs when it first sees `!Forth`, to set up the command and the file type |
| `!Run` | An Obey file run when you double-click `!Forth`, to open the Forth shell |
| `!Sprites` | The icons of the application and of Forth files |
| `!Help` | A short text about Forth |
| `bin.f66` | The Forth program, which runs a file or provides a prompt in a task window |
| `bin.forthshell` | The Forth shell, a desktop window in which to try and write Forth |
| `Examples` | Example programs, described in [The examples](06-examples.md) |
| `Library` | Forth source that programs can include: `Declaritive`, the words for desktop windows, `GamePane`, the words for the game pane, and `GamePad`, the words for game controllers |

An Obey file is a text file of `*` commands, run one after another.

## What !Boot sets up

When the Filer first shows `!Forth`, it runs `!Boot`, which does the following:

1. It sets the system variable `Forth$Dir` to the application's directory, so that programs can find its files as `<Forth$Dir>.Examples` and `<Forth$Dir>.Library`.
2. It sets `Alias$Forth`, which makes `*Forth` a command that runs `bin.f66`. The application was once called F66, so it also sets `F66$Dir` and `Alias$F66`, and programs and scripts written for that name work.
3. It names the file type &A74 `Forth`, by setting `File$Type_A74`.
4. It sets `Alias$@RunType_A74`, so that double-clicking a Forth file runs it in a task window called `Forth`.
5. It sets `Alias$@EditType_A74`, so that double-clicking a Forth file with Shift held down opens it in the Forth shell, to be edited.
6. It loads the sprites, so that `!Forth` and Forth files have their icons.

## Starting Forth

| To | Do this |
|---|---|
| Try Forth in a desktop window | Double-click `!Forth`. The [Forth shell](03-the-forth-shell.md) opens. |
| Get a Forth prompt in a task window | Open a task window and type `*Forth`. See [The Forth command](02-the-forth-command.md). |
| Run a Forth file | Double-click it. It runs in a task window, which stays open to show its output. |
| Edit a Forth file | Hold Shift down and double-click it. It opens in the [Forth shell](03-the-forth-shell.md#editing-a-file). |
| Run a Forth file and then use the prompt | Type `*Forth -i file` in a task window. |
| Run a program that draws | Drag its file onto `!GraphTask` or `!GamePane`. See [Running programs](04-running-programs.md). |
| Run a program with desktop windows | Type `*WimpTask Forth file`. See [Desktop windows](../riscos/03-declaritive-windows.md). |

A Forth file is a text file of type &A74. To create one, type `edit` and its name in the Forth shell, or save a text file and set its type to `Forth`, or to &A74, in the Filer's menu.

## Help

In the Forth shell, F1 shows the stack comment of the word at the caret and what it does, and `help` with a word's name does the same. `!Forth.!Help`, which the Help entry of the Filer's menu opens, is a short summary of Forth's commands, keys, SWI words and examples.

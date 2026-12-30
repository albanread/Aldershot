# Commands and programs

Every line you enter is run in the same way as at the `*` prompt of RISC OS. This chapter describes what a line can run, and how its block shows the result.

## How a line is obeyed

1. **As a `*` command.** The first word is looked up among ROSLIN's commands (`*Cat`, `*Copy`, `*Set` and so on) and the aliases that have been set. A file's name runs that file. An Obey file is obeyed, an application is started, and a program is run according to its file type.
2. **As a Linux program.** If no command, alias or file has that name, the window looks for a program of that name on the Linux path (`PATH`) and runs it with the rest of the line as its arguments. If the name is not found as you typed it, the window tries it in lower case, so `Make` runs `make`.
3. **Neither.** The block prints the command line's error, `File 'NAME' not found`, and is marked `failed`.

One or more `*` characters at the start of a line are ignored. An empty line produces no block, only a new prompt.

`*Help` on its own explains how to use it. `*Help Commands` lists the `*` commands in their groups, `*Help` with a group's name describes each command of the group, and `*Help` with a command's name gives that command's help.

## Whether it worked

The command line decides whether a block succeeded, by the same rules as RISC OS:

- A `*` command that reports an error has failed. The error message is the last text in its block.
- When a program ends it sets the return code, `Sys$ReturnCode`. A return code other than 0 marks the block `failed`, with the code in brackets, as in `failed (1)`.
- A program ended by a signal has a return code of 128 plus the signal's number, so a program stopped by Escape shows `failed (130)`.
- A return code above `Sys$RCLimit` (256 if that is not set) produces the error `Return code limit exceeded`, as on RISC OS.

## Programs that use the keyboard

While a program is running, the keyboard belongs to it. Whatever you type is sent to the program, as in a terminal, and the prompt returns when it ends. Full-screen programs, such as an editor that fills the terminal, also work. The window gives them its whole width and height, and when they end their screen is removed and the blocks reappear unchanged.

Escape stops a program. The window sends it the interrupt signal, as Ctrl-C does in a terminal. A full-screen program with its own screen receives the Escape key itself, as it expects. Leave such a program by its own method, and the prompt then returns. **Session**, **Stop** has the same effect as Escape.

## Applications

A line that starts a desktop application, such as `Filer_Run` with an application's name, starts it as a separate task. The block finishes immediately, and the application keeps running when you close the Task window.

## Programs from the Downloads folder

A program in `Downloads` cannot be run from a Task window, just as it cannot be run from the filer, and its block explains why. If you trust the program, move it out of `Downloads` first.

## Programs that draw, and BASIC

A program that draws with VDU codes (`MODE`, `PLOT`, `GCOL`), in any language, has its screen shown in its block, in the screen's own proportions. Output that it only prints appears as text. Shift-F11 switches the last screen between its block and the whole window. BBC BASIC runs in a window of its own. `*BASIC` opens a `!BASIC` window at the `>` prompt. `*BASIC PROGRAM`, `*BASIC -quit PROGRAM` or the name of a BASIC program runs the program in a `!BASIC` window, and `*BASIC -load PROGRAM` opens it in [BASIC's editor](../../basiceditor/README.md). The `*` prompt returns immediately, and the program keeps running if you close the Task window.

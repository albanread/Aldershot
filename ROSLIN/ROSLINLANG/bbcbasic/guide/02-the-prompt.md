# The prompt

BBC BASIC is interactive. When it is not running a program, it waits at its `>` prompt, which is called immediate mode or command mode. Anything you type there is either a program line, which BASIC stores, or a command or statement, which BASIC carries out immediately. This chapter describes how to work at the prompt in a `!BASIC` window.

## Program lines and immediate statements

BASIC looks at the start of each line you type:

- A line that starts with a number is a program line. BASIC stores it in the program under that line number, in order, and prints the prompt again. Typing a line with a number that already exists replaces the old line. Typing the number alone deletes the line.
- Any other line is carried out immediately. It may be a command such as `LIST` or `RUN`, one or more statements separated by colons, or a `*` command for the operating system.

```basic
>10 PRINT "Hello"
>20 GOTO 10
>RUN
```

The first two lines are stored. `RUN` runs the program, which prints `Hello` until you press Escape.

A line number is a whole number from 0 to 65279. Spaces before and after the number are allowed. Lines are kept in order of their numbers, whatever order you type them in.

You can carry out almost any statement at the prompt, for example `PRINT 2+2`, `MODE 28` or `FOR I=1 TO 5:PRINT I:NEXT`. A few statements make sense only in a program: `DEF`, `RETURN`, `ENDPROC` and the ends of loops whose start is in a program line. Variables that you set at the prompt stay set until you run a program, type `NEW` or `CLEAR`, or load another program.

## Editing the line you type

While you type a line, these keys edit it:

| Key | Effect |
|---|---|
| Delete or Backspace | Removes the character before the cursor |
| Ctrl-U | Clears the whole line |
| Return | Ends the line and passes it to BASIC |
| Escape | Abandons the line |

A line can hold up to 238 characters. BASIC sounds a bell for each character beyond that.

To change a stored line, type it again with its line number. `LIST` shows the program, `AUTO` numbers new lines for you, `RENUMBER` renumbers the program and `DELETE` removes a range of lines. [Program commands](../library/01-program-commands.md) describes these commands.

## Running and stopping a program

- `RUN` clears the variables and runs the stored program from its first line.
- `GOTO 100` at the prompt runs the program from line 100 without clearing the variables.
- Escape stops a running program with the error `Escape` (error 17). BASIC reports the error and the line where it stopped, and returns to the prompt. A program can catch Escape with `ON ERROR`, as it can catch any other error.
- `END` and `STOP` in a program return to the prompt. `STOP` reports the line where it stopped.
- `QUIT` leaves BASIC altogether.

After a program stops, its variables keep their values, so you can examine them with `PRINT` or list them all with `LVAR`. This is the usual way to find out why a program went wrong.

### When an error stops a program

An error that the program does not handle stops it. At the prompt, BASIC prints the error's message followed by ` at line ` and the line number, for example:

```basic
>10 X=1/0
>RUN

Division by zero at line 10
>
```

[Errors](../language/09-errors.md) describes errors and how a program handles them.

## Saving and loading

| Command | What it does |
|---|---|
| `SAVE "name"` | Writes the program to a file, tokenised, with type &FFB |
| `LOAD "name"` | Reads a program from a file, replacing the one in memory |
| `CHAIN "name"` | Loads a program and runs it |
| `TEXTSAVE "name"` | Writes the program as text, with line numbers |
| `TEXTLOAD "name"` | Reads a program kept as text |
| `NEW` | Removes the program from memory |
| `OLD` | Recovers the program after `NEW`, if nothing has been typed over it |

A file name follows RISC OS's rules, so the parts of a path are separated by `.`, not `/`. [Files and RISC OS names](../riscos/03-files-and-names.md) explains how RISC OS names map to ROSLIN's Linux files. When the first line of the program is a `REM` statement whose text starts with `>`, such as `10 REM > Sums`, `SAVE` with no name uses the text after the `>` as the name.

## Help at the prompt

`HELP` prints help about BASIC. It has these forms:

| Typed | What it prints |
|---|---|
| `HELP` | A summary of the forms of `HELP`, the name and date of the interpreter, and how much memory the program, the variables and free space use |
| `HELP .` | Every keyword, in columns |
| `HELP P` | The keywords that start with P (any capital letter from A to W) |
| `HELP PRINT` | A short description of one keyword |
| `HELP [` | Help on the inline assembler |
| `HELP @` | Help on `@%`, the number format |

`*Help` with a word asks the operating system instead. `*Help BASICVFP` describes the interpreter as a module, and `*Help Commands` lists the operating system's commands.

## Star commands

A line that starts with `*` is passed to the operating system's command line interpreter, without BASIC looking at it. For example:

```basic
>*Cat
>*Show Sys$*
>*Help Synth
```

The same commands can be given from a program with `OSCLI` or with a `*` line. [Star commands](../riscos/01-star-commands.md) lists the commands that `!BASIC` provides.

## Leaving BASIC

`QUIT` ends BASIC. In a `!BASIC` window the operating system's own prompt, `*`, then appears. Type `BASICVFP` there to start BASIC again, or any `*` command to carry it out. Closing the window ends the engine and everything in it.

## Memory at the prompt

BASIC keeps the program, its variables and its stack in one block of memory, between the addresses `PAGE` and `HIMEM`. `HELP` shows how it is used. You can see the addresses at the prompt:

```basic
>PRINT ~PAGE, ~TOP, ~LOMEM, ~HIMEM
```

[Memory and indirection](../language/10-memory-and-indirection.md) explains these addresses.

## See also

- [The !BASIC application](01-the-basic-application.md), for the window and the files it opens.
- [A first session](04-a-first-session.md), for a worked session at the prompt.
- [Program commands](../library/01-program-commands.md), for every command that works on the stored program.

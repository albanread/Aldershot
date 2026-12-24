# Running a program

## F5

F5, **Run**, or the toolbar's Run button passes the program to BASIC as the editor shows it, whether or not it is saved, and runs it. BASIC runs it under the name of the file it was loaded from, so a program that reads its own name or its folder finds them. The screen at the right receives the input focus, so a program that reads the keyboard reads what you type. The Stop button is available while the program runs.

Escape, **Stop**, or the Stop button stops the program, as Escape does in BASIC.

## When it ends

When the program ends, or is stopped, BASIC's `>` prompt appears on the screen, and the status line shows `The program has ended: the > prompt has its variables`, or `Stopped: the > prompt has the program's variables`. The variables are as the program left them, so you can examine them:

```basic
>PRINT score%, name$
        88Cara
```

The prompt works on the program in the editor. A moment after you stop typing in the editor, the current program is passed to BASIC, so `LIST` lists it and `RUN` runs it. A line typed at the prompt with a number changes the program, as it always has in BASIC, and the editor shows the change. Undo in the editor reverses it.

## When it stops with an error

When a program stops with an error, the editor:

1. moves the caret to the line where it stopped,
2. shows BASIC's message under that line, in red, with the line's number,
3. shows the message in the status line.

F8, **Go to the error**, or the toolbar's button returns to that line. The `>` prompt still has the program's variables, as they were when it stopped, so `PRINT` at the prompt can tell you more.

In a program whose numbers are hidden, the message gives BASIC's line number followed by the editor's: `at line 120 (line 12 here)`.

## Arguments

**Arguments...** gives the program words to read, as `!BASIC FILE ARGS` does from a command line. Type them and click **Keep**. The program reads them with `SYS "OS_GetEnv"`, which returns the whole command line that started it, with the words at the end. The editor keeps them for the next run and, once the program has a name, for the next time you open it. The status line shows what the program receives.

## If BASIC itself stops

If BASIC stops, the status line shows `BASIC stopped: F5 starts it again. The program is as it was`. Nothing in the editor is lost, so press F5.

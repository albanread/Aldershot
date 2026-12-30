# Editing Python

A Python program is plain text, so any text editor on ROSLIN can edit it. This chapter describes the editors that suit Python best: `!Code`, which can also run and debug a program, and StrongED and Edit.

## Rules for the text

Whichever editor you use, a Python file must keep to these rules:

- Save it as UTF-8 text. Python reads source files as UTF-8 unless the file declares another encoding in its first two lines.
- Indent with spaces. Python treats indentation as part of the program, and mixing tabs and spaces in one block is an error. Four spaces to each level is the usual style.
- End each line with a line feed. Python also accepts a carriage return and line feed together.
- Give a file that other files import a name that ends in `.py`. The file type suffix `,a73` is enough for a program that you run directly, but not for a module.

[Lexical structure](../language/01-lexical-structure.md) gives the rules in full.

## !Code

`!Code` is ROSLIN's editor for programs. It recognises Python files by their type &A73, or by a name that ends in `.py` or `.pyw`, and gives them these features:

- Colours for keywords, comments, strings (including triple-quoted strings over several lines, and strings with `r`, `b` and `f` prefixes) and decorators.
- A new line after a line that ends in `:` is indented by four more spaces.
- Information on the word at the caret, with F1. For a built-in function it shows the function's form and purpose, and it recognises the keywords. For a name from the standard library, type [`help("os.path.join")`](03-the-prompt.md) at Python's prompt, because `!Code` looks for the library in `/usr/lib/python3.14` and not in `!Python3`.
- Run, a compile check, and a debugger, all described below.

### Making a Python project

Choose Project > New project... from `!Code`'s menu, and choose Python as the language. `!Code` creates a directory with three files:

| File | What it holds |
|---|---|
| `main.py,a73` | The program. It imports `greet` and calls it from a `main()` function. |
| `greet.py` | A module of the program, with one function. |
| `requirements.txt` | The packages the program needs, one to a line. The next run installs them in the project's own environment. See [Packages and pip](07-packages-and-projects.md). |

The project also has its own environment, the hidden folder `.venv`, which contains those packages.

The module is named `greet.py` without a type suffix, because Python's import system finds only names that end in `.py`. `!Code` treats a file that mentions `__main__` as a project's main file.

### Running a program

| Key | Action |
|---|---|
| Ctrl-F5 | Run: saves the file and runs `*Python3 file` |
| Ctrl-Shift-B | Build: checks that the file compiles, without running it |
| F7 | Chooses where Run runs: the task window, GraphTask, GamePane or the desktop |
| F8, Shift-F8 | Goes to the next or the previous problem |

In the task window, Run shows the program's output in the Output tab. Build runs Python's own `compile()` on the file. If the file has no syntax errors, the Output tab shows `NAME compiles`, where `NAME` is the file's leaf name. Otherwise it shows the `SyntaxError` with its line.

When a program fails, `!Code` reads the traceback. Each `File "PATH", line N` line of the traceback becomes a problem at that place, and the exception's last line becomes the message of the innermost problem. F8 then takes you to each place in turn.

### Where a program runs

F7 steps through the four places where Run can run a Python program:

| Place | What the program gets |
|---|---|
| Task window | A terminal like that of [an editor's task window](04-task-windows.md#two-kinds-of-task-window), shown in the Output tab |
| GraphTask | A RISC OS screen, as [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md) describes |
| GamePane | The game pane, through the `gamepane` module, as [The gamepane module](../riscos/04-gamepane.md) describes |
| Desktop | What a double-click on the file gives it: a task window of its own. Choose it for a program that opens windows |

For a project, `!Code` remembers the choice in the project's `.box/code-run` file.

### Debugging a program

F5 runs the program under Python's own debugger framework, the `bdb` module, so that it can stop at a line. `!Code` starts ROSLIN's debug adapter, `roslin-dap`, which runs the program under a small driver. At each stop the Debug pane shows the line, the call stack and the variables of the chosen frame, with each variable's type and value.

| Key | Action |
|---|---|
| F5 | Starts debugging, or continues from a stop |
| F9 | Sets a breakpoint on the caret's line, or removes it |
| F10 | Steps over: runs to the next line in the same function |
| F11 | Steps into: stops in the next function called |
| Shift-F11 | Steps out: runs until the current function returns |
| F6 | Pauses |
| Shift-F5 | Stops debugging |

A breakpoint set while the program runs takes effect at its next stop. The desktop continues to run while the program is stopped.

## StrongED and Edit

StrongED and Edit are RISC OS text editors. Both edit Python files as text, and both can open a task window and show its text in one of their own windows, as [Task windows](04-task-windows.md#two-kinds-of-task-window) describes. In such a window you can type `*Python3` and use the prompt, with the editor's own keys for editing the line.

StrongED has a mode for Python 3 files, which colours the text. Neither editor checks the indentation for you, so turn on the option that inserts spaces in place of tab characters.

## The Python debugger in a task window

Without `!Code`, you can debug a program with the standard library's debugger, `pdb`, in any task window:

```
*Python3 -m pdb /home/Projects/sums.py
```

`pdb` stops before the first line and shows the `(Pdb)` prompt. Its commands include `n` (the next line), `s` (step into), `c` (continue), `b LINE` (a breakpoint), `p EXPR` (print a value), `l` (list the source) and `q` (quit). A program can also stop itself with [breakpoint](../library/01-built-in-functions.md#breakpoint), which starts `pdb` at that line.

## See also

- [Running programs](02-running-programs.md)
- [A first session](06-tutorial.md)
- [Lexical structure](../language/01-lexical-structure.md)

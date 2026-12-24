# Task windows

A [task window](../glossary.md#t) runs a command line inside the desktop. Python's prompt and most Python programs run in one. This chapter describes how a task window gives Python its terminal, what that terminal can show, and how standard input and output behave there.

## How Python runs in a task window

A task window is the ROSLIN program `taskwindow`. It consists of two Linux processes:

1. A desktop task that owns the window, or that sends the text to an editor.
2. A command line that runs on a pseudo-terminal, which is a Linux device that behaves as a terminal for the programs that use it.

When you type `*Python3` at the command line, the command line runs `bin/python3` in the foreground on the same pseudo-terminal, and waits for it to end. Python's standard input, standard output and standard error are all connected to that terminal. When Python ends, the command line's `*` prompt returns.

```mermaid
flowchart LR
    U["You type"] --> W["taskwindow, the desktop task"]
    W -->|"key bytes"| P["Pseudo-terminal"]
    P --> S["Command line"]
    S -->|"runs and waits"| Py["bin/python3"]
    Py -->|"standard output"| P
    P -->|"text"| W
    W --> V["Its own window, or an editor"]
```

## Two kinds of task window

A task window shows its text in one of two places:

- **Its own window.** `!Python3` and the run action for Python files open this kind. The window is initially a terminal of 80 columns by 25 rows. You can resize it, and the terminal changes size to match.
- **An editor's window.** StrongED and Edit can open a task window and show its text in one of their own windows. The editor holds what you type until you press Return.

The two kinds differ in what the terminal reports to the program:

| Property | Own window | Editor's window |
|---|---|---|
| `TERM` | `vt100` | `dumb` |
| Cursor and clearing codes | Obeyed, within the terminal's limits | Shown as text |
| Line editing | The terminal's: Delete, Ctrl-U, Ctrl-W | The editor's |

## The environment in a task window

The task window sets these environment variables for the programs it runs. Python reads them through `os.environ`.

| Variable | Value |
|---|---|
| `ROSLIN_TASKWINDOW` | `1` |
| `TERM` | `vt100` in its own window, `dumb` in an editor |
| `PYTHON_BASIC_REPL` | `1`, unless it is already set |
| `COLUMNS` | The terminal's width in characters, 80 at first |
| `LINES` | The terminal's height in lines, 25 at first |

A program can test `ROSLIN_TASKWINDOW` to find out whether it runs in a task window:

```python
import os

if os.environ.get("ROSLIN_TASKWINDOW") == "1":
    print("in a task window")
else:
    print("somewhere else")
```

`COLUMNS` and `LINES` hold the size when the program started. To read the size at any moment, use `shutil.get_terminal_size()`, which asks the terminal itself. [The os module](../library/13-os-module.md#osget_terminal_size) and [shutil.get_terminal_size](../library/12-files-and-paths.md#shutilget_terminal_size) describe these calls.

## Output

Text that Python writes to standard output or standard error appears in the window. Python buffers standard output by lines when it is a terminal, so each complete line appears as soon as it is printed. Text without a newline at its end appears when the buffer is flushed, which you can force with `flush=True`:

```python
import time

for n in range(5, 0, -1):
    print(n, end=" ", flush=True)
    time.sleep(1)
print("go")
```

A task window with its own window keeps the last 2000 lines of text. Older lines are discarded from the top.

### The terminal codes a window obeys

A task window with its own window understands a small set of terminal codes. A program can write them with `print()` or `sys.stdout.write()`:

| Code | Python string | Effect |
|---|---|---|
| Carriage return | `"\r"` | The cursor moves to the start of the line |
| Line feed | `"\n"` | The cursor moves to the start of the next line, because the terminal adds a carriage return to each line feed |
| Backspace | `"\b"` | The cursor moves one column left |
| Tab | `"\t"` | The cursor moves to the next multiple of 8 columns |
| Form feed | `"\f"` | All the text is cleared |
| Bell | `"\a"` | The desktop's beep sounds |
| Cursor position | `"\x1b[ROW;COLH"` | The cursor moves to a row and column, counted from 1 at the top left of the screen |
| Clear the screen | `"\x1b[2J"` | All the text is cleared; `"\x1b[3J"` does the same |
| Clear to the end of the screen | `"\x1b[J"` | The rest of the line, and every line below it, is cleared |
| Clear to the end of the line | `"\x1b[K"` | The rest of the line is cleared; `"\x1b[1K"` clears the line up to the cursor, and `"\x1b[2K"` the whole line |
| Cursor up, down, right, left | `"\x1b[NA"`, `"\x1b[NB"`, `"\x1b[NC"`, `"\x1b[ND"` | The cursor moves N places |
| Keep and restore the cursor | `"\x1b7"`, `"\x1b8"` | The cursor's position is saved, and later restored. The position is saved by its line of text, so it remains valid even after later output scrolls the screen. |
| Ask for the editing keys | `"\x1b[?7530h"`, `"\x1b[?7530l"` | ROSLIN's own code. While it is on, the window also sends Tab, Shift-Tab, Insert, End (the Copy key) and Delete as their xterm sequences, and the cursor keys with Shift or Ctrl. `l` turns it off again. |

Colour codes and every other code are ignored. Each byte from 32 upwards takes one column. A character that UTF-8 encodes in several bytes therefore takes several columns.

A carriage return without a line feed lets a program rewrite one line, for example to show progress:

```python
import time

for done in range(0, 101, 10):
    print(f"\r{done:3d}% done", end="", flush=True)
    time.sleep(0.2)
print()
```

In a task window shown by an editor, these codes are not obeyed, and the editor shows the text exactly as it is written.

## Input

Standard input is the terminal. `input()` waits for a line, and returns it without the newline.

```python
name = input("Your name? ")
print("Hello,", name)
```

While Python waits for input, the desktop continues to run other tasks, and the task window uses no processor time.

The terminal reads a whole line before Python sees it. A program therefore cannot read single key presses from standard input unless it turns the terminal's line mode off. The `tty` and `termios` modules do this:

```python
import sys, termios, tty

def get_key():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

print("Press a key")
print("You pressed", repr(get_key()))
```

`tty.setcbreak()` keeps the interrupt character working, so Escape still raises `KeyboardInterrupt`. Return arrives as `"\n"`, both Delete and Backspace as `"\x7f"`, and each cursor key as three characters, such as `"\x1b[A"` for up. With `tty.setraw()` the interrupt character is disabled, and Escape arrives as `"\x1b"`.

The window passes no other key whose code is above 255. Tab, Insert, End and the function keys send nothing, unless the program asks for the editing keys with `"\x1b[?7530h"`, as the table above describes.

Ctrl-D at the start of a line marks the end of input, and `input()` then raises `EOFError`.

## Escape

Escape sends the terminal's interrupt character, and Python raises `KeyboardInterrupt` in the running code. An uncaught `KeyboardInterrupt` ends a program with a traceback and the exit status 130.

```python
import time

try:
    while True:
        print("working")
        time.sleep(1)
except KeyboardInterrupt:
    print("stopped")
```

## Closing the window

Closing the task window ends the program inside it. The task window sends the signal `SIGHUP` to the program, waits up to 0.5 s for it to end, and then sends `SIGKILL`. Python ends immediately on `SIGHUP` unless the program has set a handler for it with the `signal` module. [The environment and processes](../riscos/03-environment-and-processes.md#signals) describes signals.

When a program ends by itself in its own window, the window stays open and shows ` (finished)` in its title, unless the window was opened with `-quit`.

## Opening a task window yourself

`*TaskWindow` opens a task window that runs any command. These lines open one for a Python program, with a name of your choice:

```
*TaskWindow "Python3 /home/Projects/clock.py" -name Clock
*TaskWindow "Python3 -i /home/Projects/tools.py" -name Tools -quit
```

The options are those of `*TaskWindow`: `-name` sets the window's title and the task's name, and `-quit` closes the window when the command ends.

## See also

- [The prompt](03-the-prompt.md)
- [Running programs](02-running-programs.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)
- [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md), for a program that needs a screen rather than a terminal

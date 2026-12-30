# Task windows

A [task window](../glossary.md#t) runs a command line inside the desktop. Python's prompt and most Python programs run in one. This chapter describes how a task window gives Python its terminal, what that terminal can show, and how standard input and output behave there.

ROSLIN's own task window is `!TaskWin`, which this manual calls the Task window. [Its own book](../../taskwindow/README.md) describes its blocks, its prompt, its menus and its keys.

## How Python runs in a task window

A task window has two parts:

1. A desktop task that owns the window: `!TaskWin`, or an editor.
2. A command line that runs on a pseudo-terminal, which is a Linux device that behaves as a terminal for the programs that use it.

When you type `*Python3` at the command line, the command line runs `bin/python3` in the foreground on the same pseudo-terminal, and waits for it to end. Python's standard input, standard output and standard error are all connected to that terminal. When Python ends, the command line's `*` prompt returns.

```mermaid
flowchart LR
    U["You type"] --> W["!TaskWin or an editor, the desktop task"]
    W -->|"key bytes"| P["Pseudo-terminal"]
    P --> S["Command line"]
    S -->|"runs and waits"| Py["bin/python3"]
    Py -->|"standard output"| P
    P -->|"text"| W
```

## Two kinds of task window

A task window shows its text in one of two places:

- **The Task window.** `!Python3` and the run action for Python files open this kind. Each command becomes a block, with the command line in bold and its output below. The terminal is as large as the window, and changes size when you resize it.
- **An editor's window.** StrongED and Edit can open a task window and show its text in one of their own windows. The editor holds what you type until you press Return. While one of them is running, it also shows the task windows that `*TaskWindow` opens, and so the one that a double-click on a Python file opens. `!Code`'s Output tab is of this kind too.

The two kinds differ in what the terminal reports to the program:

| Property | The Task window | Editor's window |
|---|---|---|
| `TERM` | `xterm-256color` | `dumb` |
| Size | The window's | 80 columns by 25 rows |
| Colour, cursor and clearing codes | Obeyed | Not obeyed |
| Line editing | The terminal's: Backspace, Ctrl-U, Ctrl-W | The editor's |
| VDU drawing | Shown in the program's block | Not available |

## The environment in a task window

A task window sets these environment variables for the programs it runs. Python reads them through `os.environ`.

| Variable | In the Task window | In an editor's window |
|---|---|---|
| `ROSLIN_TASKWINDOW` | `1` | `1` |
| `TERM` | `xterm-256color` | `dumb` |
| `COLORTERM` | `truecolor` | Not set by it |
| `PYTHON_BASIC_REPL` | `1`, unless it is already set | `1`, unless it is already set |
| `COLUMNS`, `LINES` | Not set | `80` and `25` |
| `ROSLIN_TARGET` | `graphtask`, because the window can show VDU drawing | Not set by it |

A program can test `ROSLIN_TASKWINDOW` to find out whether it runs in a task window:

```python
import os

if os.environ.get("ROSLIN_TASKWINDOW") == "1":
    print("in a task window")
else:
    print("somewhere else")
```

To read the size of the terminal at any moment, use `shutil.get_terminal_size()`. In the Task window it asks the terminal itself, and in an editor's window it returns the 80 and 25 of `COLUMNS` and `LINES`. [The os module](../library/13-os-module.md#osget_terminal_size) and [shutil.get_terminal_size](../library/12-files-and-paths.md#shutilget_terminal_size) describe these calls.

## Output

Text that Python writes to standard output or standard error appears in the window. Python buffers standard output by lines when it is a terminal, so each complete line appears as soon as it is printed. Text without a newline at its end appears when the buffer is flushed, which you can force with `flush=True`:

```python
import time

for n in range(5, 0, -1):
    print(n, end=" ", flush=True)
    time.sleep(1)
print("go")
```

The Task window keeps the last 20,000 rows of text. Older rows are discarded from the top.

### The terminal codes a window obeys

The Task window is a terminal of the xterm kind. It reads UTF-8, so `é` and `€` take one column each, and it shows colours. It obeys the usual xterm codes, so `curses` and full-screen programs work. A program can write the codes with `print()` or `sys.stdout.write()`. These are the most useful:

| Code | Python string | Effect |
|---|---|---|
| Carriage return | `"\r"` | The cursor moves to the start of the line |
| Line feed | `"\n"` | The cursor moves to the start of the next line, because the terminal adds a carriage return to each line feed |
| Backspace | `"\b"` | The cursor moves one column left |
| Tab | `"\t"` | The cursor moves to the next multiple of 8 columns |
| Bell | `"\a"` | The desktop's beep sounds |
| Colour of the text | `"\x1b[31m"` | The text that follows is red. 30 to 37 choose the eight colours, and 40 to 47 the background's |
| Bold, plain | `"\x1b[1m"`, `"\x1b[0m"` | The text that follows is bold; every colour and style is cancelled |
| Cursor position | `"\x1b[ROW;COLH"` | The cursor moves to a row and column, counted from 1 at the top left of the screen |
| Clear the screen | `"\x1b[2J"` | The screen is cleared |
| Clear to the end of the screen | `"\x1b[J"` | The rest of the line, and every line below it, is cleared |
| Clear to the end of the line | `"\x1b[K"` | The rest of the line is cleared; `"\x1b[1K"` clears the line up to the cursor, and `"\x1b[2K"` the whole line |
| Cursor up, down, right, left | `"\x1b[NA"`, `"\x1b[NB"`, `"\x1b[NC"`, `"\x1b[ND"` | The cursor moves N places |
| Keep and restore the cursor | `"\x1b7"`, `"\x1b8"` | The cursor's position is saved, and later restored. The position is saved by its line of text, so it remains valid even after later output scrolls the screen. |

Python uses colour here itself, for example in tracebacks.

A carriage return without a line feed lets a program rewrite one line, for example to show progress:

```python
import time

for done in range(0, 101, 10):
    print(f"\r{done:3d}% done", end="", flush=True)
    time.sleep(0.2)
print()
```

In a task window shown by an editor, these codes are not obeyed, and Python uses no colour.

### Programs that draw

The Task window can also show the drawing of a program that writes VDU codes. The [gamepane module](../riscos/04-gamepane.md) uses this, so `gamepane.attach()` works in the Task window, and the picture is shown in the program's block. Shift-F11 makes the picture fill the window, and restores it. The keys still reach the program a line at a time there, so a game belongs in `!GamePane` or `!GraphTask`.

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

`tty.setcbreak()` keeps the interrupt character working, so Escape still raises `KeyboardInterrupt`. The Task window sends each key as xterm does:

| Key | What the program reads after `tty.setcbreak()` |
|---|---|
| Return | `"\n"` |
| Backspace | `"\x7f"` |
| Delete | `"\x1b[3~"` |
| Tab, Shift-Tab | `"\t"`, `"\x1b[Z"` |
| Up, Down, Right, Left | `"\x1b[A"`, `"\x1b[B"`, `"\x1b[C"`, `"\x1b[D"` |
| Home, End (the Copy key) | `"\x1b[H"`, `"\x1b[F"` |
| Insert | `"\x1b[2~"` |
| Page Up, Page Down | `"\x1b[5~"`, `"\x1b[6~"` |

The function keys send xterm's codes too. Shift-Page Up and Shift-Page Down scroll the window, and are not sent. With `tty.setraw()` the interrupt character has no special effect, and Escape arrives as that character, `"\x03"`. A full-screen program that has switched to the terminal's alternate screen, as `curses` programs do, receives Escape as `"\x1b"`.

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

Closing the task window ends the program inside it. If a program is still running, the Task window asks before it closes. It then sends the signal `SIGHUP` to the program. When an editor's task window is closed, the program receives `SIGHUP`, has up to 0.5 s to end, and then receives `SIGKILL`. Python ends immediately on `SIGHUP` unless the program has set a handler for it with the `signal` module. [The environment and processes](../riscos/03-environment-and-processes.md#signals) describes signals.

When a program ends by itself, the Task window stays open. The program's block shows `ok`, or `failed` with the exit status, as in `failed (1)`, and the `*` prompt returns below it. A window opened with `-quit` closes instead.

## Opening a task window yourself

`*TaskWindow` opens a task window that runs any command. These lines open one for a Python program, with a name of your choice:

```
*TaskWindow "Python3 /home/Projects/clock.py" -name Clock
*TaskWindow "Python3 -i /home/Projects/tools.py" -name Tools -quit
```

The options are those of `*TaskWindow`: `-name` sets the name at the start of the window's title and the task's name, and `-quit` closes the window when the command ends.

To open a Task window with only its `*` prompt, press Ctrl-F12, or choose New task window from the Task Manager's icon bar menu.

## See also

- [The prompt](03-the-prompt.md)
- [Running programs](02-running-programs.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)
- [The Task window's own book](../../taskwindow/README.md)
- [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md), for a program that needs a screen rather than a terminal

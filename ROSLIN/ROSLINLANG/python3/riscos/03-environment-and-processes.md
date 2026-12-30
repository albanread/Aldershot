# The environment and processes

A Python program on ROSLIN is a Linux process. This chapter describes what the process receives from ROSLIN when it starts (its environment variables, its current directory and its standard streams), how its exit status returns to RISC OS, the signals it can receive, and how it runs other programs.

## Environment variables and system variables

Two kinds of variable exist side by side, and they are not the same:

| | Environment variables | RISC OS system variables |
|---|---|---|
| Examples | `HOME`, `PATH`, `TERM`, `ROSLIN_TARGET` | `Python3$Dir`, `Sys$Date`, `Alias$Python3` |
| Where they are kept | In each process, copied to its children | In ROSLIN's window server, shared by every program |
| Set with | `os.environ` in Python, or by the program that starts the process | `*Set`, `*SetMacro`, `*SetEval`, or an Obey file |
| Read from Python | `os.environ`, `os.getenv()` | Not possible in this build |

Therefore `os.environ.get("Python3$Dir")` returns `None`. A Python program that needs the value of a system variable must be given it, for example on its command line by an Obey file:

```
*Python3 /home/Projects/report.py <Wimp$ScrapDir>
```

The command line expands `<Wimp$ScrapDir>` before Python starts, and the program finds the value in `sys.argv[1]`.

## The variables ROSLIN sets

### In a task window

The Task window, `!TaskWin`, and a task window that an editor shows set different values:

| Variable | In the Task window | In an editor's window |
|---|---|---|
| `ROSLIN_TASKWINDOW` | `1` | `1` |
| `ROSLIN_TARGET` | `graphtask`, because the window can show VDU drawing | Not set by it |
| `TERM` | `xterm-256color` | `dumb` |
| `COLORTERM` | `truecolor` | Not set by it |
| `PYTHON_BASIC_REPL` | `1`, unless already set | `1`, unless already set |
| `COLUMNS` and `LINES` | Not set. `shutil.get_terminal_size()` asks the terminal | `80` and `25` |
| `ROSLIN_OUTPUT_KINDS` | `1`. The `gamepane` module uses it | Not set by it |

The variable `ROSLIN_START_TOKEN`, which marks the program that the desktop started, is removed, so that no program run inside a task window can present itself as that program.

### Under GraphTask

| Variable | Value |
|---|---|
| `ROSLIN_TARGET` | `graphtask` |
| `ROSLIN_GRAPHTASK_KEYS` | The path of a file that ROSLIN's own libraries use to see which keys are held |

### In the game pane

| Variable | Value |
|---|---|
| `ROSLIN_TARGET` | `gamepane` |
| `ROSLIN_GAMEPANE` | The path of the shared canvas file that `!GamePane` made for the program, `/tmp/gamepane-PID` |

The `gamepane` module reads `ROSLIN_TARGET` to choose how it draws. It does not use `ROSLIN_GAMEPANE`, because it draws through standard output.

### Overriding a runner

`!GraphTask` and `!GamePane` find the interpreter for a Python file in the sibling directory `!Python3`, as `!Python3/bin/python3`. If the environment variable `ROSLIN_RUNNER_A73` is set and not empty, they run the program it names instead.

## Telling where a program runs

```python
import os

def where():
    if os.environ.get("ROSLIN_TASKWINDOW") == "1":
        return "taskwindow"
    return os.environ.get("ROSLIN_TARGET") or "other"    # or "gamepane", "graphtask"

print(where())
```

The order matters, because the Task window sets `ROSLIN_TARGET` as well. `sys.stdin.isatty()` is another test. It returns `True` in a task window, and `False` under GraphTask and in the game pane, where standard input is a pipe.

## The current directory

A program started in a task window inherits the command line's current directory, which `*Dir` sets. A program started from the Filer, from GraphTask or from the game pane should not rely on its current directory. To find files that belong with the program, start from the program's own location:

```python
from pathlib import Path

HERE = Path(__file__).resolve().parent
levels = (HERE / "levels.json").read_text(encoding="utf-8")
```

## The exit status and Sys$ReturnCode

When Python ends in a task window, the command line passes its exit status to RISC OS, which keeps it in the system variable `Sys$ReturnCode`. A process ended by a signal has a status of 128 plus the signal's number. A status above `Sys$RCLimit`, which is 256 when it is not set, produces the error `Return code limit exceeded`. Linux exit statuses run from 0 to 255, so a Python program never reaches the default limit.

```python
import sys

errors = 3
sys.exit(1 if errors else 0)
```

```
*Python3 /home/Projects/check.py
*If <Sys$ReturnCode> <> 0 Then Echo The check failed
```

## Signals

A **signal** is a notification that Linux delivers to a process. ROSLIN sends these signals to a Python program in a task window:

| Event | Signal | Python's default response |
|---|---|---|
| Escape typed in the window | `SIGINT` | Raises `KeyboardInterrupt` |
| The Task window is closed | `SIGHUP` | Ends immediately |
| An editor's task window is closed, or is told to end | `SIGHUP`; after 0.5 s, `SIGKILL` | Ends immediately |
| An editor's task window is suspended | `SIGSTOP` | The process stops |
| An editor's task window is resumed | `SIGCONT` | The process continues |
| The Task window is resized | `SIGWINCH` | Ignored |

A program that must save its work when its window closes sets a handler for `SIGHUP`:

```python
import signal, sys, json

state = {"score": 0}

def save_and_quit(signum, frame):
    with open("/home/save.json", "w") as f:
        json.dump(state, f)
    sys.exit(0)

signal.signal(signal.SIGHUP, save_and_quit)
```

Keep the handler short. An editor's task window kills the program after 0.5 s.

A program that redraws its own text when the window changes size can handle `SIGWINCH` and read the new size with `shutil.get_terminal_size()`.

## Running other programs

A Python program can run any Linux program with the `subprocess` module. The child inherits the program's environment, its current directory, and, unless the call specifies otherwise, its standard streams. In a task window, a child that writes to standard output therefore writes into the same window.

```python
import subprocess

r = subprocess.run(["pip", "list"], capture_output=True, text=True)
print(r.stdout)
```

`python3`, `pip`, the programs that packages install and the SDK's programs are found by name. `ls`, `cat`, `grep` and similar commands are not programs on ROSLIN. They are built into the shell, so they need `shell=True`. See [`os.system()`](../library/14-os-processes.md#ossystem).

To run another Python program with the same interpreter, use `sys.executable`:

```python
import subprocess, sys
subprocess.run([sys.executable, "/home/Projects/other.py", "--quiet"], check=True)
```

`*` commands are run by ROSLIN's command line inside the task window, which is not a Linux program on `PATH`. A Python program therefore cannot run `*` commands through `subprocess` or `os.system()`. Do the work in Python, or have an Obey file run the commands before or after the Python program.

[subprocess](../library/20-processes-and-threads.md#subprocess) describes the module in full.

## Memory and processors

A Python program has the memory of an ordinary Linux process, and RISC OS's limits on task memory, such as a `-wimpslot`, do not apply to it. `os.cpu_count()` returns the number of processors, and `multiprocessing` and `concurrent.futures.ProcessPoolExecutor` can use them all.

## See also

- [Task windows](../guide/04-task-windows.md)
- [Python on ROSLIN](01-python-on-roslin.md)
- [Programs, processes and threads](../library/20-processes-and-threads.md)

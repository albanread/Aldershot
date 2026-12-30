# Python on ROSLIN

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Python on ROSLIN is one of those programs. It is CPython, built for Linux, with a few modules of ROSLIN's own. This chapter describes how such a program reaches the rest of the system, which RISC OS facilities it can use, and which it cannot.

## A Linux program on ROSLIN's desktop

Most RISC OS programs talk to the system through **SWIs** (software interrupts), the numbered system calls of RISC OS, and through the **Wimp**, RISC OS's window manager. On ROSLIN, languages such as Lua and Tcl reach both through ROSLIN's own library, libriscos.

Python on ROSLIN is CPython as its makers wrote it, compiled for Linux. ROSLIN adds modules for the game pane, game controllers and Declaritive windows, but none for SWIs, so a Python program calls no SWIs. `bin/python3` has Declaritive, Tcl and Tk linked in, with libriscos beneath them, for the windows that `declaritive` and `tkinter` open. A Python program reaches ROSLIN in eight ways:

| Way | What it provides | Chapter |
|---|---|---|
| Files | Every file on the discs, by its Linux path. A file's RISC OS type is part of its name. | [File names and file types](02-file-names-and-types.md) |
| The environment | Variables that tell the program where it runs | [The environment and processes](03-environment-and-processes.md) |
| Standard input and output | Text in a task window, and VDU codes in `!TaskWin`'s; keys and VDU codes under GraphTask; keys and drawing calls in the game pane | [Task windows](../guide/04-task-windows.md), [GraphTask and the VDU](05-graphtask-and-vdu.md) |
| The `gamepane` module | Drawing on a 640 by 360 picture, in `!GamePane`, `!GraphTask` or the Task window | [The gamepane module](04-gamepane.md) |
| The `gamepad` module | Game controllers | [The gamepane module](04-gamepane.md#game-controllers) |
| `declaritive` and `scene3d` | Windows of the desktop made from a description, and 3D scenes in them | [Declaritive windows](07-declaritive.md) |
| `tkinter` | Windows of the desktop, with widgets, menus and dialogues, through Tk | [tkinter](06-tkinter.md) |
| Other programs | Linux programs run with `subprocess`; the exit status reaches `Sys$ReturnCode` | [The environment and processes](03-environment-and-processes.md#running-other-programs) |

```mermaid
flowchart LR
    Py["bin/python3"] -->|"open, os"| Files["Files on the discs"]
    Py -->|"os.environ"| Env["Environment variables"]
    Py -->|"stdin, stdout"| TW["Task window terminal"]
    Py -->|"VDU bytes"| GT["!GraphTask screen"]
    Py -->|"GP escapes"| GP["!GamePane canvas"]
    Py -->|"tkinter"| Tk["Tk windows"]
    Py -->|"declaritive"| De["Declaritive windows"]
    Py -->|"subprocess"| Other["Other Linux programs"]
    TW --> Desk["ROSLIN desktop"]
    GT --> Desk
    GP --> Desk
    Tk --> Desk
    De --> Desk
```

## What Python does not provide on ROSLIN

These RISC OS facilities have no Python interface in this build:

- **SWIs.** There is no `swi` or `riscos` module. `ctypes` calls the functions of Linux shared libraries, and SWIs are not among them. A program cannot call OS_File, Wimp_Poll or any other SWI.
- **Wimp windows of its own.** A Python program cannot call the Wimp itself. It describes its windows to [Declaritive](07-declaritive.md), or makes them with [tkinter](06-tkinter.md), whose Tk draws them on the desktop. Otherwise it draws in the game pane or on GraphTask's screen.
- **System variables.** RISC OS system variables, such as `Sys$Date` or `Python3$Dir`, are held by ROSLIN's window server, not in the Linux environment, so `os.environ` does not contain them.
- **`*` commands.** A `*` command is run by ROSLIN's command line, which is not a Linux program. `subprocess` and `os.system()` run Linux programs only.
- **Sprites, tiles, scenes and sound in the game pane.** The `gamepane` module draws colours, rectangles, lines, points and text. Its `scene()` and `line_colour()` calls do nothing.
- **The pointer.** A program run without SWIs is not given the pointer's position, so `Pane.pointer()` always reports it as off the pane.

## The places a program runs

A Python program runs in one of four places, which decide what its standard input and output are connected to:

| Place | Started by | Standard input | Standard output | `ROSLIN_TARGET` |
|---|---|---|---|---|
| The Task window | A double-click, `*Python3` | The terminal | The terminal | `graphtask` |
| An editor's task window | `!Code`'s Run, or a double-click while Edit or StrongED is running | The terminal | The terminal | not set |
| GraphTask | Dragging the file onto `!GraphTask`, or `!Code` | The keys typed in the window, codes 1 to 255 | A VDU stream, drawn on a RISC OS screen | `graphtask` |
| The game pane | Dragging the file onto `!GamePane`, or `!Code` | The keys typed in the pane, codes 1 to 255 | A stream of drawing calls; the last line of any other text is shown in the pane's inspector | `gamepane` |

In each place the program is the same `bin/python3`, run with the file's path as its only argument. Standard error is sent to the same place as standard output.

## A program for every place

A program can test `ROSLIN_TARGET` and behave suitably in each place. This one draws when it can, and prints otherwise. In the Task window it draws in its block, where `getkey()` receives keys only after Return, and Escape raises `KeyboardInterrupt`:

```python
import os

target = os.environ.get("ROSLIN_TARGET", "")
if target in ("gamepane", "graphtask"):
    import gamepane
    pane = gamepane.attach()
    pane.begin()
    pane.clear(0)
    pane.text(250, 170, "Hello from Python", 255, 255, 0, 2)
    pane.finish()
    while pane.getkey() != 27:
        pane.wait()
else:
    print("Hello from Python. Drag this file onto !GamePane to see it drawn.")
```

## What is the same as on Linux

Everything that a Python program does on any Linux system works the same way on ROSLIN:

- Files, directories, pipes and file descriptors, through `open()`, `os`, `pathlib` and `shutil`.
- Network sockets, `ssl`, `http.client` and `urllib`, through Linux's network stack.
- Child processes, through `subprocess` and `multiprocessing`.
- Threads, signals, time and clocks.
- Terminal control in a task window, through `termios` and `tty`.

`sys.platform` is `'linux'` and `os.name` is `'posix'`. Code written for Linux needs no changes for ROSLIN, as long as it uses only the modules that this build has. [The module catalogue](../library/10-module-catalogue.md#modules-that-are-not-available) lists those it lacks.

## See also

- [File names and file types](02-file-names-and-types.md)
- [The environment and processes](03-environment-and-processes.md)
- [The gamepane module](04-gamepane.md)
- [GraphTask and the VDU](05-graphtask-and-vdu.md)
- [tkinter](06-tkinter.md)
- [Declaritive windows](07-declaritive.md)

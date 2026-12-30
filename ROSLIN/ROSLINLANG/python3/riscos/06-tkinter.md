# tkinter: windows with Tk

`tkinter` is Python's interface to Tk, the window toolkit of Tcl. With it a Python program creates desktop windows containing buttons, fields, lists, text areas, canvases and menus. On ROSLIN, `tkinter` uses the same Tk 9.1 as `!Tcl`'s `wish`, ported to ROSLIN's desktop, so a tkinter window has the desktop's theme, its menu on the Menu button, and the desktop's error box, colour picker and save box. This chapter describes what is particular to ROSLIN. The `tkinter` module itself is Python's, and is described in Python's documentation.

## What is needed

`tkinter` is linked into `!Python3`'s `bin/python3`, with Tcl and Tk. Tcl's and Tk's own scripts belong to `!Tcl`, so the Filer must have seen `!Tcl` as well as `!Python3`. Both are in `Apps`, which the Filer shows at start-up. If `!Tcl` has not been seen, `tkinter.Tk()` fails with a `tkinter.TclError`, because Tcl cannot find its scripts.

```python
import tkinter
print(tkinter.TkVersion, tkinter.TclVersion)    # 9.1 9.1
```

## A first program

```python
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Hello")
name = tk.StringVar()
ttk.Label(root, text="Your name:").pack(padx=10, pady=(10, 2))
ttk.Entry(root, textvariable=name).pack(padx=10)
answer = ttk.Label(root, text="")
answer.pack(padx=10, pady=4)
ttk.Button(root, text="Greet",
           command=lambda: answer.configure(text=f"Hello, {name.get() or 'stranger'}")
           ).pack(padx=10, pady=(0, 10))
root.mainloop()
```

Save it as a Python file, of type &A73, and double-click it. A task window opens for Python, as for any program, and the program's window opens beside it. The task window keeps what the program prints, and its errors. The window is a separate desktop task, named after the script, so `hello.py` is the task `hello`. The program ends when its main window is closed or `root.destroy()` is called, and `mainloop()` returns.

`*Python3 script` at a task window's prompt runs it the same way. `tkinter.Tcl()` returns a Tcl interpreter with no window, which does not need the desktop.

## What is the desktop's

| tkinter | On ROSLIN |
|---|---|
| `tkinter.ttk` | The theme `roslin`: the desktop's action buttons, writable fields, option and radio icons, and scroll bars, in the desktop's theme |
| The classic widgets | Drawn by Tk in the theme's colours |
| A window's menu, `root.configure(menu=m)` | A Wimp menu on the Menu button; no menu bar |
| `m.tk_popup(x, y)` from a widget's own `<Button-3>` binding | A Wimp menu at that place |
| Mouse buttons 1, 2 and 3 | Select, Adjust and Menu |
| `iconify()` | The window closes, and an icon on the icon bar opens it again |
| `tkinter.messagebox` | The desktop's error box |
| `tkinter.colorchooser` | The desktop's colour picker |
| `tkinter.filedialog.asksaveasfilename` | A save box: the file's icon is dragged to a directory |
| `tkinter.filedialog.askopenfilename`, `askdirectory` | A drop box: a file or directory is dragged to it from the Filer |
| `clipboard_append`, `clipboard_get` | The desktop's clipboard, text only |
| Fonts | RISC OS's outline fonts: Helvetica is Homerton, Times is Trinity and Courier is Corpus |

The file dialogues return a Linux path, with the file's type after a comma, such as `/home/ada/Notes,fff`, as [File names and file types](02-file-names-and-types.md) describes.

The Tk part of the Tcl manual describes each of these as used from Tcl, and the same applies from Python. The Tk manual in `!Manuals` has a page on tkinter.

## turtle, IDLE and the turtle demonstrations

`turtle`, Python's turtle graphics, draws on a Tk canvas, so it works here:

```python
import turtle
t = turtle.Turtle()
for i in range(4):
    t.forward(100)
    t.left(90)
turtle.done()
```

Two of Python's own programs, written in tkinter, are also supplied:

| Command | Opens | Application |
|---|---|---|
| `python3 -m idlelib` | IDLE, Python's shell and editor. Its editor colours and indents Python, and Run Module, F5, runs the program in its shell. | `!IDLE` |
| `python3 -m turtledemo` | The turtle demonstrations: a program on the left, its drawing on the right | `!Turtle` |

`!IDLE` and `!Turtle`, in the Languages folder of `Apps`, start them with a double-click. Each needs `!Python3` and `!Tcl` to have been seen, and reports it if they have not. IDLE's menus are on the Menu button, and it keeps its settings in `.idlerc` in the Linux home directory.

## Limits

tkinter on ROSLIN has Tk's limits on ROSLIN: no `send`, no embedding with `use=` or `container=`, no `wm_manage` or `wm_forget`, no `tk print` or system tray, no key releases apart from each press, and no mouse wheel. The keys that can be typed are those of the desktop keyboard, in Latin-1. The Tcl manual lists them all, in its appendix of differences, under "From Tk on X11".

Python's own tests of tkinter, `test.test_tkinter` and `test.test_ttk`, are run on ROSLIN. Of 1,425 tests, 6 fail, each because of one of those limits. ROSLIN's source lists them with their reasons in `tests/tkinter-known-failures.txt`.

## See also

- [Python on ROSLIN](01-python-on-roslin.md)
- [The gamepane module](04-gamepane.md), for drawing without windows
- The Tcl manual's Tk part, which begins with "Tk on ROSLIN"

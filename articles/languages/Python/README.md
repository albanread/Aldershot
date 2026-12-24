# Python

*24 December 2026*

## Introduction

Python is the most widely taught programming language of today, and the
usual choice for scripts, data and science. ROSLIN carries CPython, the
standard implementation, as the application !Python3, with IDLE, the
turtle, tkinter and packages from PyPI.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Python was created by Guido van Rossum at the Centrum Wiskunde &
Informatica (CWI) in Amsterdam, and first released in 1991. It drew on
ABC, a teaching language he had worked on there, and on Modula-3.

- Blocks are marked by indentation, so a program's layout is its
  structure.
- A variable may hold a value of any type, and types are checked as
  the program runs.
- Lists, dictionaries and sets are built in, with comprehensions to make
  them.
- A large standard library comes with it, and many more packages are on
  the Python Package Index (PyPI).

Python 3, released in 2008, broke compatibility with Python 2 to put
right its handling of text, among other things; Python 2 ended in 2020.
The language is managed by the Python Software Foundation. CPython is its
reference implementation, an interpreter written in C. Python is now the
main language of data science and machine learning, through NumPy,
pandas and the libraries built on them.

---

## 2 Python in ROSLIN

| | |
| --- | --- |
| Applications | !Python3, !IDLE, !Turtle |
| Commands | `*Python3`, `*Pip`, `*Pip3` |
| File type | &A73 `Python` (`.py`) |
| Runs as | CPython 3.14.8, interpreted from byte code, on `aarch64` and `x86_64` |
| Licence | CPython: the PSF licence. ROSLIN's own parts: MIT OR Apache-2.0 |

CPython is upstream's, built for both of ROSLIN's processors. ROSLIN's
own parts are the small program that starts it, a module that registers
tkinter, and modules such as `declaritive` and `gamepane`.

- Double-clicking a Python file runs it in a task window; `*Python3` alone
  gives Python's prompt.
- **Packages.** `*Pip` installs packages from PyPI into the user's Home,
  including compiled ones: NumPy, Pillow and pandas load, and so does
  `ctypes`. A package that comes only as source is built with the SDK's
  compiler. Wheels made for Linux systems with glibc do not run, as
  ROSLIN's C library is musl.
- **`sqlite3`** is there, with SQLite built in.
- **Windows.** The `declaritive` module opens Declaritive windows. tkinter
  works too, on ROSLIN's own port of Tk, which draws in the desktop's
  style. !IDLE is Python's own editor, and !Turtle runs Python's turtle
  demonstrations.
- **Drawing.** The `gamepane` module draws on the game pane and in
  !GraphTask.
- **!Code** runs and checks Python files, and has a debugger for them:
  F5 steps through a program, with its variables shown.

Python on ROSLIN has no module for SWIs or Wimp calls. A Python program
reaches the desktop through `declaritive` or tkinter.

The manual, [*Python 3 on
ROSLIN*](../../../ROSLIN/ROSLINLANG/python3/README.md), covers the
application, the language and library, and a part on RISC OS and ROSLIN:
file names and types, the game pane, !GraphTask, tkinter, Declaritive and
writing a service.

---

## 3 What it is good for

- Scripts and small tools, quickly written.
- Data: reading, cleaning, calculating and charting, with pandas and
  NumPy.
- Learning to program: Python is the language most schools and
  universities now teach first.
- Small desktop programs with `declaritive` or tkinter.

On ROSLIN, Python is the language for anything that wants a library
from PyPI.

---

## 4 An example

From the manual: a window that asks for a name and answers.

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

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![Python's prompt in a task window](python-prompt.png)

*Python's prompt in a task window.*

![The program above](python-tkinter.png)

*The program above.*

![A drawing by Python's turtle module](python-turtle.png)

*A drawing by Python's `turtle` module.*

![!IDLE, with a function defined and called](python-idle.png)

*!IDLE, with a function defined and called.*

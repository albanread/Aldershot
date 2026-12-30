# !IDLE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!IDLE**

IDLE is the small editor and shell that comes with Python, by the Python developers. It colours your program, indents it as you type, runs it with one key, and can step through it. If you are learning Python, begin here.

![!IDLE: Python's shell, with a function for factorials](pictures/idle.jpg)

## How to start

1. Open !IDLE from the Languages tab of !Launch. The IDLE Shell opens, with a `>>>` prompt.
2. Type `print(12 * 12)` and press Return. The answer comes at once.
3. Press MENU over the window, and choose `File > New File`. An empty editor window opens.
4. Type this. After the colon, IDLE indents the next line for you.

```python
total = 0
for n in range(1, 11):
    total = total + n
    print(n, total)
```

5. Press F5. IDLE asks to save the program first. Click **OK**, name it `sums.py`, and drag the icon to a Filer window.
6. The Shell shows the running totals. The last line is `10 55`.

IDLE's menus are on MENU, as in the rest of the desktop, and not along the top of the window.

## Common tasks

| To do this | Do this |
| --- | --- |
| Open a program | `File > Open...`, then drag the file onto the box and click **Open** |
| Check a program without running it | `Run > Check Module` |
| Bring back a line you typed in the Shell | `Shell > Previous History` |
| See the line numbers | `Options > Show Line Numbers` |
| Indent several lines | select them, then `Format > Indent Region` |
| Step through a program | in the Shell, `Debug > Debugger`, then F5 in the program's window |
| Change the letters or colours | `Options > Configure IDLE` |

## Keys

| Key | What it does |
| --- | --- |
| F5 | run the program |
| Ctrl-S | save |
| Ctrl-Z | undo |
| Ctrl-F, F3 | find, find again |
| Ctrl-G | go to a line |
| Ctrl-C | copy the selection; in the Shell with nothing selected, stop the program |

## Advice

- **Select the text before you press Ctrl-C.** With a selection it copies, as usual. In the Shell with nothing selected, it stops the program that is running.
- **End each name in `.py`.** The Filer then knows it for a Python file, and your other programs can import it.
- **Try things in the Shell after a run.** The program's variables are still there. Type `total` after the program above and it answers `55`.
- **Remember that each F5 begins afresh.** Python starts again, and what you typed in the Shell before is forgotten.
- **Save the program and not the Shell.** What is saved from the Shell has the prompts and answers in it, and does not run.

## More

- [The Python book](../ROSLINLANG/python3/README.md) begins with a first session.
- [!Python3](python3.md) is the language itself, and adds packages.
- [!Turtle](turtle.md) has pictures to draw in Python.
- [!Code](code.md) suits a program in many files.

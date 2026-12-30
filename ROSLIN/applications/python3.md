# !Python3

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Python3**

Python, the language that many schools teach first and that much of science uses. This is CPython 3.14, the standard one, made for ROSLIN. !Python3 opens its prompt, and a double-click on a Python file runs it. Packages from the Python Package Index can be added with one command.

![!Python3: squares and words at the prompt](pictures/python3.jpg)

## How to start

1. Open !Python3 from the Languages tab of !Launch. A window opens with the `>>>` prompt.
2. Type `sum(range(1, 101))` and press Return. The answer is `5050`.
3. Type `exit()` to leave.

Now make a program.

1. Open [!Edit](edit.md) and press MENU on its icon bar icon. Go to `Create`, type `Python` in the last entry, and press Return.
2. Type this in the window that opens.

```python
name = input("What is your name? ")
for n in range(1, 4):
    print(n, "Hello,", name)
```

3. Press F3, name it `Hello`, and drag the icon to a Filer window.
4. Double-click the file. A window opens and asks for your name.

For more than a few lines, use [!IDLE](idle.md), Python's own editor, or [!Code](code.md), which also has a debugger.

## Add a package

1. Press Ctrl-F12 for a task window.
2. Type `Pip install rich`, or the name of another package. The machine must be on the network.
3. Your programs can now use it. `Pip list` shows what you have, and `Pip uninstall rich` takes it out.

## Where to run a program

| Program | How to run it |
| --- | --- |
| It prints and asks, or opens windows | Double-click the file |
| It needs words after its name | In a task window, type its Linux path: `Python3 /home/sums.py 10 20` |
| It draws, or is a game | Drop it on [!GraphTask](graphtask.md) or [!GamePane](gamepane.md) |

## Files

Python files have the type Python. A name that ends in `.py` counts as one too.

## Advice

- **End the name in `.py` if another program will import it.** Python looks for `greet.py`. A file called `greet` runs, but cannot be imported. The Filer and !Edit show the dot as `/`, so type `greet/py` there.
- **Move a program out of `Downloads` before you run it.** ROSLIN does not run programs there, as they came from the network. Read it first.
- **Indent with four spaces, never a mixture of tabs and spaces.** Python takes the indentation as part of the program.
- **Read the last line of an error first.** It says what went wrong. The lines above it say where, with the latest call at the bottom.
- **Give each project its own packages.** Make the project in !Code and write the packages in its `requirements.txt`. The next run installs them for that project alone.
- **At the prompt, `_` is the last answer.** `_ / 2` halves it, with nothing to type again.

## More

- [The Python book](../ROSLINLANG/python3/README.md) has the language, its library and the desktop.
- [Packages and pip](../ROSLINLANG/python3/guide/07-packages-and-projects.md) says which packages work here.
- [Python on ROSLIN](../languages/Python/README.md) is a short article.
- `Documents.Samples.Languages.python`, in Home, has programs with windows and in 3D.

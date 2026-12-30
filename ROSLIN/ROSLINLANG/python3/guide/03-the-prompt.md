# The prompt

The interactive prompt, often called the REPL (read, evaluate, print loop), lets you type Python statements one at a time and see each result immediately. This chapter describes how to start it, how to enter statements, how to edit a line, and how to leave.

## Starting the prompt

You can start the prompt in any of these ways:

- Double-click `!Python3`. A task window named `Python3` opens with the prompt. It closes when the prompt ends.
- Type `*Python3` with no arguments in a task window that is already open.
- Type `*Python3 -i file` in a task window. The program in `file` runs first, and the prompt then starts with the program's variables still defined.

When it starts, the prompt prints two lines: the version and build of the interpreter, and a hint. The option `-q` omits them.

```
Python 3.14.8 (main, <build date>) [Clang <version>] on linux
Type "help", "copyright", "credits" or "license" for more information.
>>>
```

The parts in angle brackets stand for the date of the build and the version of the compiler that made it, which differ from one build to another. The last word, `linux`, is the value of `sys.platform`.

## The plain prompt

CPython has two prompts: a full-screen one with colours and its own line editor, and the plain prompt that reads one line at a time. A task window sets the environment variable `PYTHON_BASIC_REPL` to `1`, so on ROSLIN Python uses the plain prompt. This suits a task window, which keeps the prompt's text among the output of the other commands.

## Entering statements

The prompt shows `>>> ` when it waits for a new statement. Type a statement and press Return.

- If the statement is an expression, the prompt prints its value with `repr()`. A value of `None` prints nothing.
- If it is any other statement, such as an assignment, it runs and prints nothing.
- If it is the first line of a compound statement, such as `if`, `for` or `def`, the prompt changes to `... ` and waits for more lines.

```
>>> 6 * 7
42
>>> name = "ROSLIN"
>>> name.lower()
'roslin'
>>> for i in range(3):
...     print(i, i * i)
...
0 0
1 1
2 4
```

A compound statement ends at an empty line. Press Return on a `... ` line with nothing on it to run the statement.

The prompt does not indent for you, so indent the lines of a block yourself. Four spaces to each level is the usual style.

## The \_ variable

### \_

At the prompt, the name `_` holds the value of the last expression that printed a value. It is useful for continuing a calculation.

```
>>> 1024 * 768
786432
>>> _ / 1000
786.432
```

`_` is defined only at the prompt, by the prompt itself. In a program it is an ordinary name. It is also used by convention for a value that is not needed, as in `for _ in range(3):`.

## Editing a line

The plain prompt does not have its own line editor. The editing that you can do depends on how the task window was opened.

In the Task window, which `!Python3` opens, the terminal edits the line before Python sees it:

| Key | Effect |
|---|---|
| Backspace | Removes the character before the cursor |
| Ctrl-U | Removes the whole line |
| Ctrl-W | Removes the word before the cursor |
| Return | Sends the line to Python |
| Escape | Interrupts. See [Interrupting](#interrupting) |
| Ctrl-D at the start of a line | Ends the input. See [Leaving the prompt](#leaving-the-prompt) |

The cursor keys do not move within the line, and Python's prompt has no history of earlier lines. A cursor key or the Delete key sends a terminal code that becomes part of the line, so the line usually fails with a `SyntaxError`. Press Ctrl-U to clear such a line. The window's own line editing and history, which it provides at its `*` prompt, do not apply while Python runs.

In a task window shown by an editor such as StrongED or Edit, the editor holds the line while you type it and sends it when you press Return. You edit the line with the editor's own keys.

## Interrupting

Press Escape to interrupt. In the Task window, Escape sends the terminal's interrupt character, which raises the exception `KeyboardInterrupt` in Python.

- At the prompt, the line typed so far is discarded, `KeyboardInterrupt` is printed, and a new `>>> ` prompt appears.
- While a statement runs, the statement stops, its traceback ends with `KeyboardInterrupt`, and the prompt returns.

```
>>> while True:
...     pass
...
^CTraceback (most recent call last):
  File "<stdin>", line 2, in <module>
    pass
KeyboardInterrupt
>>>
```

A program can catch `KeyboardInterrupt` with `try` and `except`, as with any other exception. [Errors and exceptions](../language/10-exceptions.md) explains how.

## Getting help

### help

```python
help()
help(object)
```

`help(object)` prints the documentation of an object: a module, class, function, method or keyword. `help("topic")` looks up a name or a keyword given as a string. `help()` with no argument starts an interactive help program with its own `help> ` prompt. Type `quit` or an empty line to leave it.

When the text is longer than the window, help may show it a page at a time. Press `q` to leave the page view.

```
>>> help(len)
Help on built-in function len in module builtins:

len(obj, /)
    Return the number of items in a container.
```

Typed alone, `help` prints a hint: `Type help() for interactive help, or help(object) for help about object.`

### dir

`dir()` lists the names defined at the prompt, and `dir(object)` lists the attributes of an object. [Built-in functions](../library/01-built-in-functions.md#dir) describes it.

```
>>> import math
>>> [n for n in dir(math) if n.startswith("log")]
['log', 'log10', 'log1p', 'log2']
```

## Leaving the prompt

### exit

```python
exit()
exit(status)
```

`exit()` ends the prompt. `quit()` does the same. Both take an optional exit status, as `sys.exit()` does. Typed without parentheses, `exit` or `quit` prints `Use exit() or Ctrl-D (i.e. EOF) to exit` and does nothing else.

Ctrl-D at the start of an empty line also ends the prompt, because it marks the end of the input.

When the prompt was opened by double-clicking `!Python3`, the task window closes when the prompt ends. When you started it with `*Python3` in a task window that was already open, the window's `*` prompt returns.

## A start-up file

If the environment variable `PYTHONSTARTUP` names a file, the prompt runs that file before it shows the first `>>> `. Use it for imports and helper functions that you want at every prompt. The file runs only for the prompt, and not for a program.

## See also

- [Task windows](04-task-windows.md)
- [Running programs](02-running-programs.md#command-line-options)
- [A first session](06-tutorial.md)

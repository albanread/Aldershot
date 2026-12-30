# Python 3 on ROSLIN

Python is a general-purpose programming language with a clear, readable syntax. A Python program is a text file that the Python interpreter reads and runs directly, with no separate compiling step. Python has dynamic types, automatic memory management, functions and classes as ordinary values, and a large standard library for text, files, data formats, networking, mathematics and more.

This manual describes Python 3 as ROSLIN provides it. ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Terms from RISC OS and ROSLIN are explained in the [glossary](glossary.md).

## This implementation

ROSLIN's Python is the application `!Python3`. It contains **CPython 3.14.8**, the reference implementation of Python, built from that release's sources for both of ROSLIN's processors, `aarch64` and `x86_64`. It is an ordinary dynamically linked Linux program that uses the C library musl. It loads compiled extension modules, so `*Pip` installs packages such as numpy, pandas and Pillow, and `ctypes` works. `pip` builds packages written in C or C++ with the SDK's compiler. A few modules of the standard library, such as `readline`, are omitted, and [the module catalogue](library/10-module-catalogue.md#modules-that-are-not-available) lists them.

On ROSLIN:

- Python files have the RISC OS file type &A73, `Python`. A Linux name ending in `.py` has that type too.
- The `*Python3` command runs the interpreter, and a double-click on a Python file runs it in a task window.
- Programs can draw in the game pane, or on a RISC OS screen in `!GraphTask`, through ROSLIN's own `gamepane` module.
- Programs can open desktop windows, and show 3D scenes in them, with ROSLIN's `declaritive` and `scene3d` modules.
- Programs can also open desktop windows with `tkinter`, which uses the same Tk as `!Tcl`. `turtle`, IDLE (`!IDLE`) and the turtle demonstrations (`!Turtle`) also work.
- `!Code` edits, runs and debugs Python programs.

The language and its built-in functions are standard Python 3.14. A program that runs under CPython 3.14 on Linux runs here, as long as it needs none of the few modules that this build omits.

## A first program

Save these lines in a file named `hello.py`, then double-click it:

```python
import sys

name = input("What is your name? ")
print(f"Hello, {name}! This is Python {sys.version_info.major}.{sys.version_info.minor} on {sys.platform}.")
for n in range(1, 6):
    print(n, "squared is", n * n)
```

A task window opens, asks for your name, and prints the greeting and the squares. [A first session](guide/06-tutorial.md) goes further, step by step.

## How this manual is arranged

The manual has five parts.

### Using Python 3

This part explains how to run Python on ROSLIN, and how to work with it.

- [The !Python3 application](guide/01-the-application.md): what is in the application, the `*Python3` command and the file type.
- [Running programs](guide/02-running-programs.md): the ways to run a program, the command-line options and environment variables, and exit statuses.
- [The prompt](guide/03-the-prompt.md): the interactive prompt, its keys, help, and how to leave it.
- [Task windows](guide/04-task-windows.md): the terminal that Python runs in, its codes, input and Escape.
- [Editing Python](guide/05-editing.md): `!Code`, StrongED and Edit, and the debuggers.
- [A first session](guide/06-tutorial.md): a walk-through from the prompt to the game pane.
- [Packages and pip](guide/07-packages-and-projects.md): `*Pip`, and a project's own packages in its `requirements.txt`.

### Language reference

This part describes the whole language.

- [Lexical structure](language/01-lexical-structure.md): lines, indentation, names, keywords, literals and operators.
- [Objects, values and types](language/02-data-model.md): the object model, the built-in types and the special method names.
- [Expressions](language/03-expressions.md): every kind of expression, and operator precedence.
- [Simple statements](language/04-simple-statements.md): assignment, `del`, `return`, `raise`, `import` and the rest.
- [Compound statements](language/05-compound-statements.md): `if`, `while`, `for`, `try` and `with`.
- [Functions](language/06-functions.md): `def`, parameters, scopes, closures and decorators.
- [Classes](language/07-classes.md): `class`, inheritance, properties, descriptors and metaclasses.
- [Iterators, generators and coroutines](language/08-iterators-generators-async.md): the iteration protocol, `yield`, and `async` and `await`.
- [Modules and packages](language/09-modules-and-packages.md): how modules are made, found and imported.
- [Errors and exceptions](language/10-exceptions.md): raising, handling and chaining exceptions, and tracebacks.
- [Pattern matching](language/11-pattern-matching.md): the `match` statement and its patterns.
- [Annotations and types](language/12-annotations-and-types.md): annotations, type aliases and generics.

### Library reference

This part covers the built-in functions and types, and the most used modules of the standard library.

- [Built-in functions](library/01-built-in-functions.md)
- [Built-in constants and site names](library/02-built-in-constants.md)
- [Numbers](library/03-numbers.md): `int`, `bool`, `float` and `complex`.
- [Strings](library/04-strings.md): `str`, its methods and the formatting languages.
- [Bytes and buffers](library/05-bytes-and-buffers.md): `bytes`, `bytearray` and `memoryview`.
- [Lists, tuples and ranges](library/06-sequences.md)
- [Sets and dictionaries](library/07-sets-and-dicts.md)
- [Object types](library/08-object-types.md): `object`, `type`, `super`, `property` and the iterator classes.
- [Built-in exceptions](library/09-exceptions.md)
- [The module catalogue](library/10-module-catalogue.md): every module of the standard library, and those this build lacks.
- [The sys module](library/11-sys.md)
- [Files and paths](library/12-files-and-paths.md): file objects, `io`, `os.path`, `pathlib`, `shutil`, `glob` and `tempfile`.
- [The os module](library/13-os-module.md): directories, files and the environment.
- [Processes and file descriptors](library/14-os-processes.md): the rest of `os`: processes, file descriptors and constants.
- [Text processing modules](library/15-text-modules.md): `string`, `re`, `textwrap`, `json` and `csv`.
- [The math module](library/16-math-module.md)
- [Other mathematics modules](library/17-maths-modules.md): `cmath`, `decimal`, `fractions`, `random` and `statistics`.
- [Time and date modules](library/18-time-modules.md): `time`, `datetime` and `calendar`.
- [Functional and data modules](library/19-functional-modules.md): `itertools`, `functools`, `operator` and `collections`.
- [Programs, processes and threads](library/20-processes-and-threads.md): `argparse`, `subprocess`, `threading` and `signal`.

### RISC OS and ROSLIN

This part explains how a Python program reaches the system around it.

- [Python on ROSLIN](riscos/01-python-on-roslin.md): what a Python program can and cannot reach.
- [File names and file types](riscos/02-file-names-and-types.md): Linux paths and RISC OS names, file types, access attributes and date stamps.
- [The environment and processes](riscos/03-environment-and-processes.md): environment variables, exit statuses, signals and child processes.
- [The gamepane module](riscos/04-gamepane.md): drawing in `!GamePane` and `!GraphTask`.
- [GraphTask and the VDU](riscos/05-graphtask-and-vdu.md): writing VDU codes to a RISC OS screen.
- [tkinter](riscos/06-tkinter.md): windows, menus and dialogues of the desktop with Tk, turtle graphics, and IDLE.
- [Declaritive windows](riscos/07-declaritive.md): desktop windows from a description, or from a file of layouts.
- [Writing a service](riscos/06-writing-a-service.md): a Python program run in the background by the service manager, its ports, files and log.

### Appendices

- [Error messages](appendix/01-error-messages.md)
- [Limits](appendix/02-limits.md)
- [Differences from standard Python](appendix/03-differences.md)
- [Keywords and tokens](appendix/04-keywords-and-tokens.md)
- [Character set](appendix/05-character-set.md)

## Conventions

- Code, names and file paths are shown `like this`.
- In a syntax line, square brackets enclose an optional part, `/` ends the parameters that can be given only by position, and `*` begins those that can be given only by keyword.
- Commands typed at ROSLIN's command line start with `*`, as in `*Python3`. In a task window, the `*` can be omitted.
- Comments in examples, after `#`, show what a line prints.
- File paths in examples, such as `/home/Documents`, stand for places in your own home directory.

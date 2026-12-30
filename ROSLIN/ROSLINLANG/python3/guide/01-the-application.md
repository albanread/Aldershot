# The !Python3 application

Python 3 on ROSLIN is the application `!Python3`. It contains CPython 3.14, the reference implementation of the Python language, built as a 64-bit Linux program that loads compiled extension modules. This chapter describes what is inside the application, what it sets up when the desktop first sees it, and the command and file type it provides.

## What the application is

An [application directory](../glossary.md#a) is a directory whose name starts with `!`. The desktop shows it as a single icon. `!Python3` is an application directory, and it contains these objects:

| Object | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the Filer runs when it first shows the application. It defines the `*Python3` command and the run action for Python files. |
| `!Run` | An Obey file that runs when you double-click the application. It opens a task window with the Python prompt. |
| `!Sprites` | The icons of the application and of Python files. |
| `bin/python3` | The program. It starts the interpreter, and has Tcl and Tk linked in for `tkinter`. The Tcl and Tk scripts are those of `!Tcl`. |
| `lib/libpython3.14.so` | The interpreter itself, CPython 3.14, a shared library with Python's C interface, which extension modules use. |
| `lib/libz.so.1` | zlib, which some compiled packages expect the system to have. |
| `lib/libncursesw.so.6` | ncurses, which `curses` uses. |
| `lib/python3.14` | The standard library, as Python source files with their compiled forms in `__pycache__` directories. It also holds ROSLIN's own modules, such as `gamepane.py`, `gamepad.py`, `declaritive.py` and `scene3d.py`. |
| `lib/python3.14/lib-dynload` | The library's compiled extension modules that are separate files: `_ctypes`, `_sqlite3`, `_bz2`, `_lzma`, `_zstd`, `_curses` and `_curses_panel`. The others are inside `libpython3.14.so`. |
| `lib/python3.14/site-packages` | `pip`. Packages that you add are not installed here, but in Home. |
| `lib/tools`, `include` | The compiler commands and Python's headers, which `pip` uses to build packages written in C and C++. |
| `pip.conf` | ROSLIN's choices for `pip`. |

The interpreter is built for both processors that ROSLIN runs on, `aarch64` and `x86_64`. Each build of ROSLIN includes the one that matches its processor.

## What !Boot sets

The `!Boot` file runs once, when the Filer first shows the directory that contains `!Python3`. It does five things:

1. It sets the [system variable](../glossary.md#s) `Python3$Dir` to the application's directory.
2. It sets `Alias$Python3`, which defines the `*Python3` command.
3. It sets `Alias$@RunType_A73`, the run action for files of type &A73 (Python).
4. It sets `Alias$Pip` and `Alias$Pip3`, which define the `*Pip` command, and adds the programs of your packages to `Run$Path`.
5. It loads the application's sprites with `*IconSprites`.

The values it sets are these:

| Variable | Value |
|---|---|
| `Python3$Dir` | The application's directory, from `<Obey$Dir>` |
| `Alias$Python3` | `Run <Python3$Dir>.bin.python3 %*0` |
| `Alias$@RunType_A73` | `TaskWindow "<Python3$Dir>.bin.python3 %0" -name Python3` |
| `Alias$Pip`, `Alias$Pip3` | `Run <Python3$Dir>.bin.python3 -m pip %*0` |

`%*0` stands for all the words that follow the command. `%0` stands for the first word only, which is the file being run.

The name of the type &A73, `Python`, is built into ROSLIN's file type table, so `!Boot` does not set `File$Type_A73`.

## The \*Python3 command

### \*Python3

```
*Python3 [option ...] [-c command | -m module | file | -] [argument ...]
```

`*Python3` runs the interpreter with the words that follow it. With no words it starts the interactive prompt. With a file name it runs that file as a program. The words are passed to the interpreter unchanged, so every command-line option of CPython works. [Running programs](02-running-programs.md) lists them.

`*Python3` is an alias for `Run <Python3$Dir>.bin.python3`. It works only after the Filer has seen `!Python3`, because `!Boot` defines it. If you type it before that, the command line reports `File 'Python3' not found`.

Typed in a [task window](../glossary.md#t), `*Python3` runs the interpreter in that window, with its input and output on the window's terminal. Typed anywhere else, it starts the interpreter as a separate program with no terminal.

```
*Python3 -c "print(6 * 7)"
42
```

See also: [Running programs](02-running-programs.md#command-line-options), [The prompt](03-the-prompt.md).

## Python files

A Python program is a text file. ROSLIN gives it the [file type](../glossary.md#f) &A73, whose name is `Python`. A file has this type in either of two ways:

- Its Linux name ends in `,a73`, the RISC OS type suffix. For example, `hello,a73`.
- Its Linux name ends in `.py` and has no type suffix. ROSLIN's table of name endings maps `py` to &A73. For example, `hello.py`, which the Filer shows as `hello/py`.

Both forms run in the same way. They differ when Python imports a file as a module, because the import system finds only names that end in `.py`. A program that you run directly can have either form, but a module that another file imports must be named `NAME.py`. [Modules and packages](../language/09-modules-and-packages.md) explains the import system, and [File names and file types](../riscos/02-file-names-and-types.md) explains the suffixes.

### Double-clicking a Python file

When you double-click a file of type &A73, the Filer runs its run action, `Alias$@RunType_A73`. That opens a task window named `Python3` and runs `bin/python3` with the file's Linux path as its only argument. The program's output appears in the window, and its input comes from what you type there.

When the program ends, the window stays open so that you can read the output. `ok` or `failed` appears at the right of the line that ran the program, and the window's `*` prompt appears below the output. Close the window to remove it.

A double-click passes no extra arguments to the program. To pass arguments, type the command in a task window instead:

```
*Python3 /home/Documents/count.py 10 20
```

### Files from the network

A Python file inside the `Downloads` directory does not run on a double-click. ROSLIN refuses to run any file of a type that runs code while it is in `Downloads`, and reports the error `This came from the network. Move it out of Downloads before you run it.` Move the file to another directory first.

## Double-clicking the application

Double-clicking `!Python3` runs its `!Run` file. `!Run` sets the same variables as `!Boot` and then runs this command:

```
TaskWindow "Python3 %*0" -name Python3 -quit
```

This opens a task window named `Python3` that runs `*Python3` with no arguments, which starts the interactive prompt. The `-quit` option closes the window when the interpreter ends, for example when you call `exit()`. [The prompt](03-the-prompt.md) describes how to use it.

## Where Python finds its library

The interpreter finds its standard library from its own location. Because `bin/python3` is inside `!Python3`, Python takes the application directory as its prefix, and looks for the library in `lib/python3.14` beside `bin`. You do not need to set any variable for this to work, and you can move `!Python3` to another directory.

At start-up, Python's module search path, `sys.path`, contains these directories in order:

1. The directory of the program being run, or the current directory at the prompt.
2. Any directories named in the environment variable `PYTHONPATH`.
3. The file `lib/python314.zip`, which does not exist and is skipped.
4. `lib/python3.14`, the standard library.
5. `lib/python3.14/lib-dynload`.
6. Your own packages, in `.roslin/Python/lib/python3.14/site-packages` in Home, when there are any. A program in a [project](07-packages-and-projects.md#a-projects-own-environment) has the project's packages here instead.
7. `lib/python3.14/site-packages`.

[The sys module](../library/11-sys.md#syspath) describes `sys.path`, and [Modules and packages](../language/09-modules-and-packages.md#the-module-search-path) describes how the search works.

## Adding packages

`*Pip` is Python's package installer, `pip`. Type it in a task window:

```
*Pip install rich
```

Packages with compiled code, such as numpy, install in the same way. Whatever you install is placed in Home, and `!Python3` is not changed. [Packages and pip](07-packages-and-projects.md) describes this.

## See also

- [Running programs](02-running-programs.md)
- [The prompt](03-the-prompt.md)
- [Task windows](04-task-windows.md)
- [Python on ROSLIN](../riscos/01-python-on-roslin.md)

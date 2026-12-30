# Running programs

This chapter describes the ways to start a Python program on ROSLIN, the interpreter's command-line options, the environment variables it reads, and how a program's exit status reaches RISC OS.

## The ways to run a program

You can run a Python program in five ways:

| Way | What happens |
|---|---|
| Double-click a file of type &A73 | A task window named `Python3` opens and runs the file. |
| Type `*Python3 file` in a task window | The program runs in that task window. You can add arguments after the file name. |
| Drag the file onto `!GraphTask` | The program runs with its own RISC OS screen. See [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md). |
| Drag the file onto `!GamePane` | The program runs in the game pane. See [The gamepane module](../riscos/04-gamepane.md). |
| Run it from `!Code` | `!Code` runs the file in its own task window, in GraphTask or in the game pane. See [Editing Python](05-editing.md). |

In every case the program is `bin/python3`, given the file's path as its first argument.

If the file is in a project that has its own environment, each of these ways uses the project's packages. See [Packages and pip](07-packages-and-projects.md).

The diagram below shows how a double-click on a Python file reaches the interpreter. `!Python3/!Boot` sets the run action for type &A73 when the Filer first sees the application.

```mermaid
flowchart TD
    DC["Double-click on hello.py"] --> RT["Alias$@RunType_A73"]
    RT --> TW["TaskWindow opens a window named Python3"]
    TW --> PY["bin/python3 runs the file"]
    PY --> OUT["Output appears in the task window"]
    PY --> END["The program ends and sets Sys$ReturnCode"]
```

## The command line

```
python3 [option ...] [-c command | -m module | file | -] [argument ...]
```

On ROSLIN you type this as `*Python3` followed by the same words. The interpreter reads options until it finds one of the four forms that name the program:

| Form | The program |
|---|---|
| `-c command` | The text `command`, run as a program. Separate several statements with `;` or newlines. |
| `-m module` | The module `module`, found on the module search path and run as the main module. |
| `file` | The Python source in `file`. It can also be a directory or a zip file that contains a `__main__.py`. |
| `-` | The program read from standard input. |

When none of these is given and standard input is a terminal, the interpreter starts the [interactive prompt](03-the-prompt.md).

Everything after the program is passed to the program in `sys.argv`. `sys.argv[0]` is the file name, `-c` for a command, or the module's full path for `-m`.

```
*Python3 -c "import sys; print(sys.argv)" one two
['-c', 'one', 'two']
```

## Command-line options

### -b

Warns when a `bytes` or `bytearray` object is converted to `str` or compared with a `str`, or when `bytes` is compared with `int`. Given twice, as `-bb`, these become errors.

### -B

Does not write compiled `.pyc` files when modules are imported. The environment variable `PYTHONDONTWRITEBYTECODE` does the same.

### -c

```
-c command
```

Runs `command` as the program. It ends the list of options, and the words after it become `sys.argv[1:]`.

### -d

Turns on the parser's debugging output. It works only in a debugging build of CPython, and this build is not one, so it has no effect.

### -E

Ignores every environment variable whose name starts with `PYTHON`.

### -h

Prints a summary of the options and exits. `-?` and `--help` do the same. `--help-env` lists the environment variables, `--help-xoptions` lists the `-X` options, and `--help-all` prints all three.

### -i

Runs the program and then starts the interactive prompt instead of ending, so that you can examine the program's variables. The prompt starts even when standard input is not a terminal. The environment variable `PYTHONINSPECT` does the same.

### -I

Isolates the interpreter from your environment. It implies `-E`, `-P` and `-s`.

### -m

```
-m module
```

Finds `module` on the module search path and runs it as the main module, with `__name__` set to `"__main__"`. It ends the list of options. Several library modules are useful in this way:

```
*Python3 -m timeit "sum(range(1000))"
*Python3 -m calendar 2026
*Python3 -m json.tool data.json
```

### -O

Removes `assert` statements and code that depends on `__debug__`. Compiled files are written with `.opt-1` in their names. `-OO` also removes documentation strings, and writes `.opt-2` files.

### -P

Does not put the program's directory, or the current directory, at the front of `sys.path`. The environment variable `PYTHONSAFEPATH` does the same.

### -q

Does not print the version and copyright lines when the interactive prompt starts.

### -s

Does not add your own packages, in `.roslin/Python/lib/python3.14/site-packages` in Home, to `sys.path`.

### -S

Does not import the `site` module at start-up. Without it, the site directories are not on `sys.path`, and the names `exit`, `quit`, `help`, `copyright`, `credits` and `license` are not defined.

### -u

Makes standard output and standard error unbuffered, so that every write appears immediately. This is useful when a program's output is sent to GraphTask or to a pipe. The environment variable `PYTHONUNBUFFERED` does the same.

### -v

Prints a line for each module as it is imported. Give it more than once for more detail.

### -V

Prints the version and exits. `--version` does the same. Given twice, it prints more information about the build.

```
*Python3 -V
Python 3.14.8
```

### -W

```
-W action:message:category:module:lineno
```

Controls warnings. The simplest forms are `-W error`, which turns every warning into an exception, and `-W ignore`, which hides them. The environment variable `PYTHONWARNINGS` accepts the same text.

### -x

Skips the first line of the source file. This allows a file to start with a line that is not Python.

### -X

```
-X option[=value]
```

Sets an option of this implementation. The options include `dev` (the development mode, with extra checks), `utf8` (the UTF-8 mode), `importtime` (prints the time each import takes), `faulthandler` (prints a traceback on a fatal error), `tracemalloc` (traces memory allocations), `int_max_str_digits=N` (the limit on conversions between `int` and `str`), `frozen_modules`, `no_debug_ranges`, `pycache_prefix=PATH`, `warn_default_encoding`, `cpu_count=N`, `context_aware_warnings` and `thread_inherit_context`. `--help-xoptions` lists them all.

### --check-hash-based-pycs

```
--check-hash-based-pycs always|default|never
```

Controls whether Python checks compiled files that record a hash of their source. The standard library in `!Python3` is compiled this way, with checking turned off, because its files never change.

## Environment variables

The interpreter reads these environment variables, unless `-E` or `-I` is given. Each variable marked with an option has the same effect as that option.

| Variable | Meaning |
|---|---|
| `PYTHONPATH` | Directories, separated by `:`, placed before the standard library on `sys.path` |
| `PYTHONHOME` | A different prefix, in place of the `!Python3` directory |
| `PYTHONSTARTUP` | A file run when the interactive prompt starts |
| `PYTHONSAFEPATH` | As `-P` |
| `PYTHONDONTWRITEBYTECODE` | As `-B` |
| `PYTHONINSPECT` | As `-i` |
| `PYTHONOPTIMIZE` | As `-O` |
| `PYTHONUNBUFFERED` | As `-u` |
| `PYTHONVERBOSE` | As `-v` |
| `PYTHONWARNINGS` | As `-W` |
| `PYTHONNOUSERSITE` | As `-s` |
| `PYTHONUSERBASE` | The base of your own site directory, in place of `.roslin/Python` in Home |
| `PYTHONIOENCODING` | The encoding, and optionally `:errors`, of the three standard streams |
| `PYTHONUTF8` | As `-X utf8` |
| `PYTHONHASHSEED` | `random`, or a number from 0 to 4294967295 that fixes the hash of strings |
| `PYTHONBREAKPOINT` | The function that `breakpoint()` calls, or `0` to make it do nothing |
| `PYTHON_BASIC_REPL` | Uses the plain prompt. A task window sets it to `1`. |
| `PYTHON_COLORS` | `1` colours the interpreter's output, `0` turns colour off |
| `PYTHON_HISTORY` | The file for the history of the interactive prompt |
| `PYTHONDEVMODE` | As `-X dev` |
| `PYTHONFAULTHANDLER` | As `-X faulthandler` |
| `PYTHONTRACEMALLOC` | As `-X tracemalloc` |
| `PYTHONINTMAXSTRDIGITS` | As `-X int_max_str_digits` |
| `PYTHONPYCACHEPREFIX` | As `-X pycache_prefix` |
| `PYTHONPROFILEIMPORTTIME` | As `-X importtime` |
| `PYTHONWARNDEFAULTENCODING` | As `-X warn_default_encoding` |
| `PYTHON_CPU_COUNT` | As `-X cpu_count` |

An environment variable is not a RISC OS system variable. [The environment and processes](../riscos/03-environment-and-processes.md) explains the difference and lists the variables that ROSLIN itself sets for a Python program.

## File names on the command line

The interpreter is an ordinary Linux program, and it treats the names it is given as Linux paths. ROSLIN does not convert the words after `*Python3`.

- A double-click passes the file's Linux path, so it always works.
- In a task window, a name without a `/` is taken relative to the current directory. `*Dir` changes the current directory, and Python sees the change.
- A RISC OS name such as `HostFS::Home.$.Documents.hello` is not understood by Python. Give the Linux path, such as `/home/Documents/hello.py`, instead.

```
*Dir /home/Documents
*Python3 hello.py
```

[File names and file types](../riscos/02-file-names-and-types.md) explains how RISC OS names and Linux paths relate.

## How a program ends

A program ends when it reaches the end of its file, when it calls `sys.exit()`, or when an exception is not caught.

| How it ends | Exit status |
|---|---|
| The end of the file | 0 |
| `sys.exit()` or `sys.exit(None)` | 0 |
| `sys.exit(n)` with an integer | `n`, taken modulo 256 by Linux |
| `sys.exit(text)` with any other object | 1, after the object is printed on standard error |
| An exception that is not caught | 1, after its traceback is printed on standard error |
| `KeyboardInterrupt` that is not caught, for example after Escape | 130, which is 128 plus the signal number 2 |
| Ended by a signal | 128 plus the signal's number |

In a task window, the exit status becomes the system variable `Sys$ReturnCode`. An Obey file can test it after `*Python3` returns.

```python
import sys

if len(sys.argv) < 2:
    sys.exit("usage: greet NAME")
print("Hello,", sys.argv[1])
```

```
*Python3 greet.py
usage: greet NAME
*Echo <Sys$ReturnCode>
1
```

See also: [sys.exit](../library/11-sys.md#sysexit), [Errors and exceptions](../language/10-exceptions.md), [Error messages](../appendix/01-error-messages.md).

## Running a program in an Obey file

An Obey file can run a Python program as one of its commands. The command waits for the program to end when the Obey file runs in a task window. Use the Linux path of the program, or a path built from a system variable that gives one:

```
| Builds the index, then says it is done
*Python3 /home/Projects/site/build.py
*Echo Index built
```

If the program fails with a non-zero exit status, the next commands of the Obey file still run. Test `Sys$ReturnCode` if a later command depends on the program's success.

## See also

- [The !Python3 application](01-the-application.md)
- [The prompt](03-the-prompt.md)
- [Task windows](04-task-windows.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)

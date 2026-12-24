# Modules and packages

A **module** is a file of Python code that other code can import. A **package** is a directory of modules. This chapter describes how to create modules and packages, how Python finds them, and how a module is run as a program.

## Modules

Any Python source file whose name ends in `.py` is a module. Its name is the file's name without `.py`. The names it binds at its top level, by assignment, `def`, `class` or `import`, become the module's attributes.

```python
# shapes.py
"""Simple shapes."""

PI = 3.141592653589793

def circle_area(r):
    return PI * r * r
```

```python
# main.py, in the same directory
import shapes
print(shapes.circle_area(2))
from shapes import PI
print(PI)
```

On ROSLIN, a module's Linux name must end in `.py`. A file named `shapes,a73` has the type Python, but the import system does not find it, because it looks only for names that end in `.py`. [File names and file types](../riscos/02-file-names-and-types.md) explains the suffixes.

### What happens on import

The first time a module is imported in a run, Python:

1. Finds the module, by searching the [module search path](#the-module-search-path).
2. Creates a new module object, and stores it in `sys.modules` under its name.
3. Runs the module's code, with the module object as its global namespace.

Later imports of the same name find the module in `sys.modules` and do not run its code again. `importlib.reload(module)` runs it again.

If the module's code raises an exception, the import fails, and the module is removed from `sys.modules`.

```mermaid
flowchart TD
    IMP["import name"] --> CACHE{"Is name in sys.modules?"}
    CACHE -->|"yes"| USE["Bind the existing module"]
    CACHE -->|"no"| FIND["Search the built-in modules, then sys.path"]
    FIND -->|"not found"| ERR["ModuleNotFoundError"]
    FIND -->|"found"| MAKE["Make a module object and add it to sys.modules"]
    MAKE --> RUN["Run the module's code"]
    RUN -->|"raises"| DROP["Remove it from sys.modules and pass the exception on"]
    RUN -->|"completes"| USE
```

### Module attributes

Python sets these attributes on each module:

| Attribute | Value |
|---|---|
| `__name__` | The module's full name, such as `os.path`. It is `"__main__"` for the program being run. |
| `__file__` | The path of the file the module came from |
| `__doc__` | The module's documentation string, or `None` |
| `__package__` | The name of the package the module belongs to, or `""` for a top-level module |
| `__spec__` | The specification that the import system used to load it |
| `__loader__` | The object that loaded it |
| `__path__` | For a package only: the directories searched for its submodules |
| `__all__` | Set by the module itself, if at all: the names that `from module import *` imports |

### \_\_main\_\_

The file that you run is the **main module**. Its `__name__` is `"__main__"`, not the file's name. A file that can be both run and imported tests this name, so that its program runs only when the file is run:

```python
def main():
    print("running as a program")

if __name__ == "__main__":
    main()
```

When another module imports this file, `__name__` is the file's name, and `main()` is not called.

## Packages

A package is a directory that contains modules. It is imported like a module, and its modules are reached with dots:

```
game/
    __init__.py
    sprites.py
    sound/
        __init__.py
        effects.py
```

```python
import game.sprites
from game.sound import effects
from game.sound.effects import boom
```

### \_\_init\_\_.py

The file `__init__.py` in a package's directory runs when the package is first imported. It can be empty. The names it binds are the package's own attributes. A directory without `__init__.py` is a **namespace package**. It can still be imported, and its parts can come from several directories on the search path.

### Relative imports

Inside a package, a module can import its neighbours relative to its own package:

```python
# in game/sound/effects.py
from . import music            # game.sound.music
from .. import sprites         # game.sprites
from ..sprites import Sprite
```

Each leading dot moves up one package. Relative imports work only in modules imported as part of a package. In a file run directly they raise `ImportError: attempted relative import with no known parent package`, so run the module with `python3 -m game.sound.effects` instead.

### \_\_main\_\_.py

A package that contains a file `__main__.py` can be run with `-m`: `python3 -m game` runs `game/__main__.py`. A directory or a zip file that contains a `__main__.py` can also be run by naming it as the program: `python3 game.zip`.

## The module search path

Python searches for a top-level module in the directories of `sys.path`, in order, and uses the first match. In each directory it looks for:

1. A package directory of that name.
2. A file `NAME.py`.
3. A compiled file `NAME.pyc`, when there is no source.

Before a file `NAME.py`, Python looks for a compiled extension module of that name, a shared library written in C or another language, such as `NAME.cpython-314-aarch64-linux-musl.so`.

`sys.path` starts with these entries:

1. The directory of the program being run. For `-c`, `-m` or the prompt, it is the current directory. The option `-P` omits this entry.
2. The directories in the environment variable `PYTHONPATH`.
3. The file `lib/python314.zip`, which does not exist and is skipped.
4. The standard library, `lib/python3.14` inside `!Python3`.
5. `lib/python3.14/lib-dynload`, the library's compiled modules that are files.
6. The site directories: your own packages', `.roslin/Python/lib/python3.14/site-packages` in Home, when there are any (or the project's, for a program in a [project](../guide/07-packages-and-projects.md#a-projects-own-environment)), and `lib/python3.14/site-packages` inside `!Python3`.

A program can change `sys.path` like any list. Because the program's own directory comes first, a file of yours named like a library module, such as `random.py`, hides the library module of that name. Avoid such names.

```python
import sys
sys.path.insert(0, "/home/Projects/lib")
import helpers
```

A module that is not found raises `ModuleNotFoundError: No module named 'NAME'`. Some library modules exist as files but need a part that this build lacks, so importing them raises the same error for the missing part. [The module catalogue](../library/10-module-catalogue.md) lists them.

## Compiled files

When Python imports a module from a source file, it compiles it to bytecode and, where it can, writes the result to a `__pycache__` directory beside the source, as `NAME.cpython-314.pyc`. The next import uses the compiled file if the source has not changed. The file that you run as the program is compiled each time and is not written.

The option `-B`, or the environment variable `PYTHONDONTWRITEBYTECODE`, stops Python writing these files. If Python cannot write to a directory, no compiled files are kept there.

## Built-in modules

Some modules are part of the interpreter itself, not files. `sys.builtin_module_names` lists them. In this build they are most of the standard library's compiled modules. Others, and those of the packages you install, are extension modules, which are files that Python loads when they are imported.

```python
import sys
print("math" in sys.builtin_module_names)    # True
```

## The import statement

[import](04-simple-statements.md#import) and [from](04-simple-statements.md#from) describe the statements. The function `importlib.import_module(name)` imports a module whose name is known only when the program runs:

```python
import importlib
name = "json"
json = importlib.import_module(name)
print(json.dumps([1, 2]))
```

## See also

- [The !Python3 application](../guide/01-the-application.md#where-python-finds-its-library)
- [The module catalogue](../library/10-module-catalogue.md)
- [The sys module](../library/11-sys.md)

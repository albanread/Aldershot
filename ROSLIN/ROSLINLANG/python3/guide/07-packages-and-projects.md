# Packages and pip

This chapter describes how to add packages to Python on ROSLIN with `pip`: packages for yourself, packages for one project, packages with compiled code, and an extension module of your own in C. It also explains which packages cannot be used on ROSLIN, and what to do about each kind.

## Two places for packages

| Place | What goes there | How |
|---|---|---|
| Home's `.roslin.Python` | Packages for you, which every Python program outside a project can use | `*Pip install NAME` in a task window |
| A project's `.venv` | Packages for one project, which only its programs can use | A line in the project's `requirements.txt` |

`!Python3` itself belongs to the system. An update replaces it, and nothing is installed in it.

## Packages for yourself: *Pip

`*Pip` is `pip`, the usual installer of Python packages. Type it in a task window. The package comes from the package index, pypi.org, so the machine needs a network connection.

| Command | What it does |
|---|---|
| `*Pip install NAME` | Installs a package, and the packages it needs |
| `*Pip install NAME==1.2` | Installs one version of it |
| `*Pip install --upgrade NAME` | Replaces an installed package with its newest version |
| `*Pip install DIRECTORY` | Installs a package from its source in a directory |
| `*Pip list` | Lists the installed packages |
| `*Pip show NAME` | Describes an installed package |
| `*Pip index versions NAME` | Lists the versions that can be installed here |
| `*Pip uninstall NAME` | Removes a package. The packages it needed remain |
| `*Pip cache purge` | Deletes the downloaded files that `pip` keeps in Home |

A package is installed in Home's `.roslin.Python`. The programs it provides become `*` commands, and a package with a desktop program is given an application in Home's `Apps`. Uninstalling the package removes both.

`*Pip` is the same as `*Python3 -m pip`. In a Python program, `subprocess.run(["pip", "list"])` and `subprocess.run([sys.executable, "-m", "pip", "list"])` both work.

## Wheels and source

A package comes in one of two forms, and the name of the file shows which.

- A **wheel**, `.whl`, is ready to use. `pip` unpacks it.
- **Source**, `.tar.gz`, has to be built first. `pip` does this itself when no suitable wheel exists.

The end of a wheel's name shows where it can be used:

| The name ends in | Can it be used on ROSLIN? |
|---|---|
| `none-any.whl` | Yes. It is all Python |
| `musllinux_1_2_aarch64.whl` | Yes, on an Arm machine, when the name also has `cp314` or `abi3` |
| `musllinux_1_2_x86_64.whl` | Yes, on an Intel machine, when the name also has `cp314` or `abi3` |
| `manylinux...whl` | No. It is for Linux systems whose C library is glibc. ROSLIN's is musl |
| `macosx...whl`, `win_...whl` | No |

`musllinux_1_1` and `musllinux_1_0` can be used as well. `*Pip debug --verbose` lists every ending that `pip` accepts on this machine.

## Building from source

`pip` can build a package written in C or C++. ROSLIN's SDK includes the compiler, `clang`, and `pip` uses it automatically. The SDK also has CMake, Ninja and Make, which some packages need.

Building needs more time and memory than unpacking a wheel. While it builds, `pip` shows only the name of each step. `*Pip install -v NAME` shows the compiler's output.

Packages that need the following cannot be built on ROSLIN:

| The package needs | Why | What to do |
|---|---|---|
| Rust | ROSLIN has no Rust compiler | Use a version that has a wheel |
| Fortran | ROSLIN has no Fortran compiler | Use a version that has a wheel |
| A C library that ROSLIN does not have | Its headers and its library are missing | Use a version that has a wheel, or build the library yourself |

`*Pip install --only-binary :all: NAME` installs the newest version that has a wheel, even when a newer one exists only as source.

## An extension module of your own

An extension module is a module written in C. This example creates one, `primes`, that counts the prime numbers below a limit. Create a directory `primes` in Home, with the two files shown here.

`primes/primes.c`:

```c
#include <Python.h>
#include <stdlib.h>

/* count(n): how many prime numbers are less than n */
static PyObject *count(PyObject *self, PyObject *arg)
{
    long n = PyLong_AsLong(arg);
    if (n == -1 && PyErr_Occurred()) return NULL;
    if (n < 0) {
        PyErr_SetString(PyExc_ValueError, "count needs a number that is not negative");
        return NULL;
    }
    char *composite = calloc((size_t)n + 1, 1);
    if (!composite) return PyErr_NoMemory();
    long found = 0;
    for (long i = 2; i < n; i++) {
        if (composite[i]) continue;
        found++;
        for (long j = 2 * i; j < n; j += i) composite[j] = 1;
    }
    free(composite);
    return PyLong_FromLong(found);
}

static PyMethodDef functions[] = {
    {"count", count, METH_O, "count(n): how many prime numbers are less than n"},
    {NULL, NULL, 0, NULL},
};

static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT, "primes", "Prime numbers, in C", 0, functions,
};

PyMODINIT_FUNC PyInit_primes(void)
{
    return PyModuleDef_Init(&module);
}
```

`primes/pyproject.toml`:

```toml
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"

[project]
name = "primes"
version = "1.0"

[tool.setuptools]
ext-modules = [{name = "primes", sources = ["primes.c"]}]
```

In a task window whose current directory is Home, build it and install it:

```
*Pip install ./primes
...
Successfully built primes
Installing collected packages: primes
Successfully installed primes-1.0
```

For the duration of the build, `pip` fetches `setuptools`, which runs the compiler. You can then use the module:

```
*Python3 -c "import primes; print(primes.count(1000000))"
78498
```

An error raised in C arrives as an exception:

```
*Python3 -c "import primes; primes.count(-1)"
...
ValueError: count needs a number that is not negative
```

After a change to `primes.c`, run the `*Pip install` command again. To make a wheel that can be copied to another machine of the same processor, use `*Pip wheel`:

```
*Pip wheel --wheel-dir wheels ./primes
...
Successfully built primes
```

The directory `wheels` then contains the wheel. Its name ends in `linux_aarch64.whl` or `linux_x86_64.whl`, and `*Pip install` accepts its path.

### What the compiler is

`pip` and `setuptools` find the compiler through `sysconfig`:

| Item | Where |
|---|---|
| The C and C++ compilers | `lib/tools/cc` and `lib/tools/c++` in `!Python3`. They run the SDK's `clang` |
| Python's headers | `include/python3.14` in `!Python3` |
| The C++ library | libc++, which is linked into each module |
| zlib | Its header and library are there, for `#include <zlib.h>` and `-lz` |

These compilers produce shared objects and dynamically linked programs. `*CC` and the SDK's own `cc` produce statically linked programs, which Python cannot load, so do not set the environment variable `CC` to them.

A shared library that is not a Python module can be loaded with `ctypes`:

```
*Python3 -c "import ctypes, ctypes.util; print(ctypes.CDLL(ctypes.util.find_library('c')).abs(-42))"
42
```

## Which packages can be used

The packages in this table were looked up on pypi.org on 22 December 2026, for Python 3.14 and musl. The versions there change, and more packages gain wheels as time passes. `*Pip index versions NAME` shows what is available today.

| Kind | Have wheels for ROSLIN |
|---|---|
| Numbers and data | numpy, pandas, scipy, polars, pyarrow, h5py, sympy, scikit-image |
| Pictures and documents | Pillow, reportlab, pypdf, openpyxl, lxml, plotly, bokeh |
| The Web | requests, httpx, aiohttp, Flask, Django, FastAPI, uvicorn, tornado, beautifulsoup4 |
| Databases | SQLAlchemy, psycopg, redis, PyMySQL |
| Security | cryptography, bcrypt, PyNaCl, paramiko |
| Tools | pytest, black, ruff, mypy, pylint, Cython, cffi, pybind11, IPython, Jupyter |
| Other | pydantic, PyYAML, regex, orjson, msgpack, psutil, greenlet, protobuf, grpcio |

These packages have wheels for Intel machines only: matplotlib, seaborn, statsmodels and PyMuPDF.

These had no wheel for ROSLIN:

| Package | What to use |
|---|---|
| pygame, pygame-ce | [The `gamepane` module](../riscos/04-gamepane.md) |
| PyQt6, PySide6, wxPython, Kivy | [`tkinter`](../riscos/06-tkinter.md) or [Declaritive](../riscos/07-declaritive.md) |
| torch, tensorflow, onnxruntime | ROSLIN has no replacement for them |
| numba | Cython, or an extension module in C |
| opencv-python | Pillow or scikit-image |
| scikit-learn | Its source is C++ and Cython, and takes a long time to build |
| playwright | selenium has a wheel, but ROSLIN has no browser for it to drive |

## A project's own environment

A Python project made by `!Code` (New project, Python) has its own environment from the start. You do not need to create or activate it. It is the project's folder `.venv`, which the Filer does not show, and it contains only the packages the project needs.

| File | What it holds |
|---|---|
| `main.py,a73` | The program |
| `greet.py` | A module of the program |
| `requirements.txt` | The packages the program needs, one to a line |
| `.venv` (hidden) | The project's environment, which contains its packages |

### Adding a package

Open `requirements.txt` in `!Code` and add the package's name on a separate line, with a version if you need one:

```
rich
requests>=2.32
```

Save it and run the program (Ctrl-F5). Before the program starts, the Output tab shows what happens:

```
ROSLIN: fetching the packages in requirements.txt (kept in Home's wheels)
ROSLIN: the project's packages are installed
```

Later runs install nothing until `requirements.txt` changes. A package whose line you delete remains installed in the project, but unused.

### With no network

Every package that a project installs from the network is kept as a wheel in Home's `.roslin.Python.wheels`. When there is no network, a project installs from those wheels:

```
ROSLIN: no network: installing the packages in requirements.txt from the wheels this machine has kept
```

A package that any project on this machine has installed before can therefore be added to another project without a network. A package that has never been fetched cannot be added, and pip's message names it.

### Which programs use it

Every way of running a program in the project uses its environment:

- Ctrl-F5 and F5 in `!Code`.
- A double-click on the program, or on any Python file in the project or in a folder inside it.
- `*Python3 file` in a task window.
- An application inside the project whose `!Run` runs one of its Python files.
- GraphTask and the game pane.

A program in the project sees its own packages and the system's, but not those in Home's `.roslin.Python`. A project that runs here therefore also runs on another machine. `*Pip` typed in a task window whose current directory is in the project installs into the project, and reports that it has done so.

### Moving and copying a project

You can move, rename or copy the project's folder freely, onto a stick or to another machine. It keeps its packages and runs immediately. A project taken to a machine with the other processor (Intel or Arm) installs its `requirements.txt` again for that processor at its first run, and the other processor's packages are kept for when it returns.

### A project made before

A Python project made before ROSLIN rr5 has no `.venv`, and its programs see Home's packages as before. To give it an environment, type in a task window:

```
*Python3 -m roslinenv make <the project's folder, as a Linux path>
```

`*Python3 -m roslinenv where` names the project, its environment and the kept wheels.

## Virtual environments

`python -m venv` works on ROSLIN as it does elsewhere. A task window accepts `*` commands, so there is no environment to activate in it. Give the path of the environment's own Python:

```
*Python3 -m venv trial
*Run trial/bin/python3 -c "import sys; print(sys.prefix != sys.base_prefix)"
True
```

The environment's `bin` contains links to `!Python3`. On a disc that cannot store links, or with `--copies`, it contains copies of the program and its libraries, about 70 MB. The programs that packages install in `bin` contain the environment's path, so create an environment again instead of moving it. A project made by `!Code` does not need one.

## With no network at all

`pip` installs from wheels in a directory. On a machine that has the network, fetch the package and everything it needs for ROSLIN. For an Arm machine, use:

```
pip download --only-binary :all: --python-version 3.14 --platform musllinux_1_2_aarch64 --dest wheels NAME
```

For an Intel machine, use `musllinux_1_2_x86_64`. Copy the directory to the ROSLIN machine and install from it:

```
*Pip install --no-index --find-links wheels NAME
```

To build a package from source with no network, `setuptools` must be in the directory too.

## When pip does not finish

`pip` prints its own error first. ROSLIN then prints what the error means and what you can do. The usual errors are these:

| Message | Meaning | What to do |
|---|---|---|
| `No matching distribution found for NAME` | The index has no such name, or no version of it that can be used here | Check the name. Then look at the package's files on pypi.org, and see [Wheels and source](#wheels-and-source) |
| `NAME.whl is not a supported wheel on this platform` | The wheel is for another system, processor or Python | Fetch the one with `musllinux` and this machine's processor in its name |
| `Failed to build NAME` | The package was built from its source, and that failed | Read the lines above it. `*Pip install --only-binary :all: NAME` tries a version with a wheel |
| `fatal error: 'NAME.h' file not found` | The source needs a C library that is not present | Use a version with a wheel |
| `cargo` or `rustc` not found | The package is written in Rust | Use a version with a wheel |
| `Temporary failure in name resolution` | The machine cannot reach the network | Check `!Network` |
| `No space left on device` | The disc is full | `*Pip cache purge` frees what `pip` has kept |

When the package installs but does not import:

| Message | Meaning |
|---|---|
| `ImportError: Error loading shared library libNAME.so: No such file or directory` | The package needs a library that the system does not have |
| `ImportError: Error relocating ...: NAME: symbol not found` | The compiled code was made for glibc, or for another version of a library |
| `ROSLIN: NAME has compiled code that cannot load here` | `pip` installed it, but its compiled code is for another processor or another Python |

## What does not work

| Item | Detail |
|---|---|
| glibc | Wheels marked `manylinux`, and programs made for glibc, do not run |
| Rust and Fortran | There is no compiler for them. Wheels made from them work |
| `readline` | The module is absent |
| `dbm.gnu` and `dbm.ndbm` | Absent. `dbm.sqlite3` and `dbm.dumb` work |
| Unix commands | `ls`, `cat`, `grep` and the like are built into the shell, so `subprocess` runs them only with `shell=True` |
| `/usr/bin/env` | Absent, so a script that starts `#!/usr/bin/env python3` does not run by its name. Give its path to `*Python3` |
| Free-threaded Python | `!Python3` is the ordinary build |

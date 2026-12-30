# The module catalogue

The standard library is the set of modules that comes with Python. In `!Python3` it is in `lib/python3.14`, and most of the modules written in C are built into the interpreter, `lib/libpython3.14.so`. This chapter lists every module and package of the library by subject, identifies those that this build cannot load, and points to the chapters that describe the most used modules in detail.

Modules whose names start with an underscore are internal parts of other modules, and are not listed.

## How to read this catalogue

Each table lists modules with their purpose. A module described in detail in this manual links to its entry. Every module listed works on ROSLIN, except those in [Modules that are not available](#modules-that-are-not-available), and those that the notes mark as limited.

To see a module's own documentation at the prompt, import it and call `help()`:

```python
import textwrap
help(textwrap)
```

## Modules built into the interpreter

These modules are compiled into the interpreter. They have no source file in the library. `sys.builtin_module_names` lists them, along with the internal ones.

| Module | Purpose |
|---|---|
| `array` | Compact arrays of numbers of one C type |
| `atexit` | Functions to run when the interpreter ends |
| `binascii` | Conversions between binary data and ASCII encodings |
| `builtins` | The built-in functions, constants and exceptions |
| `cmath` | Mathematical functions for complex numbers |
| `errno` | The names of the Linux error numbers |
| `faulthandler` | Prints a traceback when the interpreter crashes |
| `fcntl` | The Linux `fcntl()` and `ioctl()` calls |
| `gc` | Controls the cycle collector |
| `grp` | The Linux group database |
| `itertools` | Iterator building blocks: see [itertools](19-functional-modules.md#itertools) |
| `marshal` | The internal format of compiled code |
| `math` | Mathematical functions: see [math](16-math-module.md) |
| `mmap` | Files mapped into memory |
| `posix` | The Linux system calls under `os`. Use `os` instead |
| `pwd` | The Linux user database |
| `pyexpat` | The Expat XML parser, under `xml.parsers.expat` |
| `resource` | Limits on and use of system resources |
| `select` | Waiting for input and output on several descriptors: `select`, `poll`, `epoll` |
| `sys` | The interpreter's own variables and functions: see [sys](11-sys.md) |
| `syslog` | The Linux system log |
| `termios` | Terminal settings |
| `time` | Time and clocks: see [time](18-time-modules.md#time) |
| `unicodedata` | The Unicode character database |
| `zlib` | Deflate compression, as used by `gzip` and `zip` |

`ctypes`, `sqlite3`, `bz2`, `lzma`, `compression.zstd`, `curses` and `curses.panel` are written in C too, but their compiled parts are files in `lib-dynload`, which Python loads when the module is imported.

## Text

| Module | Purpose |
|---|---|
| `string` | Character constants, `Template` and `Formatter`: see [string](15-text-modules.md#string) |
| `string.templatelib` | The `Template` and `Interpolation` types of t-strings |
| `re` | Regular expressions: see [re](15-text-modules.md#re) |
| `difflib` | Differences between sequences, and close matches |
| `textwrap` | Wrapping and filling paragraphs: see [textwrap](15-text-modules.md#textwrap) |
| `unicodedata` | Character names, categories and normal forms |
| `stringprep` | Preparation of strings for internet protocols |
| `readline` | Not available: see below |
| `rlcompleter` | Completion of names, for a prompt with `readline` |

## Binary data

| Module | Purpose |
|---|---|
| `struct` | Packing and unpacking C structures and RISC OS blocks, as bytes |
| `codecs` | Encoders and decoders for text encodings |
| `encodings` | The package of text encodings that `codecs` uses |
| `array` | Typed arrays of numbers |

```python
import struct
block = struct.pack("<iiii", 0, 0, 1280, 720)     # four 32-bit words, as a RISC OS box
print(struct.unpack("<4i", block), struct.calcsize("<4i"))    # (0, 0, 1280, 720) 16
```

## Data types

| Module | Purpose |
|---|---|
| `datetime` | Dates, times and intervals: see [datetime](18-time-modules.md#datetime) |
| `zoneinfo` | Time zones from the system's time zone database |
| `calendar` | Calendars and the days of months |
| `collections` | Container types: see [collections](19-functional-modules.md#collections) |
| `collections.abc` | Abstract base classes for containers |
| `heapq` | Priority queues on lists |
| `bisect` | Searching and inserting in sorted lists |
| `array` | Typed arrays |
| `weakref` | References that do not keep an object alive |
| `types` | Names for the interpreter's types, and `SimpleNamespace` |
| `copy` | Shallow and deep copies |
| `pprint` | Pretty-printing of data structures |
| `reprlib` | `repr()` with limits on size |
| `enum` | Enumerations |
| `graphlib` | Topological sorting of graphs |

## Numbers and mathematics

| Module | Purpose |
|---|---|
| `numbers` | Abstract base classes for numbers |
| `math` | Mathematical functions: see [math](16-math-module.md) |
| `cmath` | The same for complex numbers |
| `decimal` | Exact decimal arithmetic: see [decimal](17-maths-modules.md#decimal) |
| `fractions` | Rational numbers: see [fractions](17-maths-modules.md#fractions) |
| `random` | Pseudo-random numbers: see [random](17-maths-modules.md#random) |
| `statistics` | Statistics: see [statistics](17-maths-modules.md#statistics) |

## Functional programming

| Module | Purpose |
|---|---|
| `itertools` | Iterator building blocks: see [itertools](19-functional-modules.md#itertools) |
| `functools` | Higher-order functions and decorators: see [functools](19-functional-modules.md#functools) |
| `operator` | The operators as functions: see [operator](19-functional-modules.md#operator) |

## Files and directories

| Module | Purpose |
|---|---|
| `pathlib` | Paths as objects: see [pathlib](12-files-and-paths.md#pathlib) |
| `os.path` | Path names as strings: see [os.path](12-files-and-paths.md#ospath) |
| `stat` | The constants of `os.stat()` results |
| `filecmp` | Comparing files and directories |
| `tempfile` | Temporary files and directories: see [tempfile](12-files-and-paths.md#tempfile) |
| `glob` | Path names that match a wildcard pattern: see [glob](12-files-and-paths.md#glob) |
| `fnmatch` | Matching names against wildcard patterns |
| `linecache` | Reading lines of source files, for tracebacks |
| `shutil` | Copying, moving and removing trees of files: see [shutil](12-files-and-paths.md#shutil) |
| `fileinput` | Reading lines from several files in turn |

## Persistence

| Module | Purpose |
|---|---|
| `pickle` | Saving Python objects as bytes, and loading them |
| `copyreg` | Registering how `pickle` handles a type |
| `shelve` | A dictionary kept in a file, of pickled values |
| `marshal` | The internal format of compiled code |
| `dbm` | Simple databases of keys and values: `dbm.sqlite3` and `dbm.dumb` |
| `sqlite3` | Databases in a file, with SQL. The library is SQLite 3.55.0. |

`shelve` and `dbm.open()` create a new database with `dbm.sqlite3`. A database that `dbm.dumb` created is opened with `dbm.dumb`.

## Compression and archives

| Module | Purpose |
|---|---|
| `zlib` | Deflate compression |
| `gzip` | Files in the gzip format |
| `zipfile` | Zip archives: stored, deflated, bzip2, LZMA or Zstandard |
| `tarfile` | Tar archives: plain, or with gzip, bzip2, xz or Zstandard |
| `bz2`, `lzma` | Files in the bzip2 and the xz formats |
| `compression` | A package that gathers the compression modules: `compression.zlib`, `compression.gzip`, `compression.bz2`, `compression.lzma` and `compression.zstd` |


## File formats

| Module | Purpose |
|---|---|
| `csv` | Comma-separated values: see [csv](15-text-modules.md#csv) |
| `configparser` | Configuration files of sections and keys |
| `tomllib` | Reading TOML files |
| `netrc` | Reading `.netrc` files |
| `plistlib` | Apple property lists |
| `json` | JSON: see [json](15-text-modules.md#json) |
| `wave` | WAV sound files |

## Cryptography and hashing

| Module | Purpose |
|---|---|
| `hashlib` | Secure hashes: SHA-1, SHA-2, SHA-3, BLAKE2, MD5, and the others of OpenSSL |
| `hmac` | Keyed hashes for message authentication |
| `secrets` | Random numbers for passwords, tokens and keys |

```python
import hashlib
print(hashlib.sha256(b"ROSLIN").hexdigest()[:16])
```

## The operating system

| Module | Purpose |
|---|---|
| `os` | Files, directories, processes and the environment: see [os](13-os-module.md) |
| `io` | Streams and file objects: see [File objects](12-files-and-paths.md#file-objects) |
| `time` | Time and clocks |
| `logging` | Logging of messages to files and streams |
| `logging.config`, `logging.handlers` | Configuring logging, and the kinds of handler |
| `platform` | Facts about the platform and the interpreter |
| `errno` | Error number names |
| `getpass` | Reading a password without echo, and the user's name |
| `curses`, `curses.panel`, `curses.textpad` | Drawing on a terminal of characters, as in a task window |

```python
import platform
print(platform.system(), platform.machine(), platform.python_version())   # Linux aarch64 3.14.8, on an Arm machine
```

## Command-line programs

| Module | Purpose |
|---|---|
| `argparse` | Parsing command-line options and arguments: see [argparse](20-processes-and-threads.md#argparse) |
| `optparse` | An older parser of options |
| `getopt` | Parsing options in the style of C's `getopt()` |
| `shlex` | Splitting text into words as a Linux shell does |
| `cmd` | Line-oriented command interpreters |

## Concurrent execution

| Module | Purpose |
|---|---|
| `threading` | Threads: see [threading](20-processes-and-threads.md#threading) |
| `multiprocessing` | Processes that run in parallel |
| `concurrent.futures` | Pools of threads or processes |
| `concurrent.interpreters` | Several interpreters in one process |
| `subprocess` | Running other programs: see [subprocess](20-processes-and-threads.md#subprocess) |
| `sched` | Scheduling events |
| `queue` | Queues that threads can share safely |
| `contextvars` | Context variables, for coroutines and threads |
| `asyncio` | Coroutines, event loops and asynchronous input and output |

## Networking

| Module | Purpose |
|---|---|
| `socket` | Low-level network sockets |
| `ssl` | TLS over sockets, using OpenSSL |
| `select`, `selectors` | Waiting on several sockets or descriptors |
| `signal` | Signal handlers: see [signal](20-processes-and-threads.md#signal) |
| `mmap` | Files mapped into memory |

## Internet data

| Module | Purpose |
|---|---|
| `email` | Making and parsing email messages |
| `mailbox` | Mailboxes in several formats |
| `mimetypes` | File name extensions and MIME types |
| `base64` | Base16, Base32, Base64 and Base85 encodings |
| `binascii` | Binary and ASCII conversions |
| `quopri` | The quoted-printable encoding |
| `html`, `html.parser`, `html.entities` | Escaping and parsing HTML |
| `xml.etree.ElementTree` | Reading and writing XML as a tree |
| `xml.dom`, `xml.dom.minidom`, `xml.dom.pulldom` | The DOM interface to XML |
| `xml.sax` | Event-driven XML parsing |
| `xml.parsers.expat` | The Expat parser |

## Internet protocols

| Module | Purpose |
|---|---|
| `urllib.request` | Opening URLs |
| `urllib.parse` | Splitting and joining URLs |
| `urllib.error`, `urllib.response`, `urllib.robotparser` | Errors, responses and `robots.txt` |
| `http`, `http.client`, `http.server`, `http.cookies`, `http.cookiejar` | HTTP clients, a simple server, and cookies |
| `ftplib`, `poplib`, `imaplib`, `smtplib` | FTP, POP3, IMAP4 and SMTP clients |
| `socketserver` | Frameworks for network servers |
| `xmlrpc.client`, `xmlrpc.server` | XML-RPC |
| `ipaddress` | IPv4 and IPv6 addresses and networks |
| `uuid` | Unique identifiers |
| `wsgiref` | The WSGI interface for web applications |
| `webbrowser` | Opening a page in a browser, which is found only through the `BROWSER` environment variable or a Linux browser command on `PATH` |

```python
from urllib.parse import urlsplit
print(urlsplit("https://example.org/a/b?q=1").path)    # /a/b
```

## Development and testing

| Module | Purpose |
|---|---|
| `typing` | Names for type hints: see [The typing module](../language/12-annotations-and-types.md#the-typing-module) |
| `annotationlib` | Reading annotations |
| `pydoc` | The documentation shown by `help()` |
| `doctest` | Testing the examples in documentation strings |
| `unittest`, `unittest.mock` | A framework for unit tests, and mock objects |
| `bdb` | The debugger framework that `pdb` and `!Code` use |
| `pdb` | The Python debugger |
| `faulthandler` | Tracebacks on crashes |
| `profile`, `cProfile`, `pstats` | Measuring where a program spends its time |
| `timeit` | Timing small pieces of code |
| `trace` | Tracing the lines a program runs |
| `tracemalloc` | Tracing memory allocations |

```
*Python3 -m timeit "'-'.join(str(n) for n in range(100))"
*Python3 -m cProfile -s time /home/Projects/slow.py
```

## Python itself

| Module | Purpose |
|---|---|
| `sys` | The interpreter: see [sys](11-sys.md) |
| `sysconfig` | The build's configuration |
| `site` | Sets up the site directories at start-up |
| `builtins` | The built-in names |
| `__main__` | The main module of the program |
| `warnings` | Issuing and filtering warnings |
| `dataclasses` | Classes made from annotated fields |
| `contextlib` | Tools for `with` statements |
| `abc` | Abstract base classes |
| `atexit` | Functions to run at exit |
| `traceback` | Printing and formatting tracebacks |
| `__future__` | Future statements |
| `gc` | The cycle collector |
| `inspect` | Examining live objects, their source and signatures |
| `code`, `codeop` | Building your own interactive prompt |
| `venv` | Making virtual environments |
| `ensurepip` | Installing `pip` in a virtual environment, from the copy that comes with Python |
| `zipapp` | Making runnable zip files of Python programs |
| `importlib`, `importlib.resources`, `importlib.metadata`, `importlib.util` | The import system |
| `pkgutil` | Utilities for packages |
| `modulefinder` | Finding the modules a program uses |
| `runpy` | Running modules as programs, as `-m` does |
| `zipimport` | Importing from zip files |
| `ast` | The abstract syntax tree of Python code |
| `symtable` | The compiler's symbol tables |
| `token`, `tokenize`, `keyword` | Python's tokens and keywords |
| `tabnanny` | Finding ambiguous indentation |
| `pyclbr` | Finding the classes and functions of a module |
| `py_compile`, `compileall` | Compiling source files to bytecode |
| `dis` | Disassembling bytecode |
| `pickletools` | Examining pickles |
| `locale` | Locale settings |
| `gettext` | Translating messages |
| `colorsys` | Converting between colour systems: RGB, HLS, HSV and YIQ |
| `pty`, `tty` | Pseudo-terminals and terminal modes |
| `ntpath`, `posixpath`, `nturl2path` | The path rules of Windows and Linux. `os.path` is `posixpath` here |
| `genericpath` | The path functions that `posixpath` and `ntpath` share |
| `pydoc_data` | The topic texts that `help()` shows for keywords and symbols |
| `opcode` | The names of bytecode instructions |
| `sre_compile`, `sre_constants`, `sre_parse` | Old names for parts of `re`, kept for compatibility |
| `this`, `antigravity`, `__hello__`, `__phello__` | Small jokes and test modules |

## Graphical interfaces

| Module | Purpose |
|---|---|
| `tkinter`, `tkinter.ttk` | Windows, widgets and menus with Tk 9.1, on the desktop. `!Tcl` must have been seen. See [tkinter](../riscos/06-tkinter.md). |
| `tkinter.messagebox`, `tkinter.colorchooser`, `tkinter.filedialog`, `tkinter.simpledialog`, `tkinter.font`, `tkinter.scrolledtext`, `tkinter.dnd` | tkinter's dialogues and helpers. The message box, colour chooser and file dialogues are those of the desktop. |
| `turtle` | Turtle graphics on a Tk canvas |
| `turtledemo` | The turtle demonstrations: `python3 -m turtledemo`, or `!Turtle` |
| `idlelib` | IDLE, Python's shell and editor: `python3 -m idlelib`, or `!IDLE` |

## Modules that are not available

This build omits a few modules, or the C libraries that they need. Importing one raises `ModuleNotFoundError`. `dbm.gnu` and `dbm.ndbm` are present in `lib/python3.14` as Python files, but fail when they import their missing C part, so the error names that part.

| Module | Why | The error |
|---|---|---|
| `readline` | The readline library is not built | `No module named 'readline'` |
| `dbm.gnu`, `dbm.ndbm` | The gdbm and ndbm libraries are not built | `No module named '_gdbm'`, `No module named '_dbm'` |
| `test` | CPython's own test suite is not shipped | `No module named 'test'` |

`uuid` works, using its pure-Python code in place of the missing `_uuid` module.

A program can test for an optional module and carry on without it:

```python
try:
    import readline
except ModuleNotFoundError:
    readline = None
    print("no readline: lines are not kept")
```

## The ROSLIN module

These modules in the library are specific to ROSLIN:

| Module | Purpose |
|---|---|
| `gamepane` | Drawing in the game pane, in `!GamePane` or `!GraphTask`: see [The gamepane module](../riscos/04-gamepane.md) |
| `gamepad` | Game controllers: see [Game controllers](../riscos/04-gamepane.md#game-controllers) |
| `declaritive` | Desktop windows from a description: see [Declaritive windows](../riscos/07-declaritive.md) |
| `scene3d` | 3D scenes in a Declaritive window: see [Declaritive windows](../riscos/07-declaritive.md) |
| `roslinenv` | A project's own environment, as `*Python3 -m roslinenv`: see [Packages and pip](../guide/07-packages-and-projects.md#a-project-made-before) |

`tkinter` is a standard Python module, but on ROSLIN its Tk draws on the desktop. See [tkinter](../riscos/06-tkinter.md).

## See also

- [Modules and packages](../language/09-modules-and-packages.md)
- [Differences from standard Python](../appendix/03-differences.md)

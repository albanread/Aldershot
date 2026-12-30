# Differences from standard Python

`!Python3` contains CPython 3.14.8, built from the sources of that release. The language, the built-in functions and types, and the pure-Python standard library behave exactly as in any other build of CPython 3.14 for Linux. This appendix lists where this build differs from a typical Linux installation, and what that means for programs.

## How it is built

| Property | This build |
|---|---|
| Version | CPython 3.14.8 |
| Processors | `aarch64` and `x86_64`, 64-bit |
| C library | musl 1.2.6, a shared library |
| Compiler | Clang, through zig 0.15 |
| Linking | `bin/python3` over the shared library `lib/libpython3.14.so` |
| Extension modules | Loaded from files, as on any Linux. Most of the library's own are inside `libpython3.14.so`, but `_ctypes`, `_sqlite3`, `_bz2`, `_lzma`, `_zstd`, `_curses` and `_curses_panel` are in `lib-dynload` |
| Wheels that `pip` takes | `musllinux_1_2` and older, for this processor, and `any` |
| Global interpreter lock | Present. This is not the free-threaded build |
| Debug build | No |
| Documentation strings | Kept, so `help()` works |
| TLS and hashes | OpenSSL 3.6.4, built in |
| Compression | zlib 1.3.2, bzip2 1.0.8, liblzma 5.8.5 and Zstandard 1.5.7 |
| Database | SQLite 3.55.0 |
| Terminals | ncurses 6.6 |

## Modules that are missing

The build omits a few modules that need a C library ROSLIN does not have, and some directories of the library. [The module catalogue](../library/10-module-catalogue.md#modules-that-are-not-available) lists them with the errors they produce. In short:

- No `readline`.
- No `dbm.gnu` and no `dbm.ndbm`. `dbm.sqlite3` and `dbm.dumb` work.
- `pip` and `ensurepip` are included, but there is no `test` package.

## tkinter

`tkinter`, `turtle`, `idlelib` and `turtledemo` work. They use Tk 9.1 ported to ROSLIN's desktop, the same Tk as `!Tcl`'s `wish`. The Tcl and Tk scripts are those of `!Tcl`, so the Filer must have seen `!Tcl`. tkinter differs from tkinter on Linux in these ways:

- Windows are the desktop's, and `ttk` draws in the theme `roslin`, the desktop's controls.
- A window's menu is on the Menu button, and no menu bar is drawn.
- Mouse button 2 is Adjust and button 3 is Menu.
- `messagebox` and `colorchooser` are the desktop's error box and colour picker. `asksaveasfilename` is a save box and `askopenfilename` is a drop box.
- The clipboard is the desktop's and holds text only. The X selection stays in the program.
- Fonts are RISC OS's outline fonts.
- `send`, embedding with `use=` and `container=`, `wm_manage`, `wm_forget`, `tk print` and the system tray are not implemented, and there are no key releases apart from each press.

See [tkinter](../riscos/06-tkinter.md).

## Installing packages

`pip` installs into Home's `.roslin.Python`, never into `!Python3`. Packages with compiled code install from their `musllinux` wheels, or are built from their source by the SDK's compiler when they are written in C or C++. A Python project has its own environment, `.venv`, and names its packages in `requirements.txt`. See [Packages and pip](../guide/07-packages-and-projects.md), which also lists [what does not work](../guide/07-packages-and-projects.md#what-does-not-work).

## The prompt

- A task window sets `PYTHON_BASIC_REPL=1`, so the prompt is the plain one, not CPython's full-screen prompt.
- Without `readline` there is no history of lines, no completion with Tab, and no editing with the cursor keys. The terminal's own Backspace, Ctrl-U and Ctrl-W work.
- Escape interrupts, as Ctrl-C does on other systems.

[The prompt](../guide/03-the-prompt.md) describes it.

## The standard library's compiled files

The standard library in `!Python3` is compiled ahead of time to `.pyc` files that are never checked against their sources. If you change a source file of the standard library, Python continues to use the old compiled file. Delete the matching file in `__pycache__` after such a change. Your own modules are compiled and checked in the usual way.

## Locale and time zones

- musl has limited locale support. `locale.setlocale()` accepts named locales, but formatting of numbers, money and dates follows the C locale. The encoding of text, file names and standard streams is UTF-8 in every case.
- `zoneinfo` reads the system's time zone database. The build includes no `tzdata` package, so names such as `"Europe/London"` work only if the database is installed on the system or the package `tzdata` is installed (`*Pip install tzdata`).

## Trusted certificates

`ssl` finds the system's trusted certificates by itself. When Python starts, it sets the environment variable `SSL_CERT_FILE` to the system's certificate file, unless you have set that variable or `SSL_CERT_DIR`. `ssl.get_default_verify_paths()` shows the file.

## Differences that come from ROSLIN

| Topic | On ROSLIN |
|---|---|
| Platform | `sys.platform` is `'linux'` and `os.name` is `'posix'` |
| File names | Linux paths only. RISC OS names are not understood. A file's RISC OS type is its `,xxx` suffix or its extension. See [File names and file types](../riscos/02-file-names-and-types.md). |
| Case of names | Python compares file names exactly, by case, but RISC OS's own commands match them without regard to case |
| Modules | Must be named `NAME.py`, because a `,a73` suffix hides a module from `import` |
| System calls of RISC OS | No SWI interface. See [Python on ROSLIN](../riscos/01-python-on-roslin.md). |
| System variables | Not visible in `os.environ` |
| Graphics | Through the `gamepane` module, VDU codes, or a 3D scene in a Declaritive window |
| Interrupting | Escape raises `KeyboardInterrupt` |
| Closing the window | Sends `SIGHUP`. An editor's task window then sends `SIGKILL` after 0.5 s |
| Extra modules | ROSLIN's own: `gamepane`, `gamepad`, `declaritive` and `scene3d` |

## Differences from other Pythons for RISC OS

Python has been ported to RISC OS itself in the past. Those ports ran directly on RISC OS and offered a `swi` module for calling SWIs. ROSLIN's Python is a Linux program and has no such module, so programs that call `swi.swi()` do not run unchanged. The file type for Python 3 programs is the same, &A73.

The `gamepane` module follows the calls of the game pane module of BOX, a sister project of ROSLIN, so that programs written for one run on the other. On ROSLIN the calls for sprites, tiles, scenes, per-line colours and sound do nothing or are absent, and the pointer is not available.

## See also

- [The module catalogue](../library/10-module-catalogue.md)
- [Python on ROSLIN](../riscos/01-python-on-roslin.md)
- [Limits](02-limits.md)

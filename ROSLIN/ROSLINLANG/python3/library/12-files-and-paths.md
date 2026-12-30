# Files and paths

This chapter describes the modules through which a program reads and writes files and works with their names and directories: file objects and `io`, `os.path`, `pathlib`, `shutil`, `glob` and `tempfile`. The `os` module has its own chapter, [The os module](13-os-module.md). Every path in these modules is a Linux path. [File names and file types](../riscos/02-file-names-and-types.md) explains how Linux paths relate to RISC OS names and file types.

## File objects

The built-in [open](01-built-in-functions.md#open) returns a file object. A file opened in text mode is an `io.TextIOWrapper`. A file opened in binary mode is an `io.BufferedReader`, `io.BufferedWriter` or `io.BufferedRandom`, or an `io.FileIO` when it has no buffer.

#### file.read

```python
file.read(size=-1)
```

Reads up to `size` characters (text mode) or bytes (binary mode), or everything to the end when `size` is negative. Returns an empty string or `b""` at the end of the file.

```python
with open("/home/notes.txt", encoding="utf-8") as f:
    text = f.read()
```

#### file.readline

```python
file.readline(size=-1)
```

Reads one line, with its line end, or an empty string at the end of the file.

```python
with open("/home/notes.txt") as f:
    first = f.readline().rstrip("\n")
```

#### file.readlines

```python
file.readlines(hint=-1)
```

Reads the remaining lines into a list. A file object is itself an iterator of lines, so `for line in f:` is usually better.

#### file.write

```python
file.write(data)
```

Writes a string (text mode) or bytes-like object (binary mode), and returns the number of characters or bytes written. It adds no line end.

```python
with open("/home/out.txt", "w") as f:
    f.write("line one\n")
```

#### file.writelines

```python
file.writelines(lines)
```

Writes each string of an iterable in turn. It adds no line ends.

#### file.seek

```python
file.seek(offset, whence=0)
```

Moves the file's position. `whence` is 0 (from the start), 1 (from the current position) or 2 (from the end). In text mode, only offsets returned by `tell()` and seeks to the start or end are allowed. Returns the new position.

```python
with open("/home/data.bin", "rb") as f:
    f.seek(-4, 2)
    last_word = f.read(4)
```

#### file.tell

```python
file.tell()
```

Returns the current position.

#### file.truncate

```python
file.truncate(size=None)
```

Truncates the file to `size` bytes, or to the current position.

#### file.flush

```python
file.flush()
```

Writes any buffered data to the file.

#### file.close

```python
file.close()
```

Flushes and closes the file. A `with` statement closes it for you. Using a closed file raises `ValueError: I/O operation on closed file`.

#### file.fileno

```python
file.fileno()
```

Returns the file's Linux file descriptor, an integer.

#### file.isatty

```python
file.isatty()
```

Returns `True` if the file is a terminal, as standard input is in a task window.

```python
import sys
print(sys.stdin.isatty())    # True in a task window, False under GraphTask
```

### File object attributes

| Attribute | Meaning |
|---|---|
| `name` | The path or descriptor given to `open()` |
| `mode` | The mode given |
| `closed` | Whether the file is closed |
| `encoding`, `errors`, `newlines` | Text mode: the encoding, error handler, and the line ends seen |
| `buffer` | Text mode: the binary file under it |

### io

The `io` module defines the file classes, and two in-memory files:

#### io.StringIO

```python
io.StringIO(initial_value="", newline="\n")
```

A text file held in memory. `getvalue()` returns its whole contents.

```python
import io
buf = io.StringIO()
print("hello", file=buf)
print(repr(buf.getvalue()))    # 'hello\n'
```

#### io.BytesIO

```python
io.BytesIO(initial_bytes=b"")
```

A binary file held in memory. `getvalue()` returns its contents as `bytes`, and `getbuffer()` returns a view of them.

```python
import io, struct
f = io.BytesIO(struct.pack("<2I", 1, 2))
print(struct.unpack("<I", f.read(4)))    # (1,)
```

#### io.IOBase

```python
io.IOBase
```

The base class of every file object. It provides `close()`, `closed`, `fileno()`, `flush()`, `isatty()`, `readable()`, `writable()`, `seekable()`, `readline()`, `readlines()`, `writelines()`, `seek()` and `tell()`, and iteration over lines.

```python
import io
print(isinstance(open(__file__), io.IOBase))    # True
```

#### io.RawIOBase

```python
io.RawIOBase
```

The base class of unbuffered binary files, whose `read()` and `write()` call the system directly.

#### io.FileIO

```python
io.FileIO(name, mode='r', closefd=True, opener=None)
```

An unbuffered binary file on a Linux file or descriptor. `open()` with `buffering=0` returns one.

```python
f = open("/home/data,ffd", "rb", buffering=0)
print(type(f).__name__)    # FileIO
```

#### io.BufferedIOBase

```python
io.BufferedIOBase
```

The base class of buffered binary files. It adds `read1()`, `readinto()` and `detach()`.

#### io.BufferedReader

```python
io.BufferedReader(raw, buffer_size=io.DEFAULT_BUFFER_SIZE)
```

A buffered binary file for reading, made over a raw file. `open()` in mode `"rb"` returns one. `peek()` returns bytes without consuming them.

```python
with open("/home/data,ffd", "rb") as f:
    print(type(f).__name__, f.peek(4)[:4])
```

#### io.BufferedWriter

```python
io.BufferedWriter(raw, buffer_size=io.DEFAULT_BUFFER_SIZE)
```

A buffered binary file for writing. `open()` in mode `"wb"` or `"ab"` returns one.

#### io.BufferedRandom

```python
io.BufferedRandom(raw, buffer_size=io.DEFAULT_BUFFER_SIZE)
```

A buffered binary file for reading, writing and seeking. `open()` in mode `"r+b"` returns one.

#### io.BufferedRWPair

```python
io.BufferedRWPair(reader, writer, buffer_size=io.DEFAULT_BUFFER_SIZE, /)
```

A buffered binary stream made of two raw streams, one read from and one written to, such as the two ends of a pipe.

#### io.TextIOBase

```python
io.TextIOBase
```

The base class of text files. It adds `encoding`, `errors`, `newlines` and `detach()`.

#### io.TextIOWrapper

```python
io.TextIOWrapper(buffer, encoding=None, errors=None, newline=None, line_buffering=False, write_through=False)
```

A text file over a buffered binary file, which decodes and encodes text. `open()` in a text mode returns one, and `sys.stdout` is one. `reconfigure()` changes its encoding, errors, newline handling or buffering.

```python
import io, sys
print(isinstance(sys.stdout, io.TextIOWrapper))    # True
```

#### io.IncrementalNewlineDecoder

```python
io.IncrementalNewlineDecoder(decoder, translate, errors='strict')
```

A decoder that converts `\r\n` and `\r` to `\n` as text arrives in pieces. Text files use it for universal newlines.

#### io.open_code

```python
io.open_code(path)
```

Opens a file of Python code for reading in binary mode, as the import system does. Audit hooks can watch these calls.

```python
import io
with io.open_code(__file__) as f:
    print(f.read(1))
```

#### io.text_encoding

```python
io.text_encoding(encoding, stacklevel=2, /)
```

Returns `encoding` if it is not `None`, and otherwise the default text encoding, `"utf-8"` in UTF-8 mode or `"locale"`. A function that passes its encoding on to `open()` uses it.

```python
import io
print(io.text_encoding(None))
```

#### io.DEFAULT_BUFFER_SIZE

```python
io.DEFAULT_BUFFER_SIZE
```

The buffer size that buffered files use when none is given, which is 131072 bytes in this version.

```python
import io
print(io.DEFAULT_BUFFER_SIZE)
```

#### io.UnsupportedOperation

```python
io.UnsupportedOperation
```

The exception raised when a file does not support an operation, such as writing to a file opened for reading. It derives from both `OSError` and `ValueError`.

```python
import io
try:
    open(__file__).write("x")
except io.UnsupportedOperation as e:
    print(e)    # not writable
```

#### io.SEEK_SET

```python
io.SEEK_SET
io.SEEK_CUR
io.SEEK_END
```

The values 0, 1 and 2 for the `whence` argument of `seek()`: from the start, from the current position, and from the end. `os.SEEK_SET`, `os.SEEK_CUR` and `os.SEEK_END` are the same.

```python
import io
with open(__file__, "rb") as f:
    print(f.seek(0, io.SEEK_END))    # the size of the file
```

#### io.Reader

```python
io.Reader
```

A protocol for type hints that matches any object with a `read(size)` method.

#### io.Writer

```python
io.Writer
```

A protocol for type hints that matches any object with a `write(data)` method.

## os.path

The `os.path` module works on paths as strings. On ROSLIN it is the Linux version, `posixpath`.

#### os.path.join

```python
os.path.join(path, *paths)
```

Joins path components with `/`. A component that starts with `/` discards those before it.

```python
import os.path
print(os.path.join("/home", "Projects", "game.py"))    # /home/Projects/game.py
```

#### os.path.split

```python
os.path.split(path)
```

Splits a path into `(head, tail)`, the directory and the last component.

```python
import os.path
print(os.path.split("/home/notes.txt"))    # ('/home', 'notes.txt')
```

#### os.path.basename

```python
os.path.basename(path)
```

Returns the last component of a path, the leaf name.

#### os.path.dirname

```python
os.path.dirname(path)
```

Returns the directory part of a path.

#### os.path.splitext

```python
os.path.splitext(path)
```

Splits a path into `(root, ext)`, where `ext` is the extension from the last dot of the leaf, or empty. It does not recognise RISC OS type suffixes, so `splitext("game,a73")` is `('game,a73', '')`.

```python
import os.path
print(os.path.splitext("/home/notes.backup.txt"))    # ('/home/notes.backup', '.txt')
```

#### os.path.exists

```python
os.path.exists(path)
```

Returns `True` if the path names an existing file or directory.

#### os.path.lexists

```python
os.path.lexists(path)
```

Works as `exists()`, but also returns `True` for a broken symbolic link.

#### os.path.isfile

```python
os.path.isfile(path)
```

Returns `True` for an existing regular file.

#### os.path.isdir

```python
os.path.isdir(path)
```

Returns `True` for an existing directory. An application directory such as `!Python3` is a directory to Linux.

#### os.path.islink

```python
os.path.islink(path)
```

Returns `True` for a symbolic link.

#### os.path.ismount

```python
os.path.ismount(path)
```

Returns `True` for a mount point.

#### os.path.isabs

```python
os.path.isabs(path)
```

Returns `True` for a path that starts with `/`.

#### os.path.abspath

```python
os.path.abspath(path)
```

Returns the absolute form of a path, joined to the current directory and normalised.

#### os.path.realpath

```python
os.path.realpath(path, *, strict=False)
```

Returns the absolute path with every symbolic link resolved.

#### os.path.relpath

```python
os.path.relpath(path, start=os.curdir)
```

Returns a relative path from `start` to `path`.

#### os.path.normpath

```python
os.path.normpath(path)
```

Normalises a path by removing doubled slashes, `.` components, and `..` components with the one before.

```python
import os.path
print(os.path.normpath("/home//a/./b/../c"))    # /home/a/c
```

#### os.path.expanduser

```python
os.path.expanduser(path)
```

Replaces a leading `~` with the home directory.

```python
import os.path
print(os.path.expanduser("~/Documents"))
```

#### os.path.expandvars

```python
os.path.expandvars(path)
```

Replaces `$name` and `${name}` with environment variables. It does not expand RISC OS `<name>` variables.

#### os.path.getsize

```python
os.path.getsize(path)
```

Returns a file's size in bytes.

#### os.path.getmtime

```python
os.path.getmtime(path)
```

Returns a file's modification time, in seconds since 1970. `getatime()` and `getctime()` return the access and status-change times.

#### os.path.samefile

```python
os.path.samefile(path1, path2)
```

Returns `True` if both paths name the same file.

#### os.path.commonpath

```python
os.path.commonpath(paths)
```

Returns the longest path that every path in the sequence starts with.

#### os.path.commonprefix

```python
os.path.commonprefix(list)
```

Returns the longest string prefix of the paths, character by character, which may not be a whole path.

#### os.path.splitroot

```python
os.path.splitroot(path)
```

Splits a path into `(drive, root, tail)`. On Linux the drive is always empty.

#### os.path.normcase

```python
os.path.normcase(path)
```

Returns the path unchanged on Linux. On Windows it would convert the path to lower case, but ROSLIN's file names are compared exactly, by case.

```python
import os.path
print(os.path.normcase("/Home/A"))    # /Home/A
```

#### os.path.splitdrive

```python
os.path.splitdrive(path)
```

Returns `('', path)` on Linux, which has no drive letters.

```python
import os.path
print(os.path.splitdrive("/home/a"))    # ('', '/home/a')
```

#### os.path.splitroot

```python
os.path.splitroot(path)
```

Splits a path into a drive, which is always empty on Linux, a root of `''`, `'/'` or `'//'`, and the rest.

```python
import os.path
print(os.path.splitroot("/home/a"))    # ('', '/', 'home/a')
```

#### os.path.getatime

```python
os.path.getatime(path)
```

Returns the time of last access to a file, in seconds since the epoch.

```python
import os.path
print(os.path.getatime("/home"))
```

#### os.path.getctime

```python
os.path.getctime(path)
```

Returns the time at which a file's status, such as its permissions or name, last changed, in seconds since the epoch.

```python
import os.path
print(os.path.getctime("/home"))
```

#### os.path.samestat

```python
os.path.samestat(stat1, stat2)
```

Returns `True` if two `os.stat()` results describe the same file.

```python
import os, os.path
print(os.path.samestat(os.stat("/home"), os.stat("/home/.")))    # True
```

#### os.path.sameopenfile

```python
os.path.sameopenfile(fp1, fp2)
```

Returns `True` if two open file descriptors refer to the same file.

#### os.path.isjunction

```python
os.path.isjunction(path)
```

Returns `False` on Linux. A junction is a kind of Windows directory link.

#### os.path.isdevdrive

```python
os.path.isdevdrive(path)
```

Returns `False` on Linux. A Dev Drive is a kind of Windows volume.

#### os.path.supports_unicode_filenames

```python
os.path.supports_unicode_filenames
```

`False` on Linux, where file names are bytes. Python encodes and decodes them as UTF-8, with the `surrogateescape` error handler.

#### os.path.ALLOW_MISSING

```python
os.path.ALLOW_MISSING
```

A value for the `strict` argument of `os.path.realpath()`. With it, names that do not exist are allowed, but other errors raise `OSError`.

```python
import os.path
print(os.path.realpath("/home/none", strict=os.path.ALLOW_MISSING))
```

## pathlib

The `pathlib` module represents paths as objects, with methods for the common operations. Many programs find it clearer than `os.path`.

#### pathlib.Path

```python
pathlib.Path(*pathsegments)
```

Creates a path object. On ROSLIN it is a `PosixPath`. The `/` operator joins paths.

```python
from pathlib import Path

home = Path.home()
script = home / "Projects" / "game.py"
print(script.name, script.stem, script.suffix, script.parent)
# game.py game .py /home/Projects  (with /home as the home directory)

for p in sorted(home.glob("*.py")):
    print(p.name, p.stat().st_size)

notes = home / "notes.txt"
notes.write_text("first line\n", encoding="utf-8")
print(notes.read_text(encoding="utf-8"))
```

The most used attributes and methods are these:

| Attribute or method | Result |
|---|---|
| `name`, `stem`, `suffix`, `suffixes` | The leaf, the leaf without its extension, the extension, all the extensions |
| `parent`, `parents` | The directory, and every ancestor |
| `parts` | The components, as a tuple |
| `with_name(name)`, `with_suffix(suffix)`, `with_stem(stem)` | A path with that part replaced |
| `joinpath(*parts)`, `/` | A path with components added |
| `exists()`, `is_file()`, `is_dir()`, `is_symlink()` | Tests |
| `stat()`, `lstat()` | `os.stat()` of the path |
| `open(mode="r", ...)` | Opens the file, as `open()` does |
| `read_text(encoding=None)`, `write_text(data, encoding=None)` | Reads or writes the whole file as text |
| `read_bytes()`, `write_bytes(data)` | Reads or writes the whole file as bytes |
| `iterdir()` | The paths in a directory |
| `glob(pattern)`, `rglob(pattern)` | The paths that match a pattern, here or in the whole tree |
| `walk()` | Walks the tree, as `os.walk()` does |
| `mkdir(mode=0o777, parents=False, exist_ok=False)` | Creates the directory |
| `touch(exist_ok=True)` | Creates the file, or updates its time |
| `unlink(missing_ok=False)`, `rmdir()` | Deletes the file or empty directory |
| `rename(target)`, `replace(target)` | Renames |
| `copy(target)`, `copy_into(dir)`, `move(target)`, `move_into(dir)` | Copies or moves the file or tree |
| `resolve()`, `absolute()` | The absolute path, with or without links resolved |
| `relative_to(other)`, `is_relative_to(other)` | The path relative to another |
| `expanduser()` | The path with `~` expanded |
| `match(pattern)`, `full_match(pattern)` | Whether the path matches a pattern |
| `Path.home()`, `Path.cwd()` | The home and current directories |

`suffix` recognises only extensions after a dot. For a RISC OS type suffix, split the name at its last comma, as [File names and file types](../riscos/02-file-names-and-types.md#reading-a-files-type) shows.

#### pathlib.PurePath

```python
pathlib.PurePath(*pathsegments)
```

A path that is only text. It has the parts and the operators of `Path`, but no methods that access the file system. On ROSLIN it creates a `PurePosixPath`.

```python
from pathlib import PurePath
print(PurePath("/home/a/b.py").suffix)    # .py
```

#### pathlib.PurePosixPath

```python
pathlib.PurePosixPath(*pathsegments)
```

A pure path with Linux's rules.

```python
from pathlib import PurePosixPath
print(PurePosixPath("a") / "b")    # a/b
```

#### pathlib.PureWindowsPath

```python
pathlib.PureWindowsPath(*pathsegments)
```

A pure path with Windows's rules, for handling Windows names as text on ROSLIN.

```python
from pathlib import PureWindowsPath
print(PureWindowsPath("C:/a/b").drive)    # C:
```

#### pathlib.PosixPath

```python
pathlib.PosixPath(*pathsegments)
```

A concrete path with Linux's rules. `Path()` creates one on ROSLIN.

```python
from pathlib import Path, PosixPath
print(type(Path("/home")) is PosixPath)    # True
```

#### pathlib.WindowsPath

```python
pathlib.WindowsPath(*pathsegments)
```

A concrete Windows path. It cannot be created on ROSLIN, where it raises `UnsupportedOperation`.

#### pathlib.UnsupportedOperation

```python
pathlib.UnsupportedOperation
```

The exception raised when a path operation is not supported, such as creating a `WindowsPath` on Linux. It derives from `NotImplementedError`.

## shutil

The `shutil` module copies, moves and removes files and whole trees.

#### shutil.copy

```python
shutil.copy(src, dst, *, follow_symlinks=True)
```

Copies a file's data and permission bits to `dst`, a file or a directory. Returns the path of the copy. To keep the file's RISC OS type, keep its `,xxx` suffix in the destination name. Copying into a directory keeps the name.

```python
import shutil
shutil.copy("/home/game,a73", "/home/Backup/")
```

#### shutil.copy2

```python
shutil.copy2(src, dst, *, follow_symlinks=True)
```

Works as `copy()`, but also copies the modification time and the extended attributes, and therefore the RISC OS date stamp and access attributes.

#### shutil.copyfile

```python
shutil.copyfile(src, dst, *, follow_symlinks=True)
```

Copies only a file's data, to a file name.

#### shutil.copytree

```python
shutil.copytree(src, dst, symlinks=False, ignore=None, copy_function=shutil.copy2, ignore_dangling_symlinks=False, dirs_exist_ok=False)
```

Copies a directory and everything in it. `ignore` can be `shutil.ignore_patterns("*.pyc", "__pycache__")`.

```python
import shutil
shutil.copytree("/home/Projects/game", "/home/Backup/game",
                ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
```

#### shutil.move

```python
shutil.move(src, dst, copy_function=shutil.copy2)
```

Moves a file or directory, by renaming it or, across file systems, by copying and deleting.

#### shutil.rmtree

```python
shutil.rmtree(path, ignore_errors=False, onerror=None, *, onexc=None, dir_fd=None)
```

Deletes a directory and everything in it. This cannot be undone.

#### shutil.which

```python
shutil.which(cmd, mode=os.F_OK | os.X_OK, path=None)
```

Returns the path of a Linux program found on `PATH`, or `None`.

```python
import shutil
print(shutil.which("pip"))    # the path of pip
```

#### shutil.disk_usage

```python
shutil.disk_usage(path)
```

Returns the total, used and free space of the disc that contains the path, in bytes.

```python
import shutil
total, used, free = shutil.disk_usage("/home")
print(f"{free / 2**30:.1f} GiB free")
```

#### shutil.make_archive

```python
shutil.make_archive(base_name, format, root_dir=None, base_dir=None)
```

Creates an archive of a directory. `format` is `"zip"`, `"tar"` or `"gztar"`. `"bztar"`, `"xztar"` and `"zstdtar"` are not available, because their libraries are not built. Returns the archive's path.

```python
import shutil
shutil.make_archive("/home/game-backup", "zip", "/home/Projects/game")
```

#### shutil.unpack_archive

```python
shutil.unpack_archive(filename, extract_dir=None, format=None, *, filter=None)
```

Unpacks an archive. `filter="data"` refuses members that would be written outside `extract_dir`, and is the safe choice for archives from elsewhere.

#### shutil.get_terminal_size

```python
shutil.get_terminal_size(fallback=(80, 24))
```

Returns the terminal's size as `(columns, lines)`. It reads `COLUMNS` and `LINES` from the environment first, then asks the terminal, and returns `fallback` if neither gives an answer. In a task window that an editor shows, `COLUMNS` and `LINES` are 80 and 25.

```python
import shutil
print(shutil.get_terminal_size().columns)
```

#### shutil.copyfileobj

```python
shutil.copyfileobj(fsrc, fdst[, length])
```

Copies the contents of one open file object to another, in pieces of `length` bytes.

```python
import shutil, sys
with open("/home/notes.txt", "rb") as f:
    shutil.copyfileobj(f, sys.stdout.buffer)
```

#### shutil.copymode

```python
shutil.copymode(src, dst, *, follow_symlinks=True)
```

Copies the permission bits of `src` to `dst`. On ROSLIN this also copies whether the file shows as locked.

#### shutil.copystat

```python
shutil.copystat(src, dst, *, follow_symlinks=True)
```

Copies the permission bits, the access and modification times, and the extended attributes of `src` to `dst`. The extended attributes include ROSLIN's `user.riscos.attr`.

#### shutil.chown

```python
shutil.chown(path, user=None, group=None, *, dir_fd=None, follow_symlinks=True)
```

Changes the owner or the group of a file, given by name or number.

#### shutil.ignore_patterns

```python
shutil.ignore_patterns(*patterns)
```

Returns a function for the `ignore` argument of `copytree()` that omits the names matching any of the wildcard patterns.

```python
import shutil
shutil.copytree("/home/Projects/game", "/home/Backup/game", ignore=shutil.ignore_patterns("__pycache__", "*.o"))
```

#### shutil.get_archive_formats

```python
shutil.get_archive_formats()
```

Returns a list of `(name, description)` pairs for the formats that `make_archive()` can write. In this build they are `zip`, `tar` and `gztar`.

```python
import shutil
print([n for n, d in shutil.get_archive_formats()])
```

#### shutil.get_unpack_formats

```python
shutil.get_unpack_formats()
```

Returns a list of `(name, extensions, description)` for the formats that `unpack_archive()` can read.

```python
import shutil
print([n for n, e, d in shutil.get_unpack_formats()])
```

#### shutil.register_archive_format

```python
shutil.register_archive_format(name, function, extra_args=None, description='')
```

Adds a format to `make_archive()`, written by `function`.

#### shutil.unregister_archive_format

```python
shutil.unregister_archive_format(name)
```

Removes an archive format.

#### shutil.register_unpack_format

```python
shutil.register_unpack_format(name, extensions, function, extra_args=None, description='')
```

Adds a format to `unpack_archive()`, for files whose names end in one of `extensions`.

#### shutil.unregister_unpack_format

```python
shutil.unregister_unpack_format(name)
```

Removes an unpack format.

#### shutil.Error

```python
shutil.Error
```

The exception that `copytree()` raises after copying, with a list of the files it could not copy. It derives from `OSError`.

#### shutil.SameFileError

```python
shutil.SameFileError
```

The exception that `copyfile()` raises when the source and the destination are the same file. It derives from `shutil.Error`.

```python
import shutil
try:
    shutil.copyfile("/home/a.txt", "/home/a.txt")
except shutil.SameFileError:
    print("same file")
```

#### shutil.SpecialFileError

```python
shutil.SpecialFileError
```

The exception raised when a copy meets a special file, such as a named pipe, that it cannot copy.

## glob

#### glob.glob

```python
glob.glob(pathname, *, root_dir=None, dir_fd=None, recursive=False, include_hidden=False)
```

Returns a list of the paths that match a pattern with Linux wildcards: `*` for any run of characters, `?` for one, and `[abc]` for one of a set. With `recursive=True`, `**` matches any number of directories. Names that start with a dot match only when `include_hidden` is true.

```python
import glob
print(glob.glob("/home/Projects/*.py"))
print(glob.glob("/home/**/*,a73", recursive=True))    # every file with the Python type suffix
```

RISC OS wildcards, `*` and `#`, are not used here, so `#` is an ordinary character.

#### glob.iglob

```python
glob.iglob(pathname, *, recursive=False)
```

Works as `glob()`, but returns an iterator.

#### glob.escape

```python
glob.escape(pathname)
```

Returns the path with its wildcard characters escaped, so that it matches only itself.

#### glob.translate

```python
glob.translate(pathname, *, recursive=False, include_hidden=False, seps=None)
```

Returns the text of a regular expression that matches the same paths as the wildcard pattern `pathname`, for use with the `re` module.

```python
import glob, re
rx = re.compile(glob.translate("*.py"))
print(bool(rx.match("game.py")))    # True
```

## tempfile

#### tempfile.TemporaryDirectory

```python
tempfile.TemporaryDirectory(suffix=None, prefix=None, dir=None, ignore_cleanup_errors=False, *, delete=True)
```

Creates a directory in `/tmp` that is deleted, with everything in it, when the `with` statement ends.

```python
import tempfile, os
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "work.txt")
    with open(path, "w") as f:
        f.write("scratch")
```

#### tempfile.NamedTemporaryFile

```python
tempfile.NamedTemporaryFile(mode="w+b", delete=True, suffix=None, prefix=None, dir=None, ...)
```

Creates and opens a named temporary file, which is deleted when it is closed unless `delete=False`.

#### tempfile.TemporaryFile

```python
tempfile.TemporaryFile(mode="w+b", ...)
```

Creates and opens a temporary file with no name in the file system.

#### tempfile.mkstemp

```python
tempfile.mkstemp(suffix=None, prefix=None, dir=None, text=False)
```

Creates a temporary file safely and returns `(descriptor, path)`. The program must delete it.

#### tempfile.mkdtemp

```python
tempfile.mkdtemp(suffix=None, prefix=None, dir=None)
```

Creates a temporary directory and returns its path. The program must delete it.

#### tempfile.gettempdir

```python
tempfile.gettempdir()
```

Returns the directory used for temporary files, which is `TMPDIR` from the environment if set, and otherwise `/tmp`.

#### tempfile.SpooledTemporaryFile

```python
tempfile.SpooledTemporaryFile(max_size=0, mode='w+b', buffering=-1, encoding=None, newline=None, suffix=None, prefix=None, dir=None, *, errors=None)
```

A temporary file that is kept in memory until it grows beyond `max_size` bytes, or until `fileno()` is called, and is then moved to a real file.

```python
import tempfile
with tempfile.SpooledTemporaryFile(max_size=1024) as f:
    f.write(b"small")
    f.seek(0)
    print(f.read())    # b'small'
```

#### tempfile.mktemp

```python
tempfile.mktemp(suffix='', prefix='tmp', dir=None)
```

Returns a name for a temporary file without creating the file. Another program can take the name before you use it, so use `mkstemp()` or `NamedTemporaryFile()` instead.

#### tempfile.gettempprefix

```python
tempfile.gettempprefix()
```

Returns the prefix of the names of temporary files, `'tmp'`. `gettempprefixb()` returns it as bytes.

```python
import tempfile
print(tempfile.gettempprefix())    # tmp
```

#### tempfile.gettempprefixb

```python
tempfile.gettempprefixb()
```

Returns `b'tmp'`, the prefix as bytes.

#### tempfile.gettempdirb

```python
tempfile.gettempdirb()
```

Works as `gettempdir()`, but returns bytes.

```python
import tempfile
print(tempfile.gettempdirb())
```

#### tempfile.tempdir

```python
tempfile.tempdir
```

When set to a directory, this is where the module creates temporary files, in place of the one it chooses from `TMPDIR`, `TEMP` and `TMP`, or `/tmp`. It is `None` until `gettempdir()` first runs.

```python
import tempfile
tempfile.tempdir = "/home/scratch"
```

#### tempfile.TMP_MAX

```python
tempfile.TMP_MAX
```

The number of names that the functions try before they give up creating a new file.

```python
import tempfile
print(tempfile.TMP_MAX)
```

## See also

- [The os module](13-os-module.md)
- [File names and file types](../riscos/02-file-names-and-types.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)
- [Built-in functions: open](01-built-in-functions.md#open)

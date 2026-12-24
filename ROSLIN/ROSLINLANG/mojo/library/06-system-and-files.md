# System, time and files

A Mojo program on ROSLIN is an ordinary 64-bit Linux process, so the standard library's modules for the operating system work in it as they would in any Linux program. This chapter covers them: the command line and exit status, the environment, files and paths by their Linux names, time, random numbers, and testing.

Two sets of tools give access to the same facilities. The standard library works in Linux terms: Linux paths such as `/roslin/Home/Notes`, environment variables, and nanoseconds. The riscos package works in RISC OS terms: RISC OS file names such as `<Choices$Write>.MyApp.Notes`, system variables, centiseconds, and file types. A program for the desktop usually needs the riscos package's [files](../riscos/03-files.md) and [system](../riscos/04-system.md) modules. This chapter's tools suit programs that run as commands, and data that is not the user's documents.

## std.sys

### argv

```
from std.sys import argv
argv() -> Span[StaticString]
```

The program's command-line arguments. `argv()[0]` is the program's own path, and the rest are its arguments, split as the shell or RISC OS's command line split them.

```mojo
from std.sys import argv


def main():
    var args = argv()
    print("program:", args[0])
    for i in range(1, len(args)):
        print("argument", i, "is", args[i])
```

[`riscos.system.args`](../riscos/04-system.md#args) returns the command line split in the RISC OS way, from OS_GetEnv.

See also: [exit](#exit).

### exit

```
from std.sys import exit
exit()
exit(code)
```

Ends the program immediately with an exit status, 0 if none is given. [`riscos.system.exit`](../riscos/04-system.md#exit) does the same through OS_Exit.

See also: [argv](#argv).

### stdout and stderr

```
from std.sys import stdout, stderr
print(..., file=stderr)
```

The program's standard output and standard error. A task window shows both. !Code's Output tab also shows both, and treats `file:line: error:` lines in either as problems.

### Information about the machine

| Function in `std.sys` | Returns |
|---|---|
| `num_logical_cores()` | The number of processors the system has, counting each hardware thread |
| `num_physical_cores()` | The number of physical processor cores |
| `size_of[T]()`, `align_of[T]()` | A type's size and alignment, at compile time |
| `CompilationTarget.is_linux()` and the rest | The target, at compile time. See [compile-time queries](../language/11-compile-time-programming.md#compile-time-queries) |

## std.os

`std.os` contains the operating system's calls on files, directories and the environment. Paths are Linux paths.

### getenv

```
getenv(name: String, default: String = "") -> String
```

An environment variable's value, or the default if it is not set. Environment variables belong to Linux, and are not RISC OS system variables. For `<Obey$Dir>` or `Wimp$ScrapDir`, use [`riscos.system.read_var`](../riscos/04-system.md#read_var).

See also: [setenv](#setenv).

### setenv

```
setenv(name: String, value: String, overwrite: Bool = True) -> Bool
```

Sets an environment variable for this process and the programs it starts. It returns whether it succeeded.

See also: [getenv](#getenv), [unsetenv](#unsetenv).

### unsetenv

```
unsetenv(name: String) -> Bool
```

Removes an environment variable.

See also: [setenv](#setenv), [listdir](#listdir).

### listdir

```
listdir(path) raises -> List[String]
```

The names in a directory. [`riscos.files.read_dir`](../riscos/03-files.md#read_dir) returns the same names with each object's RISC OS file type.

See also: [unsetenv](#unsetenv), [mkdir](#mkdir).

### mkdir

```
mkdir(path, mode: Int = 0o777) raises
```

Creates a directory.

See also: [listdir](#listdir), [makedirs](#makedirs).

### makedirs

```
makedirs(path, mode: Int = 0o777, exist_ok: Bool = False) raises
```

Creates a directory and any directories above it that are missing.

See also: [mkdir](#mkdir), [remove](#remove).

### remove

```
remove(path) raises
```

Deletes a file. `unlink(path)` is the same.

See also: [makedirs](#makedirs), [rmdir](#rmdir).

### rmdir

```
rmdir(path) raises
```

Deletes an empty directory. `removedirs(path)` also deletes the empty directories above it.

See also: [remove](#remove), [chdir](#chdir).

### chdir

```
chdir(path) raises
```

Changes the current directory.

See also: [rmdir](#rmdir), [getuid](#getuid).

### getuid

```
getuid() -> Int
```

The user id of the process.

See also: [chdir](#chdir), [isatty](#isatty).

### isatty

```
isatty(fd: Int) -> Bool
```

Whether a file descriptor is a terminal.

See also: [getuid](#getuid), [abort](#abort).

### abort

```
abort()
abort(message)
```

Stops the program immediately, without unwinding. Use it only for a condition that should never happen.

```mojo
from std.os import getenv, listdir, makedirs
from std.os.path import exists, join


def main() raises:
    var home = getenv("HOME", "/tmp")
    var dir = join(home, "mojo-demo")
    makedirs(dir, exist_ok=True)
    print(exists(dir), len(listdir(dir)))
```

See also: [isatty](#isatty).

## std.os.path

| Function | Returns |
|---|---|
| `exists(path)` | Whether an object of that name exists |
| `lexists(path)` | The same, counting a broken symbolic link |
| `isfile(path)`, `isdir(path)`, `islink(path)` | What it is |
| `getsize(path)` | A file's size in bytes. Raises if it does not exist |
| `is_absolute(path)` | Whether the path starts at `/` |
| `join(path, *more)` | Paths joined with `/` |
| `split(path)` | The directory and the last part, as a tuple |
| `dirname(path)`, `basename(path)` | The directory part, and the last part |
| `split_extension(path)` | The path without its extension, and the extension |
| `expanduser(path)` | The path with a leading `~` replaced by the home directory |
| `expandvars(path)` | The path with `$NAME` and `${NAME}` replaced by environment variables |
| `realpath(path)` | The absolute path, with symbolic links resolved |

A Linux file name on ROSLIN may end with a RISC OS file type suffix, such as `,fff` for Text or `,a6e` for Mojo. The standard library treats the suffix as part of the name, so `Notes,fff` is a different file from `Notes`. ROSLIN's own file calls, which the riscos package uses, look for the suffix and return the type. See [RISC OS names and Linux paths](../riscos/03-files.md#risc-os-names-and-linux-paths).

## std.pathlib

### Path

```
from std.pathlib import Path, cwd
Path(string)
cwd() raises -> Path
```

A path as an object, with methods for common tasks.

| Method | Gives or does |
|---|---|
| `p / "name"`, `p.joinpath(...)` | A path with parts added |
| `p.exists()`, `p.is_file()`, `p.is_dir()` | Tests |
| `p.read_text()`, `p.read_bytes()` | The whole file. Raises if it cannot be read |
| `p.write_text(text)`, `p.write_bytes(bytes)` | Writes the whole file |
| `p.listdir()` | The paths in a directory |
| `p.name()`, `p.suffix()`, `p.parts()` | The last part, its extension, and every part |
| `p.stat()`, `p.lstat()` | The file's details |
| `p.expanduser()`, `Path.home()` | The path with `~` expanded, and the home directory |

```mojo
from std.pathlib import Path


def main() raises:
    var p = Path("/tmp") / "pathlib-demo.txt"
    p.write_text("written with pathlib\n")
    print(p.exists(), p.read_text())
```

## Files

### FileHandle

```
var f = open(path, mode)
```

An open file, from [`open`](01-built-in-functions.md#open). It is closed when the handle's lifetime ends, or by `close()`.

| Method | Effect |
|---|---|
| `f.read(size=-1) raises -> String` | Reads `size` bytes, or the rest of the file, as text |
| `f.read_bytes(size=-1) raises -> List[UInt8]` | The same, as bytes |
| `f.write(values...)` | Writes values as text |
| `f.write_bytes(span)` | Writes bytes |
| `f.write_all(span) raises` | Writes bytes, raising on failure |
| `f.seek(offset, whence=SEEK_SET) raises -> UInt64` | Moves the file position, from the start (`SEEK_SET`), the current position or the end |
| `f.close() raises` | Closes the file |

The modes of `open` are `"r"` to read, `"w"` to write a new or emptied file, `"a"` to add at the end, and `"rw"` to read and write. Any other mode is an error.

A file opened with `with open(...) as f:` is closed when the handle's lifetime ends, not when the block ends. A program that renames or deletes the file afterwards should call `f.close()` first.

The riscos package's [`File`](../riscos/03-files.md#file) is the RISC OS equivalent, opened by RISC OS name, with BASIC's byte, line and pointer operations.

See also: [std.tempfile](#stdtempfile).

### std.tempfile

| Function | Returns |
|---|---|
| `gettempdir() -> Optional[String]` | The directory for temporary files, from `TMPDIR` or a standard place |
| `mkdtemp(suffix="", prefix="tmp", dir=None) raises -> String` | A new, empty temporary directory |

RISC OS programs keep temporary files in `<Wimp$ScrapDir>`, which [`riscos.system.read_var`](../riscos/04-system.md#read_var) reads.

```mojo
from std.tempfile import gettempdir, mkdtemp


def main() raises:
    var tmp = gettempdir()
    if tmp:
        print("temporary files go in", tmp.value())
    print("made", mkdtemp(prefix="mojo-"))
```

See also: [FileHandle](#filehandle).

## std.time

### perf_counter_ns

```
perf_counter_ns() -> Int
```

A time in nanoseconds from a fixed but unspecified start, for measuring how long something takes.

See also: [perf_counter](#perf_counter).

### perf_counter

```
perf_counter() -> Float64
```

The same, in seconds.

See also: [perf_counter_ns](#perf_counter_ns), [monotonic](#monotonic).

### monotonic

```
monotonic() -> Int
```

A time in nanoseconds that never goes backwards.

See also: [perf_counter](#perf_counter), [sleep](#sleep).

### sleep

```
sleep(seconds: Float64)
sleep(seconds: Int)
```

Waits for a time. A Wimp program must not sleep, because the desktop continues but the program does not respond meanwhile. Instead, ask for null events at a given time. See [want_null_events](../riscos/07-desktop-applications.md#desktopwant_null_events).

See also: [monotonic](#monotonic), [time_function](#time_function).

### time_function

```
time_function[f]() -> Int
```

Runs a function that takes no arguments and returns how long it took, in nanoseconds.

```mojo
from std.time import perf_counter_ns, sleep


def main():
    var t0 = perf_counter_ns()
    var total = 0
    for i in range(1000000):
        total += i
    var t1 = perf_counter_ns()
    print(total, "in", (t1 - t0) // 1000, "microseconds")
    sleep(0.1)
```

The riscos package's [`system.monotonic_time`](../riscos/04-system.md#monotonic_time) returns RISC OS's centisecond clock, and [`system.date_text`](../riscos/04-system.md#date_text) returns the date as text.

See also: [sleep](#sleep).

## std.random

### seed

```
seed()
seed(a: Int)
```

Starts the generator from a seed. With no seed, the generator is seeded from the time.

See also: [random_float64](#random_float64).

### random_float64

```
random_float64(min: Float64 = 0, max: Float64 = 1) -> Float64
```

A number from `min` up to `max`.

See also: [seed](#seed), [random_si64](#random_si64).

### random_si64

```
random_si64(min: Int64, max: Int64) -> Int64
```

A whole number from `min` to `max`, both included.

See also: [random_float64](#random_float64), [random_ui64](#random_ui64).

### random_ui64

```
random_ui64(min: UInt64, max: UInt64) -> UInt64
```

The same for unsigned numbers.

See also: [random_si64](#random_si64), [randint](#randint).

### randint

```
randint(span, low: Int, high: Int)
```

Fills a span of integers, such as a slice of a `List[Int]`, with whole numbers from `low` to `high`, both included.

See also: [random_ui64](#random_ui64), [rand](#rand).

### rand

```
rand(span, *, min=0.0, max=1.0)
```

Fills a span of numbers with values from `min` to `max`.

See also: [randint](#randint), [randn](#randn).

### randn

```
randn(span, mean=0.0, standard_deviation=1.0)
```

Fills a span of numbers with values from a normal distribution.

See also: [rand](#rand), [randn_float64](#randn_float64).

### randn_float64

```
randn_float64(mean=0.0, standard_deviation=1.0) -> Float64
```

One number from a normal distribution.

See also: [randn](#randn), [shuffle](#shuffle).

### shuffle

```
shuffle(mut list: List)
```

Puts a list's elements in a random order.

```mojo
from std.random import seed, random_float64, random_si64, shuffle


def main():
    seed(42)
    print(random_float64(), random_si64(1, 6))
    var xs: List[Int] = [1, 2, 3, 4, 5]
    shuffle(xs)
    print(xs)
```

See also: [randn_float64](#randn_float64).

## std.subprocess

### run

```
run(cmd: String) raises -> String
```

Runs a command through the C library's `popen`, which starts `/bin/sh`, and returns what it wrote to standard output. A ROSLIN machine need not have `/bin/sh`. To run a RISC OS command, use [`riscos.system.cli`](../riscos/04-system.md#cli). To start a desktop program, use [`desktop.start_task`](../riscos/07-desktop-applications.md#start_task).

## std.testing

`std.testing` provides checks for tests. Each raises an error with a message that shows both values when the check fails.

| Function | Passes when |
|---|---|
| `assert_true(c)`, `assert_false(c)` | `c` is true, or false |
| `assert_equal(a, b)`, `assert_not_equal(a, b)` | `a == b`, or `a != b` |
| `assert_almost_equal(a, b, atol=..., rtol=...)` | Two floating-point values agree within the tolerances |
| `assert_is(a, b)`, `assert_is_not(a, b)` | Identity tests |

```mojo
from std.testing import assert_equal, assert_true


def twice(n: Int) -> Int:
    return n * 2


def main() raises:
    assert_equal(twice(21), 42)
    assert_true(twice(0) == 0)
    print("all tests passed")
```

## See also

- [Built-in functions](01-built-in-functions.md)
- [riscos.files](../riscos/03-files.md)
- [riscos.system](../riscos/04-system.md)

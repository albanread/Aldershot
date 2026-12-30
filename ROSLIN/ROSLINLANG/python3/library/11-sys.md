# The sys module

The `sys` module gives access to the interpreter itself: the command line, the standard streams, the module search path, version information and limits. It is built into the interpreter and always available after `import sys`. This chapter describes its functions and variables.

## The command line and exit

#### sys.argv

A list of the program's command-line arguments. `sys.argv[0]` is the program's file name as it was given, `"-c"` for a command, or the full path of a module run with `-m`. The arguments that follow it are strings.

```python
import sys
print(f"{sys.argv[0]} was given {len(sys.argv) - 1} arguments: {sys.argv[1:]}")
```

When a Python file is double-clicked, `sys.argv` contains only the file's Linux path.

See also: [The command line](../guide/02-running-programs.md#the-command-line), [argparse](20-processes-and-threads.md#argparse).

#### sys.orig_argv

The interpreter's own command line as a list, with its options, for example `['/roslin/Apps/!Python3/bin/python3', '-u', 'prog.py', 'x']`.

```python
import sys
print(sys.orig_argv)
```

#### sys.exit

```python
sys.exit(arg=None, /)
```

Ends the program by raising `SystemExit(arg)`. `finally` clauses and `with` statements still run on the way out, and a `try` statement can catch the exception. The exit status is 0 for `None`, the integer for an integer, and 1 for any other object, which is printed on standard error.

```python
import sys
if len(sys.argv) < 2:
    sys.exit("usage: tool FILE")     # prints the message, exit status 1
```

In a task window the status becomes `Sys$ReturnCode`.

See also: [How a program ends](../guide/02-running-programs.md#how-a-program-ends), [SystemExit](09-exceptions.md#systemexit).

#### sys.flags

A named tuple of the command-line options in force: `debug`, `inspect`, `interactive`, `optimize`, `dont_write_bytecode`, `no_user_site`, `no_site`, `ignore_environment`, `verbose`, `bytes_warning`, `quiet`, `hash_randomization`, `isolated`, `dev_mode`, `utf8_mode`, `warn_default_encoding`, `safe_path`, `int_max_str_digits`.

```python
import sys
print(sys.flags.optimize, sys.flags.isolated)
```

#### sys.warnoptions

The list of the `-W` options given.

#### sys.\_xoptions

A dictionary of the `-X` options given, each mapped to its value or `True`.

```python
import sys
print(sys._xoptions)        # {'dev': True} after -X dev
```

## Standard streams

#### sys.stdin

The standard input stream, a text file object. `input()` reads from it. In a task window it is the terminal. In GraphTask and the game pane it is a pipe that carries the keys typed in the window.

```python
import sys
for line in sys.stdin:          # reads lines until the end of input
    print(line.upper(), end="")
```

`sys.stdin.buffer` is the underlying binary stream.

#### sys.stdout

The standard output stream, a text file object. `print()` writes to it. It is line-buffered when it is a terminal, and block-buffered otherwise, as in GraphTask. `print(..., flush=True)`, `sys.stdout.flush()` or the option `-u` makes text appear immediately. `sys.stdout.buffer` is the binary stream under it, through which a program writes raw bytes such as VDU codes.

```python
import sys
sys.stdout.write("no newline added")
sys.stdout.flush()
sys.stdout.buffer.write(b"\x07")     # a raw byte: the bell
```

See also: [GraphTask and the VDU](../riscos/05-graphtask-and-vdu.md).

#### sys.stderr

The standard error stream, a text file object. Tracebacks and warnings are written to it. It is always line-buffered. In a task window it shares the terminal with standard output, and in GraphTask it is joined to standard output.

```python
import sys
print("warning: low memory", file=sys.stderr)
```

#### sys.\_\_stdin\_\_

The original values of `stdin`, `stdout` and `stderr` are kept in `sys.__stdin__`, `sys.__stdout__` and `sys.__stderr__` so that a program can restore them after replacing the streams.

```python
import io, sys
sys.stdout = io.StringIO()
print("captured")
text = sys.stdout.getvalue()
sys.stdout = sys.__stdout__
print(repr(text))      # 'captured\n'
```

## Modules and paths

#### sys.path

The list of directories, and zip files, that the import system searches for modules. It starts with the program's directory, the entries of `PYTHONPATH`, the standard library and the site directories. A program can change it.

```python
import sys
sys.path.append("/home/Projects/lib")
for p in sys.path:
    print(p)
```

See also: [The module search path](../language/09-modules-and-packages.md#the-module-search-path).

#### sys.modules

A dictionary of every module loaded so far, by name. Importing a module that is already in the dictionary returns that module.

```python
import sys, json
print("json" in sys.modules)     # True
```

#### sys.builtin_module_names

A tuple of the names of the modules built into the interpreter. It does not include the extension modules that are files, such as `_ctypes` and those of the packages you install.

```python
import sys
print(len(sys.builtin_module_names), "zlib" in sys.builtin_module_names)
```

#### sys.stdlib_module_names

A frozenset of the names of every top-level module of the standard library, including those that this build cannot import.

```python
import sys
print("readline" in sys.stdlib_module_names)    # True, though it is not available
```

#### sys.prefix

The directory under which the standard library is found. This is the `!Python3` application directory, worked out from the location of `bin/python3`. In a virtual environment it is the environment's directory.

```python
import sys
print(sys.prefix)
```

#### sys.base_prefix

The same as `sys.prefix`, except in a virtual environment, where it is the prefix of the Python that created the environment.

#### sys.exec_prefix

The directory of the platform-dependent files. In this build it is the same as `sys.prefix`.

#### sys.base_exec_prefix

The same as `sys.exec_prefix`, except in a virtual environment.

#### sys.executable

The full Linux path of the interpreter, `bin/python3` inside `!Python3`. Use it to run another copy of the same Python with `subprocess`.

```python
import subprocess, sys
subprocess.run([sys.executable, "-c", "print('child')"])
```

#### sys.platlibdir

`"lib"`, the name of the library directory under the prefix.

#### sys.dont_write_bytecode

`True` when Python does not write `.pyc` files, as after `-B`. A program can set it.

#### sys.pycache_prefix

A directory in which to keep compiled files in place of `__pycache__` directories, or `None`.

#### sys.meta_path

The list of finder objects that the import system consults for each module. A program can add its own.

#### sys.path_hooks

The list of functions that create a finder for an entry of `sys.path`.

#### sys.path_importer_cache

A dictionary of the finder created for each entry of `sys.path`.

## Version and platform

#### sys.version

A string describing the version and the build: `'3.14.8 (main, ...) [Clang ...]'`.

#### sys.version_info

A named tuple of the version: `major`, `minor`, `micro`, `releaselevel` and `serial`. Compare it with a tuple to test for a version:

```python
import sys
print(sys.version_info[:3])              # (3, 14, 8)
if sys.version_info >= (3, 12):
    print("type statement available")
```

#### sys.hexversion

The version as one integer: `0x30E08F0` for 3.14.8 final.

#### sys.api_version

The version of the C interface of this interpreter.

#### sys.implementation

An object describing the implementation: `name` is `'cpython'`, `version` is the version, `cache_tag` is `'cpython-314'`, and `_multiarch` names the platform.

```python
import sys
print(sys.implementation.name, sys.implementation.cache_tag)   # cpython cpython-314
```

#### sys.platform

`'linux'`. ROSLIN is a set of Linux programs, so Python reports Linux. Test for ROSLIN itself with the environment, as [The environment and processes](../riscos/03-environment-and-processes.md#telling-where-a-program-runs) shows.

```python
import sys
print(sys.platform)      # linux
```

#### sys.byteorder

`'little'`, the byte order of both processors that ROSLIN runs on.

#### sys.abiflags

The ABI flags, which are `''` in this build.

#### sys.copyright

The copyright notice of Python, as a string.

#### sys.thread_info

A named tuple describing the thread implementation, in which `name` is `'pthread'`.

#### sys.getdefaultencoding

```python
sys.getdefaultencoding()
```

Returns `'utf-8'`, the default encoding for `str.encode()` and `bytes.decode()`.

#### sys.getfilesystemencoding

```python
sys.getfilesystemencoding()
```

Returns the encoding of file names, `'utf-8'`.

#### sys.getfilesystemencodeerrors

```python
sys.getfilesystemencodeerrors()
```

Returns the error handler for file names, `'surrogateescape'`, which lets names that are not valid UTF-8 pass through unchanged.

## Limits and sizes

#### sys.maxsize

The largest value of a C `Py_ssize_t`: `9223372036854775807`, which is `2**63 - 1`. It is the largest possible length of a list or string.

#### sys.maxunicode

`1114111`, which is `0x10FFFF`, the largest Unicode code point.

#### sys.float_info

A named tuple of the properties of `float`: `max` (`1.7976931348623157e+308`), `max_exp` (1024), `max_10_exp` (308), `min` (`2.2250738585072014e-308`), `min_exp` (-1021), `min_10_exp` (-307), `dig` (15), `mant_dig` (53), `epsilon` (`2.220446049250313e-16`), `radix` (2) and `rounds` (1).

```python
import sys
print(sys.float_info.epsilon)
```

#### sys.float_repr_style

`'short'`, which means that floats are shown with the fewest digits that read back to the same value.

#### sys.int_info

A named tuple of the layout of `int`: `bits_per_digit` (30), `sizeof_digit` (4), `default_max_str_digits` (4300) and `str_digits_check_threshold` (640).

#### sys.hash_info

A named tuple of the hash parameters: `width` is 64, and `algorithm` names the string hash.

#### sys.getrecursionlimit

```python
sys.getrecursionlimit()
```

Returns the recursion limit, the greatest depth of Python calls, which is 1000 by default.

#### sys.setrecursionlimit

```python
sys.setrecursionlimit(limit, /)
```

Sets the recursion limit. A higher limit allows deeper recursion, at the risk of exhausting the process's stack.

```python
import sys
sys.setrecursionlimit(5000)
```

Errors: `ValueError` for a limit below 1, and `RecursionError` if the current depth is already above the new limit.

#### sys.get_int_max_str_digits

```python
sys.get_int_max_str_digits()
```

Returns the limit on the number of digits in conversions between `int` and decimal text, 4300 by default. 0 means no limit.

#### sys.set_int_max_str_digits

```python
sys.set_int_max_str_digits(maxdigits)
```

Sets that limit. 0 removes it, and any other value must be at least 640.

```python
import sys
sys.set_int_max_str_digits(0)
print(len(str(10 ** 10000)))    # 10001
```

#### sys.getsizeof

```python
sys.getsizeof(object)
sys.getsizeof(object, default)
```

Returns the size of an object in bytes, not counting the objects it refers to.

```python
import sys
print(sys.getsizeof(0), sys.getsizeof([]), sys.getsizeof("a" * 100))
```

#### sys.getrefcount

```python
sys.getrefcount(object, /)
```

Returns the number of references to an object. The count includes the reference made by the call itself.

#### sys.getswitchinterval

```python
sys.getswitchinterval()
```

Returns the interval, in seconds, at which the interpreter lets another thread run. The default is 0.005.

#### sys.setswitchinterval

```python
sys.setswitchinterval(interval, /)
```

Sets that interval in seconds.

#### sys.intern

```python
sys.intern(string, /)
```

Returns an interned copy of a string. Every equal string that is interned shares one object, so such strings can be compared by identity.

#### sys.getallocatedblocks

```python
sys.getallocatedblocks()
```

Returns the number of memory blocks that the interpreter's allocator holds at present. A count that keeps growing as a program repeats the same work can show a leak.

```python
import sys
print(sys.getallocatedblocks())
```

#### sys.getunicodeinternedsize

```python
sys.getunicodeinternedsize(*, _only_immortal=False)
```

Returns the number of interned strings, which the interpreter keeps once and shares.

```python
import sys
print(sys.getunicodeinternedsize())
```

## Exceptions and hooks

#### sys.exception

```python
sys.exception()
```

Inside an `except` clause, returns the exception being handled. Elsewhere it returns `None`.

```python
import sys
try:
    1 / 0
except ZeroDivisionError:
    print(repr(sys.exception()))     # ZeroDivisionError('division by zero')
```

#### sys.exc_info

```python
sys.exc_info()
```

Returns a tuple `(type, value, traceback)` of the exception being handled, or three `None` values.

#### sys.last_exc

At the prompt, the last exception that was not handled, kept for a debugger to examine with `pdb.pm()`.

#### sys.excepthook

```python
sys.excepthook(type, value, traceback)
```

The function that Python calls to print an unhandled exception. A program can replace it, for example to log errors before the program ends.

```python
import sys

def report(kind, value, tb):
    print(f"Sorry: {kind.__name__}: {value}", file=sys.stderr)

sys.excepthook = report
raise RuntimeError("something broke")
```

`sys.__excepthook__` keeps the original.

#### sys.unraisablehook

```python
sys.unraisablehook(unraisable, /)
```

The function that Python calls for an exception that cannot be raised, such as one in a `__del__` method. `sys.__unraisablehook__` keeps the original.

#### sys.displayhook

```python
sys.displayhook(value)
```

The function that the prompt calls to show the value of an expression. It prints `repr(value)` and sets `builtins._`, unless the value is `None`. `sys.__displayhook__` keeps the original.

#### sys.breakpointhook

```python
sys.breakpointhook(*args, **kws)
```

The function that `breakpoint()` calls. By default it reads `PYTHONBREAKPOINT` and starts `pdb`. `sys.__breakpointhook__` keeps the original.

#### sys.settrace

```python
sys.settrace(function)
```

Sets a trace function that Python calls for each call, line, return and exception in the current thread. Debuggers, including `!Code`'s, use it through `bdb`. `None` removes it.

#### sys.gettrace

```python
sys.gettrace()
```

Returns the trace function, or `None`.

#### sys.setprofile

```python
sys.setprofile(function)
```

Sets a profile function, called for each call and return. `None` removes it.

#### sys.getprofile

```python
sys.getprofile()
```

Returns the profile function, or `None`.

#### sys.monitoring

A namespace of functions for tools such as debuggers and profilers, which register for events like the start of each line, at a lower cost than `settrace`.

#### sys.addaudithook

```python
sys.addaudithook(hook)
```

Adds a function that Python calls for each audited event, such as opening a file or starting a process.

#### sys.audit

```python
sys.audit(event, *args)
```

Raises an audit event, calling every audit hook.

#### sys.is_finalizing

```python
sys.is_finalizing()
```

Returns `True` while the interpreter is shutting down.

#### sys.call_tracing

```python
sys.call_tracing(func, args, /)
```

Calls `func(*args)` with tracing turned on, for use from inside a trace function.

#### sys.\_getframe

```python
sys._getframe(depth=0, /)
```

Returns the frame object of the caller `depth` levels up. It is meant for debugging tools.

#### sys.set_asyncgen_hooks

```python
sys.set_asyncgen_hooks([firstiter] [, finalizer])
```

Sets two functions for asynchronous generators: `firstiter` is called with a generator when it is first iterated, and `finalizer` when it is about to be destroyed. Event loops such as `asyncio`'s use these hooks to close generators properly.

See also: [sys.get_asyncgen_hooks](#sysget_asyncgen_hooks)

#### sys.get_asyncgen_hooks

```python
sys.get_asyncgen_hooks()
```

Returns the hooks that `sys.set_asyncgen_hooks()` set, as a named tuple `(firstiter, finalizer)`. Each is `None` when it is not set.

```python
import sys
print(sys.get_asyncgen_hooks())    # asyncgen_hooks(firstiter=None, finalizer=None)
```

#### sys.set_coroutine_origin_tracking_depth

```python
sys.set_coroutine_origin_tracking_depth(depth)
```

Makes each new coroutine record the `depth` innermost frames of the place where it was created, in its `cr_origin` attribute. 0, the default, turns the recording off. This helps to find a coroutine that was never awaited.

```python
import sys
sys.set_coroutine_origin_tracking_depth(5)
```

#### sys.get_coroutine_origin_tracking_depth

```python
sys.get_coroutine_origin_tracking_depth()
```

Returns the depth that `sys.set_coroutine_origin_tracking_depth()` set.

```python
import sys
print(sys.get_coroutine_origin_tracking_depth())    # 0
```

#### sys.is_remote_debug_enabled

```python
sys.is_remote_debug_enabled()
```

Returns `True` if this interpreter lets a debugger in another process attach to it and run code. The option `-X disable_remote_debug` and the environment variable `PYTHON_DISABLE_REMOTE_DEBUG` turn this off.

```python
import sys
print(sys.is_remote_debug_enabled())
```

## The prompt

#### sys.ps1

The primary prompt, `'>>> '`. It exists only while the interactive prompt runs, and can be changed.

```python
import sys
sys.ps1 = "py> "
```

#### sys.ps2

The continuation prompt, `'... '`.

## See also

- [Files and paths](12-files-and-paths.md)
- [The os module](13-os-module.md)
- [Running programs](../guide/02-running-programs.md)
- [Limits](../appendix/02-limits.md)

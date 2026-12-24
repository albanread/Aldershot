# Built-in exceptions

This chapter describes every exception class in the `builtins` module. Each is raised by the interpreter or the library in the situation that its entry describes, and a program can raise any of them itself. [Errors and exceptions](../language/10-exceptions.md) explains how exceptions are raised and handled.

## The hierarchy

The classes form a tree. An `except` clause for a class also catches its subclasses.

```
BaseException
 ├── BaseExceptionGroup
 │    └── ExceptionGroup
 ├── GeneratorExit
 ├── KeyboardInterrupt
 ├── SystemExit
 └── Exception
      ├── ArithmeticError
      │    ├── FloatingPointError
      │    ├── OverflowError
      │    └── ZeroDivisionError
      ├── AssertionError
      ├── AttributeError
      ├── BufferError
      ├── EOFError
      ├── ExceptionGroup
      ├── ImportError
      │    └── ModuleNotFoundError
      ├── LookupError
      │    ├── IndexError
      │    └── KeyError
      ├── MemoryError
      ├── NameError
      │    └── UnboundLocalError
      ├── OSError
      │    ├── BlockingIOError
      │    ├── ChildProcessError
      │    ├── ConnectionError
      │    │    ├── BrokenPipeError
      │    │    ├── ConnectionAbortedError
      │    │    ├── ConnectionRefusedError
      │    │    └── ConnectionResetError
      │    ├── FileExistsError
      │    ├── FileNotFoundError
      │    ├── InterruptedError
      │    ├── IsADirectoryError
      │    ├── NotADirectoryError
      │    ├── PermissionError
      │    ├── ProcessLookupError
      │    └── TimeoutError
      ├── ReferenceError
      ├── RuntimeError
      │    ├── NotImplementedError
      │    ├── PythonFinalizationError
      │    └── RecursionError
      ├── StopAsyncIteration
      ├── StopIteration
      ├── SyntaxError
      │    └── IndentationError
      │         └── TabError
      ├── SystemError
      ├── TypeError
      ├── ValueError
      │    └── UnicodeError
      │         ├── UnicodeDecodeError
      │         ├── UnicodeEncodeError
      │         └── UnicodeTranslateError
      └── Warning
           ├── BytesWarning
           ├── DeprecationWarning
           ├── EncodingWarning
           ├── FutureWarning
           ├── ImportWarning
           ├── PendingDeprecationWarning
           ├── ResourceWarning
           ├── RuntimeWarning
           ├── SyntaxWarning
           ├── UnicodeWarning
           └── UserWarning
```

`ExceptionGroup` derives from both `BaseExceptionGroup` and `Exception`. `EnvironmentError` and `IOError` are other names for `OSError`.

## Base classes

### BaseException

```python
BaseException(*args)
```

The base of every exception. Its attributes and methods are inherited by all of them:

| Attribute or method | Meaning |
|---|---|
| `args` | The tuple of arguments given to the constructor |
| `__str__()` | The message: the single argument, or the tuple of arguments, as text |
| `with_traceback(tb)` | Sets the traceback and returns the exception |
| `add_note(text)` | Adds a note, shown after the message in a traceback |
| `__notes__` | The list of notes, present once one is added |
| `__traceback__` | The traceback object |
| `__cause__` | The exception given by `raise ... from` |
| `__context__` | The exception being handled when this one was raised |
| `__suppress_context__` | True after `raise ... from`, so that the context is not shown |

```python
e = ValueError("bad", 42)
print(e.args, str(e))      # ('bad', 42) ('bad', 42)
```

Programs should derive their exceptions from `Exception`, not directly from `BaseException`.

### Exception

The base of every exception that is not a request to leave. `except Exception:` catches all ordinary errors but lets `KeyboardInterrupt`, `SystemExit` and `GeneratorExit` through.

```python
try:
    risky()
except Exception as e:
    print("failed:", type(e).__name__, e)
```

### ArithmeticError

The base of the errors of arithmetic: `OverflowError`, `ZeroDivisionError` and `FloatingPointError`.

```python
try:
    1 / 0
except ArithmeticError:
    print("arithmetic failed")
```

### LookupError

The base of the errors raised when a key or index is not found: `IndexError` and `KeyError`.

```python
try:
    [][0]
except LookupError as e:
    print(type(e).__name__)     # IndexError
```

### BaseExceptionGroup

```python
BaseExceptionGroup(message, exceptions)
```

A group of several exceptions raised together. `message` is a string and `exceptions` a non-empty sequence of exceptions. Its attributes are `message` and `exceptions`. Its methods `subgroup(condition)` and `split(condition)` select members, where `condition` is a class, a tuple of classes or a function, and `derive(exceptions)` creates a group of the same kind. When every member derives from `Exception`, the constructor creates an `ExceptionGroup`.

```python
g = BaseExceptionGroup("mixed", [ValueError(1), KeyboardInterrupt()])
match, rest = g.split(ValueError)
print(match.exceptions, rest.exceptions)
```

### ExceptionGroup

```python
ExceptionGroup(message, exceptions)
```

A group whose members all derive from `Exception`. It is handled with [except\*](../language/05-compound-statements.md#except-1).

```python
try:
    raise ExceptionGroup("batch", [OSError("disc"), ValueError("data")])
except* OSError as g:
    print("io:", g.exceptions)
except* ValueError as g:
    print("data:", g.exceptions)
```

Errors: `TypeError: Cannot nest BaseExceptions in an ExceptionGroup` when a member is not an `Exception`.

## Exceptions for leaving

### SystemExit

```python
SystemExit(code=None)
```

Raised by `sys.exit()`. If nothing catches it, the interpreter ends without a traceback. The attribute `code` is the exit status: `None` gives 0, an integer gives that status, and any other value is printed on standard error and gives 1.

```python
try:
    raise SystemExit(3)
except SystemExit as e:
    print("would exit with", e.code)
```

See also: [How a program ends](../guide/02-running-programs.md#how-a-program-ends).

### KeyboardInterrupt

Raised when the user interrupts the program. In a task window, Escape does this. If nothing catches it, the program ends with a traceback and the exit status 130.

```python
try:
    input("Press Escape: ")
except KeyboardInterrupt:
    print("interrupted")
```

### GeneratorExit

Raised inside a generator or coroutine when it is closed. A generator that catches it must not yield again, but should tidy up and return.

```python
def gen():
    try:
        yield 1
    except GeneratorExit:
        print("closing")
        raise

g = gen(); next(g); g.close()
```

## Concrete exceptions

### AssertionError

Raised when an `assert` statement's condition is false.

```python
try:
    assert 1 > 2, "maths is broken"
except AssertionError as e:
    print(e)       # maths is broken
```

### AttributeError

Raised when an attribute is not found or cannot be assigned. Its attributes `name` and `obj` give the attribute's name and the object. When the traceback is printed, it often adds a suggestion of a similar name, as in `'str' object has no attribute 'uper'. Did you mean: 'upper'?`.

```python
try:
    "text".uper()
except AttributeError as e:
    print(e.name)     # uper
```

### BufferError

Raised when an operation on a buffer cannot be done, such as resizing a `bytearray` while a `memoryview` of it exists.

```python
b = bytearray(b"ab"); v = memoryview(b)
try:
    b.append(1)
except BufferError as e:
    print(e)       # Existing exports of data: object cannot be re-sized
```

### EOFError

Raised when `input()` reaches the end of its input without reading a line.

```python
try:
    line = input()
except EOFError:
    line = ""
```

### FloatingPointError

Not raised by this build in normal use. It exists for compatibility.

```python
print(issubclass(FloatingPointError, ArithmeticError))    # True
```

### ImportError

Raised when an `import` statement cannot load a module, or when `from module import name` cannot find the name. Its attributes `name` and `path` give the module's name and file.

```python
try:
    from math import cube
except ImportError as e:
    print(e)       # cannot import name 'cube' from 'math' (...)
```

### ModuleNotFoundError

A subclass of `ImportError`, raised when a module cannot be found at all. This build raises it for the library modules that need a part it lacks, such as `dbm.gnu`.

```python
try:
    import dbm.gnu
except ModuleNotFoundError as e:
    print(e)       # No module named '_gdbm'
```

See also: [The module catalogue](10-module-catalogue.md#modules-that-are-not-available).

### IndexError

Raised when a sequence index is out of range.

```python
try:
    [1, 2][5]
except IndexError as e:
    print(e)       # list index out of range
```

### KeyError

Raised when a dictionary key, or a set member, is not found. Its single argument is the key, so its message is the key's `repr()`.

```python
try:
    {"a": 1}["b"]
except KeyError as e:
    print(e.args[0])    # b
```

### MemoryError

Raised when an operation runs out of memory but the program might still recover, for example by freeing objects.

```python
try:
    huge = bytearray(1 << 62)
except MemoryError:
    print("too big")
```

### NameError

Raised when a name is not found in any scope. Its attribute `name` is the name. When the traceback is printed, it suggests a similar name where it finds one.

```python
try:
    print(totl)
except NameError as e:
    print(e)       # name 'totl' is not defined
```

### UnboundLocalError

A subclass of `NameError`, raised when a local variable is used before it is bound in a function.

```python
def f():
    print(x)
    x = 1
try:
    f()
except UnboundLocalError as e:
    print(e)       # cannot access local variable 'x' where it is not associated with a value
```

### NotImplementedError

A subclass of `RuntimeError`. A base class's method raises it to indicate that subclasses must override the method. It is not the same as the value [NotImplemented](02-built-in-constants.md#notimplemented).

```python
class Shape:
    def area(self):
        raise NotImplementedError("subclasses define area()")
```

### OSError

```python
OSError(errno, strerror[, filename[, winerror[, filename2]]])
```

Raised when a system call fails, for example when opening a file, creating a directory, starting a process or using a socket. Python chooses a subclass from the error number where one fits.

| Attribute | Meaning |
|---|---|
| `errno` | The Linux error number, as in the `errno` module |
| `strerror` | The system's message for the error |
| `filename`, `filename2` | The file names involved, or `None` |

```python
try:
    open("/nonexistent/x")
except OSError as e:
    print(e.errno, e.strerror, e.filename)    # 2 No such file or directory /nonexistent/x
```

The subclasses and their error numbers are:

| Subclass | Error numbers |
|---|---|
| `BlockingIOError` | `EAGAIN`, `EALREADY`, `EWOULDBLOCK`, `EINPROGRESS` |
| `ChildProcessError` | `ECHILD` |
| `ConnectionError` | The base of the four below |
| `BrokenPipeError` | `EPIPE`, `ESHUTDOWN` |
| `ConnectionAbortedError` | `ECONNABORTED` |
| `ConnectionRefusedError` | `ECONNREFUSED` |
| `ConnectionResetError` | `ECONNRESET` |
| `FileExistsError` | `EEXIST` |
| `FileNotFoundError` | `ENOENT` |
| `InterruptedError` | `EINTR` |
| `IsADirectoryError` | `EISDIR` |
| `NotADirectoryError` | `ENOTDIR` |
| `PermissionError` | `EACCES`, `EPERM`, `ENOTCAPABLE` |
| `ProcessLookupError` | `ESRCH` |
| `TimeoutError` | `ETIMEDOUT` |

### BlockingIOError

Raised when an operation would block on an object set to non-blocking mode. Its attribute `characters_written` gives how much was written before the error.

```python
import os
r, w = os.pipe(); os.set_blocking(r, False)
try:
    os.read(r, 1)
except BlockingIOError:
    print("nothing to read yet")
```

### ChildProcessError

Raised when an operation on a child process fails, such as waiting for a child that does not exist.

```python
import os
try:
    os.wait()
except ChildProcessError:
    print("no children")
```

### ConnectionError

The base class of the errors of a network connection.

```python
import socket
try:
    socket.create_connection(("127.0.0.1", 1), timeout=1)
except ConnectionError as e:
    print(type(e).__name__)    # ConnectionRefusedError
```

### BrokenPipeError

Raised when a program writes to a pipe or socket whose other end has closed.

```python
try:
    print("x" * 100000)
except BrokenPipeError:
    pass     # the reader went away
```

### ConnectionAbortedError

Raised when the other end of a connection aborts it.

```python
print(issubclass(ConnectionAbortedError, ConnectionError))    # True
```

### ConnectionRefusedError

Raised when the other end refuses a connection.

```python
print(ConnectionRefusedError.__mro__[1].__name__)    # ConnectionError
```

### ConnectionResetError

Raised when the other end resets a connection.

```python
print(issubclass(ConnectionResetError, OSError))     # True
```

### FileExistsError

Raised when a file or directory to be created already exists.

```python
import os
try:
    os.mkdir("/home")
except FileExistsError:
    print("already there")
```

### FileNotFoundError

Raised when a file or directory is requested but does not exist.

```python
try:
    open("/home/missing.txt")
except FileNotFoundError as e:
    print(e)    # [Errno 2] No such file or directory: '/home/missing.txt'
```

### InterruptedError

Raised when a system call is interrupted by a signal. Python retries most such calls itself, so programs rarely see it.

```python
print(InterruptedError.__name__)
```

### IsADirectoryError

Raised when a file operation is attempted on a directory.

```python
try:
    open("/home")
except IsADirectoryError as e:
    print(e)    # [Errno 21] Is a directory: '/home'
```

### NotADirectoryError

Raised when a directory operation is attempted on something that is not a directory.

```python
import os
try:
    os.listdir("/etc/hostname")
except NotADirectoryError:
    print("not a directory")
```

### PermissionError

Raised when an operation is not allowed, such as writing a file without write access. A file that is locked on ROSLIN has no write permission in Linux, so writing to it raises this error.

```python
try:
    open("/proc/version", "w")
except PermissionError:
    print("not allowed")
```

### ProcessLookupError

Raised when a process to be signalled does not exist.

```python
import os
try:
    os.kill(999999, 0)
except ProcessLookupError:
    print("no such process")
```

### TimeoutError

Raised when a system operation times out, and by the library for timeouts such as those of `asyncio` and sockets.

```python
import asyncio
async def slow():
    await asyncio.sleep(10)
async def main():
    try:
        await asyncio.wait_for(slow(), 0.1)
    except TimeoutError:
        print("timed out")
asyncio.run(main())
```

### OverflowError

Raised when the result of an operation is too large to represent, such as a `float` power that exceeds the range of `float`, or an integer too large for a C type that a function needs.

```python
try:
    2.0 ** 10000
except OverflowError as e:
    print(e)    # (34, 'Result too large')
```

### PythonFinalizationError

A subclass of `RuntimeError`, raised when an operation cannot be done because the interpreter is shutting down, such as starting a thread at exit.

```python
print(issubclass(PythonFinalizationError, RuntimeError))    # True
```

### RecursionError

A subclass of `RuntimeError`, raised when calls nest deeper than the recursion limit, 1000 by default.

```python
def down(n):
    return down(n + 1)
try:
    down(0)
except RecursionError as e:
    print(e)    # maximum recursion depth exceeded
```

### ReferenceError

Raised when a weak reference proxy is used after its object has been freed.

```python
import weakref
class Thing: pass
t = Thing(); p = weakref.proxy(t); del t
try:
    p.x
except ReferenceError:
    print("gone")
```

### RuntimeError

Raised for an error that fits no other class. The library raises it, for example, when a dictionary changes size during a loop over it.

```python
d = {"a": 1}
try:
    for k in d:
        d["b"] = 2
except RuntimeError as e:
    print(e)    # dictionary changed size during iteration
```

### StopIteration

Raised by an iterator's `__next__()` when it has no more items. A `for` loop catches it. Its attribute `value` holds a generator's return value. If it is raised inside a generator's body, it is converted to `RuntimeError`.

```python
it = iter([])
try:
    next(it)
except StopIteration:
    print("empty")
```

### StopAsyncIteration

Raised by an asynchronous iterator's `__anext__()` when it has no more items. `async for` catches it.

```python
print(issubclass(StopAsyncIteration, Exception))    # True
```

### SyntaxError

Raised when the parser finds invalid syntax, which can happen when a module is imported, a program is run, or `compile()`, `exec()` or `eval()` is called.

| Attribute | Meaning |
|---|---|
| `msg` | The message |
| `filename` | The file |
| `lineno`, `offset` | The line and column where the error starts |
| `end_lineno`, `end_offset` | Where it ends |
| `text` | The line of source |

```python
try:
    compile("x = = 1", "<test>", "exec")
except SyntaxError as e:
    print(e.msg, e.lineno, e.offset)    # invalid syntax 1 5
```

### IndentationError

A subclass of `SyntaxError`, raised for wrong indentation.

```python
try:
    compile("if x:\nprint(x)", "<test>", "exec")
except IndentationError as e:
    print(e.msg)    # expected an indented block after 'if' statement on line 1
```

### TabError

A subclass of `IndentationError`, raised when indentation mixes tabs and spaces inconsistently.

```python
try:
    compile("if x:\n\ty = 1\n        z = 2", "<test>", "exec")
except TabError as e:
    print(e.msg)    # inconsistent use of tabs and spaces in indentation
```

### SystemError

Raised when the interpreter finds an internal error. It is a sign of a fault in the interpreter or in a module built into it.

```python
print(issubclass(SystemError, Exception))    # True
```

### TypeError

Raised when an operation or function is given an object of the wrong type, or the wrong number of arguments.

```python
try:
    "a" + 1
except TypeError as e:
    print(e)    # can only concatenate str (not "int") to str
```

### ValueError

Raised when an argument has the right type but a value that the operation does not accept.

```python
try:
    int("twelve")
except ValueError as e:
    print(e)    # invalid literal for int() with base 10: 'twelve'
```

### UnicodeError

A subclass of `ValueError`, the base of the errors of encoding and decoding text. The subclasses have the attributes `encoding`, `object` (the text or bytes), `start` and `end` (the range that failed) and `reason`.

```python
print(issubclass(UnicodeDecodeError, ValueError))    # True
```

### UnicodeDecodeError

Raised when bytes cannot be decoded in an encoding.

```python
try:
    b"\xff".decode("utf-8")
except UnicodeDecodeError as e:
    print(e.reason, e.start)    # invalid start byte 0
```

### UnicodeEncodeError

Raised when text cannot be encoded in an encoding.

```python
try:
    "π".encode("latin-1")
except UnicodeEncodeError as e:
    print(e.reason)    # ordinal not in range(256)
```

### UnicodeTranslateError

Raised when a translation of text fails. Few functions raise it.

```python
print(UnicodeTranslateError.__mro__[1].__name__)    # UnicodeError
```

### ZeroDivisionError

Raised when the second operand of a division or remainder is zero.

```python
try:
    10 % 0
except ZeroDivisionError as e:
    print(e)    # division by zero
```

## Warnings

Warning classes are issued with `warnings.warn()`. They are printed and the program continues, unless a filter turns them into errors. Each class below is the category of warning that its entry describes.

### Warning

The base class of every warning category.

```python
import warnings
warnings.warn("a general warning")
```

### UserWarning

The default category of `warnings.warn()`.

```python
import warnings
warnings.warn("check your input", UserWarning)
```

### DeprecationWarning

Warns that a feature will be removed. It is shown by default only for code in the main module.

```python
import warnings
warnings.warn("use new_api()", DeprecationWarning, stacklevel=2)
```

### PendingDeprecationWarning

Warns that a feature will be deprecated later. It is hidden by default.

```python
import warnings
warnings.warn("will be deprecated", PendingDeprecationWarning)
```

### SyntaxWarning

Warns of doubtful syntax, such as an invalid escape sequence in a string or `return` in a `finally` clause.

```python
compile('"\\d"', "<test>", "eval")    # SyntaxWarning: "\d" is an invalid escape sequence
```

### RuntimeWarning

Warns of doubtful behaviour while the program runs, such as a coroutine that is never awaited.

```python
import warnings
warnings.warn("value out of range, clamped", RuntimeWarning)
```

### FutureWarning

Warns that a feature's behaviour will change. It is shown by default.

```python
import warnings
warnings.warn("the default will change", FutureWarning)
```

### ImportWarning

Warns of a doubtful situation in the import system. It is hidden by default.

```python
print(issubclass(ImportWarning, Warning))    # True
```

### UnicodeWarning

Warns of a doubtful use of Unicode.

```python
print(issubclass(UnicodeWarning, Warning))    # True
```

### BytesWarning

Warns of mixing `bytes` and `str`, when Python runs with `-b`.

```python
print(b"a" == "a")    # False; with -b, a BytesWarning too
```

### EncodingWarning

Warns that `open()` or another function used the default encoding without one being specified, when Python runs with `-X warn_default_encoding`.

```python
open("/home/notes.txt").close()    # with -X warn_default_encoding: EncodingWarning
```

### ResourceWarning

Warns that a resource, such as a file, was not closed. It is hidden by default, but `-X dev` shows it.

```python
def leak():
    f = open("/home/notes.txt")    # with -X dev: ResourceWarning when f is freed
leak()
```

## See also

- [Errors and exceptions](../language/10-exceptions.md)
- [Error messages](../appendix/01-error-messages.md)

# Errors and exceptions

When something goes wrong, Python raises an **exception**, which is an object that describes the error. The exception stops the code that was running and travels back through the calls that led there, until a `try` statement handles it or it reaches the top and ends the program. This chapter describes how exceptions are raised, handled, chained and reported.

## Raising an exception

Python raises exceptions for errors it finds, such as a division by zero or a missing key. A program raises one with the [raise](04-simple-statements.md#raise) statement:

```python
def withdraw(balance, amount):
    if amount > balance:
        raise ValueError(f"cannot withdraw {amount}: balance is {balance}")
    return balance - amount
```

An exception is an instance of a class derived from `BaseException`. Its arguments are kept in its `args` attribute, and `str()` of the exception returns its message. [Built-in exceptions](../library/09-exceptions.md) lists the classes that Python provides.

## Handling an exception

A [try](05-compound-statements.md#try) statement handles exceptions raised by the code in its `try` suite:

```python
while True:
    text = input("A number: ")
    try:
        n = int(text)
    except ValueError:
        print(f"{text!r} is not a number")
    else:
        break
print("You typed", n)
```

The steps are:

1. The `try` suite runs.
2. If it raises no exception, the `else` suite runs.
3. If it raises an exception, Python selects the first `except` clause whose class matches, and runs it. The exception is then handled, and the program continues after the `try` statement.
4. If no clause matches, the exception travels on to the calling code.
5. In every case, the `finally` suite runs last.

```mermaid
flowchart TD
    T["Run the try suite"] --> Q{"Raised an exception?"}
    Q -- no --> E["Run the else suite"]
    Q -- yes --> M{"An except clause matches?"}
    M -- yes --> H["Run that except suite"]
    M -- no --> P["Keep the exception"]
    E --> F["Run the finally suite"]
    H --> F
    P --> F
    F --> R{"Exception kept?"}
    R -- yes --> U["Raise it to the caller"]
    R -- no --> N["Go on after the try"]
```

### Matching

A clause `except SomeError` matches an instance of `SomeError` or of any subclass. Because the classes form a hierarchy, a clause for a base class catches its whole family. For example, `except OSError` catches `FileNotFoundError`, `PermissionError` and the rest. Put the more specific clauses first.

```python
try:
    open("/home/locked.txt").read()
except FileNotFoundError:
    print("no such file")
except OSError as e:
    print("other file error:", e.strerror)
```

### What to catch

- Catch the particular exceptions you expect, not every exception. A bare `except:` also catches `KeyboardInterrupt` and `SystemExit`, which then fail to stop the program.
- Keep the `try` suite short, so that it does not hide errors from code you did not mean to guard.
- Use `except Exception:` when you must catch every error, for example to log it at the top of a program.

## The traceback

An exception that nothing handles ends the program. Python prints a **traceback** on standard error. This shows the chain of calls that led to the error, with the innermost last, followed by the exception's class and message.

```python
def ratio(a, b):
    return a / b

def report(values):
    return ratio(values[0], values[1])

report([1, 0])
```

```
Traceback (most recent call last):
  File "/home/ratio.py", line 7, in <module>
    report([1, 0])
    ~~~~~~^^^^^^^^
  File "/home/ratio.py", line 5, in report
    return ratio(values[0], values[1])
  File "/home/ratio.py", line 2, in ratio
    return a / b
           ~~^~~
ZeroDivisionError: division by zero
```

Each frame names the file, the line and the function, and shows the line of source. Markers such as `~~^~~` underline the part of the line that failed. Read the last line first.

`!Code` reads this form, and each `File "...", line N` becomes a problem that F8 moves to. [Editing Python](../guide/05-editing.md#running-a-program) describes it.

The `traceback` module prints and formats tracebacks from inside a program:

```python
import traceback

try:
    {}["missing"]
except KeyError:
    traceback.print_exc()        # prints the traceback, and the program goes on
```

## Exception chaining

When an exception is raised while another is being handled, Python links them. The traceback shows both.

| How the new exception is raised | Link | Traceback text between the two |
|---|---|---|
| In an `except` or `finally` suite | `__context__` | `During handling of the above exception, another exception occurred:` |
| With `raise new from old` | `__cause__` | `The above exception was the direct cause of the following exception:` |
| With `raise new from None` | None shown | Only the new exception |

```python
class ConfigError(Exception):
    pass

def load(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError as e:
        raise ConfigError(f"cannot read {path}") from e
```

## Defining exceptions

Define your own exceptions as classes derived from `Exception`, or from a more specific built-in class. A family of related errors can share a base class, so that callers can catch them all at once.

```python
class GameError(Exception):
    """The base of this game's errors."""

class BadMove(GameError):
    def __init__(self, move, reason):
        super().__init__(f"{move}: {reason}")
        self.move = move

try:
    raise BadMove("e9", "off the board")
except GameError as e:
    print("game error:", e, "| move", e.move)
```

## Notes

`exception.add_note(text)` adds a line of text to an exception. The notes are kept in the `__notes__` list and printed after the message in the traceback. They let code that handles an exception add context before it raises the exception again.

```python
try:
    int("x")
except ValueError as e:
    e.add_note("while reading line 12 of scores.txt")
    raise
```

## Exception groups

An `ExceptionGroup` contains several exceptions. It is raised by code that runs several tasks and collects their failures, such as `asyncio.TaskGroup`. The [except\*](05-compound-statements.md#except-1) clause handles the members of a group by class.

```python
errors = [ValueError("bad value"), TypeError("bad type")]
try:
    raise ExceptionGroup("two problems", errors)
except* ValueError as g:
    print("handled", len(g.exceptions), "value error")
except* TypeError as g:
    print("handled", len(g.exceptions), "type error")
```

`ExceptionGroup(message, exceptions)` takes a message and a sequence of exceptions, each derived from `Exception`. `BaseExceptionGroup` allows any `BaseException`. A group's `exceptions` attribute is a tuple of its members, and its `subgroup(condition)` and `split(condition)` methods select members.

## Warnings

A **warning** reports something doubtful that is not an error, such as a call of a function that is due to be removed. It is printed on standard error and the program continues. A warning is an instance of a subclass of `Warning`, and the `warnings` module issues and filters them.

```python
import warnings

def old_name():
    warnings.warn("old_name() is deprecated; use new_name()", DeprecationWarning, stacklevel=2)
    return 1
```

The option `-W error` turns every warning into an exception, and `-W ignore` hides them. `warnings.filterwarnings()` does the same from inside a program. By default, Python shows a `DeprecationWarning` only for code in the main module.

## Ending the program

`sys.exit()` raises `SystemExit`. If nothing catches it, the program ends with the exit status it carries. `KeyboardInterrupt` is raised when you press Escape in a task window. Both derive from `BaseException`, not `Exception`, so that `except Exception:` does not stop them. [Running programs](../guide/02-running-programs.md#how-a-program-ends) lists the exit status for each case.

## Cleaning up

Use `finally` or a `with` statement for code that must run however a block ends, such as closing a file:

```python
import os

fd = os.open("/home/log.txt", os.O_WRONLY | os.O_CREAT | os.O_APPEND)
try:
    os.write(fd, b"started\n")
finally:
    os.close(fd)
```

## See also

- [Built-in exceptions](../library/09-exceptions.md)
- [Error messages](../appendix/01-error-messages.md)
- [Compound statements](05-compound-statements.md#try)

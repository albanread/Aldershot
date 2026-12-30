# Error messages

This appendix lists the error messages that Python programs meet most often, grouped by exception, with what each means and the usual remedy. It ends with the messages that come from ROSLIN rather than from Python. Python's errors have no numbers, so a message is identified by its exception's class and its text. Text in angle brackets, such as `<name>`, stands for the part that varies.

A traceback's last line has the form `Class: message`. [Errors and exceptions](../language/10-exceptions.md#the-traceback) explains how to read the lines above it.

## Syntax errors

These are reported before the program starts to run, with the file, the line and a caret under the place.

| Message | Meaning and remedy |
|---|---|
| `SyntaxError: invalid syntax` | The parser found a token it did not expect. Look at the marked position, and at the end of the previous line. |
| `SyntaxError: '(' was never closed` | An opening bracket has no closing one. The same message is given for `[` and `{`. |
| `SyntaxError: unmatched ')'` | A closing bracket has no opening one. |
| `SyntaxError: expected ':'` | A compound statement's header, such as `if`, `for`, `def` or `class`, does not end with a colon. |
| `SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?` | `=` was used in a test, as in `if x = 1:`. Use `==`. |
| `SyntaxError: cannot assign to literal here. Maybe you meant '==' instead of '='?` | The left side of `=` is a constant, as in `1 = x`. |
| `SyntaxError: cannot assign to True` | `True`, `False` and `None` are keywords and cannot be assigned. |
| `SyntaxError: unterminated string literal (detected at line <n>)` | A string has no closing quote on its line. |
| `SyntaxError: unterminated triple-quoted string literal (detected at line <n>)` | A string opened with `"""` or `'''` is never closed. |
| `SyntaxError: Missing parentheses in call to 'print'. Did you mean print(...)?` | `print` is a function, so write `print("text")`. |
| `SyntaxError: positional argument follows keyword argument` | In a call, every positional argument must come before the keyword arguments. |
| `SyntaxError: iterable argument unpacking follows keyword argument unpacking` | In a call, `*args` must come before `**kwargs`. |
| `SyntaxError: duplicate argument '<name>' in function definition` | Two parameters have the same name. |
| `SyntaxError: 'return' outside function` | `return` appears outside a `def`. |
| `SyntaxError: 'break' outside loop` | `break` appears outside a `for` or `while` loop. `continue` gives the same message with its own name. |
| `SyntaxError: 'yield' outside function` | `yield` appears outside a `def`. |
| `SyntaxError: 'await' outside function` | `await` appears at the top level of a module. Inside an ordinary `def` the message is `'await' outside async function`. |
| `SyntaxError: nonlocal declaration not allowed at module level` | `nonlocal` is for nested functions only. |
| `SyntaxError: no binding for nonlocal '<name>' found` | No enclosing function has a variable of that name. |
| `SyntaxError: cannot delete function call` | `del` was given an expression that is not a name, attribute or item. |
| `SyntaxError: '<type>' is an illegal expression for augmented assignment` | `+=` and the other augmented assignments take a single target. |
| `SyntaxError: Expected one or more names after 'import'` | An `import` statement names no module. |
| `SyntaxWarning: 'return' in a 'finally' block` | This is a warning, not an error. `return`, `break` or `continue` in a `finally` clause discards any exception. With `-W error` it becomes a `SyntaxError`. |
| `SyntaxError: multiple exception types must be parenthesized when using 'as'` | Write `except (A, B) as e:`. |
| `SyntaxError: 'break', 'continue' and 'return' cannot appear in an except* block` | These statements are not allowed in an `except*` clause. |
| `SyntaxError: leading zeros in decimal integer literals are not permitted; use an 0o prefix for octal integers` | A number such as `0777` was written. Write `777` or `0o777`. |
| `SyntaxError: not a chance` | The joke answer to `from __future__ import braces`. |

### Indentation errors

| Message | Meaning and remedy |
|---|---|
| `IndentationError: unexpected indent` | A line is indented more than it should be, outside a new block. |
| `IndentationError: expected an indented block after '<statement>' statement on line <n>` | A header line ending with `:` has no indented block after it. Add the block, or `pass`. |
| `IndentationError: expected an indented block after function definition on line <n>` | The same, after a `def`. |
| `IndentationError: unindent does not match any outer indentation level` | A line is indented less, but not to the level of any enclosing block. |
| `TabError: inconsistent use of tabs and spaces in indentation` | A block mixes tabs and spaces. Indent with spaces only. |

## Errors while the program runs

### NameError and UnboundLocalError

| Message | Meaning and remedy |
|---|---|
| `NameError: name '<name>' is not defined` | The name is not bound in any scope. Check its spelling, and that it is assigned or imported before it is used. The traceback often adds `Did you mean: '<other>'?`. |
| `UnboundLocalError: cannot access local variable '<name>' where it is not associated with a value` | The function assigns to the name somewhere, which makes it local, but uses it before the assignment. Declare it `global` or `nonlocal` if the outer variable is meant. |

### TypeError

| Message | Meaning and remedy |
|---|---|
| `TypeError: can only concatenate str (not "int") to str` | `+` between a string and a number. Convert with `str()`, or use an f-string. |
| `TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'` | An operator was given types it does not support. A value of `None` often means a function returned nothing. |
| `TypeError: can't multiply sequence by non-int of type 'str'` | `*` between a sequence and something that is not an integer. |
| `TypeError: bad operand type for unary -: 'str'` | A unary operator on the wrong type. |
| `TypeError: '<' not supported between instances of 'int' and 'str'` | An order comparison between unrelated types, as in sorting a list of mixed types. |
| `TypeError: '<type>' object is not callable` | A value that is not a function was called, often because a name such as `list` or `str` was rebound. |
| `TypeError: '<type>' object is not iterable` | A `for` loop, `list()` or unpacking was given a value that cannot be iterated over. |
| `TypeError: cannot unpack non-iterable int object` | Unpacking, as in `x, y = 1`, of a value that is not iterable. |
| `TypeError: '<type>' object is not subscriptable` | `[]` was used on a value that has no items. |
| `TypeError: list indices must be integers or slices, not str` | A list was indexed with a string. A dictionary may have been meant. |
| `TypeError: '<type>' object does not support item assignment` | An item of an immutable object, such as a string or tuple, was assigned. |
| `TypeError: unhashable type: 'list'` | A mutable object was used as a dictionary key or set member. Use a tuple. |
| `TypeError: cannot use 'list' as a dict key (unhashable type: 'list')` | The same, for a dictionary lookup. |
| `TypeError: <function>() takes <n> positional arguments but <m> were given` | Too many positional arguments. A method defined without `self` also produces this. |
| `TypeError: <function>() missing <n> required positional argument: '<name>'` | An argument without a default was not given. |
| `TypeError: <function>() got an unexpected keyword argument '<name>'` | A keyword argument names no parameter. |
| `TypeError: <function>() got multiple values for argument '<name>'` | An argument was given both by position and by keyword. |
| `TypeError: object of type '<type>' has no len()` | `len()` of a value without a length. |
| `TypeError: '<type>' object cannot be interpreted as an integer` | A float or other value was given where an integer is needed, as in `range(2.5)`. |
| `TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'` | `int()` of a value it cannot convert. |
| `TypeError: can't concat str to bytes` | `+` between `bytes` and `str`. Encode or decode one of them. |
| `TypeError: a bytes-like object is required, not 'str'` | A binary file or function was given text. Encode it, or open the file in text mode. |
| `TypeError: write() argument must be str, not bytes` | A text file was given bytes. |
| `TypeError: not all arguments converted during string formatting` | `%` formatting had more values than conversions. |
| `TypeError: Object of type <type> is not JSON serializable` | `json.dumps()` of a type that JSON cannot represent. |

### ValueError

| Message | Meaning and remedy |
|---|---|
| `ValueError: invalid literal for int() with base 10: '<text>'` | The text is not an integer. Check input before converting, or catch the error. |
| `ValueError: could not convert string to float: '<text>'` | The text is not a number. |
| `ValueError: too many values to unpack (expected <n>, got <m>)` | Unpacking found more items than targets. |
| `ValueError: not enough values to unpack (expected <n>, got <m>)` | Unpacking found fewer items than targets. |
| `ValueError: list.remove(x): x not in list` | `remove()` of an item that is not present. |
| `ValueError: list.index(x): x not in list` | `index()` of an item that is not present. |
| `ValueError: substring not found` | `str.index()` of text that is not present. Use `find()`, which returns -1. |
| `ValueError: max() iterable argument is empty` | `max()` or `min()` of nothing. Give `default=`. |
| `ValueError: expected a positive input` | A function of `math` was given a value outside its domain. Other functions state which values they accept, as in `expected a nonnegative input, got -1.0` from `sqrt()` and `expected a number in range from -1 up to 1, got 2.0` from `acos()`. |
| `ValueError: Exceeds the limit (4300 digits) for integer string conversion` | An integer too long to convert to or from text. `sys.set_int_max_str_digits()` raises the limit. |
| `ValueError: I/O operation on closed file.` | A file was used after it was closed, often after its `with` block. |
| `ValueError: chr() arg not in range(0x110000)` | `chr()` of a value that is not a code point. |

### Lookup errors

| Message | Meaning and remedy |
|---|---|
| `IndexError: list index out of range` | An index past the end of a list. The same message is given for strings and tuples with their own names. |
| `IndexError: pop from empty list` | `pop()` of an empty list. |
| `KeyError: '<key>'` | A dictionary has no such key. Use `get()`, `in`, or `setdefault()`. |
| `KeyError: 'popitem(): dictionary is empty'` | `popitem()` of an empty dictionary. |

### AttributeError

| Message | Meaning and remedy |
|---|---|
| `AttributeError: '<type>' object has no attribute '<name>'` | The object has no attribute or method of that name. Check the spelling and the type. The traceback often adds `Did you mean: '<other>'?`. |
| `AttributeError: 'NoneType' object has no attribute '<name>'` | The value is `None`, often because a function or method such as `list.sort()` returned nothing. |
| `AttributeError: module '<module>' has no attribute '<name>'` | The module has no such name. A file of yours with the same name as a library module may be hiding it. |
| `AttributeError: property '<name>' of '<class>' object has no setter` | A read-only property was assigned. |
| `AttributeError: '<type>' object has no attribute '<name>' and no __dict__ for setting new attributes` | An attribute was assigned on an object that cannot accept new ones, such as one with `__slots__`. |

### Arithmetic errors

| Message | Meaning and remedy |
|---|---|
| `ZeroDivisionError: division by zero` | Division or remainder by zero, for integers or floats. |
| `OverflowError: (34, 'Result too large')` | A float result is too large to represent. |
| `OverflowError: int too large to convert to float` | An integer is too large for a float. |
| `OverflowError: cannot convert float infinity to integer` | `int()` or `round()` of an infinity. |

### Import errors

| Message | Meaning and remedy |
|---|---|
| `ModuleNotFoundError: No module named '<name>'` | No module of that name is on `sys.path`. Check its spelling, that a module of yours ends in `.py`, and the [modules this build lacks](../library/10-module-catalogue.md#modules-that-are-not-available). |
| `ModuleNotFoundError: No module named '_gdbm'` | The library module needs a part that this build does not have. The same form names `_dbm`. |
| `ImportError: cannot import name '<name>' from '<module>' (<file>)` | `from module import name` found no such name. |
| `ImportError: attempted relative import with no known parent package` | A relative import in a file run directly. Run it with `-m`. |

### Errors of files and the system

Each of these is a subclass of `OSError`, and its message starts with the Linux error number.

| Message | Meaning and remedy |
|---|---|
| `FileNotFoundError: [Errno 2] No such file or directory: '<path>'` | No file has that path. Perhaps a RISC OS name was given where a Linux path is needed, or the type suffix was omitted. |
| `PermissionError: [Errno 13] Permission denied: '<path>'` | The process is not permitted to use the file in that way. A locked file has no write permission. |
| `IsADirectoryError: [Errno 21] Is a directory: '<path>'` | A file operation on a directory, such as an application directory. |
| `NotADirectoryError: [Errno 20] Not a directory: '<path>'` | A directory operation on a file. |
| `FileExistsError: [Errno 17] File exists: '<path>'` | A file or directory to be made already exists. |
| `OSError: [Errno 39] Directory not empty: '<path>'` | `os.rmdir()` of a directory that has contents. Use `shutil.rmtree()`. |
| `OSError: [Errno 61] No data available` | `os.getxattr()` of an attribute the file does not have. |
| `OSError: [Errno 25] Inappropriate ioctl for device` | A terminal call on something that is not a terminal, such as `os.get_terminal_size()` under GraphTask. |
| `BrokenPipeError: [Errno 32] Broken pipe` | The program wrote to a pipe whose reader has gone. |
| `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x<hh> in position <n>: invalid start byte` | A file read as UTF-8 is in another encoding. Give `encoding="latin-1"`, or open it in binary mode. |
| `UnicodeEncodeError: 'ascii' codec can't encode character '<c>' in position <n>: ordinal not in range(128)` | Text with characters outside the encoding was written. Give an encoding that includes them, such as UTF-8. |

### Other run-time errors

| Message | Meaning and remedy |
|---|---|
| `RecursionError: maximum recursion depth exceeded` | Calls nested more than 1000 deep, usually a function that calls itself endlessly. |
| `RuntimeError: dictionary changed size during iteration` | Keys were added or removed while looping over a dictionary. Loop over `list(d)`. |
| `RuntimeError: No active exception to reraise` | `raise` alone, outside an `except` clause. |
| `StopIteration` | `next()` on an exhausted iterator, outside a `for` loop. Give `next()` a default. |
| `EOFError: EOF when reading a line` | `input()` found the end of input, after Ctrl-D in a task window. |
| `KeyboardInterrupt` | Escape was pressed. |
| `AssertionError` | An `assert` failed. |
| `MemoryError` | The process ran out of memory. |

## Messages from ROSLIN

These messages come from ROSLIN or from its parts, not from Python.

| Message | Where it appears | Meaning and remedy |
|---|---|---|
| `File 'Python3' not found` | The command line | `*Python3` was typed before the Filer had seen `!Python3`, so its `!Boot` has not defined the command. Open the directory that holds `!Python3`. |
| `There is no run action for files of type Python` | The Filer | A Python file was double-clicked before `!Python3` was booted. |
| `This came from the network. Move it out of Downloads before you run it.` | The Filer | A Python file inside `Downloads` cannot be run. Move it elsewhere. |
| `RuntimeError: this program is not in a game pane: drag it onto !GamePane or !GraphTask` | The program's traceback | `gamepane.attach()` was called in a task window of Edit, StrongED or `!Code`. Drag the file onto `!GamePane` or `!GraphTask`. |
| `taskwindow: cannot run its command line (<reason>)` | An editor's task window | The task window could not start its command line. |
| `Return code limit exceeded` | The command line | An exit status above `Sys$RCLimit`. |
| `<name> compiles` | `!Code`'s Output tab | Build found no syntax errors in the file. |
| `ok` or `failed (<n>)` at the right of a command | The Task window | The program ended, with the exit status 0 or `<n>`. |

## See also

- [Built-in exceptions](../library/09-exceptions.md)
- [Errors and exceptions](../language/10-exceptions.md)

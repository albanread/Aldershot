# Errors and error handling

A program can meet two kinds of failure. An error is a condition the program can expect and handle, such as a missing file. A function raises it, and a caller catches it. An abort is a mistake that cannot be handled, such as reading an empty `Optional`, and it stops the program. This chapter describes errors, the statements that raise and catch them, and how RISC OS errors reach a Mojo program on ROSLIN.

## The Error type

### Error

```
Error(message)
Error(value1, value2, ...)
```

`Error` is the standard error type. It contains a message. Its constructors take a `String`, a string literal, or several values that can be written as text, which it joins:

```mojo
def check_size(n: Int) raises:
    if n > 4096:
        raise Error("Too big: ", n, " bytes, the limit is 4096")
```

An `Error` is converted to its message with `String(e)` and printed with `print(e)`. Its method `get_stack_trace()` returns an `Optional[String]`, which on ROSLIN is always empty, because ROSLIN's runtime collects no stack traces.

The riscos package raises `Error` for every RISC OS error, with the RISC OS error's text as the message, for example `File 'Notes' not found` or `SWI &4D2C0 is not known on ROSLIN`. It keeps the error's number separately. See [last_error_number](../riscos/02-swi.md#last_error_number).

See also: [raise](#raise), [try](#try).

## raises

### raises

```
def name(arguments) raises -> Type:
def name(arguments) raises ErrorType -> Type:
```

A function that can raise an error, or that calls one that can without catching its error, must be declared `raises`. The compiler checks this:

- A `raise` in a function that is not `raises` and not inside a `try` causes the error `'raise' requires a surrounding 'try' block or the enclosing function to declare 'raises'`.
- A call to a raising function from one that is not `raises`, outside a `try`, causes the error `cannot call function that may raise in a context that cannot raise`, with the notes `try surrounding the call in a 'try' block` and `or mark surrounding function as 'raises'`.

`raises` on its own means the function raises `Error`. `raises T` names another error type, which may be any struct that conforms to `Writable` and `Movable`. The standard library does this. For example, `Dict.pop` raises `DictKeyError` and an iterator's `__next__` raises `StopIteration`.

```mojo
@fieldwise_init
struct ParseError(Writable, Movable):
    var line: Int


def parse(text: String) raises ParseError -> Int:
    if text.byte_length() == 0:
        raise ParseError(1)
    return text.byte_length()


def main():
    try:
        _ = parse("")
    except e:
        print("parse failed at line", e.line)
```

Constructors may be `raises` too, as [`File.open_in`](../riscos/03-files.md#file) is.

See also: [raise](#raise), [try](#try), [main](06-functions.md#main).

## raise

### raise

```
raise expression
```

Raises an error. The function stops, and the error passes to the nearest enclosing `try` that catches it, in this function or a caller. The expression is an `Error`, or a value of the type named after `raises`.

Inside an `except` block, `raise e^` raises the caught error again, moved out of `e`. The riscos package does this when it must free memory before passing an error on:

```
var p = alloc(n + 4)
try:
    _ = load_into(name, addr(p))
except e:
    free(p)
    raise e^
```

See also: [Error](#error), [raises](#raises), [try](#try).

## try

### try

```
try:
    block
except name:
    block
except:
    block
else:
    block
finally:
    block
```

Runs a block and handles the errors it raises.

| Part | Runs when |
|---|---|
| `try` | Always, first |
| `except name:` | The `try` block raised an error. `name` is bound to it |
| `except:` | The same, without a name for the error |
| `else` | The `try` block finished without an error |
| `finally` | Always, last, whether or not there was an error, and even when the block returns |

A `try` has one `except` part, written with or without a name. The `else` and `finally` parts are optional.

```mojo
def risky(n: Int) raises -> Int:
    if n < 0:
        raise Error("negative: ", n)
    return n * 2


def main():
    try:
        print(risky(4))
        print(risky(-1))
    except e:
        print("failed:", e)
    else:
        print("all worked")
    finally:
        print("done")
```

This prints `8`, then `failed: negative: -1`, then `done`.

See also: [raise](#raise), [with](05-statements.md#with).

## Errors that end the program

An error not caught anywhere ends the program:

```mermaid
flowchart TD
    raise["raise Error in a function"] --> caller{"Is the call inside a try block?"}
    caller -->|"yes"| exc["The except part runs"]
    exc --> fin["The finally part runs"]
    caller -->|"no"| up{"Is the caller main?"}
    up -->|"no"| caller2["The error passes to the next caller, which is declared raises"]
    caller2 --> caller
    up -->|"yes"| endp["The program prints the error and exits with status 1"]
```


- An error that leaves a `main` declared `raises` prints `Unhandled exception caught during execution: ` and its text on standard error, and the program exits with status 1. See [main](06-functions.md#main).
- An abort stops the program immediately. Aborts are caused by mistakes such as `Optional.value()` on an empty `Optional`, an index outside a list when bounds are checked, or an `assert` that fails.

## RISC OS errors on ROSLIN

A RISC OS error is a block of memory that contains a 32-bit error number followed by text terminated by a zero byte. A SWI called with the X bit set returns the address of such a block when it fails. ROSLIN's back end for Mojo programs answers each SWI and returns such a block when it fails. The riscos package converts these to Mojo errors in three ways, depending on how the SWI is called.

| How the SWI is called | What a failure does |
|---|---|
| [`swi`](../riscos/02-swi.md#swi), [`call`](../riscos/02-swi.md#call) and the hand-written modules (`files`, `system`, `desktop` and the rest) | Raises an `Error` with the RISC OS text. The program can catch it |
| [`swi_x`](../riscos/02-swi.md#swi_x) and [`swi_fast`](../riscos/02-swi.md#swi_fast) | Returns the error block's address, or 0. Nothing is raised |
| A generated binding, such as `os.read_monotonic_time` or `wimp.create_window` | Ends the program, as a SWI without the X bit does on RISC OS |

When a generated binding fails, ROSLIN's `rmj_gate` writes `<SWI name>: <message> (error &<number>)` on standard error, shows the message in an error box titled `Error`, and ends the program with status 1. This is also what happens to a generated binding for a SWI that ROSLIN does not provide. See [SWIs on ROSLIN](../riscos/12-swis-on-roslin.md).

A desktop program built on [`riscos.desktop`](../riscos/07-desktop-applications.md) does not end when a handler raises. Instead, `Desktop.run` reports the error in an error box and continues polling, as most RISC OS applications do.

```mojo
from riscos import files


def main():
    try:
        var text = files.load_text("<Obey$Dir>.Missing")
        print(text)
    except e:
        print("Could not load:", e)
```

## Standard error types

| Type | Raised by |
|---|---|
| `Error` | Most functions, and every riscos module |
| `StopIteration` | An iterator's `__next__` at the end. A `for` loop catches it |
| `DictKeyError` | `Dict.pop(key)` for a missing key |
| `EmptyDictError` | `Dict.popitem()` on an empty dictionary |
| `EmptyOptionalError` | Some `Optional` operations on an empty `Optional` |

Reading a missing key with `d[key]` raises an error, so a function that does so is declared `raises` or wraps the read in `try`. [`Dict.get`](../library/04-collections.md#dictget) returns an `Optional` instead.

## See also

- [Functions](06-functions.md)
- [riscos.swi](../riscos/02-swi.md)
- [Error messages](../appendix/01-error-messages.md)

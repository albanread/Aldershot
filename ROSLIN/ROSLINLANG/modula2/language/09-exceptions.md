# Exceptions and termination

An exception is an event that interrupts the normal course of a program, such as an array index out of range or an error that a library procedure reports. When an exception is raised, the program leaves the statements it is running and looks for a handler, first in the `EXCEPT` part of the procedure or module body, then in that of its caller, and so on. If no handler is found, the program ends. This chapter describes the exception handling of ISO Modula-2 as this implementation provides it, and how a program ends.

## The parts of a body

The body of a procedure or a module may have two extra parts:

```
BEGIN
  statementSequence
[ EXCEPT
  statementSequence ]
[ FINALLY
  statementSequence ]
END name
```

```modula2
PROCEDURE Drain (q: Queues.Queue);
BEGIN
  LOOP WriteInt(Queues.Take(q), 4) END
EXCEPT
  WriteLn; WriteString("the queue is empty"); WriteLn;
  RETURN
FINALLY
  WriteString("Drain is done"); WriteLn
END Drain;
```

### EXCEPT

```
EXCEPT statementSequence
```

The exception handler of a body. It runs when an exception is raised by the body's statements, or by any procedure they call, and is not handled there. Inside the handler the program is in the exceptional state, so `EXCEPTIONS.IsExceptionalExecution()` is `TRUE`, and the `EXCEPTIONS` procedures identify the exception.

The handler ends in one of these ways:

| How the handler ends | What follows |
|---|---|
| `RETURN` | The exception is handled. The procedure returns to its caller, after its `FINALLY` part. |
| It reaches its end | The exception is handled. The `FINALLY` part runs, and the procedure returns normally. |
| `RETRY` | The exception is handled, and the body runs again from its start. |
| It raises an exception | The new exception is passed to the caller's handler. |

In ISO Modula-2, a handler that reaches its end without `RETURN` or `RETRY` passes the exception on. In this implementation the exception is then handled. End a handler with `RETURN` to write programs that behave the same on both.

A handler cannot be written for one exception only. The `EXCEPT` part may be divided into arms with names before a colon, as other dialects allow, but the names are not tested and the arms all run in order. Write one handler, and test the exception inside it:

```modula2
EXCEPT
  IF Queues.IsEmptyError() THEN
    WriteString("empty"); WriteLn; RETURN
  END;
  EXCEPTIONS.RAISE(other, 1, "not mine")   (* pass on another exception *)
```

See also: [EXCEPTIONS](../library/08-exceptions-and-storage.md#exceptions).

### FINALLY

```
FINALLY statementSequence
```

The finalisation part of a body. In a procedure it runs when the body or its handler has finished, whether or not an exception was raised. If an exception was raised and not handled, the `FINALLY` part runs and the exception is then passed to the caller.

In a module body the `FINALLY` part runs once, when the program ends. [Modules](08-modules.md#the-order-of-initialisation) describes the order.

```modula2
MODULE Exceptions;
IMPORT EXCEPTIONS;
FROM STextIO IMPORT WriteString, WriteLn;
VAR src: EXCEPTIONS.ExceptionSource;
BEGIN
  EXCEPTIONS.AllocateSource(src);
  EXCEPTIONS.RAISE(src, 9, "nine")
FINALLY
  WriteString("finally ran"); WriteLn
END Exceptions.
```

This program prints `finally ran`, then the report of the unhandled exception.

### RETRY

```
RETRY
```

Allowed only in an `EXCEPT` part. It ends the exceptional state and runs the body again from its first statement. The procedure's local variables keep the values they had, so a handler that retries should change something first, or count its attempts in a variable that survives.

See also: [RETRY in Statements](06-statements.md#retry).

## How a handler is found

The diagram shows what happens when an exception is raised inside a procedure body.

```mermaid
flowchart TD
    A["An exception is raised"] --> B{"Does this body have an EXCEPT part?"}
    B -- yes --> C["Run the EXCEPT part"]
    C --> D{"Did it end with RETRY or RETURN?"}
    D -- RETRY --> E["Run the body again from its start"]
    D -- "RETURN or the end of the part" --> F["The exception is handled"]
    F --> G["Run the FINALLY part and leave the body"]
    B -- no --> H["Run the FINALLY part"]
    H --> I{"Is there a caller?"}
    I -- yes --> B
    I -- no --> J["Unhandled: run the finalisers and end with status 1"]
```

## Raising exceptions

A program raises its own exception with an [exception source](../glossary.md#e), a number and a message:

1. Declare a variable of type `EXCEPTIONS.ExceptionSource`, usually in the module that raises the exception.
2. Give it a unique value with `EXCEPTIONS.AllocateSource` in the module's body.
3. Raise the exception with `EXCEPTIONS.RAISE(source, number, message)`.
4. In a handler, test `EXCEPTIONS.IsCurrentSource(source)`, read the number with `EXCEPTIONS.CurrentNumber(source)` and the message with `EXCEPTIONS.GetMessage`.

```modula2
IMPLEMENTATION MODULE Stacks;
IMPORT EXCEPTIONS;
VAR empty: EXCEPTIONS.ExceptionSource;
...
PROCEDURE Pop (s: Stack): INTEGER;
BEGIN
  IF s^.top = 0 THEN EXCEPTIONS.RAISE(empty, 1, "Stacks.Pop: the stack is empty") END;
  ...
END Pop;

PROCEDURE IsEmptyError (): BOOLEAN;
BEGIN RETURN EXCEPTIONS.IsCurrentSource(empty) END IsEmptyError;

BEGIN
  EXCEPTIONS.AllocateSource(empty)
END Stacks.
```

A module that offers exceptions usually exports a procedure like `IsEmptyError`, so its users can test for its exceptions without seeing its source.

The message is limited to 256 bytes.

Other ways to raise an exception:

- `GeneralUserExceptions.RaiseGeneralException(problem, "text")` raises one of two general exceptions, `problem` and `disaster`.
- `SYSTEM.THROW(n)` raises the language exception with number `n`.
- `ASSERT(condition)` raises an exception when the condition is `FALSE`.
- `SWI.Call` and `SWI.CallName` raise an exception when a SWI returns an error. Its source is `SWI.Source()`, its number is the RISC OS error number and its message is the error's text.
- Library modules raise their own exceptions, which each module's `Is...Exception` procedure recognises, for example `RealMath.IsRMathException()` after `RealMath.sqrt(-1.0)`.

## Language exceptions

The compiler adds checks to the program that raise the ISO language exceptions of the module `M2EXCEPTION`. A handler can distinguish them with `M2EXCEPTION.IsM2Exception()` and `M2EXCEPTION.M2Exception()`.

| Exception | Ordinal | Raised when | Message |
|---|---|---|---|
| `indexException` | 0 | An array index is outside the array's bounds, or above `HIGH` of an open array | `array index out of range` |
| `caseSelectException` | 2 | A `CASE` selector matches no label and there is no `ELSE` | `CASE selector matched no label` |
| `invalidLocation` | 3 | A pointer that is `NIL` is dereferenced | `M2 exception` |
| `wholeDivException` | 6 | A whole number is divided by zero with `DIV`, `MOD`, `REM` or `/` | `division by zero` |

The other values of `M2EXCEPTION.M2Exceptions` exist but the compiler does not raise them. In particular, there is no check of subrange assignments (`rangeException`) and no check of whole-number overflow (`wholeValueException`).

```modula2
MODULE Bounds;
IMPORT M2EXCEPTION;
FROM STextIO IMPORT WriteString, WriteLn;
VAR a: ARRAY [0..9] OF INTEGER; i: INTEGER;

PROCEDURE Fill;
BEGIN
  FOR i := 0 TO 10 DO a[i] := i END
EXCEPT
  IF M2EXCEPTION.IsM2Exception() AND
     (M2EXCEPTION.M2Exception() = M2EXCEPTION.indexException) THEN
    WriteString("index out of range"); WriteLn
  END;
  RETURN
END Fill;

BEGIN
  Fill
END Bounds.
```

## Assertions

```
ASSERT(condition)
ASSERT(condition, value)
```

`ASSERT` raises an exception when the condition is `FALSE`. An unhandled assertion is reported as `failed ASSERT`. The second argument is accepted and not used. [ASSERT](../library/01-standard-identifiers.md#assert) describes the procedure.

## The GUARD exception

A `GUARD` statement whose selector matches no arm, and which has no `ELSE`, raises an exception with the message `GUARD selector matched no arm`. It has its own source, distinct from `M2EXCEPTION`.

## Unhandled exceptions

An exception that is not handled ends the program. Before it ends:

1. The `FINALLY` parts of the procedures being left run, innermost first.
2. The module finalisers run, in the reverse order of initialisation.
3. The run-time system prints one line, then the command prints its own:

```
unhandled exception in Exceptions: source 2 number 9: nine
Modula-2: the program stopped with an error
```

The line names the module whose body was running, and describes the exception:

| Description | Exception |
|---|---|
| `M2EXCEPTION.indexException` and the other names | A language exception |
| `failed ASSERT` | An `ASSERT` |
| `GUARD selector matched no arm` | A `GUARD` |
| `source S number N` | An exception from `EXCEPTIONS.RAISE`, from a library module or from a SWI |

The message of the exception, if it has one, follows after a colon. An exception in a module's `FINALLY` part is reported as `unhandled exception in M (finalization): ...`.

The program's exit status is 1.

## How a program ends

| Event | Finalisers run | Exit status |
|---|---|---|
| The program module's body ends | Yes | 0 |
| `HALT` | Yes | 1 |
| `HALT(n)` | Yes | `n` AND 255 |
| An unhandled exception | Yes | 1 |
| A memory fault | No | 1 |
| The program is killed | No | Not defined by the program |

`HALT` raises no exception and runs no `EXCEPT` part. It ends the program immediately, apart from running the finalisers. While the finalisers run, `TERMINATION.IsTerminating()` is `TRUE`, and after `HALT`, `TERMINATION.HasHalted()` is `TRUE`.

```modula2
IF res # SeqFile.opened THEN
  WriteString("cannot write"); WriteLn; HALT(1)
END
```

See also: [HALT](../library/01-standard-identifiers.md#halt), [TERMINATION](../library/08-exceptions-and-storage.md#termination).

## See also

- [EXCEPTIONS and M2EXCEPTION](../library/08-exceptions-and-storage.md)
- [The Modula2 command](../guide/02-the-modula2-command.md#unhandled-exceptions)
- [Statements](06-statements.md)

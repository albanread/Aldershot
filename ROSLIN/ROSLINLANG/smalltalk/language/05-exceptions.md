# Errors and exceptions

When something goes wrong, Smalltalk code signals an exception, which is an object that describes what happened. A caller that expects the problem handles it with `on:do:`, and a caller that does not lets it pass outwards. An exception that nobody handles ends the computation and is reported. This chapter describes signalling, handling, the handler's choices, clean-up, and what happens to unhandled errors in the IDE and in programs. The classes are in [exception classes](../library/07-exceptions.md).

## Signalling

### signal

```smalltalk
Error signal: 'the text'
ZeroDivide signal
self error: 'the text'
(KeyNotFound new key: k) signal: 'no such key'
```

Sent to an exception class, `signal` and `signal:` create an instance and signal it. Sent to an instance, they signal that instance. `self error: 'text'` signals an `Error`. The world's own failures also signal exceptions: a message not understood, a division by zero, an index out of range, a missing key, and Escape (see [what the library signals](../library/07-exceptions.md#what-the-library-signals)).

## Handling

### on:do:

```smalltalk
[ protected code ] on: ExceptionClass do: [ :ex | handler code ]
```

`on:do:` evaluates the protected block. If an exception that is a kind of the class is signalled while it runs, at any depth, the handler block runs with the exception, and the handler's value becomes the value of `on:do:`. If no exception is signalled, the value is the protected block's.

```smalltalk
| r |
r := [ 10 / 0 ] on: ZeroDivide do: [ :e | Transcript showCr: e messageText. 0 ].
r      "0, after showing division by zero"
```

Handlers nest. The search starts with the innermost and takes the first whose class matches, so `on: Error do:` catches every error and `on: ZeroDivide do:` only that one. To catch several classes, nest handlers or catch a common superclass.

```smalltalk
[ [ dict at: key ] on: ZeroDivide do: [ :e | 0 ] ]
    on: Error do: [ :e | Transcript showCr: 'failed: ' , e messageText. nil ]
```

The handler runs where the exception was signalled, so the methods between the signal and the `on:do:` are still active while it runs. When the handler finishes, they are unwound, their `ensure:` blocks run, and `on:do:` answers.

The search for a handler proceeds outwards from the signal:

```mermaid
flowchart TD
    S["An exception is signalled"] --> H{"Is there an enclosing on:do: not yet tried?"}
    H -- "no" --> U["The exception is sent unhandled"]
    H -- "yes" --> M{"Is the exception a kind of its class?"}
    M -- "no" --> H
    M -- "yes" --> R["The handler block runs, with the stack still in place"]
    R --> C{"What does the handler do?"}
    C -- "ends, or return:" --> W["Unwind, run ensure: blocks, on:do: answers"]
    C -- "resume:" --> G["The signal answers and the code goes on"]
    C -- "pass or outer" --> H
    C -- "retry" --> P["Unwind and run the protected block again"]
```

### The handler's choices

| Message | What happens |
|---|---|
| (the handler just ends) | `on:do:` answers the handler's value |
| `ex return: value` | `on:do:` answers the value |
| `ex return` | `on:do:` answers `nil` |
| `ex retry` | The protected block runs again, with the handler in place |
| `ex pass` | The exception is passed to the next handler outwards |
| `ex outer` | Like `pass`, but if that handler resumes, the value is returned here |
| `ex resume: value` | The `signal` expression answers the value and the signalling code continues. Only for a resumable exception |
| `ex signal` | Signals the exception again, from the handler |

`messageText` answers the exception's text, `description` its class's default text, and `class` what kind it is.

### Resumable exceptions

An `Error` is not resumable, so the code that signalled it cannot continue. A `Warning` is resumable. Its handler can `resume:` it with a value that the signal answers. With no handler at all, a `Warning` shows `Warning: ` and its text in the Transcript and answers `nil`.

```smalltalk
Object subclass: Config [
    Config class >> port [
        ^(Warning signal: 'no port given') ifNil: [ 8080 ]
    ]
]

Config port.                                                "8080, after the warning"
[ Config port ] on: Warning do: [ :w | w resume: 9000 ]     "9000"
```

## Cleaning up

### ensure:

```smalltalk
[ work ] ensure: [ clean up ]
[ work ] ifCurtailed: [ clean up only on failure ]
```

`ensure:` runs its argument after the receiver however the receiver ends: normally, by a `^` out of it, or by an error that unwinds through it. `ifCurtailed:` runs its argument only when the receiver does not end normally. Use them to close files and sockets.

```smalltalk
| f |
f := PosixFile openForRead: path.
f isNil ifTrue: [ ^self error: 'cannot open ' , path ].
[ ^f readAll ] ensure: [ f close ]
```

## Unhandled errors

An exception with no handler is sent `unhandled`. For an `Error`, this reports `Error: ` and the text, and ends the computation. The methods in between are unwound and their `ensure:` blocks run.

| Where | What you see |
|---|---|
| A Workspace's Do it, Print it or Inspect it | `Error: ` and the text in the Transcript, followed by the stack from the error down to the Do it. The Workspace continues |
| A handler of a window, in the IDE or a program | `Error: ` and the text in the Transcript. The window continues |
| A program's compile or `start` | An error box with the text and the method it came from, such as `does not understand foo (in Hello class>>start:)`. The program ends |
| A compile error in a program | An error box with the file's name, the line, the column and the message. The program ends |
| A program in a pane | The text printed in the pane |

A Print it of an expression whose `printString` fails inserts `<`, the error's text and `>`.

### Compile errors

A Do it or a file that does not compile is not run. The error message gives the position, as `parse error: <input>:LINE:COL: error: MESSAGE` for a syntax error and `compile error: ...` for an error found while compiling, such as an undeclared variable. [Error messages](../appendix/01-error-messages.md) lists them.

### Interrupting

Escape, pressed in a Smalltalk window, signals an `Error` with the text `Interrupted (Escape)` in whatever is running. A loop that never ends can be stopped in this way. However, a handler for `Error` around it would also catch the interrupt.

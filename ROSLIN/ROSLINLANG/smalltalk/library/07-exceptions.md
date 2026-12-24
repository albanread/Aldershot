# Exception classes

An exception is an object that describes something that went wrong, or something a caller may want to know. Code signals an exception, and a handler set up with `on:do:` catches it. [Errors and exceptions](../language/05-exceptions.md) describes how signalling, handling, unwinding and resumption work. This chapter describes the classes.

```mermaid
flowchart TD
    E["Exception"] --> ER["Error"]
    E --> W["Warning"]
    ER --> Z["ZeroDivide"]
    ER --> MNU["MessageNotUnderstood"]
    ER --> K["KeyNotFound"]
    ER --> IX["IndexOutOfBounds"]
    ER --> IA["InvalidArgument"]
    ER --> TF["TestFailure"]
```

## What the library signals

| Situation | Exception | Message text |
|---|---|---|
| `self error: 'text'` | `Error` | the text |
| A message with no method | `MessageNotUnderstood` | `does not understand` and the selector |
| `/` by zero, and `ZeroDivide` signals in `Fraction` and `LargeInteger` | `ZeroDivide` | `division by zero` |
| `Array` and `String` `at:` or `at:put:` outside the bounds | `IndexOutOfBounds` | `index out of range: ` and the index |
| `Dictionary at:` of a missing key | `Error` | `key not found` |
| `OrderedCollection at:` outside the bounds | `Error` | `index out of range` |
| Escape pressed in a Smalltalk window | `Error` | `Interrupted (Escape)` |
| A failed `TestCase` assertion | `TestFailure` | what the assertion reports |

## Exception

### Exception

- Superclass: `Object`.
- Instance variables: `messageText`, `handlerReturn`, `handlerRetry`, `handlerResume`.
- Class variables: `Handlers`, `RetryToken`.
- Defined in: `78_exceptions.mst`.

`Exception` is the root of the exception classes. Its class side signals new instances, and its instance side carries the message text and the verbs a handler uses. Handlers are kept in a stack in the class variable `Handlers`, innermost last, which every exception class shares.

#### signal

```smalltalk
AnExceptionClass signal
AnExceptionClass signal: 'text'
anException signal
anException signal: 'text'
```

Signals the exception by finding the innermost handler whose class the exception is a kind of, and running it. While the handler runs, it and every handler inside it are excluded from the search, so an exception signalled by the handler is passed to the next handler outwards. If there is no handler at all, the exception is sent `unhandled`.

```smalltalk
withdraw: n [
    n > balance ifTrue: [ ^InvalidArgument signal: 'not enough money' ].
    balance := balance - n
]
```

#### messageText

```smalltalk
anException messageText
anException messageText: aString
anException description
```

`messageText` answers the text given when the exception was signalled, or `nil`. `description` answers the class's default text. `report` answers the message text when there is one, otherwise the description.

#### return:

```smalltalk
ex return: aValue
ex return
```

Ends the handler, and the `on:do:` answers the value. A handler that ends without using one of the verbs does the same with its last value.

#### retry

```smalltalk
ex retry
```

Ends the handler and evaluates the protected block again, with the handler in place. It loops, so a retry uses no extra stack.

```smalltalk
| tries r |
tries := 0.
r := [ tries := tries + 1. tries < 3 ifTrue: [ self error: 'busy' ]. tries ]
    on: Error do: [ :e | e retry ].
r     "3"
```

#### pass

```smalltalk
ex pass
ex outer
```

`pass` hands the exception to the next handler outwards, as if this handler were not there. `outer` does the same, but when the outer handler resumes, control returns to this handler with the value.

#### resume:

```smalltalk
ex resume: aValue
ex resume
```

Ends the handler and makes the `signal` expression answer the value, so that the code that signalled continues. Only a resumable exception, such as a `Warning`, can be resumed.

Errors: resuming an exception that is not resumable signals an `Error` with the text of the class name and ` is not resumable`. Using any verb outside a handler signals an `Error`, such as `retry outside a handler`.

Class side of `Exception`:

| Message | What it does |
|---|---|
| `new` | Answers a new exception with no message text. |
| `signal` | Signals a new instance of the class. |
| `signal: aString` | Signals a new instance with the given message text. |

Internal methods, used by the class itself: `findHandlerFor:`, `handlers`, `handlersFrom:`, `popHandlerTo:`, `pushHandler:block:`, `pushHandler:block:return:retry:`, `restoreHandlers:`, `retryToken`.

Instance side of `Exception`:

| Message | What it does |
|---|---|
| `description` | Answers the default text, `An exception occurred`, which is used when there is no message text. |
| `isResumable` | Answers false. A resumable exception answers true. |
| `messageText` | Answers the message text, or `nil`. |
| `messageText: aString` | Sets the message text and answers the receiver. |
| `outer` | Signals the exception again to the handlers outside the current one and answers what they answer. |
| `pass` | Hands the exception to the next handler outwards, whose action stands. |
| `printOn: aStream` | Writes the class name and, if there is one, `: ` and the message text. |
| `report` | Answers the message text, or `description` when there is none. |
| `resume` | Answers `resume: nil`. |
| `resume: aValue` | Ends the handler and makes the expression that signalled answer the argument. An exception that is not resumable signals an `Error` instead. |
| `retry` | Ends the handler and evaluates the protected block again, with the handler in place. |
| `return` | Answers `return: nil`. |
| `return: aValue` | Ends the handler, and the `on:do:` answers the argument. |
| `signal` | Looks for the innermost handler for the exception and runs it. If there is no handler, it sends `unhandled`. |
| `signal: aString` | Sets the message text and signals. |
| `unhandled` | Reports `Error: ` and the text, and ends the computation. |

### Error

- Superclass: `Exception`.
- Defined in: `78_exceptions.mst`.

`Error` is the class of failures, which are conditions after which the code that signalled cannot continue. `Object>>error:` signals one. An `Error` is not resumable. With no handler, it ends the computation and reports `Error: ` and its text.

Instance side of `Error`:

| Message | What it does |
|---|---|
| `description` | Answers `An error occurred`. |

### ZeroDivide

- Superclass: `Error`.
- Defined in: `78_exceptions.mst`.

Signalled by a division by zero.

```smalltalk
[ 1 / 0 ] on: ZeroDivide do: [ :e | e messageText ]    "'division by zero'"
```

Instance side of `ZeroDivide`:

| Message | What it does |
|---|---|
| `description` | Answers `Division by zero`. |

### MessageNotUnderstood

- Superclass: `Error`.
- Instance variables: `message`, `receiver`.
- Defined in: `78_exceptions.mst`.

Signalled by `Object>>doesNotUnderstand:` when a message has no method. The exception holds the `Message` and the receiver.

```smalltalk
[ 3 frobnicate ] on: MessageNotUnderstood do: [ :e | e message selector ]   "#frobnicate"
```

Instance side of `MessageNotUnderstood`:

| Message | What it does |
|---|---|
| `description` | Answers `Message not understood`. |
| `message` | Answers the `Message` that was not understood. |
| `receiver` | Answers the object that did not understand it. |

Internal methods, used by the class itself: `message:`, `receiver:`.

### KeyNotFound

- Superclass: `Error`.
- Instance variables: `key`.
- Defined in: `78_exceptions.mst`.

Signalled by `Object>>signalKeyNotFound:`, with the missing key. `Dictionary at:` signals a plain `Error` instead.

Instance side of `KeyNotFound`:

| Message | What it does |
|---|---|
| `description` | Answers `Key not found`. |
| `key` | Answers the key that was missing. |

Internal methods, used by the class itself: `key:`.

### IndexOutOfBounds

- Superclass: `Error`.
- Instance variables: `index`.
- Defined in: `78_exceptions.mst`.

Signalled by `Array` and `String` `at:` and `at:put:` with an index outside the bounds. The exception holds the index.

Instance side of `IndexOutOfBounds`:

| Message | What it does |
|---|---|
| `description` | Answers `Index out of bounds`. |
| `index` | Answers the index that was out of range. |

Internal methods, used by the class itself: `index:`.

### InvalidArgument

- Superclass: `Error`.
- Defined in: `78_exceptions.mst`.

An `Error` for a program to signal when an argument is not acceptable.

Instance side of `InvalidArgument`:

| Message | What it does |
|---|---|
| `description` | Answers `Invalid argument`. |

### Warning

- Superclass: `Exception`.
- Defined in: `78_exceptions.mst`.

A `Warning` is a resumable exception. With no handler, it shows `Warning: ` and its text in the Transcript, and `signal` answers `nil` so that the computation continues. A handler can `resume:` it with a value.

```smalltalk
| v |
v := [ (Warning signal: 'using the default') ifNil: [ 10 ] ]
    on: Warning do: [ :w | w resume: 20 ].
v     "20"
```

Instance side of `Warning`:

| Message | What it does |
|---|---|
| `description` | Answers `Warning`. |
| `isResumable` | Answers true. |
| `unhandled` | Shows `Warning: ` and the text in the Transcript and answers `nil`, so that the computation continues. |

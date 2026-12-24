# Workers

A **worker** is a function that runs on its own thread, at the same time as the rest of the program. The program starts it with `SPAWN`, which returns immediately with a **future**, a handle to a result that is not yet ready. `AWAIT` waits for the result. While a worker runs, it and the program can send each other messages.

Workers are isolated, so a worker sees only its parameters and its own variables. All data passes between threads as copies. This keeps workers safe without locks.

```mermaid
sequenceDiagram
    participant P as Program
    participant W as Worker
    P->>W: SPAWN Work(args)
    P->>W: SEND f, value
    W->>P: SEND PARENT, value
    W-->>P: RETURN result
    P->>P: AWAIT f
```

## Defining and starting workers

A worker is defined once, like a function, and can be started many times. Each start returns a separate future.

### WORKER

```
WORKER Name(parameter AS type, ...) [AS type]
    statements
    RETURN expression
END WORKER
```

`WORKER` defines a worker. It is written like a [FUNCTION](05-procedures.md#function) and ends with `END WORKER` or `ENDWORKER`. It returns one value with `RETURN`. A worker declared without `AS type` returns nothing.

A worker may use local variables, all the control statements, arithmetic, calls of other functions and procedures, `PRINT` and `CONSOLE`, and the messaging statements below. `PRINT` statements that run at the same time on different threads can mix on the screen, item by item. To keep lines whole, send the text to the program and let the program print it.

A procedure that a worker calls can use `SHARED` variables, which are then the program's own. Nothing stops the two threads from using such a variable together, so the program must not use it between `SPAWN` and `AWAIT`. A message is the safer way to return a value.

The compiler rejects a worker that does any of the following:

| Not allowed in a worker | Message |
|---|---|
| Using a global variable | `Workers cannot access global variables (isolation violation)` |
| `SHARED` | `SHARED not allowed inside a WORKER (workers are isolated)` |
| `GLOBAL` | `GLOBAL not allowed inside a WORKER (workers are isolated)` |
| `INPUT` | `INPUT not allowed inside a WORKER (no I/O in isolated threads)` |
| File statements | `File I/O not allowed inside a WORKER` |
| Graphics or sound statements | `Graphics/sprites/audio commands not allowed inside a WORKER` |
| `SPAWN` | `SPAWN not allowed inside a WORKER (no nested workers)` |
| `CANCEL` | `CANCEL not allowed inside a WORKER (no nested worker control)` |
| A `WORKER` inside a worker | `WORKER cannot be nested inside another WORKER` |
| A `BYREF` parameter | `WORKER parameters cannot be BYREF (workers are isolated)` |
| `END` | `END cannot be used in a WORKER: use RETURN` |
| `RETURN value` in a worker with no type | `SUB/void WORKER cannot RETURN a value` |

```fasterbasic
WORKER Square(x AS DOUBLE) AS DOUBLE
    RETURN x * x
END WORKER

f = SPAWN Square(12)
PRINT AWAIT f               ' prints 144
```

Errors: `Expected worker name after WORKER`, `Duplicate WORKER/FUNCTION declaration`, `END cannot be used in a WORKER: use RETURN`, `Expected WORKER after END in a WORKER`.

See also: [SPAWN](#spawn), [AWAIT](#await), [FUNCTION](05-procedures.md#function).

### SPAWN

```
future = SPAWN Name(arguments)
```

`SPAWN` copies the arguments, starts the worker on a new thread and returns a future immediately. Keep the future in a `DOUBLE` variable. A worker takes at most 8 arguments.

```fasterbasic
WORKER SumTo(n AS DOUBLE) AS DOUBLE
    DIM s AS DOUBLE, i AS DOUBLE
    FOR i = 1 TO n
        s = s + i
    NEXT i
    RETURN s
END WORKER

DIM f AS DOUBLE, g AS DOUBLE
f = SPAWN SumTo(1000)
g = SPAWN SumTo(2000)
PRINT AWAIT f; " "; AWAIT g
```

Errors: `Expected worker name after SPAWN`, `Expected ')' after SPAWN arguments`.

See also: [WORKER](#worker), [AWAIT](#await), [READY](#ready).

### AWAIT

```
AWAIT future
```

`AWAIT` waits until the worker has finished, and returns its result. It also frees the future and any messages still waiting in it, so a future can be awaited only once. Using it again in any statement that takes a future raises error 5, `Illegal function call`.

```fasterbasic
WORKER Slow(n AS DOUBLE) AS DOUBLE
    DIM i AS DOUBLE, s AS DOUBLE
    FOR i = 1 TO n
        s = s + 1 / i
    NEXT i
    RETURN s
END WORKER

f = SPAWN Slow(1000000)
PRINT "Working..."
PRINT AWAIT f
```

See also: [SPAWN](#spawn), [READY](#ready), [CANCEL](#cancel).

### READY

```
READY(future)
```

`READY` returns 1 if the worker has finished and 0 if it is still running. It does not wait.

```fasterbasic
f = SPAWN SumTo(100000000)
DO WHILE NOT READY(f)
    PRINT ".";
    WAIT 0.1
LOOP
PRINT AWAIT f
```

Errors: `Expected '(' after READY`, `Expected ')' after READY argument`.

See also: [AWAIT](#await).

## Passing arrays and types

Numbers and strings are passed to a worker unchanged. Arrays and values of a user-defined type are packed first with `MARSHALL`.

### MARSHALL

```
blob = MARSHALL(variable)
```

`MARSHALL` makes a self-contained copy of an array or of a user-defined type value, for passing to a worker. Declare the variable that holds it `AS MARSHALLED`. Numbers and strings are passed to workers directly and need no marshalling.

```fasterbasic
DIM readings(100) AS DOUBLE
FOR i = 1 TO 100 : readings(i) = i / 10 : NEXT
DIM packed AS MARSHALLED
packed = MARSHALL(readings)    ' a copy that a worker can take
```

Errors: `Expected '(' after MARSHALL`, `Expected variable name in MARSHALL(variable)`, `Expected ')' after MARSHALL variable`.

See also: [UNMARSHALL](#unmarshall).

### UNMARSHALL

```
UNMARSHALL target, blob
```

`UNMARSHALL` copies the data in a marshalled blob into a variable of the same shape, and frees the blob.

```fasterbasic
WORKER Total(packed AS MARSHALLED) AS DOUBLE
    DIM v(10) AS DOUBLE
    UNMARSHALL v, packed
    RETURN SUM(v())
END WORKER

DIM a(10) AS DOUBLE
FOR i = 1 TO 10 : a(i) = i : NEXT
DIM blob AS MARSHALLED
blob = MARSHALL(a)
f = SPAWN Total(blob)
PRINT AWAIT f               ' prints 55
```

Errors: `Expected target variable name after UNMARSHALL`, `Expected ',' between target and source in UNMARSHALL`.

See also: [MARSHALL](#marshall), [whole-array expressions](06-arrays.md#whole-array-expressions).

## Messages

A running worker and the program can send each other values. Each direction has a queue of 256 messages. A message is a copy, so the sender and the receiver never share it.

### SEND

```
SEND future, expression
SEND PARENT, expression
```

`SEND` adds a copy of a value to a queue. The program sends to a worker through its future, and a worker sends to the program with `PARENT`. `SEND` waits only when the queue is full.

A message has the type of the value that is sent. A whole number is sent as an integer, however it is written (both `21` and `21.0`), and so is an integer variable ([Types and variables](02-types-and-variables.md)). A `DOUBLE` is sent as a double, that is, a variable declared `AS DOUBLE`, one with no suffix and no `AS`, or a number that is not whole. A plain `RECEIVE` accepts only a double, which is why the example assigns 21 to a `DOUBLE` variable first.

```fasterbasic
WORKER Echo() AS DOUBLE
    DIM v AS DOUBLE
    v = RECEIVE(PARENT)
    SEND PARENT, v * 2
    RETURN 0
END WORKER

f = SPAWN Echo()
DIM v AS DOUBLE
v = 21
SEND f, v
PRINT RECEIVE(f)            ' prints 42
x = AWAIT f
```

Errors: `Expected ',' between handle and message in SEND`.

See also: [RECEIVE](#receive), [HASMESSAGE](#hasmessage), [PARENT](#parent).

### RECEIVE

```
RECEIVE(future)
RECEIVE(PARENT)
```

`RECEIVE` waits for the next message from the other side and returns it. It returns a `DOUBLE`, so the message must be a double ([SEND](#send) describes what is sent as one). If the message is of another type, it raises run-time error 13, `Type mismatch`. In the program this stops the program. In a worker it stops the worker, and the program stops where it waits for that worker ([Errors in a worker](#errors-in-a-worker)). To receive messages of more than one type, or an integer as an integer, use [MATCH RECEIVE](#match-receive).

```fasterbasic
WORKER Adder() AS DOUBLE
    DIM total AS DOUBLE, i AS INTEGER, v AS DOUBLE
    FOR i = 1 TO 5
        v = RECEIVE(PARENT)
        total = total + v
    NEXT i
    RETURN total
END WORKER

f = SPAWN Adder()
DIM v AS DOUBLE             ' a double goes as a double: RECEIVE takes one
FOR i = 1 TO 5
    v = i * 10
    SEND f, v
NEXT i
PRINT AWAIT f               ' prints 150
```

Errors: `Expected '(' after RECEIVE`, `Expected ')' after RECEIVE argument`.

See also: [SEND](#send), [HASMESSAGE](#hasmessage), [MATCH RECEIVE](#match-receive).

### HASMESSAGE

```
HASMESSAGE(future)
HASMESSAGE(PARENT)
```

`HASMESSAGE` returns 1 if a message is waiting and 0 if not. It does not wait.

```fasterbasic
WORKER Ticker() AS DOUBLE
    DIM i AS DOUBLE
    FOR i = 1 TO 3
        SEND PARENT, i
    NEXT i
    RETURN 0
END WORKER

f = SPAWN Ticker()
got = 0
DO WHILE got < 3
    IF HASMESSAGE(f) THEN
        PRINT RECEIVE(f)
        got = got + 1
    ELSE
        WAIT 0.01
    END IF
LOOP
x = AWAIT f
```

Errors: `Expected '(' after HASMESSAGE`, `Expected ')' after HASMESSAGE argument`.

See also: [RECEIVE](#receive), [SEND](#send).

### PARENT

`PARENT` is the handle, inside a worker, for the program that started it. It can be used only inside a `WORKER`. Elsewhere the error is `PARENT can only be used inside a WORKER block`.

```fasterbasic
WORKER Report() AS DOUBLE
    DIM r AS DOUBLE
    r = 99
    SEND PARENT, r
    RETURN 1
END WORKER

f = SPAWN Report()
PRINT RECEIVE(f)            ' prints 99
PRINT AWAIT f               ' prints 1
```

See also: [SEND](#send), [CANCELLED](#cancelled).

### CANCEL

```
CANCEL future
```

`CANCEL` asks a worker to stop. It sets a flag that the worker can test with `CANCELLED(PARENT)`, and does not stop the worker by force. A worker waiting in `RECEIVE(PARENT)` wakes immediately, and that `RECEIVE` returns 0 and raises no error. The worker should return soon after, and the program then awaits it as usual.

```fasterbasic
' Spin is the worker shown under CANCELLED
f = SPAWN Spin()
WAIT 0.5
CANCEL f
n = AWAIT f
```

See also: [CANCELLED](#cancelled), [AWAIT](#await).

### CANCELLED

```
CANCELLED(PARENT)
```

Inside a worker, `CANCELLED(PARENT)` returns 1 if the program has asked it to stop with `CANCEL`, and 0 otherwise.

```fasterbasic
WORKER Spin() AS DOUBLE
    DIM n AS DOUBLE
    DO
        n = n + 1
        IF CANCELLED(PARENT) THEN RETURN n
    LOOP
END WORKER

f = SPAWN Spin()
WAIT 0.5
CANCEL f
PRINT "stopped after "; AWAIT f; " passes"
```

Errors: `CANCELLED() requires PARENT as argument`, `CANCELLED(PARENT) can only be used inside a WORKER block`.

See also: [CANCEL](#cancel), [PARENT](#parent).

## Timers

A timer is a `SEND` that waits. It sends a message once, after a delay, or repeatedly.

### AFTER

```
AFTER duration [unit] SEND handle, message
```

`AFTER` waits for `duration` and then sends `message` to `handle`, once. `duration` is a number and `unit` is one of `MS`, `SECS`, `MINUTES` and `FRAMES`. With no unit it is `MS`. A frame is a 60th of a second. `AFTER 0.5 SECS` and `AFTER 500 MS` wait for the same time.

Errors: `Expected SEND after AFTER <duration> [MS|SECS|MINUTES]`, `Expected ',' between handle and message in AFTER ... SEND`.

### EVERY

```
EVERY duration [unit] SEND handle, message
```

`EVERY` sends `message` to `handle` every `duration`. The first is sent one `duration` after the statement. Each message is a new copy of the one made when the statement ran, so a variable changed afterwards does not change what the timer sends.

Errors: `Expected SEND after EVERY <duration> [MS|SECS|MINUTES]`, `Expected ',' between handle and message in EVERY ... SEND`.

### TIMER STOP

```
TIMER STOP n
TIMER STOP ALL
```

`TIMER STOP n` stops the n-th timer of the program or worker that runs the statement, counting from one in the order in which they were started. The program and each worker count their own timers. `TIMER STOP ALL` stops every timer. A number that was never given stops nothing, and neither does a one-shot `AFTER` that has already sent.

Errors: `Expected STOP after TIMER`.

### Who gets the message

`handle` and `message` are as for [SEND](#send), and the message is delivered as `SEND` would deliver it:

- In a worker, `SEND PARENT, message` is sent to the program. A worker's timer therefore wakes the program, which reads the message with `RECEIVE(f)`, where `f` is the worker's future.
- In the program, a message sent to a future is delivered to that **worker**, not to the program, as with `SEND`, because the program has no queue of its own. `AFTER 100 MS SEND f, x` adds `x` to the worker's queue, and the worker reads it with `RECEIVE(PARENT)`.

This program prints `tick` three times:

```fasterbasic
WORKER Ticker() AS DOUBLE
    DIM tick AS DOUBLE, v AS DOUBLE
    EVERY 100 MS SEND PARENT, tick
    v = RECEIVE(PARENT)
    RETURN 0
END WORKER

DIM f AS DOUBLE, v AS DOUBLE, n AS DOUBLE
f = SPAWN Ticker()
FOR n = 1 TO 3
    v = RECEIVE(f)
    PRINT "tick"
NEXT n
CANCEL f
v = AWAIT f
```

A timer belongs to the worker or the program that started it, and stops when a worker ends. A worker that starts a timer and returns immediately therefore sends nothing. `Ticker` waits for a message first, so its timer sends while the worker runs. `CANCEL` stops a worker's timers immediately, and wakes a worker that waits in `RECEIVE(PARENT)` so that it can return, which is how the program stops the ticking.

Here two workers each start an `AFTER` of 100 MS. `Hasty` returns immediately, and its timer stops with it. `Patient` waits for a message, so its timer sends while it runs. The program prints `hasty sent nothing` and `2.5`:

```fasterbasic
WORKER Hasty() AS DOUBLE
    AFTER 100 MS SEND PARENT, 1.5
    RETURN 0
END WORKER

WORKER Patient() AS DOUBLE
    DIM v AS DOUBLE
    AFTER 100 MS SEND PARENT, 2.5
    v = RECEIVE(PARENT)
    RETURN 0
END WORKER

DIM f AS DOUBLE, g AS DOUBLE, v AS DOUBLE, w AS DOUBLE
f = SPAWN Hasty()
g = SPAWN Patient()
WAIT 0.3
IF HASMESSAGE(f) THEN PRINT "hasty sent" ELSE PRINT "hasty sent nothing"
v = RECEIVE(g)
PRINT v
SEND g, w
v = AWAIT f
v = AWAIT g
```

### What goes wrong

| What the program does | What it prints |
|---|---|
| A duration below 0, an `EVERY` whose duration is 0, or a duration too large to be counted | `Unhandled exception at line 0: Illegal function call (error code 5)` |
| Starts a 65th timer while 64 are running | `Runtime error: no room for a timer` |
| Gives a duration that is not a number, such as `AFTER "soon" MS SEND f, 1` | `Unhandled exception at line 0: Type mismatch (error code 13)` |
| Names a handle that is not a worker's, or whose worker has been awaited | `Unhandled exception at line 0: Illegal function call (error code 5)` |
| Sends a whole number, such as `AFTER 100 MS SEND PARENT, 1`, and receives it with a plain `RECEIVE` | `Unhandled exception at line 0: Type mismatch (error code 13)` |

A whole number is sent as an integer, whether written `1.0` or `1`, and a plain `RECEIVE` accepts only a double. Send a `DOUBLE` variable, such as `tick` above, or receive the message with [MATCH RECEIVE](#match-receive).

See also: [SEND](#send), [RECEIVE](#receive), [CANCEL](#cancel), [Errors](11-errors.md).

## Dispatching on a message's type

When messages of several types arrive on one queue, `MATCH RECEIVE` takes the next one and acts on its type.

### MATCH RECEIVE

```
MATCH RECEIVE(future)
    CASE DOUBLE x
        statements
    CASE INTEGER n%
        statements
    CASE STRING s$
        statements
    CASE TypeName v
        statements
    CASE ELSE
        statements
END MATCH
```

`MATCH RECEIVE` takes the next message and runs the first arm whose type matches it, with the arm's variable set to the message. An arm for a user-defined type unpacks the message into the variable. Inside a worker, write `MATCH RECEIVE(PARENT)`.

Always include `CASE ELSE`, so that a message of an unexpected type is still removed from the queue.

```fasterbasic
WORKER Chatty() AS DOUBLE
    DIM n AS DOUBLE, s AS STRING
    n = 7
    s = "seven"
    SEND PARENT, n
    SEND PARENT, s
    RETURN 0
END WORKER

f = SPAWN Chatty()
FOR i = 1 TO 2
    MATCH RECEIVE(f)
        CASE DOUBLE x
            PRINT "a number: "; x
        CASE STRING t$
            PRINT "a string: "; t$
        CASE ELSE
            PRINT "something else"
    END MATCH
NEXT i
r = AWAIT f
```

An `END` alone in an arm is a statement of that arm, and it ends the program when the arm runs.

Errors: `Expected '(' after MATCH RECEIVE`, `Expected type name after CASE in MATCH RECEIVE`, `Expected MATCH after END in a MATCH block, or END alone`.

See also: [MATCH TYPE](10-lists-and-hashmaps.md#match-type).

## Errors in a worker

A run-time error in a worker stops the worker, on its own thread, with the error number listed in [Errors](11-errors.md). For example, a plain `RECEIVE` of a message that is not a double raises error 13, `Type mismatch`.

The program then stops with the same error where it waits for that worker: at `AWAIT`, at a plain `RECEIVE` on it, at `MATCH RECEIVE` on it or at `HASMESSAGE`. Each of these waits ends immediately. A program that never waits for the worker stops at its end. The message is printed once and the exit status is 1, as for an error in the program itself:

```
Unhandled exception at line 0: Type mismatch (error code 13)
```

Messages the worker sent before it stopped can still be received, and the program stops when none of that worker's messages is left.

The program's own errors are not changed by a worker. Such an error stops the program with its own message and exit status 1.

The compiler rejects `END` in a worker's body, but a worker may call a [SUB](05-procedures.md#sub) or a [FUNCTION](05-procedures.md#function) that contains one. When the worker's thread reaches it, the `END` is a run-time error of that worker. The worker stops with `Runtime error: END cannot be used in a worker`, and the program stops with the message where it waits for the worker, or at its end, with exit status 1.

## Limits

| Limit | Value |
|---|---|
| Arguments to a worker | 8 |
| Messages waiting in one direction | 256 |
| Results per future | 1; `AWAIT` frees the future |
| Timers running at once | 64 |
| Wait at the program's end for workers still running | 0.2 seconds for all of them |

Workers are threads of the program's own process. Each `SPAWN` creates a new thread, and there is no pool.

At the program's end each worker still running is asked to stop, as by `CANCEL`, and the program waits for them to return, up to the time in the table. A worker that does not return in that time is terminated with the process. A worker that stopped on a run-time error and was never awaited stops the program there, with that error.

## See also

- [Procedures and functions](05-procedures.md)
- [User-defined types](08-user-defined-types.md)
- [Limits](../appendix/02-limits.md)

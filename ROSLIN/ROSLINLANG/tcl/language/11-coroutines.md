# Coroutines

A coroutine is a procedure call that can stop part-way, return a value, and later resume from where it stopped. Tcl's coroutines are commands. [coroutine](#coroutine) starts one and gives it a name, [yield](#yield) suspends it, and calling the name resumes it.

Coroutines suit generators, which produce a sequence one value at a time, and event-driven code that reads like a straight line.

```tcl
proc numbers {} {
    yield                       ;# the first yield returns from coroutine
    for {set i 1} {1} {incr i} {
        yield $i
    }
}
coroutine next numbers
next     ;# 1
next     ;# 2
next     ;# 3
```

## How a coroutine runs

1. `coroutine name command ?arg ...?` creates the command `name` and runs `command` with the arguments, on its own stack.
2. When the command calls `yield value`, it suspends, and `coroutine` returns `value`.
3. Each later call of `name ?value?` resumes the coroutine. The `yield` that suspended it returns that value inside the coroutine, and the call returns the value of the next `yield`.
4. When the command returns, the coroutine ends and the command `name` is deleted. The call that resumed it returns the command's result.

```mermaid
stateDiagram-v2
    [*] --> Running : coroutine name cmd
    Running --> Suspended : yield
    Suspended --> Running : name value
    Running --> [*] : command returns
    Suspended --> [*] : rename name to empty
```

Deleting the command `name`, with `rename name {}`, ends a suspended coroutine.

## The commands

### coroutine

```tcl
coroutine name command ?arg ...?
```

Creates the coroutine command `name` and runs `command` with the arguments inside it, until the first `yield` or until the command returns. It returns the value of that `yield`, or the command's result.

A command that already has the name is replaced, as [proc](06-procedures.md#proc) replaces one.

Errors: `can't create procedure "a::b": unknown namespace` when the name's namespace does not exist.

See also: [yield](#yield), [info coroutine](../library/11-introspection.md#info-coroutine).

### yield

```tcl
yield ?value?
```

Suspends the current coroutine. The command that started or resumed it returns `value`, which defaults to an empty string. When the coroutine is resumed with one argument, `yield` returns that argument.

Errors: `yield can only be called in a coroutine`.

See also: [yieldto](#yieldto).

### yieldto

```tcl
yieldto command ?arg ...?
```

Suspends the current coroutine, and runs `command` with the arguments in the place of the coroutine's caller. Its result becomes the caller's result. When the coroutine is resumed, `yieldto` returns the list of all the arguments passed to the resuming call. A coroutine suspended by `yieldto` can be resumed with any number of arguments.

```tcl
proc pair {} {
    set args [yieldto string cat ready]
    return "got [llength $args] values"
}
coroutine p pair      ;# ready
p a b c               ;# got 3 values
```

See also: [yield](#yield), [coroinject](#coroinject).

### coroinject

```tcl
coroinject coroName command ?arg ...?
```

Arranges for `command` to run inside the suspended coroutine `coroName` when it is next resumed, before the `yield` returns. The command receives the arguments given here, followed by two more: the name of the command that suspended the coroutine (`yield` or `yieldto`), and the value, or list of values, that the resuming call passed. The command's result becomes the value that `yield` or `yieldto` returns. Several injections can be pending. They run in the reverse order of their injection, and each one's result is the resumption value the next one receives. A running coroutine cannot be injected into or probed.

See also: [yieldto](#yieldto), [coroprobe](#coroprobe).

### coroprobe

```tcl
coroprobe coroName command ?arg ...?
```

Runs `command` immediately inside the suspended coroutine `coroName`, at the point where it is suspended, and returns its result. The coroutine stays suspended. It can be used to read or change the coroutine's local variables.

```tcl
proc counter {} { set n 0; while 1 { incr n; yield $n } }
coroutine c counter
c; c
coroprobe c set n       ;# 3
```

See also: [coroinject](#coroinject), [yieldto](#yieldto).

## Coroutines and events

A coroutine can wait for an event without blocking the event loop, by scheduling its own resumption and yielding.

```tcl
proc sleep {ms} {
    after $ms [info coroutine]
    yield
}
proc job {} {
    puts start
    sleep 500
    puts "half a second later"
}
coroutine j job
vwait forever
```

[info coroutine](../library/11-introspection.md#info-coroutine) returns the name of the running coroutine, which is used as the callback.

## See also

- [Procedures](06-procedures.md)
- [The event loop](12-events.md)

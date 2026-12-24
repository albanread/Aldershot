# The event loop

Tcl can wait for events and run scripts when they happen, for example when a timer falls due, a channel becomes readable or a window is clicked. The scripts are called handlers. They run only while the program is inside the event loop, which [vwait](#vwait) and [update](#update) enter.

## Kinds of event

| Event | Set up with | Runs |
|---|---|---|
| A timer | [after](#after), [timer in](#timer) | Once, when the time has passed |
| A wall-clock time | [timer at](#timer) | Once, at that time |
| Idle | [after idle](#after), [timer idle](#timer) | Once, when there is nothing else to do |
| A channel | [fileevent](../library/07-channels.md#fileevent), [chan event](../library/07-channels.md#chan-event) | Each time the channel is readable or writable |
| A window | [declaritive::bind](../riscos/05-windows.md#declaritivebind) | When the user acts on a window of the program |

Every handler runs at the global level, outside any procedure. An error in a handler is a background error. See [Background errors](09-errors.md#background-errors).

## Entering the loop

A script that ends while handlers are waiting does not by itself wait for them. Call [vwait](#vwait) to wait until a variable is set:

```tcl
after 2000 { set done 1 }
puts waiting...
vwait done
puts finished
```

On ROSLIN there are two exceptions. A script that has created a Wimp task with the [declaritive package](../riscos/05-windows.md) continues to handle events after its last line, until the task ends. Also, at the interactive prompt, the event loop runs while the prompt waits for a line, so timers and windows keep working. See [The one loop](../riscos/10-the-event-loop.md).

## The commands

### after

```tcl
after ms
after ms ?script ...?
after cancel id
after cancel script ?script ...?
after idle ?script ...?
after info ?id?
```

Schedules scripts and pauses.

| Form | Effect |
|---|---|
| `after ms` | Sleeps for `ms` milliseconds. No events are handled meanwhile. |
| `after ms script ...` | Joins the scripts as [concat](../library/03-lists.md#concat) does, and runs the result once after `ms` milliseconds. Returns an identifier such as `after#3`. |
| `after cancel id` | Cancels the handler with that identifier |
| `after cancel script ...` | Cancels the first handler whose script equals the joined scripts |
| `after idle script ...` | Runs the script once, the next time the loop is idle. Returns an identifier. |
| `after info` | Returns the identifiers of all pending handlers |
| `after info id` | Returns a list of the handler's script and its kind, `timer` or `idle` |

```tcl
set id [after 5000 { puts "five seconds" }]
after cancel $id
```

`after ms` with no script blocks the whole program. On ROSLIN, a program with windows stops responding while it sleeps. Wait with the event loop instead:

```tcl
after 1000 { set ::tick 1 }
vwait ::tick
```

Errors: `bad argument "x": must be cancel, idle, info, or an integer`. `event "after#9" doesn't exist`.

See also: [timer](#timer), [vwait](#vwait).

### timer

```tcl
timer in delay unit script
timer at timepoint unit script
timer idle script
timer sleep for delay ?unit?
timer sleep until timepoint ?unit?
timer cancel id
timer info ?id?
```

This is a newer form of [after](#after), with explicit units and wall-clock times. Timers created by `timer` and by `after` share one queue, and each command can cancel the other's handlers.

| Subcommand | Effect |
|---|---|
| `in delay unit script` | Runs `script` once, after `delay` units of the monotonic clock. Returns an identifier. A delay of 0 or less queues it immediately. |
| `at timepoint unit script` | Runs `script` once, when the wall clock reaches `timepoint`, counted in `unit` from the epoch. Returns an identifier. |
| `idle script` | Runs `script` once, the next time the loop is idle. Returns an identifier. |
| `sleep for delay ?unit?` | Sleeps for `delay`, by default in milliseconds. No events are handled. |
| `sleep until timepoint ?unit?` | Sleeps until the wall clock reaches `timepoint`, by default in seconds. |
| `cancel id` | Cancels a handler |
| `info ?id?` | As [after info](#after) |

The units are `us` or `microseconds`, `ms` or `milliseconds`, and `s` or `seconds`, or any unique abbreviation. A time more than a 63-bit count of microseconds away, beyond the year 294441, is an error: `time too far away`.

```tcl
timer in 250 ms { puts "a quarter of a second" }
timer at [clock add [clock seconds] 1 hour] s { puts "an hour later" }
```

When a monotonic timer and a wall-clock timer fall due together, the monotonic one runs first.

See also: [after](#after), [clock](../library/09-time.md#clock).

### vwait

```tcl
vwait varName
vwait ?options? ?varName ...?
```

Enters the event loop and handles events until the global variable `varName` is written. It returns an empty string. A name without `::` is a global variable.

The second form waits for any of several conditions, or for all of them with `-all`:

| Option | Meaning |
|---|---|
| `-all` | Wait until every condition has been met |
| `-extended` | Return a list of what happened: pairs of `readable`, `writable`, `variable` or `timeleft` and the channel, variable or milliseconds left |
| `-nofileevents` | Do not handle channel events while waiting |
| `-noidleevents` | Do not run idle handlers |
| `-notimerevents` | Do not run timer handlers |
| `-nowindowevents` | Do not handle window events |
| `-readable channel` | Finish when the channel is readable |
| `-writable channel` | Finish when the channel is writable |
| `-timeout ms` | Finish after `ms` milliseconds at most |
| `-variable varName` | Finish when the variable is written or unset |
| `--` | The end of the options |

```tcl
vwait -timeout 3000 ::answer
vwait -extended -readable $sock -timeout 5000
```

Calls of `vwait` nest, so a handler that calls `vwait` delays the outer one until it returns. Avoid calling `vwait` from inside a handler.

On ROSLIN, Escape ends a `vwait` that was typed at the prompt with the error `Escape`. See [Escape](09-errors.md#escape).

Errors: `can't wait for variable(s)/channel(s): would wait forever`, or `can't wait: would wait forever`, when no handler is pending that could end the wait.

See also: [update](#update), [after](#after).

### update

```tcl
update ?idletasks?
```

Handles every event that is ready, then returns. With `idletasks`, it runs only the idle handlers. It never waits for new events.

```tcl
for {set i 0} {$i < 1000000} {incr i} {
    if {$i % 10000 == 0} update    ;# keep windows answering during a long loop
}
```

See also: [vwait](#vwait).

## Waiting well on ROSLIN

On ROSLIN, a Tcl program that has windows is a Wimp task, and its windows respond only while Tcl is in the event loop. The rules are these:

- Wait with [vwait](#vwait), not with `after ms` alone.
- In a long loop, call [update](#update) from time to time.
- Do not read from standard input with `gets stdin` in a program with windows. Use [fileevent](../library/07-channels.md#fileevent) instead.

The details of how Tcl's loop and the Wimp's poll are joined are in [The one loop](../riscos/10-the-event-loop.md).

## See also

- [Coroutines](11-coroutines.md)
- [Channels](../library/07-channels.md)
- [Windows](../riscos/05-windows.md)

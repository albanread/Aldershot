# Processes

A process is Erlang's unit of concurrency. Processes are run by the emulator itself. Each is small, starts in microseconds and has its own heap and mailbox. Processes share no memory, and work together by sending messages. This chapter describes how processes are created, how they send and receive, and how they learn when another has ended through links and monitors.

## Making a process

| Function | Starts |
|---|---|
| `spawn(Fun)` | A process that runs `Fun()` |
| `spawn(Mod, Func, Args)` | A process that runs `apply(Mod, Func, Args)` |
| `spawn_link(...)` | The same, linked to the caller |
| `spawn_monitor(...)` | The same, monitored by the caller, returning `{Pid, Ref}` |
| `spawn_opt(Fun, Options)` | The same, with options such as `link`, `monitor`, `{priority, high}`, `{min_heap_size, N}` |

Each returns the new process's pid. The process ends when its function returns, or raises an exception, or receives an exit signal it does not trap.

```erlang
Pid = spawn(fun() -> io:format("hello from ~p~n", [self()]) end).
```

A new process starts with a heap of about 2.7 KB, which grows as needed. A machine runs hundreds of thousands at once. The limit is 1,048,576 by default, set by `+P`.

## Sending messages

`Pid ! Message` adds `Message` to the end of the process's mailbox, and returns immediately. The message is copied into the receiver's heap, apart from large binaries, which are shared. Sending to a process that has ended does nothing, and is not an error.

The receiver can also be:

- a registered name, as in `logger_proxy ! Msg`;
- `{Name, Node}`, a name on another node.

Messages from one process to another arrive in the order they were sent. Messages from different senders have no order between them.

## Receiving messages

`receive` takes the first message in the mailbox that matches one of its patterns, as [Control flow](06-control-flow.md#receive) describes. A message that matches no pattern stays in the mailbox. A process that receives messages it never matches therefore fills its mailbox, so a server usually has a last clause that accepts any message and logs it.

### Request and reply

A process that wants an answer sends its own pid, and usually a fresh reference, so that the answer cannot be confused with another message:

```erlang
call(Server, Request) ->
    Ref = make_ref(),
    Server ! {self(), Ref, Request},
    receive
        {Ref, Reply} -> Reply
    after 5000 ->
        error(timeout)
    end.

server(State) ->
    receive
        {From, Ref, Request} ->
            {Reply, NewState} = handle(Request, State),
            From ! {Ref, Reply},
            server(NewState)
    end.
```

OTP's `gen_server:call/2` does this, and also notices if the server ends before it replies.

### Priority messages

From OTP 28, a process can create a **priority alias** with `alias([priority])`. Messages sent to that alias with `erlang:send(Alias, Msg, [priority])` are placed ahead of the ordinary messages in its mailbox. This is intended for a few messages, such as a request to stop, that must not wait behind a long queue.

## Registered names

A process can be given a name, an atom, by which any process on the node can send to it:

```erlang
register(counter, Pid),
counter ! {add, 1},
whereis(counter),        % the pid, or undefined
unregister(counter).
```

A name can belong to only one process at a time, and a process can have only one name. `registered()` lists them. The name is removed when the process ends.

For names that are not atoms, OTP has `global`, across nodes, and the process registry in Elixir's and Gleam's libraries.

## Links

A **link** joins two processes. When one ends, the other is sent an **exit signal** with the reason:

- If the reason is `normal`, the signal is ignored.
- Any other reason ends the receiving process too, with the same reason, unless it traps exits.

```erlang
link(Pid)        % links the caller to Pid
unlink(Pid)
spawn_link(Fun)  % makes a process and links it in one step
```

Links work in both directions. They allow a group of processes that depend on each other to end together, so that none is left half-working.

### Trapping exits

A process that calls `process_flag(trap_exit, true)` is not ended by exit signals. Each signal arrives instead as a message `{'EXIT', From, Reason}`:

```erlang
process_flag(trap_exit, true),
Pid = spawn_link(fun() -> exit(broken) end),
receive
    {'EXIT', Pid, Reason} -> io:format("~p ended: ~p~n", [Pid, Reason])
end.
```

A supervisor traps exits this way, and restarts the child that ended.

### The reason kill

`exit(Pid, kill)` sends a signal that cannot be trapped, and the process ends with the reason `killed`. Linked processes then receive `killed`, which they can trap.

## Monitors

A **monitor** watches a process without being linked to it. It works in one direction only, and the watcher is not ended:

```erlang
Ref = monitor(process, Pid),
receive
    {'DOWN', Ref, process, Pid, Reason} -> io:format("ended: ~p~n", [Reason])
end.
```

If the process has already ended, or never existed, the `'DOWN'` message arrives immediately with the reason `noproc`. `demonitor(Ref, [flush])` removes a monitor and any `'DOWN'` message it sent.

A monitor is the right tool for "tell me if that process goes", such as a client watching a server it calls. A link is the right tool for "these processes live and die together".

## Ending a process

| Call | Ends |
|---|---|
| Returning from its function | The process, with the reason `normal` |
| `exit(Reason)` | The calling process, with `Reason` |
| `exit(Pid, Reason)` | Sends `Pid` an exit signal |
| An uncaught exception | The process, with a reason that describes the exception |

When a process ends with a reason other than `normal`, and nothing links to it, the logger prints a report of the crash.

## Process information and flags

`self()` returns the caller's pid. `is_process_alive(Pid)` reports whether a local process is running. `process_info(Pid)` and `process_info(Pid, Item)` describe it, including its `message_queue_len`, `memory`, `current_function`, `links`, `registered_name` and more.

`process_flag/2` sets the caller's flags:

| Flag | Meaning |
|---|---|
| `trap_exit` | Exit signals become messages |
| `priority` | `low`, `normal`, `high` or `max` |
| `message_queue_data` | `on_heap` or `off_heap`, where messages are kept |
| `save_calls` | Keeps the last N calls, for debugging |

`proc_lib:set_label/1` gives a process a label that the shell's `i()` and crash reports show.

## Timers

```erlang
erlang:send_after(1000, self(), tick)    % a message in a second; returns a timer reference
erlang:start_timer(1000, self(), tick)   % sends {timeout, TRef, tick}
erlang:cancel_timer(TRef)
timer:sleep(500)                         % waits half a second
```

## Processes and the operating system

The emulator runs processes on its **schedulers**, one Linux thread for each processor. A process is preempted after a fixed amount of work, so one busy process cannot stop the others. Long file and network operations run on separate threads, and so do NIFs marked as dirty, such as `riscos_file`'s.

To Linux, and to ROSLIN's Task Manager, the whole emulator is one program, `beam.smp`, with its helper `erl_child_setup`.

## See also

- [OTP behaviours](../library/09-otp-behaviours.md), for servers and supervisors
- [Errors and exceptions](08-errors-and-exceptions.md)
- [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md), for processes on other nodes

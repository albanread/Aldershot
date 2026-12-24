# Failure and links

A process on the BEAM can fail without harming another's memory, as [Processes](02-processes.md) describes. That is only half of what a service needs: something must also notice the failure and act on it. This chapter describes how a process ends with a reason, how links and monitors carry that reason to other processes, and the way of writing programs, often called "let it crash", that relies on them.

## How a process ends

A process ends in one of three ways, each with an **exit reason**, a value that states why:

| The process | Its exit reason |
|---|---|
| Returns from its first function | `normal` |
| Meets an error it does not catch, such as a failed match or a division by zero | The error and the place it happened, such as `{badarith, [...]}` |
| Is sent an exit signal it does not trap | The signal's reason |

`exit(Reason)` ends the calling process with that reason. Any reason other than `normal` is an **abnormal** end. When an OTP process ends abnormally, OTP writes a crash report, with the reason and the stack, to the logger, and so to a service's log.

In Gleam, an expected failure is a value, a `Result`, and a process fails only by a **panic**: `panic`, `todo`, a `let assert` whose pattern does not match, or a call that times out. A panic ends the process with an abnormal reason, as an uncaught error does in Erlang.

## Links

A **link** joins two processes in both directions. When either ends abnormally, the other is sent an **exit signal** carrying the reason, and, unless it traps exits, ends with the same reason. A process that ends with `normal` sends no signal that ends its partners.

```erlang
Pid = spawn_link(fun() -> worker() end).
```

| Function | Does |
|---|---|
| `link(Pid)`, `unlink(Pid)` | Joins this process to another, or separates them |
| `spawn_link(Fun)` | Starts a process already linked, so that it cannot end before the link is made |
| `exit(Pid, Reason)` | Sends an exit signal to a process, as if a linked process had ended with that reason |

Links make a group of processes that belong together fail together. If a connection's process and the process that parses its requests are linked, both end when either fails, and neither is left waiting for a partner that has ended.

## Trapping exits

A process that calls `process_flag(trap_exit, true)` is not ended by exit signals. Each one arrives instead as a message:

```erlang
{'EXIT', Pid, Reason}
```

The process can then decide what to do: start the partner again, clean up, or end itself. A supervisor is a process that traps exits and is linked to each of its children, as [Supervisors](05-supervisors.md) describes.

One reason cannot be trapped. An exit signal with the reason `kill` ends a process unconditionally, and its partners then see the reason `killed`. It is the last resort for a process that does not respond, and a supervisor uses it when a child does not stop in time.

## Monitors

A **monitor** watches a process in one direction only. The watcher is not affected when the watched process ends, but is sent a message instead:

```erlang
Ref = monitor(process, Pid),
receive
    {'DOWN', Ref, process, Pid, Reason} -> Reason
end
```

A process can monitor another as many times as it likes, each monitor with its own reference, and `demonitor(Ref)` removes one. Monitoring a process that has already ended produces a `'DOWN'` message immediately, with the reason `noproc`.

| Use | Choose |
|---|---|
| Processes that cannot work without each other | A link |
| A supervisor and its children | A link, with the supervisor trapping exits |
| A client that wants to know if the server it is calling has ended | A monitor |
| A process that hands out work and wants to know when each worker ends | A monitor |

`gen_server:call` monitors the server for the length of each call. Gleam's `gleam_erlang` has monitors and selectors to receive their messages, and Elixir's functions are `Process.monitor/1` and `Process.link/1`.

## "Let it crash"

The BEAM's programmers often describe their way of handling errors as "let it crash". Stated plainly, it consists of three rules:

1. **Handle the errors you expect, where you can do something sensible.** A file named by the user that does not exist, or a network that is down, is a normal event, and the program deals with it as a value, `{error, enoent}` in Erlang or `Error(...)` in Gleam.
2. **Do not write code for errors you do not expect.** When a process meets a case its author did not foresee, it is allowed to fail, with a reason that says what went wrong and where.
3. **Have another process put things right.** A supervisor starts the failed process again, in a state known to be good, and the rest of the system carries on.

It does not mean ignoring errors, and it does not mean that crashes are harmless. A process that fails loses the state it held, and a request it was handling is not answered. The approach ensures that the damage is limited to that process, and that the recovery is the same simple action every time, which is to start again from the beginning.

### Why this suits a long-running service

A service that runs for weeks meets conditions no one tested, such as input malformed in a new way, or a disc that is not ready when it is first asked. In C, each such condition must be found and handled where it occurs, and an unforeseen one can leave a data structure half changed, which later code then trusts. The program then continues incorrectly, or fails much later, far from the cause.

On the BEAM the unforeseen condition ends the process that met it, at the point it was met, with its reason in the log. The process's state, which may have been inconsistent, is discarded with it, and the new process begins from its initial state. Many such faults are transient. The next request is well formed, or the disc is ready a second later. The service then recovers with no code written for that particular fault.

The approach has costs, and they should be planned for:

- **State is lost.** Anything a process holds only in its own memory is lost when it fails. State that must survive is kept in a separate process that does little and fails seldom, in an ETS table owned by another process, or on disc. [State and storage](07-state-and-storage.md) describes the places.
- **A fault that recurs is not mended by restarting.** A process that fails every time it starts, because its settings are wrong or a file it needs is missing, would be restarted for ever. Supervisors limit their restarts for this reason, and pass the failure upwards. ROSLIN's service manager eventually marks such a service failed and shows it in red in `!Services`. A failure that keeps happening is a fault to find and mend.
- **Errors that are expected must still be handled.** Letting a process fail on a user's typing mistake makes for a poor program. The approach is for the unforeseen, and the programmer must decide where the line between the two lies.
- **External effects are not undone.** A process that has written half a file before it fails leaves half a file. The code that writes must arrange that a failure leaves things usable, as `!Backup` does by writing each copy to a part file and renaming it into place only when it is complete; see [!Backup](../../gleam/riscos/04-the-backup-service.md#whole-or-reported-as-not-done).

## Failure on ROSLIN

A service on ROSLIN has the same arrangement at two levels. Inside the node, links and supervisors restart failed processes. Around the node, ROSLIN's service manager starts the whole program again when it ends. When a failure inside reaches the top of the program, because the top supervisor gives up or the main function returns, the emulator ends, and the manager takes over. [Supervisors](05-supervisors.md) describes how the two fit together.

## See also

- [Processes, in the Erlang manual](../../erlang/language/07-processes.md#links)
- [Errors and exceptions, in the Erlang manual](../../erlang/language/08-errors-and-exceptions.md#let-it-fail)
- [Errors, in the Elixir manual](../../elixir/language/09-errors.md)

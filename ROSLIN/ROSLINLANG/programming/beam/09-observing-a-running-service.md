# Observing a running service

A service has no window. Its activity can be seen from outside, through the service manager's records, and from inside, through a shell attached to its node. This chapter describes both: the log, the status line, `!Services` and the Task Manager, and then the shell that `*ServiceShell` opens, and the functions that inspect a live node from it. OTP's graphical tool for this, `observer`, needs `wx` and is not part of `!Erlang`, but the shell's functions do the same work in text.

## From outside

### The log

Everything a service writes to its standard output and standard error is sent to the service manager, which writes each line with its time to the service's log. The log keeps the last 1 MB, and one older file of 1 MB. The manager adds its own lines, which record when the service started, how it ended, and how long it will wait before starting it again.

| To write a line | In |
|---|---|
| `io:format/2`, `logger:notice/1` and the other levels | Erlang |
| `IO.puts/1`, `Logger.info/1` | Elixir |
| `io.println/1`, `io.println_error/1` | Gleam |

OTP's crash reports, which a supervisor writes when a child fails, reach the log through the logger, with the process, its exit reason and the stack. A Gleam program's panic, if it reaches the top, is printed there as a `runtime error`. These reports are often the first sign that a supervisor is restarting part of a service, since the restart itself is invisible outside the node.

| To read it | Use |
|---|---|
| The last 20 lines | `*ServiceLog NAME` |
| The last N lines | `*ServiceLog NAME N` |
| The last 60 lines, following new ones | `!Services`, with the service chosen |

Write a line for each event worth knowing about: started, settings read, a run done, a failure. A line for every request buries what matters and, with only 2 MB kept, pushes it out of the log.

### The status line

A service may send the manager one line describing its state, at any time, by writing `STATUS=` and the text on the descriptor named in `SERVICE_NOTIFY`. The manager keeps the last one, and `!Services` shows it in the column *Last said*. `!Backup` sends lines such as `backed up 19 Nov 02:15, 2 copied` and `waiting for Disc.Backup`.

The status line is for a person glancing at `!Services`, and should be a few words on what the service is doing or last did. A service that uses `ready notify` also writes `READY` on the same descriptor when it is ready to work. [Writing a service](../../erlang/riscos/04-writing-a-service.md#saying-it-is-ready) shows the code, which writes through a port opened on the descriptor.

### !Services and the commands

`*Services` lists every service with its state and ports. `!Services` shows the same in a window, with how long each has been running, its status line, and the last lines of the chosen service's log, and has buttons to start, stop and restart a service and to ask it to run now. These states indicate trouble:

| State | Means |
|---|---|
| `waiting` | It ended, and the manager is waiting to start it again |
| `failed` | It ended quickly ten times in a row, and will not be started until asked |
| `refused` | Its description could not be read; the line and the reason are in its log |

### The Task Manager

Below its tasks, the Task Manager shows a tree of the services, refreshed once a second while its window is open. Each service's row has:

- its state, shown as `failing` while the manager waits to start it again after quick ends;
- its limit, the description's `memory`;
- its memory, the resident memory of all its processes together;
- its processor time, as a percentage of one processor over the last second or so;
- a bar of its memory against its limit, red from nine tenths.

Opening the row shows the service's Linux processes. A BEAM service has `beam.smp`, the emulator, and `erl_child_setup`, its helper, and any program it has started. The Task Manager sees the node as one program, and how its memory is divided among BEAM processes can be seen from inside.

A service's memory that grows from refresh to refresh, towards its limit, usually means one BEAM process with a growing heap or mailbox. A service that uses a whole processor while it should be idle usually means one process in a loop. The shell shows which process it is.

## From inside: \*ServiceShell

A service can be inspected from inside when its description has the line

```
distribution loopback
```

Adding the line changes the description, so the manager restarts the service with a node of its own. Then, in a task window:

```
*ServiceShell NAME
```

opens an Erlang shell whose expressions run in the service's node, with its modules, processes and tables. [Hot code and distribution](08-hot-code-and-distribution.md#serviceshell) describes how it connects, and how to leave it without stopping the service. The shell is Erlang's, whichever language the service is written in. An Elixir module is named there as `'Elixir.Notes.Store'`, and a Gleam module `backup/copier` as `backup@copier`.

Everything typed runs inside the live service. An expression that loops for ever, or allocates without limit, does so in the service, against its memory limit.

### The node as a whole

| Expression | Returns |
|---|---|
| `erlang:memory()` | The node's memory by kind: `processes`, `ets`, `binary`, `code`, `atom` and the total |
| `erlang:system_info(process_count)` | The number of BEAM processes |
| `erlang:system_info(schedulers_online)` | The number of schedulers in use |
| `erlang:statistics(run_queue)` | The number of processes ready to run and waiting for a scheduler |
| `application:which_applications()` | The applications running, with their versions |
| `registered()` | The names that processes are registered under |
| `ets:all()`, `ets:info(Table)` | The ETS tables, and one table's owner, size and memory |
| `i()` | A table of every process: its pid, first function, heap, reductions and mailbox length |

A run queue that stays long means the node has more work than its schedulers can do. `i()` prints a line for each process. In a service with thousands, the expressions below find the few that matter.

### One process

`erlang:processes()` returns the pid of every process. `process_info(Pid, Items)` describes one:

```erlang
process_info(Pid, [registered_name, current_function, memory,
                   message_queue_len, reductions, links, status]).
```

| Item | Shows |
|---|---|
| `registered_name` | Its name, if it has one |
| `current_function` | The function it is in now: `{gen_server, loop, 7}` for a waiting server |
| `memory` | Its size in bytes, heap, stack and mailbox |
| `message_queue_len` | The number of messages waiting in its mailbox |
| `reductions` | How much work it has done since it started |
| `links` | The processes it is linked to, such as its supervisor |
| `status` | `waiting`, `running`, `runnable` or another |

To find the process with the longest mailbox, or the largest:

```erlang
lists:sublist(lists:reverse(lists:sort(
    [{N, P} || P <- erlang:processes(),
               {message_queue_len, N} <- [process_info(P, message_queue_len)]])), 5).
```

Replacing `message_queue_len` with `memory` or `reductions` finds the largest or the busiest. The list comprehension's second generator skips a process that ends between the two calls, for which `process_info` returns `undefined`.

### OTP processes

Every process built from an OTP behaviour answers **system messages**, which the `sys` module sends:

| Expression | Result |
|---|---|
| `sys:get_state(NameOrPid)` | The process's state: a `gen_server`'s state, a Gleam actor's state |
| `sys:get_status(NameOrPid)` | Its state with its module, its parent and its options |
| `sys:trace(NameOrPid, true)` | Prints each message it receives and each reply it sends, until `sys:trace(NameOrPid, false)` |
| `sys:suspend(NameOrPid)`, `sys:resume(NameOrPid)` | Pauses it, and lets it continue |
| `supervisor:which_children(Sup)` | A supervisor's children: id, pid, type |
| `supervisor:count_children(Sup)` | How many, and how many are running |

`sys:get_state` interrupts the process for a moment, as any call does, and a busy process delays the answer. The call times out after five seconds. `sys:trace` prints from the traced process, so its output goes where that process's output goes, which for a service is its log. A process left suspended stops the service's work, as does one traced on a busy path, so both should be undone before leaving the shell.

### An example

For `!Feeds`, given `distribution loopback`, a session to see whether a feed's actor has been failing might begin:

```erlang
application:which_applications().
%% feeds, gleam_otp, gleam_erlang, gleam_stdlib, and OTP's own applications

i().
%% a line for each process: the feeds' actors and the page's are among them

sys:get_state(Pid).
%% for a feed's actor, its state
```

A Gleam record appears in the Erlang shell as a tuple whose first element is its constructor's name in lower case, so a feed actor's state is shown as `{state, Feed, Every, Failures, Dir, EpisodesDir, Me}`. A count of failures above zero means the feed is failing in a way the code expects, and the actor is waiting longer before each attempt. The actor's supervisor is among its links, `process_info(Pid, links)`, and `supervisor:which_children/1` on the supervisor's pid lists the actors with their pids. A pid that has changed between two inspections means that the child has been started again, and the log contains the crash report.

## See also

- [Distribution and \*ServiceShell, in the Erlang manual](../../erlang/riscos/05-distribution-and-service-shell.md#serviceshell)
- [proc_lib and sys, in the Erlang manual](../../erlang/library/09-otp-behaviours.md#proc_lib-and-sys)
- [Logs, ports, the firewall and the desktop, in the Gleam manual](../../gleam/riscos/05-logs-ports-firewall-desktop.md)

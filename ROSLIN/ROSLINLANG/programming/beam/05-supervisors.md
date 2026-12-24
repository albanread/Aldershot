# Supervisors

A **supervisor** is a process whose only work is to start other processes, its **children**, watch them, and start them again when they fail. Supervisors are arranged in a tree, with the program's work at the leaves. This chapter describes how a supervisor works, the ways it can restart its children, how it limits its restarts, and how a BEAM program's supervisors fit inside ROSLIN's service manager, which supervises the program as a whole.

## What a supervisor does

A supervisor is an OTP behaviour, built on links and trapped exits as [Failure and links](04-failure-and-links.md) describes. When it starts, it:

1. traps exits, so that a child's failure reaches it as a message and does not end it;
2. starts each child in the order given, linked to itself, and waits for each to report that it has started before starting the next;
3. waits for exit messages from its children.

When a child ends, the supervisor decides, according to the child's **restart type** and its own **strategy**, which children to start again. When the supervisor itself is told to stop, it stops its children in the reverse of the order it started them, giving each its **shutdown** time before it kills it.

A supervisor holds none of the program's state and does almost nothing, so it has almost no way to fail. That is the reason for keeping the work out of it.

## Child specifications

Each child is described by a **child specification**. In Erlang it is a map:

```erlang
#{id       => store,                                % a name, unique in this supervisor
  start    => {notes_store, start_link, []},        % the function that starts it
  restart  => permanent,                            % permanent, transient or temporary
  shutdown => 5000,                                 % ms to stop, brutal_kill, or infinity
  type     => worker}                               % worker or supervisor
```

| Restart type | The child is started again |
|---|---|
| `permanent` | Whenever it ends, the default |
| `transient` | Only when it ends abnormally |
| `temporary` | Never |

The start function must start the child linked to the supervisor and return `{ok, Pid}`. The behaviours' own `start_link` functions do this. Elixir writes a child as a module, or `{Module, argument}`, whose `child_spec/1` returns the specification, and Gleam writes one with `supervision.worker(start)` or `supervision.supervisor(start)`.

## Strategies

| Strategy | When one child ends |
|---|---|
| `one_for_one` | That child is started again, and the others are left alone |
| `one_for_all` | Every child is stopped, and all are started again |
| `rest_for_one` | That child, and every child started after it, are stopped and started again |

`one_for_one` suits children that are independent of each other, such as one process for each feed. `one_for_all` suits children that cannot work without each other, such as a process that owns a table and the processes that use it, which must all start again together to be consistent. `rest_for_one` suits a chain, where each child depends on those started before it, for example a store followed by the listener that uses it. If the store fails, the listener starts again after it, but if the listener fails, the store is left alone.

A supervisor of children of one kind, started while it runs, such as one for each connection, is a **dynamic** supervisor: Erlang's `simple_one_for_one` strategy, Elixir's `DynamicSupervisor`, or Gleam's `factory_supervisor`.

## Restart intensity

A supervisor allows at most **intensity** restarts within **period** seconds. If its children need more, it concludes that restarting is not helping, so it stops all its children and ends itself, with the reason `shutdown`. Its own supervisor then sees a child that has failed, and acts according to its own strategy, on a larger part of the program.

| Language | Default |
|---|---|
| Erlang | 1 restart in 5 seconds |
| Elixir | 3 restarts in 5 seconds |
| Gleam | Set with `restart_tolerance(intensity:, period:)` |

The limit is what turns a fault that recurs into a failure that someone sees. A child that fails at every start makes its supervisor give up within a second or two, and the failure climbs the tree until it reaches a level that can mend it, or the top. Choosing the numbers is a matter of judgement. If they are too low, a burst of unrelated faults restarts more than it needs to. If they are too high, a child that can never start is restarted many times before anything larger is tried.

## Supervision trees

A program arranges its supervisors in a tree. Each supervisor's children are workers or other supervisors:

```mermaid
flowchart TD
    TOP["top supervisor, rest_for_one"] --> STORE["store, a worker"]
    TOP --> CONN["connections, a dynamic supervisor"]
    CONN --> C1["connection 1"]
    CONN --> C2["connection 2"]
    CONN --> C3["connection 3"]
```

Two rules shape a good tree:

- **What fails together is grouped together.** Processes that cannot work without each other share a supervisor with `one_for_all` or `rest_for_one`. Processes that are independent share one with `one_for_one`.
- **State that matters is near the root.** A process that holds data the program needs, such as a store, has simple code and is started early. Processes that do risky work, such as parsing what arrives from the network, are leaves, and are started again often without losing what the store holds.

## A supervised Gleam service: !Feeds

ROSLIN's `!Feeds` service fetches RSS and Atom feeds on a timetable. It is a supervision tree, with one actor for each feed and one for the web page that shows them, under one supervisor. Its `main`, slightly shortened from `apps/feeds/src/feeds.gleam`, is:

```gleam
let tree =
  list.fold(
    feeds,
    supervisor.new(supervisor.OneForOne)
      |> supervisor.restart_tolerance(intensity: 10, period: 60),
    fn(tree, feed) {
      supervisor.add(
        tree,
        supervision.worker(fn() {
          fetcher.start(feed, every, state, episodes_dir(home, state, feed))
        }),
      )
    },
  )
  |> supervisor.add(
    supervision.worker(fn() { page.start(listener, feeds, state) }),
  )
case supervisor.start(tree) {
  Ok(_) -> process.sleep_forever()
  Error(_) -> ffi.log("feeds: the supervisor did not start")
}
```

- The strategy is `OneForOne`, because each feed's actor is independent, and the page is independent of them.
- The tolerance is 10 restarts in 60 seconds, so that a run of failures in several feeds at once, such as when the network goes down, does not end the whole program.
- `main` sleeps for ever once the tree has started. When `main` returns, the program ends.

Two kinds of failure are handled in two ways. A feed that cannot be fetched, because its server is down or its address is wrong, is an expected failure. The actor records it, and asks to be woken later, waiting twice as long after each successive failure, up to a day. That back-off is in the actor's own code, as a value it keeps. A feed whose actor crashes, on input its parser was not written for, is an unexpected failure. The supervisor starts that actor again, and the other feeds carry on.

### A service without a supervisor of its own: !Backup

ROSLIN's `!Backup` service is written differently. It has one loop, in `main`, which looks every two seconds for its disc, the timetable and a run requested by hand, and runs a backup when one is due. It starts no actors and no supervisor. Every file operation returns a `Result`, and the copier decides which failures stop a run and which are only noted, so the loop treats errors as values. If something unforeseen ends `main`, the program ends, and the service manager starts it again.

Both designs are sound. A program with several independent activities, such as `!Feeds` with its many feeds, gains from a supervisor that restarts one without the others. A program with one activity at a time, such as `!Backup`, gains little from one, and the manager's restart of the whole program is sufficient for it. [!Backup, a service in Gleam](../../gleam/riscos/04-the-backup-service.md) describes its code.

## Supervisors inside the service manager

ROSLIN's service manager, `roslin-services`, supervises every service from outside, whatever its language. It starts the program again when it ends, according to the description's `restart` setting, and spaces out the starts after **quick ends**, which are runs of less than ten seconds. ROSLIN's specification of services, K21, gives the waits in its requirement K21-R11:

| Quick ends in a row | Wait before the next start |
|---|---|
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 to 9 | 60 s |
| 10 | Not started: the service is marked failed |

A run that lasts ten seconds or more resets the count of quick ends to zero. An end that was requested, by a stop, a restart or a changed description, also resets it. A failed service is shown in red in `!Services`, with the last lines of its log, and is not started again until someone starts it.

The two kinds of supervision work at different scales:

| | A BEAM supervisor | The service manager |
|---|---|---|
| Restarts | One process, or a group | The whole program |
| Takes | The time to start a process, with no wait | A new emulator, after a wait of 1 to 60 seconds |
| Keeps | Every other process's state, the node's ETS tables, open sockets | The service's ports, which it holds open while the program starts again, and its state folder |
| Gives up | After its intensity, by ending itself | After ten quick ends, by marking the service failed |

So a failure in a Gleam, Elixir or Erlang service is dealt with in steps:

1. A child fails. Its supervisor starts it again immediately. The service carries on, and nothing outside it notices.
2. The child keeps failing. Its supervisor reaches its intensity and ends, and its own supervisor restarts the group, at a larger scale.
3. The top supervisor reaches its intensity and ends. In a Gleam program this ends `main`'s process, and the program prints the reason and stops the emulator with status 1. In an OTP application, the top supervisor's end ends the application, and what follows depends on the application's **type**, described below. The service's log contains the crash reports.
4. The manager sees the program end, and starts it again after the wait in the table. If the run was long, the wait is a second. If the program fails every time within ten seconds, the waits grow, and at the tenth quick end in a row the service is marked failed and left for a person to investigate.

The design intends faults to be mended at the lowest level that can mend them, and each level to give up, visibly, when it cannot. A program that restarts its own parts, and never reaches step 3, appears to the manager as a service that has run without trouble. The restarts are recorded in its log.

### An application's type

An OTP application is started with a type, which determines what its end does to the node:

| Type | When the application ends |
|---|---|
| `temporary` | It is reported, and the node carries on without it |
| `transient` | The node stops if it ended abnormally |
| `permanent` | The node stops |

`application:ensure_all_started(App)` starts an application as `temporary`. A service that starts its application this way, and whose top supervisor gives up, is left as a node that runs with nothing in it. The node does not end, so the manager does not start it again. A service should start its application as `permanent`, so that the node ends when the application does:

```
run        erl -noshell -pa ebin -eval application:ensure_all_started(notes,permanent)
```

Elixir's `Application.ensure_all_started/2` takes it as `type: :permanent`. A Gleam program is not affected, because its `main` runs linked to its supervisor, as described above.

### Ends on purpose

A Gleam service whose `main` returns, or a program that ends its emulator on purpose, also counts as an end, so with `restart always`, the default, the manager starts it again. `main` must not return while the service is to run.

## See also

- [supervisor, in the Erlang manual](../../erlang/library/09-otp-behaviours.md#supervisor)
- [Supervisors, in the gleam_otp chapter](../../gleam/library/11-gleam-otp.md#supervisors)
- [Supervisor, in the Elixir manual](../../elixir/library/09-processes-and-otp.md#supervisor)
- [Being started again, in the Erlang manual](../../erlang/riscos/04-writing-a-service.md#being-started-again)

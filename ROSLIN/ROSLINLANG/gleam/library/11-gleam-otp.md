# gleam_otp

The package `gleam_otp` brings OTP's two most used patterns of process to Gleam: the **actor**, a process that holds a state and handles messages one at a time, and the **supervisor**, a process that starts others and restarts them when they fail. This chapter describes `gleam_otp` 1.3.0, which needs `gleam_erlang` and `gleam_stdlib`. ROSLIN's `!Feeds` and `!DropBox` services are built with it.

## Actors

An actor is built with a **builder**. Start from `actor.new` with its first state, add the function that handles messages, and start the actor.

```gleam
import gleam/erlang/process.{type Subject}
import gleam/otp/actor

pub type Message {
  Add(Int)
  Total(reply_to: Subject(Int))
  Reset
}

fn handle(total: Int, message: Message) -> actor.Next(Int, Message) {
  case message {
    Add(n) -> actor.continue(total + n)
    Total(reply_to:) -> {
      process.send(reply_to, total)
      actor.continue(total)
    }
    Reset -> actor.continue(0)
  }
}

pub fn start() -> Result(actor.Started(Subject(Message)), actor.StartError) {
  actor.new(0)
  |> actor.on_message(handle)
  |> actor.start
}

pub fn main() {
  let assert Ok(started) = start()
  let counter = started.data
  process.send(counter, Add(5))
  process.send(counter, Add(6))
  let total = process.call(counter, 1000, Total)
  echo total                          // 11
}
```

`Total` is a constructor with one field, so `Total` itself is the function `fn(reply_to) { Total(reply_to:) }` that `process.call` needs.

### The builder

| Function | Does |
|---|---|
| `new(state: state) -> Builder(state, message, Subject(message))` | A builder with a first state; the started actor's data is its subject |
| `new_with_initialiser(timeout: Int, initialise: fn(Subject(message)) -> Result(Initialised(state, message, return), String))` | A builder whose state is created in the new process, by a function that may fail |
| `on_message(builder, handler: fn(state, message) -> Next(state, message))` | The function that handles each message |
| `named(builder, name: process.Name(message))` | Registers the actor under a name |
| `start(builder) -> Result(Started(return), StartError)` | Starts it, linked to the caller, and waits for it to be ready |

`Started(data)` is `Started(pid: Pid, data: data)`. `StartError` is `InitTimeout`, `InitFailed(String)` or `InitExited(ExitReason)`.

### What the handler returns

| Function | Means |
|---|---|
| `continue(state: state) -> Next(state, message)` | Carry on with this state |
| `stop() -> Next(state, message)` | End normally |
| `stop_abnormal(reason: String) -> Next(state, message)` | End with an error, which a supervisor sees |
| `with_selector(value: Next(state, message), selector: Selector(message))` | Carry on, receiving through this selector from now on |

### Initialisers

An initialiser runs in the new process, so it can create subjects that the process owns, open sockets or read files. If it fails, the start fails cleanly:

```gleam
actor.new_with_initialiser(1000, fn(self) {
  case read_settings() {
    Ok(settings) ->
      actor.initialised(settings)
      |> actor.returning(self)
      |> Ok
    Error(why) -> Error("cannot read settings: " <> why)
  }
})
|> actor.on_message(handle)
|> actor.start
```

| Function | Does |
|---|---|
| `initialised(state)` | The first state |
| `selecting(initialised, selector)` | The selector to receive with |
| `returning(initialised, return)` | The value `start` returns as `data` |

### Sending and calling

`actor.send` and `actor.call` are `process.send` and `process.call`. A `call` that receives no reply within its timeout panics in the caller.

## Supervisors

A supervisor starts its children in order, watches them, and restarts those that end, according to its strategy. A supervisor that has to restart children too often gives up and ends, so that its own supervisor can restart the whole group.

### Child specifications

`gleam/otp/supervision` describes a child:

| Function | Does |
|---|---|
| `worker(run start: fn() -> Result(actor.Started(data), actor.StartError)) -> ChildSpecification(data)` | A worker, started by the function |
| `supervisor(run start) -> ChildSpecification(data)` | A child that is itself a supervisor |
| `restart(child, restart: Restart) -> ChildSpecification(data)` | When it is started again: `Permanent` (always, the default), `Transient` (after an abnormal end), `Temporary` (never) |
| `timeout(child, ms ms: Int)` | How long it has to stop |
| `significant(child, significant: Bool)` | Whether its end can end the supervisor, with `auto_shutdown` |
| `map_data(child, transform)` | Converts what its start returns |

### Static supervisors

`gleam/otp/static_supervisor` supervises a fixed list of children:

```gleam
import gleam/erlang/process
import gleam/otp/static_supervisor as supervisor
import gleam/otp/supervision

pub fn main() {
  let assert Ok(_) =
    supervisor.new(supervisor.OneForOne)
    |> supervisor.restart_tolerance(intensity: 5, period: 10)
    |> supervisor.add(supervision.worker(start_store))
    |> supervisor.add(supervision.worker(start_listener))
    |> supervisor.start
  process.sleep_forever()
}
```

| Function | Does |
|---|---|
| `new(strategy strategy: Strategy) -> Builder` | `OneForOne`, `OneForAll` or `RestForOne` |
| `add(builder, child: ChildSpecification(data)) -> Builder` | A child, started after those added before |
| `restart_tolerance(builder, intensity: Int, period: Int)` | At most `intensity` restarts in `period` seconds |
| `auto_shutdown(builder, value: AutoShutdown)` | `Never`, `AnySignificant` or `AllSignificant` |
| `start(builder) -> Result(actor.Started(Supervisor), actor.StartError)` | Starts it |
| `supervised(builder) -> ChildSpecification(Supervisor)` | The supervisor, as a child of another supervisor |

| Strategy | When a child ends |
|---|---|
| `OneForOne` | That child is started again |
| `OneForAll` | Every child is stopped and all are started again |
| `RestForOne` | That child and those added after it are started again |

Children that other children need to find are started with names, using `actor.named`, so that a restarted child can be found again under the same name:

```gleam
pub fn start_store(name: process.Name(StoreMessage)) {
  fn() {
    actor.new(dict.new())
    |> actor.named(name)
    |> actor.on_message(handle_store)
    |> actor.start
  }
}

// in main, made once:
let store_name = process.new_name("store")
// ... supervisor.add(supervision.worker(start_store(store_name))) ...
let store = process.named_subject(store_name)
```

### Factory supervisors

`gleam/otp/factory_supervisor` supervises any number of children of one kind, added while it runs, such as one for each connection or each feed:

| Function | Does |
|---|---|
| `worker_child(template: fn(argument) -> actor.StartResult(data)) -> Builder` | A factory of workers, each started by the template with an argument |
| `supervisor_child(template) -> Builder` | A factory of supervisors |
| `named(builder, name)` | Registers the factory under a name |
| `restart_strategy(builder, restart_strategy: supervision.Restart)` | How its children are started again |
| `restart_tolerance(builder, intensity:, period:)`, `timeout(builder, ms:)` | As for a static supervisor |
| `start(builder)`, `supervised(builder)` | Starts it, or makes it a child |
| `get_by_name(name) -> Supervisor(argument, data)` | The factory by its name |
| `start_child(supervisor, argument) -> actor.StartResult(data)` | Starts one child |
| `count_children(factory) -> Int` | How many it has |

## gleam/otp/system

`gleam/otp/system` gives access to OTP's system messages, which every actor answers. `get_state(from: Pid) -> Dynamic` returns an actor's state, for debugging, and `suspend(pid)` and `resume(pid)` pause and resume it.

## Supervisors and the service manager

A Gleam service on ROSLIN has two levels of supervision. Inside the program, its supervisors restart its failed parts, each almost immediately. If the top supervisor gives up, or `main` returns, the emulator ends and the service manager restarts the whole program after its back-off. [Writing a service](../riscos/03-writing-a-service.md) describes the manager's side.

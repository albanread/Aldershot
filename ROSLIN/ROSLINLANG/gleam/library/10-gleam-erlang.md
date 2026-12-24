# gleam_erlang

The package `gleam_erlang` brings Erlang's processes, and some of its other types, to Gleam with types the compiler can check. Its main module is `gleam/erlang/process`. This chapter describes `gleam_erlang` 1.3.0. A project adds it with `gleam add gleam_erlang`, and it needs `gleam_stdlib`.

## Processes

A process runs a function concurrently with every other process, with its own memory and its own mailbox. Processes are cheap, and a program can have hundreds of thousands of them. The Erlang manual describes how they work underneath, and this chapter describes the Gleam interface.

| Function | Does |
|---|---|
| `spawn(running: fn() -> anything) -> Pid` | Starts a process, linked to the caller |
| `spawn_unlinked(a: fn() -> anything) -> Pid` | Starts one that is not linked |
| `self() -> Pid` | The caller's pid |
| `is_alive(a: Pid) -> Bool` | Whether a process is running |
| `sleep(a: Int) -> Nil` | Waits that many milliseconds |
| `sleep_forever() -> Nil` | Waits for ever, which keeps `main` from returning while other processes work |
| `kill(pid: Pid) -> Nil` | Ends a process immediately |
| `send_exit(to pid: Pid) -> Nil`, `send_abnormal_exit(pid, reason)` | Sends an exit signal |
| `link(pid pid: Pid) -> Bool`, `unlink(pid: Pid) -> Nil` | Makes or removes a link |
| `trap_exits(a: Bool) -> Nil` | Turns exit signals into messages, for `select_trapped_exits` |

A linked process that ends abnormally ends the processes linked to it, unless they trap exits. `spawn` links, so a crash in the child is a crash in the parent. That is usually what is wanted, and supervisors deal with it.

## Subjects

A **subject** is a typed channel to a process. A `Subject(message)` carries only values of type `message`, and only the process that created it, its **owner**, can receive from it. Any process that has the subject can send to it.

| Function | Does |
|---|---|
| `new_subject() -> Subject(message)` | Creates a subject owned by the caller |
| `send(subject: Subject(message), message: message) -> Nil` | Sends a message |
| `receive(from subject: Subject(message), within timeout: Int) -> Result(message, Nil)` | Waits up to `timeout` milliseconds for a message; `Error(Nil)` on timeout |
| `receive_forever(from subject: Subject(message)) -> message` | Waits as long as it takes |
| `call(subject, waiting timeout: Int, sending make_request: fn(Subject(reply)) -> message) -> reply` | Sends a request with a new subject for the reply, and waits for it; panics on timeout |
| `call_forever(subject, make_request) -> reply` | The same, with no timeout |
| `subject_owner(subject) -> Result(Pid, Nil)` | Its owner |
| `send_after(subject, delay: Int, message) -> Timer` | Sends a message later |
| `cancel_timer(timer: Timer) -> Cancelled` | Stops a timer |

```gleam
import gleam/erlang/process.{type Subject}

pub type Request {
  Double(Int, reply_to: Subject(Int))
}

pub fn main() {
  let server = process.new_subject()
  process.spawn(fn() { serve(server) })
  let answer = process.call(server, 1000, fn(reply) { Double(21, reply_to: reply) })
  io.println(int.to_string(answer))       // 42
}

fn serve(requests: Subject(Request)) -> Nil {
  let Double(n, reply_to:) = process.receive_forever(requests)
  process.send(reply_to, n * 2)
  serve(requests)
}
```

This program compiles, but does not work. The subject `server` is created in `main`, so `main` owns it and the spawned process cannot receive from it, and the call times out. The serving process must create its own subject and send it back:

```gleam
pub fn main() {
  let started = process.new_subject()
  process.spawn(fn() {
    let requests = process.new_subject()
    process.send(started, requests)
    serve(requests)
  })
  let assert Ok(server) = process.receive(started, 1000)
  let answer = process.call(server, 1000, fn(reply) { Double(21, reply_to: reply) })
  io.println(int.to_string(answer))
}
```

`gleam_otp`'s actors do this for you. See [gleam_otp](11-gleam-otp.md).

## Names

A process can register a **name**, so that other processes can send to it without being given a subject:

| Function | Does |
|---|---|
| `new_name(prefix prefix: String) -> Name(message)` | Creates a new name; call it once, at the start |
| `register(pid: Pid, name: Name(message)) -> Result(Nil, Nil)` | Registers a process under the name |
| `unregister(name) -> Result(Nil, Nil)` | Removes it |
| `named(name: Name(a)) -> Result(Pid, Nil)` | The process with the name |
| `named_subject(name: Name(message)) -> Subject(message)` | A subject that sends to whichever process has the name |

Each `new_name` creates a new atom, which is never freed. Create names when the program starts, never in a loop.

## Selectors

A **selector** waits for messages from several subjects at once, and for other kinds of message, and converts each to one type:

| Function | Does |
|---|---|
| `new_selector() -> Selector(payload)` | An empty selector |
| `select(selector, for subject: Subject(payload)) -> Selector(payload)` | Adds a subject of the same type |
| `select_map(selector, for subject: Subject(message), mapping transform: fn(message) -> payload)` | Adds a subject of another type, with a function to convert |
| `select_monitors(selector, mapping: fn(Down) -> payload)` | Adds the messages of every monitor |
| `select_specific_monitor(selector, monitor, mapping)` | Adds one monitor's |
| `select_trapped_exits(selector, handler: fn(ExitMessage) -> a)` | Adds exit signals, when trapped |
| `select_record(selector, tag: tag, fields arity: Int, mapping transform: fn(Dynamic) -> payload)` | Adds Erlang tuples tagged with an atom |
| `select_other(selector, mapping handler: fn(Dynamic) -> payload)` | Adds every other message |
| `deselect(selector, for subject)` | Removes a subject |
| `merge_selector(a, b)`, `map_selector(a, fun)` | Combines or converts selectors |
| `selector_receive(from selector, within timeout: Int) -> Result(payload, Nil)` | Waits for a message |
| `selector_receive_forever(from selector) -> payload` | Waits as long as it takes |
| `flush_messages() -> Nil` | Removes every message from the mailbox |

```gleam
pub type Event {
  Tick
  Line(String)
}

let selector =
  process.new_selector()
  |> process.select_map(ticks, fn(_) { Tick })
  |> process.select_map(lines, Line)

case process.selector_receive(selector, 5000) {
  Ok(Tick) -> ...
  Ok(Line(text)) -> ...
  Error(Nil) -> ...
}
```

`select_record` and `select_other` receive messages sent by Erlang code, such as a socket's `{tcp, Socket, Data}` in active mode.

## Monitors

| Function | Does |
|---|---|
| `monitor(pid: Pid) -> Monitor` | Starts watching a process |
| `demonitor_process(monitor monitor: Monitor) -> Nil` | Stops watching |
| `deselect_specific_monitor(selector, monitor)` | Removes it from a selector |

When the process ends, the watcher receives a `Down`, through a selector:

```gleam
pub type Down {
  ProcessDown(monitor: Monitor, pid: Pid, reason: ExitReason)
  PortDown(monitor: Monitor, port: Port, reason: ExitReason)
}

pub type ExitReason {
  Normal
  Killed
  Abnormal(reason: Dynamic)
}
```

## Other modules

| Module | Provides |
|---|---|
| `gleam/erlang/atom` | `Atom`: `create(String)`, `get(String) -> Result(Atom, Nil)` for one that exists, `to_string`, and a decoder. Never create atoms from outside text |
| `gleam/erlang/charlist` | `Charlist`, Erlang's string as a list: `to_string`, `from_string`, for externals that take or return one |
| `gleam/erlang/node` | `Node`: `self()`, `visible()`, `connect(Atom)`, `name(Node)`; on ROSLIN, nodes are on loopback only |
| `gleam/erlang/reference` | `Reference`, unique values: `new()` |
| `gleam/erlang/port` | `Port`, the type of Erlang's ports |
| `gleam/erlang/application` | `priv_directory(name: String) -> Result(String, Nil)`: where a package's `priv` folder is |

```gleam
import gleam/erlang/application

let assert Ok(priv) = application.priv_directory("notes")
// the notes package's priv folder, in the build or the shipment
```

## See also

- [gleam_otp](11-gleam-otp.md)
- [Externals](../language/10-externals.md)

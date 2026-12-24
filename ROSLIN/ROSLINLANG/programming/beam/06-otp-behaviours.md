# OTP behaviours

Most processes in a service do one of a few things: hold some state and answer requests about it, move between the states of a protocol, or supervise others. OTP provides each of these as a **behaviour**, a module that does the general work, such as receiving messages, replying, answering OTP's system messages and reporting crashes, and calls **callback functions** written by the programmer for the particular work. This chapter describes the behaviours a service uses, how they are grouped into applications, and how ROSLIN starts a finished program.

## Why behaviours

A server written by hand with `spawn` and `receive` works, but it must also handle the cases a small example omits: a caller that has ended, a request that never gets a reply, a request to stop cleanly, an unexpected message, a crash report that shows what the state was. A behaviour handles these once, in code that has been used for many years, and leaves the programmer only the decisions that belong to the program. Every process built from one can also be inspected and paused by the same tools, as [Observing a running service](09-observing-a-running-service.md) describes.

## gen_server

A **gen_server** is a process that holds a state and handles requests one at a time. Its callbacks are called in its own process, so they need no locks. While one request is being handled, the next waits in the mailbox.

```erlang
-module(counter).
-behaviour(gen_server).
-export([start_link/0, add/1, total/0]).
-export([init/1, handle_call/3, handle_cast/2, handle_info/2]).

start_link() -> gen_server:start_link({local, counter}, ?MODULE, 0, []).
add(N) -> gen_server:cast(counter, {add, N}).
total() -> gen_server:call(counter, total).

init(Total) -> {ok, Total}.
handle_call(total, _From, Total) -> {reply, Total, Total}.
handle_cast({add, N}, Total) -> {noreply, Total + N}.
handle_info(_Other, Total) -> {noreply, Total}.
```

| Kind of message | Sent by | Handled by |
|---|---|---|
| A call | `gen_server:call/2,3`; the caller waits for the reply | `handle_call(Request, From, State)` |
| A cast | `gen_server:cast/2`; the sender does not wait | `handle_cast(Request, State)` |
| Anything else, such as a timer's message or a socket's data | `!`, a port, a timer | `handle_info(Message, State)` |

Each callback returns the new state. `init/1` runs in the new process before `start_link` returns, so a server whose `init` fails is reported as not started, and its supervisor knows immediately. `terminate/2` is called when the server stops, if the server traps exits or stops itself.

The other languages provide the same facility in their own form:

| Language | A server |
|---|---|
| Elixir | `use GenServer`: OTP's `gen_server`, with Elixir names, `GenServer.call/2` and `GenServer.cast/2` |
| Gleam | `gleam/otp/actor`: an **actor**, a process with a typed state and a typed message, built with `actor.new` and `actor.on_message` |

A Gleam actor is not a `gen_server`, but is built by `gleam_otp` on Erlang's processes. However, it does answer OTP's system messages, so `sys:get_state/1` and the supervisors work with it as with any OTP process. Its messages are one Gleam type, checked by the compiler, where a `gen_server`'s requests are any term.

## gen_statem

A **gen_statem** is a process that is a state machine. What it does with an event depends on its current state, and it can set timers that are cancelled when the state changes. It suits protocols, such as a connection that must log in before it can send, and devices, such as a disc that is absent, present or being backed up. Its events are calls, casts and other messages, as a `gen_server`'s are. [OTP behaviours](../../erlang/library/09-otp-behaviours.md#gen_statem), in the Erlang manual, shows one. Elixir uses `:gen_statem` directly. Gleam has no wrapper for it in `gleam_otp`, so a Gleam program writes the states as a custom type in an actor's state.

## supervisor

A **supervisor** is a behaviour whose callback, `init/1`, returns its strategy, its restart intensity and its child specifications. [Supervisors](05-supervisors.md) describes it.

```erlang
-module(notes_sup).
-behaviour(supervisor).
-export([start_link/0, init/1]).

start_link() -> supervisor:start_link({local, ?MODULE}, ?MODULE, []).

init([]) ->
    Flags = #{strategy => rest_for_one, intensity => 5, period => 10},
    Children = [#{id => store, start => {notes_store, start_link, []}},
                #{id => listener, start => {notes_listener, start_link, []}}],
    {ok, {Flags, Children}}.
```

## Applications

An **application** is a group of modules with a supervision tree, started and stopped as one. It is also the unit in which OTP itself is delivered, and `kernel`, `stdlib` and `ssl` are applications. An application has:

- a **resource file**, `NAME.app`, in its `ebin`, which names its modules, the applications it needs started first, its settings, and its callback module;
- a **callback module** with the `application` behaviour, whose `start/2` starts the top supervisor and returns its pid, and whose `stop/1` is called after it has stopped.

`application:ensure_all_started(App)` starts an application after first starting every application it needs. When the node is told to stop, as it is by `SIGTERM`, the applications are stopped in the reverse of the order they were started, each one's supervision tree from the top down.

Gleam's build tool creates the resource file from `gleam.toml`, and Elixir's Mix creates it from `mix.exs`. In Erlang it is written by hand, as [Editing and projects](../../erlang/guide/05-editing-and-projects.md#the-application-resource-file) shows.

An application is started with a **type**, `temporary`, `transient` or `permanent`, which determines whether its end stops the node. A service should start its own application as `permanent`, for the reason given in [Supervisors](05-supervisors.md#an-applications-type).

## Releases

A **release** is a complete program: a set of applications at given versions, a **boot script** that names which to load and start, its settings, and, usually, a copy of the run-time system. On other systems it is made by `rebar3 release`, by Elixir's `mix release` or by OTP's `systools`, and started by a shell script, `bin/NAME start`, which runs `erlexec` with the boot script. OTP's release handler can also install a new version of a release into a running node. [Hot code and distribution](08-hot-code-and-distribution.md) describes why ROSLIN does not use it.

ROSLIN has no shell to run a release's start scripts, and `!Erlang` has no `rebar3`. A finished BEAM program is therefore started under the service manager in one of these ways:

| Form | Made by | Run line | ROSLIN's own services that use it |
|---|---|---|---|
| An erlang-shipment | `gleam export erlang-shipment` | `erl-shipment erlang-shipment` | `!Hello`, `!Feeds`, `!DropBox`, `!Backup`, `!Viewdata`, `!HelpView` |
| An escript | Elixir's `mix escript.build`, or an Erlang script | `escript NAME` | None |
| Compiled modules | `erlc`, or a project's build | `erl -noshell -pa ebin -eval ...` | None |
| A Mix release | `mix release`, on the build machine | `livebook-server release` | `!Livebook` |

**erl-shipment.** `gleam export erlang-shipment` writes a directory with each package's compiled modules, `NAME/ebin`, and a start script, `entrypoint.sh`. `!Erlang`'s `erl-shipment DIR` does what that script would do. It reads the package's name from the script's `PACKAGE=` line, adds every `DIR/*/ebin` to the code path, and runs the package's generated main module, which starts the package's application and calls `main`. The Gleam packages the program uses, such as `gleam_stdlib` and `gleam_otp`, are inside the shipment, so nothing outside `!Erlang` is needed to run it. [Writing a service](../../gleam/riscos/03-writing-a-service.md#how-erl-shipment-runs-it), in the Gleam manual, describes it.

**escript.** An escript is one file containing a program's compiled modules, which `escript` runs by calling its `main/1`. Elixir's `mix escript.build` includes Elixir itself in the file, so the service needs only `!Erlang` to run. `main/1` must not return while the service is to run.

**livebook-server.** Livebook is built on the build machine as a Mix release. `livebook-server`, in `!Elixir`'s `bin`, does what the release's start script would do. It sets the release's variables and Livebook's ports and folders, and runs `!Elixir`'s `elixir` on the release's boot script. It is specific to Livebook. [Livebook](../../elixir/riscos/05-livebook.md) describes it.

Whatever the form, the program is a node started by `erl`, with no shell and with standard output going to the service's log. When the manager stops the service with `SIGTERM`, the emulator calls `init:stop()`, which stops the applications in order and calls each server's `terminate/2` where it traps exits.

## See also

- [OTP behaviours, in the Erlang manual](../../erlang/library/09-otp-behaviours.md)
- [gleam_otp](../../gleam/library/11-gleam-otp.md)
- [Processes and OTP, in the Elixir manual](../../elixir/library/09-processes-and-otp.md)
- [Writing a service, in the Erlang manual](../../erlang/riscos/04-writing-a-service.md#the-run-line)

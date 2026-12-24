# OTP behaviours

A behaviour is a common pattern of process, such as a server or a supervisor, written once in OTP. A module that uses one supplies only the parts specific to it, as **callback** functions. This chapter describes the behaviours that most programs use: `gen_server`, `supervisor`, `gen_statem`, `gen_event` and `application`.

## gen_server

A `gen_server` is a process that holds a state and answers requests. OTP handles the receiving, the replying, the timeouts and the reporting of crashes.

```erlang
-module(kv).
-behaviour(gen_server).
-export([start_link/0, put/2, get/1, stop/0]).
-export([init/1, handle_call/3, handle_cast/2, handle_info/2, terminate/2]).

start_link() -> gen_server:start_link({local, ?MODULE}, ?MODULE, [], []).

put(K, V) -> gen_server:cast(?MODULE, {put, K, V}).
get(K) -> gen_server:call(?MODULE, {get, K}).
stop() -> gen_server:stop(?MODULE).

init([]) -> {ok, #{}}.

handle_call({get, K}, _From, State) -> {reply, maps:find(K, State), State}.

handle_cast({put, K, V}, State) -> {noreply, State#{K => V}}.

handle_info(Other, State) ->
    logger:warning("kv: unexpected message ~p", [Other]),
    {noreply, State}.

terminate(_Reason, _State) -> ok.
```

### The client functions

| Function | Does |
|---|---|
| `start_link(Name, Module, Args, Options)` | Starts the server linked to the caller, and waits for `init/1`. `Name` is `{local, Atom}`, `{global, Term}` or `{via, Mod, Term}`; `start_link/3` registers no name |
| `start/3,4`, `start_monitor/3,4` | The same, unlinked, or monitored |
| `call(Server, Request)`, `call(Server, Request, Timeout)` | Sends a request and waits for the reply, 5 seconds by default |
| `cast(Server, Request)` | Sends a request and does not wait |
| `reply(From, Reply)` | Replies later to a call the server held |
| `stop(Server)`, `stop(Server, Reason, Timeout)` | Stops the server, waiting for `terminate/2` |

If a `call` receives no reply in time, it fails with `{timeout, ...}` in the caller. If the server ends during the call, the caller fails with the server's reason.

### The callbacks

| Callback | Called | Returns |
|---|---|---|
| `init(Args)` | When the server starts | `{ok, State}`, `{ok, State, Timeout}`, `{stop, Reason}`, `ignore` |
| `handle_call(Request, From, State)` | For each `call` | `{reply, Reply, NewState}`, `{noreply, NewState}`, `{stop, Reason, Reply, NewState}` |
| `handle_cast(Request, State)` | For each `cast` | `{noreply, NewState}`, `{stop, Reason, NewState}` |
| `handle_info(Info, State)` | For any other message | As `handle_cast` |
| `handle_continue(Continue, State)` | After a return with `{continue, Continue}` | As `handle_cast` |
| `terminate(Reason, State)` | When it stops, if it traps exits or stops itself | Ignored |
| `code_change(OldVsn, State, Extra)` | When new code is loaded by a release upgrade | `{ok, NewState}` |
| `format_status(Status)` | When its state is shown in a crash report | The status to show |

Any `{noreply, ...}` or `{reply, ...}` return can end with a timeout in milliseconds, `hibernate`, or `{continue, Term}`. `init/1` can return `{ok, State, {continue, Term}}` to do slow work after `start_link` has returned.

Only `init/1`, `handle_call/3` and `handle_cast/2` are required.

## supervisor

A supervisor starts child processes, watches them, and restarts them when they end, according to a stated rule.

```erlang
-module(notes_sup).
-behaviour(supervisor).
-export([start_link/0, init/1]).

start_link() -> supervisor:start_link({local, ?MODULE}, ?MODULE, []).

init([]) ->
    Flags = #{strategy => one_for_one, intensity => 5, period => 10},
    Children = [
        #{id => store, start => {notes_store, start_link, []}},
        #{id => web, start => {notes_web, start_link, [8080]}, shutdown => 2000}
    ],
    {ok, {Flags, Children}}.
```

### Strategies

| Strategy | When a child ends |
|---|---|
| `one_for_one` | Only that child is started again |
| `one_for_all` | Every child is stopped and all are started again |
| `rest_for_one` | That child and those started after it are started again |
| `simple_one_for_one` | For many children of one kind, added while running with `start_child/2` |

**Intensity** and **period** limit restarts. After more than `intensity` restarts in `period` seconds the supervisor gives up, stops its children and ends itself, so that the failure passes to its own supervisor. The defaults are 1 in 5 seconds.

### Child specifications

| Key | Meaning | Default |
|---|---|---|
| `id` | A name for the child within this supervisor | required |
| `start` | `{M, F, A}`, called to start it; it must return `{ok, Pid}` | required |
| `restart` | `permanent` (always), `transient` (only after an abnormal end), `temporary` (never) | `permanent` |
| `shutdown` | Milliseconds to wait after asking it to stop, `brutal_kill`, or `infinity` | 5000 |
| `type` | `worker` or `supervisor` | `worker` |
| `significant` | Whether its end can end the supervisor, with `auto_shutdown` | `false` |

### Functions

| Function | Does |
|---|---|
| `start_child(Sup, Spec)` | Adds and starts a child |
| `terminate_child(Sup, Id)`, `restart_child(Sup, Id)`, `delete_child(Sup, Id)` | Stops, restarts or removes a child |
| `which_children(Sup)`, `count_children(Sup)` | The children |
| `stop(Sup)` | Stops a supervisor from outside its tree, new in OTP 29 |

A program is usually a tree, with a top supervisor whose children are workers and further supervisors. A fault low in the tree is handled there, whereas one that keeps recurring climbs until a whole part can be restarted cleanly.

## gen_statem

`gen_statem` is a process that behaves as a state machine, so what it does with an event depends on its current state.

```erlang
-module(door).
-behaviour(gen_statem).
-export([start_link/1, press/1]).
-export([init/1, callback_mode/0, locked/3, open/3]).

start_link(Code) -> gen_statem:start_link({local, door}, ?MODULE, Code, []).
press(Digit) -> gen_statem:cast(door, {digit, Digit}).

callback_mode() -> state_functions.

init(Code) -> {ok, locked, #{code => Code, got => []}}.

locked(cast, {digit, D}, #{code := Code, got := Got} = Data) ->
    case Got ++ [D] of
        Code -> {next_state, open, Data#{got := []}, [{state_timeout, 5000, lock}]};
        G when length(G) < length(Code) -> {keep_state, Data#{got := G}};
        _ -> {keep_state, Data#{got := []}}
    end.

open(state_timeout, lock, Data) -> {next_state, locked, Data};
open(cast, {digit, _}, Data) -> {keep_state, Data}.
```

`callback_mode()` returns `state_functions`, with a function for each state as above, or `handle_event_function`, with one `handle_event/4` for all. Events come from `gen_statem:call/2,3`, `cast/2`, ordinary messages (`info`), and timeouts that the machine sets for itself: an event timeout, a state timeout and named generic timeouts.

## gen_event

`gen_event` is an event manager, which is one process to which any number of **handlers** are added, each called for every event. OTP's `logger` has replaced it for logging. It remains useful for a few plug-in designs.

## Applications

An **application** is a group of modules with a supervision tree, started and stopped as one. It is described by its `.app` file, shown in [Editing and projects](../guide/05-editing-and-projects.md#the-application-resource-file). Its **callback module** starts the top supervisor:

```erlang
-module(notes_app).
-behaviour(application).
-export([start/2, stop/1]).

start(_Type, _Args) -> notes_sup:start_link().
stop(_State) -> ok.
```

| Function | Does |
|---|---|
| `application:ensure_all_started(App)` | Starts an application and every application it needs |
| `application:start(App)`, `application:stop(App)` | Starts or stops one |
| `application:get_env(App, Key)`, `application:get_env(App, Key, Default)` | A setting from the `.app` file's `env`, a `-config` file or the command line |
| `application:set_env(App, Key, Value)` | Changes a setting |
| `application:which_applications()` | The running applications |

A **release** is a set of applications with a boot script, made by `systools` or `reltool`, both in `!Erlang`. On ROSLIN a service is usually simpler, and runs `erl` with its applications on the code path and `-eval` to start them. See [Writing a service](../riscos/04-writing-a-service.md).

## proc_lib and sys

Processes started by `proc_lib:spawn_link/1` and its relatives take part in OTP's crash reports. The `sys` module talks to any OTP process: `sys:get_state(Pid)` returns its state, `sys:trace(Pid, true)` prints each event, and `sys:suspend/1` and `sys:resume/1` pause it.

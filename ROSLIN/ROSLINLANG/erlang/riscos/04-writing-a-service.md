# Writing a service

A **service** is a program that ROSLIN's service manager, `roslin-services`, runs in the background, either from the start of the machine, when it is asked, or when a connection arrives. The manager starts it in its own cell, gives it the network ports that its description names, keeps its output as a log, and restarts it when it ends. Erlang suits services well, because an Erlang program is built to keep running when parts of it fail. This chapter describes how an Erlang program becomes a service. Gleam and Elixir programs become services in the same way, on the same emulator.

## What a service is

A service is a directory whose name starts with `!`, like an application, in one of two places:

| Place | Linux path | Holds |
|---|---|---|
| `System.Services` | `/roslin/Services` | The services that come with ROSLIN, such as `!Hello`, `!Backup` and `!Livebook` |
| `Home.Services` | `/home/Services` | Your own |

The directory contains a text file named `!Service`, the **description**, and whatever else the service needs, such as its compiled modules, settings and data files. For an Erlang service:

```
Home.Services.!Clock.!Service
Home.Services.!Clock.ebin.clock/beam
Home.Services.!Clock.ebin.clock_app/beam
```

The manager reads every description when it starts, and again when anything in either folder changes. A new service directory copied into `Home.Services` is noticed immediately. A description that the manager cannot read is rejected, with the line and the reason shown in `!Services` and in the service's log, and the service is not run.

## The description

A description has one setting on each line, consisting of a name and its value. `|` starts a comment, as in RISC OS's own small files.

```
| !Clock: tells the time to anyone on the local network who asks
run        erl -noshell -pa ebin -s clock start
start      asked
listen     tcp 8013 network
memory     256M
```

| Setting | Values | Meaning |
|---|---|---|
| `run` | A command | The program and its arguments. Required |
| `start` | `boot` (the default), `desktop`, `asked`, `kept`, `connection` | When it runs: from the machine's start; the same as `boot`; only when started from `!Services` or `*ServiceStart`; the same, but with the machine too from then on, until it is stopped; when the first connection to one of its ports arrives |
| `restart` | `always` (the default), `failed`, `never` | When it is started again: whenever it ends; only when it ends with an error status or a signal; never |
| `stop` | `term` (the default), `int` | The signal that asks it to stop: `SIGTERM` or `SIGINT` |
| `stopwait` | Seconds, 1 to 600 | How long it has to stop before it is killed; 10 by default |
| `listen` | `tcp` or `udp`, a port, a scope | A port it is given; one line for each. The scope is `machine`, `network` or `anywhere`; `own` after `machine` lets the program bind the port itself |
| `ready` | `started` (the default), `notify` | When it counts as running: once started, or once it writes `READY` |
| `startwait` | Seconds, 1 to 600 | How long a `ready notify` service has to write `READY`; 30 by default |
| `memory` | A size, such as `256M` or `1G`, at least `16M` | Its address-space limit; 512M by default |
| `files` | A number, 16 to 65536 | Its limit of open files; 1024 by default |
| `reads`, `writes` | A folder of Home, such as `Home.Documents` | A folder it may read, or read and write; one line for each |
| `environment` | `NAME=value`, with no spaces | A variable set in its environment; one line for each |
| `needs` | Another service's name, without its `!` | It is started only once that service is running; one line for each |
| `network` | `on`, `off` | Whether it runs on the machine's network. Without this line it does so when it has a `network`, `anywhere` or `own` port, or `distribution loopback`. Any other service has a network of its own that holds only loopback; its `machine` ports work all the same, but a service that makes connections to other machines needs `network on` |
| `distribution` | `off` (the default), `loopback` | An Erlang node of its own on the loopback address; see [Distribution and \*ServiceShell](05-distribution-and-service-shell.md) |
| `user` | `desktop` | Runs as the desktop's user. Only a service in `System.Services` may use this setting |

A service in `Home.Services` does not follow its `start` rule until you have started it once, because any program could put a folder there. Its log says so, and says it again when its description changes. `*ServiceStart` and Start in `!Services` are enough, and so is dropping the service's folder on `!Services`, which copies it into `Home.Services`. The tick Start with the machine in `!Services` makes a `start asked` service start with the machine as well, and so does `roslin-services boot NAME on`, typed in a task window.

A setting that the manager does not recognise is rejected with `no setting NAME`, so that a misspelt `listen` does not silently leave a port closed.

### The run line

The `run` line is split into words at spaces. There is no quoting, so no argument can contain a space. The first word is the program:

- a name containing a `/` is a Linux path;
- otherwise, a file of that name in the service's directory, or a RISC OS path within it, such as `bin.start`;
- otherwise, one of the language commands below, found in `/roslin/Apps`.

| Command | Program |
|---|---|
| `erl` | `!Erlang/bin/erl` |
| `erl-shipment` | `!Erlang/bin/erl-shipment` |
| `escript` | `!Erlang/bin/escript` |
| `python3`, `python` | `!Python3/bin/python3` |
| `tclsh` | `!Tcl/bin/tclsh` |
| `livebook-server` | `!Elixir/bin/livebook-server` |

The program starts in the service's directory, so relative paths in its arguments, such as `-pa ebin`, are found there.

An Erlang service can be run in three ways:

```
run        erl -noshell -pa ebin -s clock start
run        erl -noshell -pa ebin -eval application:ensure_all_started(notes,permanent)
run        escript clock.escript
```

The first calls `clock:start()`, which must start the service's processes and return. The second starts an OTP application and everything it needs, as `permanent`, so that the emulator ends if the application's top supervisor gives up and the manager can restart the service. If it were started as `temporary`, the default, the emulator would keep running with nothing in it. The third runs an escript, whose `main/1` must not return while the service is to keep running. An `-eval` expression must contain no spaces.

## Where it runs

A service runs in a **cell**, which is a part of the system arranged for it alone.

- **Its own user.** Each service has its own Linux user, from 20000 to 29999, which is the same at every start. It cannot signal, trace or read another service, the desktop or your programs.
- **Its directory**, read-only. A service cannot change its own program.
- **Its state folder**, read-write, which is the place for its data, its Mnesia tables and its caches. `HOME` and `SERVICE_STATE` both name it.
- **No Home**, except the folders its `reads` and `writes` lines name, at their usual paths. A folder named by `writes` is created if it does not exist, and whatever the service creates in it belongs to Home's owner, so that the desktop can use it.
- **The system**, read-only, as every program sees it, including `/roslin/Apps` and therefore `!Erlang`.
- **Not** `/state`, `/run`, `/sys`, `/boot`, `/root`, or the keyring's and installer's folders.
- **Its own processes** only.
- **The network**, only if its description needs it, as the `network` setting above explains. It is then outbound as for any program, and inbound only on the ports its `listen` lines name.

## Its environment

The manager starts the program with this environment, together with the variables from the `environment` lines:

| Variable | Value |
|---|---|
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `HOME`, `SERVICE_STATE` | Its state folder |
| `SERVICE_NAME` | Its name, without the `!` |
| `SERVICE_DIR` | Its directory |
| `LANG` | `C.UTF-8` |
| `LISTEN_FDS` | The number of sockets it is given, when it has any |
| `LISTEN_PID` | `2`, its process number within the cell |
| `LISTEN_NAMES` | The sockets, in order, as `tcp:8013:network,udp:5000:machine` |
| `SERVICE_NOTIFY` | The file descriptor for `READY` and `STATUS=` |
| `SERVICE_HOME` | `/home`, when it has `reads` or `writes` lines |
| `SERVICE_DISCS` | The discs and shares it may write, as `Disc.Backup=/run/roslin-discs/Backup` |
| `ERL_FLAGS` | Its node's name and port, with `distribution loopback` |

```erlang
State = os:getenv("SERVICE_STATE", "."),
Name = os:getenv("SERVICE_NAME", "clock").
```

## Its ports

The manager opens each socket that a `listen` line names, binds it and listens on it, before the service starts. The service receives them as file descriptors 3, 4 and so on, in the order of the lines. This is how systemd passes sockets, and the variables have systemd's names.

| Scope | Bound on | Who can reach it |
|---|---|---|
| `machine` | 127.0.0.1, IPv4 | Programs on this machine |
| `network` | Every address, IPv4 and IPv6 | This machine and the local network |
| `anywhere` | Every address, IPv4 and IPv6 | Any machine that can reach this one |

A `network` or `anywhere` port is opened in ROSLIN's firewall while the service is wanted, and closed when it is not; see [Ports, the firewall and the desktop](06-ports-firewall-desktop.md). Because the manager keeps the sockets open while the service is being restarted, a connection that arrives in the meantime waits instead of being refused.

`gen_tcp` takes a socket that is already open with the option `{fd, N}`. It must be given port 0, no `ip` option, and the socket's family, which is `inet6` for a `network` or `anywhere` socket and `inet` for a `machine` one. When it is run by hand, outside the manager, the program can open its own port instead:

```erlang
%% The socket the service manager handed over, or, run by hand,
%% the port on this machine only.
listen(Port) ->
    Opts = [binary, {packet, line}, {active, false}],
    case os:getenv("LISTEN_FDS") of
        false ->
            gen_tcp:listen(Port, [{ip, {127, 0, 0, 1}}, {reuseaddr, true} | Opts]);
        _ ->
            case gen_tcp:listen(0, [inet6, {fd, 3} | Opts]) of
                {ok, L} -> {ok, L};
                _ -> gen_tcp:listen(0, [inet, {fd, 3} | Opts])
            end
    end.
```

For UDP, use `gen_udp:open(0, [inet6, {fd, 3} | Opts])`.

A service that must bind its port itself, because a library it uses insists on doing so, may specify `listen tcp PORT machine own`. The manager then binds nothing, and checks when the service writes `READY` that the port is being listened on by the service's own user, on loopback only. Only a `machine` port can be the program's own.

With `start connection`, the manager listens with no service running, and starts the service when the first connection arrives, passing it the socket with the connection waiting.

## Saying it is ready

A service with `ready started` counts as running once it has started. A service with `ready notify` counts as running only when it writes `READY` on the descriptor whose number is in `SERVICE_NOTIFY`. Another service that `needs` it waits until then. A service that has not written `READY` within its `startwait` is stopped, and counted as a quick end.

Any service may also write `STATUS=` and a line of text on the same descriptor, at any time. The manager keeps the last one, and `!Services` shows it beside the service, as `!Backup` shows `backed up 19 Nov 02:15, 2 copied`.

The descriptor is the write end of a pipe that is already open. Erlang writes to it through a port opened on that descriptor:

```erlang
%% Sends a line to the service manager: <<"READY">> or <<"STATUS=...">>.
notify(Line) ->
    case os:getenv("SERVICE_NOTIFY") of
        false -> ok;                                   % not run as a service
        Fd ->
            N = list_to_integer(Fd),
            Port = case get(notify_port) of
                       undefined ->
                           P = open_port({fd, N, N}, [out, binary]),
                           put(notify_port, P),
                           P;
                       P -> P
                   end,
            port_command(Port, [Line, $\n]),
            ok
    end.
```

```erlang
notify(<<"READY">>),
notify(<<"STATUS=serving 3 clients">>).
```

The port belongs to the process that opened it. Call `notify/1` from one long-lived process, such as the service's top server.

## Its log

Everything the service writes to standard output and standard error is sent to the manager, which writes each line, with the time, to the service's log. The log keeps the last 1 MB and one older 1 MB file. The manager adds its own lines: started, ended with a status, started again after a wait, marked failed.

`io:format/2` and `logger` both write to the log. Write a line for each event worth knowing about, and nothing for each request, so that the log stays readable.

| To read it | Use |
|---|---|
| The last 20 lines | `*ServiceLog NAME` |
| The last N lines | `*ServiceLog NAME N` |
| Following new lines | `!Services`, the service's row |

The log belongs to root and is kept in the manager's state folder (`/home/.roslin/services/NAME` on a machine), outside the service's cell. A service cannot read or change its own log.

## Being started again

A service that ends is restarted according to its `restart` rule. A run of less than ten seconds is a **quick end**, and after consecutive quick ends the service is restarted after an increasing wait:

| Quick ends in a row | Wait before the next start |
|---|---|
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 to 9 | 60 s |
| 10 | Not started: the service is marked failed |

A run that lasts longer than ten seconds resets the count to zero. A failed service is shown in red in `!Services`, with the last lines of its log, and is not started again until you start it.

Inside the program, a supervisor does the same for each part. A fault in one connection's process ends that process only, whereas a fault that the supervisors cannot handle ends the emulator, and the manager restarts it.

## Being stopped

`*ServiceStop`, `!Services` and the machine's shutdown stop a service by sending it `SIGTERM`, or `SIGINT` with `stop int`. The emulator responds to `SIGTERM` by calling `init:stop()`, which stops every application in the reverse of the order in which they started, calling each `stop/1` and each server's `terminate/2`. If the service has not ended within its `stopwait`, its whole process group is killed.

## Memory

The `memory` setting is a limit on the emulator's address space. It does not limit its resident memory. The emulator reserves much more address space than it uses, so `!Erlang`'s `erl` shrinks two of its reservations to fit the limit, as [The !Erlang application](../guide/01-the-application.md#the-erl-program) describes. 256M is enough for a small service, but one that keeps large tables needs more. The limit applies to each process of the service separately, so a program that the service starts has its own limit.

The Task Manager shows each service's resident memory against its limit.

## Asking a service to do something

`roslin-services ask NAME WORD`, typed in a task window, writes `WORD` to a file named `Asked` in the service's state folder. A service that looks for that file from time to time can act on it and remove it. `!Backup` uses it for `ask Backup run`, which requests an immediate backup. The Run now button in `!Services` sends the word `run` to the service chosen.

```erlang
check_asked() ->
    File = filename:join(os:getenv("SERVICE_STATE", "."), "Asked"),
    case file:read_file(File) of
        {ok, <<"run", _/binary>>} -> file:delete(File), run_now;
        _ -> nothing
    end.
```

## The commands

| Command | Does |
|---|---|
| `*Services` | Lists the services, their states and their ports |
| `*ServiceStart NAME` | Starts a service |
| `*ServiceStop NAME` | Stops it; it is not started again until asked |
| `*ServiceRestart NAME` | Stops it and starts it again |
| `*ServiceLog NAME [LINES]` | Prints the last lines of its log |
| `*ServiceShell NAME` | A shell inside it, with `distribution loopback` |

`!Services` does the same from the desktop, with the firewall's state, and the Task Manager shows each service's memory and processor time.

## A whole example

`!Clock` answers each connection on port 8013 with the time, and closes it. Its source is `src/clock.erl`:

```erlang
-module(clock).
-export([start/0, init/0]).

%% Called by -s clock start: starts the listener and returns.
start() ->
    Pid = proc_lib:spawn(?MODULE, init, []),
    register(clock, Pid),
    ok.

init() ->
    {ok, L} = listen(8013),
    io:format("clock: answering~n"),
    accept(L).

accept(L) ->
    case gen_tcp:accept(L) of
        {ok, S} ->
            P = spawn(fun() -> receive go -> answer(S) end end),
            ok = gen_tcp:controlling_process(S, P),
            P ! go;
        {error, Why} ->
            io:format("clock: accept failed: ~p~n", [Why]),
            timer:sleep(100)
    end,
    accept(L).

answer(S) ->
    Now = calendar:system_time_to_rfc3339(erlang:system_time(second)),
    gen_tcp:send(S, [Now, "\r\n"]),
    gen_tcp:close(S).

listen(Port) ->
    Opts = [binary, {active, false}],
    case os:getenv("LISTEN_FDS") of
        false -> gen_tcp:listen(Port, [{ip, {127, 0, 0, 1}}, {reuseaddr, true} | Opts]);
        _ ->
            case gen_tcp:listen(0, [inet6, {fd, 3} | Opts]) of
                {ok, L} -> {ok, L};
                _ -> gen_tcp:listen(0, [inet, {fd, 3} | Opts])
            end
    end.
```

Its description is `!Service`:

```
| !Clock: the time, on port 8013, for the local network
run        erl -noshell -pa ebin -s clock start
start      asked
listen     tcp 8013 network
memory     256M
```

To build and install it:

1. Create `/home/projects/erlang/clock` with `src/clock.erl` and `!Service` in it.
2. In a task window there, enter `*Erlc -o ebin src/clock.erl`. Try it by hand with `*Erl -noshell -pa ebin -s clock start`, which answers on 127.0.0.1 only.
3. Create `Home.Services.!Clock`, and copy `!Service` and `ebin` into it. The manager notices it immediately.
4. Enter `*ServiceStart Clock`, or choose Start in `!Services`.
5. `*ServiceLog Clock` shows `clock: answering`.

If the listener's process fails, the emulator carries on with nothing listening. A sturdier service places the listener under a supervisor, as [OTP behaviours](../library/09-otp-behaviours.md#supervisor) shows, so that it is restarted. If no supervisor can recover it, the service ends the emulator so that the manager restarts it.

## Gleam and Elixir services

A Gleam program is made into a service with `gleam export erlang-shipment`, which writes a directory of compiled modules and a start script. ROSLIN cannot run the script, so the description runs `!Erlang`'s `erl-shipment` instead:

```
run        erl-shipment erlang-shipment
```

`erl-shipment DIR [ARGUMENTS]` reads the package's name from the line `PACKAGE=` of `DIR/entrypoint.sh`, adds every `DIR/*/ebin` to the code path, and runs the package's main module, `PACKAGE@@main:run(PACKAGE)`, with `-noshell`, and the arguments after `-extra`. The Gleam manual describes Gleam services in full, and most of ROSLIN's own services are of that kind. The Elixir manual describes Elixir's.

## See also

- [Distribution and \*ServiceShell](05-distribution-and-service-shell.md)
- [Ports, the firewall and the desktop](06-ports-firewall-desktop.md)
- [OTP behaviours](../library/09-otp-behaviours.md)

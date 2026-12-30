# The environment and processes

An Erlang program on ROSLIN is the Linux process `beam.smp`. This chapter describes what the process receives from ROSLIN when it starts, how its exit status returns to RISC OS, the signals it can receive, and how it runs other programs, which on ROSLIN must be done without a command shell.

## Environment variables

`os:getenv/1` reads the Linux environment. These variables matter to Erlang programs on ROSLIN:

| Variable | Set by | Value |
|---|---|---|
| `HOME` | ROSLIN, or the service manager | `/home` for the desktop's programs; a service's state folder for a service |
| `PATH` | ROSLIN | The directories where Linux programs are found, such as `/roslin/bin`. `!Erlang`'s `bin` is not among them |
| `ROSLIN_TASKWINDOW` | A task window | `1` |
| `TERM` | A task window | `xterm-256color`, or `dumb` in an editor's window |
| `ROOTDIR`, `BINDIR`, `EMU`, `PROGNAME` | `!Erlang`'s `erl` | Where OTP is, as OTP's own `erl` script would set them |
| `ERL_FLAGS` | The service manager, for distribution | See [Distribution and \*ServiceShell](05-distribution-and-service-shell.md#a-service-with-distribution) |
| `SERVICE_NAME`, `SERVICE_DIR`, `SERVICE_STATE`, `LISTEN_FDS`, `SERVICE_NOTIFY` and others | The service manager | See [Writing a service](04-writing-a-service.md#its-environment) |

RISC OS system variables, such as `Erlang$Dir`, are not Linux environment variables, and a program does not see them. Those that a program needs must be passed by the command that starts it:

```
*Erl -noshell -run tool main <Erlang$Dir> -s init stop
```

The command line expands `<Erlang$Dir>` before `erl` runs, and the program receives the path as an argument.

## The current directory

A program started in a task window inherits the command line's current directory, which `*Dir` sets. A service starts in its own directory. A program started any other way should not rely on its current directory. It can find its own files from the code path:

```erlang
Dir = filename:dirname(code:which(?MODULE)),     % its ebin directory
Data = filename:join([Dir, "..", "priv", "words.txt"]).
```

For an OTP application, `code:priv_dir(App)` returns its `priv` directory.

## Exit status

When the emulator ends, its exit status becomes the RISC OS return code, which an Obey file reads from `Sys$ReturnCode`:

| How the program ends | Return code |
|---|---|
| `halt()`, `init:stop()` | 0 |
| `halt(N)`, `init:stop(N)` | N |
| A failure to start, or `halt(String)` | 1 |
| A signal | 128 plus the signal's number |

A service's exit status decides whether the manager starts it again, when its description specifies `restart failed`; see [Writing a service](04-writing-a-service.md#being-started-again).

## Signals

| Signal | Sent when | The emulator's default |
|---|---|---|
| `SIGINT` | Escape in a task window | Shows the break menu; ends immediately with `+B` |
| `SIGTERM` | A service is stopped, with `stop term`, the default | Calls `init:stop()`, which stops the applications in order and ends |
| `SIGHUP` | A task window is closed | Ends immediately |
| `SIGQUIT` | By hand | Ends immediately, as `halt()` does |
| `SIGKILL` | A task window that did not close in time; a service that did not stop in its `stopwait` | Cannot be caught |
| `SIGUSR1` | By hand | Ends, writing a crash dump |

`os:set_signal(Signal, Option)` changes how the emulator treats `sighup`, `sigterm`, `sigusr1`, `sigusr2`, `sigchld`, `sigstop`, `sigtstp`, `sigquit`, `sigalrm` and `sigint`. The option is `default`, `ignore`, or `handle`, which turns the signal into an event that the `erl_signal_server` process passes to its handlers:

```erlang
-module(on_hup).
-behaviour(gen_event).
-export([install/0, init/1, handle_event/2, handle_call/2]).

install() ->
    os:set_signal(sighup, handle),
    gen_event:swap_handler(erl_signal_server, {erl_signal_handler, []}, {?MODULE, []}).

init(_) -> {ok, #{}}.
handle_event(sighup, S) -> logger:notice("reloading settings"), reload(), {ok, S};
handle_event(Other, S) -> erl_signal_handler:handle_event(Other, S).
handle_call(_, S) -> {ok, ok, S}.

reload() -> ok.
```

Because `SIGTERM` already stops the system cleanly, a service does not need its own handler for it, because its applications' `stop/1` callbacks and its servers' `terminate/2` callbacks are run.

## Running other programs

Erlang runs another program through a **port**. On other systems `open_port({spawn, "command line"}, ...)` and `os:cmd/1` pass a command line to `/bin/sh`. ROSLIN has no `/bin/sh`, so both fail. Use `{spawn_executable, Path}`, which runs a program directly, with its arguments as a list:

```erlang
run(Program, Args) ->
    Path = os:find_executable(Program),
    Port = open_port({spawn_executable, Path},
                     [{args, Args}, binary, exit_status, stderr_to_stdout, use_stdio]),
    collect(Port, []).

collect(Port, Acc) ->
    receive
        {Port, {data, Data}} -> collect(Port, [Acc, Data]);
        {Port, {exit_status, Status}} -> {Status, iolist_to_binary(Acc)}
    end.
```

```erlang
run("ls", ["-l", "/home/Documents"])
```

`os:find_executable/1` searches `PATH`. A program that is not found there is named by its full path, such as `/roslin/Apps/!Python3/bin/python3`.

### Options for open_port

| Option | Meaning |
|---|---|
| `{args, [String]}` | The program's arguments, without its name |
| `{arg0, String}` | Its name as the program sees it |
| `{cd, Dir}` | Its current directory |
| `{env, [{Name, Value}]}` | Variables to add, or with `false` to remove |
| `exit_status` | Sends `{Port, {exit_status, N}}` when it ends |
| `binary` | Data as binaries |
| `{line, N}` | Data in lines, as `{eol, Line}` and `{noeol, Part}` |
| `{packet, N}` | Data framed by an N-byte length |
| `stderr_to_stdout` | Its standard error joined to its output |
| `use_stdio` | The default: its standard input and output are the port |
| `eof` | Sends `{Port, eof}` instead of closing at end of output |

`port_command(Port, Data)` writes to the program's standard input, and `port_close(Port)` closes it, which a program reading until end of input sees as the end of its input.

### What cannot be run this way

- **A `*` command.** RISC OS commands are not Linux programs, and Erlang has no way to call the RISC OS command line. An Obey file cannot be run either.
- **A shell script.** It needs `/bin/sh`.
- **OTP's `run_erl` and `to_erl`**, and anything else that runs a command line through the shell. They are in `!Erlang`'s `erts-17.1.1/bin` but cannot work on ROSLIN.

### File descriptors as ports

`open_port({fd, In, Out}, Options)` opens a port on file descriptors that the emulator already has open. A service uses it to write to the descriptor that the service manager provides for `READY` and `STATUS=`; see [Writing a service](04-writing-a-service.md#saying-it-is-ready).

## See also

- [Running programs](../guide/02-running-programs.md)
- [The system and time](../library/07-os-and-time.md)

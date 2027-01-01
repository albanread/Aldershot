# The description

A service's description is the text file `!Service` in its directory. It has one setting on each line, a name and its value, separated by spaces. `|` starts a comment, which runs to the end of the line. At most 1023 bytes of a line are read.

Each setting is checked as it is read. If the manager does not know a setting, a value is outside its setting's range, or the description has no `run` line, the whole description is refused with the words `line N:` and the reason. A refused service is shown as `refused` in `!Services`, with the reason, and is not run. A misspelt setting therefore never passes unnoticed.

## The settings

| Setting | Values | Meaning |
|---|---|---|
| `run` | A program and its arguments | Required. What to run. See [The run line](#the-run-line) |
| `start` | `boot` (the default), `desktop`, `asked`, `kept`, `connection` | When it runs. `boot` and `desktop`: as soon as the manager reads it, for a service that [the user has allowed](#a-service-in-home). `asked`: only when it is started from `!Services` or by `*ServiceStart`. `kept`: as `asked`, but once started it starts with the machine too, until it is stopped. `connection`: the manager binds its ports and starts it when the first connection arrives. `connection` needs a `listen` line |
| `restart` | `always` (the default), `failed`, `never` | Whether it is restarted after an end that was not asked for: always, only after a status other than 0 or a signal, or never |
| `stop` | `term` (the default), `int` | The signal that asks it to stop: `SIGTERM` or `SIGINT` |
| `stopwait` | 1 to 600 seconds, 10 by default | How long a stop waits before the service is killed |
| `ready` | `started` (the default), `notify` | When it counts as running: once it has started, or once it writes `READY` |
| `startwait` | 1 to 600 seconds, 30 by default | How long a `ready notify` service has to write `READY` before it is killed |
| `listen` | `tcp` or `udp`, a port from 1 to 65535, a scope, and optionally `own` | A port it is given. The scope is `machine`, `network` or `anywhere`. One line for each port, and each port named once |
| `listen` | `unix desktop` | A Unix socket, `/run/roslin/services/unix/Name`, which the desktop's programs can connect to and the network cannot. One for each service |
| `memory` | A size of 16M or more, with K, M or G; 512M by default | The limit on the address space of each of its processes |
| `files` | 16 to 65536, 1024 by default | The limit on the files each of its processes may have open |
| `reads` | `Home`, or a folder of Home such as `Home.Documents` | A folder it may read. One line for each |
| `writes` | A folder of Home | A folder it may read and write. One line for each |
| `needs` | Another service's name, without its `!` | It is started only once that service is up. One line for each |
| `network` | `on`, `off` | Whether it can reach the network. Without this line, a service whose ports are all `machine` ports, or that has none, cannot reach other machines, and any other service can. A `machine` port that is `own`, `distribution loopback` and `user desktop` each let it reach them too. A service that fetches from other machines and has no `network` port, such as `!Feeds`, needs `network on` |
| `environment` | `NAME=value`, with no spaces | A variable set in its environment. One line for each |
| `distribution` | `off` (the default), `loopback` | For a BEAM service, its own node on 127.0.0.1, which `*ServiceShell` can reach |

Only a service in `System.Services` may use the settings `user desktop`, which runs it as the desktop's user, `listen ... kernel`, `keyring mail:`, which lets it use the mail passwords in the keyring, and `writes Disc.NAME` or `writes Share.NAME` for a removable disc or a network share. Those are for ROSLIN's own services, such as `!Backup`.

Each service in `System.Services` specifies `start asked`, or `start kept` in the case of `!Backup` and `!Daybook`, so that none of ROSLIN's services runs until the user starts it.

## A service in Home

Any program can write a directory in `Home.Services`, so the manager does not follow the `start` rule of a service there until the user has started it once, from `!Services` or with `*ServiceStart`. Dropping a service on `!Services` and clicking Copy also counts. The manager keeps a copy of the description that was allowed. If the description changes later, the service again waits for the user to start it.

## The run line

The `run` line is split into words at spaces. There is no quoting, so no argument can contain a space. The first word is the program:

1. A word with a `/` in it is a Linux path, used unchanged.
2. Otherwise, a file of that name in the service's directory, or a RISC OS path within it, such as `bin.start`.
3. Otherwise, one of the language commands below, found in `/roslin/Apps`.

| Command | Program |
|---|---|
| `erl-shipment` | `!Erlang/bin/erl-shipment`, which runs a Gleam program exported as an erlang-shipment |
| `escript` | `!Erlang/bin/escript`, which runs an Erlang escript, or an Elixir program built as one |
| `erl` | `!Erlang/bin/erl`, the Erlang emulator |
| `livebook-server` | `!Elixir/bin/livebook-server` |
| `python3`, `python` | `!Python3/bin/python3` |
| `tclsh` | `!Tcl/bin/tclsh` |

The program starts in the service's directory, so the files named in its arguments are found there. The application that contains the program, such as `!Python3` or `!LuaJIT`, is made visible in the service's cell, so a program named by its path in `/roslin/Apps` finds its own files.

## Examples

A Gleam web service for the local network, started when asked:

```
| !Notes: notes for the household
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8085 network
writes     Home.Notes
```

A Python service for this machine only, which reports when it is ready:

```
| !Greeter: says hello to programs on this machine
run        python3 -u greeter.py
start      asked
ready      notify
listen     tcp 8087 machine
```

A job that runs once at each start of the machine and then ends:

```
| !Starts: notes the time of each start
run        /roslin/Apps/!LuaJIT/luajit starts.lua
start      boot
restart    never
```

## See also

- [What a service is given](03-what-a-service-is-given.md)
- [Ports and the firewall](04-ports-and-the-firewall.md)
- [A service in each language](06-a-service-in-each-language.md)

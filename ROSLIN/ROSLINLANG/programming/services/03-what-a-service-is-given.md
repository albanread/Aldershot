# What a service is given

A service runs with the least that it needs: its own user, its own cell, no special privileges, and only the folders of Home that its description names. This chapter describes the place a service runs in, its environment, its descriptors, and the lines it can send to the manager.

## Its own user

Each service runs as its own Linux user, numbered from 20000 to 29999. The number is chosen the first time the service runs, and stays the same at every later start. A service therefore cannot signal, trace or read another service, the desktop or the user's programs, and the files it creates belong to it.

## Its cell

A service runs in a **cell**, which is a view of the system arranged for it alone.

| It sees | How |
|---|---|
| The system, with `/roslin/Apps` | Read-only, as every program sees it |
| Its own directory | Read-only. A service cannot change its own program |
| Its state folder | Read and write. `HOME` and `SERVICE_STATE` both name it. It is the place for its data, its tables and its caches |
| The folders its `reads` lines name | Read-only, at their usual paths, such as `/home/Documents` |
| The folders its `writes` lines name | Read and write, at their usual paths. A folder that does not exist is created. What the service creates in it belongs to Home's owner, so that the desktop can use it |
| `/tmp` | Its own folder, of 64 MB |
| The network | Inbound, only on the ports its `listen` lines name. Outbound, if it has a `network` or `anywhere` port, or a `machine` port that is `own`, or if its description has `distribution loopback`, `user desktop` or `network on`. `network off` takes that away, except with `distribution loopback`. Any other service has a network of its own that reaches nothing else, though its `machine` ports still work |

It does not see the rest of Home, or `/state`, `/run`, `/root`, `/sys`, `/boot`, the keyring's folders or the installer's. It sees only its own processes. If a `reads` or `writes` folder leads outside Home, the start is refused.

## Its descriptors and environment

| Descriptor | Contains |
|---|---|
| 0 | `/dev/null`. A service has no keyboard |
| 1 and 2 | A pipe that the manager reads as its log |
| 3, 4 and on | Its listening sockets, in the order of its `listen` lines |
| The next | Its notify descriptor, whose number is in `SERVICE_NOTIFY` |

| Variable | Value |
|---|---|
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `HOME`, `SERVICE_STATE` | Its state folder |
| `SERVICE_NAME` | Its name, without the `!` |
| `SERVICE_DIR` | Its directory |
| `LANG` | `C.UTF-8` |
| `LISTEN_FDS` | The number of sockets it is given, when it has any |
| `LISTEN_PID` | `2`, its process number in its cell |
| `LISTEN_NAMES` | Its sockets, in order, as `tcp:8087:machine,udp:5000:network`. A Unix socket is `unix:desktop` |
| `SERVICE_NOTIFY` | The number of its notify descriptor |
| `SERVICE_HOME` | `/home`, when it has `reads` or `writes` lines |
| `ERL_FLAGS` | With `distribution loopback`, its BEAM node's name and port |
| The `environment` lines' variables | As written, last |

`LISTEN_FDS`, `LISTEN_PID` and `LISTEN_NAMES` are the names that systemd gives these variables on other Linux systems, so a library that obtains its sockets that way works unchanged.

A program can tell that it runs as a service from `LISTEN_FDS` or `SERVICE_NOTIFY`. When it is run by hand in a task window it has neither, and can open its own port on 127.0.0.1 instead. [A service in each language](06-a-service-in-each-language.md) does this in every example.

## The notify descriptor

A service writes lines on its notify descriptor to report its condition to the manager.

| Line | Effect |
|---|---|
| `READY` | A `ready notify` service becomes running. Services that need it may then start |
| `STATUS=TEXT` | The text, cut to 200 bytes, is kept and shown in `!Services` as what the service last said, such as `backed up 19 Nov 02:15, 2 copied` |
| `LOGIN=SECRET` | A secret, kept in memory for the desktop application that belongs with the service, and never written to the log. `!Livebook` uses it for Livebook's token |

The descriptor is the write end of a pipe that is already open. Each language writes to it as to any open file descriptor: Python with `os.write()`, C with `write()`, Erlang, Gleam and Elixir through a port opened on it.

A `ready notify` service that has not written `READY` within its `startwait` is killed, and counted as a quick end.

## Its log

Everything a service writes on standard output and standard error is sent to the manager, which writes each line to the service's log, preceded by the date and time. The manager adds its own lines, which begin `[roslin-services]`: started, ended with a status, waiting, marked failed. When the log grows past 1 MB it becomes the older log, and a new one is started.

The logs are kept in the manager's state folder, `/home/.roslin/services/NAME`, outside the service's cell, owned by root. A service cannot read or change its own log. `*ServiceLog NAME` and `!Services` show it.

Write a line for each event worth knowing about, and not for each request, so that the log stays readable. Flush the output after each line, with Python's `-u`, `flush stdout` in Tcl or `fflush(stdout)` in C.

## Memory and files

`memory` limits the address space of each of the service's processes, not their resident memory. A BEAM service reserves much more address space than it uses, and `!Erlang`'s `erl` fits its reservations to the limit. 256M is enough for a small service. The Task Manager shows each service's resident memory against its limit.

## See also

- [The description](02-the-description.md)
- [Ports and the firewall](04-ports-and-the-firewall.md)
- [Running and controlling services](05-running-and-controlling-services.md)

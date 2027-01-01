# K21 Services, the firewall and the BEAM runtimes

This component lets a program run in the background as a service, and decides which of the machine's ports other machines may reach. Its centre is the service manager, `roslin-services`, which [roslin-init](K12-init.md) starts as root once Home is mounted. The manager reads each service's description, runs the service as a user of its own in a [cell](../glossary.md#c), binds the ports it asks for and hands them over, starts it again when it ends, and keeps its log. Beside it is the inbound firewall, `roslin-fw`, which roslin-init loads before the network comes up. The firewall refuses every inbound connection that no rule lets in, and the manager opens a service's ports in it while the service runs. The component also provides `!Services`, the `*Service` and `*Firewall` commands and the services view of the Task Manager. It packages Erlang/OTP, Gleam and Elixir as static programs, because the services shipped with ROSLIN are written for the BEAM, Erlang's virtual machine, and it ships those services: `!Hello`, `!Feeds`, `!DropBox`, `!Backup`, `!Viewdata`, `!HelpView`, `!Chat` and `!Livebook`. `!Postbag`'s mail engine is shipped as a service too.

## 1. Purpose

RISC OS has no background services: a program that should keep running is a desktop task, and nothing starts it again when it fails. ROSLIN is a Linux system that is on networks, so it needs both a way to run a program without a window and a guard on what the network can reach. The component exists so that:

- a user or a program can have a service that starts when asked or at boot, is started again when it fails, and keeps a log, whatever language it is written in.
- a service runs with the least privilege it needs: its own user, its own cell, no capabilities, and only the folders of Home that its description names.
- what a service's description says is what the network sees: a port is reachable from other machines only when a description or the user opens it.
- a fault in the firewall can never keep the machine off the network or the managing session off the [control shell](../glossary.md#c).
- Erlang, Gleam and Elixir programs build and run on ROSLIN as on any Linux, without a shell and without shared libraries.

## 2. Scope and context

The component covers these files:

| File | Contents |
|---|---|
| `services/roslin-services.cpp` | `roslin-services`: the service manager, its control socket and its command-line client |
| `netd/fw.c` | `roslin-fw`: the firewall's ruleset, written in nftables' language and loaded by `nft` |
| `init/priv.c` | `roslin_services_start()` and `roslin_firewall_start()`: how roslin-init starts the manager and loads the firewall |
| `netd/netd.cpp` | The part of `roslin-netd` that keeps the firewall's local-network sets current |
| `init/ros` | `ros firewall` in the [control shell](../glossary.md#c) |
| `libriscos/os.cpp`, `libriscos/commands.cpp` | `oscmd_service()` and the table entries of `*Services`, `*ServiceStart`, `*ServiceStop`, `*ServiceRestart`, `*ServiceLog`, `*Firewall`, `*FirewallOpen` and `*FirewallClose` |
| `apps/services/services.cpp` | `!Services`, the desktop's window on the manager, the firewall and the remote shell |
| `apps/taskmanager/taskmanager.cpp` | The services tree of the Task Manager (the part that this document specifies) |
| `apps/erlang/` | `!Erlang`: `erl.c` (which is also `erl-shipment` and `erl-service-shell`), `riscos_file_nif.c`, `!Boot`, `!Run`, `erlang.mk` |
| `apps/gleam/` | `!Gleam`: `gleam.c`, `!Boot`, `!Run`, `gleam.mk` |
| `apps/elixir/` | `!Elixir`: `elixir.c` (which is also `iex`, `mix` and `elixirc`), `!Boot`, `!Run`, `elixir.mk` |
| `apps/hello/`, `apps/feeds/`, `apps/dropbox/`, `apps/backup/`, `apps/viewdata/`, `apps/helpview/` | The six Gleam services: each a `gleam.toml`, `src/` and `!Service`, with a settings file for `!Feeds`, `!DropBox`, `!Backup` and `!Viewdata` |
| `apps/viewdata-app/`, `tools/mkttxfont.py` | `!Viewdata`, the desktop application that reads a Viewdata board (a Tcl and Tk script), and the tool that makes `TTXFont`, the kernel's teletext font as text, for it and the service |
| `apps/chat/` | The Gleam service `!Chat`, which [Chat, Maps and ViewHelp](../minor/M26-chat-maps-viewhelp.md) specifies |
| `apps/postbag/service/` | `!Postbag`'s service: the `!Service` that runs its mail engine |
| `apps/livebook/` | The Livebook service (`service/!Service`, `livebook-server.c`, `roslin_livebook/`) and the `!Livebook` application |
| `tools/build-erlang.sh`, `tools/build-gleam.sh`, `tools/build-elixir.sh`, `tools/build-nft.sh` | The builds of OTP, the Gleam compiler, Elixir and `nft` from pinned sources |
| `tools/build-gleam-service.sh`, `tools/build-livebook.sh` | The builds of the shipped services into `out/services` |

Cells are made by `libriscos/cell.c`, which [shared libraries](../minor/M16-shared-libraries.md) specifies. The removable discs and shares that `!Backup` writes are mounted by `roslin-shares`, whose SMB part [netd and networking](K17-netd.md) specifies. `!Services` is built with [Declaritive](K13-declaritive.md). The rest of the Task Manager is specified in [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md). `!Elixir`, the Livebook service and the desktop application `!Livebook` are specified in [Livebook and Elixir](../minor/M20-livebook.md), and the Gleam editing in `!Code` in [development tools](../minor/M09-dev-tools.md). This document describes them as far as they use the manager and `!Erlang`.

The diagram shows the component's parts and their neighbours.

```mermaid
flowchart LR
    INIT["roslin-init"] -- "roslin-fw boot" --> FW["roslin-fw"]
    INIT -- "starts, restarts" --> MGR["roslin-services serve"]
    FW -- "nft -f" --> K["Linux netfilter"]
    NETD["roslin-netd"] -- "roslin-fw local" --> FW
    MGR -- "roslin-fw open, close" --> FW
    MGR -- "riscos_cell_spawn()" --> CELL["a service in its cell"]
    MGR -- "listening sockets, fd 3 up" --> CELL
    CELL -- "READY, STATUS=, LOGIN=" --> MGR
    SVCS["!Services"] -- "control socket" --> MGR
    CMD["*Service commands"] -- "control socket" --> MGR
    TM["Task Manager"] -- "usage" --> MGR
    SH["roslin-shares"] -- "release Disc.NAME" --> MGR
    ESH["*ServiceShell"] -- "shell NAME" --> MGR
    ESH -- "loopback distribution" --> CELL
    ROS["ros firewall"] --> FW
```

## 3. Responsibilities

The component has these responsibilities:

1. The manager finds the services in `System.Services` and `Home.Services`, reads their descriptions, and reads them again when either folder changes.
2. It runs each service at the time its description says, as a user of its own in a cell, with its limits, and with only the folders of Home that it names.
3. It binds each port that a description lists, hands the sockets to the service, keeps them while the service is started again, and opens and closes them in the firewall.
4. It starts a service again by its restart rule, with a back-off after quick ends, and marks it failed after ten quick ends in a row.
5. It starts a service only once the services it needs are up, and a service that writes a removable disc or a share only while that disc is there.
6. It keeps each service's standard output and standard error as its log, with its own lines, and hides any secret the service has given.
7. It answers the desktop, the commands and the mount service on its control socket: lists, figures, logs, starts, stops, words for a service, ports opened by hand, the firewall's state and the remote shell's details.
8. `roslin-fw` loads a ruleset that refuses inbound traffic except loopback, replies, the network's own protocols, the control shell and the ports opened. It fails open, and says so.
9. `roslin-fw` changes only set elements after boot: a port opened or closed, the local network made again.
10. `roslin-netd` keeps the firewall's local-network sets in step with the machine's addresses.
11. `!Services`, the commands and the Task Manager show the services and the firewall to the user and let the user start, stop and restart a service and open a port by hand. `!Services` also turns the remote shell on and off.
12. `!Erlang`, `!Gleam` and `!Elixir` provide OTP 29.1.2, Gleam 1.19.2 and Elixir 1.20.5 as static programs, with small C programs in place of OTP's and Elixir's shell scripts.
13. The shipped services do useful work in the background and serve as worked examples of the service format.

## 4. Requirements

The requirements trace to the high-level requirements in [the high-level design](../01-high-level-design.md#3-design-requirements).

### 4.1 The service manager

- **K21-R01** roslin-init shall start the manager as root with only `CAP_CHOWN`, `CAP_DAC_OVERRIDE`, `CAP_FOWNER`, `CAP_KILL`, `CAP_SETGID`, `CAP_SETUID`, `CAP_SETPCAP`, `CAP_NET_BIND_SERVICE`, `CAP_NET_ADMIN`, `CAP_SYS_CHROOT`, `CAP_SYS_ADMIN` and `CAP_SYS_RESOURCE`, with `no_new_privs` set (HLD-R22).
- **K21-R02** The manager shall refuse a description that holds a setting it does not know, a value outside a setting's range or no `run` line, shall record the line and the reason, and shall not run that service.
- **K21-R03** A service shall run as a user of its own, numbered from 20000 to 29999 and the same at every start, unless it is a system service whose description says `user desktop`, which runs as the desktop's user (HLD-R32).
- **K21-R04** Each service shall run in a cell that has the system read-only and in which `/home`, `/state`, `/run`, `/root`, `/sys`, `/boot`, `/esp`, `/roslin/ssh`, `/roslin/install`, the manager's state and the folder of the control socket are hidden (HLD-R23, HLD-R32).
- **K21-R05** Only a service in `System.Services` shall use `user desktop` or `listen ... kernel`, and only a service that uses `user desktop` shall use `writes Disc.NAME` or `writes Share.NAME`.
- **K21-R06** The manager shall refuse to start a service whose `reads` or `writes` folder resolves to a place outside Home, is one of the system's own at Home's top (`.ssh`, `.roslin` or a name that starts `.roslin-`), or, for `writes`, belongs to root where the desktop is a user of its own.
- **K21-R07** The manager shall bind each `listen` port that is not marked `kernel` or `own` itself: a `machine` port on 127.0.0.1 alone, and a `network` or `anywhere` port on every IPv4 and IPv6 address.
- **K21-R08** The manager shall keep a service's listening sockets open from the service's start until it is stopped, so that a connection made while it is started again waits in the queue.
- **K21-R09** The manager shall open a `network` or `anywhere` port in the firewall while it holds the port's socket, and close it when it closes the socket.
- **K21-R10** A service with a `listen ... own` port shall be stopped at its `READY` unless each such port is listened on only on loopback and only by the service's own user.
- **K21-R11** After an end that was not asked for, the manager shall wait 1, 2, 4 and 8 s before the first four starts after quick ends in a row and 60 s before the fifth to ninth, and shall mark the service failed at the tenth.
- **K21-R12** To stop a service the manager shall send its stop signal to the service's process group, and `SIGKILL` to the group when the group has not ended within `stopwait`.
- **K21-R13** A service whose description says `ready notify` and that has not written `READY` within `startwait` shall be killed.
- **K21-R14** The manager shall not start a service until each service its `needs` lines name is running or listening, and a system service shall need only system services.
- **K21-R15** The manager's control socket shall have mode 0660 and group 113, in a folder of mode 0750, and the manager shall answer only a client of user 0, the desktop's user or its own user.
- **K21-R16** A service's `LOGIN=` secret and the value of any `token=` shall never be written to the log.
- **K21-R17** A service that writes a disc or a share shall be started only while one of them is mounted, and shall be stopped when a disc it was given goes or is replaced.
- **K21-R18** After `release Disc.NAME`, the manager shall not start a service on that disc again until it has seen the disc gone.
- **K21-R19** The manager shall give a service Erlang distribution only when its description says `distribution loopback`, and then only on 127.0.0.1, with no epmd, and with a cookie of 20 letters from `getrandom()` in a file of mode 0400 that the service's user owns.
- **K21-R20** When a service in `System.Services` and one in `Home.Services` have the same name, the manager shall use the system's.
- **K21-R45** A service that says `listen unix desktop` shall be given a Unix socket that only root and group 113 can reach, and that no other service sees.
- **K21-R46** A service shall reach the keyring only by `keyring` in a description in `System.Services`, and then only the items of the kind that it names.
- **K21-R47** The manager shall not start a service in `Home.Services` by its own start rule until the user has started or allowed it with the description it has now.
- **K21-R48** A service shall run in a network of its own that holds only loopback, unless its description says `network on` or needs the machine's network as [section 5.2](#52-the-description) gives it.
- **K21-R21** When the manager is asked to end, it shall stop every service and shall kill those that remain after 12 s.

### 4.2 The firewall

- **K21-R22** roslin-init shall load the firewall before it starts the control shell and the DHCP client, while only loopback is up.
- **K21-R23** `roslin-fw` shall be run by roslin-init with `CAP_NET_ADMIN` alone (HLD-R22).
- **K21-R24** The ruleset's input and forward chains shall have the policy drop, and the ruleset shall have no output chain (HLD-R31).
- **K21-R25** If `nft` is missing, or the ruleset does not load within the time allowed, or it cannot be read back, or the read-back lacks a named rule or the drop policy, `roslin-fw boot` shall take its table off whole, write `off:` and the reason in its status file, say so in capitals and end with status 1.
- **K21-R26** roslin-init shall kill a `roslin-fw boot` that runs for more than 30 s and take its table off, and shall bring the network up whether the firewall loaded or not.
- **K21-R27** After boot, `roslin-fw` shall change only the elements of the ruleset's sets, never its rules.
- **K21-R28** The control shell's port shall be let in only from the local network.
- **K21-R29** roslin-netd shall make the local-network sets again when the interfaces' subnets change, and within 30 s of a change it did not hear of, but only while the firewall's status says it is on. A message that changes no subnet, such as an IPv6 address's lifetimes renewed by a router's advert, shall not make them again.
- **K21-R30** A port opened by hand shall be kept by the manager across its restarts, and only a port opened by hand shall be closed by hand.
- **K21-R31** The firewall shall log a refused packet at most once a second on average, with a burst of 5, under the prefix `roslin-fw refused: `.
- **K21-R32** roslin-init shall not load the firewall when `roslin.nofw` is on the kernel command line or the file `/home/.roslin/firewall-off` exists.
- **K21-R33** A firewall loaded as a trial shall be taken off when its time ends, unless `roslin-fw keep` has been run.
- **K21-R43** After `ros firewall on`, `try` or `enable` loads the table again, every port the manager holds open, a running service's or one opened by hand, shall be open in it again.
- **K21-R44** Broadcast and multicast packets that no rule lets in shall be dropped without a line in the log.

### 4.3 The BEAM runtimes and the shipped services

- **K21-R34** OTP's emulator, its NIFs and its drivers, `riscos_file` among them, shall be linked into one static program, and no part of `!Erlang` shall load a shared library (HLD-R27).
- **K21-R35** Under an address-space limit, `erl` shall give the allocators' super carrier (`+MMscs`) a quarter of the limit and the literal area (`+MIscs`) an eighth.
- **K21-R36** `erl-service-shell` shall pass the cookie only in a file of mode 0400 in a home folder of its own, shall remove that folder when the shell ends, and shall start its node with `-dist_listen false`.
- **K21-R37** `elixir` shall give a cookie to the BEAM only as a file, never on a command line, and shall always pass `-start_epmd false`.
- **K21-R38** Each service in `System.Services` shall say `start asked` or `start kept`, so that none runs until the user starts it.
- **K21-R39** `!DropBox` shall give a received file its name only when the whole file is written, and shall never write over a file that is there.
- **K21-R40** `!Backup` shall put a file into `Latest` only by renaming a whole copy into place.
- **K21-R41** `!Viewdata` shall name a frame's file only from a page number and a frame letter, shall write a frame only from its board actor and only whole, and shall hold no more frames, messages in an area, or telnet connections than its settings allow.
- **K21-R42** `!HelpView` shall serve only files inside `Home.Documents.ROSLINLANG` and `Home.Documents.ROSLINSPEC`, and shall refuse a path with a name that starts with a dot, once decoded, or that passes through a link.

## 5. Interfaces provided

### 5.1 A service directory

A service is a directory whose name starts with `!`, like an [application directory](../01-high-level-design.md#113-application-directories), in one of the folders that `$ROSLIN_SERVICES_DIRS` lists, separated by colons. The default is `/roslin/Services:/home/Services`, which the desktop shows as `System.Services` and `Home.Services`. The first folder is the system's. A service's name is its directory's name without the `!`.

The directory holds a file `!Service` or `!Service,fff`, which is the description, and whatever the service needs. A Gleam service holds the `erlang-shipment` folder that `gleam export erlang-shipment` makes. A service runs only under the manager; the filer does not boot or run it.

### 5.2 The description

The description is text, one setting a line, `name value`, with `|` starting a comment. A line is read up to 1023 bytes. Each setting is checked as it is read, and the first one that fails refuses the whole description with the words `line N:` and the reason.

```
| !Hello: a small Gleam web service
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8080 network
```

| Setting | Values | Meaning |
|---|---|---|
| `run` | a command and its arguments | Required. The program is a path inside the service's directory, in Linux or RISC OS form, else one of the commands of the table below |
| `start` | `boot` (default), `desktop`, `asked`, `kept`, `connection` | `boot` and `desktop` run it as soon as it is read. `asked` runs it only when a client starts it. `kept` is `asked`, but once started it starts with the machine too, until a client stops it. `connection` binds its ports and runs it when the first connection arrives; it needs a `listen` line |
| `restart` | `always` (default), `failed`, `never` | When an end that was not asked for is followed by a start: always, only after a non-zero status or a signal, or never |
| `stop` | `term` (default), `int` | The signal that asks it to stop |
| `stopwait`, `startwait` | 1 to 600 s; 10 and 30 by default | How long a stop waits before `SIGKILL`, and how long `ready notify` waits for `READY` |
| `ready` | `started` (default), `notify` | Whether it counts as running at once, or once it writes `READY` |
| `listen` | `tcp` or `udp`, a port 1 to 65535, `machine`, `network` or `anywhere`, and optionally `kernel` or `own` | A port and who may reach it. One line a port; a port may be named once. `kernel`: the kernel binds it, for a system service. `own`: the program binds it on loopback, for a `machine` port only |
| `listen` | `unix desktop` | A Unix socket, `unix/NAME` beside the control socket, for the desktop's programs. One a service |
| `keyring` | `mail:` | A connection to the keyring's keeper for the items of that kind alone. System services only |
| `memory` | a size of 16M or more, with K, M or G; 512M by default | `RLIMIT_AS` of each of its processes |
| `files` | 16 to 65536; 1024 by default | `RLIMIT_NOFILE` |
| `reads`, `writes` | `Home` or `Home.A.B` | A folder of Home shown read-only, or read-write and owned as Home's owner. One line a folder |
| `writes` | `Disc.NAME`, `Share.NAME` | A removable disc or a share, which needs `user desktop` |
| `user` | `desktop` | Runs as the desktop's user, which is `$ROSLIN_DESKTOP_UID`, or 1000 when that is not set. System services only |
| `network` | `on`, `off` | Whether it runs on the machine's network. Without the line it does when a port of its is `network` or `anywhere`, when a port is `own`, with `distribution loopback`, or with `user desktop`. Any other service has a network of its own with only loopback. The ports that the manager binds for it work all the same |
| `needs` | a service's name without its `!` | Started only once that service is up. One line a service; a service may not need itself |
| `distribution` | `off` (default), `loopback` | An Erlang node of its own on 127.0.0.1 |
| `environment` | `NAME=value`, one word | Added to its environment. One line a variable |

The commands that `run` may name, found under `$ROSLIN_APPS` (`/roslin/Apps`):

| Command | Program |
|---|---|
| `python3`, `python` | `!Python3/bin/python3` |
| `tclsh` | `!Tcl/bin/tclsh` |
| `erl`, `erl-shipment`, `escript` | `!Erlang/bin/erl`, `!Erlang/bin/erl-shipment`, `!Erlang/bin/escript` |
| `livebook-server` | `!Elixir/bin/livebook-server` |
| `postbag-engine` | `!Postbag/postbag-engine` |

### 5.3 What a running service is given

A service is started in a cell with the service's directory as its current directory. Descriptor 0 is `/dev/null`, and descriptors 1 and 2 are the pipe that the manager reads as its log. Its listening sockets are descriptors 3, 4 and on, in the order of its `listen` lines, followed by its notify descriptor. Its environment is:

| Variable | Value |
|---|---|
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `HOME`, `SERVICE_STATE` | Its state folder, `STATE/NAME/data` |
| `SERVICE_NAME`, `SERVICE_DIR` | Its name and its directory |
| `LANG` | `C.UTF-8` |
| `LISTEN_FDS`, `LISTEN_PID`, `LISTEN_NAMES` | When it has sockets: their number, `2` (the program is process 2 of its cell), and `proto:port:scope` for each, separated by commas; `unix:desktop` for a Unix socket. These are systemd's names, so that libraries that take sockets that way work unchanged |
| `SERVICE_NOTIFY` | The number of its notify descriptor |
| `SERVICE_KEYRING` | With `keyring`: the number of its connection to the keeper. Not set when there is no keeper |
| `SERVICE_DISCS` | When it writes discs: `Disc.NAME=PATH` for each disc it was given, separated by commas |
| `SERVICE_HOME` | When it reads or writes Home: Home's Linux path, `/home` |
| `ERL_FLAGS` | With `distribution loopback`: `-name NAME@127.0.0.1 -start_epmd false -erl_epmd_port PORT -kernel inet_dist_use_interface {127,0,0,1}` |
| the description's `environment` lines | as written, last |

A service writes lines on its notify descriptor:

| Line | Effect |
|---|---|
| `READY` | A `ready notify` service that is starting becomes running. The word may appear anywhere in a line, or without a line end |
| `STATUS=TEXT` | The text, without control characters and cut to 200 bytes, is kept and shown by `list` as what the service last said |
| `LOGIN=SECRET` | The secret, without spaces or control characters and cut to 256 bytes, is kept in memory for `login NAME`, and forgotten when the program ends |

### 5.4 The control socket

The manager listens on a Unix stream socket, `$ROSLIN_SERVICES_SOCK` or `/run/roslin/services/sock`, with mode 0660 and group 113 (desk), in a folder of mode 0750 owned by root and group 113. The listen backlog is 16. A client sends one line, and must send it within 2 s. The manager reads up to 1023 bytes, answers, ends the answer with a line holding `.`, and closes the connection. An error is a line that starts `error `. The manager checks the client's user with `SO_PEERCRED` before it reads anything, and answers any other user with `error not allowed`.

| Request | Answer |
|---|---|
| `list` | A line for each service: `NAME STATE pid PID starts N quick N ports PORTS system\|home`, then `boot` when the user has it start with the machine, `atstart=WORD`, which is `yes` or `no` by the user's choice, `always` or `connection` by its own rule, or `held` for a service in Home not yet allowed, `up SECONDS` while it runs, `refused: WHY` when its description was refused, and `status: TEXT` when it has said something. `PORTS` is `-` or `proto:port:scope` items, with `:own` for a port the program binds, separated by commas |
| `usage` | For each service, a line `NAME STATE memory KB limit KB cpu PERCENT processes N quick N`, then a line for each of its processes, `  PID KB PERCENT NAME`, begun with two spaces (section 8.12) |
| `reload` | `ok`, after every description has been read again |
| `remote` | How the control shell is: the text of `/run/roslin/remote` ([roslin-init](K12-init.md#53-the-control-shell)), or an error where roslin-init has written none |
| `remote on`, `remote off` | `ok`, after the word has been put in `/run/roslin/remote.ask` for roslin-init |
| `reopen` | `ok N of M port(s) opened again`: each port open while its service is wanted, and each port opened by hand, opened in the firewall again. `ros firewall on`, `try` and `enable` send it after `roslin-fw boot`, whose port sets are empty |
| `firewall` | `firewall on` or `firewall off`, `why TEXT` when off, a line `open PROTO PORT SCOPE WHO` for each open port, where `WHO` is a service's name or `-` for a port opened by hand, and a line `refused SRC PROTO PORT` for each of the last 50 refused packets in the kernel's log |
| `open tcp\|udp PORT network\|anywhere` | `ok`, or `ok not done: no firewall is loaded`. The port is kept as opened by hand |
| `close tcp\|udp PORT` | `ok`, `ok not done: ...`, or an error for a port that was not opened by hand |
| `release Disc.NAME` or `release Share.NAME` | `ok stopping NAME...` or `ok nothing writes it`. The services that write it are stopped and not started on it again until it has gone |
| `log NAME [LINES]` | The last LINES lines of its log, 20 by default |
| `start NAME`, `stop NAME`, `restart NAME` | `ok`. Start and restart also set its count of quick ends to 0. For a `start kept` service, start and restart also do as `boot NAME on`, and stop as `boot NAME off` |
| `allow NAME` | `ok`. The user's yes to a service in Home without a start: its present description is kept, and its own start rule holds from now on (section 8.3) |
| `boot NAME on\|off` | `ok`. Whether a service that is `start asked` or `start kept` starts with the machine: the file `boot` in its state folder. An error for a service with another rule |
| `ask NAME WORD` | `ok`. WORD, 1 to 32 small letters, is appended as a line to `data/Asked` in its state folder |
| `login NAME` | `ok SECRET` while it runs and has given a `LOGIN=` |
| `shell NAME` | `ok PORT NAME@127.0.0.1 COOKIE` for a running service with `distribution loopback` |

Every request but `list`, `usage`, `reload`, `reopen`, `remote`, `firewall`, `open`, `close`, `release` and `log` is refused with the reason when the service's description was refused.

### 5.5 The roslin-services command line

| Command | Effect |
|---|---|
| `roslin-services serve` | Runs the manager |
| `roslin-services list`, `usage`, `reload`, `reopen`, `firewall`, `remote [on\|off]` | Sends that request and prints the answer |
| `roslin-services start\|stop\|restart\|release\|allow\|shell\|login NAME`, `boot NAME on\|off`, `log NAME [LINES]`, `ask NAME WORD`, `open tcp\|udp PORT SCOPE`, `close tcp\|udp PORT` | The same |

The client prints the answer without its final `.` line. It exits with 0, with 1 when the answer is an error, and with 2 when the manager is not running or the command is not one of these.

### 5.6 The roslin-fw command line

| Command | Effect |
|---|---|
| `roslin-fw boot [--ssh[=PORTS]] [--try SECONDS]` | Loads the ruleset of section 8.15 with empty port sets. `--ssh` lets the control shell in on TCP 2222, or on the comma-separated PORTS. `--try` makes it a trial |
| `roslin-fw keep` | Keeps a trial's rules |
| `roslin-fw off` | Takes the table off |
| `roslin-fw status` | Prints the status file and whether the kernel has the table. Exit status 1 when it does not |
| `roslin-fw open tcp\|udp PORT network\|anywhere` | Adds the port to `tcp_network`, `udp_network`, `tcp_anywhere` or `udp_anywhere` |
| `roslin-fw close tcp\|udp PORT` | Removes the port from both scopes' sets. A port in neither is not an error |
| `roslin-fw local` | Makes `local4` and `local6` again from the interfaces' addresses now |
| `roslin-fw list` | Prints the four port sets and the two local sets. Exit status 1 when the table is not loaded |
| `roslin-fw rules [--ssh[=PORTS]]` | Prints the ruleset that boot would load, and loads nothing |

`roslin-fw` exits with 0, with 1 and a reason on standard error, or with 2 for bad usage. It runs `$ROSLIN_NFT`, or `/roslin/bin/nft`, with `nft -f -` for every change, so that a change is applied whole or not at all.

### 5.7 The firewall's status file

`$ROSLIN_FW_STATUS`, or `/run/roslin/firewall`, holds one line, mode 0644, written by a new file and a rename:

| Line | Meaning |
|---|---|
| `on since DATE UTC; control shell PORTS` | Loaded. `PORTS` is `none` without `--ssh` |
| `on (trial of N s, roslin-fw keep keeps it) since DATE UTC; control shell PORTS` | Loaded as a trial |
| `off: WHY` | Not loaded, and why |

roslin-init writes `off: WHY` itself when it does not run `roslin-fw boot`. `roslin-netd` reads the file to know whether the firewall is on. The file `/run/roslin/firewall.trial` exists during a trial and holds the process number of the trial's keeper.

### 5.8 The commands

The `*` commands of the group Services are in libriscos's command table. Each sends one request to the control socket and prints the answer. An error answer becomes a RISC OS error with its first letter in capitals, and a manager that cannot be reached gives the error "The service manager is not running".

| Command | Request |
|---|---|
| `*Services` | `list` |
| `*ServiceStart <name>`, `*ServiceStop <name>`, `*ServiceRestart <name>` | `start`, `stop`, `restart` |
| `*ServiceLog <name> [<lines>]` | `log` |
| `*Firewall` | `firewall` |
| `*FirewallOpen tcp\|udp <port> network\|anywhere` | `open` |
| `*FirewallClose tcp\|udp <port>` | `close` |
| `*ServiceShell <name>` | An alias that `!Erlang`'s `!Boot` sets, which runs `erl-service-shell` (section 8.13) |

In the control shell, `ros firewall` prints `roslin-fw status` and the sets. `ros firewall off` and `ros firewall on` take the firewall off and load it again until the next start. `ros firewall try [MIN]` loads it as a trial of MIN minutes, 5 by default, and `ros firewall keep` keeps it. `ros firewall disable` makes the mark `/home/.roslin/firewall-off` and takes the firewall off; `ros firewall enable` removes the mark and loads it. After each load, `on`, `try` and `enable` run `roslin-services reopen`, so that the services running keep their ports. Each load has the control shell's rule unless the shell is off.

### 5.9 !Services

`!Services` is a Declaritive window with three panes, which it fills from the control socket once a second while the window is open.

- **Services**: a summary line; a table of the services with the columns Service, State, Running for, Starts with machine, Ports and who may reach them, and Last said (the service's `STATUS=`); the buttons Start, Stop, Restart and Run now, which send `start`, `stop`, `restart` and `ask NAME run` for the service chosen; the tick Start with the machine, which sends `boot NAME on` or `off` and is grey for a service whose own rule settles it; a line that says, after Start or Stop, whether the service starts with the machine; and the last 60 lines of the chosen service's log, scrolled to the end.
- **Firewall**: whether the firewall is on, and why not when it is off; a table of the open ports with their protocol, their scope and the service that has each or "opened by hand"; a port, a protocol and a scope typed in and opened by hand, and a port chosen and closed; and the table of packets refused lately.
- **Remote shell**: whether the remote shell, which is the control shell, is on; a table of the keys that may log in, or that are offered on the disc's EFI partition while there are none, with each key's name and fingerprint; and the buttons Turn on... and Turn off, which send `remote on` and `remote off`. Turn on... asks first in a window whose default is Cancel, and does nothing when there is no key. When roslin-init could not do what was asked, the pane says why.

Its icon bar menu has Info, Services..., Firewall..., Remote shell... and Quit. A directory with a `!Service` in it, dropped on the icon or the window, opens the window Add a service, which offers to copy it into `Home.Services`, over one of the same name if there is one. After the copy it sends `reload` and `allow`, because the drop is the user's own act. `!Services` never runs `roslin-fw` itself. A table is set again only when its rows change, so that the user's choice and scroll are kept.

### 5.10 The Task Manager's services

The window is specified in [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md); this section gives what it shows of the manager. Below its tasks, the Task Manager has a tree of the services. A row has the service's name, its state, its limit (its `memory`), its memory, its processor time and a bar of its memory against its limit, red from nine tenths. The memory and processor time are the sums of its processes, which are rows under it, closed at first. The states are the manager's, except that a service waiting after quick ends is shown as `failing`. A service with no processes is shaded unless it is failed, failing or refused. The menu over a service has a submenu with Start, Stop and Restart, each shaded when it would do nothing, and the manager's refusal is shown in an error box. When the manager does not answer, the tree has the single shaded row "The service manager is not running." The Task Manager sends `usage` at each refresh, once a second while its window is open, and waits at most 0.5 s for the answer, so it reads no other user's `/proc` itself.

### 5.11 !Erlang, !Gleam and !Elixir

| Application | Contents | Commands |
|---|---|---|
| `!Erlang` | OTP 29.1.2's release tree: `bin/`, `erts-*`, `lib/`, `releases/`. `bin/erl`, `bin/erl-shipment` and `bin/erl-service-shell` are copies of `erl.c`'s program. About 120 MB a processor | `!Boot` sets `Erlang$Dir`, `*Erl`, `*Erlc`, `*Escript` and `*ServiceShell`. `!Run` opens Erlang's shell in a [task window](../glossary.md#t) |
| `!Gleam` | `bin/gleam`, which is `gleam.c`, and `bin/gleam-compiler`, the 1.19.2 compiler. About 20 MB | `!Boot` sets `Gleam$Dir` and `*Gleam` |
| `!Elixir` | Elixir 1.20.5's `lib/` built for OTP 29; `bin/elixir`, `iex`, `mix` and `elixirc`, which are `elixir.c`; `bin/mix.exs`, Elixir's own mix script; `bin/livebook-server` | `!Boot` sets `Elixir$Dir`, `*Elixir`, `*IEx`, `*Mix`, `*Elixirc`, and runs files of type &A68 in a task window |

`!Gleam` and `!Elixir` find `!Erlang` beside them, else in `$ROSLIN_APPS`, else in `/roslin/Apps`. `gleam` puts `!Erlang`'s `bin` first on `PATH` and runs the compiler, which runs `erl`, `erlc` and `escript` by name.

The format of a Gleam service is the erlang-shipment, which `erl-shipment DIR [ARGS...]` runs (section 8.14). `!Code` has a template for a Gleam service, whose `!Service` listens on TCP 8085 for this machine, and its Install as a service puts the shipment and the `!Service` in `Home.Services.!Name`.

### 5.12 riscos_file

`riscos_file` is a NIF linked into `!Erlang`'s emulator, for any Erlang or Gleam service. It reads and writes the byte that ROSLIN keeps in the extended attribute `user.riscos.attr` for the part of a file's [access attributes](../glossary.md#a) that the mode cannot hold.

| Call | Result |
|---|---|
| `riscos_file:get_attr(Path)` | `{ok, Byte}`, `none` when the file has no byte, or `{error, Why}` |
| `riscos_file:set_attr(Path, Byte)` | `ok` or `{error, Why}` |

`Path` is a binary without a NUL. `Why` is `enotsup` when the filing system keeps no extended attributes, otherwise the name of the error. Both run on a dirty I/O scheduler and do not follow a final link. The Erlang module that loads it is `apps/backup/src/riscos_file.erl`.

### 5.13 The shipped services

`build-image.sh` copies every service in `out/services` into the image's `System.Services`. Each is off until started.

| Service | Description's ports and folders | What it does |
|---|---|---|
| `!Hello` | `listen tcp 8080 network` | A Gleam web page that says which machine it is on and how long it has been up. Each connection is answered by an Erlang process of its own, on the socket handed over (`gen_tcp` with `{fd, 3}`) |
| `!Feeds` | `listen tcp 8090 machine`, `writes Home.Feeds`, `network on` | Fetches the RSS and Atom feeds listed in its file `Feeds`, every 60 minutes by default, with an actor for each feed under a supervisor, and fetches each podcast's newest three episodes into a folder of `Home.Feeds`. A feed that fails waits twice as long after each failure in a row, up to a day. Its page lists the feeds and their newest items |
| `!DropBox` | `listen tcp 8081 network`, `writes Home.Inbox` | A page on the local network through which a phone or another computer sends files into `Home.Inbox`. Its file `DropBox` sets the largest file (`most`, 2048 MB), the most the Inbox may hold (`inbox`, 8192 MB) and an optional `code` that the page asks for |
| `!Viewdata` | `listen tcp 8023 network`, `listen tcp 8024 network` | A Prestel-style teletext board: telnet on 8023 with Viewdata's keys and bytes, a web page on 8024 that draws frames with the kernel's teletext font. Message areas take posts from both; the web page edits frames. Frames are 960-byte files in `Pages` of its state; `Starter` fills it at the first start. Its file `Viewdata` sets its name, its `area` pages, `messages` (25), `frames` (2000), `people` (32) and an optional `code` for editing. It says `STATUS=` with the number connected and the messages posted |
| `!HelpView` | `listen tcp 8084 network`, `ready notify`, `reads Home.Documents.ROSLINLANG`, `reads Home.Documents.ROSLINSPEC` | ROSLIN's HTML manuals and the specification's site (`ROSLINSPEC.site` when it holds an `index.html`, else `ROSLINSPEC` itself, as on a machine) served as they are, with one search across all of them at `/search?q=`: words matched whole or by their start, in any case, every word needed, ranked, each result with its book, an excerpt with the words marked and a link to the heading before them. Its index is in ETS, made by an actor at its start and made again when a page's size or time changes, looked at every 60 s; it writes `READY` once its page answers and `STATUS=` with the pages and words indexed |
| `!Backup` | `reads Home`, `user desktop`, `writes Disc.Backup`, `writes Share.Backup` | Timed, versioned copies of Home to the disc or share named Backup (section 8.16). Its settings are `Home.Choices.Backup`, or else its file `Backup` |
| `!Chat` | `listen tcp 8087 machine`, `listen tcp 8088 machine`, `ready notify`, `memory 4G`, `files 16384` | The shell of a chat room's service. [Chat, Maps and ViewHelp](../minor/M26-chat-maps-viewhelp.md) says what it does |
| `!Livebook` | `listen tcp 8091 machine own`, `listen tcp 8092 machine own`, `ready notify`, `memory 2048M`, `files 4096`, `writes Home.Notebooks` | Livebook 0.19.10, Elixir's notebooks, as a release run by `livebook-server`. It writes `READY` and `LOGIN=` with its token, which `!Livebook` asks for with `login Livebook` and hands to the browser. It is in `out/services` only after `make livebook` |
| `!Postbag` | `listen unix desktop`, `keyring mail:`, `network on`, `ready notify`, `writes Home.Choices.Postbag`, `writes Home./cache.postbag` | `!Postbag`'s mail engine, `Apps.!Postbag.postbag-engine`, run with the application closed. `!Postbag`'s Choices turns it on and off with `boot`, `start` and `stop` (`docs/MAIL.md` 4.2) |

### 5.14 Files and places

| Place | Contents |
|---|---|
| `/roslin/bin/roslin-services`, `/roslin/bin/roslin-fw`, `/roslin/bin/nft` | The programs, in the image |
| `/roslin/Services` | `System.Services` |
| `/home/Services` | `Home.Services` |
| `STATE`, which is `$ROSLIN_SERVICES_STATE` | The manager's state. roslin-init gives `/home/.roslin/services`. The default is `/state/services` |
| `STATE/NAME/uid` | The service's user number |
| `STATE/NAME/log`, `STATE/NAME/log.1` | Its log and the older log, root's, mode 0640 |
| `STATE/NAME/allowed` | For a service in Home: the description that the user started or allowed it with |
| `STATE/NAME/boot` | There when the user has a `start asked` or `start kept` service start with the machine |
| `STATE/NAME/boot-off` | There when the user has said that it does not |
| `STATE/NAME/data` | Its state folder and `HOME`, its user's, mode 0700, holding `.erlang.cookie` and `Asked` when used |
| `STATE/hand-ports` | The ports opened by hand, `PROTO PORT SCOPE` a line |
| `/run/roslin/services/sock` | The control socket |
| `/run/roslin/firewall`, `/run/roslin/firewall.trial` | The firewall's status and trial files |
| `/home/.roslin/firewall-off` | The mark of `ros firewall disable` |
| `/run/roslin-discs/NAME`, `/run/roslin-shares/NAME` | The discs and shares that `Disc.NAME` and `Share.NAME` name (`$ROSLIN_DISCS`, `$ROSLIN_SHARES`) |

## 6. Interfaces required

| Component | What is used |
|---|---|
| [roslin-init](K12-init.md) | `roslin_spawn_as()` to start the manager and `roslin-fw` with exact capabilities; `roslin_service_folder()` for the manager's state folder; the tasks log for the manager's output |
| [Shared libraries](../minor/M16-shared-libraries.md) | `riscos_cell_spawn()` with `RISCOS_CELL_NET`, `RISCOS_CELL_GROUP` and `RISCOS_CELL_BOUND`; the bind flags `RISCOS_BIND_EMPTY`, `RISCOS_BIND_RW`, `RISCOS_BIND_OWNED` and `RISCOS_BIND_OPTIONAL`; `riscos_cell_net_binds()` for the name servers' folder |
| [netd and networking](K17-netd.md) | `roslin-netd --machine`, which runs `roslin-fw local`. `roslin-shares`, which sends `release` before it lets a share or a disc go |
| [Declaritive](K13-declaritive.md) | `!Services`' window |
| [The OS layer](K04-libriscos-os.md) | The command table, aliases and `Run`, for the commands and `!Boot` files |
| The Linux kernel | netfilter with nftables (`NF_TABLES`, `NF_TABLES_INET`, `NF_CONNTRACK`, `NFT_CT`, `NFT_REJECT`, `NFT_LIMIT`, `NFT_LOG`), idmapped mounts on Home's filing system, `inotify`, `SO_PEERCRED`, `pidfd_open()`, `klogctl()` and the user extended attributes of tmpfs, ext4 and the discs |
| nftables | `nft`, built static by `tools/build-nft.sh` |
| OpenSSL | BOX's static `libcrypto` and `libssl`, linked into the emulator for `crypto` and `ssl` |

## 7. Data structures

### 7.1 A description

`struct Desc` holds a description as read: `run`; `start`, `restart`, `stop`, `ready` and `distribution` as words; `listen`, a list of `struct Listen`; `env`; `reads` and `writes`, as RISC OS paths; `discs`, the `Disc.` and `Share.` names; `needs`; `network` and `keyring` as words; `desktop`; `memory` in bytes; `files`; `stopwait` and `startwait` in seconds.

`struct Listen` holds `proto`, `port`, `scope`, the flags `kernel` and `own`, and `fd`, the bound socket or -1.

### 7.2 A service

`struct Service` is kept in a map by name, `services`.

| Field | Meaning |
|---|---|
| `name`, `dir`, `system` | Its name, its directory, and whether it is in the system's folder |
| `d`, `error` | Its description, and the reason it was refused, or empty |
| `state` | `stopped`, `waiting`, `starting`, `running`, `listening`, `restarting`, `failed` or `refused` |
| `wanted` | Whether it is to run: by its start rule, a start, or a connection |
| `pid`, `out`, `notify` | The porter of its cell, its log pipe and its notify pipe |
| `status`, `login` | The last `STATUS=` and `LOGIN=` |
| `started`, `next_start`, `stop_sent`, `ready_by` | Times in seconds of `CLOCK_MONOTONIC` |
| `quick`, `starts` | Quick ends in a row, and starts in all |
| `dist_port`, `uid` | Its Erlang node's port, and its user |
| `disc_waiting`, `need_wait`, `released`, `held` | What it waits for, a disc let go, and the discs it was given with their devices |

The map `hand` holds the ports opened by hand, `"PROTO PORT"` to scope, saved in `STATE/hand-ports`. The map `cpu_samples` holds the last reading of each process's processor time, for `usage`.

### 7.3 The firewall's table

The ruleset is one table, `inet roslin` (the name is `$ROSLIN_FW_TABLE` in the tests), so that one table serves IPv4 and IPv6.

| Set | Type | Elements |
|---|---|---|
| `local4`, `local6` | addresses, intervals | The subnets of the interfaces that are up, loopback's left out. `local6` always holds `fe80::/10` |
| `tcp_network`, `udp_network` | ports | The ports open to the local network |
| `tcp_anywhere`, `udp_anywhere` | ports | The ports open to every source |

## 8. Behaviour

### 8.1 Starting the manager

roslin-init calls `roslin_services_start()` at the end of the disc boot's setup, after Wi-Fi is started, when `/roslin/bin/roslin-services` is executable and `/home` is writable. It makes `/home/.roslin/services` with `roslin_service_folder()` and starts a thread that runs `roslin-services serve` with `roslin_spawn_as()` as user 0 with the capabilities of K21-R01. The manager's environment is its own: `PATH=/roslin/bin:/bin`, `ROSLIN_SERVICES_STATE=/home/.roslin/services`, and `ROSLIN_FW=` (empty, for no firewall) when there is no `/roslin/bin/roslin-fw`. Its output goes to the tasks log under the name `roslin-services`. The thread looks every 2 s and starts the manager again when it has ended, after 2 s for the first five restarts and 30 s after that, and starts nothing once the machine is going down.

### 8.2 The manager's loop

`serve()` makes the control socket, loads the ports opened by hand and opens them in the firewall, starts an inotify watch, and reads every description. It then loops:

1. On `SIGTERM` or `SIGINT` it stops every service and gives them 12 s, then kills what is left, closes every port and removes its socket.
2. It reaps ended children and applies section 8.6 to each.
3. For each service it starts one that is wanted and due, kills one that has not stopped within its `stopwait`, stops one whose disc has gone or another of whose discs has come, and kills one that has not written `READY` by its `startwait`.
4. It polls for 500 ms at most on its wake pipe, its control socket, its inotify descriptor, each service's log and notify pipes, and the sockets of each `start connection` service that is listening.
5. It answers one control client, reads every description again after an inotify event, appends log lines, reads notify lines, and starts a `start connection` service whose socket has a connection.

The manager has one thread. A client is served to the end before the next event is handled.

### 8.3 Reading the descriptions

`reload()` reads each `!` directory of each folder in turn. A name already seen in the system's folder is skipped in Home's. A new service is `stopped`, or `listening` for `start connection` once its ports are bound, and is wanted when its start is `boot` or `desktop`, or when it is `start asked` or `start kept` and the file `boot` is in its state folder. For a `start kept` service in `System.Services` with neither `boot` nor `boot-off`, the last start or stop in its log is taken for the user's choice, and one of the two files is made. A description that is refused makes the service `refused` and stops it if it runs. A description that has changed stops the service and starts it again with the new one if it was wanted.

Any program can put a folder in `Home.Services`, so a service there does not follow its start rule until the user has said yes to it. `start`, `boot NAME on` and `allow` are that yes. Each writes the text of the `!Service` file to `STATE/NAME/allowed`. While the two differ, the service is neither started by its rule nor started again after a change, and its log says so. A service in `System.Services` needs no yes.

A service whose directory has gone is stopped and forgotten. inotify watches each folder for directories made, removed and moved, and each service's directory for files written, made, removed and moved in.

### 8.4 Starting a service

`start()` does these steps. A step that fails marks the service `failed` with a log line `not started: WHY`.

1. If a service it needs is not up, it notes once what it waits for, sets `waiting` and looks again in 0.5 s (section 8.8).
2. If it writes discs and none is mounted, it notes once which it waits for, sets `waiting` and looks again in 1 s (section 8.9).
3. It prepares the state folder and the user (section 8.5), binds the ports (section 8.7) and opens them in the firewall. For a service with `keyring` it then asks the keeper for a connection, and waits up to 30 s for a keeper that is not running. After that it starts the service without one and logs why.
4. It finds the program (section 5.2) and makes the log pipe and the notify pipe.
5. It builds the environment of section 5.3, and for `distribution loopback` picks a free loopback port and makes or reads the cookie.
6. It builds the cell's binds: an empty folder over each hidden place of K21-R04; `data` read-write; the service's directory read-only; the application that holds the program (the first `!` folder in its path) read-only when it exists; the name servers' folder; each `reads` folder read-only and each `writes` folder read-write and owned; and each disc it was given read-write.
7. It calls `riscos_cell_spawn()` with the machine's network where section 5.2 gives it, a process group of its own, the cell bound to the manager's life, the root `/`, a 64 MB `/tmp`, the service's user and group, and its `memory` and `files` limits.
8. It sets `running`, or `starting` for `ready notify`, and logs `started, process PID, user UID`.

A `writes` folder that does not exist is made, a folder at a time, as Home's owner. A `reads` folder that does not exist is left out with a log line. A folder that resolves outside Home, that is not a folder, that is the system's own, or that is to be written and belongs to root, refuses the start. Home's programs may change it at any moment, so the manager opens the folder without following a link (`openat2` with `RESOLVE_BENEATH` and `RESOLVE_NO_SYMLINKS`), makes and gives away a new one through its descriptor, and passes the cell that descriptor with the name (`RISCOS_BIND_SAME`). The cell binds the folder only if the name still leads to the same one; otherwise it is not made. The service's directory and its program's application are opened and bound in the same way, and refused if they really are one of the hidden places.

```mermaid
sequenceDiagram
    participant C as Client
    participant M as roslin-services
    participant F as roslin-fw
    participant L as libriscos cell
    participant S as Service
    C->>M: start Hello
    M-->>C: ok, then a line with a dot
    M->>M: needs and discs met, user and state ready
    M->>M: bind tcp 8080 on every address
    M->>F: open tcp 8080 network
    M->>L: riscos_cell_spawn() with fds 1, 2, 3 and notify
    L->>S: exec erl-shipment erlang-shipment
    S->>M: output lines, kept in its log
    S->>M: STATUS= and READY on SERVICE_NOTIFY
```

### 8.5 Users and state

`prepare()` makes `STATE` and `STATE/NAME` with mode 0755, root's, and `STATE/NAME/data` with mode 0700. It reads the user number from `STATE/NAME/uid`. When there is none, or it is outside 20000 to 29999, it takes the lowest number in that range that no other state folder's `uid` holds, and writes it. The service's user is that number, or 1000 for `user desktop`, and its group has the same number. `data` is given to the service's user. When the manager is not root, as in some tests, every service runs as the manager's own user.

### 8.6 The lifecycle of a service

```mermaid
stateDiagram-v2
    [*] --> stopped
    [*] --> refused: description refused
    stopped --> waiting: wanted, or start
    stopped --> listening: start connection
    listening --> waiting: a connection
    waiting --> waiting: needs or disc not met
    waiting --> starting: started, ready notify
    waiting --> running: started
    waiting --> failed: could not start
    starting --> running: READY
    starting --> waiting: killed at startwait
    running --> restarting: restart
    restarting --> waiting: ended
    running --> stopped: stop, or restart rule says no
    running --> waiting: ended, back-off
    running --> listening: ended, start connection
    running --> failed: tenth quick end
    failed --> waiting: start
    refused --> stopped: description mended
```

When a service's porter ends, `ended()` sends `SIGKILL` to its process group, forgets its login, logs the rest of its output and `ended with status N after S s` or `ended by signal N after S s`, and then:

- If the end was asked for (a stop, a restart, a changed description), the count of quick ends is set to 0. A service that is still wanted is started again at once; one that is not is `stopped` and its ports are closed.
- Otherwise, when its `restart` rule says not to start it again, it is `stopped` and its ports are closed.
- Otherwise, an end within 10 s of the start (`$ROSLIN_SERVICES_TIMES` in the tests) adds one to the count of quick ends, and a longer run sets it to 0. At ten it is `failed`, not wanted, and its ports are closed. A `start connection` service is `listening` again with its sockets kept. Any other is `waiting` for the time of section 8.6.1.

#### 8.6.1 The back-off

| Quick ends in a row | Wait before the next start |
|---|---|
| 0 | none |
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 to 9 | 60 s |
| 10 | not started: failed |

The times are multiplied by `$ROSLIN_SERVICES_SCALE` in the tests. A failed service is started only by a `start` or `restart`.

### 8.7 Ports and the firewall

For each `listen` line that is neither `kernel` nor `own`, `open_ports()` binds a socket once, with `SO_REUSEADDR`: a `machine` port on 127.0.0.1, and a `network` or `anywhere` port on `::` with `IPV6_V6ONLY` off, so that it takes IPv4 and IPv6. A TCP socket listens with a backlog of 64. Then, for a port that is not `machine`, the manager runs `roslin-fw open PROTO PORT SCOPE` and logs `firewall open ...`, with `: not done (no firewall loaded)` when `roslin-fw` fails. A `kernel` port is only opened in the firewall. The sockets stay open while the service is started again, and `close_ports()` closes them, and runs `roslin-fw close`, when the service is stopped, fails, is refused or is removed.

A port marked `own` is bound by the program itself. At the program's `READY`, `own_ports_right()` reads `/proc/net/tcp` and `/proc/net/tcp6`. Each `own` port must be in the LISTEN state on 127.0.0.1 or ::1 and owned by the service's user; otherwise the service is stopped with the reason.

A port opened by hand goes through the same `roslin-fw open` and `close`. The manager keeps it in `hand` and in `STATE/hand-ports`, written as a new file and renamed, and opens each again when it starts.

`firewall_text()` says `on` when `roslin-fw list` succeeds, and reads the reason from the status file when it does not. The packets refused lately are read with `klogctl()` from the kernel's log buffer, which is left as it is: the last 50 lines that hold `roslin-fw refused: `, each given as its `SRC`, `PROTO` and `DPT`.

### 8.8 Needs

`unmet()` returns the first service named by `needs` that is not up, with the reason: there is no such service; it is a Home service and this is a system service; it is in a loop of needs that comes back to this service; its description was refused; or it is in some state other than `running` or `listening`. A `ready notify` service counts only once it is `running`. A service that waits says so once in its log, and says `what it needs is up` when it starts. A service that stops does not stop the services that need it.

### 8.9 Discs and shares

A disc is there when its folder is a directory on a device other than its parent's. At each start the manager gives the service those of its discs that are there, with their devices, and none that has been released and not yet seen gone. While the service runs, the loop stops it when a disc it was given has stopped being a mount or has another device, and stops it to be started again when another of its discs appears. `release` marks the disc as released and stops the services that hold it. A released disc is forgotten when the manager sees it gone, because Linux gives a disc put back the same mount number, and a tmpfs the same device.

`roslin-shares` runs `/roslin/bin/roslin-services release Disc.NAME` or `release Share.NAME`, a fixed path, before it ejects a disc or unmounts a share, and gives the services up to 12 s to end, so that no cell holds a disc that is pulled out.

### 8.10 Ready, status and login

The manager reads the notify pipe as lines, keeping at most 1024 bytes of a line not yet ended. `READY` from a `starting` service checks its `own` ports and makes it `running`, or stops it. A `STATUS=` line replaces the last one. A `LOGIN=` line replaces the login and logs `a login was given`. The pipe's end is not an error: the service goes on running.

### 8.11 Logs

The manager reads a service's output pipe without blocking and writes each line to `STATE/NAME/log` with the local time, `YYYY-MM-DD HH:MM:SS`, before it. A line longer than 4096 bytes is written in parts. Before each write it renames a log over 1 MiB to `log.1`, replacing the older one. Its own lines begin `[roslin-services]`. `unsecret()` replaces the service's login, when it is 8 bytes or longer, and the value of each `token=`, with `(hidden)` in every line, the manager's and the service's.

### 8.12 What the services use

`usage_text()` reads `/proc/PID/stat` for every process. A service's processes are the descendants of its cell's process 1, which is the only child of the porter; the porter and process 1 belong to the manager and are not counted. At most 512 processes are counted for a service. A process's memory is its resident set in KB. Its processor time is the per cent of one processor used since its reading at least 0.5 s before, so that two clients asking at once do not spoil each other's figures. A service's memory and processor time are its processes' sums, and its `limit` is its `memory` in KB.

### 8.13 Distribution and *ServiceShell

For `distribution loopback`, the manager binds a loopback socket to port 0 to find a free port, closes it, and gives the port in `ERL_FLAGS`. It reads the cookie from `data/.erlang.cookie`, or makes one of 20 capital letters from `getrandom()`, opened with `O_EXCL` and `O_NOFOLLOW`, mode 0400, owned by the service's user. When there is no port or no cookie, the service is started without distribution and the log says so.

`*ServiceShell NAME` runs `erl-service-shell NAME`, which sends `shell NAME`. With the port, node and cookie of the answer, it makes a folder `erl-shell-XXXXXX` in `$TMPDIR` or `/tmp`, writes the cookie there as `.erlang.cookie`, mode 0400, sets `HOME` to it, and runs `erl -name shellPID@127.0.0.1 -hidden -start_epmd false -erl_epmd_port PORT -dist_listen false -remsh NODE` as a child. When the shell ends it removes the cookie and the folder.

### 8.14 erl, erl-shipment and elixir

`erl.c` finds `ROOTDIR` from its own path, `ROOTDIR/bin/erl`, takes the highest `erts-*` folder, sets `ROOTDIR`, `BINDIR`, `EMU=beam` and `PROGNAME`, and runs `erts-VSN/bin/erlexec`, as OTP's shell script does. OTP's `erlc` and `escript` are its own C programs, which run the `erl` beside them. When an address-space limit is set, `erl` adds `+MMscs` and `+MIscs` of K21-R35 before the other arguments, because the BEAM would otherwise reserve 1 GB for each at its start.

Called `erl-shipment DIR [ARGS...]`, it reads `PACKAGE=` from `DIR/entrypoint.sh`, accepting only small letters, digits and `_`, and runs `erl` with `-pa` for each `DIR/*/ebin`, `-eval PACKAGE@@main:run(PACKAGE)`, `-noshell` and `-extra ARGS`.

`elixir.c` does what Elixir's shell script does for `elixir`, `iex`, `mix` and `elixirc`. It runs `!Erlang`'s `erl` with `-noshell`, `-elixir_root`, `-pa` for Elixir's `ebin`, `$ELIXIR_ERL_OPTIONS`, the words of `--erl`, and `-start_epmd false`. Given `--cookie`, it writes the cookie to `.erlang.cookie`, mode 0400, in a home folder of its own, runs the BEAM as a child, and removes the folder when it ends.

`livebook-server release` sets Livebook's variables (its address 127.0.0.1, its ports 8091 and 8092, its data, Mix and Hex folders under `HOME`, its notebooks under `SERVICE_HOME`), puts `!Elixir`'s `bin` first on `PATH`, sets `ERL_AFLAGS` so that every node listens for distribution on loopback alone, removes the variables that could give a cookie or a password, and runs the release's boot script through `elixir`.

### 8.15 The firewall at boot

```mermaid
sequenceDiagram
    participant I as roslin-init
    participant F as roslin-fw boot
    participant N as nft
    participant K as netfilter
    I->>I: discs mounted, only loopback up
    I->>F: start with CAP_NET_ADMIN, --ssh
    F->>N: nft -f ruleset, at most 10 s
    N->>K: table inet roslin
    F->>N: nft list chain inet roslin input
    F->>F: named rules and policy drop present
    F-->>I: on, and the status file
    I->>I: control shell, then the DHCP client
```

`roslin_firewall_start()` is called after Home is mounted and before the control shell, unless `roslin.nonet` is given. It passes `--ssh` when the control shell is to run: a key has been let in and `roslin.nossh` is not given ([roslin-init](K12-init.md#53-the-control-shell)). When the user turns the shell on or off in `!Services`, roslin-init loads the firewall again with or without it and runs `roslin-services reopen`. A load made while the desktop runs may have its exit status taken by process 1's main loop; the status file, if it is newer, then says how it went. When the mark is found at a later load (a protected Home is opened after the first), the table loaded before is taken off. Once a start, whether or not the shell is let in, a thread puts the first address in `local4`. It writes `off: WHY` and a line in capitals, `roslin-init: firewall: OFF, THE MACHINE IS OPEN TO THE NETWORK: WHY`, and goes on, when `roslin.nofw` is given, when the mark `/home/.roslin/firewall-off` exists, or when there is no `/roslin/bin/roslin-fw`. Otherwise it runs `roslin-fw boot` with its output on a pipe, gives each line to the console with `roslin-init: firewall: ` before it, and waits up to 30 s. At 30 s it kills it, runs `roslin-fw off` for up to 15 s, and writes the reason. A non-zero status from `roslin-fw boot` leaves its own status line. Success prints `roslin-init: firewall: on (docs/SERVICES.md 5.2)`, with `; the control shell is let in from the local network` when `--ssh` was given.

`roslin-fw boot` writes the ruleset with the local sets taken from the interfaces as they are, and loads it with `nft -f -`. The text first makes the table and deletes it, so that a reload replaces an old table whole. It then lists the input chain, and checks that the comments `roslin: loopback`, `roslin: replies`, `roslin: dhcp`, `roslin: icmp` and `roslin: mdns` are there, `roslin: control shell` too with `--ssh`, and `policy drop`. Any failure takes the table off (K21-R25). Each run of `nft` has `$ROSLIN_FW_TIMEOUT` seconds, 10 by default, and is killed after them. `wait_for()` waits on a pidfd, so that a large timer slack inherited from the caller cannot stretch the wait.

The input chain, in order:

| Rule | Lets in |
|---|---|
| 1 | Everything on `lo` (`roslin: loopback`) |
| | Drops `ct state invalid` |
| 2 | `ct state established,related` (`roslin: replies`) |
| 3 | UDP from port 67 to port 68 (`roslin: dhcp`), and from link-local port 547 to port 546 |
| 4 | ICMP destination-unreachable, time-exceeded and parameter-problem (`roslin: icmp`); ICMPv6 destination-unreachable, packet-too-big, time-exceeded and parameter-problem; router adverts and neighbour solicitations and adverts with hop limit 255; MLD queries and reports from link-local; IGMP; echo requests from `local4` and `local6` |
| 5 | UDP from port 5353 and to port 5353 from `local4` and `local6` (`roslin: mdns`): mDNS answers to the printer and share finders, and other machines' questions |
| 6 | With `--ssh`, TCP to the control shell's ports from `local4` and `local6` (`roslin: control shell`) |
| 7 | TCP and UDP to the ports of `tcp_network` and `udp_network` from `local4` and `local6`, and to those of `tcp_anywhere` and `udp_anywhere` from any source |
| | Counts and drops broadcast and multicast, unlogged (`roslin: not addressed to this machine`) |
| | Logs the packet, at most 1 a second with a burst of 5, with the prefix `roslin-fw refused: ` at level info |
| | Answers TCP from `local4` and `local6` with a reset |
| | Counts and drops the rest |

The forward chain has the policy drop and no rules. There is no output chain, so nothing going out is filtered.

### 8.16 The local network and the trial

`roslin-fw local` flushes `local4` and `local6` and adds the interfaces' subnets again in one `nft -f` run. `roslin-netd --machine` (or `--firewall`, without the radio's part, for the tests) listens on a route socket for address and link changes and looks 0.5 s after a burst of messages, and every 30 s in case it missed one. It works out the subnets as `roslin-fw local` does, and runs `roslin-fw local` only when they differ from those of the last run that worked, or no run has worked yet. A router's advert renews each IPv6 address's lifetimes, which the kernel reports as a new address, every few seconds on some networks; that is not a change. It runs nothing while the status file does not begin `on`. It runs one `roslin-fw local` at a time, logs each run with the subnets, and logs a failure, after which it tries again at the next look.

`roslin-fw boot --try SECONDS` writes the trial file and forks a keeper in a session of its own, with no descriptor of its caller left open and its errors to `/dev/kmsg`. The keeper sets its timer slack to 50 µs, sleeps for the trial, and runs itself again as `roslin-fw trial-end SECONDS`, which takes the table off if the trial file is still there. `roslin-fw keep` removes the trial file, kills the keeper, and takes the trial's words out of the status. `roslin-fw off` removes the trial file as well.

### 8.17 !Backup

`!Backup` looks once a minute. When a disc it was given is there and the latest time on its timetable is after its last run that finished, it runs. It also looks at `data/Asked` every 2 s and runs on the word `run`. It reads the time of its last finished run from the disc once and keeps it, so that a USB disc is not woken at each look.

On the disc, in its folder (`Backup` by default), a run keeps:

- `Latest`: a whole copy of what is backed up, as it was at the last run that finished.
- `Versions/STAMP`: for each run, the files that it replaced or removed in `Latest`, as they were before. A stamp is written `2026-11-19_020000`.
- `Runs`: a line for each run, with when, the numbers of files copied, kept and removed, how long, and `done` or `not done` and why.
- `Attributes`: on a disc that keeps no extended attributes, a line for each file whose access is not a new file's, with its access byte in hexadecimal and its path.

The first pass copies each file that is new or changed to a part file beside its place in `Latest`, moves the old copy into this run's `Versions` folder, and renames the part file into place. The second pass moves into `Versions` what is not backed up any more and removes part files that a run cut off left. Versions older than `keep` days are then removed. Only renames are used, so a backup works on FAT, exFAT, ext4 and SMB. A copy's access byte is set with `riscos_file` where the disc keeps it. The run's line is sent as `STATUS=`, for example `backed up 19 Nov 02:15, 2 copied`.

## 9. Concurrency and resources

- The manager is one process with one thread and a `poll()` loop of at most 500 ms. It runs `roslin-fw` and waits for it on that thread, so a slow `nft` delays every client. A control client is served before the next event, with 2 s to send its line.
- Each service is a cell: a porter, which the manager forks, the cell's process 1, and the program, which is process 2. The cell is bound to the manager, so that the services end when the manager ends however it ends, and roslin-init starts them again with the manager.
- Signals reach the loop through a pipe that the handlers write. `SIGCHLD` is handled with `SA_RESTART`.
- roslin-init's thread for the manager looks every 2 s. `roslin_firewall_start()` runs on roslin-init's main thread during the setup and holds the boot for at most 45 s.
- `roslin-netd`'s part runs on netd's own loop, and `roslin-fw local` is a child that netd reaps without waiting.
- The BEAM uses a scheduler thread for each processor. The manager's limits apply to each process of a service separately.

## 10. Errors and failure

- A description that is refused gives `refused` in `list` and the line in the log, `description refused: line N: WHY`. The refusals are: a setting it does not know, a setting that takes one value given more, a value that is not one of its words, a port outside 1 to 65535, a scope that is not one of the three, a last word that is not `kernel` or `own`, `kernel` in a Home service, `own` on a port that is not `machine`, a port named twice, a memory under 16M, files outside 16 to 65536, a wait outside 1 to 600, an `environment` that is not `NAME=value`, `user` other than `desktop` or in a Home service, a disc's name with a `.`, `/` or wildcard, a `reads` or `writes` that is not in Home, a `needs` that names itself, no `run` line, `start connection` without `listen`, and a disc without `user desktop`.
- A start that fails gives `failed` and `not started: WHY`: no user number left, a state folder that cannot be written, a port that cannot be bound (with the system's words), a folder of Home that leads out of Home or is not a folder or cannot be made, a disc that has gone, or `no cell:` and the cell's reason.
- A service that does not stop within `stopwait` is killed and logged `did not stop in N s: killed`. One not ready in `startwait` is logged `not ready in N s` and killed.
- A client of another user gets `error not allowed`. An unknown request gets `error no command WORD`, a missing name `error WORD needs a service's name`, an unknown service `error no service NAME`.
- When `roslin-fw` fails, the manager's open and close answer `ok not done: no firewall is loaded`, and the service runs; its port is then reachable or not as the firewall's state allows.
- The firewall fails open in every case: no `roslin-fw`, no `nft`, rules that do not load (`the rules would not load (nft: ...; has the kernel netfilter?)`), rules that take too long, rules that cannot be read back, rules read back without a named rule, and a `roslin-fw boot` that runs 30 s. When even the table cannot be taken off, the reason ends `(and the table would not come off)`.
- `erl` exits with 127 when it cannot find its `erts-*` or `erlexec`. `erl-shipment` exits with 2 for a folder without `entrypoint.sh` or `PACKAGE=`. `erl-service-shell` prints the manager's error with its first letter in capitals and exits with 1.

## 11. Configuration

| Setting | Effect |
|---|---|
| `$ROSLIN_SERVICES_DIRS` | The services' folders, the system's first. `/roslin/Services:/home/Services` by default |
| `$ROSLIN_SERVICES_STATE` | `STATE`. roslin-init gives `/home/.roslin/services` |
| `$ROSLIN_SERVICES_SOCK` | The control socket, read by the manager and every client. `/run/roslin/services/sock` by default |
| `$ROSLIN_FW` | The firewall's program for the manager and roslin-netd. `/roslin/bin/roslin-fw` by default; empty for none |
| `$ROSLIN_FW_STATUS`, `$ROSLIN_FW_TABLE`, `$ROSLIN_FW_TIMEOUT`, `$ROSLIN_NFT` | The status file, the table's name, `nft`'s time and `nft`'s path |
| `$ROSLIN_SERVICES_TIMES`, `$ROSLIN_SERVICES_SCALE` | The length of a quick end and the back-off's factor, for the tests |
| `$ROSLIN_APPS` | Where `run`'s language commands are found. `/roslin/Apps` by default |
| `$ROSLIN_SERVICES_HOME` | Home, for `reads` and `writes`. `/home` by default |
| `$ROSLIN_DISCS`, `$ROSLIN_SHARES` | Where discs and shares are mounted |
| `roslin.nofw` on the kernel command line | The firewall is not loaded |
| `/home/.roslin/firewall-off` | The firewall is not loaded at any start |
| `roslin.nonet`, `roslin.nossh` | No firewall with no network; no control shell's rule without the control shell |
| `Home.Choices.Backup` | `!Backup`'s settings: `to`, `folder`, `what`, `skip`, `every` (`hour`, `day HH:MM` or `week DAY HH:MM`) and `keep` |

## 12. Security

The component is the first part of ROSLIN that is meant to take connections from other machines, so it follows the [privilege model](../01-high-level-design.md#10-security-and-privilege) closely.

**The manager.** The manager is root because it makes cells and starts services as their users, but it keeps only the capabilities it uses and sets `no_new_privs`. It reads descriptions, which the user writes, in a process of its own, so that a fault while reading one cannot end [process 1](../glossary.md#p). It binds ports and hands them over without reading from them, so it takes no input from the network.

**A service.** A service runs as its own user, so it cannot signal, trace or read another service or the desktop. Its cell hides Home, the machine's state, `/run`, `/sys`, the control shell's keys and the installer, and shows the system read-only. Its state folder and its `writes` folders are writable and never executable. A `writes` folder is an idmapped mount, so the service sees it as its own and what it makes there belongs to Home's owner. It has no capabilities: a port below 1024 is bound by the manager. It sees only its own processes, and reaches the machine's network only where section 5.2 gives it. Only a system service may run as the desktop's user, and then still in its cell with only its `reads`, `writes` and discs.

**The control socket.** The socket is root's group 113 with mode 0660, and the manager answers only user 0, the desktop's user and its own user. The cookie of a service's node and the login of Livebook are given only on this socket. Livebook's login and any `token=` are hidden in every log line.

**The firewall.** The input policy is drop. A service's port is open only while the manager holds its socket, and only from the scope its description gives; a `machine` port is never opened. A program that binds a port of its own is listened to, but nothing reaches it from another machine unless the user opens the port by hand. The control shell is reached only from the local network. The firewall is loaded before any address, so `local4` starts empty; roslin-init runs `roslin-fw local` as soon as an interface has an IPv4 address, without waiting for roslin-netd. The firewall fails open, so the price of a fault is a machine left open, which the console, `ros firewall`, `*Firewall` and `!Services` all show.

**Erlang distribution.** No service has a node unless its description asks for one, and then only on loopback, without epmd, with a random cookie readable by its user alone. `*ServiceShell`'s node listens on nothing, and its cookie never appears on a command line. `elixir` keeps every cookie off the command line in the same way.

**!Viewdata.** Its board and its web page are on the local network to anyone, and anyone may post. Without a `code` in its settings anyone may also change its pages. It writes only in its own state. A frame's file name is made from numbers; a name from the network is parsed as at most six digits and a letter. Names, messages, request bodies, frames, messages kept in an area and telnet connections all have limits.

**!HelpView.** It is on the local network to anyone, read-only. It answers only GET and HEAD, writes nothing, and serves nothing outside its two folders: a name in the path that starts with a dot and a link on the way are refused (K21-R42).

**!DropBox.** It is on the local network to anyone, unless its settings set a code. It writes only into `Home.Inbox`, strips any folders from a sent name, turns RISC OS's reserved characters into `_`, never writes over a file, and refuses a file over its largest size or one that would take the Inbox over its limit.

## 13. Limits and performance

| Item | Limit |
|---|---|
| User numbers | 20000 to 29999 |
| A description's line | 1023 bytes |
| `memory`, `files` | 512M and 1024 by default; at least 16M; 16 to 65536 |
| `stopwait`, `startwait` | 10 s and 30 s by default; 1 to 600 s |
| A quick end | under 10 s |
| The back-off | 1, 2, 4, 8, then 60 s; failed at 10 |
| A log | 1 MiB, then one older log of the same size |
| A log line | 4096 bytes before it is cut |
| `STATUS=`, `LOGIN=` | 200 and 256 bytes |
| `ask`'s word | 1 to 32 small letters |
| A control request | 1023 bytes, sent within 2 s |
| The control socket's backlog, a TCP port's backlog | 16, 64 |
| The loop's poll | 500 ms |
| Retry for needs, for discs | 0.5 s, 1 s |
| The manager's end | 12 s for the services to stop |
| Processes counted for a service | 512 |
| Processor time readings | at least 0.5 s apart |
| A cell's `/tmp` | 64 MB |
| Packets refused lately | 50, logged at 1 a second with a burst of 5 |
| `nft` | 10 s for each run |
| `roslin-fw boot` under roslin-init | 30 s, then 15 s for `roslin-fw off` |
| The local network's look | 0.5 s after a route message, and every 30 s |
| `ros firewall try` | 5 minutes by default |
| The Task Manager's wait for `usage` | 0.5 s |
| A release | 12 s for the services to end before `roslin-shares` detaches |

These figures were measured in the boxes and on machines:

| What | Arm | Intel |
|---|---|---|
| `!Hello`'s BEAM after twenty requests | 41.7 MB | 43.2 MB |
| `!Hello`'s whole cell | 42.5 MB | 43.7 MB |
| `!Feeds`' BEAM | 47.8 MB | 49.0 MB |
| `!Feeds`' whole cell | 48.1 MB | 49.8 MB |

In the boxes, Livebook and one notebook's runtime, in two BEAMs, were 210 to 226 MB resident together, and Livebook wrote `READY` 0.7 to 2.1 s after its start. On a MacBook Pro, Livebook's node at rest was 122 MB resident, and a notebook's node after `Mix.install` of three packages and a chart drawn was 360 MB. A boot's firewall load takes under a second in the boxes. `nft` is about 1 MB.

## 14. Verification

The suites are named in `tests/suites.tab`, as [build and test](K20-build-test.md) describes. They are run by `rosappstest` in the boxes on both processors.

| Test | What it covers | Requirements |
|---|---|---|
| `fw-kernel` (`tests/rosappstest_fw.inc`) | A kernel's netfilter through `nft`: an `inet` table, a set and a chain loaded and listed, and a port on loopback refused with a reset while in the set and reached when it is not | K21-R27, in part |
| `fw-rules` | The ruleset in a table of the test's own, reached from the host through QEMU's forwarded ports: DHCP, mDNS and the control shell in the rules; the control shell reached and 445 refused and logged; broadcast and multicast dropped unlogged after the opened ports and before the log; loopback; replies to UDP and TCP; a port opened for the network and anywhere, then closed; the local network emptied and made again by `roslin-fw local`, the control shell refused while it is empty and reached again after; `off`; a trial ending by itself, and one kept | K21-R24, R27, R28, R31, R33, R44 |
| `fw-local` | `roslin-netd --firewall` over a table of the test's own: the local network made at its start; an IPv6 address of the test's own added, its lifetimes renewed 8 times a second apart (each heard on a route socket), and taken off: the sets made again when it comes and goes and never for a renewal; then a manager with a service's `network` port and one opened by hand, the table loaded again (both gone) and `reopen` (both back), and the same after `off` and on | K21-R29, R43 |
| `fw-boot` | `roslin-fw boot` with no `nft`, an `nft` that refuses, one that hangs, and rules read back wrong: each says so in capitals, its status says why, no table is left, and the control shell and every port are reached, in time; then a boot that works | K21-R25 |
| `svc-core` | Python services in a `Home.Services` of the test's own: a socket bound by the manager and handed over; a user of its own; no root's file; its own state; killed and started again with a connection made meanwhile answered; stop and start; what starts with the machine and what does not when the manager is started again (`start kept`, `start asked`, `boot NAME on\|off`, and the log an older system left); `start connection`; a crash backed off and failed at the tenth; a bad description refused with why; a new service seen; the manager's end ending them; `needs`; a service put in Home left alone until the user starts it; the machine's network for a service with a `network` port, and a network of its own for one with none | K21-R02, R03, R07, R08, R11, R12, R14, R21, R47, R48 |
| `svc-cell` | A service's cell: its own user; `Home.Documents` read and not written; `Home.Inbox` made and written, its files the desktop user's; the rest of Home, the other services' state and the manager's socket not seen; its directory read-only and its state written; its own processes only; no `/sys`; a link out of Home and a bad name refused; a missing `reads` noted; a stop the program's own | K21-R04, R06 |
| `svc-desktop` | `!Services` driven by clicks, keys and a drop: its icon opens it; a row's log; Stop, Start, Restart and Run now; the Firewall pane; a port opened by hand, listed, kept, agreed by `*Firewall`, and closed; a service's port not closable by hand; a dropped service copied into `Home.Services` and run | K21-R30 |
| `svc-taskmgr` (`tests/rosappstest_svcmon.inc`) | The Task Manager over a manager of the test's own, with `!Hello`, a Python service with a child, one stopped and one failing: each a row with its state, limit, memory equal to the sum of its processes' rows as `usage` gives it, and processor time; one stopped and started again from the tree's menu; the manager ended and the tree saying so | section 5.10 |
| `erl-port` (`tests/rosappstest_erl.inc`) | `!Erlang`: `erl -eval`, the JIT, `crypto` and `ssl` as static NIFs, `erlc`, ten thousand processes, a supervisor starting a killed worker again, `escript`, a Gleam shipment run by `erl-shipment`, `*Erl` in a task window | K21-R34 |
| `gleam-port` | `!Gleam`: `gleam --version`; a project built through `!Erlang` and run; a type mistake refused; exported as a shipment and run by `erl-shipment` | section 5.11 |
| `elixir-port` | `!Elixir`: `elixir -e`, a `.exs` file, `elixirc`, `mix new`, compile and test; a node given `--cookie` with no BEAM command line holding it and its folder gone after; nothing on 4369; IEx in a task window | K21-R37 |
| `svc-gleam` | `!Hello` under a manager of its own: off until asked, its page on the socket the manager bound, twenty connections, its BEAM killed and started again, its log, its memory; and a second `!Hello` with `distribution loopback`: `*ServiceShell`'s `node()`, a wrong cookie's `pang`, the port closed on the other addresses, and the errors for a service without distribution | K21-R19, R36, R38 |
| `svc-feeds` | `!Feeds`: its page for this machine only, an RSS feed and an Atom feed read, a podcast episode fetched into `Home.Feeds` as Home's owner's, a broken feed, an entity bomb and a missing address each failing alone and backed off, a new item seen, its BEAM killed and started again with what it fetched kept | K21-R07, R38 |
| `svc-dropbox` | `!DropBox`: files sent from its form into `Home.Inbox` byte for byte, as Home's owner's and typed by extension; a name never written over; a file over its most refused; a sending cut off leaving nothing; the Inbox full; its code; its BEAM killed and started again | K21-R39 |
| `svc-viewdata` | `!Viewdata`: over telnet, page 0 as Viewdata bytes, a route, the next frame, `*#`, `*00`, a page not there; a message typed and read back, the one before moved down a frame; two connections, one dropped and the other answered; `STATUS=` in the list; the web page with the font, a post, a frame edited and read over telnet, a gap and a path refused; frames as 960-byte files; its BEAM killed and started again, the pages kept | K21-R41 |
| `viewdata-app` | The desktop `!Viewdata` against a board run by hand: a port with nothing there said so, a port typed, page 0 drawn and checked pixel by pixel (colours, the kernel's font, double height), keys typed following a route and reaching page 7, its mosaics checked | section 5.13 |
| `svc-helpview` | `!HelpView`: off until asked, its port open to the local network, `READY` and its status in the list; the front page with the shelf and the specification; a page and a stylesheet byte for byte; a phrase of the programming manual and one of K21 found by whole words and by prefixes, in any case, with the book, the marked words and the heading's anchor; a word that is nowhere finding nothing; `..`, `%2e%2e`, a link inside the manuals, a path outside them and a POST refused; a page added and found; its BEAM killed and the index made anew; the specification served from `ROSLINSPEC` itself and from `ROSLINSPEC.site` | K21-R38, R42 |
| `svc-backup`, `svc-backup-fat` | `!Backup` with a tmpfs, and with FAT16 images on loop devices mounted as the mount service mounts a stick: `user desktop` and `writes Disc.` refused where they must be; waiting for its disc and running when it comes; `Latest` as the desktop user's; the access bytes kept, or listed in `Attributes` on FAT; its status in the list; a change and a removal kept in `Versions`; `release`; the disc pulled half way; a disc too small giving "not done" | K21-R05, R17, R18, R40 |
| `svc-livebook` | The Livebook service: off until asked, `READY` in time, 8091 and 8092 its own on loopback and nothing on 4369, no token or a wrong one refused and `login`'s token taking a session in, a notebook in a second BEAM, `Mix.install` of a path dependency, `Home.Documents` and the manager's socket not seen, its log with no token, memory measured, killed and started again with a new token, stopped with both ports closed | K21-R10, R13, R16 |
| `svc-postbag` | `!Postbag`'s service with a keeper of the test's own: waiting for the keeper, its socket's rights, its password from the keyring, mail that comes and goes with no application, the keyring locked and opened, `boot` on and off | K21-R45, K21-R46 |
| `livebook-desktop` | `!Livebook` over the service: the service started and the browser sent its page with the token on no command line; a new notebook; a `.livemd` handed over and opened; the service stopped behind its back and started again | section 5.13 |
| `rosapps-codegleam` | `!Code` making a Gleam service from its template, building, running and installing it in `Home.Services`, and the manager running it on the port it bound | section 5.11 |
| `tests/run-image.sh live` on a machine's kernel | The firewall loaded before the network, SSH on 2222 through it, DHCP and network time through it, `ros firewall` off, on, try and keep with SSH after each, and off at the next start after `ros firewall disable` | K21-R22, R29, R32 |

K21-R01, K21-R09, K21-R15, K21-R20, K21-R23, K21-R26 and K21-R35 rest on the code and on the suites above without a test that targets each one alone.

## 15. Known limitations

- Without cgroups, `memory` and `files` limit each process of a service, not the service as a whole, and the Task Manager's memory for a service adds up resident sets, counting a page that two of its processes share twice.
- `start desktop` starts a service as soon as it is read, as `start boot` does. Nothing waits for the desktop.
- `stop` takes only `term` and `int`; there is no stop command.
- A `machine` port is bound on 127.0.0.1 only, not on ::1.
- A service killed for not writing `READY` within `startwait` counts as a quick end only when its `startwait` is under 10 s.
- `listen ... kernel` is accepted for system services, but no shipped service uses it, and there is no file sharing from the machine.
- A `writes` folder needs a filing system that takes idmapped mounts (ext4, tmpfs, btrfs). On any other, the start is refused with why.
- A cell's mounts are private, so a disc mounted after a service starts is not seen until the service is started again, which the manager does for discs a description names and for no other.
- The firewall does not filter outbound traffic or traffic between programs on the machine, and it does not stop a program from binding a port.
- IPv6 is in the rules, but no box or rig used to test the firewall has an IPv6 route. On two Macs a `network` port was reached and a closed one refused over IPv6 from another machine, by hand.
- A port opened by `roslin-fw open` directly, not through the manager, is lost when the table is loaded again.
- The packets refused lately come from the kernel's log buffer, so they are lost when the buffer wraps.
- The firewall needs a kernel with netfilter. On any other kernel it is off, and says so.
- With a protected Home (`docs/HARDKEY.md`), Home is mounted after the firewall is loaded, so the mark of `ros firewall disable` is not seen at boot and the firewall is loaded.
- Erlang distribution between machines is not offered.
- OTP is built without wx, ODBC, Java, observer, debugger, et and termcap. A NIF package from hex.pm that is a shared library cannot be loaded.
- Packages are fetched from hex.pm when the shipped services are built on the Mac, not in a box.
- `!Livebook` is in the image only when `make livebook` has been run before the image is built.
- `!HelpView` sees a changed page by its size and its time, to the second. A page changed within the same second as the index was made, to the same size, is not seen until it changes again. It finds no manuals on a machine whose Home has no `Documents.ROSLINLANG` or `Documents.ROSLINSPEC`, and says so on its front page.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), for [who runs as whom](../01-high-level-design.md#102-who-runs-as-whom), [cells](../01-high-level-design.md#103-cells) and [the layout of a machine](../01-high-level-design.md#111-the-layout-of-a-machine).
- [The glossary](../glossary.md).
- [roslin-init and the machine](K12-init.md), which loads the firewall and starts the manager.
- [netd and networking](K17-netd.md), for roslin-netd and `roslin-shares`.
- [Shared libraries](../minor/M16-shared-libraries.md), for cells.
- [Declaritive](K13-declaritive.md), for `!Services`' window.
- [The OS layer](K04-libriscos-os.md), for the command table and aliases.
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md), for the rest of the Task Manager.
- [Language runtimes](../minor/M08-languages.md), for the other languages a service may be written in.
- [Livebook and Elixir](../minor/M20-livebook.md), for `!Elixir`, the Livebook service and `!Livebook`.
- [Development tools](../minor/M09-dev-tools.md), for `!Code`.
- [Build, packaging and test](K20-build-test.md), for the image and the test suites.
- `docs/SERVICES.md`, `docs/LIVEBOOK.md` and `docs/PRIVILEGE.md`, the design notes behind this component.

# Services

## Introduction and Overview

RISC OS has no background services. A program that should keep running is a desktop task, and nothing restarts it when it fails. ROSLIN is on networks, so it has a way to run a program without a window, and a guard on what the network can reach.

The *service manager*, `roslin-services` (`services/roslin-services.cpp`), is started by roslin-init as root once Home is mounted. It reads each service's description, runs the service as its own user in a cell, binds the ports the service asks for and passes them to it, restarts it when it ends, and keeps its log. The *firewall*, `roslin-fw` (`netd/fw.c`), is loaded by roslin-init before the network comes up. It refuses every inbound connection that no rule lets in, and the manager opens a service's ports in it while the service runs.

A service may be written in any language. The services ROSLIN ships are written for the BEAM, Erlang's virtual machine, in Gleam and Elixir, which ROSLIN carries as !Erlang, !Gleam and !Elixir.

This chapter describes the service directory and its description, what a running service is given, the control socket, and the commands.

```mermaid
flowchart TD
    D[Description]
    M[Service manager]
    F[roslin-fw]
    S[Service in a cell]
    D -->|listen lines| M
    M -->|binds the ports| S
    M -->|open and close| F
```

*A service's ports*

## Technical details

### A service directory

A service is a directory whose name starts with `!`, in one of the folders that `$ROSLIN_SERVICES_DIRS` lists, separated by colons. The default is `/roslin/Services:/home/Services`, which the desktop shows as `System.Services` and `Home.Services`. A service's name is its directory's name without the `!`. The directory contains `!Service` (or `!Service,fff`), the description, and whatever the service needs. The Filer does not boot or run a service.

### The description

The description has one setting a line, `name value`, with `|` starting a comment. A line is read up to 1023 bytes. Each setting is checked as it is read, and the first that fails causes the whole description to be refused, with `line N:` and the reason.

```
| !Hello: a small Gleam web service
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8080 network
```

| Setting | Values | Meaning |
|---|---|---|
| `run` | a command and its arguments | Required. A path inside the service's directory, in Linux or RISC OS form, or one of the commands below |
| `start` | `boot` (default), `desktop`, `asked`, `kept`, `connection` | `boot` and `desktop` run it as soon as it is read; `asked` only when a client starts it; `kept` the same, but once started it starts with the machine too, until a client stops it; `connection` binds its ports and runs it at the first connection, and needs a `listen` line. A service in Home waits for the user first (see *The lifecycle*) |
| `restart` | `always` (default), `failed`, `never` | Whether the service is started again after an end that was not asked for |
| `stop` | `term` (default), `int` | The signal that asks it to stop |
| `stopwait`, `startwait` | 1 to 600 s; 10 and 30 by default | How long a stop waits before SIGKILL, and how long `ready notify` waits for `READY` |
| `ready` | `started` (default), `notify` | Whether it counts as running immediately, or once it writes `READY` |
| `listen` | `tcp` or `udp`, a port, a scope, and optionally `kernel` or `own` | A port and who may reach it; one line a port |
| `listen` | `unix desktop` | A Unix socket for the desktop's programs, `/run/roslin/services/unix/NAME` |
| `network` | `on`, `off` | Whether it has the machine's network. Without this line it has it when a `listen` line's scope is `network` or `anywhere`, or has `own`, and when it has `user desktop`. `distribution loopback` always gives it. Any other service has a network of its own, with loopback only |
| `keyring` | `mail:` | A connection to the keyring for the items of that kind alone. System services only |
| `memory` | a size of 16M or more, with K, M or G; 512M by default | The address space of each of its processes |
| `files` | 16 to 65536; 1024 by default | Its open files |
| `reads`, `writes` | `Home` or `Home.A.B` | A folder of Home shown read-only, or read-write; one line a folder |
| `writes` | `Disc.NAME`, `Share.NAME` | A removable disc or a share; needs `user desktop` |
| `user` | `desktop` | Runs as the desktop's user. System services only |
| `needs` | a service's name | Started only once that service is up; one line a service |
| `distribution` | `off` (default), `loopback` | An Erlang node of its own on 127.0.0.1 |
| `environment` | `NAME=value` | Added to its environment; one line a variable |

A service is never given one of the system's own folders at the top of Home (`.ssh`, `.roslin` and those whose names begin `.roslin-`), a folder that leads out of Home, or, to write, one that belongs to the system. A service that names one becomes `failed`, and its log has the reason.

A port's scope is `machine` (127.0.0.1 only, never open in the firewall), `network` (the local network) or `anywhere`. `kernel` lets the kernel bind the port, for a system service; `own` lets the program bind a `machine` port itself, which the manager checks at `READY`.

The commands `run` may name are found under `$ROSLIN_APPS` (`/roslin/Apps`):

| Command | Program |
|---|---|
| `python3`, `python` | `!Python3/bin/python3` |
| `tclsh` | `!Tcl/bin/tclsh` |
| `erl`, `erl-shipment`, `escript` | `!Erlang/bin/erl`, `erl-shipment`, `escript` |
| `livebook-server` | `!Elixir/bin/livebook-server` |
| `postbag-engine` | `!Postbag/postbag-engine` |

### What a running service is given

A service runs in a cell, with its directory as its current directory, as its own user, with no capabilities. Descriptor 0 is `/dev/null`, and descriptors 1 and 2 are its log. Its listening sockets are descriptors 3, 4 and so on, in the order of its `listen` lines, then its notify descriptor. Its environment is:

| Variable | Value |
|---|---|
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `HOME`, `SERVICE_STATE` | Its state folder |
| `SERVICE_NAME`, `SERVICE_DIR` | Its name and its directory |
| `LANG` | `C.UTF-8` |
| `LISTEN_FDS`, `LISTEN_PID`, `LISTEN_NAMES` | Its sockets: their number, 2, and `proto:port:scope` for each, separated by commas (`unix:desktop` for a Unix socket); systemd's names, so libraries that take sockets that way work unchanged |
| `SERVICE_NOTIFY` | The number of its notify descriptor |
| `SERVICE_KEYRING` | With `keyring`, the number of its connection to the keyring's keeper |
| `SERVICE_DISCS` | `Disc.NAME=PATH` for each disc it writes |
| `SERVICE_HOME` | Home's Linux path, when it reads or writes Home |
| `ERL_FLAGS` | With `distribution loopback`, the flags for a node on 127.0.0.1 |
| The description's `environment` lines | As written, last |

A service writes lines on its notify descriptor:

| Line | Effect |
|---|---|
| `READY` | A `ready notify` service that is starting becomes running |
| `STATUS=TEXT` | Kept, cut to 200 bytes, and shown by `list` as what the service last said |
| `LOGIN=SECRET` | Kept in memory for `login NAME`, and forgotten when the program ends |

### The lifecycle

```mermaid
flowchart TD
    S(stopped)
    W(waiting)
    T(starting)
    R(running)
    F(failed)
    S -->|start| W
    W -->|ready notify| T
    W -->|started| R
    T -->|READY| R
    R -->|ended| W
    R -->|tenth quick end| F
    F -->|start| W
```

*The states of a service*

A service that ends within 10 s of its start adds one to its count of quick ends, and a longer run sets it to 0. Before the next start the manager waits 1, 2, 4 and 8 s after one to four quick ends in a row, then 60 s. After the tenth the service is `failed`, and only a `start` or `restart` starts it again. Other states are `listening` (a `connection` service waiting for its first connection), `restarting`, and `refused` (its description was refused). A service whose needs are not met waits, and records this once in its log.

A service in Home does not start by its own rule until the user has started it once, or allowed it with `allow` or `boot NAME on`. If its `!Service` changes after that, it waits for the user again. A system service needs no such permission.

The log is `STATE/NAME/log`, with the older one as `log.1`, where STATE is `$ROSLIN_SERVICES_STATE` (`/home/.roslin/services` on a machine).

### The firewall

The firewall is a ruleset in nftables' language, loaded with `nft`, so that each change is applied whole or not at all. It refuses every inbound connection that no rule lets in, and logs what it refuses. The ports of a service that is not `machine` are opened while it runs. A port may also be opened by hand, for the `network` or `anywhere` scope, and stays open over a restart. A fault in the firewall cannot keep the machine off the network. roslin-init loads it after Home is mounted and before the control shell, and if `roslin-fw boot` fails or takes more than 30 s, the table is removed, the status gives the reason, and the start continues. The input chain lets in loopback, replies, DHCP, the necessary ICMP, mDNS from the local network, the control shell's ports from the local network only when roslin-init asks for them (roslin-init fills the local network with the first address that comes, before roslin-netd takes it over), and the open ports. It logs the rest, with the prefix `roslin-fw refused: `, and drops it. Outgoing traffic is not filtered. `roslin-fw boot --try SECONDS` loads the firewall as a trial, which is removed again after SECONDS unless `roslin-fw keep` keeps it.

Its state is in `$ROSLIN_FW_STATUS`, or `/run/roslin/firewall`, as one line: `on since DATE UTC; control shell PORTS`, the same marked as a trial, or `off: WHY`.

### The control socket

The manager listens on a Unix stream socket, `$ROSLIN_SERVICES_SOCK` or `/run/roslin/services/sock`, mode 0660, group desk (113). A client sends one line within 2 s. The manager answers, ends the answer with a line containing `.`, and closes the connection. An error is a line that starts `error `. Another user is answered `error not allowed`. Every request but `list`, `usage`, `reload`, `firewall`, `remote`, `reopen`, `open`, `close`, `release` and `log` is refused with the reason when the service's description was refused.

## The requests

### `list`

**Syntax**

`list`

**Answer**

A line for each service: `NAME STATE pid PID starts N quick N ports PORTS system|home`, then `boot` when the user has it start with the machine, `atstart=WORD`, `up SECONDS` while it runs, `refused: WHY` when its description was refused, and `status: TEXT` when it has said something. PORTS is `-` or `proto:port:scope` items, with `:own` for a port the program binds, separated by commas. WORD is `yes` or `no` by the user's choice, `always` or `connection` by its own rule, or `held` for a service in Home that the user has not allowed yet.

### `usage`

**Syntax**

`usage`

**Answer**

For each service, `NAME STATE memory KB limit KB cpu PERCENT processes N quick N`, then a line for each of its processes, `  PID KB PERCENT NAME`, beginning with two spaces.

**Use**

The Task Manager's services tree sends this once a second while its window is open.

### `reload`

**Syntax**

`reload`

**Answer**

`ok`, after every description has been read again.

### `start`

**Syntax**

`start NAME`, `stop NAME`, `restart NAME`

**Answer**

`ok`

**Use**

Start and restart also set the count of quick ends to 0. Starting a service in Home also allows it, as `allow` does. For a service whose rule is `start kept`, start and restart also do as `boot NAME on`, and stop as `boot NAME off`.

### `allow`

**Syntax**

`allow NAME`

**Answer**

`ok`

**Use**

Records the user's permission for a service in Home to start by its own rule, and follows that rule from then on. !Services sends this when a service is dropped on its window and copied.

### `boot`

**Syntax**

`boot NAME on|off`

**Answer**

`ok`

**Use**

Sets whether a service whose rule is `start asked` or `start kept` starts with the machine. It is the user's choice, and is kept.

### `log`

**Syntax**

`log NAME [LINES]`

**Answer**

The last LINES lines of its log, 20 by default.

### `ask`

**Syntax**

`ask NAME WORD`

**Answer**

`ok`

**Use**

WORD, 1 to 32 lower-case letters, is appended as a line to `data/Asked` in the service's state folder. !Services' Run now sends `ask NAME run`.

### `login`

**Syntax**

`login NAME`

**Answer**

`ok SECRET`, while the service runs and has sent a `LOGIN=`.

### `shell`

**Syntax**

`shell NAME`

**Answer**

`ok PORT NAME@127.0.0.1 COOKIE`, for a running service with `distribution loopback`.

### `firewall`

**Syntax**

`firewall`

**Answer**

`firewall on` or `firewall off`, `why TEXT` when off, a line `open PROTO PORT SCOPE WHO` for each open port (WHO is a service, or `-` for a port opened by hand), and a line `refused SRC PROTO PORT` for each of the last 50 refused packets.

### `remote`

**Syntax**

`remote`, `remote on`, `remote off`

**Answer**

Without a word, the state of the control shell (port 2222) as roslin-init last wrote it to `$ROSLIN_REMOTE_STATE`, or `/run/roslin/remote`:

| Line | Meaning |
|---|---|
| `state on\|off` | Whether the control shell runs |
| `keys built\|home\|none` | Whether the keys that may log in are the system's own, are those the user has let in, or are none |
| `why TEXT` | Why the last request was not done |
| `key TEXT` | A key that may log in or, while there is none, one that is offered, as `ssh-keygen -l` prints it |

With `on` or `off`, `ok` when the word has been passed to roslin-init, which does it. A system without a control shell answers with an error.

**Use**

`remote on` lets in the keys offered in `ROSLIN/authorized_keys` on the disc's EFI partition. The control shell stays off until a key has been let in, unless the system was built with keys of its own.

### `open`

**Syntax**

`open tcp|udp PORT network|anywhere`, `close tcp|udp PORT`

**Answer**

`ok`, or `ok not done: no firewall is loaded`; `close` of a port not opened by hand is an error.

**Use**

Opens or closes a port by hand.

### `reopen`

**Syntax**

`reopen`

**Answer**

`ok N of M port(s) opened again`

**Use**

Opens in the firewall again every port that should be open, after the firewall has been loaded afresh.

### `release`

**Syntax**

`release Disc.NAME`, `release Share.NAME`

**Answer**

`ok stopping NAME...` or `ok nothing writes it`

**Use**

Stops the services that write the disc or share, and does not start them on it again until it has gone, so that the disc can be ejected.

## The commands

### `*Services`

**Syntax**

`*Services`

**Use**

Lists the services (`list`). If the manager cannot be reached, the command reports "The service manager is not running".

**Related commands**

`*ServiceStart`, `*ServiceLog`

### `*ServiceStart`

**Syntax**

`*ServiceStart <name>`, `*ServiceStop <name>`, `*ServiceRestart <name>`

**Use**

Starts, stops or restarts a service. An error answer becomes a RISC OS error.

### `*ServiceLog`

**Syntax**

`*ServiceLog <name> [<lines>]`

**Use**

Prints the end of a service's log.

### `*Firewall`

**Syntax**

`*Firewall`

**Use**

Prints whether the firewall is on, its open ports and the packets refused recently.

### `*FirewallOpen`

**Syntax**

`*FirewallOpen tcp|udp <port> network|anywhere`, `*FirewallClose tcp|udp <port>`

**Use**

Opens or closes a port by hand.

### `*ServiceShell`

**Syntax**

`*ServiceShell <name>`

**Use**

An alias that !Erlang's `!Boot` sets. It opens an Erlang shell on a running service with `distribution loopback`.

## Application notes

### Command lines

| Command | Effect |
|---|---|
| `roslin-services serve` | Runs the manager |
| `roslin-services list`, `usage`, `reload`, `firewall`, `reopen` | Sends that request and prints the answer |
| `roslin-services remote`, with `on` or `off` | The same |
| `roslin-services start`, `stop`, `restart`, `allow`, `release`, `shell` or `login NAME`; `boot NAME on` or `off`; `log NAME [LINES]`; `ask NAME WORD`; `open PROTO PORT SCOPE`; `close PROTO PORT` | The same |
| `roslin-fw status`, `list` | The firewall's state and its sets |
| `roslin-fw open`, `close` | As the requests, without the manager |
| `ros firewall`, with `off`, `on`, `try [MIN]`, `keep`, `disable` or `enable` | The control shell's view |

The client exits with 0, with 1 when the answer is an error, and with 2 when the manager is not running or the command is not known.

### !Services

!Services is a Declaritive window of three panes, filled from the control socket once a second while it is open. *Services* lists the services with their state, how long they have run, their ports and what each last said, with Start, Stop, Restart and Run now, and the end of the chosen service's log. *Firewall* shows whether the firewall is on, the open ports with the service that owns each, a form to open and close a port by hand, and the packets refused recently. *Remote shell* says whether the control shell is on and lists its keys, with a button to turn it on, which asks first, and one to turn it off. A directory with a `!Service` in it, dropped on the icon or the window, is offered to be copied into `Home.Services`.

### The shipped services

Each is off until started.

| Service | Ports and folders | What it does |
|---|---|---|
| !Hello | TCP 8080, network | A Gleam web page that shows which machine it is on and how long it has been up |
| !Feeds | TCP 8090, machine; writes `Home.Feeds` | Fetches RSS and Atom feeds, and podcasts' newest episodes |
| !DropBox | TCP 8081, network; writes `Home.Inbox` | A page through which a phone or another computer sends files into `Home.Inbox` |
| !Backup | reads Home; writes `Disc.Backup` and `Share.Backup` | Timed, versioned copies of Home to the disc or share named Backup |
| !Livebook | TCP 8091 and 8092, machine, own; writes `Home.Notebooks` | Elixir's notebooks |
| !Chat | TCP 8087 and 8088, machine | A chat room, and its administration |
| !HelpView | TCP 8084, network; reads `Home.Documents.ROSLINLANG` and `Home.Documents.ROSLINSPEC` | The manuals as web pages, with one search |
| !Viewdata | TCP 8023 and 8024, network | A teletext board, by telnet and by browser |
| !Postbag | writes `Home.Choices.Postbag` and its cache | Fetches and sends mail while !Postbag is not running |

### A service in Erlang or Gleam

A Gleam service is the folder that `gleam export erlang-shipment` produces, run by `erl-shipment DIR [ARGS...]`. !Code has a template for one, whose `!Service` listens on TCP 8085 for this machine, and its Install as a service places the shipment and the `!Service` in `Home.Services.!Name`. Take a listening socket from descriptor 3 (in Erlang, `gen_tcp` with `{fd, 3}`), which the manager has bound.

The NIF `riscos_file`, linked into !Erlang's emulator, reads and writes a file's RISC OS attribute byte. `riscos_file:get_attr(Path)` returns `{ok, Byte}`, `none` or `{error, Why}`, and `riscos_file:set_attr(Path, Byte)` returns `ok` or `{error, Why}`.

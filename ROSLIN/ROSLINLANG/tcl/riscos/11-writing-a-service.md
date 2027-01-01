# Writing a service

A **service** is a program that ROSLIN's service manager, `roslin-services`, runs in the background, either from the start of the machine, when it is asked, or when a connection arrives. The manager starts it in its own cell, keeps its output as a log, and restarts it when it ends. The manager runs a Tcl script as a service with `!Tcl`'s `tclsh`. This chapter describes how a script becomes a service, what the manager provides, what Tcl can and cannot do with that, and how to install, start and watch it.

Tcl services work, but Gleam is the recommended language for services on ROSLIN, followed by Elixir. Both run on the BEAM, Erlang's virtual machine, which provides supervision and restarts within a service, so that a fault in one part is repaired without the whole program ending. See [Writing a service](../../gleam/riscos/03-writing-a-service.md) in the Gleam manual and [Writing a service](../../elixir/riscos/04-writing-a-service.md) in the Elixir manual.

No test suite runs a Tcl service yet. The services that the suites run are Python and Gleam ones. What this chapter says about the manager is what the manager does for every service. What it says about Tcl follows from Tcl's own commands, and the examples have not been run under the manager.

## What a service is

A service is a directory whose name starts with `!`, like an application, in one of two places:

| Place | Linux path | Contains |
|---|---|---|
| `System.Services` | `/roslin/Services` | The services that come with ROSLIN, such as `!Hello`, `!Backup` and `!Feeds` |
| `Home.Services` | `/home/Services` | Your own services |

The directory contains a text file named `!Service`, the **description**, and whatever else the service needs: its scripts, its packages, its settings. For a Tcl service:

```text
Home.Services.!Ticker.!Service
Home.Services.!Ticker.ticker/tcl
```

To Tcl, the same files are `/home/Services/!Ticker/!Service` and `/home/Services/!Ticker/ticker.tcl`. [Names, files and variables](03-names-files-variables.md) describes how the two kinds of name correspond.

The manager reads every description when it starts, and again when anything in either folder changes. A new service directory copied into `Home.Services` is detected immediately, but it does not start by its own `start` rule until you have allowed it, as [Installing it](#installing-it) describes. A description the manager cannot read is refused, with the line and the reason shown in `!Services` and in the service's log, and the service is not run. When both folders contain a service of the same name, the one in `System.Services` is used.

## The description

A description has one setting on each line, a name and its value. `|` starts a comment, as in RISC OS's own small files. The file may be saved with the file type Text.

```text
| !Ticker: counts the minutes it has run
run        tclsh ticker.tcl
```

| Setting | Values | Meaning |
|---|---|---|
| `run` | A command | The program and its arguments. Required |
| `start` | `boot` (the default), `desktop`, `asked`, `kept`, `connection` | When it runs: from the machine's start; the same as `boot`; only when started from `!Services` or `*ServiceStart`; the same, but with the machine too from then on, until it is stopped; when the first connection to one of its ports arrives |
| `restart` | `always` (the default), `failed`, `never` | When it is started again: whenever it ends; only when it ends with an error status or a signal; never |
| `stop` | `term` (the default), `int` | The signal that asks it to stop: `SIGTERM` or `SIGINT` |
| `stopwait` | Seconds, 1 to 600 | How long it has to stop before it is killed, 10 by default |
| `listen` | `tcp` or `udp`, a port, a scope, and for a Tcl service `own` | A port it listens on, one line for each. See [Its ports](#its-ports) |
| `ready` | `started` (the default), `notify` | When it counts as running: once started, or once it says `READY` |
| `startwait` | Seconds, 1 to 600 | How long a `ready notify` service has to say `READY`, 30 by default |
| `memory` | A size, such as `256M` or `1G`, at least `16M` | Its address-space limit, 512M by default |
| `files` | A number, 16 to 65536 | Its limit of open files, 1024 by default |
| `reads`, `writes` | A folder of Home, such as `Home.Documents` | A folder it may read, or read and write, one line for each |
| `environment` | `NAME=value`, with no spaces | A variable set in its environment, one line for each |
| `network` | `on`, `off` | Whether it can reach the network. Without the line, a service with a port of its `own` can, and one with no port cannot |
| `needs` | Another service's name, without its `!` | It is started only once that service is running, one line for each |

A setting the manager does not know is refused, with `no setting NAME`, so that a misspelt `listen` does not silently leave a port closed. Two further settings are not for Tcl services: `distribution` gives an Erlang service its own node, and `user desktop` is allowed only to the services in `System.Services`.

### The run line

The `run` line is split into words at spaces. There is no quoting, so no argument can contain a space. The first word is the program:

- a name with a `/` in it is a Linux path;
- otherwise, a file of that name in the service's directory, or a RISC OS path within it, such as `bin.start`;
- otherwise, one of the language commands, found in `/roslin/Apps`: `tclsh` runs `!Tcl/bin/tclsh`.

The program starts in the service's directory, so a script named on the line, such as `ticker.tcl`, is found there. Words after the script are its arguments, in `argv`:

```text
run        tclsh ticker.tcl
run        tclsh clock.tcl 8013
```

A service runs `tclsh`, which has no windows. `wish` is not one of the language commands, and a service cannot open windows. See [Where it runs](#where-it-runs).

## Where it runs

A service runs in a **cell**, which is a part of the system set aside for it alone.

- **Its own user.** Each service has its own Linux user, from 20000 to 29999, which is the same at every start. It cannot signal, trace or read another service, the desktop or your programs.
- **Its directory**, read-only. A service cannot change its own script.
- **Its state folder**, read-write: the place for its data. `HOME` and `SERVICE_STATE` both name it, and it is kept from one start to the next.
- **A `/tmp` of its own**, of 64 MB, which no other program sees.
- **No Home**, except the folders its `reads` and `writes` lines name, at their usual paths.
- **The system**, read-only, as every program sees it, including `/roslin/Apps` and so `!Tcl` and its library.
- **Not** `/state`, `/run`, `/sys`, `/boot`, `/root`, or the keyring's and installer's folders.
- **Its own processes** only. It is process 2 of its cell.
- **The network** only when it needs it. A service with a port of its `own` has the machine's network. One with no `listen` line has a network of its own that holds only 127.0.0.1, and cannot connect to another machine or to another program on this one. If it fetches from other machines, it needs the line `network on`. Inbound, a service is reached only on the ports its `listen` lines name.
- **No desktop.** A service is not a Wimp task and does not reach the desktop's window server. Tk, the declaritive package, and the `riscos` package's `*` commands, system variables and SWIs cannot be relied on in a service. The shell's `unknown` still sends a word Tcl does not know to the command line, so a misspelt command produces an error from there.

`tclsh` loads the `riscos` and `roshell` packages when it starts, in a service as anywhere else. The commands of Tcl itself, its files, channels, sockets, timers and `::tcl::unix_exec`, do not need the desktop.

## Its environment

The manager starts the program with this environment, and the `environment` lines' variables. A service does not receive the variables of a task window.

| Variable | Value |
|---|---|
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `HOME`, `SERVICE_STATE` | Its state folder |
| `SERVICE_NAME` | Its name, without the `!` |
| `SERVICE_DIR` | Its directory |
| `LANG` | `C.UTF-8` |
| `LISTEN_FDS` | The number of sockets the manager bound for it, when there are any |
| `LISTEN_PID` | `2`, its process number within the cell |
| `LISTEN_NAMES` | Those sockets, in order, as `tcp:8013:network` |
| `SERVICE_NOTIFY` | The file descriptor for `READY` and `STATUS=` |
| `SERVICE_HOME` | `/home`, when it has `reads` or `writes` lines |

```tcl
set state [expr {[info exists env(SERVICE_STATE)] ? $env(SERVICE_STATE) : "."}]
set name  [expr {[info exists env(SERVICE_NAME)] ? $env(SERVICE_NAME) : "ticker"}]
```

When the script is run by hand, outside the manager, these give `.` and a name chosen by the script.

## Saying it is ready

A service with `ready started` counts as running once it has started. A service with `ready notify` counts as running only when it writes `READY` on the descriptor whose number is in `SERVICE_NOTIFY`. Another service that `needs` it waits until then. A service that has not said `READY` within its `startwait` is stopped, and counted as a quick end.

Any service may also write `STATUS=` and a line of text on the same descriptor, at any time. The manager keeps the last one, up to 200 characters, and `!Services` shows it beside the service, in its Last said column.

The descriptor is the write end of a pipe that the manager opened before the program started, and the program inherits it. Tcl has no command that makes a channel from a descriptor the program inherited. `open` takes a file's name, and opening `/dev/fd/N` asks Linux to open the pipe again by name, which the service's user may not do, because the pipe belongs to root. A Tcl service therefore has two options:

- **Say nothing.** With `ready started`, the default, the service counts as running once it has started, and no `READY` is needed. It sends no `STATUS=` line, and `!Services` shows none.
- **Have a child write the line.** A program that Tcl starts inherits the descriptor, and `!Python3`'s `python3` can write a line to it. Start it with `::tcl::unix_exec`, Tcl's own `exec`, which runs the program directly:

```tcl
# Sends a line to the service manager: READY or STATUS=...
# Does nothing when the script is not run as a service.
proc notify {line} {
    if {![info exists ::env(SERVICE_NOTIFY)]} return
    ::tcl::unix_exec /roslin/Apps/!Python3/bin/python3 -c \
        {import os, sys; os.write(int(sys.argv[1]), sys.argv[2].encode() + b"\n")} \
        $::env(SERVICE_NOTIFY) $line
}

notify READY
notify "STATUS=serving 3 clients"
```

Each call starts a program, which takes a little time, so send `STATUS=` when something changes, or at most every few seconds. ROSLIN's `exec`, which runs `*` commands, is not the command to use here. See [Running other programs](#running-other-programs).

## A first service

`!Ticker` counts the minutes it has run, keeping the count in its state folder so that it continues from the same count after each start. Its script, `ticker.tcl`:

```tcl
# ticker.tcl: counts the minutes it has run, across its starts
set state [expr {[info exists env(SERVICE_STATE)] ? $env(SERVICE_STATE) : "."}]
set count [file join $state minutes]

proc notify {line} {
    if {![info exists ::env(SERVICE_NOTIFY)]} return
    ::tcl::unix_exec /roslin/Apps/!Python3/bin/python3 -c \
        {import os, sys; os.write(int(sys.argv[1]), sys.argv[2].encode() + b"\n")} \
        $::env(SERVICE_NOTIFY) $line
}

# Written beside the old file, then renamed over it, so that a stop in
# the middle of writing never leaves half a file.
proc save {file minutes} {
    writeFile $file.new $minutes
    file rename -force $file.new $file
}

set minutes 0
if {[file exists $count]} {
    set text [string trim [readFile $count]]
    if {[string is integer -strict $text]} { set minutes $text }
}

puts "ticker: started at $minutes minutes"
notify READY
while 1 {
    notify "STATUS=$minutes minutes counted"
    after 60000
    incr minutes
    save $count $minutes
}
```

Its description, `!Service`:

```text
| !Ticker: counts the minutes it has run
run        tclsh ticker.tcl
ready      notify
```

Without the `notify` procedure and the `ready notify` line, the same script is a service with `ready started` that sends no status. Run by hand in a task window, with `*Tcl ticker.tcl`, the script keeps its count in the current directory and sends nothing to the manager, because neither variable is set. Escape ends it.

## Its ports

For most services the manager opens each socket that a `listen` line names, binds it and listens on it, before the service starts, and passes it on as file descriptor 3, 4 and so on. Tcl cannot use such a socket because, as with the pipe above, it has no command that makes a channel from an inherited descriptor, and a listening socket cannot be opened by name. A Tcl service binds its own port instead, with [socket](../library/07-channels.md#socket) `-server`, and declares this in its description:

```text
listen     tcp 8013 machine own
```

With `own`, the manager binds nothing and hands nothing over, and `LISTEN_FDS` is not set. Only a `machine` port can be the program's own, so the script must listen on `127.0.0.1`, and only programs on this machine can reach it:

```tcl
set server [socket -server answer -myaddr 127.0.0.1 -reuseaddr 1 8013]
```

Without `-myaddr`, Tcl listens on every address. When the service says `READY`, the manager checks that each port it calls its own is listened on by the service's own user, on loopback only, and stops a service that listens anywhere else, with `is listened on beyond this machine` in its log. A `ready started` service is not checked, so `-myaddr 127.0.0.1` matters more there.

| Scope | Bound on | Who can reach it | For a Tcl service |
|---|---|---|---|
| `machine` | 127.0.0.1, IPv4 | Programs on this machine | With `own` |
| `network` | Every address, IPv4 and IPv6 | This machine and the local network | Not possible: the socket is the manager's |
| `anywhere` | Every address, IPv4 and IPv6 | Any machine that can reach this one | Not possible: the socket is the manager's |

A `network` or `anywhere` port is opened in ROSLIN's firewall while its service is wanted. A Tcl service cannot have one, and a port it binds itself is not opened in the firewall, so other machines cannot reach a Tcl service. A service that must answer the local network must be written in a language that can use the manager's socket, such as Python, whose `socket.socket(fileno=3)` does so, or Erlang.

`start connection` needs a socket the manager has bound, to wait on, so it is not possible for a Tcl service either.

Connections are accepted only while Tcl is in its [event loop](../language/12-events.md), so a service that listens ends its script with `vwait forever`.

## A service that listens

`!Clock` answers each connection on port 8013, from programs on this machine, with the time, and closes it. Its script, `clock.tcl`:

```tcl
# clock.tcl: the time, on port 8013, for programs on this machine
set port [expr {$argc > 0 ? [lindex $argv 0] : 8013}]

proc notify {line} {
    if {![info exists ::env(SERVICE_NOTIFY)]} return
    ::tcl::unix_exec /roslin/Apps/!Python3/bin/python3 -c \
        {import os, sys; os.write(int(sys.argv[1]), sys.argv[2].encode() + b"\n")} \
        $::env(SERVICE_NOTIFY) $line
}

proc answer {chan addr port} {
    if {[catch {
        puts $chan [clock format [clock seconds] -format {%Y-%m-%dT%H:%M:%S%z}]
    } message]} {
        puts stderr "clock: $addr: $message"
    }
    close $chan
}

set server [socket -server answer -myaddr 127.0.0.1 -reuseaddr 1 $port]
puts "clock: answering on $port"
notify READY
notify "STATUS=answering on $port"
vwait forever
```

Its description, `!Service`:

```text
| !Clock: the time, on port 8013, for programs on this machine
run        tclsh clock.tcl 8013
start      asked
listen     tcp 8013 machine own
ready      notify
memory     128M
```

An error in `answer` that the script does not catch is a [background error](../language/09-errors.md#background-errors). Tcl writes it to standard error, which is the log, and the service continues. An error in the script's main body ends `tclsh`, and the manager starts it again.

## Files it may read and write

A service can write to its own state folder, `SERVICE_STATE`, and its own `/tmp`. It can read its own directory, `SERVICE_DIR`, and the system. Nothing else on the machine is accessible to it, and nothing in Home unless the description names it.

A `reads` line shows the service one folder of Home, read-only, and a `writes` line shows it one folder that it may read and write. Each folder is at its usual path, under `SERVICE_HOME`:

```text
reads      Home.Documents
writes     Home.Inbox
```

```tcl
set home $env(SERVICE_HOME)                            ;# /home
set notes [readFile [file join $home Documents notes.txt]]
writeFile [file join $home Inbox summary.txt] [string range $notes 0 199]
```

A folder named by `writes` is created if it does not exist. What the service creates in it belongs to Home's owner, so that the desktop can use it, although to the service it appears to be its own. A folder named by `reads` that does not exist is not shown to the service, and this is recorded in its log. A name that leads out of Home, through a link, is refused, and the service is not started.

## Its log

Everything the service writes to standard output and standard error is sent to the manager, which writes each line, with the time, to the service's log. The log keeps the last 1 MB and one older 1 MB file. The manager adds its own lines, each starting `[roslin-services]`: started, ready, ended with a status, started again after a wait, marked failed.

```text
2026-11-22 10:15:02 [roslin-services] started, process 4711, user 20003
2026-11-22 10:15:02 ticker: started at 41 minutes
2026-11-22 10:15:03 [roslin-services] ready
```

Tcl writes standard output a line at a time, and standard error immediately, so each line that `puts` writes reaches the log as it is written. A script that sets `stdout` to `-buffering full` for speed must `flush stdout` after each line that matters. An error that ends the script is written to standard error, with its stack trace, and so reaches the log.

The manager adds the time, so the script does not need to. Write a line for each event worth knowing about, and nothing for each request, so that the log stays readable.

The log belongs to root, in the manager's state folder (`/home/.roslin/services/NAME` on a machine), outside the service's cell. A service cannot read or change its own log.

## Being started again

A service that ends is started again according to its `restart` rule. A run of less than ten seconds is a **quick end**, and successive quick ends are followed by a growing wait before the next start:

| Quick ends in a row | Wait before the next start |
|---|---|
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 to 9 | 60 s |
| 10 | Not started: the service is marked failed |

A run that lasts longer than ten seconds resets the count. A failed service is shown in red in `!Services`, with the last lines of its log, and is not started again until you start it.

An error that ends the script therefore does not end the service. `tclsh` ends with status 1 and the error in the log, and the manager starts it again. A service that fails on every start, because of a mistake in its script or its settings, is marked failed after ten attempts.

## Being stopped

`*ServiceStop`, `!Services` and the machine's shutdown stop a service by sending it `SIGTERM`, or `SIGINT` with `stop int`. If the service has not ended within its `stopwait`, its whole process group is killed.

Tcl has no command to handle a signal, so `tclsh` ends immediately on either one, without running any more of the script. A Tcl service must therefore be written so that stopping it at any moment loses nothing. It writes each file whole, to a new name, and renames it over the old one, as `!Ticker`'s `save` does. A file written that way is either the old one or the new one, never half of each.

## Memory

The `memory` setting is a limit on the program's address space. It does not limit its resident memory. `tclsh` is a small program, and 128M is enough for most Tcl services. Beyond the limit, Tcl cannot allocate memory and ends. The limit applies to each process of the service separately, so a program the service starts, such as the `python3` of `notify`, has its own limit.

The Task Manager shows each service's resident memory against its limit.

## Running other programs

ROSLIN's `exec` runs `*` commands, which need the desktop, and Linux programs on `PATH`. In a service, run Linux programs with [::tcl::unix_exec](../library/10-processes.md#tclunix_exec), Tcl's own `exec`, which starts each program directly, or with `open |`. They run in the service's cell, as its user, with its limits.

ROSLIN has no Linux shell, `/bin/sh`, so a command line that needs one cannot be run. For example, `::tcl::unix_exec sh -c {...}` fails with `couldn't execute "sh": no such file or directory`, and so does a shell script. Give the program and its arguments as words:

```tcl
set changes [::tcl::unix_exec git -C $env(SERVICE_STATE)/repo status --short]
```

## Asking a service to do something

`roslin-services ask NAME WORD`, typed in a task window, writes `WORD`, a word in lower case, on a line of a file named `Asked` in the service's state folder. The Run now button in `!Services` does the same with the word `run`. A service that looks for that file from time to time can act on it and remove it:

```tcl
proc check_asked {} {
    set file [file join $::state Asked]
    if {![file exists $file]} { return {} }
    set words [readFile $file]
    file delete $file
    return $words
}

proc look {} {
    if {"run" in [check_asked]} { run_now }
    after 5000 look
}
look
```

## Installing it

1. Create a directory for the work, such as `Home.projects.tcl.ticker`, and save `ticker.tcl` and `!Service` in it.
2. Try the script by hand in a task window there, with `*Tcl ticker.tcl`.
3. Create `Home.Services.!Ticker`, and copy `!Service` and `ticker.tcl` into it. The manager detects it immediately. Alternatively, drop the service directory on the `!Services` window and click Copy, which copies it into `Home.Services` and allows it.
4. Type `*ServiceStart Ticker`, or click Start in `!Services`. This starts the service and allows it, so that from then on it also starts by its own `start` rule. A service allowed by Copy that has `start boot`, the default, starts immediately.
5. `*ServiceLog Ticker` shows `ticker: started at 0 minutes`.

To change a service, change its files in `Home.Services`. A changed description is read immediately, and a change to its settings stops the service. It waits until you start it again, because you allowed the old description and not the new one. A changed script is used at the service's next start, and `*ServiceRestart Ticker` restarts it now. To remove a service, stop it and delete its directory. Its state folder is kept.

## Starting and watching it

| Command | Effect |
|---|---|
| `*Services` | Lists the services, their states and their ports |
| `*ServiceStart NAME` | Starts a service |
| `*ServiceStop NAME` | Stops it, and it is not started again until asked |
| `*ServiceRestart NAME` | Stops it and starts it again |
| `*ServiceLog NAME [LINES]` | Prints the last lines of its log, 20 by default |

At Tcl's prompt, these are typed unchanged, like any `*` command. The name is that of the directory, without its `!`. A service is in one of these states:

| State | Meaning |
|---|---|
| `running` | Started, and ready if its `ready` is `notify` |
| `starting` | Started, and not yet ready |
| `waiting` | Due to start: after a quick end, or until what it `needs` is running |
| `restarting` | Asked to restart, and not yet ended |
| `stopped` | Not running, and not to be started until asked |
| `failed` | Ended quickly ten times in a row, or could not be started |
| `refused` | Its description could not be read |

`!Services` does the same from the desktop. Its window lists each service with its state, how long it has run, its ports and who may reach them, and its last `STATUS=` line. Clicking a service's row shows the last lines of its log below, with new lines added as they arrive, and the buttons Start, Stop, Restart and Run now act on the selected service. The Task Manager shows each service's memory and processor time, and its processes beneath it.

## Common errors

| What is seen | Why | What to do |
|---|---|---|
| `refused: line 2: no setting colour` | A setting the manager does not know, often a misspelling | Correct the line. The line number counts comments and blank lines |
| `refused: no run line` | The description has no `run` line | Add one |
| `refused: line 3: only a machine port may be the program's own (listen tcp PORT machine own)` | `listen ... network own` or `anywhere own` | A Tcl service can listen on a `machine` port only |
| `refused: start connection needs a listen line` | `start connection` with no port to wait on | A Tcl service cannot be started by a connection; choose another `start` |
| `couldn't open socket: address already in use` | Another service or program is using the port | Choose another port, or stop the other program |
| `tcp 8013 is listened on beyond this machine` | The script listens on every address | Give `socket -server` the option `-myaddr 127.0.0.1` |
| `tcp 8013 (its own) is not listened on at its READY` | The script said `READY` before it opened its port, or opened another | Open the port first, and check its number |
| Nothing from the script in the log | Its `stdout` was set to `-buffering full` | `flush stdout` after each line, or set `-buffering line` again |
| `not ready in 30 s` | A `ready notify` service that did not say `READY` | Call `notify READY`, or use `ready started` |
| `ended quickly ten times in a row: failed, and not started again until asked` | The script ends at every start | Read the error above it in the log, correct the script, and start it |
| `couldn't open "...": read-only file system` | The script writes to its own directory | Write to `SERVICE_STATE` instead |
| `couldn't open "...": no such file or directory` for a file of Home | The folder is not named by a `reads` or `writes` line | Add the line |
| `can't read "env(SERVICE_STATE)": no such element in array` | The script, run by hand, expects the manager's variables | Test with `info exists`, as the examples do |
| `couldn't execute "sh": no such file or directory` | A shell command line | Run the program directly with `::tcl::unix_exec` |
| `waits for Notes (there is no such service)` | A `needs` line names a service that is not installed | Install it, or correct the name |

## See also

- [Channels](../library/07-channels.md)
- [The event loop](../language/12-events.md)
- [Processes and the environment](../library/10-processes.md)
- [Files and directories](../library/06-files.md)

# Writing a service

A **service** is a program that ROSLIN's service manager, `roslin-services`, runs in the background, either from the start of the machine, when it is asked, or when a connection arrives. The manager starts it in its own cell, gives it the network ports named in its description, keeps its output as a log, and restarts it when it ends. Any program can be a service, and a Python program is one of the simplest kinds, needing only a script and a description of a few lines. This chapter describes how a Python program becomes a service, what the manager provides, and how to install, start and watch it.

Python services work, but Gleam is the recommended language for services on ROSLIN, followed by Elixir. Both run on the BEAM, Erlang's virtual machine, which gives a service its own internal supervision and restarts, so that a fault in one part is repaired without the whole program ending. See [Writing a service](../../gleam/riscos/03-writing-a-service.md) in the Gleam manual and [Writing a service](../../elixir/riscos/04-writing-a-service.md) in the Elixir manual.

## What a service is

A service is a directory whose name starts with `!`, like an application, in one of two places:

| Place | Linux path | Contains |
|---|---|---|
| `System.Services` | `/roslin/Services` | The services that come with ROSLIN, such as `!Hello`, `!Backup` and `!Feeds` |
| `Home.Services` | `/home/Services` | Your own services |

The directory contains a text file named `!Service`, the **description**, and whatever else the service needs, such as its scripts, modules and settings. For a Python service:

```
Home.Services.!Ticker.!Service
Home.Services.!Ticker.ticker/py
```

To Python, the same files are `/home/Services/!Ticker/!Service` and `/home/Services/!Ticker/ticker.py`. [File names and file types](02-file-names-and-types.md) describes how the two kinds of name correspond.

The manager reads every description when it starts, and again when anything in either folder changes. A new service directory copied into `Home.Services` is noticed immediately, but it does not start by its own `start` rule until you have allowed it, as [Installing it](#installing-it) describes. A description the manager cannot read is refused, with the line and the reason shown in `!Services` and in the service's log, and the service is not run. When both folders contain a service of the same name, the one in `System.Services` is used.

## The description

A description has one setting on each line, a name and its value. `|` starts a comment, as in RISC OS's own small files. The file may be saved with the file type Text.

```
| !Ticker: counts the minutes it has run
run        python3 -u ticker.py
ready      notify
```

| Setting | Values | Meaning |
|---|---|---|
| `run` | A command | The program and its arguments. Required |
| `start` | `boot` (the default), `desktop`, `asked`, `kept`, `connection` | When it runs: from the machine's start; the same as `boot`; only when started from `!Services` or `*ServiceStart`; the same, but with the machine too from then on, until it is stopped; when the first connection to one of its ports arrives |
| `restart` | `always` (the default), `failed`, `never` | When it is started again: whenever it ends; only when it ends with an error status or a signal; never |
| `stop` | `term` (the default), `int` | The signal that asks it to stop: `SIGTERM` or `SIGINT` |
| `stopwait` | Seconds, 1 to 600 | How long it has to stop before it is killed; 10 by default |
| `listen` | `tcp` or `udp`, a port, a scope | A port it is given; one line for each. The scope is `machine`, `network` or `anywhere` |
| `ready` | `started` (the default), `notify` | When it counts as running: once started, or once it says `READY` |
| `startwait` | Seconds, 1 to 600 | How long a `ready notify` service has to say `READY`; 30 by default |
| `memory` | A size, such as `256M` or `1G`, at least `16M` | Its address-space limit; 512M by default |
| `files` | A number, 16 to 65536 | Its limit of open files; 1024 by default |
| `reads`, `writes` | A folder of Home, such as `Home.Documents` | A folder it may read, or read and write; one line for each |
| `environment` | `NAME=value`, with no spaces | A variable set in its environment; one line for each |
| `network` | `on`, `off` | Whether it can reach the network. Without the line, it can if one of its ports has the scope `network` or `anywhere` or is its `own`, and cannot otherwise |
| `needs` | Another service's name, without its `!` | It is started only once that one is running; one line for each |

A setting that the manager does not recognise is refused, with `no setting NAME`, so that a misspelt `listen` does not silently leave a port closed. Two further settings are not for Python services: `distribution` gives an Erlang service its own node, and `user desktop` is allowed only for the services in `System.Services`.

### The run line

The `run` line is split into words at spaces. There is no quoting, so no argument can contain a space. The first word is the program:

- a name with a `/` in it is a Linux path;
- otherwise, a file of that name in the service's directory, or a RISC OS path within it, such as `bin.start`;
- otherwise, one of the language commands, found in `/roslin/Apps`: `python3` and `python` both run `!Python3/bin/python3`.

The program starts in the service's directory, so a script named on the line, such as `ticker.py`, is found there. These are all valid `run` lines for a Python service:

```
run        python3 -u ticker.py
run        python3 clock.py 8013
run        python3 -m notes
```

The first runs a script with its output unbuffered, so that each line reaches the log as it is printed. The second passes the script an argument, which it finds in `sys.argv[1]`. The third runs the module or package `notes` from the service's directory. A `-c` program must have no spaces in it, which makes it of little use here.

## Where it runs

A service runs in a **cell**: a part of the system arranged for it alone.

- **Its own user.** Each service has its own Linux user, numbered from 20000 to 29999, which is the same at every start. It cannot signal, trace or read another service, the desktop or your programs.
- **Its directory**, read-only. A service cannot change its own program, and Python cannot write `__pycache__` files for the modules it imports from there. It runs without them.
- **Its state folder**, read-write, which is the place for its data and its caches. `HOME` and `SERVICE_STATE` both name it, and it is kept from one start to the next.
- **A `/tmp` of its own**, of 64 MB, which no other program sees.
- **No Home**, except the folders its `reads` and `writes` lines name, at their usual paths.
- **The system**, read-only, as every program sees it, including `/roslin/Apps` and so `!Python3` and its standard library.
- **Not** `/state`, `/run`, `/sys`, `/boot`, `/root`, or the keyring's and installer's folders.
- **Its own processes** only. It is process 2 of its cell.
- **The network** only when it needs it. A service whose ports are all on the scope `machine`, or that has none, has a network of its own that holds only 127.0.0.1, and cannot connect to another machine or to another program on this one. The ports the manager passes to it work all the same. A service that fetches from other machines needs the line `network on`. Inbound, a service is reached only on the ports its `listen` lines name.
- **No desktop.** A service is not a Wimp task and does not reach the desktop's window server, so `tkinter`, `gamepane` and `*` commands cannot be used in it.

## Its environment

The manager starts the program with this environment, together with the variables from the `environment` lines. A service does not receive the variables of a task window, such as `TERM` or `ROSLIN_TASKWINDOW`.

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

```python
import os

state = os.environ.get("SERVICE_STATE", ".")      # "." when run by hand
name = os.environ.get("SERVICE_NAME", "ticker")
```

A program that reads its settings from the environment can be given them by the description, as `environment TICKER_EVERY=60`, and read them with `int(os.environ.get("TICKER_EVERY", "60"))`.

## Saying it is ready

A service with `ready started` counts as running once it has started. A service with `ready notify` counts as running only when it writes `READY` on the descriptor whose number is in `SERVICE_NOTIFY`. Another service that `needs` it waits until then. A service that has not written `READY` within its `startwait` is stopped, and counted as a quick end.

Any service may also write `STATUS=` and a line of text on the same descriptor, at any time. The manager keeps the last one, up to 200 characters, and `!Services` shows it beside the service, in its Last said column.

The descriptor is the write end of a pipe that is already open, so Python writes to it with `os.write`. Each message is one line, ended by a newline:

```python
import os

def notify(line):
    """Sends a line to the service manager: "READY" or "STATUS=...".
    Does nothing when the program is not run as a service."""
    fd = os.environ.get("SERVICE_NOTIFY")
    if fd:
        os.write(int(fd), (line + "\n").encode())

notify("READY")
notify("STATUS=serving 3 clients")
```

The number in `SERVICE_NOTIFY` is the first descriptor after the sockets, which is 3 for a service with no `listen` lines and 4 for one with one socket. Always take it from the variable.

## A first service

`!Ticker` counts the minutes it has run, keeping the count in its state folder so that it continues from the same count after each start. It writes `READY` once it has read its count, sends a `STATUS=` line each minute, and ends tidily when it is asked to stop. Its script, `ticker.py`:

```python
# ticker.py: counts the minutes it has run, across its starts
import os, signal, sys, time

STATE = os.environ.get("SERVICE_STATE", ".")
COUNT = os.path.join(STATE, "minutes")

def notify(line):
    fd = os.environ.get("SERVICE_NOTIFY")
    if fd:
        os.write(int(fd), (line + "\n").encode())

def save(minutes):
    # written beside the old file, then renamed over it, so that a stop
    # in the middle of writing never leaves half a file
    with open(COUNT + ".new", "w") as f:
        f.write(str(minutes))
    os.replace(COUNT + ".new", COUNT)

def stop(signum, frame):
    print("ticker: asked to stop at", minutes, "minutes")
    sys.exit(0)

try:
    with open(COUNT) as f:
        minutes = int(f.read())
except (OSError, ValueError):
    minutes = 0

signal.signal(signal.SIGTERM, stop)
print("ticker: started at", minutes, "minutes")
notify("READY")
while True:
    notify(f"STATUS={minutes} minutes counted")
    time.sleep(60)
    minutes += 1
    save(minutes)
```

Its description, `!Service`:

```
| !Ticker: counts the minutes it has run
run        python3 -u ticker.py
ready      notify
```

Run by hand in a task window, with `*Python3 ticker.py`, the same script keeps its count in the current directory and sends nothing to the manager, because neither variable is set. Escape ends it.

## Its ports

The manager opens each socket that a `listen` line names, binds it and listens on it, before the service starts. The service receives them as file descriptors 3, 4 and so on, in the order of the lines. This is how systemd passes sockets, and the variables have systemd's names.

| Scope | Bound on | Who can reach it |
|---|---|---|
| `machine` | 127.0.0.1, IPv4 | Programs on this machine |
| `network` | Every address, IPv4 and IPv6 | This machine and the local network |
| `anywhere` | Every address, IPv4 and IPv6 | Any machine that can reach this one |

A `network` or `anywhere` port is opened in ROSLIN's firewall while the service is wanted, and closed when it is not. Because the manager keeps the sockets open while the service is restarted, a connection that arrives in the meantime waits instead of being refused.

`socket.socket(fileno=3)` creates a Python socket from the descriptor, taking its family and type from the socket itself. A `network` or `anywhere` socket is an IPv6 socket that also accepts IPv4, so the address that `accept()` returns for an IPv4 client is written in IPv6 form, as `::ffff:192.0.2.20`. Run by hand, outside the manager, the program can open its own port instead:

```python
import os, socket

def listener(port):
    """The socket the service manager handed over, or, run by hand,
    the port on this machine only."""
    if os.environ.get("LISTEN_FDS"):
        return socket.socket(fileno=3)
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", port))
    s.listen(16)
    return s
```

The socket is already listening, so the service calls `accept()` on it and must not call `bind()` or `listen()` again. A `udp` socket is obtained in the same way, and read with `recvfrom()`.

A service with several `listen` lines finds which descriptor is which from `LISTEN_NAMES`:

```python
import os, socket

names = os.environ.get("LISTEN_NAMES", "").split(",")
sockets = {n: socket.socket(fileno=3 + i) for i, n in enumerate(names) if n}
web = sockets["tcp:8080:machine"]
```

A service that must bind its port itself, because a library it uses insists on doing so, may specify `listen tcp PORT machine own`. The manager then binds nothing, and when the service writes `READY` it checks that the port is listened on by the service's own user, on loopback only. The program must therefore bind `127.0.0.1`, and a `ready notify` service that binds every address is stopped at its `READY`. Only a `machine` port can be the program's own.

With `start connection`, the manager listens with no service running, and starts the service when the first connection arrives, passing it the socket with the connection waiting. The program is the same as for any other start.

## A service that listens

`!Clock` answers each connection on port 8013 with the time, and closes it. Each connection is answered in its own thread, so that a slow client does not hold up the others. Its script, `clock.py`:

```python
# clock.py: the time, to anyone on the local network who asks
import datetime, os, socket, threading

PORT = 8013

def listener(port):
    if os.environ.get("LISTEN_FDS"):
        return socket.socket(fileno=3)
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", port))
    s.listen(16)
    return s

def answer(conn):
    with conn:
        conn.settimeout(10)
        now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        conn.sendall((now + "\r\n").encode())

def main():
    s = listener(PORT)
    fd = os.environ.get("SERVICE_NOTIFY")
    if fd:
        os.write(int(fd), f"STATUS=answering on {PORT}\n".encode())
    print("clock: answering on", PORT)
    while True:
        try:
            conn, addr = s.accept()
        except OSError as e:
            print("clock: accept failed:", e)
            continue
        threading.Thread(target=answer, args=(conn,), daemon=True).start()

main()
```

Its description, `!Service`:

```
| !Clock: the time, on port 8013, for the local network
run        python3 -u clock.py
start      asked
listen     tcp 8013 network
memory     256M
```

An exception in `answer` ends that thread only, with its traceback in the log. An exception in `main` ends the program, and the manager starts it again.

## Files it may read and write

A service can write to its own state folder, `SERVICE_STATE`, and its own `/tmp`. It can read its own directory, `SERVICE_DIR`, and the system. Nothing else on the machine is accessible to it, and nothing in Home unless the description names it.

A `reads` line shows the service one folder of Home, read-only, and a `writes` line shows it one folder that it may read and write. Each folder is at its usual path, under `SERVICE_HOME`:

```
reads      Home.Documents
writes     Home.Inbox
```

```python
import os

home = os.environ["SERVICE_HOME"]                      # /home
notes = os.path.join(home, "Documents", "notes.txt")
with open(os.path.join(home, "Inbox", "summary.txt"), "w") as f:
    f.write(open(notes).read()[:200])
```

A folder named by `writes` is created if it does not exist. Whatever the service creates in it belongs to Home's owner, so that the desktop can use it, although to the service it appears to be its own. A folder named by `reads` that does not exist is not shown to the service, and its log records this. A name that leads out of Home, through a link, is refused, and so is one of the system's own folders at the top of Home, such as `.roslin` and `.ssh`. The service is then not started.

## Its log

Everything the service writes to standard output and standard error is sent to the manager, which writes each line, with the time, to the service's log. The log keeps the last 1 MB and one older 1 MB file. The manager adds its own lines, each starting `[roslin-services]`: started, ready, ended with a status, started again after a wait, marked failed.

```
2026-11-22 10:15:02 [roslin-services] started, process 4711, user 20003
2026-11-22 10:15:02 ticker: started at 41 minutes
2026-11-22 10:15:02 [roslin-services] ready
```

Python buffers standard output when it is not a terminal, so `print()` output reaches the log only when the buffer fills. Run the script with `python3 -u`, or give `print()` the argument `flush=True`, or set `environment PYTHONUNBUFFERED=1`. Standard error is written a line at a time, so tracebacks always reach the log. The `logging` module writes to standard error by default:

```python
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logging.info("ticker: started")
```

The manager adds the time, so the format does not need to include it. Write a line for each event worth knowing about, and nothing for each request, so that the log stays readable.

The log belongs to root, and is in the manager's state folder (`/home/.roslin/services/NAME` on a machine), outside the service's cell. A service cannot read or change its own log.

## Being started again

A service that ends is started again according to its `restart` rule. A run of less than ten seconds is a **quick end**, and after several quick ends in a row the service is started again after an increasing wait:

| Quick ends in a row | Wait before the next start |
|---|---|
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 to 9 | 60 s |
| 10 | Not started: the service is marked failed |

A service with `start connection` does not wait. Its ports stay open, and the next connection starts it again.

A run that lasts ten seconds or more resets the count to zero. A failed service is shown in red in `!Services`, with the last lines of its log, and is not started again until you start it.

An uncaught exception is therefore not the end of a service. The program ends with status 1 and its traceback in the log, and the manager starts it again. A service that fails on every start, because of a mistake in its script or its settings, is marked failed after ten tries.

## Being stopped

`*ServiceStop`, `!Services` and the machine's shutdown stop a service by sending it `SIGTERM`, or `SIGINT` with `stop int`. If the service has not ended within its `stopwait`, its whole process group is killed.

Python's default response to `SIGTERM` is to end immediately, without running `finally` clauses, `with` blocks' exits or `atexit` functions. A service with work to finish sets a handler that raises `SystemExit`, as `!Ticker` does, so that the program unwinds as it does at its normal end:

```python
import signal, sys

def stop(signum, frame):
    sys.exit(0)

signal.signal(signal.SIGTERM, stop)
```

With `stop int`, the signal is `SIGINT`, which Python raises as `KeyboardInterrupt` without a handler. The handler runs in the main thread only, so a program whose work is in other threads must tell them to end. [Signals](03-environment-and-processes.md#signals) describes Python's signal handling on ROSLIN.

## Memory

The `memory` setting is a limit on the program's address space. It does not limit its resident memory. The default of 512M is enough for most services, and 256M for a small one. Each thread reserves about 8 MB of address space for its stack, so a service that keeps many threads needs more. Beyond the limit, Python raises `MemoryError`. The limit applies to each process of the service separately, so a program that the service starts has its own limit.

The Task Manager shows each service's resident memory against its limit.

## Running other programs

A service can run other Linux programs with `subprocess`, as any Python program can. They run in its cell, as its user, with its limits. The SDK's programs, such as `git`, are found by name, if the SDK is installed:

| Call | Result |
|---|---|
| `subprocess.run(["git", "status"])` | Works: the program is run directly |
| `subprocess.run("git status", shell=True)` | Works, through the shell |
| `os.system("git status")`, `os.popen("git status")` | Work, through the shell |

A list is safer than a command line, because no shell interprets the names in it. Another Python program is run with `sys.executable`, which is `!Python3`'s `python3`. A service cannot run `*` commands, as [Running other programs](03-environment-and-processes.md#running-other-programs) explains.

## Asking a service to do something

`roslin-services ask NAME WORD`, typed in a task window, writes `WORD`, a word in lower case, on a line of a file named `Asked` in the service's state folder. The Run now button in `!Services` does the same with the word `run`. A service that looks for that file from time to time can act on it and remove it:

```python
import os

def check_asked():
    path = os.path.join(os.environ.get("SERVICE_STATE", "."), "Asked")
    try:
        with open(path) as f:
            words = f.read().split()
    except OSError:
        return []
    os.remove(path)
    return words

if "run" in check_asked():
    run_now()
```

## Installing it

1. Make a directory for the work, such as `Home.projects.python.ticker`, and save `ticker.py` and `!Service` in it.
2. Try the script by hand in a task window there, with `*Python3 ticker.py`. A service that listens answers on 127.0.0.1 only when run by hand.
3. Make `Home.Services.!Ticker`, and copy `!Service` and `ticker.py` into it. The manager notices it immediately. Alternatively, drop the service directory on the `!Services` window and click Copy, which copies it into `Home.Services` and allows it.
4. Type `*ServiceStart Ticker`, or click Start in `!Services`. This starts the service and allows it, so that from then on it also starts by its own `start` rule. A service allowed by Copy that has `start boot`, the default, starts immediately.
5. `*ServiceLog Ticker` shows `ticker: started at 0 minutes`.

To change a service, change its files in `Home.Services`. A changed description is read immediately, and a change to its settings stops the service. It waits until you start it again, because you allowed the old description and not the new one. A changed script is used at the service's next start, and `*ServiceRestart Ticker` restarts it now. To remove a service, stop it and delete its directory. Its state folder is kept.

## Starting and watching it

| Command | Does |
|---|---|
| `*Services` | Lists the services, their states and their ports |
| `*ServiceStart NAME` | Starts a service |
| `*ServiceStop NAME` | Stops it; it is not started again until asked |
| `*ServiceRestart NAME` | Stops it and starts it again |
| `*ServiceLog NAME [LINES]` | Prints the last lines of its log, 20 by default |

The name is the directory's, without its `!`. A service is in one of these states:

| State | Meaning |
|---|---|
| `running` | Started, and ready if its `ready` is `notify` |
| `starting` | Started, and not yet ready |
| `listening` | A `start connection` service, waiting for its first connection |
| `waiting` | Due to start: after a quick end, or until what it `needs` is running |
| `restarting` | Asked to restart, and not yet ended |
| `stopped` | Not running, and not to be started until asked |
| `failed` | Ended quickly ten times in a row, or could not be started |
| `refused` | Its description could not be read |

`!Services` provides the same functions from the desktop. Its window lists each service with its state, how long it has run, its ports and who may reach them, and its last `STATUS=` line. Clicking on a service's row shows the last lines of its log below, updated as new lines arrive, and the buttons Start, Stop, Restart and Run now act on the selected service. Its icon bar menu opens the firewall's pane, which lists the ports open to other machines. The Task Manager shows each service's memory and processor time, and its processes beneath it.

## Common errors

| What is seen | Why | What to do |
|---|---|---|
| `refused: line 2: no setting colour` | A setting that the manager does not recognise, often a misspelling | Correct the line. The line number counts comments and blank lines |
| `refused: no run line` | The description has no `run` line | Add one |
| `refused: start connection needs a listen line` | `start connection` with no port to wait on | Add a `listen` line, or choose another `start` |
| `not started:` with a port and Linux's reason that the address is in use | Another service or program has the port | Choose another port, or stop the other program |
| `OSError: [Errno 9] Bad file descriptor` from `socket.socket(fileno=3)` | The program was run with no socket handed over: by hand, or with no `listen` line | Test `LISTEN_FDS` before using descriptor 3 |
| `OSError: [Errno 88] Socket operation on non-socket` | Descriptor 3 is the pipe of `SERVICE_NOTIFY`, because the description has no `listen` line | Add the `listen` line |
| Nothing from the program in the log | Standard output is buffered | Use `python3 -u`, `flush=True` or `PYTHONUNBUFFERED=1` |
| `not ready in 30 s` | A `ready notify` service that did not write `READY` | Write `READY` and a newline to `SERVICE_NOTIFY`, or use `ready started` |
| `ended quickly ten times in a row: failed, and not started again until asked` | The program ends at every start | Read the traceback above it in the log, correct the script, and start it |
| `OSError: [Errno 30] Read-only file system` | The program writes to its own directory | Write to `SERVICE_STATE` instead |
| `FileNotFoundError` for a file of Home | The folder is not named by a `reads` or `writes` line | Add the line |
| Every connection to another machine fails | The service has no `network` line, and no port open to other machines | Add `network on` |
| `Home.Away leads out of Home` | A `reads` or `writes` folder is a link to a place outside Home | Name a real folder of Home |
| `waits for Notes (there is no such service)` | A `needs` line names a service that is not installed | Install it, or correct the name |
| `FileNotFoundError: ... 'ls'` | `ls`, `cat` and the like are inside the shell, and are not programs | Do the work in Python, or use `shell=True` |
| `MemoryError` | The program reached its `memory` limit | Raise the limit in the description |
| The port answers on this machine but not from another | The scope is `machine`, or the firewall has not opened it | Use `network`, and look at the firewall's pane in `!Services` |

## See also

- [The environment and processes](03-environment-and-processes.md)
- [Programs, processes and threads](../library/20-processes-and-threads.md)
- [Processes and file descriptors](../library/14-os-processes.md)
- [The module catalogue](../library/10-module-catalogue.md)

# Running and controlling services

This chapter describes the states of a service, how the manager restarts it when it ends, how a service waits for the services it needs, how it is stopped, and the desktop's and the command line's controls.

## The states

| State | Meaning |
|---|---|
| `stopped` | Not running, and not wanted |
| `waiting` | Wanted, and waiting for a service it needs, for a disc, or for the time of its next start |
| `starting` | Started, with `ready notify`, and not yet `READY` |
| `running` | Running |
| `listening` | A `start connection` service whose ports are bound, with no program running yet |
| `restarting` | Being stopped, to be started again |
| `failed` | Not started again, after ten quick ends in a row, or after a start that failed |
| `refused` | Its description could not be read |

```mermaid
stateDiagram-v2
    [*] --> stopped
    [*] --> refused: description refused
    stopped --> waiting: wanted, or started
    stopped --> listening: start connection
    listening --> waiting: a connection
    waiting --> starting: started, ready notify
    waiting --> running: started
    starting --> running: READY
    running --> waiting: ended, back-off
    running --> stopped: stopped
    running --> failed: the tenth quick end
    failed --> waiting: started by hand
    refused --> stopped: description mended
```

## Being started again

When a service ends without being asked to, its `restart` rule decides whether it is restarted. A run of less than ten seconds is a **quick end**. After successive quick ends, the service is restarted after an increasing wait:

| Quick ends in a row | Wait before the next start |
|---|---|
| 1 | 1 s |
| 2 | 2 s |
| 3 | 4 s |
| 4 | 8 s |
| 5 to 9 | 60 s |
| 10 | None: the service is marked failed |

A run longer than ten seconds resets the count. A failed service is restarted only when the user starts it. A start or restart by the user also resets the count.

A BEAM service handles most faults itself, with its supervisors, before the manager ever sees an end. The manager's restarts are for the faults that the service cannot handle.

## Needs

A service whose description contains `needs Name` is not started until the service `Name` is running or listening. A `ready notify` service counts only once it has written `READY`. A waiting service records once in its log what it is waiting for, and records again when it starts. A service that stops does not stop the services that need it. A service in `System.Services` may need only system services.

## Being stopped

`*ServiceStop`, Stop in `!Services`, and a shutdown of the machine each stop a service by sending its stop signal, `SIGTERM` or `SIGINT`, to its whole process group. A service that has not ended within its `stopwait` is killed with `SIGKILL`, together with every process it started. A program should respond to the signal by finishing what it is writing and ending. The BEAM responds to `SIGTERM` by stopping its applications in order.

When the machine shuts down, the manager stops every service, and kills those that remain after 12 seconds.

## Asking a service to do something

`roslin-services ask NAME WORD`, typed in a task window, appends `WORD`, 1 to 32 lower-case letters, as a line to the file `Asked` in the service's state folder. A service that checks that file from time to time can act on it and remove it. `!Backup` uses this method. Run now in `!Services` sends `ask Backup run`, and `!Backup` makes a backup immediately.

## The controls

### !Services

`!Services` is the desktop's window on the manager and the firewall. Its Services pane shows a table of the services, with each one's state, how long it has run, whether it starts with the machine, its ports and who may reach them, and what it last said in a `STATUS=` line. Its buttons Start, Stop, Restart and Run now act on the selected service. The tick Start with the machine sets whether that service starts each time the machine does. It can be changed for a service whose rule is `asked` or `kept`, and is grey for any other. For a `kept` service, Start turns it on and Stop turns it off. Below the buttons are the last 60 lines of its log. Its Firewall pane shows whether the firewall is on, its open ports, the packets refused recently, and a port opened or closed by hand. Its Remote shell pane shows whether somebody with the right key can log in to the machine from the local network, and turns that on, after a question, or off. On a public copy of ROSLIN it is off to begin with.

A service directory dropped on `!Services`' icon or window opens the window Add a service, which copies it into `Home.Services` and allows it to [start by its own rule](02-the-description.md#a-service-in-home).

### The commands

| Command | Does |
|---|---|
| `*Services` | Lists the services, with their states, their ports and what they last said |
| `*ServiceStart <name>` | Starts a service |
| `*ServiceStop <name>` | Stops it. It is not started again until asked, or until the machine is next started if it starts with the machine. A `start kept` service no longer does |
| `*ServiceRestart <name>` | Stops it and starts it again |
| `*ServiceLog <name> [<lines>]` | Prints the last lines of its log, 20 by default |
| `*ServiceShell <name>` | Opens a shell inside a BEAM service whose description has `distribution loopback` |
| `*Firewall`, `*FirewallOpen`, `*FirewallClose` | The firewall, as [Ports and the firewall](04-ports-and-the-firewall.md#the-firewall) describes |

A command that the manager refuses returns a RISC OS error with the manager's reason. When the manager is not running, each command returns the error `The service manager is not running`.

The program `roslin-services` accepts the same requests as words: `roslin-services list`, `start NAME`, `stop NAME`, `restart NAME`, `log NAME [LINES]`, `ask NAME WORD`, `reload`, `usage` and `firewall`. It also has `allow NAME`, which allows a service in Home to start by its own rule, and `boot NAME on` or `off`, which makes a service whose rule is `asked` or `kept` start with the machine, or stops it from doing so. It exits with 0, with 1 when the manager answers with an error, and with 2 when the manager is not running.

### The Task Manager

Below its tasks, the Task Manager shows a tree of the services. Each row has the service's name, its state, its memory limit, its memory and processor time, and a bar showing its memory against its limit, which is red from nine tenths. Its processes are rows under it. The menu over a service starts, stops or restarts it.

## See also

- [What a service is](01-what-a-service-is.md)
- [Testing a service](07-testing-a-service.md)

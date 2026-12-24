# Logs, ports, the firewall and the desktop

This chapter gathers what a Gleam program meets at the edges of ROSLIN: where its output goes, who can reach the ports it listens on, how the firewall decides, and what it can use of the desktop.

## Where output goes

| Program | Its standard output and error |
|---|---|
| `*Gleam run` in a task window | The window |
| `!Code`'s Run | The Output tab |
| A service | Its log, kept by the service manager |

### A service's log

The manager writes each line a service prints, with the time, to its log, and adds its own lines: started, ended with status N, started again in N seconds, marked failed. It keeps the last 1 MB and one older 1 MB file. The log is outside the service's cell, so the service cannot read or change it.

| To read it | Use |
|---|---|
| The last 20 lines | `*ServiceLog NAME` |
| The last N lines | `*ServiceLog NAME N` |
| As it grows | `!Services` |

A panic in a service appears in its log as a `runtime error` with the module, function, line and message. Log a line for each event worth knowing about, such as `greeter: answering` when it starts, but nothing for individual requests.

## Ports

### In a task window or !Code

A program run by hand that listens on a port can be reached from this machine through the loopback address. It cannot be reached from other machines, even if it listens on every address, because ROSLIN's firewall admits no port that has not been opened. This is why the `gleam-service` template, run in `!Code`, listens on 127.0.0.1, where it can be tried in `!Browser` and nothing else can see it.

To let the local network reach a program that is not a service, open its port by hand:

```
*FirewallOpen tcp 8085 network
*FirewallClose tcp 8085
```

`*Firewall` lists what is open and why, and the connections refused recently. `!Services` shows the same in its Firewall pane.

### As a service

A service is given its ports by its description. For each `listen` line the manager opens and binds a socket before the service starts, and passes it as descriptor 3, 4 and so on. For `network` and `anywhere`, it also opens the port in the firewall while the service is wanted:

| Scope | Bound on | Reached by |
|---|---|---|
| `machine` | 127.0.0.1 | This machine |
| `network` | Every address, IPv4 and IPv6 | This machine and the local network |
| `anywhere` | Every address, IPv4 and IPv6 | Any machine that can reach it |

The manager keeps the sockets while the service is restarted, so a connection that arrives meanwhile waits. A port that a service opens beyond its description cannot be reached from other machines.

`listen tcp PORT machine own` lets a program bind a loopback port itself, for a library that insists on it. When the service reports `READY`, the manager checks that the port is its own and on loopback only.

## The firewall

ROSLIN's firewall is loaded when the machine starts, before the network. From other machines it admits replies to connections this machine made, the network's own control messages and discovery, each port a running service's description names, and each port opened by hand, each from its scope. It drops everything else. It does not filter outbound connections, so a Gleam program can fetch from any machine, as the build tool does from Hex.

## Distribution

Erlang distribution, by which separate emulators communicate, is off for every Gleam program unless its service description contains `distribution loopback`. The service then has a node on 127.0.0.1 only, into which `*ServiceShell NAME` opens a shell, with every Gleam module callable by its Erlang name, such as `gleam@list:map/2`. No firewall rule lets another machine reach a node. The Erlang manual describes distribution and `*ServiceShell` in full.

## The desktop

Gleam on ROSLIN has no binding to the RISC OS desktop, so it has no windows, menus, icons or Wimp messages. A Gleam program with a user interface on ROSLIN does one of these:

- serves HTML on a `machine` port, which the user opens in `!Browser`, as `!Hello` and the template do; or
- works in a task window, reading lines and writing text; or
- is the background part of a program whose desktop part is written in a language with a desktop binding, talking to it over a socket on 127.0.0.1.

`!Services` and the Task Manager show every service's state, memory, processor time and log, so a service can be monitored without a window of its own.

## See also

- [Writing a service](03-writing-a-service.md)
- [Gleam on ROSLIN](01-gleam-on-roslin.md)

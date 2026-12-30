# Ports, the firewall and the desktop

This chapter describes who can reach a port that an Erlang program listens on, how ROSLIN's firewall decides, how to open a port for a program that is not a service, and what access Erlang has to the desktop.

## The firewall

ROSLIN has a firewall, loaded when the machine starts and before its network is started. It admits from other machines only what one of its rules allows:

1. anything on the loopback interface, from this machine to itself;
2. replies to connections this machine made, such as web pages it requested;
3. the network control messages that keep IPv4 and IPv6 working;
4. printer and share discovery on the local network, and the network's address offers;
5. the remote shell, from the local network, while it is turned on in `!Services`;
6. each port that a running service's description names, from that line's scope;
7. each port opened by hand, from its scope.

Everything else that arrives is discarded. A connection to a closed port from the local network is answered with a refusal, so that the program attempting it is told immediately.

Outbound connections are not filtered. An Erlang program can connect to any machine, as any program can.

## Scopes

| Scope | Who can reach the port |
|---|---|
| `machine` | Programs on this machine, on 127.0.0.1 |
| `network` | This machine, and the machines on the networks it is attached to, as its addresses say; the set follows the machine when it moves to another network |
| `anywhere` | Any machine that can reach it |

## A program in a task window

A program run in a task window, or from `!Code`, that listens on a port can be reached immediately from this machine, through rule 1. It cannot be reached from other machines, even if it listens on every address, because no rule admits its port. This makes it safe to try a server. Listen on 127.0.0.1, connect from `!Browser` or another program on the machine, and nothing else can see it.

To let the local network reach it while you work, open its port by hand:

```
*FirewallOpen tcp 8013 network
*Firewall
*FirewallClose tcp 8013
```

| Command | Does |
|---|---|
| `*Firewall` | Lists the open ports, why each is open, and the connections refused recently |
| `*FirewallOpen tcp\|udp PORT network\|anywhere` | Opens a port by hand, for a program that is not a service |
| `*FirewallClose tcp\|udp PORT` | Closes a port that was opened by hand |

`!Services`' Firewall pane does the same. A port that a service's description names cannot be closed by hand, so stop the service instead.

## A service

A service's ports are opened by its description, as [Writing a service](04-writing-a-service.md#its-ports) describes. A port is open while the service is wanted, from the scope its `listen` line gives, and is closed when the service is stopped. A service that listens on a port of its own, beyond its description, cannot be reached there from other machines.

## Distribution and the firewall

`epmd`'s port 4369, and the ports that Erlang nodes listen on, appear in no description. The firewall therefore never lets another machine reach an Erlang node on ROSLIN. See [Distribution and \*ServiceShell](05-distribution-and-service-shell.md).

## The desktop

Erlang on ROSLIN has no binding to the desktop. It cannot open windows, menus, icons or dialogue boxes, send or receive Wimp messages, or call SWIs. OTP's own graphical toolkit, `wx`, needs wxWidgets, which ROSLIN does not have, so `wx` and the tools built on it, `observer` and `debugger`, are omitted from `!Erlang`.

A program that needs a user interface has these choices:

- **A web page.** The program serves HTTP on a `machine` port, and the user opens it in `!Browser`. This is how Livebook works. Its desktop application, `!Livebook`, starts the service and passes the address to `!Browser`.
- **The terminal.** In a task window, the program reads lines and writes text, with the cursor codes that [Task windows](../guide/04-task-windows.md#output) lists.
- **A desktop program in another language.** A program in a language with a desktop binding, such as Python with `tkinter` or C with ROSLIN's libraries, provides the interface, and communicates with the Erlang part over a socket on 127.0.0.1.

`!Services` and the Task Manager show every service's state, log, memory and processor time without any action by the service.

## See also

- [Writing a service](04-writing-a-service.md)
- [Networking](../library/10-networking.md)

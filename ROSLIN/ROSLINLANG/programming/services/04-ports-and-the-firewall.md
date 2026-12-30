# Ports and the firewall

A service that answers connections is given its listening sockets by the manager. The manager binds each port that the description's `listen` lines name, before the service starts, and the firewall lets other machines reach a port only when a description or the user opens it. This chapter describes the scopes, the sockets, and the firewall.

## The scopes

| Scope | Bound on | Who can reach it |
|---|---|---|
| `machine` | 127.0.0.1, IPv4 only | Programs on this machine |
| `network` | Every address, IPv4 and IPv6 | This machine and the local network, meaning the networks of the machine's own interfaces |
| `anywhere` | Every address, IPv4 and IPv6 | Any machine that can reach this one |

Choose `machine` unless other machines must reach the service. A web page that only the machine's own `!Browser` shows needs nothing more.

## The sockets

The manager binds each socket once and listens on it, then starts the service with the sockets as descriptors 3, 4 and so on, in the order of the `listen` lines. The service accepts connections on them as on any listening socket.

| Language | Takes descriptor 3 with |
|---|---|
| Gleam, Erlang | `gen_tcp:listen(0, [inet, {fd, 3} \| Options])`, or `inet6` for a `network` or `anywhere` socket |
| Elixir | `:gen_tcp.listen(0, [:inet, fd: 3] ++ options)`, or `:inet6` |
| Python | `socket.socket(fileno=3)`, which finds the socket's family and type itself |
| C | The number 3, passed directly to `accept()` |

For UDP, Erlang's `gen_udp:open(0, [inet6, {fd, 3} | Options])` takes the socket in the same way.

The manager keeps the sockets open while the service is restarted, so a connection that arrives in the meantime waits in the socket's queue and is answered by the next run. With `start connection`, the manager listens with no service running, and starts the service when the first connection arrives, with that connection waiting.

## Ports the program binds itself

Some programs, or the libraries they use, must bind their port themselves. Tcl's `socket -server` is an example. For these, a `listen` line ends with `own`:

```
listen     tcp 8087 machine own
```

The manager then binds nothing. When the service writes `READY`, the manager checks that the port is listened on by the service's own user, on 127.0.0.1 or ::1 only, and stops the service if it is not. Only a `machine` port can be `own`.

## The firewall

ROSLIN's firewall is loaded before the network comes up. It refuses every inbound connection from another machine except those that a rule allows: replies to the machine's own connections, the network's own protocols, the control shell from the local network where it is turned on, and the ports that are open. In a public copy of ROSLIN the control shell is off until the user turns it on in the [Remote shell pane](05-running-and-controlling-services.md#services) of `!Services`. A refused packet is recorded in the kernel's log, at most once a second.

The manager opens a `network` or `anywhere` port in the firewall while it holds the port's socket, and closes it when it closes the socket, which happens when the service is stopped, fails, is refused or is removed. A `machine` port needs no opening, because no other machine can reach 127.0.0.1.

A port can also be opened by hand, for a program that is not a service:

| Command | Does |
|---|---|
| `*Firewall` | Reports whether the firewall is on, and lists the open ports, who has each, and the packets refused recently |
| `*FirewallOpen tcp\|udp <port> network\|anywhere` | Opens a port by hand. It stays open across restarts of the manager |
| `*FirewallClose tcp\|udp <port>` | Closes a port opened by hand |

`!Services`' Firewall pane does the same from the desktop.

If the firewall cannot be loaded, the machine comes up on the network without it, and `*Firewall` and `!Services` report that it is off and why. The manager works in the same way in either case. Opening a port in a firewall that is not loaded is recorded in the log and otherwise has no effect.

## See also

- [What a service is given](03-what-a-service-is-given.md)
- [Running and controlling services](05-running-and-controlling-services.md)

# Ports, the firewall and the desktop

This chapter describes who can reach a port an Elixir program listens on, how ROSLIN's firewall decides, how to open a port by hand, Erlang distribution on ROSLIN, and what access Elixir has to the desktop.

## The firewall

ROSLIN's firewall is loaded when the machine starts, before the network. From other machines it lets in replies to connections this machine made, the network's own control messages and discovery, each port that a running service's description names, and each port opened by hand, each from its scope. It drops everything else. It does not filter outbound connections, so `Mix.install`, `mix deps.get` and any HTTP client reach the network freely.

| Scope | Reached by |
|---|---|
| `machine` | This machine, on 127.0.0.1 |
| `network` | This machine and the networks it is attached to; the set follows the machine when it moves |
| `anywhere` | Any machine that can reach it |

## A program in a task window

A program run by hand, in a task window, IEx or `!Code`, that listens on a port can be reached from this machine through loopback, but from no other machine, whatever address it listens on. To let the local network reach it for a while:

```
*FirewallOpen tcp 4000 network
*FirewallClose tcp 4000
```

`*Firewall` lists what is open and why, and the connections recently refused. `!Services` shows the same in its Firewall pane.

A web framework's development server, such as Phoenix's on port 4000, is therefore safe to run, because only this machine can reach it until its port is opened.

## A service

A service's ports are opened by its description's `listen` lines, from their scopes, while it is wanted. See [Writing a service](04-writing-a-service.md#its-ports). A port that a service opens beyond its description cannot be reached from other machines.

## Distribution

Erlang distribution lets nodes talk to each other. On ROSLIN:

- `!Elixir`'s `elixir` and `iex` always pass `-start_epmd false`, so nothing starts Erlang's port mapper.
- `--name` and `--sname` start a node, and `--cookie` is kept in its own file, never on the emulator's command line.
- No firewall rule lets another machine reach a node.
- A service with `distribution loopback` in its description has a node on 127.0.0.1, and `*ServiceShell NAME` opens an Erlang shell in it. Elixir code is run there with `'Elixir.Code':eval_string(<<"Notes.Store.count()">>)`.

Livebook's nodes are on loopback in the same way. The Erlang manual describes distribution and `*ServiceShell` in full.

## The desktop

Elixir on ROSLIN has no binding to the RISC OS desktop, so it has no windows, menus, icons or Wimp messages. A program with a user interface on ROSLIN:

- serves HTML on a `machine` port, which the user opens in `!Browser`, as Livebook does;
- works in a task window, reading lines and writing text; or
- is the background part of a program whose desktop part is written in a language with a desktop binding, talking over a socket on 127.0.0.1.

`!Livebook` is an example of the last. It is a small desktop program, written in C++, that starts the Livebook service and hands its address to `!Browser`.

`!Services` and the Task Manager show every service's state, memory, processor time and log.

## See also

- [Writing a service](04-writing-a-service.md)
- [Livebook](05-livebook.md)

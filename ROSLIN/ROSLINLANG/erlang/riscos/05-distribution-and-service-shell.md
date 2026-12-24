# Distribution and \*ServiceShell

**Distribution** lets separate Erlang systems, called **nodes**, send messages to each other's processes, link to them and call functions in them, as if they were one system. It is powerful, and for the same reason dangerous, because anyone who can reach a node and knows its **cookie**, a shared password, can run any code in it. On ROSLIN distribution is disabled unless a program requests it, and the service manager offers it to a service on the machine's loopback address only. This chapter describes how distribution works on ROSLIN, how to give a service a node, and how `*ServiceShell` opens a shell inside one.

## How distribution works

A node is an emulator started with a name, such as `-sname tools` (`tools@HOST`) or `-name tools@127.0.0.1`. On other systems, a node that starts distribution also starts `epmd`, the Erlang port mapper, which listens on TCP port 4369 and tells other nodes which port each node on the machine listens on. Two nodes connect when one first sends to the other, and each checks that the other has the same cookie, kept in `~/.erlang.cookie` or given with `-setcookie`.

A node without a name, the default, has no distribution, so `node()` is `nonode@nohost` and it listens on no port.

## On ROSLIN

- Nothing on ROSLIN starts `epmd`. `!Erlang` has the program in its `bin`, but a node started with a name and without `-start_epmd false` starts it itself, and it then listens on every address.
- No port that a node or `epmd` listens on is open in the firewall, because no service description names it. Distribution between machines is therefore not possible, and is not offered.
- `!Elixir`'s `elixir` and `iex` always add `-start_epmd false`.

A program in a task window that wants a node for its own use, for instance to try distribution between two emulators on the same machine, should name it on loopback and choose its port itself. With `-erl_epmd_port`, a node listens on that port, and assumes that every node it connects to is listening on the same port. The second emulator therefore listens on no port, with `-dist_listen false`, and connects to the first:

```
*Erl -name one@127.0.0.1 -start_epmd false -erl_epmd_port 9101 -kernel inet_dist_use_interface {127,0,0,1}
*Erl -name two@127.0.0.1 -start_epmd false -erl_epmd_port 9101 -dist_listen false -hidden
```

Both read the cookie from `~/.erlang.cookie`, which the first node creates if it does not exist. At the second, `net_adm:ping('one@127.0.0.1').` returns `pong`. This is how `*ServiceShell`, described below, connects to a service. For most uses on ROSLIN, a service with `distribution loopback` and `*ServiceShell` is simpler.

## A service with distribution

A service whose description contains the line

```
distribution loopback
```

is given its own Erlang node:

1. The manager picks a free port on the loopback address.
2. It creates the service's cookie the first time. The cookie is twenty capital letters from the system's random source, kept in `.erlang.cookie` in the service's `HOME`, its state folder, and readable by the service's user alone. The same cookie is used at every start.
3. It starts the service with `ERL_FLAGS` set to

   ```
   -name NAME@127.0.0.1 -start_epmd false -erl_epmd_port PORT -kernel inet_dist_use_interface {127,0,0,1}
   ```

   where `NAME` is the service's name. `erl` reads `ERL_FLAGS` itself, so the description's `run` line needs nothing more.

The node listens on 127.0.0.1 only, and nothing can connect without the cookie. If the manager cannot find a port or create the cookie, it starts the service without distribution and records this in its log.

A service without the line has no distribution, like an Erlang program elsewhere on ROSLIN.

## \*ServiceShell

```
*ServiceShell name
```

`*ServiceShell` opens an Erlang shell inside a running service that has `distribution loopback`. Every expression typed at it runs on the service's node, with the service's modules, processes, tables and settings. It is the way to inspect a live service, for example to read its state with `sys:get_state/1`, list its processes with `i()`, read an ETS table, or load a corrected module with `l(Module)`.

For a service `!Clock` whose description has `distribution loopback`:

```
*ServiceShell Clock
Erlang/OTP 29 [erts-17.1.1] ...
(Clock@127.0.0.1)1> node().
'Clock@127.0.0.1'
(Clock@127.0.0.1)2> length(processes()).
71
```

`*ServiceShell` is the program `erl-service-shell` in `!Erlang`. It:

1. asks the service manager for the service's port, node name and cookie, which the manager discloses only to the desktop's user and to root;
2. writes the cookie into a new folder of its own in `/tmp`, readable by its user alone, and uses that folder as the shell's `HOME`, so that the cookie never appears on a command line, where any process could read it;
3. runs `erl` as a hidden node named `shellPID@127.0.0.1`, listening on no port of its own, with `-remsh` naming the service's node;
4. removes the folder when the shell ends.

Leaving the shell with `q().` would stop the **service's** node, because the shell runs there. Leave it by closing its task window, or with Escape and `a` in the break menu, which ends the shell's own emulator only.

### Errors

| Message | Meaning |
|---|---|
| `Syntax: *ServiceShell <name>` | No name, or more than one, was given |
| `The service manager is not running` | There is no manager to ask |
| An error from the manager, such as that the service is not running, or has no distribution | The service cannot be reached this way |
| `The service manager's answer was not understood` | The manager's reply was not in the expected form |

## Livebook's nodes

The Livebook service uses distribution on loopback in the same way, for itself and for the separate node that runs each notebook. Its nodes have their own cookies, which `!Elixir`'s `elixir` keeps in a file instead of on a command line. The Elixir manual describes it.

## See also

- [Writing a service](04-writing-a-service.md)
- [Processes](../language/07-processes.md)

# Hot code and distribution

Two of the BEAM's best-known features reach beyond one running program. **Hot code loading** replaces a module in a running node without stopping it. **Distribution** joins nodes, on one machine or many, so that their processes can send to and link to each other as if they were one system. This chapter describes both, and what ROSLIN does with each. ROSLIN restarts a service to change its code, and offers distribution to a service only on the machine's loopback address, chiefly so that `*ServiceShell` can reach inside it.

## Hot code loading

The emulator can hold two versions of a module at once: the **current** version and the **old** one. When a new version is loaded:

1. the version that was current becomes old;
2. the new version becomes current;
3. any version that was already old is removed, and any process still running in it is killed first.

A call that names its module, `counter:handle(Msg)` or `?MODULE:loop(State)`, always goes to the current version. A call within a module by the function's name alone, `loop(State)`, stays in the version the caller is already running. Therefore a server whose loop calls itself by its module's name moves to the new code at its next message, whereas one that calls itself by its plain name stays in the old code until it ends.

| To | Use |
|---|---|
| Load a module's new BEAM file from the code path | `code:load_file(Module)`, or `l(Module)` in the shell |
| Remove the old version, if no process is running it | `code:soft_purge(Module)` |
| Remove the old version, killing any process running it | `code:purge(Module)` |
| Change an OTP server's state to a new format as its code changes | Its `code_change/3` callback, which `sys:change_code/4` calls while the server is suspended |

OTP builds on this a **release handler**, which installs a new version of a whole release into a running node, following upgrade instructions written for each application, with the order of loading and the changes of state spelt out. It allows a system to be upgraded without interruption, but needs care, because each upgrade must be written and tested as a separate program.

### What ROSLIN does instead

ROSLIN runs no releases with a release handler, and its own services are not upgraded in place. A service's code is changed by replacing its files and starting it again:

1. Build the new version: `gleam export erlang-shipment`, `mix escript.build` or `erlc`.
2. Replace the files in the service's directory, `Home.Services.!NAME`, or use `!Code`'s *Install as a service* for a Gleam project.
3. Restart the service, with `*ServiceRestart NAME` or Restart in `!Services`.

The service manager restarts a running service by itself only when its description, `!Service`, changes. A change to its other files, such as a new shipment, takes effect at the next start.

A restart has a small cost. The emulator starts again, which takes a moment, and anything the service held only in memory is lost. In return, the service always runs one known version, which has started from the beginning as it will at the next boot, and no upgrade instructions have to be written. The manager holds a service's sockets open while it restarts, so a connection that arrives in between waits instead of being refused.

Hot loading is still available for investigating a problem. A service with `distribution loopback` can be reached with `*ServiceShell`, and `l(Module)` there loads a module from the service's code path. The service cannot write its own directory, so the corrected BEAM file must first be copied there from the desktop. A module loaded this way is replaced by the version on the disc at the service's next start.

## Distribution

A node started with a name, such as `-name tools@127.0.0.1`, can connect to other named nodes. Once connected, a process can send to a pid on the other node, link to it or monitor it, and start processes there, with the same syntax as for local processes. Messages to other nodes are encoded in Erlang's external term format and sent over TCP.

Two nodes may connect only if they share a **cookie**, a secret kept in `~/.erlang.cookie` or given with `-setcookie`. A connected node can run any code on the other, so distribution gives every node that has the cookie complete control of every node it reaches. On other systems, a named node also starts `epmd`, the Erlang port mapper, which listens on TCP port 4369 on every address and tells other nodes which port each node on the machine uses.

Distribution has costs beyond its risk. A message to another node is encoded and decoded, and passes through one connection between the two nodes, so a large message to a remote process delays the others behind it. A link or monitor across nodes also fires when the connection between them breaks, and a program must distinguish a node that has failed from a network that is slow.

### On ROSLIN

- **Off by default.** A node started without a name has no distribution. Its `node()` is `nonode@nohost`, and it listens on no port. Every BEAM program on ROSLIN starts this way unless it asks otherwise.
- **No epmd.** Nothing on ROSLIN starts `epmd`. `!Elixir`'s programs add `-start_epmd false`. A program in a task window that names itself without that flag starts `epmd` itself, listening on every address.
- **No distribution between machines.** No service description names a port for distribution, so ROSLIN's firewall keeps such ports closed to the network, and distribution between machines is not offered.
- **On loopback, for a service that asks.** A service whose description contains `distribution loopback` is given its own node, named `NAME@127.0.0.1`, listening on a free port on the loopback address. Its cookie, twenty capital letters from the system's random source, is created by the manager the first time and kept in the service's state folder, readable by the service's user alone.

The manager gives the service its node by setting `ERL_FLAGS`, which `erl` reads itself:

```
-name NAME@127.0.0.1 -start_epmd false -erl_epmd_port PORT -kernel inet_dist_use_interface {127,0,0,1}
```

### \*ServiceShell

```
*ServiceShell NAME
```

`*ServiceShell` opens an Erlang shell in a running service with `distribution loopback`. It is `!Erlang`'s program `erl-service-shell`, which:

1. asks the service manager for the service's port, node name and cookie, which the manager gives only to the desktop's user and to root;
2. writes the cookie into its own new folder in `/tmp`, readable by its user alone, and uses it as the shell's `HOME`, so that the cookie never appears on a command line, where other processes could read it;
3. starts its own hidden node, which listens on no port, and opens a remote shell on the service's node;
4. removes the folder when the shell ends.

Every expression typed at the shell runs in the service's node. [Observing a running service](09-observing-a-running-service.md) describes what to do there. Leave the shell by closing its task window, or with Escape and `a` in the break menu. `q().` would stop the service's node, because that is where the shell runs.

Livebook uses distribution on loopback in the same way, with a separate node for each notebook's code, and cookies that `!Elixir`'s `elixir` keeps in files.

## See also

- [Distribution and \*ServiceShell, in the Erlang manual](../../erlang/riscos/05-distribution-and-service-shell.md)
- [Writing a service, in the Erlang manual](../../erlang/riscos/04-writing-a-service.md#being-started-again)
- [Livebook, in the Elixir manual](../../elixir/riscos/05-livebook.md)

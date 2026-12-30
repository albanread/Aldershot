# What a service is

A service is a program that runs in the background, with no window. ROSLIN's service manager, `roslin-services`, runs it when the machine starts, when the user asks, or when the first connection to one of its ports arrives. The manager runs each service as a separate user in its own cell, gives it the network ports that its description names, opens those ports in the firewall while it runs, keeps its output as a log, and restarts it when it ends. RISC OS has no services, so this part is ROSLIN's own.

## The languages to write a service in

Write a service in **Gleam** first, or in **Elixir**. Both run on the BEAM, the virtual machine of Erlang/OTP, which ships in `!Erlang`. The BEAM provides a service with very light processes, one for each connection or each job; supervision trees, which restart a failed part immediately while the rest carries on; and OTP's behaviours, the tested patterns for servers, state machines and supervisors. All of that runs inside the manager's own restarts, so a fault is mended first by the service's supervisors and only then by the manager. Erlang shares all of this. Gleam and Elixir are placed first because they are the languages to write a service in, Gleam for its checked types and Elixir for its tools. [The BEAM](../beam/01-what-the-beam-is.md) describes these ideas in full.

The services that come with ROSLIN, `!Hello`, `!Feeds`, `!DropBox`, `!Backup`, `!Viewdata`, `!HelpView` and `!Chat`, are written in Gleam, and `!Livebook` in Elixir. `!Postbag`, which fetches and sends mail while the application is closed, runs the application's own engine. [A teletext board](08-a-teletext-board.md) describes `!Viewdata`, and [HelpView walked through](09-helpview-walked-through.md) explains `!HelpView` line by line. `!Code` creates a new Gleam service with one menu choice, and has a type of project for a service in C++.

The manager also runs services written in Python, Tcl and C, and in any other language whose program can be named by its path. [A service in each language](06-a-service-in-each-language.md) shows the same small service in each, in that order.

## Where services live

A service is a directory whose name starts with `!`, like an application directory, in one of two folders:

| Folder | Linux path | Contains |
|---|---|---|
| `System.Services` | `/roslin/Services` | The services that come with ROSLIN. Each is off until the user starts it |
| `Home.Services` | `/home/Services` | The user's own |

A service's name is its directory's name without the `!`. When both folders contain a service with the same name, the system's is used.

The directory contains a text file named `!Service`, the service's **description**, and whatever the service needs: its program, its compiled modules, its settings. The Filer neither boots nor runs a service directory. The manager reads every description when it starts, and again whenever anything in either folder changes, so a service copied into `Home.Services` is recognised immediately. It is not run until the user has [started it once](02-the-description.md#a-service-in-home). A description that the manager cannot read is refused, the line and the reason are reported, and the service is not run.

```
| !Hello: a small Gleam web service
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8080 network
```

This is `!Hello`'s description. It runs the Gleam program in the folder `erlang-shipment`, starts only when asked, and is given TCP port 8080, which the local network may reach.

## The parts

```mermaid
flowchart LR
    D["!Service, the description"] --> M["roslin-services, the manager"]
    M -->|"its own user, in a cell"| S["The service"]
    M -->|"listening sockets, from descriptor 3"| S
    S -->|"standard output and error"| L["Its log"]
    S -->|"READY and STATUS= lines"| M
    M -->|"opens its ports"| F["The firewall"]
    U["!Services, *Service commands, the Task Manager"] --> M
```

| Part | What it does |
|---|---|
| The description, `!Service` | Specifies what to run, when, with which ports and which folders of Home |
| The manager, `roslin-services` | Runs every service, as root at the start, giving each only what its description names |
| The firewall | Refuses every connection from another machine that no rule allows. The manager opens a service's ports in it while the service runs |
| `!Services` | The desktop's window on the services and the firewall |
| The `*Service` commands | The same control from a task window or an Obey file |
| The Task Manager | Shows each service's memory and processor time, under the tasks |

## See also

- [The description](02-the-description.md)
- [What a service is given](03-what-a-service-is-given.md)
- [Ports and the firewall](04-ports-and-the-firewall.md)
- [Running and controlling services](05-running-and-controlling-services.md)
- [A service in each language](06-a-service-in-each-language.md)
- [Testing a service](07-testing-a-service.md)
- [A teletext board: !Viewdata](08-a-teletext-board.md)
- [HelpView walked through](09-helpview-walked-through.md)

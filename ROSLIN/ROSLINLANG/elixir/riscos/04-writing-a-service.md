# Writing a service

A **service** is a program that ROSLIN's service manager runs in the background. The manager gives it the network ports that its description names, keeps its output as a log, and starts it again whenever it ends. Elixir, on Erlang's emulator, is well suited to services. This chapter describes how an Elixir program becomes one. ROSLIN's own Elixir service is Livebook, described in [Livebook](05-livebook.md). Most of ROSLIN's other services are written in Gleam, and the Gleam and Erlang manuals describe the same manager from their side.

## The shape of a service

A service is a directory whose name starts with `!`. Your own services are kept in `Home.Services` (`/home/Services`). The directory contains a description, `!Service`, and the program. The manager reads every description when it starts, and again whenever the folder changes.

## How to run an Elixir program as a service

A description's `run` line names a program and its arguments, split at spaces with no quoting. The program is a path, or a file in the service's directory, or one of the language commands the manager knows: `erl`, `erl-shipment`, `escript`, `python3`, `tclsh` and `livebook-server`. The manager has no `elixir` command. An Elixir program is therefore run in one of two ways.

### As an escript

`mix escript.build` builds the whole program, with Elixir inside it, as one file that `!Erlang`'s `escript` runs:

```elixir
# mix.exs
def project do
  [app: :notes, version: "0.1.0", elixir: "~> 1.20", escript: [main_module: Notes.CLI], deps: []]
end
```

```elixir
defmodule Notes.CLI do
  def main(_args) do
    {:ok, _} = Application.ensure_all_started(:notes, type: :permanent)
    Process.sleep(:infinity)
  end
end
```

```
| !Notes: a notes keeper
run        escript notes
start      asked
listen     tcp 8086 machine
```

`main/1` must not return while the service is to run, because when it returns the escript ends and the manager starts it again. The application is started as `permanent`, so that the escript also ends if its top supervisor gives up. If it were started as `temporary`, the default, the escript would sleep on with nothing running.

### With elixir by its path

The run line can name `!Elixir`'s program by its path, with a script in the service's directory:

```
run        /roslin/Apps/!Elixir/bin/elixir --no-halt main.exs
```

`main.exs` then starts the program's processes. Its modules can be in the script, or compiled BEAM files in a folder given with `-pa`.

ROSLIN's suites test Livebook's way of running Elixir under the manager, `livebook-server`, and do not test these two. Both use only what the manager offers every service, but try a service by hand first, as described below.

## What the manager gives it

The service runs in a **cell**. It runs as its own user, with its directory read-only, a state folder read-write, no Home except the folders its `reads` and `writes` lines name, the system read-only, and only its own processes.

| Variable | Value |
|---|---|
| `HOME`, `SERVICE_STATE` | Its state folder |
| `SERVICE_NAME` | Its name |
| `SERVICE_DIR` | Its directory; also its current directory |
| `SERVICE_HOME` | `/home`, when it reads or writes folders of Home |
| `LISTEN_FDS`, `LISTEN_NAMES` | The number of sockets it is given, from descriptor 3, and what each is |
| `SERVICE_NOTIFY` | The descriptor for `READY` and `STATUS=` |
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `LANG` | `C.UTF-8` |

`HOME` is the state folder, so Mix's and Hex's folders, if the program uses them, are there too.

## The description

| Setting | Values | Meaning |
|---|---|---|
| `run` | A command | Required |
| `start` | `boot` (the default), `desktop`, `asked`, `kept`, `connection` | When it runs. `kept`: as `asked`, but once started it starts with the machine too, until it is stopped |
| `restart` | `always` (the default), `failed`, `never` | When it is started again |
| `stop`, `stopwait` | `term` or `int`; seconds, 10 by default | How it is asked to stop, and how long it has |
| `listen` | `tcp` or `udp`, a port, `machine`, `network` or `anywhere`, and optionally `own` after `machine` | A port it is given; one line each |
| `ready`, `startwait` | `started` or `notify`; seconds, 30 by default | When it counts as running |
| `memory` | A size, 16M or more; 512M by default | Its address-space limit |
| `files` | 16 to 65536; 1024 by default | Its open-files limit |
| `reads`, `writes` | A folder of Home | Folders it may read, or write |
| `environment` | `NAME=value`, no spaces | A variable for it |
| `needs` | Another service's name | Started only once that service is running |
| `network` | `on`, `off` | Whether it runs on the machine's network. Without this line it does so when it has a `network`, `anywhere` or `own` port, or `distribution loopback`. Any other service has a network of its own that holds only loopback; its `machine` ports work all the same, but a service that makes connections to other machines needs `network on` |
| `distribution` | `off` or `loopback` | Its own Erlang node on 127.0.0.1, for `*ServiceShell` |

A service in `Home.Services` does not follow its `start` rule until you have started it once, because any program could put a folder there. Its log says so, and says it again when its description changes. `*ServiceStart` and Start in `!Services` are enough, and so is dropping the service's folder on `!Services`, which copies it into `Home.Services`. The tick Start with the machine in `!Services` makes a `start asked` service start with the machine as well, and so does `roslin-services boot NAME on`, typed in a task window.

The Erlang manual's chapter on writing a service describes each setting in detail.

## Its ports

The manager binds each `listen` line's socket before the service starts, and hands it over as descriptor 3, 4 and so on. A `machine` socket is bound on 127.0.0.1 for IPv4. A `network` or `anywhere` socket is bound on every address, IPv4 and IPv6 together, and is opened in the firewall while the service is wanted. `:gen_tcp` takes such a socket with `{:fd, n}`, port 0, no `ip` option, and its family:

```elixir
defmodule Notes.Listener do
  use Task, restart: :permanent

  def start_link(opts), do: Task.start_link(__MODULE__, :run, [Keyword.get(opts, :port, 8086)])

  def run(port) do
    {:ok, listen} = listen(port)
    loop(listen)
  end

  defp listen(port) do
    opts = [:binary, packet: :line, active: false]
    case System.get_env("LISTEN_FDS") do
      nil -> :gen_tcp.listen(port, [ip: {127, 0, 0, 1}, reuseaddr: true] ++ opts)
      _ ->
        with {:error, _} <- :gen_tcp.listen(0, [:inet6, fd: 3] ++ opts) do
          :gen_tcp.listen(0, [:inet, fd: 3] ++ opts)
        end
    end
  end

  defp loop(listen) do
    {:ok, socket} = :gen_tcp.accept(listen)
    {:ok, pid} = Task.start(fn -> answer(socket) end)
    :ok = :gen_tcp.controlling_process(socket, pid)
    loop(listen)
  end

  defp answer(socket) do
    with {:ok, line} <- :gen_tcp.recv(socket, 0, 5000) do
      :gen_tcp.send(socket, "you said: " <> line)
    end
    :gen_tcp.close(socket)
  end
end
```

When it is run by hand, with no `LISTEN_FDS`, it listens on 127.0.0.1 itself. Each connection is answered by its own process.

A library that must bind its port itself, as Livebook's web server does, is given `listen tcp PORT machine own`. The manager then binds nothing and, when the service reports `READY`, checks that the port is listened on by the service's own user, on loopback alone.

## Saying it is ready

With `ready notify`, a service counts as running only when it writes `READY` on the descriptor in `SERVICE_NOTIFY`. Any service may also write `STATUS=` and a line, which `!Services` shows. The descriptor is a pipe that is already open, and Elixir writes to it through a port:

```elixir
defmodule Notes.Notify do
  def send_line(line) do
    with fd when is_binary(fd) <- System.get_env("SERVICE_NOTIFY"),
         {n, ""} <- Integer.parse(fd) do
      port = Process.get(:notify_port) || Port.open({:fd, n, n}, [:out, :binary])
      Process.put(:notify_port, port)
      Port.command(port, line <> "\n")
      :ok
    else
      _ -> :ok
    end
  end
end

Notes.Notify.send_line("READY")
Notes.Notify.send_line("STATUS=3 notes kept")
```

Livebook's own module, `RoslinLivebook`, opens the port in the same way, and sends `READY` once Livebook's web server answers.

## Its log

The manager keeps what the program writes to standard output and error, including `IO.puts` and `Logger`, with the time of each line. It keeps the last 1 MB and one older 1 MB file. `*ServiceLog NAME` prints the last 20 lines, and `!Services` shows it as it grows.

## Being started again, and stopped

The manager restarts a service that ends, according to its `restart` setting. A quick end is a run of under ten seconds, and after each quick end in a row the manager waits 1, 2, 4 and 8 seconds, then 60. At the tenth, the service is marked failed until it is started by hand. Inside the program, its supervisors restart its parts immediately.

A service is stopped with `SIGTERM`. The emulator stops every application in the reverse order of their start, calling each `Application.stop/1` and each `GenServer`'s `terminate/2` where it traps exits, and ends. After its `stopwait` it is killed.

## Trying it by hand

Before installing a service, run it in a task window exactly as the manager would, from its directory:

```
*Dir /home/Services/!Notes
*Escript notes
```

It then listens on 127.0.0.1 itself, and its output appears in the window. After that, start it with `*ServiceStart Notes` and read `*ServiceLog Notes`.

## The commands

| Command | Does |
|---|---|
| `*Services` | Lists the services, their states and ports |
| `*ServiceStart NAME`, `*ServiceStop NAME`, `*ServiceRestart NAME` | Starts, stops or restarts a service |
| `*ServiceLog NAME [LINES]` | Prints the last lines of its log |
| `*ServiceShell NAME` | Opens an Erlang shell inside it, with `distribution loopback` |

## See also

- [Livebook](05-livebook.md)
- [Processes and OTP](../library/09-processes-and-otp.md)
- [Ports, the firewall and the desktop](06-ports-firewall-desktop.md)

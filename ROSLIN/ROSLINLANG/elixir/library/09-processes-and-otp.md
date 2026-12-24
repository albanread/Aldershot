# Processes and OTP

Elixir wraps OTP's process patterns in its own modules: `Task` for work done concurrently, `Agent` for a process that holds state, `GenServer` for a server, `Supervisor` and `DynamicSupervisor` for restarting what fails, and `Registry` for names. `Process` works on processes themselves. This chapter describes them.

## Process

| Function | Does |
|---|---|
| `Process.sleep(ms)` | Waits |
| `Process.alive?(pid)` | Whether a local process is running |
| `Process.register(pid, name)`, `Process.whereis(name)`, `Process.unregister(name)` | Registered names |
| `Process.link(pid)`, `Process.unlink(pid)` | Links |
| `Process.monitor(pid)`, `Process.demonitor(ref, opts)` | Monitors |
| `Process.exit(pid, reason)` | Sends an exit signal |
| `Process.flag(flag, value)` | Sets a flag, such as `:trap_exit` |
| `Process.info(pid)`, `Process.info(pid, item)` | Information |
| `Process.send_after(dest, msg, ms)`, `Process.cancel_timer(ref)` | Sends a message after a delay, or cancels it |
| `Process.put(k, v)`, `Process.get(k)` | The process dictionary |
| `Process.set_label(label)`, `Process.get_label(pid)` | A label for crash reports; `get_label` is new in 1.20 |
| `Process.list()` | Every process |

## Task

A task runs a function in its own process, and its result can be awaited:

```elixir
task = Task.async(fn -> expensive(1) end)
other = expensive(2)
Task.await(task) + other
```

| Function | Does |
|---|---|
| `Task.async(fun)`, `Task.await(task, timeout \\ 5000)` | Runs and waits for the result; the task is linked |
| `Task.yield(task, timeout)`, `Task.shutdown(task)` | Waits without failing; stops it |
| `Task.async_stream(enumerable, fun, opts)` | Runs the function on each element, several at a time, as a stream of `{:ok, result}` |
| `Task.start(fun)`, `Task.start_link(fun)` | Runs it for its effect only |
| `Task.Supervisor.start_child(sup, fun)`, `Task.Supervisor.async_nolink(sup, fun)` | Tasks under a supervisor |

```elixir
urls
|> Task.async_stream(&fetch/1, max_concurrency: 4, timeout: 10_000)
|> Enum.map(fn {:ok, body} -> byte_size(body) end)
```

## Agent

An agent is a process that holds a value:

```elixir
{:ok, counter} = Agent.start_link(fn -> 0 end)
Agent.update(counter, &(&1 + 1))
Agent.get(counter, & &1)                       # 1
Agent.get_and_update(counter, &{&1, &1 * 10})  # 1, then the value is 10
```

## GenServer

A `GenServer` is a process that holds state and handles requests: **calls**, which wait for a reply, **casts**, which do not, and other messages.

```elixir
defmodule Notes.Store do
  use GenServer

  # The client side
  def start_link(opts), do: GenServer.start_link(__MODULE__, %{}, Keyword.put_new(opts, :name, __MODULE__))
  def put(id, note), do: GenServer.cast(__MODULE__, {:put, id, note})
  def get(id), do: GenServer.call(__MODULE__, {:get, id})

  # The server side
  @impl true
  def init(state), do: {:ok, state}

  @impl true
  def handle_call({:get, id}, _from, state), do: {:reply, Map.fetch(state, id), state}

  @impl true
  def handle_cast({:put, id, note}, state), do: {:noreply, Map.put(state, id, note)}

  @impl true
  def handle_info(msg, state) do
    require Logger
    Logger.warning("Notes.Store: unexpected #{inspect(msg)}")
    {:noreply, state}
  end
end
```

| Callback | Called | Returns |
|---|---|---|
| `init(arg)` | When it starts | `{:ok, state}`, `{:ok, state, {:continue, term}}`, `{:stop, reason}`, `:ignore` |
| `handle_call(request, from, state)` | For each `GenServer.call` | `{:reply, reply, state}`, `{:noreply, state}`, `{:stop, reason, reply, state}` |
| `handle_cast(request, state)` | For each `GenServer.cast` | `{:noreply, state}`, `{:stop, reason, state}` |
| `handle_info(msg, state)` | For any other message | As `handle_cast` |
| `handle_continue(term, state)` | After a `{:continue, term}` return | As `handle_cast` |
| `terminate(reason, state)` | When it stops, if it traps exits | Ignored |

`use GenServer` provides defaults for every callback except `init/1`, and a `child_spec/1` for supervisors. `GenServer.call/3` fails after 5 seconds by default, but a third argument sets the timeout.

## Supervisor

```elixir
defmodule Notes.Application do
  use Application

  @impl true
  def start(_type, _args) do
    children = [
      Notes.Store,
      {Task.Supervisor, name: Notes.Tasks},
      {Notes.Listener, port: 8086}
    ]
    Supervisor.start_link(children, strategy: :one_for_one, name: Notes.Supervisor)
  end
end
```

Each child is a module, or `{module, argument}`, whose `child_spec/1` describes how to start it. `use GenServer`, `use Agent` and `use Task` each provide one.

| Strategy | When a child ends |
|---|---|
| `:one_for_one` | That child is started again |
| `:one_for_all` | Every child is stopped and all are started again |
| `:rest_for_one` | That child and those after it are started again |

`:max_restarts` and `:max_seconds`, 3 in 5 by default, limit restarts. Beyond that limit the supervisor ends, so that its own supervisor can act. A child's `restart:` is `:permanent` (the default), `:transient` (only after an abnormal end) or `:temporary`.

## DynamicSupervisor

A `DynamicSupervisor` starts children while it runs, one for each connection, job or user:

```elixir
{:ok, _} = DynamicSupervisor.start_link(name: Notes.Workers, strategy: :one_for_one)
DynamicSupervisor.start_child(Notes.Workers, {Notes.Worker, job})
```

`PartitionSupervisor` runs several of them side by side, for many children at once.

## Registry

`Registry` keeps names of any term, local to the node, for processes started dynamically:

```elixir
{:ok, _} = Registry.start_link(keys: :unique, name: Notes.Names)
{:ok, pid} = GenServer.start_link(Notes.Session, [], name: {:via, Registry, {Notes.Names, "ada"}})
GenServer.call({:via, Registry, {Notes.Names, "ada"}}, :hello)
```

With `keys: :duplicate`, many processes can share a key, which makes a Registry a local publish and subscribe mechanism.

## Applications

A mix project with `mod: {Notes.Application, []}` in `mix.exs` is an OTP application, whose `start/2` starts its top supervisor. `mix run`, `iex -S mix` and an escript start it. `Application.get_env(:notes, key, default)` reads its settings from `config/config.exs` or the `env:` in `mix.exs`.

## See also

- [Processes](../language/08-processes.md)
- [Writing a service](../riscos/04-writing-a-service.md)

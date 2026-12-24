# Processes

All Elixir code runs in **processes**. These are the Erlang emulator's own lightweight processes, each with its own memory and mailbox, which share nothing and communicate by messages. A machine runs hundreds of thousands at once. This chapter describes the language's side of processes: starting them, sending and receiving, links and monitors. OTP's servers and supervisors, built on these, are described in [Processes and OTP](../library/09-processes-and-otp.md).

## Starting a process

```elixir
pid = spawn(fn -> IO.puts("hello from #{inspect(self())}") end)
```

| Function | Starts |
|---|---|
| `spawn(fun)`, `spawn(mod, fun, args)` | A process |
| `spawn_link(...)` | A process linked to the caller |
| `spawn_monitor(...)` | A process the caller monitors; returns `{pid, ref}` |
| `Task.start/1`, `Task.async/1` | A task. See [Processes and OTP](../library/09-processes-and-otp.md#task) |

A process ends when its function returns, or raises, or receives an exit signal it does not trap.

## Sending

```elixir
send(pid, {:hello, self()})
```

`send/2` adds the message to the end of the receiver's mailbox and returns immediately. Sending to a process that has ended does nothing. The message is copied into the receiver's memory, except large binaries, which are shared.

The receiver can be a pid, a registered name, or `{name, node}`.

## Receiving

```elixir
receive do
  {:hello, from} -> send(from, :hi)
  {:stop, reason} -> exit(reason)
after
  1000 -> :nothing
end
```

`receive` takes the first message that matches a clause, in the order they arrived, and leaves the others in the mailbox. A process that never takes messages of some kind fills its mailbox, so a long-lived process usually has a last clause that takes anything and logs it.

### A request and its reply

```elixir
defmodule Counter do
  def start, do: spawn(fn -> loop(0) end)

  def add(pid, n), do: send(pid, {:add, n})

  def total(pid) do
    ref = make_ref()
    send(pid, {:total, self(), ref})
    receive do
      {^ref, total} -> total
    after
      1000 -> {:error, :timeout}
    end
  end

  defp loop(sum) do
    receive do
      {:add, n} -> loop(sum + n)
      {:total, from, ref} -> send(from, {ref, sum}); loop(sum)
    end
  end
end
```

The reference `ref` ties the reply to the request. `GenServer.call/2` does this, and more.

## Registered names

```elixir
Process.register(pid, :counter)
send(:counter, {:add, 1})
Process.whereis(:counter)            # the pid, or nil
```

A name belongs to one process, and is removed when the process ends. `Registry` keeps names that are not atoms. See [Processes and OTP](../library/09-processes-and-otp.md#registry).

## Links

A link joins two processes. When one ends abnormally, the other is sent an exit signal and ends too, unless it traps exits:

```elixir
Process.flag(:trap_exit, true)
pid = spawn_link(fn -> raise "broken" end)

receive do
  {:EXIT, ^pid, reason} -> IO.inspect(reason, label: "ended")
end
```

A process that traps exits receives each signal as a message `{:EXIT, pid, reason}`. Supervisors work this way. `Process.exit(pid, :kill)` cannot be trapped.

## Monitors

A monitor watches a process in one direction only, without linking the two:

```elixir
ref = Process.monitor(pid)

receive do
  {:DOWN, ^ref, :process, ^pid, reason} -> IO.inspect(reason, label: "down")
end
```

If the process has already ended, the `:DOWN` message arrives immediately, with the reason `:noproc`.

## The process dictionary and flags

`Process.put/2` and `Process.get/1` keep values in a process's own dictionary. Use them sparingly. `Process.flag/2` sets flags such as `:trap_exit` and `:priority`. `Process.info/1` describes a process. `Process.set_label/1` gives a process a label that crash reports and IEx's `runtime_info` show, and Elixir 1.20's `Process.get_label/1` reads it.

## Processes and the operating system

The emulator runs processes on its schedulers, one Linux thread for each processor, and switches between them often, so no process can hold up the rest. To Linux, and to ROSLIN's Task Manager, a running Elixir program is one program, `beam.smp`, with a helper, `erl_child_setup`.

## See also

- [Processes and OTP](../library/09-processes-and-otp.md)
- [Errors](09-errors.md#exits)

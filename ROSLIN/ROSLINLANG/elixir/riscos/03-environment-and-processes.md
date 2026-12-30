# The environment and processes

An Elixir program on ROSLIN is the Linux process `beam.smp`. This chapter describes what it receives when it starts, how its exit status returns to RISC OS, the signals it can receive, and how it runs other programs without a command shell.

## Environment variables

`System.get_env/1` reads the Linux environment. These matter on ROSLIN:

| Variable | Set by | Value |
|---|---|---|
| `HOME` | ROSLIN, the service manager, or `!Elixir` | `/home`; a service's state folder; or, for a program given `--cookie`, its own folder |
| `PATH` | ROSLIN | Where Linux programs are found; `!Elixir`'s and `!Erlang`'s `bin` are not on it |
| `ROSLIN_TASKWINDOW` | A task window | `1` |
| `TERM` | A task window | `xterm-256color`, or `dumb` in an editor's |
| `MIX_ENV`, `MIX_HOME`, `HEX_HOME`, `MIX_INSTALL_DIR` | You, or Livebook | Mix's settings |
| `ELIXIR_ERL_OPTIONS` | You | Switches for the emulator |
| `SERVICE_NAME`, `SERVICE_STATE`, `LISTEN_FDS`, `SERVICE_NOTIFY` and others | The service manager | See [Writing a service](04-writing-a-service.md#what-the-manager-gives-it) |

RISC OS system variables, such as `Elixir$Dir`, are not in the Linux environment. A variable that a program needs is passed on its command line:

```
*Elixir tool.exs <Elixir$Dir>
```

## Exit status

| How it ends | Return code |
|---|---|
| A script ends | 0 |
| `System.halt(n)`, `System.stop(n)` | n |
| An exception not rescued | 1 |
| `mix test` with failures | 2 |
| `!Erlang` not found | 127 |
| A signal | 128 plus the signal's number |

An Obey file reads it as `Sys$ReturnCode`.

## Signals

| Signal | Sent when | The emulator's default |
|---|---|---|
| `SIGINT` | Escape in a task window | The break menu |
| `SIGTERM` | A service is stopped | Stops every application in order, and ends |
| `SIGHUP` | A task window is closed | Ends |
| `SIGKILL` | A program that did not end in time | Cannot be caught |

When `!Elixir`'s start program waits for the emulator, as it does for a program given `--cookie`, it passes `SIGTERM`, `SIGINT` and `SIGHUP` on, and ends with the emulator's status.

`System.trap_signal/3` handles a signal in Elixir code:

```elixir
System.trap_signal(:sighup, fn ->
  Logger.notice("reloading settings")
  :ok
end)
```

## Running other programs

ROSLIN has no `/bin/sh`, so `System.shell/1` and Erlang's `:os.cmd/1`, which run a command line through it, do not work. However, `System.cmd/3` runs a program directly, with its arguments as a list, and does work:

```elixir
{output, status} = System.cmd("ls", ["-l", "/home/Documents"], stderr_to_stdout: true)
```

| Option | Meaning |
|---|---|
| `cd: dir` | Its current directory |
| `env: [{name, value}]` | Variables for it; `nil` removes one |
| `stderr_to_stdout: true` | Its errors joined to its output |
| `into: collectable` | Where its output is sent, such as `IO.stream()` to show it as it arrives |
| `arg0: name` | Its name as it sees it |
| `parallelism: true` | Lets the output arrive in pieces |

The program is found with `System.find_executable/1`, on `PATH`. A program elsewhere is named by its full path, such as `/roslin/Apps/!Python3/bin/python3`.

A program that the caller must communicate with while it runs is opened as a port:

```elixir
port = Port.open({:spawn_executable, System.find_executable("cat")}, [:binary, :exit_status, args: []])
Port.command(port, "hello\n")
receive do
  {^port, {:data, data}} -> IO.inspect(data)
end
```

Use `{:spawn_executable, path}`, because `{:spawn, command_line}` needs the shell.

### What cannot be run

- A `*` command, or an Obey file. These belong to RISC OS and are not Linux programs, and Elixir has no way to call the RISC OS command line.
- A shell script.
- A mix release's `bin/NAME` script, and `mix cmd --shell`.

## See also

- [System and time](../library/08-system-and-time.md)
- [Running programs](../guide/02-running-programs.md)

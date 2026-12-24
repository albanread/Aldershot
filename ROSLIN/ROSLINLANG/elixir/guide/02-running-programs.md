# Running programs

An Elixir program is either a script, an `.exs` file run as it is read, or a project of modules compiled by `mix`. This chapter describes `elixir` and `elixirc`, their options, the environment variables they read, and how a program reports its result. Projects are described in [Mix and projects](05-mix-and-projects.md).

## The ways to run Elixir code

| Way | Command | Suits |
|---|---|---|
| IEx | `*IEx` | Trying expressions, exploring a project |
| A script | `*Elixir script.exs`, or a double-click | A program in one file |
| An expression | `*Elixir -e "..."` | A quick calculation |
| A project | `*Mix run`, `*Mix test` | A program of several modules, with packages |
| A service | the service manager | A program that runs in the background. See [Writing a service](../riscos/04-writing-a-service.md) |

## elixir

```
*Elixir [option ...] [file] [argument ...]
```

`elixir` compiles and runs `file` in memory, then ends, unless `--no-halt` is given or the script keeps running. The words after the file are the script's arguments, available from `System.argv()`.

### Options

| Option | Meaning |
|---|---|
| `-e "COMMAND"`, `--eval "COMMAND"` | Evaluates the expressions |
| `-r FILE` | Requires a file before the script runs, and can be given more than once |
| `-pr FILE` | Requires files in parallel |
| `-pa PATH`, `-pz PATH` | Adds a directory at the front, or end, of the code path |
| `-S SCRIPT` | Runs a script found on `PATH` |
| `-v`, `--version` | Prints Elixir's and Erlang's versions |
| `--short-version` | Prints Elixir's version alone: `1.20.5` |
| `--no-halt` | Does not stop the emulator when the script ends |
| `--erl "SWITCHES"` | Passes switches to `erl`, such as `"+S 2"` |
| `--sname NAME`, `--name NAME` | Starts distribution with this node name |
| `--cookie COOKIE` | The node's cookie, kept in a file. See [The !Elixir application](01-the-application.md#the-start-program) |
| `--hidden` | A hidden node |
| `--boot FILE`, `--boot-var VAR VALUE`, `--erl-config FILE`, `--vm-args FILE` | For running a release |
| `--logger-otp-reports BOOL`, `--logger-sasl-reports BOOL` | Whether OTP's and SASL's reports are logged |
| `--color`, `--no-color` | Whether ANSI colours are used |
| `--` | Ends the options |

```
*Elixir -e "IO.inspect(Enum.sum(1..100))"
5050
*Elixir -v
Erlang/OTP 29 [erts-17.1.1] ...

Elixir 1.20.5 (compiled with Erlang/OTP 29)
*Elixir report.exs /home/Documents/data.csv
```

### Scripts

A script is a sequence of expressions in a file, usually `.exs`. It can define modules, which are compiled in memory and discarded when it ends:

```elixir
# wordcount.exs: counts the words of each file named.
defmodule WordCount do
  def count(path) do
    path
    |> File.read!()
    |> String.split()
    |> length()
  end
end

case System.argv() do
  [] -> IO.puts("usage: wordcount FILE ...")
  files -> Enum.each(files, fn f -> IO.puts("#{WordCount.count(f)} #{f}") end)
end
```

`Mix.install/1` at the top of a script fetches packages from Hex for that script alone, when the network can be reached:

```elixir
Mix.install([{:jason, "~> 1.4"}])
IO.puts(Jason.encode!(%{a: 1}))
```

Elixir 1.18 and later have the module `JSON` built in, so this example needs no package: `JSON.encode!(%{a: 1})`.

## elixirc

```
*Elixirc [option ...] file.ex ...
```

`elixirc` compiles each file and writes a BEAM file for each module it defines, `Elixir.NAME.beam`, in the current directory or the one `-o` names.

| Option | Meaning |
|---|---|
| `-o DIR` | Writes the BEAM files in `DIR` |
| `--no-docs` | Omits the documentation |
| `--no-debug-info` | Omits the debug information |
| `--ignore-module-conflict` | Does not warn about a module defined again |
| `--warnings-as-errors` | Fails if there are warnings |
| `--verbose` | Prints what it does |
| `-pa`, `-pz`, `-r` | As for `elixir` |

```
*Elixirc -o ebin lib/greeter.ex
*Elixir -pa ebin -e "Greeter.hello()"
```

Most Elixir code is compiled by `mix compile` instead, which does this for a whole project.

## Environment variables

| Variable | Meaning |
|---|---|
| `ELIXIR_ERL_OPTIONS` | Switches for `erl`, as given with `--erl` |
| `ERL_AFLAGS`, `ERL_FLAGS`, `ERL_ZFLAGS` | Read by `erl` itself. See the Erlang manual |
| `MIX_ENV` | The environment `mix` builds for: `dev` (the default), `test` or `prod` |
| `MIX_HOME` | Where `mix` keeps archives and Hex; `~/.mix` by default |
| `HEX_HOME` | Where Hex keeps its cache and settings; `~/.hex` by default |
| `MIX_INSTALL_DIR` | Where `Mix.install/1` keeps what it fetched |
| `ELIXIR_CLI_DRY_RUN` | Prints the `erl` command line, and runs nothing |
| `ROSLIN_APPS` | A folder in which to look for `!Erlang` |

## Exit status

| How it ends | Status |
|---|---|
| The script ends | 0 |
| `System.halt(N)`, `System.stop(N)` | N |
| An exception that is not rescued | 1, with the exception and stack trace printed |
| `exit(reason)` in the main process, with a reason other than `:normal` | 1 |
| `!Erlang` not found | 127 |
| `--pipe-to` given | 1 |

`System.halt/1` ends the emulator immediately, whereas `System.stop/1` first stops every application in order.

## See also

- [IEx](03-iex.md)
- [Mix and projects](05-mix-and-projects.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)

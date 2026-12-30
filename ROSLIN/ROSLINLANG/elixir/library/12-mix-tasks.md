# Mix tasks

This chapter lists the tasks of `mix` in Elixir 1.20.5, by subject. `*Mix help` lists them, and `*Mix help TASK` describes one. Tasks marked *network* use the network.

## Projects

| Task | Does |
|---|---|
| `mix new PATH` | Creates a new project; `--sup` adds a supervisor, `--umbrella` makes an umbrella |
| `mix compile` | Compiles the project and its dependencies |
| `mix compile.elixir`, `compile.erlang`, `compile.yecc`, `compile.leex`, `compile.app`, `compile.protocols` | The parts of `mix compile` |
| `mix clean` | Removes the compiled files |
| `mix run [FILE]` | Starts the application and runs a script; `--no-halt` keeps it running |
| `mix eval EXPR` | Evaluates an expression with the application loaded, not started |
| `mix format` | Formats the source; `--check-formatted` fails if any would change |
| `mix xref` | Reports on the calls between modules |
| `mix app.start`, `mix app.config`, `mix app.tree` | Starts the application, loads its settings, prints its tree |
| `mix will_recompile` | Reports what the next compile will compile |
| `mix source MODULE` | Prints where a module or function is defined; new in 1.20 |
| `mix help [TASK]` | Lists or describes the tasks |
| `mix do TASK1 + TASK2` | Runs several tasks |
| `mix cmd COMMAND` | Runs a program, in an umbrella once in each application. Its option `--shell` needs a shell, which ROSLIN does not have |

## Tests

| Task | Does |
|---|---|
| `mix test` | Runs the tests; see [ExUnit](11-exunit.md#mix-test) |
| `mix test.coverage` | Joins the coverage of several runs |

## Dependencies

| Task | Does |
|---|---|
| `mix deps` | Lists the dependencies and their state |
| `mix deps.get` | Fetches them; *network* |
| `mix deps.update NAME`, `mix deps.update --all` | Fetches newer versions; *network* |
| `mix deps.compile` | Compiles them |
| `mix deps.clean NAME` | Removes their compiled files |
| `mix deps.unlock NAME` | Removes them from `mix.lock` |
| `mix deps.tree` | Prints them as a tree |
| `mix local.hex` | Installs Hex, which fetching from Hex needs; *network* |
| `mix local.rebar` | Installs rebar3, for dependencies built with it; *network* |
| `mix hex.*` | Hex's own tasks, once it is installed |

## Building

| Task | Does |
|---|---|
| `mix escript.build` | Builds the project as an escript, run by `*Escript` |
| `mix escript.install`, `escript.uninstall`, `escript` | Installs escripts in `MIX_HOME` |
| `mix archive.build`, `archive.install`, `archive.uninstall`, `archive` | Mix archives |
| `mix release` | Builds an OTP release; its start scripts need a shell, which ROSLIN does not have |
| `mix release.init` | Writes the release's templates |

## Profiling

| Task | Does |
|---|---|
| `mix profile.tprof`, `profile.eprof`, `profile.fprof`, `profile.cprof` | Profiles an expression, with OTP's profilers |

## IEx

`iex -S mix` starts IEx with the project compiled and its application started. It is not a task but the way to explore a project.

## Environments

The environment variable `MIX_ENV`, such as `test` or `prod`, chooses the build, which is `dev` if nothing says otherwise. `mix test` uses `test` by itself. On ROSLIN a variable set with `*Set` is a RISC OS system variable, which `mix` does not see, so name the environment in `mix.exs`:

```elixir
def cli do
  [default_env: :dev, preferred_envs: [release: :prod]]
end
```

`preferred_envs` gives the environment of single tasks, and `default_env` that of every other.

# Mix and projects

Mix is Elixir's build tool. It creates new projects, compiles them, runs their tests, fetches their packages and builds their escripts. Every Elixir program larger than a script is a mix project, which is a folder containing a file `mix.exs` that describes it. This chapter describes a project's layout, the common tasks, packages on ROSLIN, and `!Code`'s Elixir template. Every task is listed in [Mix tasks](../library/12-mix-tasks.md).

## A new project

```
*Dir /home/projects/elixir
*Mix new notes
*Dir notes
*Mix test
```

`mix new` creates:

```
notes/
  mix.exs              the project: its name, version, Elixir version and packages
  README.md
  .formatter.exs       the settings of mix format
  .gitignore
  lib/notes.ex         the module Notes
  test/test_helper.exs starts ExUnit
  test/notes_test.exs  a test of Notes
```

| Option | Creates |
|---|---|
| `--sup` | An application with a supervision tree: `lib/notes/application.ex` and the `mod:` entry in `mix.exs` |
| `--module NAME` | The main module under another name |
| `--app NAME` | The application under another name |
| `--umbrella` | An umbrella project, which contains several applications in `apps/` |

`!Code` and `*Project new elixir NAME` create a project from ROSLIN's own template, described [below](#the-elixir-template).

## mix.exs

```elixir
defmodule Notes.MixProject do
  use Mix.Project

  def project do
    [
      app: :notes,
      version: "0.1.0",
      elixir: "~> 1.20",
      start_permanent: Mix.env() == :prod,
      deps: deps()
    ]
  end

  def application do
    [extra_applications: [:logger], mod: {Notes.Application, []}]
  end

  defp deps do
    []
  end
end
```

| Key | Meaning |
|---|---|
| `app` | The application's name, an atom |
| `version` | Its version |
| `elixir` | The Elixir versions it needs |
| `deps` | Its packages. See [below](#packages) |
| `escript` | Settings for `mix escript.build`, such as `main_module:` |
| `elixirc_paths` | Where its source is, `["lib"]` by default |
| `extra_applications` | OTP applications it uses that are not packages, such as `:logger`, `:crypto`, `:inets` |
| `mod` | The module that starts its supervision tree |

## The common tasks

| Task | Does |
|---|---|
| `mix compile` | Compiles the project, and its packages, into `_build/dev` |
| `mix run` | Compiles, starts the application, and ends |
| `mix run FILE.exs` | Compiles, starts the application, and runs the script |
| `mix run --no-halt` | Compiles, starts the application, and keeps running |
| `mix test` | Compiles for `test` and runs `test/**/*_test.exs` |
| `iex -S mix` | Compiles, starts the application, and opens IEx inside it |
| `mix format` | Formats the source in the standard way |
| `mix deps.get` | Fetches the packages in `deps` |
| `mix escript.build` | Builds the project as an escript |
| `mix clean` | Removes the compiled files |
| `mix help`, `mix help TASK` | Lists the tasks, or describes one |

`MIX_ENV` chooses the environment: `dev` by default, `test` for `mix test`, `prod` for a build to install. Each has its own folder in `_build`.

Compiler errors and warnings are printed with the file and line:

```
    error: undefined variable "totl"
    │
 12 │     totl + 1
    │     ^^^^
    │
    └─ lib/notes.ex:12:5: Notes.total/1
```

`!Code` reads these and lists each as a problem.

## Packages

A package is named in `deps` with a version requirement, from Hex, Git, or a folder:

```elixir
defp deps do
  [
    {:jason, "~> 1.4"},
    {:notes_core, path: "../notes_core"},
    {:plug, git: "https://github.com/elixir-plug/plug.git", tag: "v1.16.0"}
  ]
end
```

On ROSLIN:

- **Hex needs installing, and the network.** Fetching from Hex needs Mix's Hex archive, which `mix local.hex` fetches into `MIX_HOME`. `mix deps.get` then fetches the packages over HTTPS. Both need the network. They check the servers' certificates against the system's store, which ROSLIN keeps with `!NetSurf` instead of in `/etc/ssl`, so tell Mix where it is, as [below](#certificates).
- **Path packages need nothing.** A package in a folder, `path:`, is compiled with the project and needs no network.
- **Pure Elixir and Erlang packages work.** Most packages are of this kind, for example Jason, Plug and Req.
- **Packages with native code do not.** A package with a NIF in C or Rust, or one built with `elixir_make` or `rustler`, cannot be used, because `!Erlang`'s emulator is one static program that loads no shared library. It fails when it is compiled or at its first call, with Erlang's `NIF library not loaded` error or similar.
- **Packages built by rebar3** need Mix's rebar3, which `mix local.rebar` fetches. It is an escript, which `!Erlang`'s `escript` runs.

`!Livebook`'s notebooks use `Mix.install/1` in the same way, with the same limits. See [Livebook](../riscos/05-livebook.md#packages-in-notebooks).

### Certificates

Mix and Hex read the variable `HEX_CACERTS_PATH` for the file of certificates that they trust. Mix evaluates the file `/home/.mix/config.exs` before every task, so set the variable there, once:

```elixir
import Config

System.put_env(
  "HEX_CACERTS_PATH",
  "/roslin/Apps/!NetSurf/Resources/ca-bundle.txt"
)
```

Without it, a task that fetches stops with `no_cacerts_found`. The Livebook service sets the variable itself. A script that calls `Mix.install/1` sets it with `System.put_env/2` first.

## Escripts

`mix escript.build` builds the project as one file, an escript, which `*Escript`, from `!Erlang`, runs. By default an escript built by mix contains Elixir, so it needs only `!Erlang` to run:

```elixir
def project do
  [app: :wc, version: "0.1.0", escript: [main_module: WC.CLI], deps: []]
end
```

```elixir
defmodule WC.CLI do
  def main(args) do
    Enum.each(args, fn f -> IO.puts("#{f}: #{length(String.split(File.read!(f)))} words") end)
  end
end
```

```
*Mix escript.build
*Escript wc /home/Documents/notes.txt
```

## Releases

`mix release` builds an OTP release: the application, its packages, Elixir and the emulator's settings, with start scripts. The start scripts need a command shell, so they cannot be run on ROSLIN. The Livebook service is a release, which `!Elixir`'s `livebook-server` starts without its script. Your own program is more simply run as an escript, or with `mix run --no-halt` in a task window.

## The elixir template

`!Code`'s *New project...* and `*Project new elixir NAME` create `Home.projects.elixir.NAME` from ROSLIN's template:

| File | Contains |
|---|---|
| `mix.exs` | The project: the application `NAME`, no packages |
| `lib/NAME.ex` | The module, with `greet/1`, `squares/1` and `main/0` |
| `main.exs` | What `!Code`'s Run runs: `mix run main.exs`, which calls `main/0` |
| `test/test_helper.exs`, `test/NAME_test.exs` | ExUnit, and two tests |
| `.formatter.exs` | The settings of `mix format` |
| `README` | What the project is |

It has no packages, so it builds without the network. A name is a letter followed by letters, digits and `_`. The module's name is the project's name with each part capitalised, so `note_keeper` has the module `NoteKeeper`.

## Projects in !Code

`!Code` treats a folder that contains a `mix.exs` as an Elixir project, and opens its `lib/APP.ex` first. It colours Elixir source: keywords, strings and heredocs, atoms, module attributes and module names. Ctrl-Shift-B builds with `mix compile`, and Ctrl-F5 runs `mix run main.exs`, or `mix run` if there is no `main.exs`, with the output in the Output tab. Each error and warning that `mix` reports is listed as a problem.

Double-clicking an Elixir file still runs it with `!Elixir`. To edit it, drag it to `!Code`.

## See also

- [Mix tasks](../library/12-mix-tasks.md)
- [ExUnit](../library/11-exunit.md)
- [Running programs](02-running-programs.md)

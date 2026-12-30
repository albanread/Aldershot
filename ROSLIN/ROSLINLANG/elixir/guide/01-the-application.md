# The !Elixir application

Elixir on ROSLIN is the application `!Elixir`. It contains Elixir 1.20.5, compiled for OTP 29, and a small ROSLIN program that replaces Elixir's start scripts. It runs on `!Erlang`. This chapter describes what is inside the application, what it sets up, its commands and file type, and how it finds `!Erlang`.

## What the application is

An [application directory](../glossary.md#a) is a directory whose name starts with `!`. `!Elixir` contains these objects:

| Object | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the Filer runs when it first shows the application. It defines the commands and the run action for Elixir files. |
| `!Run` | An Obey file that runs when you double-click the application. It opens IEx in a task window. |
| `!Sprites` | The application's icons, and those of the Elixir file type. |
| `bin/elixir`, `bin/iex`, `bin/mix`, `bin/elixirc` | One ROSLIN C program under four names. See [below](#the-start-program). |
| `bin/mix.exs` | Elixir's own `mix` script, which `bin/mix` runs. |
| `bin/livebook-server` | The program that runs the Livebook service. See [Livebook](../riscos/05-livebook.md). |
| `lib/elixir`, `lib/eex`, `lib/ex_unit`, `lib/iex`, `lib/logger`, `lib/mix` | Elixir's six applications, each with its `ebin` of compiled modules and its `lib` of source. |
| `VERSION`, `LICENSE` | The version, 1.20.5, and the licence. |

The compiled modules in `lib` are the project's own release for OTP 29, and are the same for both processors. They include their documentation, so IEx's `h` helper works for every Elixir module.

## What !Boot sets

| Variable | Value |
|---|---|
| `Elixir$Dir` | The application's directory |
| `Alias$Elixir` | `Run <Elixir$Dir>.bin.elixir %*0` |
| `Alias$IEx` | `Run <Elixir$Dir>.bin.iex %*0` |
| `Alias$Mix` | `Run <Elixir$Dir>.bin.mix %*0` |
| `Alias$Elixirc` | `Run <Elixir$Dir>.bin.elixirc %*0` |
| `Alias$@RunType_A68` | `TaskWindow "<Elixir$Dir>.bin.elixir %0" -name Elixir` |

It also loads the application's sprites, which include the icons of the Elixir file type.

## The commands

Each command works only after the Filer has seen `!Elixir`. A command typed in a [task window](../glossary.md#t) runs in that window.

### \*Elixir

```
*Elixir [option ...] [file.exs] [argument ...]
```

Runs an Elixir script, or the expressions given with `-e`. With no arguments it prints its usage. See [Running programs](02-running-programs.md#elixir).

```
*Elixir -e "IO.puts(6 * 7)"
42
```

### \*IEx

```
*IEx [option ...] [file.exs]
```

Starts IEx, the interactive shell. See [IEx](03-iex.md).

### \*Mix

```
*Mix [task] [argument ...]
```

Runs a task of `mix`, Elixir's build tool, in the project in the current directory, for example `*Mix new`, `*Mix compile`, `*Mix test` or `*Mix run`. See [Mix and projects](05-mix-and-projects.md).

### \*Elixirc

```
*Elixirc [option ...] file.ex ...
```

Compiles Elixir files to BEAM files. See [Running programs](02-running-programs.md#elixirc).

## Elixir files

Elixir source files have the RISC OS file type &A68, named `Elixir`, which is ROSLIN's own. A file has this type when its Linux name ends in `.ex` or `.exs`:

- `NAME.ex` is by convention a module to be compiled as part of a project.
- `NAME.exs` is by convention a script, run without being compiled to a file.

The two differ only in how they are used, and `elixir` runs either.

### Double-clicking an Elixir file

Double-clicking a file of type &A68 runs `Alias$@RunType_A68`, which opens a task window named `Elixir` and runs `bin/elixir` on the file. The window stays open at its `*` prompt when the script ends, so that the output can be read. A double-click passes no other arguments. To supply arguments, type the command in a task window.

`!Code` opens Elixir files for editing. Drag a file to `!Code`, or open its project there.

### Files from the network

A file of type &A68 inside the `Downloads` directory does not run when double-clicked. ROSLIN refuses to run a file of a type that runs code while it is there, and reports `This came from the network. Move it out of Downloads before you run it.`

## Double-clicking the application

`!Run` sets the same variables as `!Boot` and runs

```
TaskWindow "IEx %*0" -name Elixir -quit
```

which opens IEx in a task window named `Elixir`. The window closes when IEx ends.

## The start program

Elixir's own `elixir`, `iex`, `mix` and `elixirc` are shell scripts, and ROSLIN has no shell to run them. `!Elixir` provides one C program instead, which reads the same options as Elixir 1.20.5's script and behaves in the same way. Under each of its four names it starts as the corresponding script does:

| Name | Runs |
|---|---|
| `elixir` | Elixir's command-line interface with the arguments |
| `iex` | `elixir --no-halt --erl "-user elixir" +iex` with the arguments |
| `mix` | `elixir bin/mix.exs` with the arguments |
| `elixirc` | `elixir +elixirc` with the arguments |

It then runs `!Erlang`'s `erl` with `-noshell`, `-elixir_root` and `-pa` naming Elixir's `lib`, `-start_epmd false`, the words of `ELIXIR_ERL_OPTIONS`, the options given with `--erl`, and `-extra` with the arguments Elixir's own command-line interface reads.

It differs from the script in three ways:

- It always passes `-start_epmd false`, because nothing on ROSLIN starts Erlang's port mapper.
- `--cookie COOKIE` is not passed on as `-setcookie COOKIE`, where it would stay on the emulator's command line, which any process on the machine can read. The cookie is written instead to `.erlang.cookie`, readable by its owner alone, in a new folder under `TMPDIR` or `/tmp`, which is the emulator's `HOME`. The emulator then runs as a child, and the folder is removed when it ends. Signals sent to the start program are passed to the emulator.
- `--pipe-to` is refused, because it needs Erlang's `run_erl`, which needs a shell. A program that should run in the background should be a service instead.

If `ELIXIR_CLI_DRY_RUN` is set to anything, the start program prints the `erl` command line it would run, and stops.

## How it finds !Erlang

The start program looks for `!Erlang/bin/erl` in the folder that contains `!Elixir`, then in the folder that `ROSLIN_APPS` names, then in `/roslin/Apps`. If it finds none, it reports

```
elixir: !Erlang was not found beside !Elixir or in Apps: Elixir needs it
```

and stops with status 127. Keep `!Elixir` and `!Erlang` in the same folder, normally Apps.

`!Erlang` is described in the Erlang manual. Everything it says about the emulator, its flags and its limits applies to Elixir programs too.

## See also

- [Running programs](02-running-programs.md)
- [IEx](03-iex.md)
- [Mix and projects](05-mix-and-projects.md)

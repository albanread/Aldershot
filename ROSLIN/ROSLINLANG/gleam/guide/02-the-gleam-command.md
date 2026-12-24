# The gleam command

The Gleam compiler is one program with many commands. Each is typed after `*Gleam`, usually in a task window in a project's folder. This chapter describes each command, its common options, and the exit status.

## The commands

| Command | What it does |
|---|---|
| `gleam new NAME` | Creates a new project in a folder `NAME` |
| `gleam build` | Compiles the project and its packages |
| `gleam check` | Type-checks the project without generating code |
| `gleam run` | Compiles the project and runs its main function |
| `gleam test` | Compiles the project and runs its tests |
| `gleam dev` | Compiles the project and runs `dev/NAME_dev.gleam`'s main |
| `gleam shell` | Compiles the project and starts an Erlang shell with its modules loaded |
| `gleam format` | Formats Gleam source in the standard way |
| `gleam fix` | Rewrites code that uses deprecated syntax |
| `gleam add PACKAGE` | Adds a package to `gleam.toml` and fetches it |
| `gleam remove PACKAGE` | Removes a package |
| `gleam update` | Fetches the newest versions that `gleam.toml` allows |
| `gleam deps download`, `gleam deps list`, `gleam deps tree`, `gleam deps outdated` | Works with the project's packages |
| `gleam clean` | Removes the `build` folder |
| `gleam export erlang-shipment` | Writes the compiled program, ready to run, to `build/erlang-shipment` |
| `gleam export escript` | Writes the program as a single escript |
| `gleam export hex-tarball`, `package-interface`, `package-information` | Writes a package for Hex, or a description of the project in JSON |
| `gleam docs build` | Builds HTML documentation of the project in `build/dev/docs` |
| `gleam lsp` | Runs the language server, for an editor such as `!Code` |
| `gleam compile-package` | Compiles one package, for other build tools |
| `gleam publish`, `gleam hex ...` | Publishes to Hex, and manages a package there |
| `gleam print-config` | Prints the project's configuration |
| `gleam help COMMAND` | Describes a command |

## gleam new

```
*Gleam new NAME [--name PACKAGE] [--template erlang|javascript|lib] [--skip-git] [--skip-github]
```

Creates a folder `NAME` containing a new project:

```
NAME/
  gleam.toml          the project: its name, version and packages
  README.md
  .gitignore
  src/NAME.gleam      a main function that prints a greeting
  test/NAME_test.gleam  a test, with gleeunit
  .github/workflows/test.yml
```

The project's `gleam.toml` names two packages: `gleam_stdlib` and, for tests, `gleeunit`. Both are fetched from Hex when the project is first built. `--skip-github` omits the GitHub workflow, which is of no use on ROSLIN, and `--skip-git` omits the `.gitignore`.

A project's name consists of lower-case letters, digits and `_`, and starts with a letter. `!Code` and `*Project` create projects without packages. See [Task windows and !Code](04-task-windows-and-code.md#new-projects).

## gleam build

```
*Gleam build [--target erlang] [--warnings-as-errors] [--no-print-progress]
```

Fetches any missing packages, compiles them and the project, and writes the result in `build/dev/erlang`. Each package has a folder there with `ebin`, which holds its BEAM files and `.app` file, and `_gleam_artefacts`, the compiler's own files. Only what has changed since the last build is compiled again.

Errors and warnings are printed with the file, line and column, the source line, and a mark under the relevant text:

```
error: Type mismatch
  ┌─ /home/projects/gleam/hello/src/hello.gleam:4:3
  │
4 │   "not a number"
  │   ^^^^^^^^^^^^^^

Expected type:

    Int

Found type:

    String
```

`!Code` reads these reports and shows each as a problem in its list. [Error messages](../appendix/01-error-messages.md) lists the common ones.

## gleam check

Type-checks the project, as `build` does, without writing any code. It is quicker, and suits checking work in progress.

## gleam run

```
*Gleam run [--module MODULE] [--no-print-progress] [-- ARGUMENT ...]
```

Builds the project, then runs the `main` function of the module with the project's name, `src/NAME.gleam`. `--module` runs another module's `main` instead. The words after `--` are the program's arguments, which it can read with the `argv` package or with Erlang's `init:get_plain_arguments/0` through an external function.

The program runs in its own emulator, in the task window, with the terminal as its standard input and output. When `main` returns, the emulator stops, and so do any processes the program started. A server program, such as a service, prevents `main` from returning, for example with `process.sleep_forever()`.

## gleam test

Builds the project, including the `test` folder, and runs `test/NAME_test.gleam`'s `main`. With gleeunit, that `main` calls `gleeunit.main()`, which runs every public function in `test` whose name ends in `_test`, and reports each failure:

```gleam
import gleeunit

pub fn main() -> Nil {
  gleeunit.main()
}

pub fn add_test() {
  assert 1 + 1 == 2
}
```

A project without gleeunit can still have a test module whose `main` makes its own checks with `assert`.

## gleam shell

Builds the project and starts the Erlang shell, `erl`, with every package's `ebin` on its code path. Gleam modules are called there by their Erlang names. For example, `gleam/list` is `gleam@list`, and the project's `src/hello.gleam` is `hello`:

```
1> hello:main().
Hello from hello!
nil
```

The shell belongs to `!Erlang`, and the Erlang manual describes it.

## gleam format

```
*Gleam format [--check] [--stdin] [FILE_OR_FOLDER ...]
```

Formats Gleam source in the one standard way, in place. With no names, it formats `src` and `test`. `--check` changes nothing and fails if any file would change.

## gleam add and gleam remove

```
*Gleam add PACKAGE[@VERSION] ... [--dev]
*Gleam remove PACKAGE ...
```

`add` writes the package into `gleam.toml`'s `[dependencies]`, or `[dev_dependencies]` with `--dev`, chooses a version, records it in `manifest.toml`, and fetches it. The network must be reachable. [Projects and packages](03-projects-and-packages.md#packages) describes packages.

## gleam export

```
*Gleam export erlang-shipment
*Gleam export escript
```

`erlang-shipment` builds the project for production and writes `build/erlang-shipment`, which contains a folder for each package with its `ebin`, and a start script `entrypoint.sh`. ROSLIN cannot run the script, which needs a command shell, so `!Erlang`'s `erl-shipment` runs the shipment instead:

```
*Run <Erlang$Dir>.bin.erl-shipment build/erlang-shipment
```

This is how a service runs a Gleam program. See [Writing a service](../riscos/03-writing-a-service.md).

`escript` writes the whole program as one escript file, which `*Escript` runs.

## gleam lsp

Runs the language server on its standard input and output. It is started by an editor. `!Code` starts it for any folder that contains a `gleam.toml`, and shows its diagnostics, its hover information and its completions as you type.

## gleam clean

Removes the `build` folder. The next build compiles everything again and fetches nothing that is in the local package cache.

## Exit status

| Result | Status |
|---|---|
| The command succeeded | 0 |
| A compile error, a failed test, a package that cannot be fetched | 1 |
| `gleam run`: the program ended normally | 0 |
| `gleam run`: the program called `erlang:halt(N)` through an external | N |
| `gleam run`: the program panicked in its main process | 1, with the panic printed |

## Environment variables

| Variable | Meaning |
|---|---|
| `PATH` | Where `erl`, `erlc` and `escript` are found; `bin/gleam` puts `!Erlang`'s first |
| `ROSLIN_APPS` | A folder in which `bin/gleam` looks for `!Erlang`, after the one beside `!Gleam` |
| `HOME` | Where Gleam keeps its cache of packages fetched from Hex |
| `HEXPM_API_KEY`, `HEXPM_READ_API_KEY` | Keys for Hex, for publishing and for a higher rate of fetching |
| `ERL_FLAGS` | Flags for the emulator when `gleam run` or `gleam test` starts it |

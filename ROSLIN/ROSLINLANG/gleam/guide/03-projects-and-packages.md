# Projects and packages

Every Gleam program is a **project**, which is a folder with a `gleam.toml` file that names it and its source in `src`. A project can use **packages**, other projects published on Hex. This chapter describes a project's layout, its two settings files, where the build output is written, and how packages are fetched on ROSLIN.

## A project's layout

```
/home/projects/gleam/notes/
  gleam.toml              the project's name, version and packages
  manifest.toml           the exact versions of the packages, made by the build tool
  src/notes.gleam         the main module: its main function is the program's start
  src/notes/store.gleam   the module notes/store
  src/notes_ffi.erl       an Erlang module, compiled with the rest
  test/notes_test.gleam   the tests' main module
  dev/notes_dev.gleam     code for gleam dev, not part of the program
  priv/                   files the program reads at run time
  build/                  everything the build tool makes
```

| Folder | Contains |
|---|---|
| `src` | The program's modules. A file `src/a/b.gleam` is the module `a/b`. Erlang files (`.erl`, `.hrl`) here are compiled too |
| `test` | Modules used only by `gleam test` |
| `dev` | Modules used only by `gleam dev` |
| `priv` | Data files. The program finds the folder with `application.priv_directory` from `gleam_erlang` |
| `build` | The output. It can be removed at any time with `gleam clean` |

The module named after the project, `src/NAME.gleam`, contains the `main` function that `gleam run` calls and that an erlang-shipment runs.

## gleam.toml

```toml
name = "notes"
version = "1.0.0"
target = "erlang"
description = "A notes keeper"
licences = ["Apache-2.0"]

[dependencies]
gleam_stdlib = ">= 1.1.0 and < 2.0.0"
gleam_erlang = ">= 1.3.0 and < 2.0.0"

[dev_dependencies]
gleeunit = ">= 1.0.0 and < 2.0.0"
```

| Key | Meaning |
|---|---|
| `name` | The package's name: lower-case letters, digits and `_`. Required |
| `version` | Its version, as `MAJOR.MINOR.PATCH`. Required |
| `target` | `erlang` (the default) or `javascript`. On ROSLIN, `erlang` |
| `description`, `licences`, `repository`, `links` | For documentation and Hex |
| `gleam` | The versions of the compiler it needs, such as `">= 1.19.0"` |
| `[dependencies]` | The packages the program uses, each with a range of versions |
| `[dev_dependencies]` | Packages for tests and `dev` only |
| `[erlang]` | Erlang settings, such as `application_start_module` and `extra_applications` |
| `internal_modules` | Modules hidden from the package's documentation |

A version is given as a range, `">= 1.2.0 and < 2.0.0"`, or as an exact version, `"1.2.3"`. A package can also come from a folder, `notes_core = { path = "../notes_core" }`, or from Git, `{ git = "https://...", ref = "main" }`.

### The [erlang] section

```toml
[erlang]
extra_applications = ["inets", "ssl"]
application_start_module = "notes/app"
```

`extra_applications` names OTP applications the program uses, which are started before `main` runs. `application_start_module` names a module with a `start` function of OTP's application behaviour, for a program that is an OTP application with its own supervisor.

## manifest.toml

The build tool chooses one version of each package within the ranges of `gleam.toml`, and of the packages' own `gleam.toml` files, and writes them, each with a checksum, in `manifest.toml`. Later builds use exactly those versions until `gleam update` chooses again. Keep `manifest.toml` with the project, so that the project builds the same way everywhere, and do not edit it by hand.

ROSLIN's own services keep their `manifest.toml` beside their source. `!Backup`'s locks `gleam_stdlib` 1.1.0, `gleam_erlang` 1.3.0 and `gleam_otp` 1.3.0.

## The build folder

| Folder | Contains |
|---|---|
| `build/dev/erlang/PACKAGE/ebin` | The compiled modules of each package, and its `.app` file, for `gleam build`, `run` and `test` |
| `build/prod/erlang` | The same, compiled for production by `gleam export` |
| `build/erlang-shipment` | The program, ready to run, from `gleam export erlang-shipment` |
| `build/packages` | The packages' source, as fetched |
| `build/dev/docs` | Documentation, from `gleam docs build` |

## Packages

A package is a Gleam project, or an Erlang or Elixir one, published on Hex, `hex.pm`. The build tool fetches each package in `gleam.toml` the first time it builds, over HTTPS, and keeps a copy in its cache in `HOME`, so that another project using the same version does not fetch it again.

On ROSLIN:

- **Fetching needs the network.** `gleam add`, `gleam update` and the first build of a project with packages reach `hex.pm` and `repo.hex.pm`. Outbound connections are not filtered by ROSLIN's firewall.
- **A project without packages builds anywhere.** The projects that `!Code` creates, and `!Hello`, use no packages. They reach Erlang's own modules through external functions and need nothing from Hex. This is the way to work when the machine is offline.
- **Pure Gleam and Erlang packages work.** A package whose code is Gleam, or Erlang that the build tool compiles itself, compiles with the rest. A package that is built with `rebar3` cannot be compiled, because `!Erlang` has no `rebar3`.
- **Packages with native code do not.** A package that includes C or Rust, as a NIF, cannot be loaded, because `!Erlang`'s emulator is one static program that loads no shared library.

### The packages used most

| Package | Provides |
|---|---|
| `gleam_stdlib` | The standard library: lists, strings, dicts, results, options and the rest. See [The standard library](../library/01-the-standard-library.md) |
| `gleam_erlang` | Processes, subjects and selectors, atoms, nodes. See [gleam_erlang](../library/10-gleam-erlang.md) |
| `gleam_otp` | Actors and supervisors. See [gleam_otp](../library/11-gleam-otp.md) |
| `gleeunit` | Tests, for `gleam test` |
| `gleam_json`, `gleam_http`, `gleam_httpc`, `simplifile`, `argv` | JSON, HTTP types, an HTTP client, file access, command-line arguments; fetched from Hex, and not used by ROSLIN's own services |

## Working without packages

A program can do a great deal with no packages at all, by declaring the Erlang functions it needs as external functions:

```gleam
@external(erlang, "io", "put_chars")
fn put_chars(text: String) -> Nil

@external(erlang, "erlang", "integer_to_binary")
fn int_to_string(n: Int) -> String

pub fn main() {
  put_chars("6 times 7 is " <> int_to_string(6 * 7) <> "\n")
}
```

This is how `!Code`'s templates and `!Hello` are written. [Externals](../language/10-externals.md) describes external functions, and which Erlang functions suit which Gleam types.

## See also

- [The gleam command](02-the-gleam-command.md)
- [Task windows and !Code](04-task-windows-and-code.md)

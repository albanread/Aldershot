# The !Gleam application

Gleam on ROSLIN is the application `!Gleam`. It contains the Gleam compiler 1.19.2, a static 64-bit Linux program, and a small ROSLIN program that starts it. This chapter describes what is inside the application, what it sets up, the `*Gleam` command, and how the compiler finds Erlang.

## What the application is

An [application directory](../glossary.md#a) is a directory whose name starts with `!`. The desktop shows it as a single icon. `!Gleam` contains these objects:

| Object | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the Filer runs when it first shows the application. It defines `*Gleam`. |
| `!Run` | An Obey file that runs when you double-click the application. It opens a task window with the compiler's help. |
| `!Sprites` | The application's icons. |
| `bin/gleam` | ROSLIN's start program, which adds `!Erlang`'s programs to `PATH` and runs the compiler. |
| `bin/gleam-compiler` | The Gleam compiler, build tool, package manager, formatter and language server, in one Rust program. |

The compiler is built for both processors that ROSLIN runs on, `aarch64` and `x86_64`. Each build of ROSLIN includes the one that matches its processor. Its output, BEAM files for the Erlang emulator, is the same on both.

`!Gleam` does not contain Gleam's standard library. The library is a package, `gleam_stdlib`, which each project names in its `gleam.toml` and fetches from Hex, the package repository of the Erlang world. A project that names no packages, such as those that `!Code` creates, needs nothing from Hex. [Projects and packages](03-projects-and-packages.md) describes both kinds.

## What !Boot sets

The `!Boot` file runs once, when the Filer first shows the directory that contains `!Gleam`. It sets two [system variables](../glossary.md#s) and loads the application's sprites:

| Variable | Value |
|---|---|
| `Gleam$Dir` | The application's directory, from `<Obey$Dir>` |
| `Alias$Gleam` | `Run <Gleam$Dir>.bin.gleam %*0` |

Gleam's file type, &A69, is in ROSLIN's own table of file types, so `!Gleam` does not set it, and it sets no run action for Gleam files. `!Code` opens them when they are double-clicked. See [Task windows and !Code](04-task-windows-and-code.md).

## The \*Gleam command

### \*Gleam

```
*Gleam command [option ...] [argument ...]
```

Runs one of the compiler's commands. With no command, or with `--help`, it lists them. The words are passed to the compiler unchanged. [The gleam command](02-the-gleam-command.md) describes each command.

```
*Gleam --version
gleam 1.19.2
```

`*Gleam` works only after the Filer has seen `!Gleam`, because `!Boot` defines it. Most of its commands work on the project in the current directory, so it is normally typed in a task window after `*Dir` has selected the project's folder.

## Double-clicking the application

Double-clicking `!Gleam` runs its `!Run` file, which sets the same variables as `!Boot` and runs:

```
TaskWindow "Gleam --help" -name Gleam
```

The window shows the list of commands and stays open with ` (finished)` in its title. To use the commands, open your own task window and type them there.

## How the compiler finds Erlang

The Gleam compiler runs Erlang's programs, `erl`, `erlc` and `escript`, by name, to compile the Erlang modules of a project and to run a program. A program started on ROSLIN has a `PATH` that does not include `!Erlang`. `!Gleam`'s `bin/gleam` is therefore a small C program that:

1. finds its own location, and from that `!Gleam`;
2. looks for `!Erlang/bin/erl` in the folder that holds `!Gleam`, then in the folder that `ROSLIN_APPS` names, then in `/roslin/Apps`;
3. puts that `!Erlang/bin` first on `PATH`;
4. runs `bin/gleam-compiler` with the same arguments.

If it finds no `!Erlang`, it reports

```
gleam: !Erlang was not found beside !Gleam or in Apps: building for Erlang needs it
```

and still runs the compiler, so that commands that do not need Erlang, such as `gleam format` and `gleam --version`, work.

Keep `!Gleam` and `!Erlang` in the same folder, normally Apps.

## The file type

Gleam source files have the RISC OS file type &A69, named `Gleam`, which ROSLIN defines. A file has this type when its Linux name ends in `.gleam`. Unlike most ROSLIN types, Gleam's must come from the extension, because the compiler looks only for files named `NAME.gleam`. A Gleam file must therefore not have a `,a69` suffix. The Filer shows `hello.gleam` as `hello/gleam`.

## See also

- [The gleam command](02-the-gleam-command.md)
- [Projects and packages](03-projects-and-packages.md)
- The Erlang manual, for `!Erlang` itself

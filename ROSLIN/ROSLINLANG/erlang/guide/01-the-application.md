# The !Erlang application

Erlang on ROSLIN is the application `!Erlang`. It contains Erlang/OTP 29.1.2, built as static 64-bit Linux programs. This chapter describes what is inside the application, what it sets up when the desktop first sees it, and the commands it provides.

## What the application is

An [application directory](../glossary.md#a) is a directory whose name starts with `!`. The desktop shows it as a single icon. `!Erlang` is one. It is laid out like an OTP release on any system, with a few files added by ROSLIN:

| Object | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the Filer runs when it first shows the application. It defines the commands. |
| `!Run` | An Obey file that runs when you double-click the application. It opens a task window with the Erlang shell. |
| `!Sprites` | The application's icons. |
| `bin/erl` | ROSLIN's start program for the emulator, a small C program (see [below](#the-erl-program)). |
| `bin/erlc`, `bin/escript`, `bin/dialyzer`, `bin/typer`, `bin/ct_run`, `bin/erl_call` | OTP's own C programs: the compiler's front end, the script runner, the type checkers, the test runner and the remote call tool. Each runs the `erl` beside it. |
| `bin/erl-shipment` | The same program as `bin/erl`, under another name. It runs a Gleam program exported as an *erlang-shipment*, as a service does. |
| `bin/erl-service-shell` | The same program again. `*ServiceShell` runs it to open a shell in a running service. |
| `bin/epmd` | The Erlang port mapper. ROSLIN does not start it. See [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md). |
| `bin/start.boot`, `bin/start_clean.boot`, `bin/start_sasl.boot`, `bin/no_dot_erlang.boot` | The boot files, which list what the emulator loads and starts. |
| `erts-17.1.1` | The run-time system: the emulator `beam.smp`, `erlexec`, `erl_child_setup` and `inet_gethost`. |
| `lib` | OTP's applications, one directory each, such as `stdlib-8.1.1` and `kernel-11.0.4`. Each contains `ebin`, the compiled modules, and `src`, their source. |
| `releases` | The release's description, for OTP 29. |
| `usr` | The C headers and libraries for writing NIFs and C nodes. They are of little use on ROSLIN, because the emulator loads no NIF from a file. |

The emulator is built for both processors that ROSLIN runs on, `aarch64` and `x86_64`. Each build of ROSLIN includes the one for its processor. The compiled modules in `lib` are the same for both.

## What !Boot sets

The `!Boot` file runs once, when the Filer first shows the directory that contains `!Erlang`. It sets these [system variables](../glossary.md#s), and loads the application's sprites with `*IconSprites`:

| Variable | Value |
|---|---|
| `Erlang$Dir` | The application's directory, from `<Obey$Dir>` |
| `Alias$Erl` | `Run <Erlang$Dir>.bin.erl %*0` |
| `Alias$Erlc` | `Run <Erlang$Dir>.bin.erlc %*0` |
| `Alias$Escript` | `Run <Erlang$Dir>.bin.escript %*0` |
| `Alias$ServiceShell` | `Run <Erlang$Dir>.bin.erl-service-shell %*0` |

`%*0` stands for all the words that follow the command.

`!Erlang` sets no file type and no run action. Erlang source files, `NAME.erl`, and compiled modules, `NAME.beam`, have no file type of their own on ROSLIN, so the Filer shows them as Data. [File names and file types](../riscos/02-file-names-and-types.md#erlang-files) explains how to give a source file the Text type so that a double-click opens it in an editor.

## The commands

The four commands work only after the Filer has seen `!Erlang`, because `!Boot` defines them. Before that, the command line reports `File 'Erl' not found`.

Typed in a [task window](../glossary.md#t), each command runs its program in that window, with input and output on the window's terminal. Typed anywhere else, it starts the program as a separate process with no terminal, which suits only a program that needs no input and whose output does not matter.

### \*Erl

```
*Erl [emulator flag ...] [flag ...] [-extra argument ...]
```

Starts the emulator with the words that follow. With no words it starts the shell. The words are passed on unchanged, so every flag of OTP's `erl` works. [Running programs](02-running-programs.md#erl) lists the common ones.

```
*Erl -noshell -eval io:format(integer_to_list(6*7)),halt().
42
```

### \*Erlc

```
*Erlc [option ...] file ...
```

Compiles Erlang source files (`.erl`), and the other files that OTP's compiler accepts, such as `.yrl` parser descriptions and `.asn1` specifications. Each module is written as `NAME.beam` in the current directory, or in the directory that `-o` names. See [Running programs](02-running-programs.md#erlc).

### \*Escript

```
*Escript file [argument ...]
```

Runs an Erlang script, which is a text file whose `main/1` function is called with the arguments as a list of strings. See [Running programs](02-running-programs.md#escript).

### \*ServiceShell

```
*ServiceShell name
```

Opens an Erlang shell inside the running service `name`, when that service's description asks for Erlang distribution. See [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md#serviceshell).

## Double-clicking the application

Double-clicking `!Erlang` runs its `!Run` file. `!Run` sets the same variables as `!Boot` and then runs this command:

```
TaskWindow "Erl %*0" -name Erlang -quit
```

This opens a task window named `Erlang` that runs `*Erl` with no arguments, which starts the shell. The `-quit` option closes the window when the emulator ends, for example when you type `q().` [The shell](03-the-shell.md) describes how to use it.

## The erl program

On other systems OTP's `erl` is a shell script. It works out where OTP is installed, sets the variables `ROOTDIR`, `BINDIR`, `EMU` and `PROGNAME`, and runs `erlexec`, which starts the emulator. ROSLIN has no command shell to run such a script, so `!Erlang`'s `bin/erl` is a C program that does the same:

1. It finds its own location on the disc, and uses the directory above `bin` as `ROOTDIR`. `!Erlang` can therefore be moved anywhere.
2. It chooses the newest `erts-*` directory in `ROOTDIR` and sets `BINDIR` to its `bin`.
3. It sets `EMU` to `beam` and `PROGNAME` to the name it was run by.
4. If the process has a limit on its address space, as a service has, it adds the emulator flags `+MMscs` and `+MIscs` with a quarter and an eighth of that limit. Without them the emulator would ask for 1 GB of address space twice as it starts, and fail under a smaller limit.
5. It runs `erts-17.1.1/bin/erlexec` with the arguments it was given.

OTP's `erlc`, `escript`, `dialyzer`, `typer` and `ct_run` are C programs on every system. They find the `erl` beside them, so they work unchanged.

Called as `erl-shipment`, the same program runs a Gleam erlang-shipment, and called as `erl-service-shell` it opens a shell in a service. [Writing a service](../riscos/04-writing-a-service.md#gleam-and-elixir-services) and [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md) describe these.

## What is included

`!Erlang` contains the whole of OTP 29.1.2 except the parts that need a graphical toolkit or an outside library that ROSLIN lacks:

- Omitted: `wx`, and the tools built on it, `observer`, `debugger` and `et`; `jinterface`, which needs Java; and the ODBC driver.
- Included: `kernel`, `stdlib`, `compiler`, `sasl`, `crypto`, `public_key`, `ssl`, `ssh`, `inets`, `ftp`, `tftp`, `mnesia`, `os_mon`, `runtime_tools`, `tools`, `dialyzer`, `edoc`, `eunit`, `common_test`, `xmerl`, `syntax_tools`, `parsetools`, `asn1`, `diameter`, `eldap`, `megaco`, `snmp`, `reltool` and `erl_interface`.

`crypto` and `ssl` use OpenSSL, linked into the emulator. The emulator has no termcap library, but the shell works without it.

The documentation chunks that OTP can build into its modules are not included, so the shell's `h/1` and `h/2` find no documentation for OTP's modules. The source of every module is in its application's `src` directory.

[The application catalogue](../library/12-application-catalogue.md) lists every application with its version, and [Differences from standard Erlang](../appendix/02-differences.md) lists every way this build differs from OTP on Linux.

## No rebar3

`!Erlang` does not include `rebar3`, the build tool that most Erlang projects use, or `erlang.mk`. Programs are built with `erlc` directly, as [Editing and projects](05-editing-and-projects.md) describes. Gleam's build tool, in `!Gleam`, and Elixir's `mix`, in `!Elixir`, build projects for the same emulator.

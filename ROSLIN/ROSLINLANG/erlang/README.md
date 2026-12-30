# Erlang on ROSLIN

Erlang is a programming language for programs that run for a long time, do many things at once and keep working when parts of them fail. An Erlang program is made of many small processes that share no memory and talk to each other by sending messages. A process that fails ends alone, and another process, its supervisor, can start it again. Erlang has pattern matching, immutable data, functions as values and a large library, OTP, which contains the parts that most servers need: supervisors, servers, state machines, a database, networking and logging.

This manual describes Erlang as ROSLIN provides it. ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Terms from RISC OS and ROSLIN are explained in the [glossary](glossary.md).

## This implementation

ROSLIN's Erlang is the application `!Erlang`. It contains **Erlang/OTP 29.1.2**: the emulator (the BEAM) of ERTS 17.1.1, the standard library (STDLIB 8.1.1) and the other OTP applications, built from the unchanged OTP sources as static Linux programs for both of ROSLIN's processors, `aarch64` and `x86_64`. The emulator runs with its just-in-time compiler. The native parts that OTP usually loads from shared libraries, such as `crypto`'s and `asn1`'s, are linked into the emulator, because a ROSLIN program cannot load a shared library.

On ROSLIN:

- `*Erl` starts the Erlang shell, and runs programs. `*Erlc` compiles modules, and `*Escript` runs Erlang scripts.
- Double-clicking `!Erlang` opens the shell in a task window.
- OTP's `erl` is a shell script on other systems. ROSLIN has no command shell of that kind, so `!Erlang`'s `erl` is a small C program that does the same work.
- Erlang is the language under ROSLIN's services. The service manager runs Erlang programs, and programs in Gleam and Elixir, which run on the same emulator. `*ServiceShell` opens a shell inside a running service.
- ROSLIN's own module, `riscos_file`, reads and sets a file's RISC OS access byte.
- Erlang's distribution, by which separate Erlang systems talk to each other, is off unless a program requests it, and a service has it only on the machine's own loopback address.

The language and the libraries are standard Erlang/OTP 29. A program that runs under OTP 29 on Linux runs here, unless it needs one of the few applications this build omits or starts other programs through a command shell. [Differences from standard Erlang](appendix/02-differences.md) lists them.

## A first program

Save these lines in a file named `hello.erl`:

```erlang
-module(hello).
-export([start/0]).

start() ->
    io:format("Hello from Erlang/OTP ~s~n", [erlang:system_info(otp_release)]),
    [io:format("~p squared is ~p~n", [N, N * N]) || N <- lists:seq(1, 5)],
    ok.
```

Then enter these commands in a task window, in the directory that contains the file:

```
*Erlc hello.erl
*Erl -noshell -s hello start -s init stop
```

`*Erlc` creates `hello.beam`, and `*Erl` runs `hello:start()`, prints the greeting and the squares, and stops. [A first session](guide/06-tutorial.md) goes further, step by step.

## How this manual is arranged

The manual has five parts.

### Using Erlang

How to run Erlang on ROSLIN, and how to work with it.

- [The !Erlang application](guide/01-the-application.md): what is in the application, its commands and where OTP lives.
- [Running programs](guide/02-running-programs.md): `erl`, `erlc` and `escript`, their options and the exit status.
- [The shell](guide/03-the-shell.md): the interactive shell, its commands, and the break menu.
- [Task windows](guide/04-task-windows.md): the terminal that Erlang runs in, its keys, Escape and closing.
- [Editing and projects](guide/05-editing-and-projects.md): editors, `!Code`, and laying out a program of several modules.
- [A first session](guide/06-tutorial.md): from the shell to a supervised process.

### Language reference

The language itself.

- [Lexical structure](language/01-lexical-structure.md): characters, comments, names, literals and separators.
- [Data types](language/02-data-types.md): numbers, atoms, binaries, tuples, lists, maps, funs and the rest, and the order of terms.
- [Pattern matching](language/03-pattern-matching.md): patterns, the match operator and guards.
- [Expressions](language/04-expressions.md): operators, comprehensions and their precedence.
- [Functions and modules](language/05-functions-and-modules.md): clauses, funs, recursion, attributes and exports.
- [Control flow](language/06-control-flow.md): `case`, `if`, `maybe`, blocks and `receive`.
- [Processes](language/07-processes.md): `spawn`, messages, links, monitors and names.
- [Errors and exceptions](language/08-errors-and-exceptions.md): the three classes, `try`, `catch` and stack traces.
- [Records and the preprocessor](language/09-records-and-macros.md): records, macros and include files.
- [Types and specifications](language/10-types-and-specs.md): `-type`, `-spec`, opaque and nominal types, and Dialyzer.

### Library reference

The most used parts of OTP.

- [The erlang module](library/01-erlang-module.md): the built-in functions.
- [Lists](library/02-lists.md): the `lists` module.
- [Strings and binaries](library/03-strings-and-binaries.md): `string`, `unicode`, `binary` and conversions.
- [Maps and other collections](library/04-maps-and-collections.md): `maps`, `proplists`, `sets`, `gb_trees`, `queue` and `array`.
- [Input, output and formatting](library/05-io-and-formatting.md): `io`, `io_lib` and the format directives.
- [Files](library/06-files.md): `file`, `filename` and `filelib`.
- [The system and time](library/07-os-and-time.md): `os`, `init`, `timer`, `calendar` and the clocks.
- [ETS and Mnesia](library/08-ets-and-mnesia.md): tables in memory and the database.
- [OTP behaviours](library/09-otp-behaviours.md): `gen_server`, `supervisor`, `gen_statem` and applications.
- [Networking](library/10-networking.md): `gen_tcp`, `gen_udp`, `inet`, `ssl` and `httpc`.
- [Other modules](library/11-other-modules.md): `json`, `re`, `rand`, `crypto`, `base64`, `zlib` and `logger`.
- [The application catalogue](library/12-application-catalogue.md): every OTP application in `!Erlang`, and those it lacks.

### RISC OS and ROSLIN

How an Erlang program reaches the system around it.

- [Erlang on ROSLIN](riscos/01-erlang-on-roslin.md): what an Erlang program can and cannot reach.
- [File names and file types](riscos/02-file-names-and-types.md): Linux paths and RISC OS names, file types, and the `riscos_file` module.
- [The environment and processes](riscos/03-environment-and-processes.md): environment variables, exit statuses, signals and other programs.
- [Writing a service](riscos/04-writing-a-service.md): a program the service manager runs, its sockets, readiness, status and log.
- [Distribution and \*ServiceShell](riscos/05-distribution-and-service-shell.md): Erlang nodes on ROSLIN, and a shell inside a running service.
- [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md): who can reach a program's ports, and what Erlang has of the desktop.

### Appendices

- [Error messages](appendix/01-error-messages.md)
- [Differences from standard Erlang](appendix/02-differences.md)
- [Limits](appendix/03-limits.md)
- [Reserved words and operators](appendix/04-reserved-words-and-operators.md)

## Conventions

- Code, names and file paths are shown `like this`.
- A function is named with its module and arity, the number of its arguments. For example, `lists:map/2` takes two.
- Commands typed at ROSLIN's command line start with `*`, as in `*Erl`. In a task window, the `*` can be omitted.
- In shell examples, `1>` is Erlang's prompt, and the line after an expression is what the shell prints.
- Comments in examples, after `%`, show what an expression returns.
- File paths in examples, such as `/home/Documents`, stand for places in your own home directory.

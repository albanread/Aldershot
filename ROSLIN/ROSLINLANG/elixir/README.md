# Elixir on ROSLIN

Elixir is a dynamic, functional language for the Erlang virtual machine. It has a friendly syntax, pattern matching, immutable data, and macros that let libraries extend the language. An Elixir program runs on the same emulator as Erlang, with Erlang's cheap processes, its supervisors and all of OTP, and can call any Erlang module directly. Elixir adds its own build tool, `mix`, its own test framework, ExUnit, and an interactive shell, IEx.

This manual describes Elixir as ROSLIN provides it. ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Terms from RISC OS and ROSLIN are explained in the [glossary](glossary.md).

## This implementation

ROSLIN's Elixir is the application `!Elixir`. It contains **Elixir 1.20.5**, the project's own compiled release for OTP 29, which runs on `!Erlang`'s emulator, Erlang/OTP 29.1.2. `!Elixir` needs `!Erlang` beside it in Apps. Its BEAM files are the same for both of ROSLIN's processors, but its start programs are built for each.

On ROSLIN:

- `*Elixir` runs Elixir scripts and expressions, `*IEx` starts the interactive shell, `*Mix` runs the build tool, and `*Elixirc` compiles files.
- Double-clicking `!Elixir` opens IEx in a task window.
- Elixir files, `.ex` and `.exs`, have ROSLIN's own RISC OS file type &A68, `Elixir`, and double-clicking one runs it.
- `!Code` edits, builds, runs and tests Elixir projects, and creates new ones in `Home.projects.elixir`.
- Elixir's own `elixir`, `iex` and `mix` are shell scripts. ROSLIN has no command shell of that kind, so `!Elixir` replaces them with one small C program that does the same work and keeps a node's cookie off every command line.
- Livebook, the notebook application written in Elixir, runs as a service on `!Elixir`, and `!Livebook` opens it in `!Browser`.

The language and its libraries are standard Elixir 1.20. A program that runs under Elixir 1.20 on OTP 29 on Linux runs here, unless it needs a package with native code, or starts other programs through a command shell. [Differences from standard Elixir](appendix/02-differences.md) lists what differs.

## A first program

Save this as `hello.exs`, and double-click it:

```elixir
name = IO.gets("What is your name? ") |> String.trim()
IO.puts("Hello, #{name}! This is Elixir #{System.version()} on OTP #{System.otp_release()}.")

for n <- 1..5 do
  IO.puts("#{n} squared is #{n * n}")
end
```

A task window opens, asks for your name, and prints the greeting and the squares. [A first session](guide/06-tutorial.md) goes further, step by step.

## How this manual is arranged

The manual has five parts.

### Using Elixir

- [The !Elixir application](guide/01-the-application.md): what is in the application, its commands and file type, and how it finds `!Erlang`.
- [Running programs](guide/02-running-programs.md): `elixir` and `elixirc`, their options, scripts and the exit status.
- [IEx](guide/03-iex.md): the interactive shell, its helpers, and the break menu.
- [Task windows](guide/04-task-windows.md): the terminal that Elixir runs in, its keys, Escape and closing.
- [Mix and projects](guide/05-mix-and-projects.md): `mix`, a project's layout, packages, and `!Code`'s template.
- [A first session](guide/06-tutorial.md): from IEx to a supervised server.

### Language reference

- [Syntax and literals](language/01-syntax-and-literals.md): names, comments, literals and the shape of code.
- [Basic types](language/02-basic-types.md): numbers, atoms, strings, lists, tuples, maps and the rest.
- [Pattern matching](language/03-pattern-matching.md): `=`, patterns, the pin operator and guards.
- [Operators](language/04-operators.md): every operator and its precedence.
- [Control flow](language/05-control-flow.md): `case`, `cond`, `if`, `with` and `receive`.
- [Modules and functions](language/06-modules-and-functions.md): `defmodule`, `def`, anonymous functions, the capture operator, attributes, `alias`, `import` and `require`.
- [Structs and protocols](language/07-structs-and-protocols.md): structs, protocols and behaviours.
- [Processes](language/08-processes.md): `spawn`, `send`, `receive`, links and monitors.
- [Errors](language/09-errors.md): `raise`, `try`, `rescue`, `throw` and `exit`.
- [Comprehensions and sigils](language/10-comprehensions-and-sigils.md): `for`, and the `~` sigils.
- [Macros and quoting](language/11-macros-and-quoting.md): `quote`, `unquote`, `defmacro` and `use`.
- [Typespecs and the type system](language/12-typespecs-and-types.md): `@spec`, `@type`, and Elixir 1.20's type checking.

### Library reference

- [Kernel](library/01-kernel.md): the functions and macros every module has.
- [Numbers](library/02-numbers.md): `Integer` and `Float`.
- [Strings](library/03-strings.md): `String`, and charlists.
- [Lists, tuples and keywords](library/04-lists-tuples-keywords.md)
- [Maps and sets](library/05-maps-and-sets.md): `Map` and `MapSet`.
- [Enum and Stream](library/06-enum-and-stream.md)
- [IO, File and Path](library/07-io-file-path.md)
- [System and time](library/08-system-and-time.md): `System`, `DateTime`, `Date`, `Time` and `Duration`.
- [Processes and OTP](library/09-processes-and-otp.md): `Process`, `Task`, `Agent`, `GenServer`, `Supervisor` and `Registry`.
- [Other modules](library/10-other-modules.md): `Regex`, `JSON`, `Base`, `URI`, `OptionParser`, `Logger` and more.
- [ExUnit](library/11-exunit.md): tests.
- [Mix tasks](library/12-mix-tasks.md): every task of `mix`.

### RISC OS and ROSLIN

- [Elixir on ROSLIN](riscos/01-elixir-on-roslin.md): what an Elixir program can and cannot reach.
- [Files and file types](riscos/02-files-and-file-types.md): Linux paths and RISC OS names, file types, and file access.
- [The environment and processes](riscos/03-environment-and-processes.md): variables, exit statuses, signals and other programs.
- [Writing a service](riscos/04-writing-a-service.md): an Elixir program as a service.
- [Livebook](riscos/05-livebook.md): the notebook service, and `!Livebook`.
- [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md)

### Appendices

- [Exceptions and messages](appendix/01-exceptions-and-messages.md)
- [Differences from standard Elixir](appendix/02-differences.md)
- [Reserved words and operators](appendix/03-reserved-words-and-operators.md)

## Conventions

- Code, names and file paths are shown `like this`.
- A function is named with its module and arity: `Enum.map/2` takes two arguments.
- Commands typed at ROSLIN's command line start with `*`, as in `*IEx`. In a task window, the `*` can be omitted.
- In IEx examples, `iex>` is the prompt, and the line after an expression is what IEx prints.
- Comments in examples, after `#`, show what an expression returns.
- File paths in examples, such as `/home/Documents`, stand for places in your own home directory.

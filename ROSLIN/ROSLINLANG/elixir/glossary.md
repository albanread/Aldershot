# Glossary

This glossary defines the terms used in this manual, from Elixir, from Erlang, from RISC OS and from ROSLIN. The entries are in alphabetical order, ignoring a leading `!`, `*`, `&` or `_`. Each entry links to the chapter that covers its term.

## A

**Access attributes.** RISC OS's permissions on a file: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits and the extended attribute `user.riscos.attr`. See [Files and file types](riscos/02-files-and-file-types.md#file-access).

**Agent.** A process that holds a value, from the `Agent` module. See [Processes and OTP](library/09-processes-and-otp.md#agent).

**Alias.** In Elixir, a module's name, and the directive `alias` that shortens one. In RISC OS, a `*` command defined in a system variable named `Alias$Name`, such as `*IEx`. See [Modules and functions](language/06-modules-and-functions.md#alias) and [The !Elixir application](guide/01-the-application.md#what-boot-sets).

**Application (OTP).** A group of modules with a supervision tree, started and stopped as one. A mix project is one. See [Processes and OTP](library/09-processes-and-otp.md#applications).

**Application directory.** A RISC OS directory whose name starts with `!`, such as `!Elixir`. See [The !Elixir application](guide/01-the-application.md).

**Arity.** The number of arguments a function takes. See [Modules and functions](language/06-modules-and-functions.md#functions).

**Atom.** A constant whose value is its name, such as `:ok`. See [Basic types](language/02-basic-types.md#atoms).

## B

**BEAM.** The Erlang virtual machine, which runs Elixir programs. See [Elixir on ROSLIN](riscos/01-elixir-on-roslin.md).

**Behaviour.** A set of functions a module promises to define, such as `GenServer`'s callbacks. See [Structs and protocols](language/07-structs-and-protocols.md#behaviours).

**Binary.** A sequence of bytes. An Elixir string is a binary. See [Basic types](language/02-basic-types.md#binaries).

**!Boot.** An Obey file that the Filer runs when it first sees an application. See [The !Elixir application](guide/01-the-application.md#what-boot-sets).

## C

**Capture.** The `&` operator, which creates a function from a named one or an expression. See [Modules and functions](language/06-modules-and-functions.md#the-capture-operator).

**Cell.** The part of the system that the service manager arranges for one service. See [Writing a service](riscos/04-writing-a-service.md#what-the-manager-gives-it).

**Charlist.** A list of code points, Erlang's form of string, written `~c"..."`. See [Basic types](language/02-basic-types.md#charlists).

**Cookie.** The shared password two Erlang nodes must have to connect. `!Elixir` keeps it in a file. See [The !Elixir application](guide/01-the-application.md#the-start-program).

## D

**Description.** A service's `!Service` file. See [Writing a service](riscos/04-writing-a-service.md#the-description).

**Distribution.** Erlang's way for nodes to communicate. On ROSLIN it works on loopback only. See [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md#distribution).

## E

**Escript.** A program in a single file that `!Erlang`'s `escript` runs. `mix escript.build` creates one with Elixir inside. See [Mix and projects](guide/05-mix-and-projects.md#escripts).

**ExUnit.** Elixir's test framework. See [ExUnit](library/11-exunit.md).

## F

**File type.** A 12-bit number RISC OS gives each file. Elixir files are &A68. See [Files and file types](riscos/02-files-and-file-types.md#file-types).

**Firewall.** ROSLIN's filter on what other machines may send to this one. See [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md#the-firewall).

## G

**GenServer.** OTP's server behaviour, in Elixir. See [Processes and OTP](library/09-processes-and-otp.md#genserver).

**Grapheme.** What a reader sees as one character. See [Strings](library/03-strings.md).

**Guard.** A test after `when`. See [Pattern matching](language/03-pattern-matching.md#guards).

## H

**Hex.** The package repository of the Erlang world. See [Mix and projects](guide/05-mix-and-projects.md#packages).

## I

**IEx.** Elixir's interactive shell. See [IEx](guide/03-iex.md).

**Iodata.** A nested list of binaries and bytes, written out as if joined. See [Strings](library/03-strings.md#io-data).

## K

**Keyword list.** A list of `{atom, value}` pairs, written `[key: value]`. See [Lists, tuples and keywords](library/04-lists-tuples-keywords.md#keyword).

## L

**Livebook.** The notebook application written in Elixir, run on ROSLIN as a service. See [Livebook](riscos/05-livebook.md).

**LiveMD.** ROSLIN's file type &A6A, for Livebook's notebooks. See [Livebook](riscos/05-livebook.md#opening-a-notebook-file).

## M

**Macro.** A function that runs when code is compiled, taking and returning code. See [Macros and quoting](language/11-macros-and-quoting.md).

**Mix.** Elixir's build tool. See [Mix and projects](guide/05-mix-and-projects.md).

**Module.** A named group of functions, defined with `defmodule`. See [Modules and functions](language/06-modules-and-functions.md).

## N

**NIF.** A function written in C and linked into the emulator. Only `!Erlang`'s own can be used on ROSLIN. See [Files and file types](riscos/02-files-and-file-types.md#file-access).

**Node.** A running emulator with a name, which can take part in distribution. See [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md#distribution).

## O

**Obey file.** A RISC OS file of `*` commands. See [The !Elixir application](guide/01-the-application.md).

## P

**Pattern.** A form matched against a value, binding variables. See [Pattern matching](language/03-pattern-matching.md).

**Pin.** The `^` operator, which matches a variable's current value. See [Pattern matching](language/03-pattern-matching.md#rebinding-and-the-pin-operator).

**Pipe.** The `|>` operator. See [Operators](language/04-operators.md#the-pipe).

**Process.** The emulator's unit of concurrency. See [Processes](language/08-processes.md).

**Protocol.** A function whose implementation depends on its argument's type. See [Structs and protocols](language/07-structs-and-protocols.md#protocols).

## R

**riscos_file.** ROSLIN's NIF for a file's RISC OS access byte. See [Files and file types](riscos/02-files-and-file-types.md#file-access).

**!Run.** An Obey file that runs when an application is double-clicked. See [The !Elixir application](guide/01-the-application.md#double-clicking-the-application).

## S

**Script.** An `.exs` file, run without being compiled to a file. See [Running programs](guide/02-running-programs.md#scripts).

**Service.** A program the service manager runs in the background. See [Writing a service](riscos/04-writing-a-service.md).

**Service manager.** `roslin-services`, the program that runs ROSLIN's services. See [Writing a service](riscos/04-writing-a-service.md).

**Sigil.** A literal starting with `~`, such as `~r/.../`. See [Comprehensions and sigils](language/10-comprehensions-and-sigils.md#sigils).

**Stream.** A lazy enumerable. See [Enum and Stream](library/06-enum-and-stream.md#stream).

**Struct.** A map with a fixed set of fields and a name. See [Structs and protocols](language/07-structs-and-protocols.md#structs).

**Supervisor.** A process that starts others and restarts them when they fail. See [Processes and OTP](library/09-processes-and-otp.md#supervisor).

**System variable.** A named value kept by RISC OS, such as `Elixir$Dir`. See [The environment and processes](riscos/03-environment-and-processes.md#environment-variables).

## T

**Task.** A process that does one piece of work, from `Task`. See [Processes and OTP](library/09-processes-and-otp.md#task).

**Task window.** A window that runs a command line inside the desktop. See [Task windows](guide/04-task-windows.md).

**Type checker.** The part of Elixir's compiler that infers types and reports code that cannot work. See [Typespecs and the type system](language/12-typespecs-and-types.md#the-type-checker).

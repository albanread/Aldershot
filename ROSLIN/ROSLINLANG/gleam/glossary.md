# Glossary

This glossary defines the terms used in this manual, from Gleam, from Erlang, from RISC OS and from ROSLIN. The entries are in alphabetical order, ignoring a leading `!`, `*`, `&` or `_`. Each entry links to the chapter that covers its term.

## A

**Access attributes.** RISC OS's permissions on a file: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits and the extended attribute `user.riscos.attr`. See [Files and the Erlang side](riscos/02-files-and-the-erlang-side.md#the-riscos_file-module).

**Actor.** A process that holds a state and handles messages one at a time, from `gleam_otp`. See [gleam_otp](library/11-gleam-otp.md#actors).

**Alias.** A RISC OS `*` command defined as text in a system variable named `Alias$Name`. `*Gleam` is an alias that `!Boot` sets. See [The !Gleam application](guide/01-the-application.md#what-boot-sets).

**Application directory.** A RISC OS directory whose name starts with `!`, such as `!Gleam`. The desktop shows it as one icon. See [The !Gleam application](guide/01-the-application.md).

## B

**BEAM.** The Erlang virtual machine, which runs Gleam programs, and the name of its compiled files. See [Gleam on ROSLIN](riscos/01-gleam-on-roslin.md).

**Bit array.** Binary data, written `<<...>>`. See [Bit arrays](language/11-bit-arrays.md).

**Block.** A sequence of expressions in braces, whose value is that of the last. See [Expressions and operators](language/03-expressions-and-operators.md#blocks).

**!Boot.** An Obey file inside an application directory that the Filer runs when it first sees the application. See [The !Gleam application](guide/01-the-application.md#what-boot-sets).

## C

**Capture.** A function made from a call with `_` in place of one argument. See [Functions](language/04-functions.md#function-captures).

**Cell.** The part of the system that the service manager arranges for one service. See [Writing a service](riscos/03-writing-a-service.md#what-the-manager-gives-it).

**Constructor.** The name of a custom type's variant, which creates a value of that variant. See [Custom types](language/06-custom-types.md).

**Custom type.** A type that you define, with one or more variants. See [Custom types](language/06-custom-types.md).

## D

**Decoder.** A description of how to read a typed value from a `Dynamic` one. See [Dynamic data and decoding](library/08-dynamic-and-decode.md).

**Description.** A service's `!Service` file, which tells the service manager how to run it. See [Writing a service](riscos/03-writing-a-service.md#the-description-in-full).

**Dynamic.** The type of a value whose type is not known when compiling. See [Dynamic data and decoding](library/08-dynamic-and-decode.md).

## E

**erl-shipment.** `!Erlang`'s program that runs an erlang-shipment, as a service's `run` line does. See [Writing a service](riscos/03-writing-a-service.md#how-erl-shipment-runs-it).

**Erlang-shipment.** A Gleam program compiled and laid out to run, made by `gleam export erlang-shipment`. See [The gleam command](guide/02-the-gleam-command.md#gleam-export).

**Exhaustive.** A `case` whose patterns cover every possible value, as the compiler requires. See [Case and patterns](language/05-case-and-patterns.md#exhaustiveness).

**External.** A function or type implemented in Erlang and declared in Gleam with `@external`. See [Externals](language/10-externals.md).

## F

**File type.** A 12-bit number that RISC OS assigns to each file. ROSLIN keeps it in the file's name. Gleam files are &A69. See [Files and the Erlang side](riscos/02-files-and-the-erlang-side.md#file-names-and-types).

**Firewall.** ROSLIN's filter on what other machines may send to this one. See [Logs, ports, the firewall and the desktop](riscos/05-logs-ports-firewall-desktop.md#the-firewall).

## G

**gleam.toml.** A project's file of settings: its name, version and packages. See [Projects and packages](guide/03-projects-and-packages.md#gleamtoml).

**Grapheme.** What a reader sees as one character, which may be several Unicode code points. See [String](library/03-string.md).

**Guard.** A test after `if` in a `case` clause. See [Case and patterns](language/05-case-and-patterns.md#guards).

## H

**Hex.** The package repository of the Erlang world, `hex.pm`, from which Gleam fetches packages. See [Projects and packages](guide/03-projects-and-packages.md#packages).

**Home.** Your home directory, `/home` in Linux. See [Files and the Erlang side](riscos/02-files-and-the-erlang-side.md).

## L

**Label.** A name for a function's argument that callers can use. See [Functions](language/04-functions.md#labelled-arguments).

**Language server.** `gleam lsp`, which provides `!Code` with its diagnostics and completions. See [Task windows and !Code](guide/04-task-windows-and-code.md#in-code).

## M

**manifest.toml.** The file in which the build tool records the exact versions of a project's packages. See [Projects and packages](guide/03-projects-and-packages.md#manifesttoml).

**Module.** A Gleam source file, named by its path. See [Modules and imports](language/07-modules-and-imports.md).

## N

**NIF.** A function written in C and linked into the Erlang emulator, such as `riscos_file`'s. See [Files and the Erlang side](riscos/02-files-and-the-erlang-side.md#the-riscos_file-module).

## O

**Obey file.** A RISC OS file of `*` commands. `!Boot` and `!Run` are Obey files. See [The !Gleam application](guide/01-the-application.md).

**Opaque type.** A public type whose constructors only its own module can use. See [Custom types](language/06-custom-types.md#opaque-types).

**Option.** The type `Option(a)`: `Some(a)` or `None`. See [Result, Option and Order](library/06-result-option-order.md#option).

## P

**Package.** A project published on Hex, which other projects use. See [Projects and packages](guide/03-projects-and-packages.md#packages).

**Panic.** The stopping of a process by `panic`, by a failed `let assert` or `assert`, or by reaching a `todo`. See [let, assert and use](language/08-let-assert-and-use.md#what-a-panic-does).

**Pipe.** The operator `|>`, which passes a value as a call's first argument. See [Expressions and operators](language/03-expressions-and-operators.md#the-pipe).

**Prelude.** The types and values every module has without an import. See [The standard library](library/01-the-standard-library.md#the-prelude).

**Process.** Erlang's unit of concurrency, which Gleam uses through `gleam_erlang`. See [gleam_erlang](library/10-gleam-erlang.md#processes).

**Project.** A folder with a `gleam.toml` and its source. See [Projects and packages](guide/03-projects-and-packages.md).

## R

**Result.** The type `Result(value, error)`: `Ok(value)` or `Error(error)`. See [Result, Option and Order](library/06-result-option-order.md#result).

**riscos_file.** ROSLIN's own NIF, which reads and sets a file's RISC OS access byte. See [Files and the Erlang side](riscos/02-files-and-the-erlang-side.md#the-riscos_file-module).

**!Run.** An Obey file inside an application directory that runs when the application is double-clicked. See [The !Gleam application](guide/01-the-application.md#double-clicking-the-application).

## S

**Selector.** A way to wait for messages from several subjects at once. See [gleam_erlang](library/10-gleam-erlang.md#selectors).

**Service.** A program that the service manager runs in the background. See [Writing a service](riscos/03-writing-a-service.md).

**Service manager.** `roslin-services`, the program that runs ROSLIN's services. See [Writing a service](riscos/03-writing-a-service.md).

**Subject.** A typed channel to a process, from `gleam_erlang`. See [gleam_erlang](library/10-gleam-erlang.md#subjects).

**Supervisor.** A process that starts others and restarts them when they fail. See [gleam_otp](library/11-gleam-otp.md#supervisors).

## T

**Tail call.** A call that is the last thing a function does, and so does not grow the stack. See [Functions](language/04-functions.md#recursion).

**Task window.** A window that runs a command line inside the desktop. See [Task windows and !Code](guide/04-task-windows-and-code.md#in-a-task-window).

**Type variable.** A lower-case name in a type that stands for any type. See [Generics and type inference](language/09-generics-and-inference.md#type-variables).

## U

**use.** An expression that passes the rest of a block to a function as a callback. See [let, assert and use](language/08-let-assert-and-use.md#use).

## V

**Variant.** One of the alternatives of a custom type. See [Custom types](language/06-custom-types.md).

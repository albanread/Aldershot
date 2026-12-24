# Glossary

This glossary defines the terms used in this manual, from Erlang, from RISC OS and from ROSLIN. The entries are in alphabetical order, ignoring a leading `!`, `*`, `&` or `_`. Each entry links to the chapter that covers its term.

## A

**Access attributes.** RISC OS's permissions on a file: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits and the extended attribute `user.riscos.attr`. See [File names and file types](riscos/02-file-names-and-types.md#access-attributes).

**Alias.** A RISC OS `*` command defined as text in a system variable named `Alias$Name`. `*Erl` is an alias that `!Boot` sets. See [The !Erlang application](guide/01-the-application.md#what-boot-sets).

**Application (OTP).** A group of modules with a supervision tree and a `.app` file, started and stopped as one, such as `kernel` or `ssl`. See [OTP behaviours](library/09-otp-behaviours.md#applications).

**Application directory.** A RISC OS directory whose name starts with `!`, such as `!Erlang`. The desktop shows it as one icon, and runs its `!Boot` and `!Run` files. See [The !Erlang application](guide/01-the-application.md).

**Arity.** The number of arguments a function takes. `lists:map/2` has arity 2. See [Functions and modules](language/05-functions-and-modules.md#functions-and-clauses).

**Atom.** A constant whose value is its own name, such as `ok`. See [Data types](language/02-data-types.md#atoms).

## B

**BEAM.** The Erlang virtual machine, and the name of its compiled files, `NAME.beam`. On ROSLIN its program is `beam.smp`. See [Erlang on ROSLIN](riscos/01-erlang-on-roslin.md).

**Behaviour.** A pattern of process written once in OTP, such as `gen_server`, which a module uses by providing callback functions. See [OTP behaviours](library/09-otp-behaviours.md).

**BIF.** A built-in function, part of the emulator, mostly in the module `erlang`. See [The erlang module](library/01-erlang-module.md).

**Binary.** A sequence of bytes, written `<<...>>`. See [Data types](language/02-data-types.md#bit-strings-and-binaries).

**!Boot.** An Obey file inside an application directory that the Filer runs when it first sees the application. See [The !Erlang application](guide/01-the-application.md#what-boot-sets).

**Break menu.** The emulator's menu, shown when it receives an interrupt, as from Escape. See [The shell](guide/03-the-shell.md#the-break-menu).

## C

**Cell.** The part of the system that the service manager arranges for one service: its own user, its own state folder, and only the folders of Home it names. See [Writing a service](riscos/04-writing-a-service.md#where-it-runs).

**Chardata.** Text as a string, a binary, or a list mixing them. See [Strings and binaries](library/03-strings-and-binaries.md).

**Clause.** One alternative of a function, `case`, `receive` or `try`: a pattern, an optional guard and a body. See [Functions and modules](language/05-functions-and-modules.md#functions-and-clauses).

**Code path.** The directories in which the emulator looks for BEAM files. See [Running programs](guide/02-running-programs.md#the-code-path).

**Cookie.** The shared password that two Erlang nodes must have to connect. See [Distribution and \*ServiceShell](riscos/05-distribution-and-service-shell.md).

## D

**Description.** A service's `!Service` file, which tells the service manager how to run it. See [Writing a service](riscos/04-writing-a-service.md#the-description).

**Dialyzer.** OTP's tool that finds type errors in compiled code. See [Types and specifications](language/10-types-and-specs.md#dialyzer-and-typer).

**Distribution.** Erlang's way for nodes to talk to each other. On ROSLIN it is off unless requested. See [Distribution and \*ServiceShell](riscos/05-distribution-and-service-shell.md).

## E

**Emulator.** The program that runs Erlang code: `beam.smp`. See [The !Erlang application](guide/01-the-application.md).

**epmd.** The Erlang port mapper, which nodes use to find each other's ports. ROSLIN does not start it. See [Distribution and \*ServiceShell](riscos/05-distribution-and-service-shell.md#on-roslin).

**erl-shipment.** `!Erlang`'s program for running a Gleam erlang-shipment, as a service's `run` line does. See [Writing a service](riscos/04-writing-a-service.md#gleam-and-elixir-services).

**Escript.** An Erlang program in a single file, run by `*Escript`. See [Running programs](guide/02-running-programs.md#escript).

**ETS.** Erlang term storage: tables in memory that many processes share. See [ETS and Mnesia](library/08-ets-and-mnesia.md).

**Exit signal.** The signal that a process sends to the processes linked to it when it ends. See [Processes](language/07-processes.md#links).

## F

**File type.** A 12-bit number that RISC OS gives each file, shown in hexadecimal as `&FFF`. ROSLIN keeps it in the file's name. See [File names and file types](riscos/02-file-names-and-types.md#file-types).

**Firewall.** ROSLIN's filter on what other machines may send to this one. See [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md).

**Fun.** A function as a value. See [Functions and modules](language/05-functions-and-modules.md#funs).

## G

**Group leader.** The process that receives a process's output. See [Input, output and formatting](library/05-io-and-formatting.md#io-devices).

**Guard.** A test after `when` that a clause must pass to be chosen. See [Pattern matching](language/03-pattern-matching.md#guards).

## H

**Home.** Your home directory, `HostFS::Home.$` in RISC OS and `/home` in Linux. See [File names and file types](riscos/02-file-names-and-types.md).

## I

**Iolist.** A list, possibly nested, of binaries and bytes, which output functions treat as joined. See [Data types](language/02-data-types.md#strings).

## J

**JIT.** The just-in-time compiler, which turns BEAM code into machine code as it is loaded. It is enabled in `!Erlang` for both processors. See [Differences from standard Erlang](appendix/02-differences.md#how-it-is-built).

## L

**Link.** A two-way bond between processes, through which each learns when the other ends. See [Processes](language/07-processes.md#links).

**LISTEN_FDS.** The variable that tells a service how many sockets the manager passed to it, starting at descriptor 3. See [Writing a service](riscos/04-writing-a-service.md#its-ports).

## M

**Mailbox.** The queue of messages sent to a process. See [Processes](language/07-processes.md#receiving-messages).

**Map.** A set of keys with values, written `#{...}`. See [Data types](language/02-data-types.md#maps).

**Mnesia.** OTP's database. See [ETS and Mnesia](library/08-ets-and-mnesia.md#mnesia).

**Module.** A source file of functions, `NAME.erl`, compiled to `NAME.beam`. See [Functions and modules](language/05-functions-and-modules.md).

**Monitor.** A one-way watch on a process, which sends a `'DOWN'` message when the process ends. See [Processes](language/07-processes.md#monitors).

## N

**NIF.** A natively implemented function, written in C. On ROSLIN, NIFs must be linked into the emulator. See [The application catalogue](library/12-application-catalogue.md#native-parts-linked-in).

**Node.** A running Erlang system with a name, which can take part in distribution. See [Distribution and \*ServiceShell](riscos/05-distribution-and-service-shell.md).

## O

**Obey file.** A RISC OS file of `*` commands, of type &FEB. `!Boot` and `!Run` are Obey files. See [The !Erlang application](guide/01-the-application.md).

**OTP.** The Open Telecom Platform: Erlang's libraries and tools, and the design principles they follow. See [The application catalogue](library/12-application-catalogue.md).

## P

**Pattern.** A term with unbound variables, matched against a value. See [Pattern matching](language/03-pattern-matching.md).

**Pid.** A process identifier. See [Data types](language/02-data-types.md#pids-ports-and-references).

**Port.** Erlang's link to another program, a file descriptor or a driver. Also a network port number. See [The environment and processes](riscos/03-environment-and-processes.md#running-other-programs).

**Process.** Erlang's unit of concurrency, run by the emulator. See [Processes](language/07-processes.md).

## R

**Record.** A tuple with named fields, defined at compile time. See [Records and the preprocessor](language/09-records-and-macros.md).

**riscos_file.** ROSLIN's own NIF, which reads and sets a file's RISC OS access byte. See [File names and file types](riscos/02-file-names-and-types.md#the-riscos_file-module).

**!Run.** An Obey file inside an application directory that runs when the application is double-clicked. See [The !Erlang application](guide/01-the-application.md#double-clicking-the-application).

## S

**Scheduler.** A thread of the emulator that runs Erlang processes, one for each processor. See [Processes](language/07-processes.md#processes-and-the-operating-system).

**Scope.** Who may reach a service's port: `machine`, `network` or `anywhere`. See [Ports, the firewall and the desktop](riscos/06-ports-firewall-desktop.md#scopes).

**Service.** A program that the service manager runs in the background, described by a `!Service` file. See [Writing a service](riscos/04-writing-a-service.md).

**Service manager.** `roslin-services`, the program that runs ROSLIN's services. See [Writing a service](riscos/04-writing-a-service.md).

**\*ServiceShell.** The command that opens an Erlang shell inside a running service. See [Distribution and \*ServiceShell](riscos/05-distribution-and-service-shell.md#serviceshell).

**Shell.** Erlang's interactive prompt. See [The shell](guide/03-the-shell.md).

**String.** A list of character codes, written in double quotes. See [Data types](language/02-data-types.md#strings).

**Supervisor.** A process that starts other processes and starts them again when they fail. See [OTP behaviours](library/09-otp-behaviours.md#supervisor).

**System variable.** A named value kept by RISC OS, such as `Erlang$Dir`. A Linux program does not see it. See [The environment and processes](riscos/03-environment-and-processes.md#environment-variables).

## T

**Tail call.** A call that is the last thing a clause does, and so does not grow the stack. See [Functions and modules](language/05-functions-and-modules.md#recursion).

**Task window.** A window that runs a command line inside the desktop. See [Task windows](guide/04-task-windows.md).

**Term.** Any Erlang value. See [Data types](language/02-data-types.md).

**Tuple.** A fixed number of terms, written `{...}`. See [Data types](language/02-data-types.md#tuples).

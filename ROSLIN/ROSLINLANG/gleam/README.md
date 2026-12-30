# Gleam on ROSLIN

Gleam is a programming language with static types for the Erlang virtual machine. Its compiler checks a whole program before it runs, and rejects one in which a value of one type is used where another is expected, a case is left unhandled, or a name is misspelt. A Gleam program then runs on the same emulator as Erlang, with Erlang's cheap processes, its supervisors and its libraries. Gleam has no exceptions, no null and no mutable data. Errors are values of the type `Result`, and every value's type is known when the program is compiled.

This manual describes Gleam as ROSLIN provides it. ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Terms from RISC OS and ROSLIN are explained in the [glossary](glossary.md).

## This implementation

ROSLIN's Gleam is the application `!Gleam`. It contains the **Gleam compiler 1.19.2**, a single static Linux program for both of ROSLIN's processors, `aarch64` and `x86_64`, built from the Gleam project's release. The compiler is also Gleam's build tool, package manager, formatter and language server. It compiles Gleam to code for `!Erlang`'s emulator, Erlang/OTP 29, and needs `!Erlang` beside it in Apps.

On ROSLIN:

- `*Gleam` runs the compiler's commands: `gleam new`, `gleam build`, `gleam run`, `gleam test`, `gleam export` and the rest.
- Gleam source files, `NAME.gleam`, have the RISC OS file type &A69, `Gleam`, which ROSLIN defines.
- `!Code` edits, builds and runs Gleam projects, with the compiler's language server, and creates new projects in `Home.projects.gleam`.
- Gleam is the language of most of ROSLIN's own services: `!Hello`, `!Feeds`, `!DropBox`, `!Backup`, `!HelpView`, `!Viewdata` and `!Chat` are written in it. A Gleam program becomes a service through `gleam export erlang-shipment`, and `!Code` installs one in `Home.Services` in one step.
- Gleam's JavaScript target is part of the compiler, but ROSLIN has no JavaScript run-time for it to use, so this manual describes the Erlang target.

The language and the compiler are standard Gleam 1.19. The standard library, `gleam_stdlib`, is a package that a project fetches from Hex. ROSLIN's own services use `gleam_stdlib` 1.1.0, `gleam_erlang` 1.3.0 and `gleam_otp` 1.3.0, and this manual describes those versions.

## A first program

In a task window, in one of your own folders, type:

```
*Gleam new hello
*Dir hello
*Gleam run
```

`gleam new` creates a project, and `gleam run` fetches its standard library from Hex the first time, compiles it, and prints `Hello from hello!`. A project made by `!Code`'s New project needs no packages and builds without the network. [A first session](guide/05-tutorial.md) takes this further, step by step.

## How this manual is arranged

The manual has five parts.

### Using Gleam

This part describes how to run Gleam on ROSLIN and how to work with it.

- [The !Gleam application](guide/01-the-application.md): what is in the application, `*Gleam`, and how it finds `!Erlang`.
- [The gleam command](guide/02-the-gleam-command.md): every command of the compiler, its options and exit status.
- [Projects and packages](guide/03-projects-and-packages.md): a project's layout, `gleam.toml`, `manifest.toml` and packages from Hex.
- [Task windows and !Code](guide/04-task-windows-and-code.md): working in a task window and in `!Code`, and `!Code`'s templates.
- [A first session](guide/05-tutorial.md): from a new project to a small service.

### Language reference

This part is a complete description of the language.

- [Lexical structure](language/01-lexical-structure.md): names, literals, comments and keywords.
- [Values and types](language/02-values-and-types.md): the built-in types and their literals.
- [Expressions and operators](language/03-expressions-and-operators.md): blocks, pipes, operators and their precedence.
- [Functions](language/04-functions.md): named and anonymous functions, labels, captures and recursion.
- [Case and patterns](language/05-case-and-patterns.md): `case`, every kind of pattern, guards and exhaustiveness.
- [Custom types](language/06-custom-types.md): records, variants, field access and record update.
- [Modules and imports](language/07-modules-and-imports.md): modules, `pub`, imports and aliases.
- [let, assert and use](language/08-let-assert-and-use.md): bindings, `let assert`, `assert`, `use`, `todo`, `panic` and `echo`.
- [Generics and type inference](language/09-generics-and-inference.md): type variables, annotations, aliases and opaque types.
- [Externals](language/10-externals.md): calling Erlang, external types, and how Gleam values look in Erlang.
- [Bit arrays](language/11-bit-arrays.md): building and matching binary data.
- [Constants, attributes and documentation](language/12-constants-attributes-docs.md): `const`, `@deprecated`, `@internal` and doc comments.

### Library reference

This part describes the standard library and the packages for Erlang and OTP.

- [The standard library](library/01-the-standard-library.md): its modules, and the prelude.
- [Int and Float](library/02-int-and-float.md)
- [String](library/03-string.md)
- [List](library/04-list.md)
- [Dict and Set](library/05-dict-and-set.md)
- [Result, Option and Order](library/06-result-option-order.md)
- [Bit arrays and trees](library/07-bit-arrays-and-trees.md): `bit_array`, `bytes_tree` and `string_tree`.
- [Dynamic data and decoding](library/08-dynamic-and-decode.md)
- [Other modules](library/09-other-modules.md): `bool`, `function`, `io`, `pair` and `uri`.
- [gleam_erlang](library/10-gleam-erlang.md): processes, subjects, selectors, atoms and nodes.
- [gleam_otp](library/11-gleam-otp.md): actors and supervisors.

### RISC OS and ROSLIN

This part describes how a Gleam program reaches the system around it.

- [Gleam on ROSLIN](riscos/01-gleam-on-roslin.md): what a Gleam program can and cannot reach.
- [Files and the Erlang side](riscos/02-files-and-the-erlang-side.md): file names, types, reading and writing files through Erlang, and the `riscos_file` module.
- [Writing a service](riscos/03-writing-a-service.md): a Gleam program as a service, its sockets, readiness, status and log.
- [!Backup, a service in Gleam](riscos/04-the-backup-service.md): a study of a real service.
- [Logs, ports, the firewall and the desktop](riscos/05-logs-ports-firewall-desktop.md)

### Appendices

- [Error messages](appendix/01-error-messages.md)
- [Differences from standard Gleam](appendix/02-differences.md)
- [Keywords and operators](appendix/03-keywords-and-operators.md)

## Conventions

- Code, names and file paths are shown `like this`.
- A function is named with its module, as in `list.map`. The module's full path is `gleam/list`.
- Commands typed at ROSLIN's command line start with `*`, as in `*Gleam`. In a task window, the `*` can be omitted.
- Comments in examples, after `//`, show the value of an expression.
- File paths in examples, such as `/home/Documents`, stand for places in your own home directory.

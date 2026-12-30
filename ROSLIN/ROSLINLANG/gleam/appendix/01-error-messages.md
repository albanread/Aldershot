# Error messages

This appendix lists the messages a Gleam programmer on ROSLIN commonly meets: the compiler's errors and warnings, the build tool's, the run-time's, and those of ROSLIN's own programs.

## Compiler errors

The compiler prints each error with its title, the file, line and column, the source with a mark under the relevant text, and an explanation:

```
error: Unknown variable
  ┌─ /home/projects/gleam/notes/src/notes.gleam:12:5
  │
12 │     totl + 1
  │     ^^^^ Did you mean `total`?

The name `totl` is not in scope here.
```

| Title | Usual cause |
|---|---|
| `Type mismatch` | A value of one type where another is expected; the message shows both |
| `Unknown variable` | A name not bound in scope, often misspelt |
| `Unknown type` | A type not defined or imported |
| `Unknown module` | An import of a module that is not in the project or its packages |
| `Unknown module value` | A function or constant that the module does not have, or does not make public |
| `Unknown record field` | `.field` on a type that does not have it in every variant |
| `Inexhaustive patterns` | A `case` that does not cover every value; the message lists what is missing |
| `Incorrect arity` | A call with the wrong number of arguments |
| `Unknown label` | A labelled argument the function does not have |
| `Duplicate definition` | Two definitions of the same name in one module |
| `Private type used in public interface` | A public function whose type mentions a private type |
| `Syntax error` | Text the parser cannot read; the mark shows where it stopped |
| `External type with constructors` | A type marked `@external` that also lists constructors |
| `Import cycle` | Modules that import each other in a loop |

## Compiler warnings

Warnings do not stop the build, unless `--warnings-as-errors` is given.

| Title | Means |
|---|---|
| `Unused variable` | A variable bound and not used; prefix its name with `_` if that is intended |
| `Unused imported module`, `Unused imported item` | An import that the file does not use |
| `Unused private function`, `Unused private type` | A private definition nothing uses |
| `Unreachable pattern` | A `case` clause that earlier ones already cover |
| `Todo found` | A `todo` in the code |
| `Deprecated value used` | A use of something marked `@deprecated`; the message tells you what to use |
| `Unused value`, `Unused result value` | An expression whose value is discarded, such as a `Result` that was not examined |
| `Unreachable code` | Code after a `panic` or `todo`, which can never run |
| `Redundant comparison` | A comparison whose result is known at compile time |

## Build tool errors

| Message | Means |
|---|---|
| `gleam.toml not found` or `Project not found` | The current directory is not a project; use `*Dir` to select its folder |
| `Dependency resolution failed` | No set of package versions fits every requirement |
| `Failed to download package` or an HTTP error | Hex could not be reached; the network is needed to fetch packages |
| `Shell command failure` naming `erl` or `escript` | `!Erlang` was not found, or failed; see below |
| `Invalid project name` | The name is not lower-case letters, digits and `_`, starting with a letter |

## Run-time errors

A panic, a failed `let assert` or `assert`, or an Erlang error in `main`, is printed as:

```
runtime error: let assert

Pattern match failed, no pattern matched the value.

unmatched value:
  Error(Nil)

stacktrace:
  ...
```

The stack trace names each function, its module and its line, most recent first.

The program then ends with status 1.

| Title | Raised by |
|---|---|
| `runtime error: panic` | `panic`, with its message |
| `runtime error: todo` | A `todo` that was reached |
| `runtime error: let assert` | A `let assert` whose pattern did not match |
| `runtime error: assert` | An `assert` whose condition was `False` |
| `runtime error: Erlang error` | An Erlang error, such as `badarg` from an external given a wrong value |
| `runtime error: Erlang exit` | A linked process that ended abnormally |

A `process.call` that receives no reply in time panics in the caller.

## ROSLIN's programs

| Message | Means |
|---|---|
| `gleam: !Erlang was not found beside !Gleam or in Apps: building for Erlang needs it` | `bin/gleam` found no `!Erlang`; keep both in Apps |
| `File 'Gleam' not found` | The Filer has not seen `!Gleam`, so `*Gleam` is not defined |
| `erl-shipment: DIR is not a Gleam erlang-shipment (no entrypoint.sh)` | The folder in a service's `run` line is not a shipment |
| `erl-shipment: no PACKAGE= in DIR/entrypoint.sh` | The shipment's script names no package |
| `usage: erl-shipment DIR [ARGS...]` | No folder was given |

## The service manager

In `!Services` and the service's log:

| Message | Means |
|---|---|
| `line N: no setting NAME` | The description has a setting the manager does not know |
| `line N: listen tcp\|udp PORT machine\|network\|anywhere, or listen unix desktop` | A `listen` line is not of that form |
| `no run line` | The description has no `run` |
| `start connection needs a listen line` | A service started by connection names no port |
| `a service in Home: not started by its rule (start ...) until you have started it yourself once` | It is in `Home.Services` and has not been started by hand; start it once |
| `ended quickly ten times in a row: failed, and not started again until asked` | It ended quickly ten times in a row; restart it by hand after correcting the fault |

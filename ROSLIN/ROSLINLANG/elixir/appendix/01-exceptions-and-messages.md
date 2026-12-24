# Exceptions and messages

This appendix lists Elixir's exceptions, the compiler's common errors and warnings, and the messages of ROSLIN's own programs.

## Exceptions

| Exception | Raised when |
|---|---|
| `ArgumentError` | A function is given a wrong argument; Erlang's `badarg` |
| `ArithmeticError` | Arithmetic on a non-number, or division by zero |
| `BadArityError` | A function is called with the wrong number of arguments |
| `BadBooleanError` | `and` or `or` is given a non-boolean on the left |
| `BadFunctionError` | Something that is not a function is called as one |
| `BadMapError` | A map operation is given a non-map |
| `CaseClauseError` | No clause of a `case` matches |
| `CompileError` | Code cannot be compiled |
| `CondClauseError` | No condition of a `cond` is truthy |
| `Enum.EmptyError` | `Enum.max/1` and the like are given an empty enumerable |
| `Enum.OutOfBoundsError` | `Enum.fetch!/2` is given an index beyond the end |
| `ErlangError` | Any other Erlang error, held in its `original` field |
| `File.Error` | A `File` function ending in `!` fails; its message names the file and reason |
| `FunctionClauseError` | No clause of a function matches |
| `JSON.DecodeError` | `JSON.decode!/1` is given text that is not JSON |
| `KeyError` | A key is not in a map or keyword list |
| `MatchError` | A match with `=` fails |
| `MismatchedDelimiterError`, `SyntaxError`, `TokenMissingError` | Source cannot be read |
| `Protocol.UndefinedError` | A protocol has no implementation for a value's type |
| `RuntimeError` | `raise "message"` |
| `SystemLimitError` | A limit of the emulator is reached |
| `TryClauseError` | No `else` clause of a `try` matches |
| `UndefinedFunctionError` | A function, or its module, does not exist |
| `UnicodeConversionError` | Text cannot be converted between encodings |
| `WithClauseError` | No `else` clause of a `with` matches |

```
** (MatchError) no match of right hand side value: {:error, :enoent}
** (UndefinedFunctionError) function Notes.fnd/1 is undefined or private. Did you mean:
      * find/1
** (FunctionClauseError) no function clause matching in Shapes.area/1
```

## Compiler messages

`mix compile` and `elixirc` print each message with the file, line and column, and a mark under the place:

| Message | Means |
|---|---|
| `undefined variable "x"` | A variable not bound in scope |
| `undefined function f/1` | A call to a function that does not exist here; often a missing `import`, `require` or alias |
| `module X is not available` | A module that is not compiled or not on the code path |
| `variable "x" is unused` | A warning: bound and not used. Prefix with `_` if this is intended |
| `this clause cannot match because a previous clause always matches` | A warning: an unreachable clause |
| `incompatible types` and `typing violation` | A warning from the type checker: code that will always fail; it shows the types involved |
| `this clause is redundant` | A warning, new in 1.20: a clause that earlier ones cover |
| `unused alias`, `unused import`, `unused require` | A warning; the last is new in 1.20 |
| `the following keys must also be given when building struct` | A struct created without an `@enforce_keys` field |
| `undefined behaviour function f/1` | A warning: a behaviour's callback is missing |
| `the pin operator is required` | From 1.20: a variable from outside a binary pattern used as its size without `^` |

## ROSLIN's programs

| Message | Means |
|---|---|
| `elixir: !Erlang was not found beside !Elixir or in Apps: Elixir needs it` | Keep `!Elixir` and `!Erlang` in the same folder |
| `elixir: --pipe-to is not on ROSLIN (it needs run_erl); a service runs under the service manager instead` | `--pipe-to` is not available |
| `File 'Elixir' not found`, `File 'IEx' not found` | The Filer has not seen `!Elixir` |
| `This came from the network. Move it out of Downloads before you run it.` | A double-clicked Elixir file is in `Downloads` |
| `NIF library not loaded`, or `:nif_not_loaded` | A package with native code, which cannot be used on ROSLIN |

## Livebook

| Shown by !Livebook | Means |
|---|---|
| `The Livebook service is not installed` | There is no `!Livebook` in `System.Services` |
| `Livebook could not start` | The service failed or was not ready in 60 seconds. The window shows its log |
| `Livebook stopped` | The service ended while `!Livebook` was running |
| `The service manager is not running` | There is no manager to ask |

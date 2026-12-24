# Errors

Elixir has three kinds of exceptional event, inherited from Erlang: **errors**, raised as exception structs; **throws**, for leaving a computation early; and **exits**, for ending a process. Most Elixir code returns `{:ok, value}` or `{:error, reason}` for failures that callers should handle, and raises only for mistakes. This chapter describes raising, rescuing, and the practice of letting a process fail.

## Raising

```elixir
raise "something went wrong"                          # a RuntimeError
raise ArgumentError, "the count must be positive"
raise ArgumentError, message: "the count must be positive"
```

An exception is a struct of a module defined with `defexception`. Every exception has a `message`.

### Defining an exception

```elixir
defmodule NotesError do
  defexception [:path, message: "the notes cannot be read"]

  @impl true
  def message(%{path: path}), do: "the notes in #{path} cannot be read"
end

raise NotesError, path: "/home/Documents/Notes"
```

## Rescuing

```elixir
try do
  String.to_integer(text)
rescue
  ArgumentError -> 0
end

try do
  risky()
rescue
  e in [ArgumentError, KeyError] ->
    IO.puts("bad input: " <> Exception.message(e))
    :error
  e ->
    reraise e, __STACKTRACE__
after
  cleanup()
end
```

`rescue` clauses match an exception by its module, and `e in ...` binds it. `__STACKTRACE__` inside a `rescue` or `catch` returns the stack trace. `reraise/2` raises the exception again with that trace. `after` runs last in every case.

`try` can also have an `else` block, which runs when nothing was raised and matches the value against its clauses.

A function body can use `rescue`, `catch` and `after` directly, without `try`:

```elixir
def safe_parse(text) do
  {:ok, String.to_integer(text)}
rescue
  ArgumentError -> {:error, :not_a_number}
end
```

## Throws

```elixir
try do
  Enum.each(1..1000, fn n -> if n * n > 500, do: throw(n) end)
  :none
catch
  n -> n                               # 23
end
```

`throw/1` leaves a computation early, and `catch` takes the value. It is rarely needed, because `Enum.find/2` and `Enum.reduce_while/3` usually express the same thing.

## Exits

`exit(reason)` ends the current process with a reason. A process linked to it receives an exit signal. `catch :exit, reason ->` catches an exit in the same process:

```elixir
try do
  GenServer.call(server, :slow, 100)
catch
  :exit, {:timeout, _} -> :timeout
end
```

`catch kind, value ->` catches any of the three, where `kind` is `:error`, `:throw` or `:exit`.

## Errors from Erlang

An Erlang error caught in Elixir is converted into an Elixir exception:

| Erlang error | Elixir exception |
|---|---|
| `badarg` | `ArgumentError` |
| `badarith` | `ArithmeticError` |
| `{badmatch, V}` | `MatchError` |
| `function_clause` | `FunctionClauseError` |
| `{case_clause, V}` | `CaseClauseError` |
| `undef` | `UndefinedFunctionError` |
| `{badkey, K}` | `KeyError` |
| `{badmap, V}` | `BadMapError` |
| `{badarity, ...}` | `BadArityError` |
| `{badfun, V}` | `BadFunctionError` |
| `system_limit` | `SystemLimitError` |
| Any other | `ErlangError`, with `original` holding it |

`Exception.normalize/3` does the same conversion. [Exceptions and messages](../appendix/01-exceptions-and-messages.md) lists Elixir's exceptions.

## The bang convention

Many functions come in two forms:

| Form | Returns |
|---|---|
| `File.read(path)` | `{:ok, text}` or `{:error, reason}` |
| `File.read!(path)` | The text, or raises `File.Error` |

Use the plain form where the caller expects and handles failure, and the `!` form where failure is a mistake that should stop the process.

## Let it fail

An Elixir program is usually a tree of supervised processes. A process that meets a case it was not written for raises an exception, and its supervisor restarts it in a known state. Code therefore handles only the failures it expects:

```elixir
# Expected: a user named a file that might not be there.
case File.read(path) do
  {:ok, text} -> text
  {:error, :enoent} -> ""
end

# Not expected: the program's own settings file must be there.
settings = File.read!(settings_path)
```

ROSLIN's service manager does the same for whole programs, so a service that ends is restarted. See [Writing a service](../riscos/04-writing-a-service.md).

## See also

- [Processes](08-processes.md)
- [Exceptions and messages](../appendix/01-exceptions-and-messages.md)

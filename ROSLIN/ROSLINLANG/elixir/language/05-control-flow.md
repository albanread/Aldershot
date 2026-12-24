# Control flow

Elixir chooses between paths with `case`, `cond`, `if` and `unless`, chains steps that may fail with `with`, and waits for messages with `receive`. Each is an expression with a value. This chapter describes them. Exceptions and `try` are described in [Errors](09-errors.md).

## case

```elixir
case File.read(path) do
  {:ok, text} -> String.length(text)
  {:error, :enoent} -> 0
  {:error, reason} -> raise "cannot read #{path}: #{inspect(reason)}"
end
```

`case` matches a value against each clause's pattern in turn, and runs the first clause that matches and whose guard is true. If none matches, it raises `CaseClauseError`. A last clause `_ -> ...` catches every other value.

Clauses can have guards:

```elixir
case n do
  0 -> :zero
  n when n < 0 -> :negative
  _ -> :positive
end
```

Variables bound inside a clause are not visible after the `case`. To use a result, bind the `case`'s value, as in `size = case ... end`.

## cond

`cond` runs the first clause whose condition is truthy, that is, neither `false` nor `nil`:

```elixir
cond do
  mark >= 70 -> :first
  mark >= 60 -> :upper_second
  mark >= 50 -> :lower_second
  true -> :other
end
```

If no condition is truthy, it raises `CondClauseError`, so the last condition is usually `true`. Unlike a guard, a condition may call any function.

## if and unless

```elixir
if age >= 18, do: "adult", else: "child"

if String.starts_with?(line, "#") do
  :comment
else
  parse(line)
end

unless File.exists?(path), do: File.write!(path, "")
```

`if` without `else` returns `nil` when its condition is not truthy. `unless` is `if` with the condition reversed, and takes no `else` in new code.

## with

`with` runs a sequence of matches, and stops at the first that does not match:

```elixir
with {:ok, text} <- File.read(path),
     {:ok, data} <- JSON.decode(text),
     %{"port" => port} <- data do
  {:ok, port}
end
```

Each `pattern <- expression` clause matches the expression's value against its pattern. If it matches, the next clause runs, with the pattern's variables bound. If it does not, the whole `with` returns the value that did not match. Plain expressions, such as `x = expr`, can appear between the clauses.

An `else` block handles the values that did not match:

```elixir
with {:ok, text} <- File.read(path),
     {:ok, data} <- JSON.decode(text) do
  {:ok, data}
else
  {:error, :enoent} -> {:error, "no settings file"}
  {:error, reason} when is_tuple(reason) -> {:error, "the settings are not JSON"}
end
```

If no `else` clause matches, `WithClauseError` is raised.

## receive

`receive` takes a message from the process's mailbox:

```elixir
receive do
  {:add, n} -> total + n
  {:get, from} -> send(from, {:total, total}); total
after
  5000 -> :timeout
end
```

It examines the messages in the order they arrived and takes the first that matches a clause, leaving the others. If no message matches, it waits. `after` gives a time in milliseconds after which its block runs instead. See [Processes](08-processes.md#receiving).

## Blocks and values

`do ... end` contains a sequence of expressions, and its value is that of the last one. Every construct here returns the value of the branch it ran.

## Loops

Elixir has no loop statements. Repetition is done with recursion, with `Enum` and `Stream`, or with `for`:

```elixir
defmodule Countdown do
  def run(0), do: IO.puts("go")
  def run(n) do
    IO.puts(n)
    run(n - 1)
  end
end

Enum.each(1..3, &IO.puts/1)
for n <- 1..3, do: n * n          # [1, 4, 9]
```

A call that is the last action of a function does not grow the stack, so a recursive loop can run for ever.

## See also

- [Pattern matching](03-pattern-matching.md)
- [Comprehensions and sigils](10-comprehensions-and-sigils.md)
- [Errors](09-errors.md)

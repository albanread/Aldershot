# A first session

This chapter is a tour of Elixir on ROSLIN, from IEx to a small supervised program. Type the lines after `iex>` yourself. The lines that follow them are what IEx prints.

## 1. IEx

Double-click `!Elixir`. A task window opens with the prompt `iex(1)>`:

```
iex> 2 + 3 * 4
14
iex> 7 / 2
3.5
iex> div(7, 2)
3
iex> 2 ** 100
1267650600228229401496703205376
iex> "Hello" <> ", " <> "world"
"Hello, world"
```

## 2. Lists, maps and the pipe

```
iex> numbers = [1, 2, 3, 4, 5]
[1, 2, 3, 4, 5]
iex> Enum.map(numbers, fn n -> n * n end)
[1, 4, 9, 16, 25]
iex> numbers |> Enum.filter(&(rem(&1, 2) == 1)) |> Enum.sum()
9
iex> person = %{name: "Ada", born: 1815}
%{name: "Ada", born: 1815}
iex> person.name
"Ada"
iex> %{person | born: 1816}
%{name: "Ada", born: 1816}
```

`|>`, the pipe, passes the value on its left as the first argument of the call on its right. `&(rem(&1, 2) == 1)` is a short way of writing `fn n -> rem(n, 2) == 1 end`.

## 3. Pattern matching

`=` matches its left side against its right, binding the variables in it:

```
iex> {:ok, value} = {:ok, 42}
{:ok, 42}
iex> value
42
iex> [first | rest] = numbers
[1, 2, 3, 4, 5]
iex> first
1
iex> {:ok, other} = {:error, :enoent}
** (MatchError) no match of right hand side value: {:error, :enoent}
```

## 4. Help

```
iex> h Enum.chunk_every/2
```

prints the function's documentation. `h Enum` describes the module.

## 5. A project

Leave IEx with Escape, `a`, Return. In a task window:

```
*Project new elixir shapes
*Dir /home/projects/elixir/shapes
*Mix test
```

The two tests of the template pass. Open `lib/shapes.ex` in `!Code`, or drop the `shapes` folder on `!Code`, and replace it with:

```elixir
defmodule Shapes do
  @moduledoc "Areas of plane shapes."

  @doc "The area of a shape."
  def area({:circle, r}), do: :math.pi() * r * r
  def area({:rectangle, w, h}), do: w * h
  def area({:triangle, b, h}), do: b * h / 2

  def main do
    for shape <- [{:circle, 1.0}, {:rectangle, 2, 3}, {:triangle, 4, 1}] do
      IO.puts("#{inspect(shape)}: #{Float.round(area(shape) / 1, 2)}")
    end
  end
end
```

`area/1` has one clause for each shape, and the clause whose pattern matches is run. `:math.pi()` is Erlang's `math:pi/0`, because Erlang modules are atoms in Elixir. Run it with Ctrl-F5 in `!Code`, or:

```
*Mix run main.exs
{:circle, 1.0}: 3.14
{:rectangle, 2, 3}: 6.0
{:triangle, 4, 1}: 2.0
```

The template's tests now fail, because `greet/1` has been removed. Replace `test/shapes_test.exs` with:

```elixir
defmodule ShapesTest do
  use ExUnit.Case

  test "a rectangle" do
    assert Shapes.area({:rectangle, 2, 3}) == 6
  end

  test "an unknown shape" do
    assert_raise FunctionClauseError, fn -> Shapes.area({:hexagon, 1}) end
  end
end
```

```
*Mix test
..
Finished in 0.02 seconds
2 tests, 0 failures
```

## 6. Processes

Return to IEx in the project with `*IEx -S mix`:

```
iex> parent = self()
#PID<0.110.0>
iex> Enum.each(1..10_000, fn n -> spawn(fn -> send(parent, {:square, n * n}) end) end)
:ok
iex> Enum.sum(for _ <- 1..10_000, do: (receive do {:square, s} -> s end))
333383335000
```

This starts ten thousand processes, each of which sends one message.

## 7. A server and a supervisor

Add `lib/shapes/tally.ex`:

```elixir
defmodule Shapes.Tally do
  use Agent

  def start_link(_), do: Agent.start_link(fn -> 0.0 end, name: __MODULE__)
  def add(shape), do: Agent.update(__MODULE__, &(&1 + Shapes.area(shape)))
  def total, do: Agent.get(__MODULE__, & &1)
end
```

and in IEx:

```
iex> recompile()
iex> Supervisor.start_link([Shapes.Tally], strategy: :one_for_one)
{:ok, #PID<0.140.0>}
iex> Shapes.Tally.add({:rectangle, 2, 3})
:ok
iex> Shapes.Tally.total()
6.0
iex> Process.whereis(Shapes.Tally) |> Process.exit(:kill)
true
iex> Shapes.Tally.total()
0.0
```

The supervisor started a new `Tally` immediately when the old one was killed. A part that fails is restarted in a known state, and the rest continues. ROSLIN's service manager does the same for whole programs, and [Writing a service](../riscos/04-writing-a-service.md) shows how to write one.

## Where to go next

- [Basic types](../language/02-basic-types.md) and [Pattern matching](../language/03-pattern-matching.md)
- [Enum and Stream](../library/06-enum-and-stream.md)
- [Processes and OTP](../library/09-processes-and-otp.md)

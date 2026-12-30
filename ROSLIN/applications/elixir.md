# !Elixir

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Elixir**

Elixir is a modern language on Erlang's machinery. A program is made of many small processes that send each other messages. !Elixir holds Elixir 1.20: its prompt, called IEx, its build tool, Mix, and its test framework. For notebooks in the browser, use [!Livebook](livebook.md).

![!Elixir: the iex prompt, with lists, anonymous functions and a process](pictures/elixir.jpg)

## How to start

1. Open !Elixir from the Languages tab of !Launch. A task window opens with the prompt `iex(1)>`.
2. Type `Enum.map([1, 2, 3], fn n -> n * n end)` and press Return. The answer is `[1, 4, 9]`.
3. Type `h Enum.map` to read about that function. All of Elixir's own library has its manual in this way.
4. To leave, press Escape, type `a` and press Return.

Now a program. Save this as `hello.exs` in Home, from [!Edit](edit.md) or [!Code](code.md).

```elixir
name = IO.gets("What is your name? ") |> String.trim()
IO.puts("Hello, #{name}!")

for n <- 1..5 do
  IO.puts("#{n} squared is #{n * n}")
end
```

An editor saves a new file with the type Text. Press MENU over the file in Home, go to `File > Set type`, type `Elixir` and press Return. Now double-click it. A task window asks for your name, and prints the rest.

## Make a project

A larger program is a project, which Mix builds and tests. Press Ctrl-F12 for a task window, and type these commands.

```
*Project new elixir shapes
*Dir /home/projects/elixir/shapes
*Mix test
*Mix run main.exs
*IEx -S mix
```

The last one opens the prompt with your modules loaded. In !Code, Ctrl-F5 runs a project.

## Files

`.exs` files are scripts, and `.ex` files are modules of a project. The Filer shows both with the type Elixir, and a double-click runs one. Give Elixir Linux paths, such as `/home/Documents`.

## Advice

- **Copy an earlier line from the window to use it again.** In IEx, the cursor keys do not bring lines back. Backspace and Ctrl-U work.
- **Type `#iex:break` on a line by itself when IEx only waits.** It gives up an expression that you did not finish.
- **Read a pipe from left to right.** `a |> f(b)` is `f(a, b)`. Most Elixir is written so.
- **Put `|> dbg()` at the end of a pipe that goes wrong.** It prints the value after each step.
- **Type `recompile()` after you save.** In `*IEx -S mix`, your changes are then in the prompt, and you keep your variables.
- **Choose packages written in Elixir or Erlang.** A package with parts in C does not load here.
- **Keep !Erlang beside !Elixir.** Elixir runs on it.

## More

- [The Elixir book](../ROSLINLANG/elixir/README.md) has [a first session](../ROSLINLANG/elixir/guide/06-tutorial.md), the language and the library.
- [The article](../languages/Elixir/README.md) tells its story.
- [Programs of many processes](../ROSLINLANG/programming/beam/01-what-the-beam-is.md) explains what Elixir, [!Erlang](erlang.md) and [!Gleam](gleam.md) share.

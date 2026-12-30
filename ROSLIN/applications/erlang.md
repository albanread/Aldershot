# !Erlang

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Erlang**

Erlang was made at Ericsson for telephone exchanges, which must run for years. A program is many small processes that share nothing and send messages. When one fails, another starts it again. !Erlang holds Erlang/OTP 29. [!Elixir](elixir.md) and [!Gleam](gleam.md) run on it, and so do most of ROSLIN's services.

![!Erlang: the shell, with a process that answers in capitals](pictures/erlang.jpg)

## How to start

1. Open !Erlang from the Languages tab of !Launch. A task window opens with the prompt `1>`.
2. Type `lists:sum(lists:seq(1, 100)).` with the full stop, and press Return. The answer is 5050.
3. Type these two lines. The first starts a process that waits for a message, and the second sends it one.

```erlang
P = spawn(fun() -> receive Name -> io:format("Hello, ~s~n", [Name]) end end).
P ! "Ada".
```

4. Type `q().` to leave.

## Write a module

1. Press Ctrl-F12 for a task window, and type `*Project new erlang geometry`.
2. In Home, open `projects.erlang.geometry` and drop `geometry.erl` on [!Code](code.md). Put this in place of what is there, and save it.

```erlang
-module(geometry).
-export([area/1]).

area({square, Side}) -> Side * Side;
area({rectangle, W, H}) -> W * H;
area({circle, R}) -> math:pi() * R * R.
```

3. In the task window, type `*Dir /home/projects/erlang/geometry`, then `*Erl`.
4. Type `c(geometry).` to compile it, then `geometry:area({rectangle, 3, 4}).`

To run a program without the prompt, compile it with `*Erlc`. For a module `hello` that begins with `start`, type `*Erl -noshell -s hello start -s init stop`.

## At the prompt

| Type | What it does |
| --- | --- |
| `f(X).` | forget the variable X, `f().` all of them |
| `v(3).` | the value of line 3 again |
| `flush().` | show the messages that have come to you |
| `i().` | list every process |
| `help().` | all the shell's commands |

## Advice

- **End everything with a full stop.** If the prompt comes back with no answer, that is what it waits for.
- **A name gets one value.** `X = 1` and then `X = 2` is an error, because `=` matches a value and does not replace it. Use `f(X).` at the prompt.
- **Mind the three marks in a module.** A comma goes between steps, a semicolon between the clauses of a function, and a full stop after the last.
- **Copy an old line from the window.** The cursor keys do not bring lines back at this prompt.
- **After Escape, type `a` to stop or `c` to go on.** Escape shows Erlang's own break menu.
- **Give Linux paths, in quotes.** `cd("/home/projects").` changes folder.
- **Let !Code do the building.** Ctrl-F5 there builds a project and runs its `main`.

## More

- [The Erlang book](../ROSLINLANG/erlang/README.md) has [a first session](../ROSLINLANG/erlang/guide/06-tutorial.md), the language and the library.
- [The article](../languages/Erlang/README.md) tells its story.
- [Writing a service](../ROSLINLANG/erlang/riscos/04-writing-a-service.md) makes a program that runs in the background, under [!Services](services.md).
- [!Code](code.md) edits Erlang.

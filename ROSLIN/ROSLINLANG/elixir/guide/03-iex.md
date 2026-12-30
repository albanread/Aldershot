# IEx

IEx is Elixir's interactive shell. It reads an expression, evaluates it and prints the result, and has helpers for reading documentation, compiling and reloading code, and looking inside a running system. This chapter describes how to start it, how to type at it, its helpers, and how to leave it.

## Starting IEx

- Double-click `!Elixir`. A task window named `Elixir` opens with the prompt.
- Type `*IEx` in a task window.
- Type `*IEx -S mix` in a project's folder, to start IEx with the project compiled and running.

```
Erlang/OTP 29 [erts-17.1.1] [source] [64-bit] [smp:4:4] [ds:4:4:10] [async-threads:1] [jit]

Interactive Elixir (1.20.5) - press Ctrl+C to exit (type h() ENTER for help)
iex(1)>
```

The number counts the expressions typed.

## Typing expressions

An expression is ended by Return. If it is not complete, IEx waits for more, with the prompt `...(1)>`:

```
iex(1)> 6 * 7
42
iex(2)> list = [1, 2, 3]
[1, 2, 3]
iex(3)> Enum.map(list, fn x ->
...(3)>   x * 10
...(3)> end)
[10, 20, 30]
```

Unlike Erlang's shell, IEx lets a variable be bound again, so `x = 1` followed by `x = 2` is allowed, as in any Elixir code.

`#iex:break` on a line by itself abandons an expression that will not complete.

### Typing in a task window

The emulator on ROSLIN has no termcap library, so IEx runs in its simple mode, in which the terminal passes it a whole line at a time. The terminal's own line editing keys work: Backspace deletes the last character, Ctrl-W the last word and Ctrl-U the whole line. The cursor keys do not move within the line or recall earlier lines, and Tab does not complete names, although all of these work at the task window's own `*` prompt. Copy an earlier expression from the window to use it again.

## Helpers

IEx's helpers are functions of `IEx.Helpers`, imported into the shell.

### Documentation

| Helper | Does |
|---|---|
| `h()` | Lists the helpers |
| `h(Enum)`, `h(Enum.map)`, `h(Enum.map/2)` | Prints the documentation of a module or function |
| `i(value)` | Describes a value: its type, how it is made, its protocols |
| `t(Enum)` | Prints a module's types |
| `b(GenServer)` | Prints a behaviour's callbacks |
| `exports(Module)` | Lists a module's public functions |
| `source(Module)` | Shows where a module or function is defined |

```
iex> h String.trim/1

                          def trim(string)

  Returns a string where all leading and trailing Unicode whitespaces have
  been removed.
  ...
```

Elixir's own modules include their documentation, so `h` works for all of them. Erlang's modules in `!Erlang` have none.

### Code

| Helper | Does |
|---|---|
| `c("file.ex")` | Compiles a file and loads its modules |
| `r(Module)` | Recompiles the module's file and reloads it |
| `recompile()` | Recompiles a mix project, started with `iex -S mix` |
| `l(Module)` | Reloads a module's BEAM file |
| `import_file("file.exs")` | Evaluates a file in the shell, with its variables |

### Values and history

| Helper | Does |
|---|---|
| `v()`, `v(n)` | Returns the value of the last expression, or of expression `n` |
| `binding()` | Returns the bound variables |
| `clear()` | Clears the screen |

### Processes and the system

| Helper | Does |
|---|---|
| `pid("0.95.0")`, `pid(0, 95, 0)` | Creates a pid |
| `flush()` | Prints and removes every message waiting for the shell |
| `runtime_info()` | Prints the system's memory, schedulers and processes |
| `open(Module)` | Opens a module's source in the editor in `EDITOR`, if one is set |
| `pwd()`, `cd(dir)`, `ls()` | The current directory |

## dbg and pry

`dbg(expression)` prints an expression and its value, and in a pipe the value of each step:

```elixir
[1, 2, 3]
|> Enum.map(&(&1 * 2))
|> Enum.sum()
|> dbg()
```

When IEx is started with `--dbg pry`, `dbg` can instead stop the process at that point and open a shell inside it, with its variables. `IEx.pry()` in code does the same. Type `continue` to resume.

## The .iex.exs file

When IEx starts, it evaluates `.iex.exs` in the current directory, or else in your home directory, if there is one. It is a place for aliases and imports you always want:

```elixir
alias MyApp.{Repo, User}
IO.puts("Loaded .iex.exs")
```

`--dot-iex FILE` names another file, and `--dot-iex ""` loads none.

## When an expression fails

An exception is printed, and the shell continues with the same variables:

```
iex> 1 / 0
** (ArithmeticError) bad argument in arithmetic expression: 1 / 0
    :erlang./(1, 0)
    iex:1: (file)
```

## Escape and the break menu

Escape in the task window sends the interrupt signal to the emulator, which shows its break menu, as Erlang's shell does:

```
BREAK: (a)bort (A)bort with dump (c)ontinue (p)roc info (i)nfo
       (l)oaded (v)ersion (k)ill (D)b-tables (d)istribution
```

`a` and Return ends the emulator, and `c` and Return continues. Use Escape to stop an expression that runs for too long.

## Leaving IEx

`System.halt()` ends IEx immediately, and `System.stop()` ends it after stopping the applications. Escape, `a`, Return also ends it. The window that `!Elixir` opened then closes, because it was opened with `-quit`.

## IEx inside a running node

`iex --remsh NAME` opens a shell inside another running node, as Erlang's `-remsh` does. On ROSLIN, nodes can be reached on loopback only. To enter a running Erlang or Elixir service, use `*ServiceShell`, which the Erlang manual describes. It provides an Erlang shell, in which Elixir code can be run with `'Elixir.Code':eval_string(<<"...">>)`.

## See also

- [Task windows](04-task-windows.md)
- [Running programs](02-running-programs.md)
- [A first session](06-tutorial.md)

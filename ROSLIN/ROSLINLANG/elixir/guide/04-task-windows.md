# Task windows

A [task window](../glossary.md#t) runs a command line inside the desktop. IEx, Elixir scripts and `mix` run in one. This chapter describes how a task window provides the emulator's terminal, how input and output behave there, and what Escape and closing the window do.

## How Elixir runs in a task window

A task window is the ROSLIN program `taskwindow`, which consists of a desktop task that owns the window and a command line on a pseudo-terminal. When you type `*IEx` or `*Elixir`, the command line runs `!Elixir`'s start program, which runs `!Erlang`'s `erl`, which runs the emulator, `beam.smp`, in the foreground on that terminal. When the emulator ends, the `*` prompt returns.

```mermaid
flowchart LR
    U["You type"] --> W["taskwindow"]
    W -->|"key bytes"| P["Pseudo-terminal"]
    P --> S["Command line"]
    S -->|"runs and waits"| E["elixir, erl, then beam.smp"]
    E -->|"output"| P
    P --> W
```

## The terminal

A separate task window is a terminal of 80 columns by 25 rows at first, and then follows the window's size. It sets `TERM` to `vt100` and `ROSLIN_TASKWINDOW` to `1`. An editor's task window, such as StrongED's, sets `TERM` to `dumb`.

```elixir
if System.get_env("ROSLIN_TASKWINDOW") == "1" do
  IO.puts("in a task window")
end
```

`:io.columns()` and `:io.rows()` return the terminal's size as `{:ok, n}`.

## Output

`IO.puts/1`, `IO.write/1` and `IO.inspect/2` write to the window. The window keeps the last 2000 lines, and obeys carriage return, line feed, backspace, tab, form feed, bell, and the ANSI codes for moving the cursor and clearing. Colour codes are ignored, so Elixir's coloured output appears plain. `IO.ANSI` produces these codes:

```elixir
IO.write(IO.ANSI.clear() <> IO.ANSI.home())
for n <- 5..1//-1 do
  IO.write("\r#{n} ")
  Process.sleep(1000)
end
IO.puts("\rgo")
```

## Input

Standard input is the terminal, which supplies a line at a time after Return:

```elixir
name = IO.gets("Your name? ") |> String.trim()
IO.puts("Hello, #{name}")
```

`IO.gets/1` returns the line with its line end, or `:eof` when Ctrl-D is typed at the start of a line. `IO.read(:stdio, :eof)` reads everything until then.

## Escape

Escape sends the interrupt signal, and the emulator shows its break menu, in which `a` and Return ends it and `c` and Return continues. To end immediately on Escape, give the emulator `+B`:

```
*Elixir --erl "+B" long_job.exs
```

## Closing the window

Closing the task window ends the program inside it with `SIGHUP`, followed by `SIGKILL` after half a second. A program run with `--cookie`, whose start program waits for the emulator, passes the signal on, and removes its cookie's folder.

When the program ends by itself in a separate window, the window stays open with ` (finished)` in its title, unless it was opened with `-quit`, as `!Elixir`'s is. A double-clicked script's window stays open, so that its output can be read.

## Opening a task window yourself

```
*TaskWindow "Elixir /home/projects/elixir/clock/clock.exs" -name Clock
*TaskWindow "IEx -S mix" -name Notes -quit
```

The second command must be typed in the project's folder, or after a `*Dir` to that folder.

## See also

- [IEx](03-iex.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)

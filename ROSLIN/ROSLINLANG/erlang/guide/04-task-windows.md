# Task windows

A [task window](../glossary.md#t) runs a command line inside the desktop. The Erlang shell and Erlang programs run in one. This chapter describes how a task window gives the emulator its terminal, how input and output behave there, and what Escape and closing the window do.

## How Erlang runs in a task window

A task window is the ROSLIN program `taskwindow`. It consists of two Linux processes: a desktop task that owns the window, and a command line that runs on a pseudo-terminal, a Linux device that behaves as a terminal for the programs that use it.

When you type `*Erl` at the command line, the command line runs `!Erlang`'s `bin/erl` in the foreground on that pseudo-terminal, and waits for it to end. `erl` runs `erlexec`, which runs the emulator, `beam.smp`, in the same place. The emulator's standard input, output and error are the terminal. When the emulator ends, the command line's `*` prompt returns.

```mermaid
flowchart LR
    U["You type"] --> W["taskwindow, the desktop task"]
    W -->|"key bytes"| P["Pseudo-terminal"]
    P --> S["Command line"]
    S -->|"runs and waits"| E["erl, then beam.smp"]
    E -->|"standard output"| P
    P -->|"text"| W
    W --> V["Its own window, or an editor"]
```

The emulator also starts a small helper process, `erl_child_setup`, which starts any other program that Erlang code runs. The helper ends when the emulator ends.

## The terminal

A task window in its own window is initially a terminal of 80 columns by 25 rows, and follows the window's size when it is resized. It sets `TERM` to `vt100`, and `ROSLIN_TASKWINDOW` to `1`, in the environment of the programs it runs. A task window shown in an editor's window, such as StrongED's, sets `TERM` to `dumb`, and the editor holds what you type until you press Return.

An Erlang program can test whether it is in a task window:

```erlang
case os:getenv("ROSLIN_TASKWINDOW") of
    "1" -> io:format("in a task window~n");
    false -> io:format("somewhere else~n")
end.
```

`io:columns()` and `io:rows()` return the terminal's size, as `{ok, N}`, or `{error, enotsup}` when standard output is not a terminal.

## Output

Text written with `io:format/2`, `io:put_chars/1` and the other `io` functions appears in the window. Each process's output passes through the emulator's group leader to the terminal in the order it was written. Output from two processes that write at the same moment can therefore be interleaved line by line, but not within one call.

A window keeps the last 2000 lines. The terminal obeys the common control codes: carriage return, line feed, backspace, tab, form feed (which clears the window), bell, and the ANSI codes for moving the cursor and clearing the screen and the line, such as `"\e[2J"` and `"\e[K"`. Colour codes are ignored.

```erlang
countdown() ->
    [begin io:format("\r~p ", [N]), timer:sleep(1000) end || N <- lists:seq(5, 1, -1)],
    io:format("\rgo~n").
```

## Input

Standard input is the terminal, which supplies a whole line at a time, after you press Return. `io:get_line/1` returns the line with its newline, and `io:fread/2` reads values according to a format:

```erlang
Name = string:trim(io:get_line("Your name? ")),
io:format("Hello, ~s~n", [Name]).
```

```erlang
{ok, [A, B]} = io:fread("Two numbers: ", "~d ~d"),
io:format("Their sum is ~p~n", [A + B]).
```

Ctrl-D at the start of a line signals end of input. The reading function then returns `eof`.

The shell and the program share standard input. A program started from the shell that reads a line, such as `io:get_line/1` above typed at the prompt, receives the next line you type.

## Escape

Escape sends the terminal's interrupt character, and the emulator receives the interrupt signal, `SIGINT`. With the standard settings the emulator stops and shows its break menu, described in [The shell](03-the-shell.md#the-break-menu). `a` then Return ends the emulator, and `c` then Return continues.

A program started with `-noshell` shows the same menu. To end it immediately on Escape, start it with the emulator flag `+B`:

```
*Erl +B -noshell -s myprog main
```

## Closing the window

Closing the task window ends the program inside it. The task window sends `SIGHUP` to the emulator, waits up to half a second for it to end, and then sends `SIGKILL`. The emulator ends immediately on `SIGHUP`. A program that must tidy up when the window closes should not rely on it, and should instead write its state as it goes.

When the emulator ends by itself in its own window, the window stays open with ` (finished)` added to its title, unless the window was opened with `-quit`, as `!Erlang`'s is.

## Opening a task window yourself

`*TaskWindow` opens a task window that runs any command. These lines open one for an Erlang program, with a name of your choice:

```
*TaskWindow "Erl -noshell -pa /home/Erlang/clock/ebin -s clock start" -name Clock
*TaskWindow "Escript /home/Erlang/tools/report.escript" -name Report -quit
```

`-name` sets the window's title and the task's name, and `-quit` closes the window when the command ends.

## See also

- [The shell](03-the-shell.md)
- [Running programs](02-running-programs.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)

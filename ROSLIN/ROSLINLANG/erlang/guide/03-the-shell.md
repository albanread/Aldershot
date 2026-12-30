# The shell

The Erlang shell reads an expression, evaluates it and prints the value. It is the usual way to try out code, to load and test modules, and to look inside a running system. This chapter describes how to start the shell, how to type at it, its built-in commands, and the break menu.

## Starting the shell

Any of these starts the shell:

- Double-click `!Erlang`. A task window named `Erlang` opens with the prompt.
- Type `*Erl` in a task window.
- Type `*ServiceShell name` in a task window, for a shell inside a running service. See [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md).

The shell first prints the emulator's banner, then a line that names the shell's version, `Eshell V17.1.1`, then its prompt:

```
Erlang/OTP 29 [erts-17.1.1] [source] [64-bit] [smp:4:4] [ds:4:4:10] [async-threads:1] [jit]

Eshell V17.1.1 ...
1>
```

The number in the prompt counts the expressions you have typed. The banner's figures depend on the machine. Here `smp:4:4` shows that there are four schedulers, one for each processor, and `jit` shows that the just-in-time compiler is on.

## Typing expressions

An expression, or several separated by commas, is ended by a full stop and Return. The shell waits until it has seen the full stop:

```
1> 6 * 7.
42
2> X = lists:seq(1, 5).
[1,2,3,4,5]
3> [N * N || N <- X].
[1,4,9,16,25]
4> lists:sum(X),
4> length(X).
5
```

When several expressions are given, the value of the last is printed.

A variable that you bind at the prompt keeps its value for the rest of the session, and cannot be bound again to a different value:

```
5> X = 1.
** exception error: no match of right hand side value 1
```

`f(X).` forgets `X`, and `f().` forgets every variable.

### Functions and records at the prompt

Functions, records and types can be defined at the prompt, in the same form as in a module. They belong to the shell and are lost when it ends:

```
6> fact(0) -> 1; fact(N) when N > 0 -> N * fact(N - 1).
ok
7> fact(20).
2432902008176640000
8> -record(point, {x = 0, y = 0}).
ok
9> #point{x = 3}.
#point{x = 3,y = 0}
```

### How the shell reads lines in a task window

The emulator on ROSLIN has no termcap library, so the shell cannot learn the terminal's control codes. It therefore runs in its simple mode, in which the terminal passes it a whole line at a time:

- The terminal's own line editing works: Backspace deletes the last character, Ctrl-W the last word and Ctrl-U the whole line.
- Return sends the line.
- The cursor keys do not move within the line or recall earlier lines, and Tab does not complete names, although all of these work at the task window's own `*` prompt.
- `Ctrl-G`, the user switch command of the full shell, is not available.

To use an expression again, copy it from earlier in the window, or keep longer code in a module and compile it with `c/1`.

## Shell commands

The shell has its own commands. They are functions of the module `c` and of the shell itself, and are called like any function, ending with a full stop.

### Help and history

| Command | What it does |
|---|---|
| `help()` | Lists the shell's commands. |
| `h(Mod)`, `h(Mod, Func)` | Prints a module's or function's documentation, when the module has any. OTP's modules in `!Erlang` have none; see [The !Erlang application](01-the-application.md#what-is-included). |
| `b()` | Lists the variables bound in this session, with their values. |
| `f()`, `f(X)` | Forgets every variable, or one. |
| `v(N)` | Returns the value of expression `N`. A negative `N` counts back from the current one. |
| `e(N)` | Evaluates expression `N` again. |
| `h()` | Lists the expressions typed so far. |
| `history(N)` | Keeps the last `N` expressions (initially 20). |
| `results(N)` | Keeps the values of the last `N` expressions. |

### Modules and code

| Command | What it does |
|---|---|
| `c(Mod)` | Compiles `Mod.erl` in the current directory and loads it. |
| `c(Mod, Options)` | The same, with compiler options, such as `[debug_info, {d, 'TEST'}]`. |
| `l(Mod)` | Loads `Mod.beam` again from the code path. |
| `lm()` | Loads every module whose BEAM file has changed since it was loaded. |
| `m()`, `m(Mod)` | Lists the loaded modules, or describes one. |
| `nl(Mod)` | Loads a module on every connected node. |

### Files and directories

| Command | What it does |
|---|---|
| `pwd()` | Prints the current directory. |
| `cd(Dir)` | Changes the current directory, as a Linux path: `cd("/home/Erlang").` |
| `ls()`, `ls(Dir)` | Lists a directory. |

### Processes and the system

| Command | What it does |
|---|---|
| `i()` | Lists every process, its initial call, its memory and its message queue. |
| `i(X, Y, Z)` | Describes the process `<X.Y.Z>`. |
| `pi(Pid)`, `pi(X, Y, Z)` | Returns `erlang:process_info/1` of a process. |
| `pid(X, Y, Z)` | Creates the pid `<X.Y.Z>` from its three numbers. |
| `regs()` | Lists the registered processes. |
| `flush()` | Prints and removes every message waiting for the shell's own process. |
| `memory()` | Returns the emulator's memory use, in bytes, by kind. |
| `bt(Pid)` | Prints a process's stack. |
| `q()` | Stops the whole system, as `init:stop()` does. |

### Records

| Command | What it does |
|---|---|
| `rr(Mod)`, `rr("file.hrl")` | Reads the record definitions of a module or of an include file, so that the shell can show and build those records. |
| `rd(Name, Def)` | Defines a record at the prompt. |
| `rl()` | Lists the records the shell knows. |
| `rf()`, `rf(Name)` | Forgets all the records, or one. |
| `rp(Term)` | Prints a term in full, without the shell's usual shortening. |

## When an expression fails

An expression that raises an exception prints the exception, and the shell continues with the same variables. The shell's own process ends and a new one starts in its place, so a link or a message waiting for the old one is lost:

```
1> 1 / 0.
** exception error: an error occurred when evaluating an arithmetic expression
     in operator  '/'/2
        called as 1 / 0
2> self().
<0.95.0>
```

[Errors and exceptions](../language/08-errors-and-exceptions.md) describes the kinds of exception, and [Error messages](../appendix/01-error-messages.md) lists what they print.

## The break menu

Pressing Escape in the task window sends the emulator the interrupt signal. The emulator stops every process and shows its break menu:

```
BREAK: (a)bort (A)bort with dump (c)ontinue (p)roc info (i)nfo
       (l)oaded (v)ersion (k)ill (D)b-tables (d)istribution
```

Type one letter and Return:

| Letter | What it does |
|---|---|
| `a` | Ends the emulator immediately. |
| `A` | Ends the emulator and writes a crash dump. |
| `c` | Continues as before. |
| `p` | Prints information about every process. |
| `i` | Prints information about the system. |
| `l` | Lists the loaded modules. |
| `v` | Prints the version. |
| `k` | Steps through the processes, offering to kill each one. |
| `D` | Prints information about the ETS tables. |
| `d` | Prints information about distribution. |

Use Escape to stop an expression that runs for too long, such as an endless loop. Escape then `a` ends the emulator, and Escape then `c` continues.

The emulator flag `+Bc` makes Escape stop only the expression being evaluated at the prompt, and `+Bi` makes the emulator ignore it.

## Leaving the shell

`q().`, or its long form `init:stop().`, stops every application and ends the emulator. `halt().` ends it immediately. In a task window opened by `!Erlang`, the window then closes, because `!Run` opens it with `-quit`. In a task window that you opened yourself, the `*` prompt returns.

## See also

- [Task windows](04-task-windows.md)
- [Running programs](02-running-programs.md)
- [A first session](06-tutorial.md)

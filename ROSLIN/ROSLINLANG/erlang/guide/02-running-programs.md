# Running programs

An Erlang program is a set of compiled modules that the emulator loads and runs. This chapter describes the three programs that start Erlang code, `erl`, `erlc` and `escript`, their common options, the environment variables they read, and how a program reports its result.

## The ways to run Erlang code

| Way | Command | Suits |
|---|---|---|
| The shell | `*Erl` | Trying expressions, loading and testing modules |
| A function in a compiled module | `*Erl -noshell -s Module Function -s init stop` | A program of several modules |
| An expression | `*Erl -noshell -eval "Expression, halt()."` | A quick calculation or a one-line job |
| A script | `*Escript file` | A program in one file, with arguments |
| A service | the service manager | A program that runs in the background; see [Writing a service](../riscos/04-writing-a-service.md) |

Each of these starts a new emulator, which is a separate operating-system process. The emulator ends when the program calls `halt()` or `init:stop()`, or when the last of the processes that keep it running ends.

## erl

```
*Erl [emulator flag ...] [flag ...] [-extra argument ...]
```

`erl` starts the emulator. Its arguments are of three kinds:

- **Emulator flags** start with `+`. They configure the emulator itself: the number of schedulers, the process limit and the memory allocators.
- **Flags** start with `-`. They are read by `init`, the first Erlang process, and by the applications it starts.
- **Plain arguments** are the words that are neither, and every word after `-extra`. A program reads them with `init:get_plain_arguments/0`.

### Flags for running programs

| Flag | Meaning |
|---|---|
| `-noshell` | Starts no shell. Standard input and output stay open for the program. |
| `-noinput` | Starts no shell and reads no input. |
| `-s Mod [Func [Arg ...]]` | Calls `Mod:Func([Arg, ...])` once the system has started, with each `Arg` as an atom. With no `Func`, calls `Mod:start()`. With no `Arg`, calls `Mod:Func()`. More than one `-s` is obeyed in order. |
| `-run Mod [Func [Arg ...]]` | As `-s`, with each `Arg` as a string. |
| `-eval Expr` | Evaluates the expressions `Expr` once the system has started. |
| `-pa Dir ...` | Adds directories at the front of the code path. |
| `-pz Dir ...` | Adds directories at the end of the code path. |
| `-extra` | Every word after it is a plain argument. |
| `-boot File` | Starts from the boot file `File.boot` instead of `start.boot`. |
| `-config File` | Reads application settings from `File.config`. |
| `-Application Key Value` | Sets one application setting, such as `-kernel logger_level debug`. |
| `-env Var Value` | Sets an environment variable for the emulator. |
| `-mode interactive`, `-mode embedded` | Whether modules are loaded when first called (the default) or all at the start. |
| `-sname Name`, `-name Name` | Starts distribution with this node name. See [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md). |
| `-setcookie Cookie` | The node's cookie. It stays on the emulator's command line, where any process on the machine can read it, so a file is safer. |
| `-hidden` | A node that other nodes do not list. |
| `-start_epmd false` | Does not start the port mapper when distribution starts. |
| `-enable-feature F`, `-disable-feature F` | Turns a language feature on or off for code compiled in the shell or by `-eval`. |
| `-version` | Prints the emulator's version. |

### Emulator flags

| Flag | Meaning |
|---|---|
| `+S N` | The number of schedulers, the threads that run Erlang processes. The default is one for each processor. |
| `+P N` | The maximum number of processes that can exist at once. The default is 1,048,576. |
| `+Q N` | The maximum number of ports that can exist at once. |
| `+t N` | The maximum number of atoms. The default is 1,048,576. |
| `+A N` | The number of threads for asynchronous driver work. |
| `+JPperf true` | Lets Linux `perf` see the code that the JIT generated. |
| `+MMscs MB`, `+MIscs MB` | The size of two areas of address space the emulator reserves when it starts. ROSLIN's `erl` sets them itself under an address-space limit (see [The !Erlang application](01-the-application.md#the-erl-program)). |

### Examples

```
*Erl -noshell -eval "io:format('~p~n', [6 * 7]), halt()."
42
*Erl -noshell -pa ebin -s myprog main -s init stop
*Erl -noshell -run report make /home/Documents/data.csv -s init stop
```

The first evaluates an expression. Its format string is an atom, in single quotes, so that the whole expression can be enclosed in one pair of double quotes. The second loads modules from `ebin` and calls `myprog:main()`. The third calls `report:make(["/home/Documents/data.csv"])`.

A program that ends by itself should call `halt()`, or end with `-s init stop`. Without either, the emulator keeps running after the program has finished, waiting with no shell.

### The code path

The emulator finds a module by searching the directories of its code path for `NAME.beam`, the first time the module is called. Initially the code path contains:

1. The current directory.
2. The directories that `-pa` named.
3. The `ebin` directory of every application in `!Erlang`'s `lib`.
4. The `ebin` directories of the applications in the directories that `ERL_LIBS` names.
5. The directories that `-pz` named.

`code:get_path()` returns it, and `code:add_patha/1` and `code:add_pathz/1` change it while the program runs.

### Environment variables

| Variable | Meaning |
|---|---|
| `ERL_AFLAGS` | Flags added before those on the command line |
| `ERL_FLAGS` | Flags added after those on the command line |
| `ERL_ZFLAGS` | Flags added after `ERL_FLAGS` |
| `ERL_LIBS` | Directories, separated by `:`, that contain further applications, each with an `ebin` |
| `ERL_CRASH_DUMP` | The file that a crash dump is written to, or `erl_crash.dump` in the current directory if not set |
| `HOME` | Where the shell finds `.erlang` and `.erlang.cookie`, and keeps its history if asked |

The service manager uses `ERL_FLAGS` to give a service its node name. See [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md#a-service-with-distribution).

### The .erlang file

When the emulator starts with the standard boot file, it looks for a file `.erlang` in the current directory and then in your home directory, and evaluates the expressions in the first one it finds. Use it to add directories to the code path, or to load modules that you always want:

```erlang
code:add_pathz("/home/Erlang/lib/ebin").
io:format("Loaded my .erlang~n").
```

Start with `-boot no_dot_erlang` to skip it.

## erlc

```
*Erlc [option ...] file ...
```

`erlc` compiles each file it is given. For an Erlang source file `NAME.erl`, it writes `NAME.beam`. The module's name, in its `-module` attribute, must be the same as the file's name without `.erl`.

| Option | Meaning |
|---|---|
| `-o Dir` | Writes the output in `Dir` instead of the current directory. |
| `-I Dir` | Looks in `Dir` for the files that `-include` names. |
| `-DName`, `-DName=Value` | Defines a macro, as `-define` does. |
| `-pa Dir` | Adds `Dir` to the code path of the compiler, for parse transforms and behaviours. |
| `-W0`, `-W` | No warnings, or the usual ones. |
| `-Werror` | Treats warnings as errors. |
| `+debug_info` | Keeps the abstract code in the BEAM file, for Dialyzer and the debugger. It is on by default. |
| `+Term` | Passes the compiler an option as an Erlang term, such as `+'{d,'DEBUG'}'` or `+warn_missing_spec`. |
| `-S` | Writes the BEAM assembly, `NAME.S`, instead of a BEAM file. |
| `-v` | Prints what it does. |

`erlc` also compiles `.yrl` files with `yecc` into Erlang parsers, `.xrl` files with `leex` into scanners, `.asn1` specifications, and `.mib` files for SNMP.

Errors and warnings are printed as `file:line:column: message`. [Error messages](../appendix/01-error-messages.md#compiler-messages) lists the common ones.

```
*Erlc -o ebin src/hello.erl src/greet.erl
```

A module can also be compiled from the shell with `c(hello).`, which writes `hello.beam` in the current directory and loads it.

## escript

```
*Escript file [argument ...]
```

An escript is an Erlang program in a single text file. `escript` compiles it, or interprets it, and calls its `main/1` function with the arguments, as a list of strings.

```erlang
#!/usr/bin/env escript
%% count.escript: counts the lines of each file named.
main([]) ->
    io:format("usage: count FILE ...~n"),
    halt(1);
main(Files) ->
    [io:format("~8B ~s~n", [lines(F), F]) || F <- Files],
    ok.

lines(File) ->
    {ok, Bin} = file:read_file(File),
    length(binary:split(Bin, <<"\n">>, [global])) - 1.
```

```
*Escript count.escript /home/Documents/notes.txt
      42 /home/Documents/notes.txt
```

The file's first line is skipped, as a `#!` line is on other systems, and ROSLIN does not use it. A line starting `%%!` among the first three passes flags to the emulator, such as `%%! -pa ebin`. A line `-mode(compile).` compiles the script before it runs, which makes a long script faster.

`escript` can also run an archive of compiled modules, created by `escript:create/2`, and Gleam's `gleam export escript` produces one of these.

## Exit status

When the emulator ends, its exit status is returned to the command line as a RISC OS return code, which an Obey file can test with `Sys$ReturnCode`.

| How the program ends | Status |
|---|---|
| `halt()` or `init:stop()` | 0 |
| `halt(N)` | `N`, from 0 to 255 |
| `halt("Text")` | 1, after a crash dump with `Text` as its reason |
| `erlang:halt(N, [{flush, false}])` | `N`, immediately, without writing pending output |
| The emulator cannot start, or `init` fails | 1, with a message such as `{"init terminating in do_boot",...}` |
| An escript's `main/1` returns | 0 |
| An escript's `main/1` fails | 127, with the error printed |
| The emulator is killed by a signal | 128 plus the signal's number |

A crash dump, `erl_crash.dump`, is written when the emulator ends with an internal error or by `halt/1` with a string. It is a text file that describes every process at that moment.

## See also

- [The shell](03-the-shell.md)
- [Task windows](04-task-windows.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)

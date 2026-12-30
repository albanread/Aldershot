# Editing and projects

Erlang source is plain text, and any of ROSLIN's text editors can edit it. This chapter describes how to set up the editors for Erlang, what `!Code` offers, and how to lay out and build a program of several modules without a build tool.

## Editors

| Editor | What it offers for Erlang |
|---|---|
| `!Code` | Opens and edits `.erl` files as text, and builds and runs a project made from its Erlang template, as [below](#projects-in-code). Its colouring and its language server are for the other languages on the same emulator, Elixir and Gleam. |
| StrongED | Edits Erlang as text. Its task window runs `*Erlc` and `*Erl` beside the file. |
| Edit | Edits Erlang as text. |

A file named `NAME.erl` has the type Data on ROSLIN, so a double-click does not open it in an editor. Either drag it to the editor, or give it the Text type by naming it `NAME.erl,fff`. [File names and file types](../riscos/02-file-names-and-types.md#erlang-files) explains why the name must still end in `.erl` for `erlc` to read it as a module, and how the two fit together.

## Compiling from an editor

The quickest way to work is to keep the module in an editor and the shell in a task window beside it, in the module's directory:

1. Edit `stack.erl` and save it.
2. At the shell, type `c(stack).` The module is compiled and loaded, and any errors are printed as `stack.erl:LINE:COLUMN: message`.
3. Try its functions at the prompt.
4. Change the file, save, and `c(stack).` again. The new code replaces the old in the running shell.

The shell's current directory is the one `*Erl` was started in. `cd("/home/Erlang/stack").` changes it.

## A program of several modules

OTP's own layout for an application suits any program of more than a few modules:

```
/home/Erlang/notes/
  src/            the source: notes.erl, notes_store.erl, ...
  include/        header files: notes.hrl
  ebin/           the compiled modules, and notes.app
  priv/           data files the program reads
  Makefile        how to build it (optional)
```

Build every module into `ebin`:

```
*Dir /home/Erlang/notes
*Erlc -o ebin -I include src/notes.erl src/notes_store.erl
```

Each source file is named in full, because `erlc` does not expand a `*` in a name itself. For many modules, `make:all/0`, described below, is easier. Run the program with `ebin` on the code path:

```
*Erl -noshell -pa ebin -s notes main -s init stop
```

### The application resource file

A program that is an OTP application has a file `ebin/NAME.app` that names it, its modules, the applications it needs and the module that starts it:

```erlang
{application, notes,
 [{description, "A notes keeper"},
  {vsn, "1.0.0"},
  {modules, [notes, notes_app, notes_sup, notes_store]},
  {registered, [notes_store]},
  {applications, [kernel, stdlib]},
  {mod, {notes_app, []}},
  {env, [{folder, "/home/Documents/Notes"}]}]}.
```

With it, `application:ensure_all_started(notes)` starts the application and everything it needs, and the emulator can start it with `-eval "application:ensure_all_started(notes)"`. [OTP behaviours](../library/09-otp-behaviours.md#applications) describes applications.

### Using make

The `make` module in OTP compiles every module of a directory whose BEAM file is older than its source. A file `Emakefile` in the project's directory specifies what to compile and how:

```erlang
{"src/*", [debug_info, {outdir, "ebin"}, {i, "include"}]}.
```

```
*Erl -noshell -eval "up_to_date = make:all(), halt()."
```

ROSLIN's `*Make` also works, with a `Makefile` whose rules call `erlc`.

## Tests

OTP's EUnit is included. A module's tests are functions whose names end in `_test`, which call macros from `eunit.hrl`:

```erlang
-module(stack_tests).
-include_lib("eunit/include/eunit.hrl").

push_pop_test() ->
    S = stack:push(1, stack:new()),
    ?assertEqual({1, stack:new()}, stack:pop(S)).

empty_test() ->
    ?assertError(empty, stack:pop(stack:new())).
```

```
1> c(stack), c(stack_tests), eunit:test(stack_tests).
  All 2 tests passed.
ok
```

Common Test, OTP's framework for larger test suites, is also included, with its runner `ct_run`.

## Checking types

Dialyzer finds type errors and impossible code by reading BEAM files compiled with `debug_info`, which is on by default. It first builds a table of the OTP applications a program uses, then checks the program against it:

```
*Run <Erlang$Dir>.bin.dialyzer --build_plt --apps erts kernel stdlib --output_plt /home/Erlang/otp.plt
*Run <Erlang$Dir>.bin.dialyzer --plt /home/Erlang/otp.plt ebin
```

`!Erlang` defines no command for `dialyzer`, so it is run by its path. `typer`, beside it, prints the types that Dialyzer infers for a module's functions. Building the table for `erts`, `kernel` and `stdlib` takes several minutes. [Types and specifications](../language/10-types-and-specs.md) describes the annotations that Dialyzer reads.

## Projects in !Code

`!Code` creates new projects in `Home.projects.<language>.<name>`. *New project...*, in its Project menu, offers an Erlang program, and so does the command:

```
*Project new erlang clock
```

This creates `Home.projects.erlang.clock` with these files:

| File | Contains |
|---|---|
| `clock.erl` | The module, whose `main/0` prints a greeting and three squares |
| `Makefile` | How the module is compiled and run |
| `README` | What the project is and how to build it |

In `!Code`, Ctrl-Shift-B runs `make`, which compiles the module with `erlc`, and Ctrl-F5 runs `make run`, which runs its `main/0`. In a task window, in the project's folder, the same is:

```
*Erlc clock.erl
*Erl -noshell -s clock main -s init stop
```

`!Code` also has templates for Gleam and Elixir programs and for a Gleam service, all of which run on `!Erlang`. A program of several modules is laid out as [above](#a-program-of-several-modules). A Gleam or Elixir project can contain its own Erlang modules, because Gleam compiles any `.erl` files in its `src`, and so does Elixir's `mix`.

## See also

- [Running programs](02-running-programs.md#erlc)
- [Functions and modules](../language/05-functions-and-modules.md)
- [Writing a service](../riscos/04-writing-a-service.md)

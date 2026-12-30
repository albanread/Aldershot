# Task windows and !Code

A Gleam project is built and run either in a task window, with `*Gleam`, or in `!Code`, ROSLIN's editor for programs. This chapter describes both, and the project templates that `!Code` and `*Project` use.

## In a task window

A [task window](../glossary.md#t) runs a command line inside the desktop. Open one, choose the project's folder with `*Dir`, and type the compiler's commands:

```
*Dir /home/projects/gleam/notes
*Gleam build
*Gleam run
```

`gleam build` prints its progress and any errors. `gleam run` builds the project, then runs the program in the same window. Its output appears there, and input read through an external function, such as Erlang's `io:get_line/1`, is taken from what you type. When `main` returns, the program ends and the `*` prompt returns.

The terminal has as many columns and rows as the window shows, and sets `TERM` to `xterm-256color` and `ROSLIN_TASKWINDOW` to `1`. It obeys carriage return, line feed, backspace, tab and the ANSI codes for moving the cursor, clearing and colour, so the compiler's reports appear in colour. In an editor's task window, such as StrongED's, `TERM` is `dumb` and the reports are plain text. [*Task windows*](../../taskwindow/README.md) is the manual for the window itself.

### Escape

Escape sends the interrupt signal to the program's emulator, which shows its break menu:

```
BREAK: (a)bort (A)bort with dump (c)ontinue (p)roc info (i)nfo
       (l)oaded (v)ersion (k)ill (D)b-tables (d)istribution
```

Type `a` and Return to end the program, or `c` and Return to continue. While the compiler itself is working, as in `gleam build`, Escape ends it immediately.

### Closing the window

Closing the task window ends the program inside it, with `SIGHUP`.

## In !Code

`!Code` treats a folder that contains a `gleam.toml` as a Gleam project. Drop the folder on `!Code`'s icon, or open it from its Project menu. `!Code` then:

- opens `src/NAME.gleam`, the main module;
- colours Gleam source: keywords, strings, comments, `@external` and the other attributes, type names, `True`, `False` and `Nil`, numbers, functions and operators;
- starts `gleam lsp`, the compiler's language server, in the project, and shows its diagnostics in the margin and the problems list as you type, its information about a name under the pointer, and its completions;
- builds with Ctrl-Shift-B, which runs `gleam build`;
- runs with Ctrl-F5, which runs `gleam run`, with the output in the Output tab;
- stops a running program with Stop, which ends its emulator, since the program runs in its own process group;
- lists each compiler error as a problem, and F8 moves to the next.

Double-clicking a Gleam file, type &A69, opens it in `!Code`.

`!Code` finds `!Gleam` through `ROSLIN_APPS`, beside `!Code` in Apps, in `/roslin/Apps`, in the Apps of a disc or a share, or where `CODE_GLEAM` names it.

## New projects

`!Code`'s *New project...* (in its Project menu, and in the Project pane when no project is open) and the command `*Project` create a project from a template, in `Home.projects.<language>.<name>`. For Gleam the folder is `Home.projects.gleam`, `/home/projects/gleam`.

```
*Project list
*Project new gleam notes
*Project new gleam-service greeter
```

A name is a letter followed by letters, digits and `_`, and has at most 32 characters. A name that is already in use, whatever its case, is rejected. The project is created completely or not at all.

### The gleam template

| File | Contains |
|---|---|
| `gleam.toml` | The package, on Erlang, with no packages |
| `src/NAME.gleam` | A `main` that prints a greeting and three squares |
| `README` | What the project is and how to build it |

Its `main` module reaches Erlang's `io:put_chars/1` and `erlang:integer_to_binary/1` through external functions, so the project builds with no packages and no network:

```gleam
@external(erlang, "io", "put_chars")
fn put_chars(text: String) -> Nil

fn println(text: String) -> Nil {
  put_chars(text <> "\n")
}
```

To use the standard library instead, add it with `gleam add gleam_stdlib`, which needs the network once.

### The gleam-service template

| File | Contains |
|---|---|
| `gleam.toml` | The package, with no packages |
| `src/NAME.gleam` | A web service, which listens and answers each request with a page, handling each connection in its own process |
| `src/NAME_ffi.erl` | Its sockets, from Erlang's `gen_tcp`: the socket that the service manager passes to it or, when run in `!Code`, its own on port 8085 of this machine |
| `!Service` | The description: `run erl-shipment erlang-shipment`, `start asked`, `listen tcp 8085 machine` |
| `README` | What the project is and how to install it |

Ctrl-F5 runs it in `!Code`, where it answers at `http://127.0.0.1:8085/` until Stop is chosen. *Install as a service*, in `!Code`'s Project menu or the Project pane, runs `gleam export erlang-shipment` and creates `Home.Services.!Name` from the `!Service`, any other files beside it, and the shipment as `erlang-shipment`, without the source, `gleam.toml` or the build. `!Services` then starts it. [Writing a service](../riscos/03-writing-a-service.md) explains the template's code.

## Other editors

StrongED and Edit edit Gleam as text. Their task windows run `*Gleam` beside the file. `gleam format` then formats the source in the standard way.

## See also

- [The gleam command](02-the-gleam-command.md)
- [A first session](05-tutorial.md)

# Tcl

Tcl is a small, general-purpose programming language designed for joining programs together. A Tcl script is a sequence of commands, each a line of words, and every value is a string. The language has few rules, so a program reads much like typed commands, and new control structures, procedures and objects are built from the same rules.

On ROSLIN, a desktop inspired by RISC OS and made of ordinary Linux programs, Tcl has two jobs. It is a programming language, for scripts and for desktop programs with their own windows, made with Tk or with ROSLIN's declaritive package. It is also ROSLIN's command shell. At Tcl's prompt, RISC OS `*` commands work as they are typed, their output can be captured as a value, and their errors are Tcl errors.

## Where this Tcl comes from

ROSLIN includes Tcl 9.1.0 and Tk 9.1.0, the Tcl Core Team's releases, unchanged. It is built as a static 64-bit Linux program for Arm and Intel processors, from the releases' source. ROSLIN adds its own parts around it:

- a main program, `tclsh`, which finds its library from its own location, accepts RISC OS file names and handles Escape;
- `wish`, which is Tcl with Tk, over a port of Tk to the desktop, so that a Tk window is a desktop window, in the desktop's theme, with its menus on the Menu button;
- the `riscos` package, built in, which provides SWIs, `*` commands, system variables and RISC OS file names, over libriscos, ROSLIN's library of RISC OS interfaces;
- the `roshell` package, which makes Tcl the shell;
- a notifier, the part of Tcl that waits for events, which waits inside the Wimp's poll when the program has windows;
- the `declaritive` package, which creates the desktop's own windows from a Tcl description;
- the `wimp`, `gamepane`, `gamepad` and `scene3d` packages, written for ROSLIN;
- the `rosapps` and `workflow` packages.

The language and its library are standard Tcl 9.1. A script written for another Tcl 9.1 runs here with the exceptions listed in [Differences](appendix/03-differences.md).

## A first program

Save this as a file of type Tcl, and double-click it:

```tcl
puts "Hello from Tcl [info patchlevel]"
puts "The time is [riscos::var get {Sys$Time}]"
foreach f [riscos::file list [pwd]] {
    puts "  $f"
}
```

Alternatively, type the same lines at Tcl's prompt, which opens when you double-click `!Tcl` in the Languages folder of `Apps`. A program with a window is only a little longer:

```tcl
package require declaritive
set w [declaritive::window {
    type window title Hello
    children {
        {type text id msg text "Press the button"}
        {type button id greet text Greet}
    }
}]
declaritive::bind $w greet {declaritive::set %W msg text "Hello there"}
```

The same program with Tk, saved as a file of type TkScript and double-clicked, runs in `wish`:

```tcl
ttk::label .msg -text "Press the button"
ttk::button .greet -text Greet -command {.msg configure -text "Hello there"}
pack .msg .greet -padx 10 -pady 6
```

## How this manual is arranged

The manual has six parts. Use the Contents, Index and Search tabs to find a subject, or follow the links below.

### Using Tcl

How to start Tcl, use its prompt and run programs.

- [The !Tcl application](guide/01-the-application.md): what is in `!Tcl`, the commands `*Tcl`, `*Tclsh` and `*Workflow`, and the file types.
- [The prompt](guide/02-the-prompt.md): typing commands, the keys, history, Escape and the start-up file.
- [Running programs](guide/03-running-programs.md): scripts, arguments, exit status, run targets and applications.
- [A first session](guide/04-tutorial.md): a tour of the language and ROSLIN's additions.
- [wish, the windowing shell](guide/05-wish.md): `!Wish`, TkScript files, `*Wish`, a first Tk program and how it ends.

### Language reference

The complete language.

- [Syntax](language/01-syntax.md): commands, words, substitution, comments and expansion.
- [Values and types](language/02-values.md): strings, numbers, booleans, lists, dictionaries and indices.
- [Variables](language/03-variables.md): scalars, arrays, scope, `set`, `upvar` and `const`.
- [Expressions](language/04-expressions.md): `expr`, operands, operators and their precedence.
- [Control flow](language/05-control-flow.md): `if`, `switch`, the loops, `break` and `continue`.
- [Procedures](language/06-procedures.md): `proc`, `return`, `eval`, `uplevel`, `apply` and `tailcall`.
- [Namespaces](language/07-namespaces.md): the `namespace` command and ensembles.
- [Packages](language/08-packages.md): `package`, how packages are found, and the packages on ROSLIN.
- [Errors](language/09-errors.md): `error`, `throw`, `catch`, `try`, error codes and background errors.
- [Objects](language/10-objects.md): TclOO classes, objects and methods.
- [Coroutines](language/11-coroutines.md): `coroutine`, `yield` and their relatives.
- [The event loop](language/12-events.md): `after`, `timer`, `vwait` and `update`.

### Library reference

Every built-in command and library procedure.

- [Strings](library/01-strings.md): `string`, `append`, `format`, `scan`, `subst`, `unicode` and `tcl::prefix`.
- [Regular expressions](library/02-regular-expressions.md): `regexp`, `regsub` and the pattern syntax.
- [Lists](library/03-lists.md): every list command.
- [Dictionaries and arrays](library/04-dicts-and-arrays.md): `dict`, `array` and `parray`.
- [Numbers and mathematics](library/05-numbers.md): the math functions, `::tcl::mathop` and number splitting.
- [Files and directories](library/06-files.md): `file`, `glob`, `cd`, `readFile`, `source` and `zipfs`.
- [Channels](library/07-channels.md): `open`, `puts`, `gets`, `socket`, `fconfigure` and `chan`.
- [Binary data and encodings](library/08-binary-and-encodings.md): `binary`, `encoding` and `zlib`.
- [Time](library/09-time.md): `clock`, `time` and `timerate`.
- [Processes and the environment](library/10-processes.md): running Linux programs, `pid`, `exit` and `env`.
- [Introspection and commands](library/11-introspection.md): `info`, `trace`, `rename`, `unknown` and `history`.
- [Interpreters and loading](library/12-interpreters.md): `interp`, safe interpreters and `load`.
- [Script library](library/13-script-library.md): auto-loading, package indexes and modules.
- [Bundled packages](library/14-bundled-packages.md): `msgcat`, `tcltest`, `http` and the others.
- [Global variables](library/15-global-variables.md): `argv`, `env`, `tcl_platform` and the rest.

### RISC OS and ROSLIN

How Tcl reaches RISC OS and the ROSLIN desktop.

- [The shell](riscos/01-the-shell.md): `*` commands in Tcl, `star`, `exec`, `which` and the `roshell` package.
- [The riscos package](riscos/02-the-riscos-package.md): every `riscos::` command.
- [Names, files and variables](riscos/03-names-files-variables.md): RISC OS names, file types, system variables and RISC OS errors.
- [SWIs and memory](riscos/04-swis-and-memory.md): calling SWIs, blocks, and the ROSApps SWIs.
- [Windows](riscos/05-windows.md): the `declaritive` package.
- [The wimp package](riscos/06-the-wimp-package.md): driving other programs' windows.
- [ROSAPPS applications](riscos/07-rosapps.md): the `rosapps` package.
- [Workflows](riscos/08-workflows.md): the `workflow` package and `*Workflow`.
- [The game pane](riscos/09-gamepane.md): the `gamepane` package.
- [The one loop](riscos/10-the-event-loop.md): how Tcl's events and the Wimp's poll are joined.
- [Writing a service](riscos/11-writing-a-service.md): a Tcl script run in the background by the service manager, its port, files and log.

### Tk

Tk, Tcl's window toolkit, on the desktop.

- [Tk on ROSLIN](tk/01-tk-on-roslin.md): what the port provides, where Tk is, and Tk beside Declaritive.
- [Widgets and geometry managers](tk/02-widgets.md): the classic and ttk widgets, `pack`, `grid` and `place`.
- [Events and bindings](tk/03-events.md): `bind`, Select, Menu and Adjust, the keys, the focus and the event loop.
- [Windows and menus](tk/04-windows-and-menus.md): `wm`, the icon bar, and menus on the Menu button.
- [Dialogues, the clipboard and drag and drop](tk/05-dialogues.md): the error box, the save box, the drop box and `tkdnd`.
- [Fonts and the look](tk/06-fonts-and-look.md): outline fonts, the ttk theme `roslin` and the system colours.
- [A Tk application](tk/07-tkapp.md): `!TkApp`, the template in the Samples.

### Appendices

- [Error messages](appendix/01-errors.md)
- [Limits](appendix/02-limits.md)
- [Differences](appendix/03-differences.md) from standard Tcl and from Tk on X11
- [Command table](appendix/04-command-table.md): every command, in alphabetical order
- [Characters and encodings](appendix/05-characters.md)

The [Glossary](glossary.md) explains the terms used in this manual, both Tcl's and RISC OS's.

## Conventions

In syntax lines, words in `?question marks?` may be omitted, `...` means that the preceding word may be repeated, and `a|b` means one of `a` or `b`. Examples in `tcl` blocks are Tcl, and examples in `text` blocks are `*` commands or output. A comment `;# result` after a command shows its result.

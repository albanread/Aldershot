# Introspection and commands

A Tcl program can examine itself. It can list its commands, procedures and variables, read a procedure's body, find where it was called from, and watch variables and commands as they are used. This chapter describes [info](#info), [trace](#trace), [rename](#rename), [unknown](#unknown) and [history](#history), and the unsupported commands in `::tcl::unsupported`.

## The info command

### info

```tcl
info subcommand ?arg ...?
```

An ensemble of questions about the interpreter. `info class` and `info object` are described with [Objects](../language/10-objects.md#info-object).

#### info args

```tcl
info args procName
```

Returns the names of the procedure's arguments.

```tcl
proc greet {name {greeting Hello}} {}
info args greet           ;# name greeting
```

See also: [info](#info), [info body](#info-body).

#### info body

```tcl
info body procName
```

Returns the procedure's body.

See also: [info](#info), [info args](#info-args), [info cmdcount](#info-cmdcount).

#### info cmdcount

```tcl
info cmdcount
```

Returns the number of commands the interpreter has run.

See also: [info](#info), [info body](#info-body), [info cmdtype](#info-cmdtype).

#### info cmdtype

```tcl
info cmdtype commandName
```

Returns the kind of command: `proc`, `alias`, `ensemble`, `import`, `coroutine`, `interp`, `object`, `native` and others. A command written in C, such as `puts` or the `riscos::` commands, is `native`.

```tcl
info cmdtype set             ;# native
info cmdtype star            ;# alias (on ROSLIN)
```

See also: [info](#info), [info cmdcount](#info-cmdcount), [info commands](#info-commands).

#### info commands

```tcl
info commands ?pattern?
```

Returns the names of the commands visible in the current namespace, or those that match the glob pattern. A pattern with `::` searches that namespace.

```tcl
info commands riscos::*      ;# ::riscos::swi ::riscos::var ...
```

See also: [info](#info), [info cmdtype](#info-cmdtype), [info complete](#info-complete).

#### info complete

```tcl
info complete command
```

Returns 1 if `command` is a complete Tcl command, with no unclosed braces, quotes or brackets. ROSLIN's prompt uses it to decide whether to ask for another line.

See also: [info](#info), [info commands](#info-commands), [info constant](#info-constant).

#### info constant

```tcl
info constant varName
```

Returns 1 if the variable is a constant created by [const](../language/03-variables.md#const).

See also: [info](#info), [info complete](#info-complete), [info consts](#info-consts).

#### info consts

```tcl
info consts ?pattern?
```

Returns the names of the constants visible in the current scope.

See also: [info](#info), [info constant](#info-constant), [info coroutine](#info-coroutine).

#### info coroutine

```tcl
info coroutine
```

Returns the fully qualified name of the running coroutine, or an empty string outside one.

See also: [info](#info), [info consts](#info-consts), [info default](#info-default).

#### info default

```tcl
info default procName arg varName
```

If the procedure's argument `arg` has a default value, it stores the value in `varName` and returns 1. Otherwise it returns 0.

See also: [info](#info), [info coroutine](#info-coroutine), [info errorstack](#info-errorstack).

#### info errorstack

```tcl
info errorstack ?interp?
```

Returns the call stack in force when the last error occurred, as a list of pairs: `CALL` with a call's words, `UP` with a level, or `INNER` with a bytecode instruction.

See also: [info](#info), [info default](#info-default), [info exists](#info-exists).

#### info exists

```tcl
info exists varName
```

Returns 1 if the variable exists and has a value, otherwise 0.

```tcl
if {![info exists config]} { set config {} }
```

See also: [info](#info), [info errorstack](#info-errorstack), [info frame](#info-frame).

#### info frame

```tcl
info frame ?number?
```

With no argument, it returns the current stack frame's level. With a number, it returns a dictionary describing that frame: its `type` (`source`, `proc`, `eval` or `precompiled`), its `line`, its `file`, its `cmd`, and more.

See also: [info](#info), [info exists](#info-exists), [info functions](#info-functions).

#### info functions

```tcl
info functions ?pattern?
```

Returns the names of the math functions. See [Math functions](05-numbers.md#math-functions).

See also: [info](#info), [info frame](#info-frame), [info globals](#info-globals).

#### info globals

```tcl
info globals ?pattern?
```

Returns the names of the global variables.

See also: [info](#info), [info functions](#info-functions), [info hostname](#info-hostname).

#### info hostname

```tcl
info hostname
```

Returns the machine's host name.

See also: [info](#info), [info globals](#info-globals), [info level](#info-level).

#### info level

```tcl
info level ?number?
```

With no argument, it returns the current stack level, which is 0 at the top, 1 in a procedure called from the top, and so on. With a positive number, it returns the command and arguments of the call at that level. With 0 or a negative number, the level is relative to the current level.

```tcl
proc whoami {} { lindex [info level 0] 0 }
whoami          ;# whoami
```

See also: [info](#info), [info hostname](#info-hostname), [info library](#info-library).

#### info library

```tcl
info library
```

Returns the directory of Tcl's script library. On ROSLIN it is `!Tcl`'s `lib/tcl9.1`.

See also: [info](#info), [info level](#info-level), [info loaded](#info-loaded).

#### info loaded

```tcl
info loaded ?interp? ?prefix?
```

Returns the packages that are loaded from C, as pairs of a file name and a prefix. On ROSLIN, the riscos package is listed as `{} Riscos`, which is an empty file name, because it is built into `tclsh`, and the prefix `Riscos`.

See also: [info](#info), [info library](#info-library), [info locals](#info-locals).

#### info locals

```tcl
info locals ?pattern?
```

Returns the names of the current procedure's local variables.

See also: [info](#info), [info loaded](#info-loaded), [info nameofexecutable](#info-nameofexecutable).

#### info nameofexecutable

```tcl
info nameofexecutable
```

Returns the full path of the program that is running. On ROSLIN it is `!Tcl`'s `bin/tclsh`, as a Linux path.

See also: [info](#info), [info locals](#info-locals), [info patchlevel](#info-patchlevel).

#### info patchlevel

```tcl
info patchlevel
```

Returns Tcl's exact version, which is `9.1.0`.

See also: [info](#info), [info nameofexecutable](#info-nameofexecutable), [info procs](#info-procs).

#### info procs

```tcl
info procs ?pattern?
```

Returns the names of the procedures in the current namespace.

See also: [info](#info), [info patchlevel](#info-patchlevel), [info script](#info-script).

#### info script

```tcl
info script ?fileName?
```

Returns the name of the file being run by [source](06-files.md#source), or by `tclsh` as its script, or an empty string. With `fileName`, it sets the name.

See also: [info](#info), [info procs](#info-procs), [info sharedlibextension](#info-sharedlibextension).

#### info sharedlibextension

```tcl
info sharedlibextension
```

Returns the extension of shared libraries on this system, `.so`. ROSLIN's Tcl cannot load them. See [load](12-interpreters.md#load).

See also: [info](#info), [info script](#info-script), [info tclversion](#info-tclversion).

#### info tclversion

```tcl
info tclversion
```

Returns Tcl's version, which is `9.1`.

See also: [info](#info), [info sharedlibextension](#info-sharedlibextension), [info vars](#info-vars).

#### info vars

```tcl
info vars ?pattern?
```

Returns the names of the variables visible in the current scope: local, global and namespace variables linked into it.

See also: [info](#info), [info tclversion](#info-tclversion).

## Traces

### trace

```tcl
trace add type name ops command
trace remove type name ops command
trace info type name
```

Arranges for `command` to run when something happens to a variable or a command. `type` is `variable`, `command` or `execution`.

| Type | Operations | The command is called with |
|---|---|---|
| `variable` | `array`, `read`, `write`, `unset` | The variable's name, the element's index (or an empty string), and the operation |
| `command` | `rename`, `delete` | The old name, the new name, and the operation |
| `execution` | `enter`, `leave`, `enterstep`, `leavestep` | The command line; for `leave`, also its return code and result; and the operation |

`trace remove` removes a trace with the same operations and command. `trace info` returns a list of the traces, each a list of operations and a command.

A variable trace runs before a read returns and after a write completes. It may change the variable. An error in a read or write trace becomes the error of the access.

```tcl
proc watch {name index op} {
    upvar 1 $name v
    puts "$name was set to $v"
}
trace add variable total write watch
set total 5           ;# prints: total was set to 5

trace add execution puts enter {apply {{cmd op} { puts stderr "-> $cmd" }}}
```

ROSLIN uses a read trace on `env` to provide RISC OS system variables through it. See [env](10-processes.md#env).

Errors: `bad operation "x": must be array, read, unset, or write`.

See also: [info](#info), [rename](#rename), [Variables](../language/03-variables.md).

## Commands

### rename

```tcl
rename oldName newName
```

Renames the command `oldName` to `newName`. An empty `newName` deletes the command.

```tcl
rename puts ::tcl::real_puts
proc puts {args} { ::tcl::real_puts {*}$args }
rename oldproc {}
```

ROSLIN's shell renames Tcl's `exec` to `::tcl::unix_exec` and Tcl's `unknown` to `::tcl::unknown_tcl`.

On ROSLIN, `Rename` with a capital letter is RISC OS's `*Rename` command, which renames a file. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

Errors: `can't rename "x": command doesn't exist`. `can't rename to "y": command already exists`.

See also: [unknown](#unknown).

### unknown

```tcl
unknown cmdName ?arg ...?
```

The procedure that Tcl calls when a command cannot be found, with the command's words as its arguments. Its result is used as the result of the command. A program may replace it.

Tcl's standard `unknown` performs these steps in turn:

1. It tries to load the command from the script library with [auto_load](13-script-library.md#auto_load).
2. When Tcl is used interactively, it runs a program of that name on `PATH`, unless `auto_noexec` is set.
3. When Tcl is used interactively, it accepts history forms such as `!!`, and unique abbreviations of commands.
4. Otherwise it raises `invalid command name "cmdName"`.

On ROSLIN, the shell provides its own `unknown`. It first tries the word as a RISC OS `*` command, and keeps Tcl's procedure as `::tcl::unknown_tcl` for the cases it does not handle. See [Unknown words](../riscos/01-the-shell.md#unknown-words).

See also: [rename](#rename).

## History

### history

```tcl
history ?subcommand? ?arg ...?
```

Keeps a list of the commands typed at the prompt, each numbered as an event. ROSLIN's prompt adds each command it runs. With no subcommand, `history` lists the recent events.

| Subcommand | Effect |
|---|---|
| `add command ?exec?` | Adds a command to the list. With `exec`, also runs it. |
| `change newValue ?event?` | Replaces an event's text |
| `clear` | Empties the list |
| `event ?event?` | Returns an event's text, by default the last |
| `info ?count?` | Returns the last `count` events, numbered |
| `keep ?count?` | Sets or returns how many events are kept. The default is 20. |
| `nextid` | Returns the number the next event will have |
| `redo ?event?` | Runs an event again |

An event is a number, a negative number counting back from the last, or the start of a command's text.

At the prompt, `!!` runs the last command again, `!n` runs event `n`, and `^old^new` runs the last command with `old` replaced by `new`.

The Up and Down keys at ROSLIN's prompt recall lines from the line editor's own list, which is separate from `history`. See [The prompt](../guide/02-the-prompt.md#the-keys).

See also: [The prompt](../guide/02-the-prompt.md), [unknown](#unknown).

## Unsupported commands

### ::tcl::unsupported

The namespace `::tcl::unsupported` contains commands for examining Tcl's internals. They may change between versions.

| Command | Purpose |
|---|---|
| `::tcl::unsupported::disassemble type ?arg ...?` | Shows the bytecode of a `proc`, `lambda`, `method`, `script` or the like, as text |
| `::tcl::unsupported::getbytecode type ?arg ...?` | The same, as a dictionary |
| `::tcl::unsupported::representation value` | Describes a value's internal representation |
| `::tcl::unsupported::assemble code` | Runs bytecode written in Tcl's assembly language |
| `::tcl::unsupported::corotype coroName` | Reports how a coroutine is suspended: `yield`, `yieldto` or `active` |
| `::tcl::unsupported::grapheme ...` | Splits strings into grapheme clusters |
| `::tcl::unsupported::loadIcu` | Loads the ICU library, which ROSLIN's Tcl does not have |

```tcl
::tcl::unsupported::representation [expr {1 + 1}]
```

See also: [info](#info), [::tcl::build-info](12-interpreters.md#tclbuild-info).

## See also

- [Procedures](../language/06-procedures.md)
- [Interpreters](12-interpreters.md)
- [The shell](../riscos/01-the-shell.md)

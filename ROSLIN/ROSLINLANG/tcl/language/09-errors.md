# Errors

An error is a return code of 1 that travels up from the command that failed. Each command it passes through stops, unless it catches the error. At the top level, Tcl prints the message. An error carries three things:

| Part | Where it is kept | What it is |
|---|---|---|
| The message | The result | A sentence for a person to read |
| The error code | `-errorcode` in the options, and the global `errorCode` | A list for a program to test. Its first element names the class of error. |
| The stack trace | `-errorinfo` in the options, and the global `errorInfo` | The message followed by the commands the error passed through |

## Raising errors

### error

```tcl
error message ?info? ?code?
```

Raises an error with the message `message`. `info`, if given and not empty, starts the stack trace. `code`, if given, is the error code, and the default is `NONE`.

```tcl
proc divide {a b} {
    if {$b == 0} { error "cannot divide $a by zero" "" {MYAPP DIVZERO} }
    expr {$a / $b}
}
```

On ROSLIN, `Error` with a capital letter is RISC OS's `*Error` command. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [throw](#throw), [return](06-procedures.md#return).

### throw

```tcl
throw type message
```

Raises an error whose error code is the list `type` and whose message is `message`. It is the same as `return -code error -level 0 -errorcode $type $message`.

```tcl
throw {MYAPP NOTFOUND} "no such record: $id"
```

Errors: `type must be non-empty list`.

See also: [try](#try), [error](#error).

## Catching errors

### catch

```tcl
catch script ?resultVarName? ?optionsVarName?
```

Runs `script` and returns its return code as an integer: 0 for ok, 1 for an error, and 2, 3 or 4 for return, break and continue. The result or the error message is stored in `resultVarName`. The return options are stored, as a dictionary, in `optionsVarName`.

The options dictionary always contains `-code` and `-level`. After an error it also contains `-errorcode`, `-errorinfo`, `-errorline` and `-errorstack`.

```tcl
if {[catch {open missing.txt} msg opts]} {
    puts "failed: $msg"
    puts "code: [dict get $opts -errorcode]"   ;# POSIX ENOENT {no such file or directory}
}
```

See also: [try](#try), [return](06-procedures.md#return).

### try

```tcl
try body ?handler ...? ?finally script?
```

Runs `body` and then the first handler that matches its outcome. A `finally` script always runs last, whatever happened. The handlers are these:

| Handler | Runs when |
|---|---|
| `on code variableList script` | The body's return code is `code`: `ok`, `error`, `return`, `break`, `continue`, or an integer |
| `trap pattern variableList script` | The body raised an error whose error code starts with the elements of the list `pattern` |

`variableList` names up to two variables. The first receives the result or message, and the second the options dictionary. Either may be omitted. The handler's result becomes the result of `try`. If no handler matches, the body's outcome passes on, after the `finally` script.

```mermaid
flowchart TD
    A["Run the body"] --> C{"Does a trap or on handler match its outcome?"}
    C -->|"yes"| D["Run the first matching handler"]
    C -->|"no"| E["Keep the body's outcome"]
    D --> F["Run the finally script, if any"]
    E --> F
    F --> G["Return the handler's or the body's outcome"]
```

An error raised inside a handler or in the `finally` script replaces the outcome that was passing through.

```tcl
try {
    set f [open $name r]
    set data [read $f]
} trap {POSIX ENOENT} {} {
    set data ""
} on error {msg} {
    puts stderr "could not read $name: $msg"
} finally {
    if {[info exists f]} { close $f }
}
```

On ROSLIN, RISC OS errors have the error code `RISCOS number message`, so a script can trap them by number:

```tcl
try {
    star Type Home.NoSuchFile
} trap {RISCOS 0xD6} {msg} {
    puts "not there: $msg"
}
```

See also: [catch](#catch), [throw](#throw).

## The stack trace

`errorInfo`, or `-errorinfo` in the options, is text that grows as the error passes up. Each procedure and each command that ran a script adds lines that show where the error occurred.

```text
cannot divide 5 by zero
    while executing
"error "cannot divide $a by zero" "" {MYAPP DIVZERO}"
    (procedure "divide" line 2)
    invoked from within
"divide 5 0"
```

`-errorline` is the line, within the script passed to `catch` or `try`, where the error occurred. `-errorstack` is a list of the calls in force when it occurred. See [info errorstack](../library/11-introspection.md#info-errorstack).

## Background errors

An error in a script that runs from the event loop, such as an [after](12-events.md#after) script, a file event or a window's binding, has no caller to catch it. Tcl passes it to the interpreter's background error handler.

### interp bgerror

```tcl
interp bgerror path ?cmdPrefix?
```

Sets or returns the background error handler of the interpreter `path`. Use `{}` for the current interpreter. The handler is called with the message and the options dictionary appended. The default handler calls the procedure `bgerror` if one is defined, and otherwise prints the stack trace on standard error.

```tcl
interp bgerror {} {apply {{msg opts} {
    puts stderr "background: $msg"
}}}
```

On ROSLIN, a program with windows that was not started from the prompt has nobody to read standard error. The [declaritive package](../riscos/05-windows.md#declaritivetask) then replaces the default handler with one that shows the error in an error box, titled with the task's name, as well as printing it.

See also: [bgerror](#bgerror).

### bgerror

```tcl
bgerror message
```

A procedure that a program may define. The default background error handler calls it with the message, if it exists. It is the older way to handle background errors, and [interp bgerror](#interp-bgerror) is preferred.

See also: [interp bgerror](#interp-bgerror).

## Error codes

The first element of an error code shows what raised it. These are the classes that a ROSLIN script may encounter:

| Class | Raised by | Form |
|---|---|---|
| `NONE` | `error` without a code | `NONE` |
| `TCL` | Tcl itself | `TCL kind ...`, such as `TCL LOOKUP COMMAND name`, `TCL WRONGARGS`, `TCL CANCEL IUNWIND` |
| `ARITH` | Arithmetic | `ARITH DIVZERO msg`, `ARITH DOMAIN msg`, `ARITH OVERFLOW msg`, `ARITH IOVERFLOW msg` |
| `POSIX` | Linux system calls | `POSIX ENOENT {no such file or directory}` and the like |
| `CHILDSTATUS` | [::tcl::unix_exec](../library/10-processes.md#tclunix_exec) | `CHILDSTATUS pid status` |
| `RISCOS` | `*` commands, SWIs, Declaritive, Escape | `RISCOS 0xNN message`. See [RISC OS errors](../riscos/03-names-files-variables.md#risc-os-errors). |
| `WIMP` | The [wimp package](../riscos/06-the-wimp-package.md) and `riscos::ctl` | `WIMP nocontrol msg`, `WIMP nodesktop msg`, `WIMP failed msg`, `WIMP nowindow w`, `WIMP unsupported what`, `WIMP nomenu level`, `WIMP nomenuitem text` |
| `ROSAPPS` | The [rosapps package](../riscos/07-rosapps.md) | `ROSAPPS app message`, with message `ended`, `timeout`, `not found`, `not running` or the engine's text |
| `DECLARITIVE` | The [declaritive package](../riscos/05-windows.md) | `DECLARITIVE notask`, `DECLARITIVE spec value`, `DECLARITIVE timeout w id prop` |
| `WORKFLOW` | The [workflow package](../riscos/08-workflows.md) | `WORKFLOW check`, `WORKFLOW run` |

The full list of messages is in [Error messages](../appendix/01-errors.md).

## Escape

Pressing Escape in a task window while a command typed at the prompt runs ends that command with the error `Escape`, whose error code is `RISCOS 0x11 Escape`. The prompt then returns. A script run on its own, not at the prompt, is ended by Escape as any program is. See [The prompt](../guide/02-the-prompt.md#escape).

## See also

- [Procedures](06-procedures.md), for [return](06-procedures.md#return)
- [Error messages](../appendix/01-errors.md)

# Procedures

A procedure is a command written in Tcl. [proc](#proc) defines one, and from then on it is called like any other command. This chapter also covers the commands that evaluate scripts: [eval](#eval), [uplevel](#uplevel), [apply](#apply) and [tailcall](#tailcall).

## Defining and calling

```tcl
proc greet {name {greeting Hello}} {
    return "$greeting, $name!"
}
greet Ada              ;# Hello, Ada!
greet Ada Goodbye      ;# Goodbye, Ada!
```

Each call gets a new local scope. The arguments become local variables. The procedure's result is the value passed to [return](#return), or, without a `return`, the result of the last command in the body.

### proc

```tcl
proc name args body
```

Creates the command `name`. If a command of that name exists, it is replaced. `proc` returns an empty string.

| Argument | Meaning |
|---|---|
| `name` | The command's name. A qualified name such as `::util::max` creates it in that namespace, which must exist. An unqualified name creates it in the current namespace. |
| `args` | The list of formal arguments. Each element is a name, or a list of a name and a default value. |
| `body` | The script to run when the procedure is called |

The argument list follows these rules:

- An argument with a default may be omitted by the caller. Arguments without defaults that come after one with a default must still be supplied.
- If the last argument is named `args`, it collects all the remaining actual arguments as a list. It may be empty.
- Any other mismatch is an error: `wrong # args: should be "greet name ?greeting?"`.

```tcl
proc sum {args} {
    set total 0
    foreach n $args { incr total $n }
    return $total
}
sum 1 2 3      ;# 6
```

A procedure can be renamed with [rename](../library/11-introspection.md#rename) and examined with [info args](../library/11-introspection.md#info-args), [info body](../library/11-introspection.md#info-body) and [info default](../library/11-introspection.md#info-default).

See also: [apply](#apply), [return](#return), [namespace eval](07-namespaces.md#namespace-eval).

### return

```tcl
return ?-code code? ?-level level? ?-errorcode list? ?-errorinfo info? ?-errorstack list? ?-options dict? ?result?
```

Ends the current procedure, or the script being run by [source](../library/06-files.md#source), and returns `result` as its result. The default result is an empty string.

| Option | Meaning |
|---|---|
| `-code code` | The return code the caller sees: `ok`, `error`, `return`, `break`, `continue`, or an integer. The default is `ok`. |
| `-level level` | How many levels up the code takes effect. The default is 1, the caller. With `-level 0`, `return` returns the code itself, immediately. |
| `-errorcode list` | With `-code error`, the value for `errorCode`. The default is `NONE`. |
| `-errorinfo info` | With `-code error`, the start of the stack trace in `errorInfo` |
| `-errorstack list` | With `-code error`, the value that [info errorstack](../library/11-introspection.md#info-errorstack) returns |
| `-options dict` | A dictionary of these options, such as the one [catch](09-errors.md#catch) stores |

```tcl
proc check {n} {
    if {$n < 0} {
        return -code error -errorcode {MYAPP NEGATIVE} "negative: $n"
    }
    return ok
}
```

See also: [error](09-errors.md#error), [throw](09-errors.md#throw), [break](05-control-flow.md#break).

## Evaluating scripts

### eval

```tcl
eval arg ?arg ...?
```

Joins its arguments as [concat](../library/03-lists.md#concat) does and runs the result as a script in the current scope. It returns the script's result.

```tcl
set cmd [list puts "hello world"]
eval $cmd
```

Build the script with [list](../library/03-lists.md#list) so that each word stays one word. To call a command with the elements of a list as its arguments, [argument expansion](01-syntax.md#argument-expansion) is clearer: `puts {*}$args`.

On ROSLIN, `Eval` with a capital letter is RISC OS's `*Eval` command, which evaluates an integer or string expression. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [uplevel](#uplevel), [subst](../library/01-strings.md#subst).

### uplevel

```tcl
uplevel ?level? arg ?arg ...?
```

Joins its arguments as [eval](#eval) does, and runs the result in the scope of another stack frame. It returns the script's result.

| Level | Frame |
|---|---|
| `1` (the default) | The caller of the current procedure |
| `N` | `N` frames up |
| `#0` | The global frame |
| `#N` | Absolute level `N` |

```tcl
proc repeat {n body} {
    for {set i 0} {$i < $n} {incr i} {
        uplevel 1 $body
    }
}
set total 0
repeat 3 { incr total }
puts $total   ;# 3
```

`uplevel` lets a procedure define a new control structure, because the body runs in the caller's variables.

Errors: `bad level "x"`.

See also: [upvar](03-variables.md#upvar), [info level](../library/11-introspection.md#info-level).

### apply

```tcl
apply func ?arg ...?
```

Calls an anonymous procedure. `func` is a list of two or three elements: an argument list, a body, and optionally the namespace to run in. The arguments follow the rules of [proc](#proc).

```tcl
set square {{x} { expr {$x * $x} }}
apply $square 9                        ;# 81
lmap n {1 2 3} { apply $square $n }    ;# 1 4 9
```

A value of this form is often called a lambda. It can be stored, passed to procedures and supplied to commands such as [lsort -command](../library/03-lists.md#lsort).

Errors: `can't interpret "x" as a lambda expression`.

See also: [proc](#proc).

### tailcall

```tcl
tailcall command ?arg ...?
```

Replaces the current procedure's call with a call of `command`. The current procedure returns immediately and `command` runs in the caller's frame. Its result becomes the procedure's result. The command name is resolved in the current namespace before the procedure's frame is removed.

```tcl
proc countdown {n} {
    if {$n == 0} { return done }
    tailcall countdown [expr {$n - 1}]
}
countdown 100000     ;# no deep stack
```

Errors: `tailcall can only be called from a proc, lambda or method`.

See also: [uplevel](#uplevel), [coroutine](11-coroutines.md#coroutine).

## Recursion and the stack

A procedure may call itself. Each call adds a level to the stack. The default limit is 1000 nested calls, and beyond it Tcl reports the error `too many nested evaluations (infinite loop?)`. [interp recursionlimit](../library/12-interpreters.md#interp-recursionlimit) changes the limit. A [tailcall](#tailcall) does not add a level.

## Commands as values

A command name is a string, so it can be stored in a variable, passed to a procedure and called later. A command prefix is a list of a command and some leading arguments, to which the caller adds more when it calls it.

```tcl
proc apply-to-each {cmdPrefix list} {
    lmap x $list { {*}$cmdPrefix $x }
}
apply-to-each {string toupper} {a b c}      ;# A B C
apply-to-each {format %03d} {1 22 333}      ;# 001 022 333
```

Callbacks in Tcl, such as the scripts passed to [after](12-events.md#after), [trace](../library/11-introspection.md#trace) and [declaritive::bind](../riscos/05-windows.md#declaritivebind), are written this way.

## See also

- [Variables](03-variables.md), for [upvar](03-variables.md#upvar) and [global](03-variables.md#global)
- [Namespaces](07-namespaces.md)
- [Coroutines](11-coroutines.md)
- [Errors](09-errors.md)

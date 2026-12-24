# Variables

A variable is a name that holds a value. Tcl has scalar variables, which hold one value, and arrays, which hold a collection of values indexed by strings. Variables need no declaration, because `set` creates one when it first assigns it a value.

## Names and scope

A variable name may contain any characters. Names made of letters, digits and underscores can be read with `$name`. Other names need `${name}` or the [set](#set) command.

Each variable lives in one of these places:

- **A procedure's local scope.** A variable set inside a procedure body is local to that call, and disappears when the procedure returns.
- **A namespace.** A variable outside any procedure is in the current namespace, which at the top level is the global namespace `::`. A fully qualified name such as `::config::path` names a namespace variable from anywhere.

Inside a procedure, a global or namespace variable is visible only after [global](#global), [variable](#variable) or [upvar](#upvar) has linked it into the local scope, or when it is named with `::`.

```tcl
set count 0
proc bump {} {
    global count
    incr count
}
bump
puts $count     ;# 1
```

## Arrays

An array is a variable that holds elements. Each element has a name, called its index, and a value. The index is any string. Write an element as `name(index)`.

```tcl
set age(Ada) 36
set age(Alan) 41
foreach who [array names age] { puts "$who: $age($who)" }
```

An array cannot also be a scalar. An array cannot be passed by value. Instead, pass its name and use [upvar](#upvar), or convert it with [array get](../library/04-dicts-and-arrays.md#array-get). A [dictionary](02-values.md#dictionaries) is often more convenient, because it is a value.

The index is a single string. A comma or a space in it is part of the index, so `a(1,2)` and `a(1, 2)` are different elements.

## The commands

### set

```tcl
set varName ?value?
```

With two arguments, `set` assigns the value `value` to the variable `varName`, creating it if it does not exist, and returns the value. With one argument, it returns the variable's current value.

| Argument | Meaning |
|---|---|
| `varName` | A scalar name, an array element `name(index)`, or a qualified name such as `::ns::x` |
| `value` | The new value |

```tcl
set x 10            ;# 10
set x               ;# 10
set colour(sky) blue
```

Errors: `can't read "x": no such variable` when reading a variable that does not exist. `can't set "a": variable is array` when `a` is an array. `can't set "x(1)": variable isn't array` when `x` is a scalar.

On ROSLIN, `set` written in lower case is always Tcl's command. `Set`, or `*Set`, is RISC OS's command for system variables. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [unset](#unset), [const](#const), [info exists](../library/11-introspection.md#info-exists).

### unset

```tcl
unset ?-nocomplain? ?--? ?name ...?
```

Removes each named variable or array element. Unsetting an array name removes the whole array. It returns an empty string.

| Option | Meaning |
|---|---|
| `-nocomplain` | Do not report an error for a name that does not exist |
| `--` | The end of the options. A following name may start with `-`. |

```tcl
unset -nocomplain tmp
unset age(Alan)
```

Errors: `can't unset "x": no such variable`.

See also: [set](#set), [array unset](../library/04-dicts-and-arrays.md#array-unset).

### incr

```tcl
incr varName ?increment?
```

Adds `increment` to the integer in `varName` and returns the new value. The increment defaults to 1 and may be negative. If the variable does not exist, it is created with the value of the increment.

```tcl
set n 5
incr n          ;# 6
incr n -2       ;# 4
incr total 10   ;# 10, total created
```

Errors: `expected integer but got "abc"` when the variable or the increment is not an integer.

See also: [append](../library/01-strings.md#append), [expr](04-expressions.md#expr).

### global

```tcl
global ?varName ...?
```

Links each named global variable into the current procedure's local scope, so that the procedure reads and writes the global. Outside a procedure `global` does nothing. A name may be qualified, in which case the local name is its last part.

```tcl
proc reset {} {
    global count total
    set count 0
    set total 0
}
```

See also: [variable](#variable), [upvar](#upvar).

### variable

```tcl
variable ?name value ...? name ?value?
```

Declares variables in the current namespace. Inside a procedure, it also links each one into the procedure's local scope. A `value`, if given, is assigned. A name without a value is created but stays undefined until something sets it.

```tcl
namespace eval counter {
    variable n 0
    proc next {} {
        variable n
        incr n
    }
}
counter::next   ;# 1
```

`variable` with an array element name is an error. Declare the array, then set its elements.

See also: [global](#global), [namespace eval](07-namespaces.md#namespace-eval).

### upvar

```tcl
upvar ?level? otherVar myVar ?otherVar myVar ...?
```

Makes the local name `myVar` refer to the variable `otherVar` in another stack frame. This is how a procedure receives a variable by name.

| Argument | Meaning |
|---|---|
| `level` | The frame. `1` (the default) is the caller, `#0` is the global frame and `#N` is absolute level `N`. |
| `otherVar` | The variable's name in that frame, which may be an array or an element |
| `myVar` | The local name to use for it |

```tcl
proc double {varName} {
    upvar 1 $varName v
    set v [expr {$v * 2}]
}
set x 21
double x
puts $x     ;# 42
```

Errors: `variable "v" already exists` when `myVar` is already a local variable. `bad level "x"` for an invalid level.

See also: [uplevel](06-procedures.md#uplevel), [namespace upvar](07-namespaces.md#namespace-upvar).

### const

```tcl
const varName value
```

Creates the variable `varName` with the value `value` and marks it constant. Any later attempt to set, unset or append to it is an error. If a constant of that name already exists, `const` does nothing and leaves its value unchanged. It returns an empty string.

```tcl
const PI 3.14159265358979
set PI 3        ;# error
```

Errors: `can't set "PI": variable is a constant`. `const` on an existing ordinary variable fails with `can't make constant "x": variable already exists`, with the error code `TCL LOOKUP CONST`.

See also: [info constant](../library/11-introspection.md#info-constant), [info consts](../library/11-introspection.md#info-consts).

## Special variables

Tcl and ROSLIN set several global variables, such as `argv`, `env` and `errorInfo`. They are listed in [Global variables](../library/15-global-variables.md).

On ROSLIN, reading `$env(Name)` when Linux's environment has no variable `Name` returns the RISC OS system variable of that name. See [System variables](../riscos/03-names-files-variables.md#system-variables).

## Traces

A trace runs a script when a variable is read, written or unset. See [trace](../library/11-introspection.md#trace).

## See also

- [Procedures](06-procedures.md)
- [Namespaces](07-namespaces.md)
- [Dictionaries and arrays](../library/04-dicts-and-arrays.md)

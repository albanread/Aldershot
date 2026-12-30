# Namespaces

A namespace is a named collection of commands and variables. Namespaces keep the names of one package apart from another's. The global namespace is `::`. Namespaces nest, and their names are joined with `::`, as in `::riscos::var` or `::declaritive::window`.

## Names

| Name | Meaning |
|---|---|
| `x` | Relative: looked for in the current namespace |
| `a::x` | Relative: `x` in the child `a` of the current namespace |
| `::a::x` | Absolute: `x` in the namespace `::a` |

A command name that is not found in the current namespace is looked for along the namespace's path (see [namespace path](#namespace-path)) and then in the global namespace. A variable name inside a namespace is not looked for in the global namespace, so declare it with [variable](03-variables.md#variable).

```tcl
namespace eval geometry {
    variable unit cm
    proc area {w h} {
        variable unit
        return "[expr {$w * $h}] $unit²"
    }
}
geometry::area 3 4     ;# 12 cm²
```

On ROSLIN the packages use their own namespaces: `riscos`, `roshell`, `wimp`, `declaritive`, `scene3d`, `rosapps`, `workflow`, `gamepane` and `gamepad`. See [RISC OS and ROSLIN](../riscos/01-the-shell.md).

## The namespace command

`namespace` is an ensemble, in which the second word names a subcommand.

### namespace

```tcl
namespace subcommand ?arg ...?
```

The subcommands are listed below. Each has its own entry.

| Subcommand | Purpose |
|---|---|
| `children` | List child namespaces |
| `code` | Wrap a script so it runs in this namespace later |
| `current` | The current namespace's name |
| `delete` | Delete namespaces |
| `ensemble` | Create a command whose subcommands are a namespace's commands |
| `eval` | Run a script in a namespace, creating it if needed |
| `exists` | Test whether a namespace exists |
| `export` | Mark commands that other namespaces may import |
| `forget` | Remove imported commands |
| `import` | Import exported commands |
| `inscope` | Run a script in a namespace, with extra arguments |
| `origin` | The original command behind an imported one |
| `parent` | A namespace's parent |
| `path` | The command resolution path |
| `qualifiers` | A name without its last part |
| `tail` | A name's last part |
| `unknown` | The handler for unknown commands in a namespace |
| `upvar` | Link namespace variables into the local scope |
| `which` | The fully qualified name of a command or variable |

#### namespace children

```tcl
namespace children ?namespace? ?pattern?
```

Returns the fully qualified names of the children of `namespace`, which defaults to the current one. With `pattern`, only names that match it as [string match](../library/01-strings.md#string-match) does are returned.

```tcl
namespace children ::     ;# ::tcl ::oo ::riscos ::roshell ... (on ROSLIN)
```

See also: [namespace](#namespace), [namespace code](#namespace-code).

#### namespace code

```tcl
namespace code script
```

Returns a script that, when it is run later from anywhere, runs `script` in the current namespace. Extra words appended to the result are passed as arguments. It is used for callbacks.

```tcl
namespace eval app {
    proc tick {} { puts tick }
    after 1000 [namespace code tick]
}
```

See also: [namespace](#namespace), [namespace children](#namespace-children), [namespace current](#namespace-current).

#### namespace current

```tcl
namespace current
```

Returns the fully qualified name of the current namespace, such as `::` or `::app`.

See also: [namespace](#namespace), [namespace code](#namespace-code), [namespace delete](#namespace-delete).

#### namespace delete

```tcl
namespace delete ?namespace ...?
```

Deletes each namespace with its variables, commands and children. Errors: `unknown namespace "x" in namespace delete command`.

See also: [namespace](#namespace), [namespace current](#namespace-current), [namespace ensemble](#namespace-ensemble).

#### namespace ensemble

```tcl
namespace ensemble create ?option value ...?
namespace ensemble configure command ?option? ?value ...?
namespace ensemble exists command
```

An ensemble is a command whose first argument selects a subcommand, as `string` and `dict` do. `create` makes one from the current namespace, `configure` reads or changes one and `exists` tests whether a command is one.

| Option | Meaning |
|---|---|
| `-command name` | The ensemble's name. By default, the namespace's name. |
| `-map dict` | Subcommand names and the command prefixes they run |
| `-subcommands list` | The subcommand names. By default, the namespace's exported commands. |
| `-parameters list` | Arguments that come before the subcommand name |
| `-prefixes bool` | Whether unique abbreviations are accepted. The default is 1. |
| `-unknown prefix` | A command to call for an unknown subcommand |
| `-namespace` | Read only: the ensemble's namespace |

```tcl
namespace eval shape {
    namespace export square circle
    proc square {s} { expr {$s * $s} }
    proc circle {r} { expr {3.14159 * $r * $r} }
    namespace ensemble create
}
shape square 4    ;# 16
```

Errors: `unknown or ambiguous subcommand "x": must be circle, or square`.

See also: [namespace](#namespace), [namespace delete](#namespace-delete), [namespace eval](#namespace-eval).

#### namespace eval

```tcl
namespace eval namespace arg ?arg ...?
```

Joins the arguments as [eval](06-procedures.md#eval) does and runs the result in `namespace`, creating the namespace and any parents if they do not exist. It returns the script's result.

See also: [namespace](#namespace), [namespace ensemble](#namespace-ensemble), [namespace exists](#namespace-exists).

#### namespace exists

```tcl
namespace exists namespace
```

Returns 1 if the namespace exists, otherwise 0.

See also: [namespace](#namespace), [namespace eval](#namespace-eval), [namespace export](#namespace-export).

#### namespace export

```tcl
namespace export ?-clear? ?pattern ...?
```

Adds the commands of the current namespace that match each glob pattern to its export list. With `-clear`, empties the list first. With no patterns, returns the list.

See also: [namespace](#namespace), [namespace exists](#namespace-exists), [namespace forget](#namespace-forget).

#### namespace forget

```tcl
namespace forget ?pattern ...?
```

Removes imported commands that match the qualified patterns from the current namespace.

See also: [namespace](#namespace), [namespace export](#namespace-export), [namespace import](#namespace-import).

#### namespace import

```tcl
namespace import ?-force? ?pattern ...?
```

Imports the exported commands that match each qualified pattern, such as `::shape::*`, into the current namespace. With `-force`, an import replaces an existing command of the same name. With no patterns, returns the names of the imported commands.

```tcl
namespace import ::riscos::var
var get {Sys$Time}
```

Errors: `can't import command "x": already exists`.

See also: [namespace](#namespace), [namespace forget](#namespace-forget), [namespace inscope](#namespace-inscope).

#### namespace inscope

```tcl
namespace inscope namespace script ?arg ...?
```

Runs `script` in `namespace`, with each `arg` appended as a list element. It is the command that [namespace code](#namespace-code) builds calls to.

See also: [namespace](#namespace), [namespace import](#namespace-import), [namespace origin](#namespace-origin).

#### namespace origin

```tcl
namespace origin command
```

Returns the fully qualified name of the command that `command` was imported from, following chains of imports.

See also: [namespace](#namespace), [namespace inscope](#namespace-inscope), [namespace parent](#namespace-parent).

#### namespace parent

```tcl
namespace parent ?namespace?
```

Returns the parent of `namespace`, or of the current namespace. The global namespace has an empty parent.

See also: [namespace](#namespace), [namespace origin](#namespace-origin), [namespace path](#namespace-path).

#### namespace path

```tcl
namespace path ?namespaceList?
```

Sets or returns the list of namespaces in which the current namespace looks for commands after itself and before the global namespace.

See also: [namespace](#namespace), [namespace parent](#namespace-parent), [namespace qualifiers](#namespace-qualifiers).

#### namespace qualifiers

```tcl
namespace qualifiers string
```

Returns everything before the last `::` in `string`. `namespace qualifiers ::a::b::c` is `::a::b`. The namespaces need not exist.

See also: [namespace](#namespace), [namespace path](#namespace-path), [namespace tail](#namespace-tail).

#### namespace tail

```tcl
namespace tail string
```

Returns the part after the last `::`. `namespace tail ::a::b::c` is `c`.

See also: [namespace](#namespace), [namespace qualifiers](#namespace-qualifiers), [namespace unknown](#namespace-unknown).

#### namespace unknown

```tcl
namespace unknown ?script?
```

Sets or returns the command prefix that the current namespace calls when a command cannot be found. An empty value restores the default, which calls the global [unknown](../library/11-introspection.md#unknown). On ROSLIN, the global `unknown` is the shell's. See [The shell](../riscos/01-the-shell.md#unknown-words).

See also: [namespace](#namespace), [namespace tail](#namespace-tail), [namespace upvar](#namespace-upvar).

#### namespace upvar

```tcl
namespace upvar namespace ?otherVar myVar ...?
```

Links each variable `otherVar` of `namespace` to the local name `myVar`, as [upvar](03-variables.md#upvar) does for stack frames.

See also: [namespace](#namespace), [namespace unknown](#namespace-unknown), [namespace which](#namespace-which).

#### namespace which

```tcl
namespace which ?-command? ?-variable? name
```

Returns the fully qualified name of the command, or with `-variable` the variable, that `name` refers to from the current namespace, or an empty string if there is none.

```tcl
namespace which -command puts      ;# ::puts
namespace which -command Cat       ;# (empty: Cat is a * command, not a Tcl command)
```

The shell's [which](../riscos/01-the-shell.md#which) command distinguishes Tcl's commands from `*` commands.

See also: [namespace](#namespace), [namespace upvar](#namespace-upvar).

## See also

- [Packages](08-packages.md)
- [Objects](10-objects.md)
- [Variables](03-variables.md)

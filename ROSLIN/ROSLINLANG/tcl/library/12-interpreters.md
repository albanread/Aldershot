# Interpreters and loading

A Tcl program can create further interpreters inside itself. Each child interpreter has its own commands, variables and namespaces, so code run in it cannot disturb its parent. In a safe interpreter, the commands that touch files, programs and the network are hidden, so it is suitable for code that is not trusted. This chapter covers [interp](#interp), the Safe Base procedures, [load](#load), [unload](#unload) and [::tcl::build-info](#tclbuild-info).

An interpreter is named by a path, which is a list of names from the current interpreter down. The current interpreter's path is `{}`.

## The interp command

### interp

```tcl
interp subcommand ?arg ...?
```

`interp create` also creates a command named after the child, which takes many of the same subcommands without the path, as in `$child eval {...}`.

#### interp alias

```tcl
interp alias srcPath srcCmd
interp alias srcPath srcCmd {}
interp alias srcPath srcCmd targetPath targetCmd ?arg ...?
```

With a target, it makes `srcCmd` in the interpreter `srcPath` an alias, so that calling it calls `targetCmd` in `targetPath`, with the extra arguments inserted before the caller's. With `{}`, it deletes the alias. With neither, it returns the alias's target. Aliases also work within one interpreter, and ROSLIN's packages use them for their public names.

```tcl
interp alias {} ::star {} ::roshell::star        ;# as roshell defines star
interp alias $child log {} puts stderr
```

See also: [interp](#interp), [interp aliases](#interp-aliases).

#### interp aliases

```tcl
interp aliases ?path?
```

Returns the names of the aliases in the interpreter.

See also: [interp](#interp), [interp alias](#interp-alias), [interp bgerror](#interp-bgerror).

#### interp bgerror

```tcl
interp bgerror path ?cmdPrefix?
```

Sets or returns the interpreter's background error handler. See [Background errors](../language/09-errors.md#background-errors).

See also: [interp](#interp), [interp aliases](#interp-aliases), [interp cancel](#interp-cancel).

#### interp cancel

```tcl
interp cancel ?-unwind? ?--? ?path? ?result?
```

Cancels the script being evaluated in the interpreter, with `result` as the error message. With `-unwind`, the cancellation cannot be caught by `catch` on the way up. ROSLIN's prompt uses the same mechanism for Escape.

See also: [interp](#interp), [interp bgerror](#interp-bgerror), [interp children](#interp-children).

#### interp children

```tcl
interp children ?path?
```

Returns the names of the interpreter's children.

See also: [interp](#interp), [interp cancel](#interp-cancel), [interp create](#interp-create).

#### interp create

```tcl
interp create ?-safe? ?--? ?path?
```

Creates a child interpreter and returns its name. With `-safe`, the child is safe. A child does not have the ROSLIN packages loaded, but it can `package require` them unless it is safe.

```tcl
set c [interp create]
$c eval { expr {6 * 7} }       ;# 42
interp delete $c
```

See also: [interp](#interp), [interp children](#interp-children), [interp debug](#interp-debug).

#### interp debug

```tcl
interp debug path ?-frame ?bool??
```

Sets or returns whether the interpreter keeps the frame information that [info frame](11-introspection.md#info-frame) reports.

See also: [interp](#interp), [interp create](#interp-create), [interp delete](#interp-delete).

#### interp delete

```tcl
interp delete ?path ...?
```

Deletes interpreters and all their children.

See also: [interp](#interp), [interp debug](#interp-debug), [interp eval](#interp-eval).

#### interp eval

```tcl
interp eval path arg ?arg ...?
```

Joins the arguments as [concat](03-lists.md#concat) does and runs the result in the interpreter. An error in it is passed to the caller.

See also: [interp](#interp), [interp delete](#interp-delete), [interp exists](#interp-exists).

#### interp exists

```tcl
interp exists path
```

Returns 1 if the interpreter exists.

See also: [interp](#interp), [interp eval](#interp-eval), [interp expose](#interp-expose).

#### interp expose

```tcl
interp expose path hiddenName ?exposedName?
```

Makes a hidden command visible again.

See also: [interp](#interp), [interp exists](#interp-exists), [interp hide](#interp-hide).

#### interp hide

```tcl
interp hide path exposedName ?hiddenName?
```

Hides a command, so that scripts in the interpreter cannot call it. The parent can still call it with `invokehidden`.

See also: [interp](#interp), [interp expose](#interp-expose), [interp hidden](#interp-hidden).

#### interp hidden

```tcl
interp hidden path
```

Returns the names of the hidden commands.

See also: [interp](#interp), [interp hide](#interp-hide), [interp invokehidden](#interp-invokehidden).

#### interp invokehidden

```tcl
interp invokehidden path ?-namespace ns? ?-global? ?--? hiddenCmdName ?arg ...?
```

Calls a hidden command in the interpreter.

See also: [interp](#interp), [interp hidden](#interp-hidden), [interp issafe](#interp-issafe).

#### interp issafe

```tcl
interp issafe ?path?
```

Returns 1 if the interpreter is safe.

See also: [interp](#interp), [interp invokehidden](#interp-invokehidden), [interp limit](#interp-limit).

#### interp limit

```tcl
interp limit path commands|time ?-option? ?value ...?
```

Sets or returns a resource limit on a child. A `commands` limit allows `-value` commands. A `time` limit ends evaluation at the time `-seconds` and `-milliseconds`. `-command` is a script run when the limit is reached, which may raise it, and `-granularity` sets how often the limit is checked. When the limit is exceeded, evaluation in the child fails.

```tcl
interp limit $c commands -value 10000
```

See also: [interp](#interp), [interp issafe](#interp-issafe), [interp marktrusted](#interp-marktrusted).

#### interp marktrusted

```tcl
interp marktrusted path
```

Makes a safe interpreter trusted. Its hidden commands stay hidden.

See also: [interp](#interp), [interp limit](#interp-limit), [interp recursionlimit](#interp-recursionlimit).

#### interp recursionlimit

```tcl
interp recursionlimit path ?newLimit?
```

Sets or returns the deepest nesting of calls allowed in the interpreter. The default is 1000.

See also: [interp](#interp), [interp marktrusted](#interp-marktrusted), [interp set](#interp-set).

#### interp set

```tcl
interp set path varName ?value?
```

Reads or sets a variable in the interpreter.

See also: [interp](#interp), [interp recursionlimit](#interp-recursionlimit), [interp share](#interp-share).

#### interp share

```tcl
interp share srcPath channel destPath
```

Makes a channel available in another interpreter as well.

See also: [interp](#interp), [interp set](#interp-set), [interp target](#interp-target).

#### interp target

```tcl
interp target path alias
```

Returns the path of the interpreter that contains an alias's target command.

See also: [interp](#interp), [interp share](#interp-share), [interp transfer](#interp-transfer).

#### interp transfer

```tcl
interp transfer srcPath channel destPath
```

Moves a channel to another interpreter.

See also: [interp](#interp), [interp target](#interp-target).

## Safe interpreters

A safe interpreter, created with `interp create -safe`, lacks the commands that could do harm: `cd`, `exec`, `exit`, `fconfigure`, `glob`, `load`, `open`, `pwd`, `socket`, `source` and `unload` are hidden, and so are the subcommands of `file`, `encoding`, `clock` and `zipfs` that reach the system. On ROSLIN, a safe child has no `riscos` commands and no shell, because packages are not loaded into it.

The Safe Base is a set of procedures that enable a safe interpreter to load packages and read files from a list of permitted directories.

### safe::interpCreate

```tcl
safe::interpCreate ?child? ?-accessPath list? ?-statics bool? ?-nested bool? ?-deleteHook script? ?-autoPath list?
```

Creates a safe interpreter and gives it a safe `source`, `load`, `file` and `glob` that work only within the access path. It returns the interpreter's name.

| Option | Meaning |
|---|---|
| `-accessPath list` | The directories the child may read from. By default, Tcl's library and `auto_path`. |
| `-autoPath list` | The child's `auto_path` |
| `-statics bool` | Whether the child may load packages built into the program |
| `-nested bool` | Whether the child may create its own children |
| `-deleteHook script` | A script run when the child is deleted |

```tcl
set s [safe::interpCreate]
$s eval { expr {2 + 2} }
safe::interpDelete $s
```

See also: [safe::interpInit](#safeinterpinit), [safe::interpConfigure](#safeinterpconfigure).

### safe::interpInit

```tcl
safe::interpInit child ?options?
```

Sets up an existing safe interpreter as `safe::interpCreate` would.

See also: [safe::interpCreate](#safeinterpcreate), [safe::interpConfigure](#safeinterpconfigure).

### safe::interpConfigure

```tcl
safe::interpConfigure child ?option? ?value ...?
```

Reads or changes a safe interpreter's options.

See also: [safe::interpInit](#safeinterpinit), [safe::interpDelete](#safeinterpdelete).

### safe::interpDelete

```tcl
safe::interpDelete child
```

Deletes a safe interpreter, running its delete hook.

See also: [safe::interpConfigure](#safeinterpconfigure), [safe::interpFindInAccessPath](#safeinterpfindinaccesspath).

### safe::interpFindInAccessPath

```tcl
safe::interpFindInAccessPath child directory
```

Returns the token by which the child refers to `directory`, such as `$p(:2:)`.

See also: [safe::interpDelete](#safeinterpdelete), [safe::interpAddToAccessPath](#safeinterpaddtoaccesspath).

### safe::interpAddToAccessPath

```tcl
safe::interpAddToAccessPath child directory
```

Adds a directory to the access path, and returns its token.

See also: [safe::interpFindInAccessPath](#safeinterpfindinaccesspath), [safe::setLogCmd](#safesetlogcmd).

### safe::setLogCmd

```tcl
safe::setLogCmd ?cmdPrefix?
```

Sets or returns a command that receives the Safe Base's log messages.

See also: [safe::interpAddToAccessPath](#safeinterpaddtoaccesspath), [safe::setSyncMode](#safesetsyncmode).

### safe::setSyncMode

```tcl
safe::setSyncMode ?bool?
```

Sets or returns whether the child's `auto_path` follows changes to its access path.

See also: [safe::setLogCmd](#safesetlogcmd), [safe::interpAddToAccessPath](#safeinterpaddtoaccesspath).

## Loading

### load

```tcl
load ?-global? ?-lazy? ?--? fileName ?prefix? ?interp?
```

Loads a shared library of C code into the interpreter and calls its initialisation function. With an empty `fileName` and a `prefix`, it initialises a package that is built into the program.

ROSLIN's `tclsh` is a static program and cannot load shared libraries. `load` with a file name fails with `dynamic loading is not currently available on this system`. Packages on ROSLIN are Tcl scripts, or are built in, as `riscos` is.

On ROSLIN, `Load` with a capital letter is RISC OS's `*Load` command, which loads a file into memory. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [unload](#unload).

### unload

```tcl
unload ?-nocomplain? ?-keeplibrary? ?--? fileName ?prefix? ?interp?
```

Unloads a library loaded by `load`. On ROSLIN no library can have been loaded.

See also: [load](#load).

## Build information

### ::tcl::build-info

```tcl
::tcl::build-info ?field?
```

Describes how Tcl was built. With no field, it returns the version, a `+`, the source commit and a list of tags. A field returns one fact: `commit`, `compiler`, `clang`, `gcc`, `debug`, `compiledebug`, `compilestats`, `memdebug`, `no-deprecate`, `no-thread`, `no-optimize`, `patchlevel`, `version`, `static`, `tommath`, `zlib` and others. A field that does not apply, or is unknown, returns 0.

```tcl
::tcl::build-info patchlevel     ;# 9.1.0
```

## See also

- [Introspection and commands](11-introspection.md)
- [Packages](../language/08-packages.md)

# Global variables

Tcl, `tclsh` and ROSLIN set these global variables. A procedure reads them after [global](../language/03-variables.md#global), or by their qualified names, such as `$::argv`.

## The program and its arguments

### argc

The number of arguments given to the script, not counting the script's own name.

See also: [argv](#argv), [argv0](#argv0).

### argv

The list of arguments given to the script.

```tcl
# *Tcl Home.Scripts.greet Ada Alan
foreach name $argv { puts "Hello, $name" }
```

See also: [argc](#argc), [argv0](#argv0).

### argv0

The name of the script being run, as a Linux path, or the name of the program when Tcl is used interactively. On ROSLIN, a script given to `*Tcl` by its RISC OS name has been converted to its Linux path before Tcl starts.

```tcl
puts "This is [file tail $argv0], run with $argc arguments"
```

See also: [argv](#argv), [tcl_interactive](#tcl_interactive).

### tcl_interactive

1 when Tcl is used interactively at the prompt, and 0 when it runs a script. ROSLIN's shell uses it to decide whether a word that is a file or a program may be run. See [Unknown words](../riscos/01-the-shell.md#unknown-words).

See also: [argv0](#argv0), [env](#env).

### env

An array of the process's environment variables. On ROSLIN, an element that Linux's environment lacks is read from RISC OS's system variables. See [env](10-processes.md#env).

```tcl
puts $env(HOME)                 ;# from Linux's environment
puts $env(Sys\$Time)            ;# from the system variable Sys$Time
```

See also: [tcl_interactive](#tcl_interactive), [argv0](#argv0).

## Errors

### errorCode

The error code of the last error, which is a list whose first element names its class. See [Error codes](../language/09-errors.md#error-codes).

See also: [errorInfo](#errorinfo).

### errorInfo

The stack trace of the last error. See [The stack trace](../language/09-errors.md#the-stack-trace).

```tcl
if {[catch {open /no/such/file} msg]} {
    puts stderr $::errorInfo
}
```

See also: [errorCode](#errorcode).

## Tcl's installation

### tcl_library

The directory of Tcl's script library. On ROSLIN it is `!Tcl`'s `lib/tcl9.1`, which `tclsh` finds from its own location by setting the environment variable `TCL_LIBRARY` before Tcl starts. If you set `TCL_LIBRARY` yourself, that value is used instead.

See also: [tcl_patchLevel](#tcl_patchlevel), [tcl_version](#tcl_version).

### tcl_patchLevel

Tcl's exact version, `9.1.0`.

See also: [tcl_library](#tcl_library), [tcl_version](#tcl_version).

### tcl_version

Tcl's version, `9.1`.

```tcl
if {[package vsatisfies $tcl_version 9.0-]} { puts "Tcl $tcl_patchLevel" }
```

See also: [tcl_patchLevel](#tcl_patchlevel), [tcl_pkgPath](#tcl_pkgpath).

### tcl_pkgPath

The directories in which packages are installed on the system, which are added to `auto_path`. ROSLIN's packages are not found through it, but through `tcl_library`.

See also: [tcl_version](#tcl_version), [auto_path](#auto_path).

### auto_path

The list of directories that [package require](../language/08-packages.md#package-require) and [auto_load](13-script-library.md#auto_load) search. See [Where packages are found](../language/08-packages.md#where-packages-are-found).

```tcl
lappend auto_path [file join [roshell::home] lib]
```

See also: [tcl_pkgPath](#tcl_pkgpath), [auto_index](#auto_index).

### auto_index

An array, filled from the `tclIndex` files, that maps each auto-loadable command to the script that loads it.

See also: [auto_path](#auto_path), [auto_noexec](#auto_noexec).

### auto_noexec

When set, Tcl's own `unknown` never runs a Linux program for an unknown word. ROSLIN's shell sets it to 1, because the shell runs words by the RISC OS command line's rules instead.

See also: [auto_index](#auto_index), [auto_noload](#auto_noload).

### auto_noload

When set, `unknown` never auto-loads a command.

See also: [auto_noexec](#auto_noexec), [auto_index](#auto_index).

## The platform

### tcl_platform

An array that describes the system.

| Element | On ROSLIN |
|---|---|
| `byteOrder` | `littleEndian` |
| `engine` | `Tcl` |
| `machine` | `aarch64` or `x86_64` |
| `os` | `Linux` |
| `osVersion` | The Linux kernel's version |
| `pathSeparator` | `:` |
| `platform` | `unix` |
| `pointerSize` | `8` |
| `wordSize` | `8` |
| `user` | The Linux user's name |
| `threaded` | `1`. Tcl's core is built with threads, but the Thread package is not included. |
| `roslin` | `1`. Set by ROSLIN's `tclsh`, so that a script can test whether it is running on ROSLIN. |

`tcl_platform(box)`, which BOX's Tcl sets, is not set on ROSLIN.

```tcl
if {[info exists tcl_platform(roslin)]} {
    puts "on ROSLIN, [riscos::var get {Sys$Time}]"
}
```

See also: [platform](14-bundled-packages.md#platform), [info](11-introspection.md#info).

## Formatting

### tcl_precision

The number of significant digits Tcl uses when it converts a double to a string. The default, 0, uses the shortest form that reads back as the same value, which is almost always what you want. A value from 1 to 17 forces that many digits.

```tcl
set tcl_precision 4
expr {1.0 / 3}      ;# 0.3333
```

See also: [tcl_wordchars](#tcl_wordchars), [tcl_nonwordchars](#tcl_nonwordchars).

### tcl_wordchars

A regular expression for the characters that the word-boundary procedures count as part of a word. The default is `\w`. See [Word boundaries](13-script-library.md#word-boundaries).

See also: [tcl_precision](#tcl_precision), [tcl_nonwordchars](#tcl_nonwordchars).

### tcl_nonwordchars

A regular expression for the characters that are not part of a word. The default is `\W`.

See also: [tcl_wordchars](#tcl_wordchars), [tcl_precision](#tcl_precision).

## The prompt

### tcl_prompt1

If set, a script that the prompt runs to print the prompt for a new command. On ROSLIN, setting it causes the prompt to read lines without the line editor, because the editor must print the prompt itself. To change the prompt and keep the editor, redefine [roshell::prompt](../riscos/01-the-shell.md#roshellprompt) instead.

See also: [tcl_prompt2](#tcl_prompt2), [tcl_rcFileName](#tcl_rcfilename).

### tcl_prompt2

If set, a script that prints the prompt for a continuation line, while a command is not yet complete. The default prompt for a continuation line is `> `.

See also: [tcl_prompt1](#tcl_prompt1), [tcl_rcFileName](#tcl_rcfilename).

### tcl_rcFileName

The file that a standard `tclsh` reads when it starts interactively. ROSLIN's `tclsh` does not use it. Its shell reads `<Choices$Write>.Tcl.Startup` instead. See [The start-up file](../guide/02-the-prompt.md#the-start-up-file).

See also: [tcl_prompt2](#tcl_prompt2), [tcl_prompt1](#tcl_prompt1).

## See also

- [Variables](../language/03-variables.md)
- [Processes and the environment](10-processes.md)

# Processes and the environment

This chapter covers running other programs, the program's own process, and its environment variables.

On ROSLIN there are two ways to run another program:

| Command | Runs | Output |
|---|---|---|
| [exec](../riscos/01-the-shell.md#exec) | A RISC OS `*` command, an alias, a file `*Run` would find, or a Linux program on `PATH`, as a task window's `*` prompt would | Returned as the result |
| [::tcl::unix_exec](#tclunix_exec) | Linux programs, with Tcl's pipes and redirections | Returned as the result |
| [star](../riscos/01-the-shell.md#star) | The same as `exec`, without redirections | Returned as the result |
| A bare word at the prompt, or `* word` | A `*` command | Shown in the task window |
| [open](07-channels.md#open) with `\|` | Linux programs, through a pipe | Read from the channel |

`exec` is ROSLIN's own command, so that a script written for BOX's Tcl, where `exec` runs `*` commands, works unchanged. It is described with the shell in [exec](../riscos/01-the-shell.md#exec).

## Running Linux programs

### ::tcl::unix_exec

```tcl
::tcl::unix_exec ?-option ...? arg ?arg ...?
```

Tcl's own `exec`, kept under this name. It runs a pipeline of Linux programs, waits for them, and returns the standard output of the last one, without its final newline.

The arguments form the pipeline. Each program's words come first, and these special arguments connect them:

| Argument | Meaning |
|---|---|
| `\|` | Pipe the standard output of the program before to the one after |
| `\|&` | Pipe both standard output and standard error |
| `< fileName` | Read standard input from the file |
| `<@ channel` | Read standard input from an open channel |
| `<< value` | Supply `value` as standard input |
| `> fileName` | Write standard output to the file, replacing it |
| `>> fileName` | Append standard output to the file |
| `2> fileName`, `2>> fileName` | Write standard error to the file |
| `>& fileName`, `>>& fileName` | Write both outputs to the file |
| `>@ channel`, `2>@ channel`, `>&@ channel` | Write to an open channel |
| `2>@1` | Send standard error where standard output goes |
| `&` (last) | Run in the background, and return the process ids immediately |

| Option | Meaning |
|---|---|
| `-encoding name` | Decode the output from this encoding. The default is the system encoding. |
| `-ignorestderr` | Do not treat output on standard error as an error |
| `-keepnewline` | Keep the final newline |
| `--` | The end of the options |

A program that exits with a status other than 0, or writes to standard error without `-ignorestderr`, causes the command to fail. The error code is `CHILDSTATUS pid status` for an exit status, `CHILDKILLED pid signal message` for a signal, or `NONE` when only standard error was written.

```tcl
set files [::tcl::unix_exec ls -1 /tmp]
set n [::tcl::unix_exec wc -l < /etc/passwd]
::tcl::unix_exec sort -u names.txt > sorted.txt
set pid [::tcl::unix_exec sleep 10 &]
```

Errors: `couldn't execute "x": no such file or directory`. `child process exited abnormally`.

See also: [exec](../riscos/01-the-shell.md#exec), [open](07-channels.md#open), [auto_execok](#auto_execok).

### auto_execok

```tcl
auto_execok name
```

Returns the full path of the program `name`, as a list ready to run, if it is an executable file on `PATH`, or an empty string. It is a library procedure.

```tcl
auto_execok git        ;# /usr/bin/git
```

On ROSLIN, the shell sets `auto_noexec` to 1, so that Tcl's own `unknown` never runs a program by itself. A word the shell does not know is run by the RISC OS command line's rules instead. See [The shell](../riscos/01-the-shell.md#unknown-words).

See also: [::tcl::unix_exec](#tclunix_exec), [::tcl::process](#tclprocess).

### ::tcl::process

```tcl
::tcl::process subcommand ?arg ...?
```

Keeps track of the child processes that `::tcl::unix_exec` and `open |` started.

| Subcommand | Result |
|---|---|
| `list` | The process ids of the running children, and of the ended ones not yet purged |
| `status ?-wait? ?--? ?pids?` | A dictionary of process id to status: empty for a running child, or a list of a return code, a message and an error code for one that ended. `-wait` waits for them to end. |
| `purge ?pids?` | Forgets the ended children |
| `autopurge ?boolean?` | Sets or returns whether ended children are forgotten automatically. The default is 1. |

See also: [auto_execok](#auto_execok), [::tcl::unix_exec](#tclunix_exec).

## The process itself

### pid

```tcl
pid ?channelId?
```

Returns the Linux process id of the Tcl program, or the ids of the programs in the pipeline open on `channelId`.

See also: [exit](#exit).

### exit

```tcl
exit ?returnCode?
```

Ends the program immediately, with the exit status `returnCode`, by default 0. Open channels are flushed and closed.

At ROSLIN's prompt, `exit` and the RISC OS command `Quit` both leave the shell. A script run by `*Tcl` that exits with a status other than 0 causes `*Tcl` to fail with an error, so an Obey file that ran it stops. See [Running programs](../guide/03-running-programs.md#exit-status).

```tcl
if {![file exists $input]} {
    puts stderr "no input"
    exit 1
}
```

See also: [pid](#pid).

## The environment

### env

```tcl
$env(name)
```

The global array `env` contains the process's environment variables. Setting an element sets the variable for the program and for the programs it runs, and unsetting an element removes it.

```tcl
puts $env(HOME)
set env(LANG) en_GB.UTF-8
```

On ROSLIN, reading an element that the Linux environment does not have returns the RISC OS system variable of the same name, if there is one. For example, `$env(Sys\$Time)` returns the time and `$env(Tcl\$Dir)` returns the location of `!Tcl`. The value is read afresh each time. Setting `env(name)` sets only the Linux variable. To set a system variable, use [riscos::var set](../riscos/02-the-riscos-package.md#riscosvar) or `*Set`. See [System variables](../riscos/03-names-files-variables.md#system-variables).

The environment of a ROSLIN Tcl program also contains variables that ROSLIN sets, such as `ROSLIN_TARGET` in a program run in `!GamePane` or `!GraphTask`, and `TCLLIBPATH`.

See also: [env](15-global-variables.md#env), [riscos::var](../riscos/02-the-riscos-package.md#riscosvar), [exec](../riscos/01-the-shell.md#exec).

## See also

- [The shell](../riscos/01-the-shell.md)
- [Channels](07-channels.md)
- [Global variables](15-global-variables.md)

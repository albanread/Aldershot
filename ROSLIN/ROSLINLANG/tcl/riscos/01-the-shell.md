# The shell

On ROSLIN, Tcl is also the command shell. At Tcl's prompt you can type RISC OS `*` commands unchanged, use their output as a value, and mix them with Tcl's own commands and variables. This is done by the package `roshell`, which `tclsh` loads when it starts, both for a script and for the prompt. This chapter describes what it adds to Tcl. The prompt itself, its keys and its history, are described in [The prompt](../guide/02-the-prompt.md).

```tcl
Cat                              ;# a * command, as typed
set d Home.Work
Dir $d                           ;# with a Tcl variable in it
set listing [star Cat]           ;# its output as a value
foreach line [split $listing \n] { puts ">> $line" }
```

A `*` command is a command of RISC OS's command line, such as `Cat`, `Copy`, `Set` or `Filer_OpenDir`. ROSLIN's command line is described in its own manual, and the `*Help` command lists the commands.

## Unknown words

Tcl calls [unknown](../library/11-introspection.md#unknown) for a command word it does not know. The shell's `unknown` decides as follows:

1. A word that starts with `*` belongs to the command line.
2. Otherwise, if Tcl can auto-load a command of that name, such as `history` or `parray`, it belongs to Tcl.
3. Otherwise, if the word is a `*` command or an alias (a system variable `Alias$Word` exists), it belongs to the command line. Case does not matter, so `cat`, `Cat` and `CAT` are all `*Cat`.
4. At the prompt only, a word also belongs to the command line if it is a file that `*Run` would find on `Run$Path`, a file by its own name, or a Linux program on `PATH`, tried as typed and then in lower case. History forms that start with `!` or `^` are left to Tcl.
5. Otherwise Tcl's own `unknown`, kept as `::tcl::unknown_tcl`, is called. It handles history forms and abbreviations at the prompt, and finally raises `invalid command name "word"`.

The same decision, as a diagram:

```mermaid
flowchart TD
    A["Tcl meets a word it does not know"] --> B{"Does it start with *?"}
    B -->|"yes"| S["Run it on the command line"]
    B -->|"no"| C{"Can Tcl auto-load it?"}
    C -->|"yes"| T["Load and run Tcl's command"]
    C -->|"no"| D{"A * command or an alias?"}
    D -->|"yes"| S
    D -->|"no"| E{"At the prompt, and a file or a Linux program?"}
    E -->|"yes"| S
    E -->|"no"| U["Ask Tcl's own unknown"]
    U --> V["History, abbreviation, or an error"]
```

When a word belongs to the command line, the shell joins the command's words into one command line. A word that contains a space or a double quote, or an empty word, is enclosed in double quotes. Tcl has already substituted the words, so variables and `[commands]` work in a `*` command's arguments. The line is run by [riscos::shell](02-the-riscos-package.md#riscosshell), as a task window's `*` prompt runs it, and its output is sent to the same place as Tcl's. A word `Quit`, in any case, leaves the shell.

In a script, step 4 does not apply. A mistyped word must not run a file that happens to have its name. To run a file, a script writes `Run file`.

An abbreviated command such as `Ca.` works after a `*`: `*Ca.`. A bare word is not tried as an abbreviation.

An error from a `*` command becomes a Tcl error, with the error code `RISCOS number message`. See [RISC OS errors](03-names-files-variables.md#risc-os-errors).

## The rule for names that clash

Some names are both Tcl commands and `*` commands: `set` and `*Set`, `if` and `*If`. The rule is this:

**A word written exactly as Tcl's command, which is always in lower case, is Tcl's. Any other spelling is the `*` command. A `*` in front, or the command `star`, always reaches the `*` command, in any case.**

| Tcl's command | The `*` command | Reached by |
|---|---|---|
| `append` | `*Append` | `Append`, `*append`, `star append` |
| `close` | `*Close` | `Close` |
| `error` | `*Error` | `Error` |
| `eval` | `*Eval` | `Eval` |
| `exec` | `*Exec` | `Exec` |
| `if` | `*If` | `If` |
| `info` | `*Info` | `Info` |
| `list` | `*List` | `List` |
| `load` | `*Load` | `Load` |
| `rename` | `*Rename` | `Rename` |
| `set` | `*Set` | `Set` |
| `time` | `*Time` | `Time` |
| `unset` | `*Unset` | `Unset` |

```tcl
set a 1                  ;# Tcl's set: the Tcl variable a
Set MyApp$Path Home.Lib. ;# *Set, at the prompt: the system variable MyApp$Path
*set MyApp$Path Home.Lib.
star set MyApp\$Path Home.Lib.
```

The list depends on the commands ROSLIN's command line has. [roshell::clashes](#roshellclashes) returns the list for the running system.

Two pairs do the same job under two names. `cd` and `*Dir` both change the process's current directory, so `pwd` and the prompt follow either. `exit` and `*Quit` both leave the shell.

## Dollar signs in a command line

RISC OS's system variables have a `$` in their names, such as `Obey$Dir` and `Alias$Up`, where Tcl would see the start of a variable. The shell treats `$` as follows:

- **At the prompt**, in a line whose first word is a `*` command and not a Tcl command, a `$` that immediately follows a letter, a digit or `_` belongs to RISC OS. Therefore `Set Alias$Up Dir ^`, `Show Sys$*` and `Echo <Sys$Time>` work as typed. A `$` at the start of a word, and `${name}` anywhere, are still Tcl's variables: `Dir $d`, `Copy file${n} backup`.
- **A line that starts with `*`** is passed to the command line exactly as typed. Tcl does not read it, so nothing in it needs quoting: `*Echo <Sys$Time> costs $5`.
- **In a script**, Tcl reads the whole script before any of it runs, so the rule above cannot apply. Write a RISC OS variable's name in braces or with a backslash: `Set {Alias$Up} {Dir ^}` or `Set Alias\$Up Dir ^`.

## Commands

### star

```tcl
star command ?word ...?
```

Runs a `*` command and returns what it printed, with the last newline removed. The words are joined into one command line as for an unknown word. A leading `*` or space on the command is removed.

If the command line reports that the name is not a command, alias or file, a Linux program of that name on `PATH` is run instead, as the `*` prompt does. The program's output is captured too.

```tcl
set files [star Cat Home.Work]
set when [star Time]
set n [llength [split [star Help Commands] \n]]
```

The output is captured through a temporary file in the directory named by `TMPDIR`, by default `/tmp`, which is removed immediately, so nothing is left behind.

Errors: the command's own error, with the error code `RISCOS number message`. `wrong # args: should be "star command ?arg ...?"`.

See also: [exec](#exec), [riscos::star](02-the-riscos-package.md#riscosstar).

### exec

```tcl
exec ?-keepnewline? ?-ignorestderr? ?--? command ?word ...? ?> file? ?>> file?
```

This is ROSLIN's `exec`, as in BOX's Tcl. It runs a `*` command, or a Linux program on `PATH`, and returns what it printed, without its last newline unless `-keepnewline` is given. `> file` writes the output to the file instead and returns an empty string, and `>> file` appends to it. The file name may follow `>` directly or as the next word. `2>@1` and `2>@stdout` are accepted and ignored.

| Refused | Message |
|---|---|
| A pipe, `\|` or `\|&` | `exec runs * commands, which have no pipes between them (Tcl's own exec is ::tcl::unix_exec)` |
| `&` | `exec does not run a * command in the background (Tcl's own exec is ::tcl::unix_exec)` |
| Input from a file, `<` | `exec: input from a file is not done (Tcl's own exec is ::tcl::unix_exec)` |
| Another option | `exec: unknown option "-x"` |

```tcl
set listing [exec Cat Home.Work]
exec Copy notes notes2 ~CF
exec Echo done > /tmp/log.txt
set status [exec git status --short]
```

Tcl's own `exec`, with pipes, redirections and background programs, is [::tcl::unix_exec](../library/10-processes.md#tclunix_exec).

See also: [star](#star), [roshell::Star](#roshellstar).

### roshell::Star

```tcl
* command ?word ...?
```

The command `*` is an alias of `roshell::Star`. It runs a `*` command and shows its output, even when Tcl has a command of the same name. The words are joined as for an unknown word. It returns an empty string.

At the prompt, a line that starts with `*` is not read by Tcl at all, and is passed to the command line exactly as typed. `roshell::Star` therefore matters in scripts, where Tcl substitutes the words first.

```tcl
* set Greeting Hello                 ;# *Set, although set is Tcl's
* Info Home.Notes                    ;# *Info, although info is Tcl's
```

See also: [exec](#exec), [which](#which).

### which

```tcl
which word
```

Returns what handles `word`:

| Result | Meaning |
|---|---|
| `tcl` | A Tcl command or procedure, written exactly as Tcl has it |
| `star` | A `*` command |
| `alias` | An alias: `Alias$Word` is set |
| `file` | A file that `*Run` would find, or a file by its name |
| `program` | A Linux program on `PATH` |
| (empty) | Nothing |

```tcl
which set       ;# tcl
which Set       ;# star
which Cat       ;# star
which git       ;# program
```

See also: [roshell::Star](#roshellstar), [unknown](#unknown).

### unknown

This is the shell's `unknown`, described under [Unknown words](#unknown-words). Tcl's own is kept as `::tcl::unknown_tcl`.

See also: [which](#which), [roshell::Star](#roshellstar).

## The roshell namespace

### roshell::home

```tcl
roshell::home
```

Returns the directory where Tcl's own files are kept, as a Linux path: `<Choices$Write>.Tcl`, or `Choices/Tcl` in the home directory when `Choices$Write` is not set. The start-up file and workflows' run directories are kept there.

```tcl
file mkdir [roshell::home]
source [file join [roshell::home] mytools.tcl]
```

See also: [roshell::apps](#roshellapps), [roshell::prompt](#roshellprompt).

### roshell::apps

```tcl
roshell::apps
```

Returns a list of the directories that contain the system's applications, for a package that looks for an application the Filer has not seen. It is the `Apps` directory beside ROSLIN's resources, when the environment variable `ROSLIN_RES` is set. The [rosapps package](07-rosapps.md) uses it.

See also: [roshell::home](#roshellhome), [roshell::prompt](#roshellprompt).

### roshell::prompt

```tcl
roshell::prompt
```

Returns the text of the prompt for a new command, which is the current directory's RISC OS name followed by ` % `. A name longer than 48 characters is shortened to `..` and as many of its last parts as fit in 44 characters.

Redefine it to change the prompt while keeping the line editor:

```tcl
proc roshell::prompt {} { return "[clock format [clock seconds] -format %H:%M] % " }
```

If it raises an error, the prompt is `% `.

See also: [roshell::apps](#roshellapps), [roshell::clashes](#roshellclashes).

### roshell::clashes

```tcl
roshell::clashes
```

Returns the names that are both Tcl commands and `*` commands, as a sorted list of pairs, each containing Tcl's name and the `*` command's name.

```tcl
roshell::clashes      ;# {append Append} {close Close} {error Error} ...
```

See also: [roshell::prompt](#roshellprompt), [roshell::main](#roshellmain).

### roshell::main

```tcl
roshell::main
```

This is the shell's loop. `tclsh` runs it when Tcl is used interactively. It reads the start-up file, then reads and obeys commands until the end of the input, or until `exit` or `Quit`. A script should not call it.

See also: [roshell::clashes](#roshellclashes), [roshell::readline](#roshellreadline).

### roshell::readline

```tcl
roshell::readline ?-events? prompt
```

Writes `prompt` and reads one line with the task window's line editor. It returns a list of what happened and the line:

| Result | Meaning |
|---|---|
| `line text` | A line was typed. The text has no newline. |
| `eof {}` | The end of the input |
| `escape {}` | Escape was pressed and the line was abandoned |
| `plain {}` | The input is not a task window's terminal. Nothing was written or read, and the caller should read with `gets`. |

With `-events`, Tcl's event loop runs while each key is awaited, so windows keep responding while the line is typed. The bytes typed are converted to characters as UTF-8 where they form a valid sequence, and otherwise as Latin-1. Lines are at most 8191 bytes.

The command exists only when Tcl is used interactively.

See also: [roshell::main](#roshellmain), [roshell::escape](#roshellescape).

### roshell::escape

```tcl
roshell::escape 0|1
```

Tells `tclsh` whether a typed command is running. While it is 1, Escape ends the running command with the error `Escape`. Setting it to 0 also discards a pending cancellation. The shell's loop calls it around each command. It exists only when Tcl is used interactively.

See also: [roshell::readline](#roshellreadline), [roshell::eventloop](#roshelleventloop).

### roshell::eventloop

```tcl
set ::roshell::eventloop(name) 1
```

This is an array. A package that has windows open sets an element in it while it needs the prompt to run the event loop. While the array is not empty, the prompt waits for each key in the event loop, so the windows respond. The [declaritive package](05-windows.md) sets `eventloop(declaritive)`.

See also: [roshell::escape](#roshellescape), [roshell::Line](#roshellline).

### roshell::Line

```tcl
roshell::Line words
```

Returns the list `words` joined into one command line. A word that is empty, or contains a space, a tab or a double quote, is enclosed in double quotes, with each double quote inside it doubled, unless it is already quoted. The shell's commands use it to build `*` command lines.

```tcl
roshell::Line {Copy {My Notes} backup}     ;# Copy "My Notes" backup
```

See also: [roshell::eventloop](#roshelleventloop), [roshell::escape](#roshellescape).

### Other roshell procedures

These procedures are internal to the shell. They are listed so that you can recognise them in a stack trace.

| Procedure | Purpose |
|---|---|
| `roshell::Obey command` | Obeys one whole command typed at the prompt, and prints its result or error |
| `roshell::Read more` | Reads one line, with the line editor or with `gets` |
| `roshell::Step` | Reads a line and obeys it when the command is complete |
| `roshell::Startup` | Reads the start-up file |
| `roshell::Prompt more`, `roshell::PromptText more` | Write, or return, the prompt for a first or a continuation line |
| `roshell::WaitLine` | Waits in the event loop for input, when the line editor is not used |
| `roshell::EnvRead name1 name2 op` | The read trace on `env` that answers from system variables |

## The environment

The shell sets a read trace on the array `env`. When a script reads `env(Name)` and Linux's environment has no such variable, the trace looks for the RISC OS system variable `Name`, and if it exists, copies its value into the environment, where Tcl then finds it. The variable is read afresh each time, so `$env(Sys\$Time)` and `$env(Tcl\$Dir)` work as on BOX. A system variable unset after it was read keeps its last value in the environment.

See [System variables](03-names-files-variables.md#system-variables).

## See also

- [The prompt](../guide/02-the-prompt.md)
- [The riscos package](02-the-riscos-package.md)
- [Names, files and variables](03-names-files-variables.md)

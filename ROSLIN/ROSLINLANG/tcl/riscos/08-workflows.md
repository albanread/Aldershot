# Workflows

A workflow takes documents through a series of stages, each performed by a ROSAPPS application's engine, with no window. For example, notes in Markdown can be made into a web page by `!Draft` and then into a PDF by `!Scribe`. A workflow is a Tcl script of file type &A6C, `Workflow`. It is run by the `*Workflow` command, or from the `!Workflows` application, which edits and runs workflows. The `workflow` package, version 1.0, is BOX's, unchanged except for where runs are kept.

## A workflow file

```tcl
workflow "Notes to PDF" {
    help "Makes a PDF of a page of notes"
    input  notes  -type md   -help "the notes, in Markdown"
    output report -type pdf
    stage "web page" {
        set d [rosapps::open Draft $notes]
        rosapps::export $d html [work notes.html]
        rosapps::close $d
    }
    stage "typeset" {
        set s [rosapps::open Scribe [work notes.html]]
        rosapps::export $s pdf $report
        rosapps::close $s
    }
    test "a short page" {
        run notes=tests/short.md
        check {[file size $report] > 0}
    }
}
```

```text
*Workflow run Home.Workflows.NotesPDF notes=Home.Notes.Today/md
```

Inside a stage, each input and output is a variable that holds its file's name, and [work](#work) names a file in the run's own directory. The stages run in order. A stage that fails stops the run and reports where it failed. Every run keeps a log.

## Defining a workflow

### workflow

```tcl
workflow name body
```

Defines the workflow `name`. `body` is run with the definition commands below available, and returns `name`. A file of type Workflow normally contains one `workflow` command. `workflow`, [work](#work) and [check](#check) are global commands, so a workflow file needs no `package require`.

The definition commands are these.

#### input

```tcl
input name ?-type ext? ?-help text? ?-default file?
```

Declares an input file. In a stage it is the variable `name`. A run must give it as `name=file`, unless it has a default, and the file must exist.

See also: [workflow](#workflow), [output](#output).

#### output

```tcl
output name ?-type ext? ?-help text? ?-default file?
```

Declares an output file. A run may give it as `name=file`. Otherwise it is `name.ext` in the run's work directory.

See also: [workflow](#workflow), [input](#input), [stage](#stage).

#### stage

```tcl
stage name body
```

Declares a stage. The stages run in the order they are declared. Each runs in its own scope, in the namespace `::workflow::stage`, with the inputs and outputs as variables.

Errors: `two stages are named "x"`.

See also: [workflow](#workflow), [output](#output), [test](#test).

#### test

```tcl
test name body
```

Declares a test, run by `*Workflow test`. In a test, `run` runs the workflow and `check` tests a condition.

See also: [workflow](#workflow), [stage](#stage), [help](#help).

#### help

```tcl
help text
```

Gives a description of the workflow, which `!Workflows` shows.

See also: [workflow](#workflow), [test](#test).

## In a stage or a test

### work

```tcl
work name
```

Returns the path of the file `name` in this run's work directory.

See also: [check](#check), [run](#run).

### check

```tcl
check expr ?message?
```

Evaluates `expr` in the caller's scope. If it is false, it raises an error with `message`, or `check failed: expr`, and the error code `WORKFLOW check`.

See also: [work](#work), [run](#run).

### run

```tcl
run ?name=file ...? ?-from stage? ?-work dir?
```

Available only in a test. It runs the workflow with the given files, and sets the run's outputs as variables in the test. A relative file name is joined to the workflow file's directory as a Linux path, so write it with `/`, as `tests/short.md`. A name that starts with `/`, or contains `:` or `$`, is used unchanged. A failed run is an error with the error code `WORKFLOW run`.

See also: [check](#check), [work](#work).

## Running workflows

### *Workflow

```text
*Workflow run|test|record|describe <file> [<name>=<file>...] [-from <stage>] [-work <directory>]
```

This is the command line's command for workflows. It runs `!Tcl`'s `tclsh` with the workflow package's `main.tcl`, so it needs the Filer to have seen `!Tcl`.

| Form | Effect |
|---|---|
| `*Workflow run file name=file ...` | Runs the workflow's stages with these inputs and outputs. `-from stage` resumes a run at a stage, treating the earlier ones as done, with the files they created in the directory that `-work` names. |
| `*Workflow test file ?test?` | Runs the workflow's tests, or the one named, and prints `pass` or `FAIL` for each and a count |
| `*Workflow describe file` | Prints the workflow as a dict: its name, inputs, outputs, stages, tests, file and help |
| `*Workflow record file stop name=file ...` | Records what a person does in the open ROSAPPS documents, until the file `stop` exists, and prints it as stages |

The exit status is 0 for success, 1 for a failed run or test, and 2 for a usage error, which prints `Syntax: *Workflow run|test|record|describe <file> [name=value ...] [-from <stage>] [-work <dir>]`. A status other than 0 makes `*Workflow` itself fail with `Workflow: the workflow failed`, or `Workflow: the workflow ended with status N`, so an Obey file that ran it stops.

```text
*Workflow test Home.Workflows.NotesPDF
*Workflow run Home.Workflows.NotesPDF notes=Home.Notes.Today/md -work /tmp/run1
```

See also: [Recording](#recording).

### Runs and logs

A run's work directory is `<Choices$Write>.Tcl.Runs.name.YYYYMMDD-HHMMSS`, where `name` is the workflow's name with each run of characters other than letters and digits replaced by `_`, unless `-work` names another. Each step is printed, with the time, and also written to `log.txt` there:

```text
09:30:01 workflow "Notes to PDF": run in /home/user/Choices/Tcl/Runs/Notes_to_PDF/20261118-093001
09:30:01   stage 1, web page
09:30:02   stage 1, web page: done in 812 ms
09:30:02   stage 2, typeset
09:30:04   stage 2, typeset: done in 1.9 s
09:30:04   output report: /home/user/Choices/Tcl/Runs/Notes_to_PDF/20261118-093001/report.pdf
09:30:04 workflow "Notes to PDF": done
```

A failure is logged as `FAILED: message`, and its stack trace is added to the log.

| Message | Cause |
|---|---|
| `the input "x" was not given (x=FILE)` | A required input is missing |
| `the input "x", file, is not there` | The input file does not exist |
| `stage N, name, failed after T: message` | A stage raised an error |
| `there is no stage "x"` | `-from` names no stage |
| `file defines no workflow` | The file has no `workflow` command |

### Recording

`*Workflow record` lists the open ROSAPPS documents every 150 ms, other than `!Workflows`' own, and records each one. Each line it hears is printed as `heard app line`. When the stop file appears, it prints the stages between a line `recorded {` and a line `}`, one stage for each document, ready to paste into the workflow. A file the recording exported becomes a [work](#work) file of the run, and a file given as an input becomes its variable.

See also: [*Workflow](#workflow-1).

## The package's procedures

| Procedure | Purpose |
|---|---|
| `workflow::main argv` | The command line's entry: `run`, `test`, `record` or `describe` |
| `workflow::Load file` | Sources a workflow file and returns the name it defines |
| `workflow::Run name values ?-from s? ?-work d?` | Runs a workflow and returns a dict of `name`, `work`, `log`, `outputs`, `result` and, after a failure, `failed` and `error` |
| `workflow::Test name ?test?` | Runs tests and returns 1 if all passed |
| `workflow::Record name stop values` | Records stages, as `*Workflow record` |
| `workflow::Log text` | Prints a line with the time, and adds it to the run's log |

## Workflows on the desktop

A workflow file has the type &A6C. When double-clicked, it opens in `!Workflows`, whose Run, Test and Record buttons run `*Workflow` in a task window and show its output.

## See also

- [ROSAPPS applications](07-rosapps.md)
- [Running programs](../guide/03-running-programs.md)

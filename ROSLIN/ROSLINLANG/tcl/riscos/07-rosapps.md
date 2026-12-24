# ROSAPPS applications

ROSAPPS is the family of document applications that ROSLIN shares with BOX, such as `!Draft` for Markdown and `!Scribe` for typesetting. Each application is a shell, which draws its window, over an engine, which is a separate program that holds the document and communicates in lines of text. The `rosapps` package, version 1.0, lets a script use an engine directly, with no window, and drive a document that a person has open. It is BOX's package, unchanged except for where it looks for applications.

```tcl
package require rosapps
set d [rosapps::open Draft Home.Notes.Report/md]
rosapps::export $d html /tmp/Report.html
rosapps::close $d
```

A file argument may be a RISC OS name or a Linux path. An engine's `error` line becomes a Tcl error with the error code `ROSAPPS app message`.

## Engines with no window

A session created by [rosapps::open](#rosappsopen) runs the application's engine inside the Tcl process's control, with no window. Nothing appears on the screen.

### rosapps::open

```tcl
rosapps::open app ?file?
```

Starts the engine of the application `app`, such as `Draft`, waits up to 5 seconds for its greeting, loads `file` if one is given, and returns a session, the name of an array that holds the session's state.

The application is found from the system variable `<app$Dir>`, which the Filer sets when it has seen the application, or else in the directories of `rosapps::path`, which on ROSLIN is the system's `Apps` directory.

Errors: `!app is not where it is looked for (rosapps::path, or <app$Dir>)`, with the error code `ROSAPPS app {not found}`. `app did not answer in 5 s (waiting for ^hello )`, with `ROSAPPS app timeout`.

While any of the session commands waits for the engine, an `error` line from it becomes the error `app: message`, with the error code `ROSAPPS app message`, and an `ended` line becomes the error `app's engine ended`, with the error code `ROSAPPS app ended`.

See also: [rosapps::load](#rosappsload), [rosapps::export](#rosappsexport).

### rosapps::load

```tcl
rosapps::load s file
```

Loads another document into the session, waiting up to 30 seconds for the engine to report what it is.

See also: [rosapps::open](#rosappsopen), [rosapps::export](#rosappsexport).

### rosapps::export

```tcl
rosapps::export s ext file
```

Writes the document as `ext`, such as `pdf`, `html` or `png`, to `file`, waiting up to 120 seconds. It returns `file`.

See also: [rosapps::load](#rosappsload), [rosapps::save](#rosappssave).

### rosapps::save

```tcl
rosapps::save s file
```

Writes the document in the application's own format, waiting up to 120 seconds. It returns `file`.

See also: [rosapps::export](#rosappsexport), [rosapps::do](#rosappsdo).

### rosapps::do

```tcl
rosapps::do s line ?ms?
```

Sends one line to the engine and returns the list of lines it sent in reply, until it had been quiet for a while or `ms` milliseconds, by default 2000, had passed.

See also: [rosapps::save](#rosappssave), [rosapps::facts](#rosappsfacts).

### rosapps::facts

```tcl
rosapps::facts s
```

Returns what the engine reports about the document, from its last `props` line, as a dict, such as `Words 14 Lines 7`.

See also: [rosapps::do](#rosappsdo), [rosapps::lines](#rosappslines).

### rosapps::lines

```tcl
rosapps::lines s
```

Returns every line the engine has sent in this session.

See also: [rosapps::facts](#rosappsfacts), [rosapps::close](#rosappsclose).

### rosapps::close

```tcl
rosapps::close s
```

Ends the session. An engine started by `rosapps::open` is stopped. An attached document is released, and its window is left unchanged.

See also: [rosapps::lines](#rosappslines), [rosapps::facts](#rosappsfacts).

## Documents a person has open

A script can also reach a document open in an application's window. Each of ROSLIN's applications listens on its own socket, which only programs of the same user can reach. See [ROSApps SWIs](04-swis-and-memory.md#rosapps-swis).

### rosapps::running

```tcl
rosapps::running
```

Returns the open documents, each a dict of `session` (a number from &1000 up), `app` (the application's name), `window` (its window handle, as eight hexadecimal digits) and `state` (`running` or `ended`).

See also: [rosapps::attach](#rosappsattach), [rosapps::verbs](#rosappsverbs).

### rosapps::attach

```tcl
rosapps::attach app|session
```

Returns a session on the first open document of `app`, or on the session number given. The engine's lines are tapped, as its application receives them, so [rosapps::do](#rosappsdo) and the others work as they do with the script's own engine.

Errors: `no open document of app's`, with the error code `ROSAPPS app {not running}`.

See also: [rosapps::running](#rosappsrunning), [rosapps::verbs](#rosappsverbs).

### rosapps::verbs

```tcl
rosapps::verbs s
```

Returns what the document's pane offers, from the engine's last `props` line, as a dict of `tabs`, `buttons`, `choices` (each a dict of `value` and `values`), `options` (each `on` or `off`) and `fields`.

See also: [rosapps::attach](#rosappsattach), [rosapps::press](#rosappspress).

### rosapps::press

```tcl
rosapps::press s button
```

Presses a button of the pane, as a click on it would.

See also: [rosapps::verbs](#rosappsverbs), [rosapps::change](#rosappschange).

### rosapps::change

```tcl
rosapps::change s name value
```

Sets a choice, an option or a field of the pane.

See also: [rosapps::press](#rosappspress), [rosapps::record](#rosappsrecord).

### rosapps::record

```tcl
rosapps::record start s
rosapps::record stop s
```

`start` begins recording what the person does in the document. `stop` returns it as lines of script, one `rosapps::do $s {...}` for each, omitting the pointer's and the page's own traffic.

```tcl
set s [rosapps::attach Draft]
rosapps::record start $s
after 30000
puts [rosapps::record stop $s]
rosapps::close $s
```

Errors: `rosapps::record start|stop S`.

See also: [rosapps::change](#rosappschange), [rosapps::press](#rosappspress).

### An open document of !Draft's

`!Draft` is a separate program on ROSLIN, and a script reaches its open documents with the same procedures. `rosapps::press` accepts the words of its menus (`Bold`, `Heading`, `Flowchart`, `Undo`...), and `rosapps::change $s View Page` chooses what its window shows. `rosapps::export` produces `html`, `aff`, `spr`, `txt` and `md`. Three lines for `rosapps::do` are specific to it. They count characters from the start of the text, and in them a new line is written `\n` and a `\` is written `\\`.

| Line | What it does |
|---|---|
| `text` | Replies with `text` and the whole text, on one line |
| `replace FROM TO TEXT` | Replaces the characters between FROM and TO with TEXT. With FROM and TO the same, TEXT is inserted there |
| `select FROM TO` | Selects the characters between them, as the pointer would |

```tcl
set s [rosapps::attach Draft]
rosapps::do $s {replace 0 0 # Minutes\n\n}
rosapps::close $s
```

`rosapps::record` returns what a person writes as `replace` lines. A session started by `rosapps::open Draft` accepts `text` and `replace` too, so a recording can be played back with no window.

## Helper procedures

### rosapps::locate

```tcl
rosapps::locate app
```

Returns the directory of the application `app`, as `rosapps::open` finds it.

See also: [rosapps::linux](#rosappslinux), [rosapps::path](#rosappspath).

### rosapps::linux

```tcl
rosapps::linux name
```

Returns the Linux path of a RISC OS name, through `ROSApps_LinuxPath`. A name that starts with `/` is returned unchanged.

See also: [rosapps::locate](#rosappslocate), [rosapps::path](#rosappspath).

### rosapps::path

```tcl
set rosapps::path {dir ...}
```

This variable lists the directories that are searched for applications the Filer has not seen. Each is joined with `.!app` to make the application's name. On ROSLIN it is set from [roshell::apps](01-the-shell.md#roshellapps), which returns Linux paths. An application the Filer has seen is always found through `<app$Dir>`, so open the directory that holds an application before a script uses it.

The procedures `rosapps::Send`, `rosapps::Listen` and `rosapps::Props` are internal to the package.

See also: [rosapps::linux](#rosappslinux), [rosapps::locate](#rosappslocate).

## See also

- [Workflows](08-workflows.md), which take documents through stages with this package
- [SWIs and memory](04-swis-and-memory.md#rosapps-swis)

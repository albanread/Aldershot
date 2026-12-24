# Files and the system

This chapter describes the procedures that work on files and directories, on paths, and on the Linux process the engine runs in: its environment, the programs it can start, and how it ends. The engine is a Linux program, so every path here is a Linux path. [Files and RISC OS names](../riscos/02-files-and-names.md) relates them to RISC OS names and file types.

## Files and directories

### `file-exists?`

```scheme
(file-exists? path)
(file-exists? path follow?)
```

`file-exists?` returns `#t` when a file or directory exists at `path`, a Linux path. With `follow?` false, a symbolic link counts even when its target is missing.

Returns `#t` or `#f`.

```scheme
(file-exists? "/tmp")                ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-regular?`](#file-regular), [`file-directory?`](#file-directory), [`delete-file`](#delete-file).

### `file-regular?`

```scheme
(file-regular? path)
(file-regular? path follow?)
```

`file-regular?` returns `#t` when `path` names an ordinary file.

Returns `#t` or `#f`.

```scheme
(file-regular? "/etc/hostname")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-directory?`](#file-directory).

### `file-directory?`

```scheme
(file-directory? path)
(file-directory? path follow?)
```

`file-directory?` returns `#t` when `path` names a directory.

Returns `#t` or `#f`.

```scheme
(file-directory? "/tmp")             ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`directory-list`](#directory-list), [`mkdir`](#mkdir).

### `file-symbolic-link?`

```scheme
(file-symbolic-link? path)
```

`file-symbolic-link?` returns `#t` when `path` names a symbolic link.

Returns `#t` or `#f`.

```scheme
(file-symbolic-link? "/tmp")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-exists?`](#file-exists).

### `delete-file`

```scheme
(delete-file path)
(delete-file path error?)
```

`delete-file` removes the file at `path`. In Chez Scheme, with `error?` false or absent, it returns `#t` when the file was removed and `#f` when it could not be. With `error?` true, a failure raises a condition. The R6RS form raises an error on failure.

Returns `#t` or `#f`.

```scheme
(delete-file "/tmp/scheme-files-demo.txt")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`delete-directory`](#delete-directory), [`rename-file`](#rename-file).

### `delete-directory`

```scheme
(delete-directory path)
(delete-directory path error?)
```

`delete-directory` removes the empty directory at `path`. With `error?` true a failure raises a condition; otherwise it returns `#f` on failure.

Returns `#t` or `#f`.

```scheme
(delete-directory "/tmp/empty-dir")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mkdir`](#mkdir), [`delete-file`](#delete-file).

### `rename-file`

```scheme
(rename-file old-path new-path)
```

`rename-file` renames, or moves within one filing system, the file or directory at `old-path`.

Returns an unspecified value.

```scheme
(rename-file "/tmp/a.txt" "/tmp/b.txt")
```

Errors: A failure raises a condition whose message gives the system's reason.

See also: [`delete-file`](#delete-file).

### `mkdir`

```scheme
(mkdir path)
(mkdir path mode)
```

`mkdir` creates a directory at `path`. `mode` specifies its Linux permissions, such as `#o755`. The default is `#o777`, reduced by the process's umask.

Returns an unspecified value.

```scheme
(mkdir "/tmp/my-project")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`directory-list`](#directory-list), [`delete-directory`](#delete-directory).

### `chmod`

```scheme
(chmod path mode)
```

`chmod` sets the Linux permissions of the file or directory at `path`.

Returns an unspecified value.

```scheme
(chmod "/tmp/run.sh" #o755)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-mode`](#get-mode).

### `get-mode`

```scheme
(get-mode path)
(get-mode path follow?)
```

`get-mode` returns the Linux permission bits of the file at `path`.

Returns a fixnum.

```scheme
(number->string (get-mode "/tmp") 8)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`chmod`](#chmod).

### `directory-list`

```scheme
(directory-list path)
```

`directory-list` returns a list of the names of the entries in the directory at `path`, without `.` and `..`, in no particular order.

Returns a list of strings.

```scheme
(directory-list "/tmp")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-directory?`](#file-directory), [`path-build`](#path-build).

### `file-access-time`

```scheme
(file-access-time path)
(file-access-time path follow?)
```

`file-access-time` returns the time the file was last read, as a time object of type `time-utc`.

Returns a time object.

```scheme
(time-second (file-access-time "/tmp"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-modification-time`](#file-modification-time).

### `file-change-time`

```scheme
(file-change-time path)
(file-change-time path follow?)
```

`file-change-time` returns the time the file's status, such as its permissions, last changed.

Returns a time object.

```scheme
(file-change-time "/tmp")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-modification-time`](#file-modification-time).

### `file-modification-time`

```scheme
(file-modification-time path)
(file-modification-time path follow?)
```

`file-modification-time` returns the time the file's contents were last changed.

Returns a time object.

```scheme
(time-utc->date (file-modification-time "/etc/hostname"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`file-access-time`](#file-access-time).

## Paths

### `path-absolute?`

```scheme
(path-absolute? path)
```

`path-absolute?` returns `#t` when `path` starts at the root, `/`.

Returns `#t` or `#f`.

```scheme
(path-absolute? "/tmp/x")            ; => #t
(path-absolute? "x/y")               ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-build`](#path-build).

### `path-build`

```scheme
(path-build dir-path name)
```

`path-build` joins a directory path and a name with a `/` between them.

Returns a path string.

```scheme
(path-build "/tmp" "notes.txt")      ; => "/tmp/notes.txt"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-parent`](#path-parent), [`path-last`](#path-last).

### `path-parent`

```scheme
(path-parent path)
```

`path-parent` returns the directory part of a path, which is everything before the last `/`.

Returns a path string.

```scheme
(path-parent "/tmp/a/notes.txt")     ; => "/tmp/a"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-last`](#path-last).

### `path-last`

```scheme
(path-last path)
```

`path-last` returns the last element of a path, which is everything after the last `/`.

Returns a path string.

```scheme
(path-last "/tmp/a/notes.txt")       ; => "notes.txt"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-parent`](#path-parent), [`path-root`](#path-root).

### `path-first`

```scheme
(path-first path)
```

`path-first` returns the first element of a path.

Returns a path string.

```scheme
(path-first "tmp/a/notes.txt")       ; => "tmp"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-rest`](#path-rest).

### `path-rest`

```scheme
(path-rest path)
```

`path-rest` returns a path without its first element.

Returns a path string.

```scheme
(path-rest "tmp/a/notes.txt")        ; => "a/notes.txt"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-first`](#path-first).

### `path-root`

```scheme
(path-root path)
```

`path-root` returns a path without its extension, which is everything before the last `.` of the last element.

Returns a path string.

```scheme
(path-root "/tmp/hanoi.ss")          ; => "/tmp/hanoi"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-extension`](#path-extension).

### `path-extension`

```scheme
(path-extension path)
```

`path-extension` returns the extension of a path, which is the part after the last `.` of the last element, or `""`.

Returns a path string.

```scheme
(path-extension "/tmp/hanoi.ss")     ; => "ss"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`path-root`](#path-root).

### `directory-separator`

```scheme
(directory-separator)
```

`directory-separator` returns the character that separates the elements of a path, which is `#\/` on Linux.

Returns a character.

```scheme
(directory-separator)                ; => #\/
```

See also: [`directory-separator?`](#directory-separator-1).

### `directory-separator?`

```scheme
(directory-separator? char)
```

`directory-separator?` returns `#t` when the character separates path elements. On Linux only `#\/` does.

Returns `#t` or `#f`.

```scheme
(directory-separator? #\/)           ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`directory-separator`](#directory-separator).

### `cd`

```scheme
(cd)
(cd path)
```

`cd` is a parameter, another name for `current-directory`. With no argument it returns the current directory, and with a path it changes it.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(cd "/tmp")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-directory`](#current-directory).

### `current-directory`

```scheme
(current-directory)
(current-directory path)
```

`current-directory` is a parameter whose value is the process's current directory, the base of relative paths. The engine started by `!Scheme` inherits its directory from the front end.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(current-directory)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cd`](#cd).

## The environment and other programs

### `getenv`

```scheme
(getenv string)
```

`getenv` returns the value of the Linux environment variable named `string`, or `#f` when it is not set. The game pane library reads `ROSLIN_TARGET` with it.

Returns a string, or `#f`.

```scheme
(getenv "ROSLIN_TARGET")             ; => "gamepane" in !GamePane, #f in the IDE
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`putenv`](#putenv).

### `putenv`

```scheme
(putenv name value)
```

`putenv` sets the Linux environment variable `name` to `value` for the engine's process and the programs it starts. It does not set a RISC OS system variable.

Returns an unspecified value.

```scheme
(putenv "LANG" "C")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`getenv`](#getenv).

### `system`

```scheme
(system command)
```

`system` runs `command` with the Linux shell, `/bin/sh`, waits for it, and returns its exit status. ROSLIN's machines may not have a shell, and when there is none the command fails.

Returns the exit status.

```scheme
(system "ls /tmp")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`process`](#process), [`open-process-ports`](#open-process-ports).

### `process`

```scheme
(process command)
```

`process` starts `command` with the Linux shell and returns a list of three values: a port for reading its output, a port for writing its input, and its process id.

Returns a list.

```scheme
(define p (process "date"))
(get-line (car p))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`open-process-ports`](#open-process-ports), [`system`](#system).

### `open-process-ports`

```scheme
(open-process-ports command)
(open-process-ports command buffer-mode)
(open-process-ports command buffer-mode transcoder)
```

`open-process-ports` starts `command` with the Linux shell and returns four values: an output port to its standard input, an input port from its standard output, an input port from its standard error, and its process id. The ports are binary unless a transcoder is given.

Returns four values.

```scheme
(let-values ([(to from err pid) (open-process-ports "cat" (buffer-mode block) (native-transcoder))])
  (put-string to "echoed\n") (close-port to)
  (get-line from))                   ; => "echoed"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`process`](#process).

### `get-process-id`

```scheme
(get-process-id)
```

`get-process-id` returns the Linux process id of the engine.

Returns a non-negative exact integer.

```scheme
(get-process-id)
```

See also: [`getenv`](#getenv).

### `command-line`

```scheme
(command-line)
(command-line list)
```

`command-line` returns the program's command line as a list of strings, the program's name first. The engine reads its own options, such as `--load`, itself and does not pass them to Scheme, so they are not in the list.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(command-line)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`command-line-arguments`](#command-line-arguments).

### `command-line-arguments`

```scheme
(command-line-arguments)
(command-line-arguments list)
```

`command-line-arguments` is a parameter whose value is the list of the program's arguments, without its name. In the engine it is the empty list, because the arguments are read by the engine itself and not passed to Scheme.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(command-line-arguments)             ; => ()
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`command-line`](#command-line), [`winscheme-cli-arguments`](23-cli.md#winscheme-cli-arguments).

## Ending

### `exit`

```scheme
(exit)
(exit obj ...)
```

`exit` ends the program, with an exit status derived from `obj`, which is 0 when it is absent or `#t`, and the number itself when it is an exact integer. In the `!Scheme` IDE the engine's exit handler stops only the evaluation, and the REPL shows `exit: the engine stays; quit !Scheme to end it`. The same happens in a `*Scheme --load` run, where the rest of the forms of that load are skipped.

It does not return to its caller.

```scheme
(exit 0)
```

See also: [`exit-handler`](#exit-handler), [`reset`](#reset).

### `exit-handler`

```scheme
(exit-handler)
(exit-handler procedure)
```

`exit-handler` is a parameter whose value is the procedure that `exit` calls. The `!Scheme` engine replaces it while it evaluates, so that `exit` cannot end the engine.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(exit-handler)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exit`](#exit).

### `reset`

```scheme
(reset)
```

`reset` returns to the top level of the REPL, abandoning the computation in progress. In the IDE the evaluation stops and the REPL shows `reset`.

It does not return to its caller.

```scheme
(reset)
```

See also: [`reset-handler`](#reset-handler), [`exit`](#exit).

### `reset-handler`

```scheme
(reset-handler)
(reset-handler procedure)
```

`reset-handler` is a parameter whose value is the procedure that `reset` calls. The engine replaces it while it evaluates.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(reset-handler)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`reset`](#reset).

### `abort`

```scheme
(abort)
(abort obj)
```

`abort` ends the whole process immediately, without the clean-up that `exit` does, by calling the abort handler. Unlike `exit`, it is not stopped by the `!Scheme` engine, so calling it ends the engine and leaves the IDE window without one.

It does not return to its caller.

```scheme
; do not call (abort) in the IDE
```

See also: [`abort-handler`](#abort-handler), [`exit`](#exit).

### `abort-handler`

```scheme
(abort-handler)
(abort-handler procedure)
```

`abort-handler` is a parameter whose value is the procedure that `abort` calls. The default ends the process.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(abort-handler)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`abort`](#abort).

## The system

### `scheme-version`

```scheme
(scheme-version)
(scheme-version short?)
```

`scheme-version` returns the version banner of Chez Scheme, `"Chez Scheme Version 10.4.1"`. With a true argument it returns only the number, `"10.4.1"`.

Returns a string.

```scheme
(scheme-version)                     ; => "Chez Scheme Version 10.4.1"
```

See also: [`scheme-version-number`](#scheme-version-number), [`scheme-box-version`](20-roslin-library.md#scheme-box-version).

### `scheme-version-number`

```scheme
(scheme-version-number)
```

`scheme-version-number` returns three values, the major, minor and sub-minor version numbers, which are 10, 4 and 1.

Returns three values, all exact integers.

```scheme
(call-with-values scheme-version-number list)   ; => (10 4 1)
```

See also: [`scheme-version`](#scheme-version).

### `scheme-pre-release`

```scheme
(scheme-pre-release)
```

`scheme-pre-release` returns `#f` for a released version of Chez Scheme, or the pre-release number.

Returns an object.

```scheme
(scheme-pre-release)                 ; => #f
```

See also: [`scheme-version`](#scheme-version).

### `machine-type`

```scheme
(machine-type)
```

`machine-type` returns the machine type Chez Scheme was built for, which is `tarm64le` on `aarch64` machines and `ta6le` on `x86_64` ones. The leading `t` means threaded.

Returns a symbol.

```scheme
(machine-type)                       ; => tarm64le
```

See also: [`threaded?`](#threaded).

### `threaded?`

```scheme
(threaded?)
```

`threaded?` returns `#t` when this Chez Scheme supports threads. The `!Scheme` engine is built from the threaded machine types `tarm64le` and `ta6le`, so it returns `#t`.

Returns `#t` or `#f`.

```scheme
(threaded?)                          ; => #t
```

See also: [`fork-thread`](14-threads-engines-and-interrupts.md#fork-thread), [`machine-type`](#machine-type).

### `petite?`

```scheme
(petite?)
```

`petite?` returns `#t` in Petite Chez Scheme, the interpreter-only system, and `#f` in the full system with the compiler. The engine carries both boot files, so it returns `#f`.

Returns `#t` or `#f`.

```scheme
(petite?)                            ; => #f
```

See also: [`compile`](../language/11-evaluation-and-environments.md#compile).

### `interactive?`

```scheme
(interactive?)
```

`interactive?` returns `#t` when the console input and output are a terminal. In the `!Scheme` IDE it returns `#f`.

Returns `#t` or `#f`.

```scheme
(interactive?)
```

See also: [`console-input-port`](09-ports-and-transcoders.md#console-input-port).

### `suppress-greeting`

```scheme
(suppress-greeting)
(suppress-greeting obj)
```

`suppress-greeting` is a parameter. When it is true, Chez Scheme's own REPL prints no banner. The engine has its own banner, so this has no effect there.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(suppress-greeting)
```

See also: [`scheme-version`](#scheme-version).

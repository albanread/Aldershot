# The ROSLIN library

Besides Chez Scheme's own procedures, `!Scheme` adds two layers. The engine defines a few procedures, all with names starting `%box-`, that connect Scheme to the engine and the front end. The Scheme tree's `init.ss`, which the engine loads at start-up, defines the module loader and a few names that MacScheme's and WinScheme's programs expect. Both layers are present in every run, whether in the IDE, in a task window or in the panes.

## Modules

A module is a source file in the Scheme tree's `lib` directory. [`load-module`](#load-module) loads a module by name, and only once.

| Module | Contents |
|---|---|
| `riscos` | SWI calls and RISC OS errors: [SWIs from Scheme](../riscos/03-swis.md). |
| `declaritive` | Windows: [Declaritive windows](../riscos/04-declaritive-windows.md). It loads `json` itself. |
| `gamepane` | Drawing in `!GamePane` and `!GraphTask`: [The game pane](../riscos/05-game-pane.md). |
| `json` | JSON reading and writing: [JSON](21-json.md). |
| `csv` | CSV writing: [CSV](22-csv.md). |
| `cli` | Command-line options: [Command-line options](23-cli.md). |
| `user-app-cursor` | Row cursors for forms: [Cursors](24-user-app-cursor.md). |

### `load-module`

```scheme
(load-module name)
```

`load-module` loads the library file `name` from the `lib` directory of `!Scheme`'s Scheme tree, once. `name` is a symbol or a string, with or without the `.ss` extension. Loading the same module again does nothing, so every program and library that needs a module can request it.

The modules supplied are `riscos`, `declaritive`, `gamepane`, `json`, `csv`, `cli` and `user-app-cursor`.

Returns an unspecified value.

```scheme
(load-module 'json)
(json->string '(("ok" . #t)))        ; => "{\"ok\":true}"
```

Errors: A name with no file raises the error of `load`, such as `Exception in load: failed for .../lib/nothing.ss: no such file or directory`. An error inside the module stops the load, and the module is not recorded as loaded.

See also: [`reload-module`](#reload-module), [`scheme-box-module-path`](#scheme-box-module-path), [`load`](../language/11-evaluation-and-environments.md#load).

### `reload-module`

```scheme
(reload-module name)
```

`reload-module` loads a module again even when it has been loaded already. Use it after changing a library file.

Returns an unspecified value.

```scheme
(reload-module 'gamepane)
```

See also: [`load-module`](#load-module).

### `scheme-box-module-path`

```scheme
(scheme-box-module-path name)
```

`scheme-box-module-path` returns the Linux path of the file that `load-module` loads for `name`. The path is the Scheme tree's directory, then `/lib/`, then the name, with `.ss` added when it does not already end in `.ss`.

Returns a path string.

```scheme
(scheme-box-module-path 'json)       ; => ".../!Scheme/Scheme/lib/json.ss"
```

See also: [`load-module`](#load-module), [`scheme-box-dir`](#scheme-box-dir).

### `scheme-box-modules`

```scheme
scheme-box-modules
```

`scheme-box-modules` is a variable that holds the list of the paths of the modules loaded so far, the most recent first.

```scheme
(load-module 'csv)
(car scheme-box-modules)             ; => ".../Scheme/lib/csv.ss"
```

See also: [`load-module`](#load-module).

### `scheme-box-dir`

```scheme
scheme-box-dir
```

`scheme-box-dir` is a variable that the engine defines at start-up. It holds the Linux path of the Scheme tree, which is the directory `Scheme` inside `!Scheme` and contains `init.ss`, `lib` and `demos`.

```scheme
(string-append scheme-box-dir "/demos/hello.ss")
```

See also: [`scheme-box-module-path`](#scheme-box-module-path).

## Compatibility names

### `macscheme-scheme-dir`

```scheme
(macscheme-scheme-dir)
```

`macscheme-scheme-dir` returns the path of the module directory, `lib` in the Scheme tree. It is the name MacScheme's libraries use.

Returns a path string.

```scheme
(macscheme-scheme-dir)
```

See also: [`winscheme-scheme-dir`](#winscheme-scheme-dir), [`scheme-box-dir`](#scheme-box-dir).

### `winscheme-scheme-dir`

```scheme
(winscheme-scheme-dir)
```

`winscheme-scheme-dir` is the same procedure as `macscheme-scheme-dir`, under the name WinScheme's libraries use.

Returns a path string.

```scheme
(winscheme-scheme-dir)
```

See also: [`macscheme-scheme-dir`](#macscheme-scheme-dir).

### `macscheme-load-module`

```scheme
(macscheme-load-module name)
```

`macscheme-load-module` is the same procedure as `load-module`, under the name MacScheme's programs use.

Returns an unspecified value.

```scheme
(macscheme-load-module 'csv)
```

See also: [`load-module`](#load-module).

### `winscheme-load-module`

```scheme
(winscheme-load-module name)
```

`winscheme-load-module` is the same procedure as `load-module`, under the name WinScheme's programs use.

Returns an unspecified value.

```scheme
(winscheme-load-module 'csv)
```

See also: [`load-module`](#load-module).

### `macscheme-eval-string`

```scheme
(macscheme-eval-string string)
```

`macscheme-eval-string` reads and evaluates every form in `string`, as the IDE does with a buffer. Output is sent to the REPL or the terminal, a condition is reported and stops the remaining forms, and the values of the last form are shown.

Returns an unspecified value.

```scheme
(macscheme-eval-string "(display (+ 1 2))")   ; shows 3
```

See also: [`%box-eval-string`](#box-eval-string), [`eval`](../language/11-evaluation-and-environments.md#eval).

### `scheme-box-version`

```scheme
(scheme-box-version)
```

`scheme-box-version` returns a string that names the version of Chez Scheme and of the Scheme tree: `"Chez Scheme Version 10.4.1 on the BOX (!Scheme 0.1)"`. The text comes from the Scheme tree that ROSLIN shares with BOX.

Returns a string.

```scheme
(printf "~a~%" (scheme-box-version))
```

See also: [`scheme-version`](11-files-and-the-system.md#scheme-version).

## The engine's procedures

These procedures are defined by the engine before `init.ss` is loaded. Programs seldom need them directly, because the libraries are built on them.

```mermaid
sequenceDiagram
    participant S as Scheme program
    participant E as Engine
    participant F as Front end
    S->>E: %box-out: text for the REPL
    S->>E: %box-send: a protocol line
    E->>F: the line
    S->>E: %box-ask: a question
    E->>F: ask N and the question
    F-->>E: answer N TEXT
    E-->>S: the answer, or #35;f after 30 s
```

### `%box-eval-string`

```scheme
(%box-eval-string string)
```

`%box-eval-string` is the engine's evaluator. Every evaluation, from Run buffer, Eval form, the REPL, `--eval` and `--load`, passes through it. It reads the forms of `string` one at a time and evaluates each with `eval` in the interaction environment.

While it runs, the current and console output and error ports are the engine's own ports, `exit`, `reset` and `break` stop the evaluation instead of the engine, and a timer interrupt every 20000 ticks checks whether Escape or Stop was pressed. A condition stops the evaluation and is reported in the wording of `display-condition`. After the last form, the values of that form are reported, except for an unspecified value.

Returns an unspecified value.

```scheme
(%box-eval-string "(define z 9) (* z z)")   ; the REPL shows 81
```

See also: [`%box-eval-port`](#box-eval-port), [`%box-load-file`](#box-load-file), [`eval`](../language/11-evaluation-and-environments.md#eval).

### `%box-eval-port`

```scheme
(%box-eval-port port)
```

`%box-eval-port` evaluates the forms read from a textual input port in the way described under `%box-eval-string`.

Returns an unspecified value.

```scheme
(%box-eval-port (open-input-string "(+ 1 1)"))
```

See also: [`%box-eval-string`](#box-eval-string).

### `%box-load-file`

```scheme
(%box-load-file path)
```

`%box-load-file` evaluates the forms of the file at `path` in the way described under `%box-eval-string`. A failure to open the file is reported as a condition.

Returns an unspecified value.

```scheme
(%box-load-file (string-append scheme-box-dir "/demos/hello.ss"))
```

See also: [`%box-eval-string`](#box-eval-string), [`load`](../language/11-evaluation-and-environments.md#load).

### `%box-out`

```scheme
(%box-out kind text)
```

`%box-out` sends `text` to the engine's output sink. `kind` is 0 for ordinary output, 1 for error output, 2 for a reported condition, which stops nothing by itself but is shown in red, and 3 for a value. In the IDE the text is sent to the REPL. In a terminal run, kinds 0 and 3 are sent to standard output and 1 and 2 to standard error, with kind 2 preceded by `error: `.

Returns an unspecified value.

```scheme
(%box-out 2 "something went wrong")  ; shown as an error in the REPL
```

See also: [`%box-stdout`](#box-stdout).

### `%box-poll`

```scheme
(%box-poll)
```

`%box-poll` returns `#t` when Escape or Stop has been pressed since it was last called, and clears the request. The engine's timer handler calls it.

Returns `#t` or `#f`.

```scheme
(%box-poll)                          ; => #f
```

See also: [`%box-eval-string`](#box-eval-string).

### `%box-send`

```scheme
(%box-send line)
```

`%box-send` sends one line of the engine's line protocol to the front end, the `!Scheme` window's task. It returns `#t` when there is a front end to send to, and `#f` in a terminal run. The Declaritive library sends its `decl` lines with it.

Returns `#t` or `#f`.

```scheme
(%box-send "status Working")         ; the toolbar's status shows Working
```

See also: [`%box-ask`](#box-ask), [`decl-set`](../riscos/04-declaritive-windows.md#decl-set).

### `%box-ask`

```scheme
(%box-ask line)
```

`%box-ask` sends a question, `ask N` followed by `line`, to the front end and waits up to 30 s for its answer, which it returns as a string. It returns `#f` when there is no front end or no answer arrived. The Declaritive and RISC OS libraries are built on it.

Returns a string, or `#f`.

```scheme
(%box-ask "decl\tget\t1\tmsg\ttext")
```

See also: [`%box-send`](#box-send), [`swi-x`](../riscos/03-swis.md#swi-x), [`decl-get`](../riscos/04-declaritive-windows.md#decl-get).

### `%box-port`

```scheme
(%box-port kind name)
```

`%box-port` creates a textual output port named `name` whose text is sent to `%box-out` with the given kind.

Returns a textual output port.

```scheme
(define notes (%box-port 0 "notes"))
(display "via my own port" notes) (flush-output-port notes)
```

See also: [`%box-out`](#box-out).

### `%box-stdout`

```scheme
%box-stdout
```

`%box-stdout` is the engine's output port, kind 0. During an evaluation it is the current output port and the console output port.

```scheme
(eq? (current-output-port) %box-stdout)   ; => #t during an evaluation
```

See also: [`%box-stderr`](#box-stderr), [`%box-port`](#box-port).

### `%box-stderr`

```scheme
%box-stderr
```

`%box-stderr` is the engine's error port, kind 1. During an evaluation it is the current error port and the console error port.

```scheme
(display "careful" %box-stderr)
```

See also: [`%box-stdout`](#box-stdout).

### `%box-flush`

```scheme
(%box-flush)
```

`%box-flush` flushes the engine's output and error ports.

Returns an unspecified value.

```scheme
(%box-flush)
```

See also: [`flush-output-port`](09-ports-and-transcoders.md#flush-output-port).

### `%box-condition-text`

```scheme
(%box-condition-text obj)
```

`%box-condition-text` returns the text the engine shows for a raised object. This is the wording of `display-condition` for a condition, or `non-condition raised: ` followed by the object's written form for anything else.

Returns a string.

```scheme
(guard (c [#t (%box-condition-text c)]) (car 1))   ; => "Exception in car: 1 is not a pair"
(%box-condition-text 'oops)          ; => "non-condition raised: oops"
```

See also: [`display-condition`](../language/09-errors-and-conditions.md#display-condition).

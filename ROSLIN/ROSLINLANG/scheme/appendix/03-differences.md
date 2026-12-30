# Differences

Scheme on ROSLIN is Chez Scheme 10.4.1, embedded in its own engine. This appendix lists where it differs from the R6RS standard, from a stand-alone Chez Scheme, and from `!Scheme` on BOX.

## From the R6RS standard

Chez Scheme implements R6RS in full, and its REPL offers the whole Chez Scheme language, which extends R6RS. These are the differences a portable program is most likely to meet:

- The REPL is Chez Scheme's top level, where definitions and expressions may be mixed and redefinition is allowed. R6RS defines only libraries and top-level programs.
- `case` compares with `equal?`, not `eqv?`.
- `<`, `=`, `char=?`, `string=?` and the other comparisons accept one argument, and `fx+`, `fx*` and others take any number. The R6RS forms need two.
- `delete-file` returns `#f` on failure instead of raising an error, unless asked to raise.
- `exit` stops the evaluation, not the engine.
- Chez Scheme's reader accepts more syntax than R6RS, such as `#&` boxes, `#vfx(...)` and `#[...]` records. `#!r6rs` turns the extensions off for a port.

## From a stand-alone Chez Scheme

The engine embeds Chez Scheme through its C interface and runs every evaluation through its own evaluator, [`%box-eval-string`](../library/20-roslin-library.md#box-eval-string). This has the following effects:

- There is no café, Chez Scheme's own REPL. The IDE and the engine's terminal REPL are the engine's. `new-cafe` can still be called, but reads from a console that has nothing to read in the IDE.
- `exit`, `reset` and `break` stop the current evaluation. `abort` still ends the process.
- The current and console output ports are the engine's own ports, which send text to the REPL.
- The expression editor is not present, because the build has no curses library.
- Command-line arguments are not passed to Scheme, so `command-line-arguments` is `()`.
- The engine is a static musl program. It cannot load shared libraries, so `load-shared-object` fails and `foreign-procedure` finds only the engine's own entries.
- The Windows-only procedures `get-registry`, `put-registry!`, `remove-registry!`, `multibyte->string` and `string->multibyte` are not present.
- The boot files are inside the engine, so Chez Scheme's `-b` and `--boot` options do not exist, and the engine takes only `--eval`, `--load` and `--version`.

## From `!Scheme` on BOX

ROSLIN's `!Scheme` uses BOX's engine and Scheme tree, with its own front end. The differences are:

- SWIs: on BOX, the front end carries out SWIs for the engine, but on ROSLIN it refuses them, with the error `SWIs from the engine are not on ROSLIN yet`.
- Game panes: ROSLIN adds the `gamepane` module, which draws through `!GamePane` and `!GraphTask`. A game pane inside the `!Scheme` window itself is not offered, and an `ask gp` question from the engine is answered `no game pane: not on ROSLIN yet`.
- The Run in menu, which runs the saved buffer in a task window, `!GraphTask` or `!GamePane`, is ROSLIN's.
- The engine's banner says `on ROSLIN`. The text of `scheme-box-version` and of the terminal REPL's banner still says `on the BOX`.
- The Samples menu, with three programs, takes the place of the Examples menu of BOX's front end. The demonstrations are in the Scheme tree's `demos` directory.

## R6RS versions under `r6rs:` names

Where Chez Scheme extends an R6RS procedure or form, the interaction environment also contains the version that follows R6RS exactly. Its name is the plain name with the prefix `r6rs:`. These versions are useful at the REPL for checking that code keeps to the standard. Each entry below links to the extended version, which has the full description.

### `r6rs:<`

```scheme
(r6rs:< arg ...)
```

`r6rs:<` is the R6RS version of [`<`](../library/01-numbers.md#-1). It needs at least two arguments, where the extended version accepts one.

Returns what `<` returns.

```scheme
(r6rs:< 1 2 3)                       ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`<`](../library/01-numbers.md#-1).

### `r6rs:<=`

```scheme
(r6rs:<= arg ...)
```

`r6rs:<=` is the R6RS version of [`<=`](../library/01-numbers.md#-2). It needs at least two arguments, where the extended version accepts one.

Returns what `<=` returns.

```scheme
(r6rs:<= 1 1 2)                      ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`<=`](../library/01-numbers.md#-2).

### `r6rs:=`

```scheme
(r6rs:= arg ...)
```

`r6rs:=` is the R6RS version of [`=`](../library/01-numbers.md#). It needs at least two arguments, where the extended version accepts one.

Returns what `=` returns.

```scheme
(r6rs:= 2 2)                         ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`=`](../library/01-numbers.md#).

### `r6rs:>`

```scheme
(r6rs:> arg ...)
```

`r6rs:>` is the R6RS version of [`>`](../library/01-numbers.md#-3). It needs at least two arguments, where the extended version accepts one.

Returns what `>` returns.

```scheme
(r6rs:> 3 2 1)                       ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`>`](../library/01-numbers.md#-3).

### `r6rs:>=`

```scheme
(r6rs:>= arg ...)
```

`r6rs:>=` is the R6RS version of [`>=`](../library/01-numbers.md#-4). It needs at least two arguments, where the extended version accepts one.

Returns what `>=` returns.

```scheme
(r6rs:>= 2 2)                        ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`>=`](../library/01-numbers.md#-4).

### `r6rs:call-with-input-file`

```scheme
(r6rs:call-with-input-file arg ...)
```

`r6rs:call-with-input-file` is the R6RS version of [`call-with-input-file`](../library/09-ports-and-transcoders.md#call-with-input-file). It accepts only the arguments that R6RS defines.

Returns what `call-with-input-file` returns.

```scheme
(procedure? r6rs:call-with-input-file) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`call-with-input-file`](../library/09-ports-and-transcoders.md#call-with-input-file).

### `r6rs:call-with-output-file`

```scheme
(r6rs:call-with-output-file arg ...)
```

`r6rs:call-with-output-file` is the R6RS version of [`call-with-output-file`](../library/09-ports-and-transcoders.md#call-with-output-file). It accepts only the arguments that R6RS defines.

Returns what `call-with-output-file` returns.

```scheme
(procedure? r6rs:call-with-output-file) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`call-with-output-file`](../library/09-ports-and-transcoders.md#call-with-output-file).

### `r6rs:case`

```scheme
(r6rs:case expr clause ...)
```

`r6rs:case` is the R6RS version of [`case`](../language/03-expressions-and-control.md#case). It compares the key with `eqv?`, as R6RS specifies, whereas the extended `case` uses `equal?`, so a string or list key never matches a clause.

Returns the value of the clause chosen, as `case` does.

```scheme
(r6rs:case 2 [(2) 'two] [else 'other]) ; => two
(r6rs:case "a" [("a") 'yes] [else 'no]) ; => no
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`case`](../language/03-expressions-and-control.md#case).

### `r6rs:char-ci<=?`

```scheme
(r6rs:char-ci<=? arg ...)
```

`r6rs:char-ci<=?` is the R6RS version of [`char-ci<=?`](../library/05-characters-and-strings.md#char-ci-2). It needs at least two arguments, where the extended version accepts one.

Returns what `char-ci<=?` returns.

```scheme
(r6rs:char-ci<=? #\a #\B)            ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char-ci<=?`](../library/05-characters-and-strings.md#char-ci-2).

### `r6rs:char-ci<?`

```scheme
(r6rs:char-ci<? arg ...)
```

`r6rs:char-ci<?` is the R6RS version of [`char-ci<?`](../library/05-characters-and-strings.md#char-ci-1). It needs at least two arguments, where the extended version accepts one.

Returns what `char-ci<?` returns.

```scheme
(r6rs:char-ci<? #\a #\B)             ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char-ci<?`](../library/05-characters-and-strings.md#char-ci-1).

### `r6rs:char-ci=?`

```scheme
(r6rs:char-ci=? arg ...)
```

`r6rs:char-ci=?` is the R6RS version of [`char-ci=?`](../library/05-characters-and-strings.md#char-ci). It needs at least two arguments, where the extended version accepts one.

Returns what `char-ci=?` returns.

```scheme
(r6rs:char-ci=? #\a #\A)             ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char-ci=?`](../library/05-characters-and-strings.md#char-ci).

### `r6rs:char-ci>=?`

```scheme
(r6rs:char-ci>=? arg ...)
```

`r6rs:char-ci>=?` is the R6RS version of [`char-ci>=?`](../library/05-characters-and-strings.md#char-ci-4). It needs at least two arguments, where the extended version accepts one.

Returns what `char-ci>=?` returns.

```scheme
(r6rs:char-ci>=? #\b #\A)            ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char-ci>=?`](../library/05-characters-and-strings.md#char-ci-4).

### `r6rs:char-ci>?`

```scheme
(r6rs:char-ci>? arg ...)
```

`r6rs:char-ci>?` is the R6RS version of [`char-ci>?`](../library/05-characters-and-strings.md#char-ci-3). It needs at least two arguments, where the extended version accepts one.

Returns what `char-ci>?` returns.

```scheme
(r6rs:char-ci>? #\b #\A)             ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char-ci>?`](../library/05-characters-and-strings.md#char-ci-3).

### `r6rs:char<=?`

```scheme
(r6rs:char<=? arg ...)
```

`r6rs:char<=?` is the R6RS version of [`char<=?`](../library/05-characters-and-strings.md#char-3). It needs at least two arguments, where the extended version accepts one.

Returns what `char<=?` returns.

```scheme
(r6rs:char<=? #\a #\b)               ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char<=?`](../library/05-characters-and-strings.md#char-3).

### `r6rs:char<?`

```scheme
(r6rs:char<? arg ...)
```

`r6rs:char<?` is the R6RS version of [`char<?`](../library/05-characters-and-strings.md#char-2). It needs at least two arguments, where the extended version accepts one.

Returns what `char<?` returns.

```scheme
(r6rs:char<? #\a #\b)                ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char<?`](../library/05-characters-and-strings.md#char-2).

### `r6rs:char=?`

```scheme
(r6rs:char=? arg ...)
```

`r6rs:char=?` is the R6RS version of [`char=?`](../library/05-characters-and-strings.md#char-1). It needs at least two arguments, where the extended version accepts one.

Returns what `char=?` returns.

```scheme
(r6rs:char=? #\a #\a)                ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char=?`](../library/05-characters-and-strings.md#char-1).

### `r6rs:char>=?`

```scheme
(r6rs:char>=? arg ...)
```

`r6rs:char>=?` is the R6RS version of [`char>=?`](../library/05-characters-and-strings.md#char-5). It needs at least two arguments, where the extended version accepts one.

Returns what `char>=?` returns.

```scheme
(r6rs:char>=? #\b #\a)               ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char>=?`](../library/05-characters-and-strings.md#char-5).

### `r6rs:char>?`

```scheme
(r6rs:char>? arg ...)
```

`r6rs:char>?` is the R6RS version of [`char>?`](../library/05-characters-and-strings.md#char-4). It needs at least two arguments, where the extended version accepts one.

Returns what `char>?` returns.

```scheme
(r6rs:char>? #\b #\a)                ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`char>?`](../library/05-characters-and-strings.md#char-4).

### `r6rs:command-line`

```scheme
(r6rs:command-line arg ...)
```

`r6rs:command-line` is the R6RS version of [`command-line`](../library/11-files-and-the-system.md#command-line). It accepts only the arguments that R6RS defines.

Returns what `command-line` returns.

```scheme
(procedure? r6rs:command-line)       ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`command-line`](../library/11-files-and-the-system.md#command-line).

### `r6rs:current-error-port`

```scheme
(r6rs:current-error-port arg ...)
```

`r6rs:current-error-port` is the R6RS version of [`current-error-port`](../library/09-ports-and-transcoders.md#current-error-port). It accepts only the arguments that R6RS defines.

Returns what `current-error-port` returns.

```scheme
(textual-port? (r6rs:current-error-port)) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`current-error-port`](../library/09-ports-and-transcoders.md#current-error-port).

### `r6rs:current-input-port`

```scheme
(r6rs:current-input-port arg ...)
```

`r6rs:current-input-port` is the R6RS version of [`current-input-port`](../library/09-ports-and-transcoders.md#current-input-port). It accepts only the arguments that R6RS defines.

Returns what `current-input-port` returns.

```scheme
(textual-port? (r6rs:current-input-port)) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`current-input-port`](../library/09-ports-and-transcoders.md#current-input-port).

### `r6rs:current-output-port`

```scheme
(r6rs:current-output-port arg ...)
```

`r6rs:current-output-port` is the R6RS version of [`current-output-port`](../library/09-ports-and-transcoders.md#current-output-port). It accepts only the arguments that R6RS defines.

Returns what `current-output-port` returns.

```scheme
(textual-port? (r6rs:current-output-port)) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`current-output-port`](../library/09-ports-and-transcoders.md#current-output-port).

### `r6rs:delete-file`

```scheme
(r6rs:delete-file arg ...)
```

`r6rs:delete-file` is the R6RS version of [`delete-file`](../library/11-files-and-the-system.md#delete-file). It raises an `&i/o-filename` condition when the file cannot be deleted, where the extended version returns `#f`.

Returns what `delete-file` returns.

```scheme
(procedure? r6rs:delete-file)        ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`delete-file`](../library/11-files-and-the-system.md#delete-file).

### `r6rs:dynamic-wind`

```scheme
(r6rs:dynamic-wind arg ...)
```

`r6rs:dynamic-wind` is the R6RS version of [`dynamic-wind`](../language/05-procedures-and-continuations.md#dynamic-wind). It takes exactly three procedures, without the extended version's optional first argument.

Returns what `dynamic-wind` returns.

```scheme
(r6rs:dynamic-wind (lambda () #f) (lambda () 'body) (lambda () #f)) ; => body
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`dynamic-wind`](../language/05-procedures-and-continuations.md#dynamic-wind).

### `r6rs:eval`

```scheme
(r6rs:eval arg ...)
```

`r6rs:eval` is the R6RS version of [`eval`](../language/11-evaluation-and-environments.md#eval). It needs both the expression and the environment, where the extended version makes the environment optional.

Returns what `eval` returns.

```scheme
(r6rs:eval '(+ 1 2) (environment '(rnrs))) ; => 3
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`eval`](../language/11-evaluation-and-environments.md#eval).

### `r6rs:exit`

```scheme
(r6rs:exit arg ...)
```

`r6rs:exit` is the R6RS version of [`exit`](../library/11-files-and-the-system.md#exit). It takes at most one argument, the exit status. In `!Scheme` it ends the evaluation, not the engine, as `exit` does.

Returns what `exit` returns.

```scheme
(procedure? r6rs:exit)               ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`exit`](../library/11-files-and-the-system.md#exit).

### `r6rs:file-exists?`

```scheme
(r6rs:file-exists? arg ...)
```

`r6rs:file-exists?` is the R6RS version of [`file-exists?`](../library/11-files-and-the-system.md#file-exists). It takes only the path, without the extended version's second argument.

Returns what `file-exists?` returns.

```scheme
(r6rs:file-exists? "/")              ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`file-exists?`](../library/11-files-and-the-system.md#file-exists).

### `r6rs:flush-output-port`

```scheme
(r6rs:flush-output-port arg ...)
```

`r6rs:flush-output-port` is the R6RS version of [`flush-output-port`](../library/09-ports-and-transcoders.md#flush-output-port). It accepts only the arguments that R6RS defines.

Returns what `flush-output-port` returns.

```scheme
(procedure? r6rs:flush-output-port)  ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`flush-output-port`](../library/09-ports-and-transcoders.md#flush-output-port).

### `r6rs:fx*`

```scheme
(r6rs:fx* arg ...)
```

`r6rs:fx*` is the R6RS version of [`fx*`](../library/02-fixnums-and-flonums.md#fx-11). It takes exactly two arguments, where the extended version takes any number.

Returns what `fx*` returns.

```scheme
(r6rs:fx* 6 7)                       ; => 42
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`fx*`](../library/02-fixnums-and-flonums.md#fx-11).

### `r6rs:fx+`

```scheme
(r6rs:fx+ arg ...)
```

`r6rs:fx+` is the R6RS version of [`fx+`](../library/02-fixnums-and-flonums.md#fx-10). It takes exactly two arguments, where the extended version takes any number.

Returns what `fx+` returns.

```scheme
(r6rs:fx+ 1 2)                       ; => 3
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`fx+`](../library/02-fixnums-and-flonums.md#fx-10).

### `r6rs:fx-`

```scheme
(r6rs:fx- arg ...)
```

`r6rs:fx-` is the R6RS version of [`fx-`](../library/02-fixnums-and-flonums.md#fx-). It takes one or two arguments, where the extended version takes any number.

Returns what `fx-` returns.

```scheme
(r6rs:fx- 5)                         ; => -5
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`fx-`](../library/02-fixnums-and-flonums.md#fx-).

### `r6rs:hashtable-entries`

```scheme
(r6rs:hashtable-entries arg ...)
```

`r6rs:hashtable-entries` is the R6RS version of [`hashtable-entries`](../library/08-boxes-hashtables-and-enumerations.md#hashtable-entries). It takes only the hashtable, without the extended version's size argument. It returns two values.

Returns what `hashtable-entries` returns.

```scheme
(let-values ([(keys vals) (r6rs:hashtable-entries (make-eq-hashtable))])
  (list keys vals))                   ; => (#() #())
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`hashtable-entries`](../library/08-boxes-hashtables-and-enumerations.md#hashtable-entries).

### `r6rs:hashtable-keys`

```scheme
(r6rs:hashtable-keys arg ...)
```

`r6rs:hashtable-keys` is the R6RS version of [`hashtable-keys`](../library/08-boxes-hashtables-and-enumerations.md#hashtable-keys). It takes only the hashtable, without the extended version's size argument.

Returns what `hashtable-keys` returns.

```scheme
(r6rs:hashtable-keys (make-eq-hashtable)) ; => #()
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`hashtable-keys`](../library/08-boxes-hashtables-and-enumerations.md#hashtable-keys).

### `r6rs:make-record-type-descriptor`

```scheme
(r6rs:make-record-type-descriptor arg ...)
```

`r6rs:make-record-type-descriptor` is the R6RS version of [`make-record-type-descriptor`](../language/07-records.md#make-record-type-descriptor). It accepts only the arguments that R6RS defines.

Returns what `make-record-type-descriptor` returns.

```scheme
(record-type-descriptor? (r6rs:make-record-type-descriptor 'pt #f #f #f #f '#((mutable x)))) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`make-record-type-descriptor`](../language/07-records.md#make-record-type-descriptor).

### `r6rs:number->string`

```scheme
(r6rs:number->string arg ...)
```

`r6rs:number->string` is the R6RS version of [`number->string`](../library/01-numbers.md#number-string). It allows the optional precision argument only with radix 10.

Returns what `number->string` returns.

```scheme
(r6rs:number->string 255 16)         ; => "FF"
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`number->string`](../library/01-numbers.md#number-string).

### `r6rs:open-input-file`

```scheme
(r6rs:open-input-file arg ...)
```

`r6rs:open-input-file` is the R6RS version of [`open-input-file`](../library/09-ports-and-transcoders.md#open-input-file). It accepts only the arguments that R6RS defines.

Returns what `open-input-file` returns.

```scheme
(procedure? r6rs:open-input-file)    ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`open-input-file`](../library/09-ports-and-transcoders.md#open-input-file).

### `r6rs:open-output-file`

```scheme
(r6rs:open-output-file arg ...)
```

`r6rs:open-output-file` is the R6RS version of [`open-output-file`](../library/09-ports-and-transcoders.md#open-output-file). It accepts only the arguments that R6RS defines.

Returns what `open-output-file` returns.

```scheme
(procedure? r6rs:open-output-file)   ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`open-output-file`](../library/09-ports-and-transcoders.md#open-output-file).

### `r6rs:record-constructor`

```scheme
(r6rs:record-constructor arg ...)
```

`r6rs:record-constructor` is the R6RS version of [`record-constructor`](../language/07-records.md#record-constructor). It takes only a record-constructor descriptor, not a record-type descriptor.

Returns what `record-constructor` returns.

```scheme
((r6rs:record-constructor (make-record-constructor-descriptor (make-record-type-descriptor 'pt #f #f #f #f '#((mutable x))) #f #f)) 1)
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`record-constructor`](../language/07-records.md#record-constructor).

### `r6rs:record?`

```scheme
(r6rs:record? arg ...)
```

`r6rs:record?` is the R6RS version of [`record?`](../language/07-records.md#record). It takes exactly one argument, where the extended version also takes a record-type descriptor.

Returns what `record?` returns.

```scheme
(r6rs:record? 5)                     ; => #f
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`record?`](../language/07-records.md#record).

### `r6rs:standard-error-port`

```scheme
(r6rs:standard-error-port arg ...)
```

`r6rs:standard-error-port` is the R6RS version of [`standard-error-port`](../library/09-ports-and-transcoders.md#standard-error-port). It accepts only the arguments that R6RS defines.

Returns what `standard-error-port` returns.

```scheme
(binary-port? (r6rs:standard-error-port)) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`standard-error-port`](../library/09-ports-and-transcoders.md#standard-error-port).

### `r6rs:standard-input-port`

```scheme
(r6rs:standard-input-port arg ...)
```

`r6rs:standard-input-port` is the R6RS version of [`standard-input-port`](../library/09-ports-and-transcoders.md#standard-input-port). It accepts only the arguments that R6RS defines.

Returns what `standard-input-port` returns.

```scheme
(binary-port? (r6rs:standard-input-port)) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`standard-input-port`](../library/09-ports-and-transcoders.md#standard-input-port).

### `r6rs:standard-output-port`

```scheme
(r6rs:standard-output-port arg ...)
```

`r6rs:standard-output-port` is the R6RS version of [`standard-output-port`](../library/09-ports-and-transcoders.md#standard-output-port). It accepts only the arguments that R6RS defines.

Returns what `standard-output-port` returns.

```scheme
(binary-port? (r6rs:standard-output-port)) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`standard-output-port`](../library/09-ports-and-transcoders.md#standard-output-port).

### `r6rs:string->number`

```scheme
(r6rs:string->number arg ...)
```

`r6rs:string->number` is the R6RS version of [`string->number`](../library/01-numbers.md#string-number). It accepts only the arguments that R6RS defines.

Returns what `string->number` returns.

```scheme
(r6rs:string->number "ff" 16)        ; => 255
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string->number`](../library/01-numbers.md#string-number).

### `r6rs:string-ci<=?`

```scheme
(r6rs:string-ci<=? arg ...)
```

`r6rs:string-ci<=?` is the R6RS version of [`string-ci<=?`](../library/05-characters-and-strings.md#string-ci-2). It needs at least two arguments, where the extended version accepts one.

Returns what `string-ci<=?` returns.

```scheme
(r6rs:string-ci<=? "a" "B")          ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string-ci<=?`](../library/05-characters-and-strings.md#string-ci-2).

### `r6rs:string-ci<?`

```scheme
(r6rs:string-ci<? arg ...)
```

`r6rs:string-ci<?` is the R6RS version of [`string-ci<?`](../library/05-characters-and-strings.md#string-ci-1). It needs at least two arguments, where the extended version accepts one.

Returns what `string-ci<?` returns.

```scheme
(r6rs:string-ci<? "a" "B")           ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string-ci<?`](../library/05-characters-and-strings.md#string-ci-1).

### `r6rs:string-ci=?`

```scheme
(r6rs:string-ci=? arg ...)
```

`r6rs:string-ci=?` is the R6RS version of [`string-ci=?`](../library/05-characters-and-strings.md#string-ci). It needs at least two arguments, where the extended version accepts one.

Returns what `string-ci=?` returns.

```scheme
(r6rs:string-ci=? "ab" "AB")         ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string-ci=?`](../library/05-characters-and-strings.md#string-ci).

### `r6rs:string-ci>=?`

```scheme
(r6rs:string-ci>=? arg ...)
```

`r6rs:string-ci>=?` is the R6RS version of [`string-ci>=?`](../library/05-characters-and-strings.md#string-ci-4). It needs at least two arguments, where the extended version accepts one.

Returns what `string-ci>=?` returns.

```scheme
(r6rs:string-ci>=? "b" "A")          ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string-ci>=?`](../library/05-characters-and-strings.md#string-ci-4).

### `r6rs:string-ci>?`

```scheme
(r6rs:string-ci>? arg ...)
```

`r6rs:string-ci>?` is the R6RS version of [`string-ci>?`](../library/05-characters-and-strings.md#string-ci-3). It needs at least two arguments, where the extended version accepts one.

Returns what `string-ci>?` returns.

```scheme
(r6rs:string-ci>? "b" "A")           ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string-ci>?`](../library/05-characters-and-strings.md#string-ci-3).

### `r6rs:string<=?`

```scheme
(r6rs:string<=? arg ...)
```

`r6rs:string<=?` is the R6RS version of [`string<=?`](../library/05-characters-and-strings.md#string-4). It needs at least two arguments, where the extended version accepts one.

Returns what `string<=?` returns.

```scheme
(r6rs:string<=? "a" "b")             ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string<=?`](../library/05-characters-and-strings.md#string-4).

### `r6rs:string<?`

```scheme
(r6rs:string<? arg ...)
```

`r6rs:string<?` is the R6RS version of [`string<?`](../library/05-characters-and-strings.md#string-3). It needs at least two arguments, where the extended version accepts one.

Returns what `string<?` returns.

```scheme
(r6rs:string<? "a" "b")              ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string<?`](../library/05-characters-and-strings.md#string-3).

### `r6rs:string=?`

```scheme
(r6rs:string=? arg ...)
```

`r6rs:string=?` is the R6RS version of [`string=?`](../library/05-characters-and-strings.md#string-2). It needs at least two arguments, where the extended version accepts one.

Returns what `string=?` returns.

```scheme
(r6rs:string=? "a" "a")              ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string=?`](../library/05-characters-and-strings.md#string-2).

### `r6rs:string>=?`

```scheme
(r6rs:string>=? arg ...)
```

`r6rs:string>=?` is the R6RS version of [`string>=?`](../library/05-characters-and-strings.md#string-6). It needs at least two arguments, where the extended version accepts one.

Returns what `string>=?` returns.

```scheme
(r6rs:string>=? "b" "a")             ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string>=?`](../library/05-characters-and-strings.md#string-6).

### `r6rs:string>?`

```scheme
(r6rs:string>? arg ...)
```

`r6rs:string>?` is the R6RS version of [`string>?`](../library/05-characters-and-strings.md#string-5). It needs at least two arguments, where the extended version accepts one.

Returns what `string>?` returns.

```scheme
(r6rs:string>? "b" "a")              ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`string>?`](../library/05-characters-and-strings.md#string-5).

### `r6rs:syntax-rules`

```scheme
(r6rs:syntax-rules (literal ...) rule ...)
```

`r6rs:syntax-rules` is the R6RS version of [`syntax-rules`](../language/06-macros.md#syntax-rules). It accepts only the arguments that R6RS defines.

Returns a transformer, as `syntax-rules` does.

```scheme
(let-syntax ([swap! (r6rs:syntax-rules () [(_ a b) (let ([t a]) (set! a b) (set! b t))])]) (let ([x 1] [y 2]) (swap! x y) (list x y))) ; => (2 1)
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`syntax-rules`](../language/06-macros.md#syntax-rules).

### `r6rs:utf-16-codec`

```scheme
(r6rs:utf-16-codec arg ...)
```

`r6rs:utf-16-codec` is the R6RS version of [`utf-16-codec`](../library/09-ports-and-transcoders.md#utf-16-codec). It takes no arguments, where the extended version also takes an endianness.

Returns what `utf-16-codec` returns.

```scheme
(transcoder? (make-transcoder (r6rs:utf-16-codec)))   ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`utf-16-codec`](../library/09-ports-and-transcoders.md#utf-16-codec).

### `r6rs:with-input-from-file`

```scheme
(r6rs:with-input-from-file arg ...)
```

`r6rs:with-input-from-file` is the R6RS version of [`with-input-from-file`](../library/09-ports-and-transcoders.md#with-input-from-file). It accepts only the arguments that R6RS defines.

Returns what `with-input-from-file` returns.

```scheme
(procedure? r6rs:with-input-from-file) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`with-input-from-file`](../library/09-ports-and-transcoders.md#with-input-from-file).

### `r6rs:with-output-to-file`

```scheme
(r6rs:with-output-to-file arg ...)
```

`r6rs:with-output-to-file` is the R6RS version of [`with-output-to-file`](../library/09-ports-and-transcoders.md#with-output-to-file). It accepts only the arguments that R6RS defines.

Returns what `with-output-to-file` returns.

```scheme
(procedure? r6rs:with-output-to-file) ; => #t
```

Errors: A call with more or fewer arguments than R6RS allows raises `incorrect argument count in call`. Other errors are those of the extended version.

See also: [`with-output-to-file`](../library/09-ports-and-transcoders.md#with-output-to-file).

# Debugging and profiling

This chapter describes the tools for finding out what a program does: tracing calls, inspecting objects, finding names, profiling which code runs most, and measuring the cost of parts of a program. Chez Scheme's interactive debugger and inspector read commands from the console, which has no input in the IDE. Use them in a terminal run of the engine, or use the programmatic forms such as [`inspect/object`](#inspectobject).

## Tracing

### `trace`

```scheme
(trace variable ...)
```

`trace` traces the procedures bound to the top-level variables, so that each call and return is printed. With no variables it returns the list of those being traced. A procedure called by its own name from inside, after `trace`, is traced too.

Returns a list of the variables.

```scheme
(define (add a b) (+ a b))
(trace add)
(add 1 2)                            ; prints |(add 1 2) then |3
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`untrace`](#untrace), [`trace-lambda`](#trace-lambda).

### `untrace`

```scheme
(untrace variable ...)
```

`untrace` stops tracing the given variables, or every traced variable when none are given.

Returns a list of the variables.

```scheme
(untrace add)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`trace`](#trace).

### `trace-lambda`

```scheme
(trace-lambda name formals body1 body2 ...)
```

`trace-lambda` creates a procedure as `lambda` does, but one that prints each call with its arguments and each return with its value. Nested calls are indented with `|`. `name` labels the output.

Returns a procedure.

```scheme
(define fact (trace-lambda fact (n) (if (= n 0) 1 (* n (fact (- n 1))))))
(fact 2)
; |(fact 2)
; | (fact 1)
; | |(fact 0)
; | |1
; | 1
; |2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`trace`](#trace), [`trace-define`](#trace-define), [`trace-let`](#trace-let).

### `trace-case-lambda`

```scheme
(trace-case-lambda name (formals body ...) ...)
```

`trace-case-lambda` creates a procedure like `case-lambda` that prints its calls and returns.

Returns a procedure.

```scheme
(define f (trace-case-lambda f [(x) x] [(x y) (+ x y)]))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`trace-lambda`](#trace-lambda).

### `trace-define`

```scheme
(trace-define (name . formals) body1 body2 ...)
(trace-define name expression)
```

`trace-define` defines a procedure as `define` does, but the procedure is traced like one created by `trace-lambda`.

Returns an unspecified value.

```scheme
(trace-define (square x) (* x x))
(square 3)                           ; prints |(square 3) then |9
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`trace-lambda`](#trace-lambda), [`trace`](#trace).

### `trace-define-syntax`

```scheme
(trace-define-syntax keyword transformer)
```

`trace-define-syntax` defines a macro as `define-syntax` does, but prints each use and its expansion.

Returns an unspecified value.

```scheme
(trace-define-syntax twice (syntax-rules () [(_ e) (begin e e)]))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-syntax`](../language/06-macros.md#define-syntax).

### `trace-let`

```scheme
(trace-let name ((variable init) ...) body1 body2 ...)
```

`trace-let` is a named `let` whose loop procedure is traced.

Returns the value of the body.

```scheme
(trace-let loop ([i 0]) (if (< i 2) (loop (+ i 1)) i))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`trace-lambda`](#trace-lambda), [`let`](../language/04-binding.md#let).

### `trace-do`

```scheme
(trace-do ((variable init step) ...) (test expression ...) command ...)
```

`trace-do` is a `do` loop that prints the variables on each pass.

Returns the value of the result expressions.

```scheme
(trace-do ([i 0 (+ i 1)]) ((= i 2) 'done))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`do`](../language/03-expressions-and-control.md#do).

### `trace-output-port`

```scheme
(trace-output-port)
(trace-output-port port)
```

`trace-output-port` is a parameter that holds the port to which traces are written. By default it is the console output port, which in the IDE is the REPL.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(trace-output-port)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`trace`](#trace).

### `trace-print`

```scheme
(trace-print)
(trace-print procedure)
```

`trace-print` is a parameter that holds the procedure used to print the arguments and values in a trace. The default is `pretty-print`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (trace-print) pretty-print)     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`trace`](#trace).

## Inspecting

### `inspect`

```scheme
(inspect obj)
```

`inspect` starts Chez Scheme's interactive inspector on `obj`, which reads commands from the console to look inside objects, procedures and continuations. In the `!Scheme` IDE the console has no input, so use `inspect/object` there.

Returns an unspecified value.

```scheme
(inspect car)                        ; in a terminal run
```

See also: [`inspect/object`](#inspectobject), [`debug`](../language/09-errors-and-conditions.md#debug).

### `inspect/object`

```scheme
(inspect/object obj)
```

`inspect/object` returns an inspector object for `obj`, which is a procedure that answers messages about it, such as `type`, `length`, `ref` and `print`. It is the programmatic form of the inspector.

Returns an inspector object.

```scheme
((inspect/object '(1 2)) 'type)      ; => pair
(((inspect/object '(1 2)) 'car) 'value)   ; => 1
```

See also: [`inspect`](#inspect).

### `apropos`

```scheme
(apropos string)
(apropos string env)
```

`apropos` prints the names bound in the interaction environment, or in `env`, that contain `string`, with the libraries that provide them.

Returns an unspecified value.

```scheme
(apropos "hashtable-ref")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`apropos-list`](#apropos-list).

### `apropos-list`

```scheme
(apropos-list string)
(apropos-list string env)
```

`apropos-list` returns, as a list, the names that `apropos` would print. It is a quick way to find a procedure's exact name at the REPL.

Returns a list.

```scheme
(apropos-list "string-up")           ; => (string-upcase ...)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`apropos`](#apropos), [`environment-symbols`](../language/11-evaluation-and-environments.md#environment-symbols).

## Profiling

### `compile-profile`

```scheme
(compile-profile)
(compile-profile obj)
```

`compile-profile` is a parameter. When it is `source` or `#t`, code compiled afterwards counts how many times each source expression runs. When it is `block`, the code counts basic blocks. The counts are read with `profile-dump-html` and the other profile procedures.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([compile-profile 'source]) (load "/tmp/hanoi.ss"))
(profile-dump-html "/tmp/profile/")
```

See also: [`profile-dump-html`](#profile-dump-html), [`profile-clear`](#profile-clear).

### `profile`

```scheme
(profile source-object)
```

`profile` is a form that counts how many times it is evaluated, under the source object `source-object`. The compiler adds these forms itself when `compile-profile` is set, so programs seldom write them.

Returns an unspecified value.

```scheme
; inserted by the compiler under (compile-profile 'source)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`compile-profile`](#compile-profile).

### `profile-clear`

```scheme
(profile-clear)
```

`profile-clear` sets every profile count to zero.

Returns an unspecified value.

```scheme
(profile-clear)
```

See also: [`compile-profile`](#compile-profile), [`profile-dump`](#profile-dump).

### `profile-dump`

```scheme
(profile-dump)
```

`profile-dump` returns the profile counts as a list of pairs, each a source object and its count.

Returns a list.

```scheme
(length (profile-dump))
```

See also: [`profile-dump-list`](#profile-dump-list), [`profile-dump-html`](#profile-dump-html).

### `profile-dump-list`

```scheme
(profile-dump-list)
(profile-dump-list warn?)
(profile-dump-list warn? dump)
```

`profile-dump-list` returns the profile counts as a list of entries, each with the count, the file name, the character positions and the line and column of a source expression.

Returns a list.

```scheme
(profile-dump-list)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`profile-dump`](#profile-dump).

### `profile-dump-html`

```scheme
(profile-dump-html)
(profile-dump-html prefix)
(profile-dump-html prefix dump)
```

`profile-dump-html` writes HTML pages that show each source file with its expressions coloured by how often they ran, and an index page `profile.html`. `prefix` is added in front of the file names, so a directory name must end with `/`.

Returns an unspecified value.

```scheme
(profile-dump-html "/tmp/profile/")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-profile`](#compile-profile), [`profile-palette`](#profile-palette).

### `profile-dump-data`

```scheme
(profile-dump-data path)
(profile-dump-data path dump)
```

`profile-dump-data` writes the profile counts to a file, for `profile-load-data` to read later.

Returns an unspecified value.

```scheme
(profile-dump-data "/tmp/run1.pdata")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`profile-load-data`](#profile-load-data).

### `profile-load-data`

```scheme
(profile-load-data path ...)
```

`profile-load-data` reads profile counts saved with `profile-dump-data`. The compiler then uses them to arrange code so that the common paths are fastest.

Returns an unspecified value.

```scheme
(profile-load-data "/tmp/run1.pdata")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`profile-query-weight`](#profile-query-weight).

### `profile-query-weight`

```scheme
(profile-query-weight obj)
```

`profile-query-weight` returns the weight that the loaded profile data gives a source object, from 0.0 to 1.0, or `#f` when there is none.

Returns a flonum, or `#f`.

```scheme
(profile-query-weight src)
```

See also: [`profile-load-data`](#profile-load-data).

### `profile-clear-database`

```scheme
(profile-clear-database)
```

`profile-clear-database` discards the profile data loaded with `profile-load-data`.

Returns an unspecified value.

```scheme
(profile-clear-database)
```

See also: [`profile-load-data`](#profile-load-data).

### `profile-release-counters`

```scheme
(profile-release-counters)
```

`profile-release-counters` frees the counters of code that has been collected.

Returns an unspecified value.

```scheme
(profile-release-counters)
```

See also: [`profile-clear`](#profile-clear).

### `profile-palette`

```scheme
(profile-palette)
(profile-palette vector)
```

`profile-palette` is a parameter that holds a vector of pairs of a background and a foreground colour, ordered from the least to the most often run, which `profile-dump-html` uses.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(vector-length (profile-palette))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`profile-dump-html`](#profile-dump-html).

### `profile-line-number-color`

```scheme
(profile-line-number-color)
(profile-line-number-color string)
```

`profile-line-number-color` is a parameter that holds the colour of the line numbers in the HTML that `profile-dump-html` writes, or `#f` for none.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(profile-line-number-color)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`profile-dump-html`](#profile-dump-html).

### `with-profile-tracker`

```scheme
(with-profile-tracker thunk)
(with-profile-tracker preserve? thunk)
```

`with-profile-tracker` calls `thunk` and returns, as its first value, the profile counts of what ran during the call alone, followed by the thunk's values.

Returns the counts, then the thunk's values.

```scheme
(with-profile-tracker (lambda () (load "/tmp/hanoi.ss")))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`profile-dump`](#profile-dump).

### `generate-profile-forms`

```scheme
(generate-profile-forms)
(generate-profile-forms obj)
```

`generate-profile-forms` is a parameter. When it is true (the default), the compiler adds profile counters to code compiled while `compile-profile` is set.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-profile-forms)
```

See also: [`compile-profile`](#compile-profile).

### `generate-covin-files`

```scheme
(generate-covin-files)
(generate-covin-files obj)
```

`generate-covin-files` is a parameter. When it is true, compiling a file also writes a coverage file, with the extension `.covin`, which lists the source positions that profiling can count.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-covin-files)               ; => #f
```

See also: [`compile-profile`](#compile-profile).

## Cost centres

### `make-cost-center`

```scheme
(make-cost-center)
(make-cost-center name)
```

`make-cost-center` creates a cost centre, which is a counter of the time, allocation and instructions spent in code run under `with-cost-center`. Allocation and instruction counts need code compiled with `generate-allocation-counts` and `generate-instruction-counts`.

Returns a cost centre.

```scheme
(define cc (make-cost-center 'sort))
(with-cost-center cc (lambda () (sort < (map (lambda (i) (random 1000)) (iota 10000)))))
(cost-center-time cc)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-cost-center`](#with-cost-center), [`cost-center-time`](#cost-center-time).

### `cost-center?`

```scheme
(cost-center? obj)
```

`cost-center?` returns `#t` when `obj` is a cost centre.

Returns `#t` or `#f`.

```scheme
(cost-center? (make-cost-center))    ; => #t
```

See also: [`make-cost-center`](#make-cost-center).

### `cost-center-name`

```scheme
(cost-center-name cc)
```

`cost-center-name` returns the name of a cost centre, or `#f`.

Returns a symbol, or `#f`.

```scheme
(cost-center-name (make-cost-center 'x))   ; => x
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-cost-center`](#make-cost-center).

### `with-cost-center`

```scheme
(with-cost-center cc thunk)
(with-cost-center timed? cc thunk)
```

`with-cost-center` calls `thunk` and adds its costs to the cost centre `cc`. When `timed?` is false, time is not measured.

Returns the values of the thunk.

```scheme
(with-cost-center cc (lambda () (iota 1000)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-cost-center`](#make-cost-center).

### `cost-center-time`

```scheme
(cost-center-time cc)
```

`cost-center-time` returns the time spent under a cost centre, as a time object.

Returns a time object.

```scheme
(time-nanosecond (cost-center-time cc))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cost-center-allocation-count`](#cost-center-allocation-count).

### `cost-center-allocation-count`

```scheme
(cost-center-allocation-count cc)
```

`cost-center-allocation-count` returns the number of bytes allocated under a cost centre.

Returns a number.

```scheme
(cost-center-allocation-count cc)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`generate-allocation-counts`](#generate-allocation-counts).

### `cost-center-instruction-count`

```scheme
(cost-center-instruction-count cc)
```

`cost-center-instruction-count` returns the number of instructions run under a cost centre.

Returns a number.

```scheme
(cost-center-instruction-count cc)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`generate-instruction-counts`](#generate-instruction-counts).

### `reset-cost-center!`

```scheme
(reset-cost-center! cc)
```

`reset-cost-center!` sets a cost centre's counts back to zero.

Returns an unspecified value.

```scheme
(reset-cost-center! cc)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-cost-center`](#make-cost-center).

### `generate-allocation-counts`

```scheme
(generate-allocation-counts)
(generate-allocation-counts obj)
```

`generate-allocation-counts` is a parameter. When it is true, compiled code counts the objects it allocates, for cost centres.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-allocation-counts)         ; => #f
```

See also: [`with-cost-center`](#with-cost-center).

### `generate-instruction-counts`

```scheme
(generate-instruction-counts)
(generate-instruction-counts obj)
```

`generate-instruction-counts` is a parameter. When it is true, compiled code counts the instructions it runs, for cost centres.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-instruction-counts)        ; => #f
```

See also: [`with-cost-center`](#with-cost-center).

## Chez Scheme's own REPL

Chez Scheme's own REPL is called the café, and its read-evaluate-print cycle is called the waiter. The `!Scheme` IDE and the engine's terminal REPL belong to the engine and do not use the café, but a program can start one.

### `new-cafe`

```scheme
(new-cafe)
(new-cafe eval-procedure)
```

`new-cafe` starts a new level of Chez Scheme's own REPL, called a café, which reads from the console, evaluates and prints until the end of input. In the `!Scheme` IDE the console has no input, so the café ends immediately. The IDE's REPL belongs to the engine and is not a café.

Returns the values given to `exit` in the café.

```scheme
; in a terminal run of the engine:
(new-cafe)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`waiter-prompt-string`](#waiter-prompt-string), [`transcript-cafe`](#transcript-cafe).

### `waiter-prompt-string`

```scheme
(waiter-prompt-string)
(waiter-prompt-string string)
```

`waiter-prompt-string` is a parameter that holds the prompt of Chez Scheme's café, which is `">"` by default. The engine's terminal REPL prints its own prompt, `> `, and the IDE's REPL shows `> ` too, so this affects only `new-cafe`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(waiter-prompt-string)               ; => ">"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`new-cafe`](#new-cafe).

### `waiter-prompt-and-read`

```scheme
(waiter-prompt-and-read)
(waiter-prompt-and-read procedure)
```

`waiter-prompt-and-read` is a parameter that holds the procedure the café calls to print its prompt and read the next form. It receives the café's nesting level.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (waiter-prompt-and-read) default-prompt-and-read)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`default-prompt-and-read`](#default-prompt-and-read).

### `default-prompt-and-read`

```scheme
(default-prompt-and-read level)
```

`default-prompt-and-read` prints the café's prompt, once for each nesting level, and reads a form from the console.

Returns the form read.

```scheme
(default-prompt-and-read 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`waiter-prompt-and-read`](#waiter-prompt-and-read).

### `waiter-write`

```scheme
(waiter-write)
(waiter-write procedure)
```

`waiter-write` is a parameter that holds the procedure the café uses to print each value.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (waiter-write))          ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`new-cafe`](#new-cafe).

### `transcript-on`

```scheme
(transcript-on path)
```

`transcript-on` starts copying everything read from and written to the console into the file at `path`.

Returns an unspecified value.

```scheme
(transcript-on "/tmp/session.txt")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`transcript-off`](#transcript-off), [`transcript-cafe`](#transcript-cafe).

### `transcript-off`

```scheme
(transcript-off)
```

`transcript-off` stops the copying that `transcript-on` started.

Returns an unspecified value.

```scheme
(transcript-off)
```

See also: [`transcript-on`](#transcript-on).

### `transcript-cafe`

```scheme
(transcript-cafe path)
```

`transcript-cafe` starts a new café whose session is copied to the file at `path`.

Returns the values of the café.

```scheme
(transcript-cafe "/tmp/session.txt")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`new-cafe`](#new-cafe), [`transcript-on`](#transcript-on).

## Virtual registers

### `virtual-register`

```scheme
(virtual-register index)
```

`virtual-register` returns the value of a virtual register, which is one of a small set of fast global locations that each thread has separately. `index` is at least 0 and less than `(virtual-register-count)`.

Returns an object.

```scheme
(set-virtual-register! 0 'state)
(virtual-register 0)                 ; => state
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-virtual-register!`](#set-virtual-register), [`virtual-register-count`](#virtual-register-count).

### `set-virtual-register!`

```scheme
(set-virtual-register! index obj)
```

`set-virtual-register!` stores `obj` in a virtual register.

Returns an unspecified value.

```scheme
(set-virtual-register! 1 42)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`virtual-register`](#virtual-register).

### `virtual-register-count`

```scheme
(virtual-register-count)
```

`virtual-register-count` returns the number of virtual registers, 16.

Returns a non-negative exact integer.

```scheme
(virtual-register-count)             ; => 16
```

See also: [`virtual-register`](#virtual-register).

## Errors from C

### `current-errno-source`

```scheme
(current-errno-source)
(current-errno-source obj)
```

`current-errno-source` is a parameter that holds where the C library's `errno` is taken from after a foreign call. It is meant for foreign code that reports errors through `errno`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(current-errno-source)
```

See also: [`foreign-procedure`](19-foreign-interface.md#foreign-procedure).

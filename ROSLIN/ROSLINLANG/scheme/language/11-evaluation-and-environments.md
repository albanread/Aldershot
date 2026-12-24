# Evaluation and environments

An environment maps identifiers to their bindings. Programs can evaluate data as code, in an environment of their choice, and can inspect and change the top level. This chapter describes `eval` and the environments, loading files, and the settings that change how forms are read and expanded. Compiling files is in [Compiling](../library/16-compiling.md).

## How the engine evaluates

The `!Scheme` engine evaluates every form with [`eval`](#eval) in the [`interaction-environment`](#interaction-environment), which is a mutable copy of the whole Chez Scheme language to which `init.ss` and your definitions add. Each evaluation reads its forms one at a time from a string port, so a form is read only after the previous one has run. A `define-syntax` early in a buffer is therefore available to the forms after it.

The default evaluator is [`compile`](#compile), which compiles each form to machine code before running it. Simple forms are interpreted instead, when [`compile-interpret-simple`](#compile-interpret-simple) is true.

## Evaluating

### `eval`

```scheme
(eval obj)
(eval obj env)
```

`eval` evaluates the datum `obj` as an expression in the environment `env`, by default the interaction environment, and returns its values. The `!Scheme` engine evaluates every form you run with `eval` in the interaction environment.

Returns the values of the expression.

```scheme
(eval '(* 6 7))                      ; => 42
(eval '(let ([x 1]) (+ x 1)) (environment '(rnrs)))   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`environment`](#environment), [`interaction-environment`](#interaction-environment), [`current-eval`](#current-eval).

### `compile`

```scheme
(compile obj)
(compile obj env)
```

`compile` compiles the expression `obj` to machine code and runs it, returning its values. It is the default evaluator.

Returns the values of the expression.

```scheme
(compile '(+ 1 2))                   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`interpret`](#interpret), [`eval`](#eval).

### `interpret`

```scheme
(interpret obj)
(interpret obj env)
```

`interpret` evaluates `obj` with Chez Scheme's interpreter, which starts faster than the compiler but runs code more slowly.

Returns the values of the expression.

```scheme
(interpret '(+ 1 2))                 ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile`](#compile), [`current-eval`](#current-eval).

### `current-eval`

```scheme
(current-eval)
(current-eval procedure)
```

`current-eval` is a parameter whose value is the procedure that `eval` and the REPL use to evaluate. The default compiles each expression before running it. Setting it to `interpret` runs code without compiling.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (current-eval) compile)         ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile`](#compile), [`interpret`](#interpret).

### `compile-interpret-simple`

```scheme
(compile-interpret-simple)
(compile-interpret-simple obj)
```

`compile-interpret-simple` is a parameter. When it is true (the default), `compile` interprets an expression that is simple enough that compiling it would take longer than running it.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compile-interpret-simple)           ; => #t
```

See also: [`compile`](#compile).

## Environments

### `environment`

```scheme
(environment import-spec ...)
```

`environment` returns an immutable environment that contains the bindings of the given import specs, for use with `eval`.

Returns an environment.

```scheme
(eval '(list-sort < '(3 1 2)) (environment '(rnrs) '(rnrs sorting)))   ; => (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eval`](#eval), [`scheme-environment`](#scheme-environment).

### `interaction-environment`

```scheme
(interaction-environment)
(interaction-environment env)
```

`interaction-environment` is a parameter whose value is the environment the REPL evaluates in. It is mutable, so top-level definitions add to it. It starts as a copy of the whole Chez Scheme language, and the engine adds its own procedures and those of `init.ss`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(top-level-bound? 'load-module (interaction-environment))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eval`](#eval), [`scheme-environment`](#scheme-environment), [`copy-environment`](#copy-environment).

### `scheme-environment`

```scheme
(scheme-environment)
```

`scheme-environment` returns an immutable environment of all of Chez Scheme's built-in bindings, with nothing added.

Returns an environment.

```scheme
(eval '(add1 1) (scheme-environment)) ; => 2
```

See also: [`interaction-environment`](#interaction-environment).

### `ieee-environment`

```scheme
(ieee-environment)
```

`ieee-environment` returns an environment of the IEEE Scheme standard's bindings.

Returns an environment.

```scheme
(eval '(car '(1)) (ieee-environment))   ; => 1
```

See also: [`ieee`](08-libraries-and-modules.md#ieee).

### `null-environment`

```scheme
(null-environment 5)
```

`null-environment` returns an environment of the syntactic keywords of the Revised^5 Report. Its argument must be 5.

Returns an environment.

```scheme
(eval '(if #t 1 2) (null-environment 5))   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`scheme-report-environment`](#scheme-report-environment).

### `scheme-report-environment`

```scheme
(scheme-report-environment 5)
```

`scheme-report-environment` returns an environment of all the bindings of the Revised^5 Report. Its argument must be 5.

Returns an environment.

```scheme
(eval '(exact->inexact 1/2) (scheme-report-environment 5))   ; => 0.5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`null-environment`](#null-environment), [`r5rs`](08-libraries-and-modules.md#r5rs).

### `copy-environment`

```scheme
(copy-environment env)
(copy-environment env mutable?)
(copy-environment env mutable? symbols)
```

`copy-environment` returns a copy of an environment, mutable when `mutable?` is true (the default). With `symbols`, a list, only those bindings are copied. This is a way to create a separate top level for untrusted code.

Returns an environment.

```scheme
(define sandbox (copy-environment (scheme-environment) #t))
(eval '(define x 5) sandbox)
(top-level-bound? 'x)                ; => #f in the interaction environment
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`environment`](#environment), [`eval`](#eval).

### `environment?`

```scheme
(environment? obj)
```

`environment?` returns `#t` when `obj` is an environment.

Returns `#t` or `#f`.

```scheme
(environment? (interaction-environment))   ; => #t
```

See also: [`environment`](#environment).

### `environment-mutable?`

```scheme
(environment-mutable? env)
```

`environment-mutable?` returns `#t` when definitions can be added to the environment.

Returns `#t` or `#f`.

```scheme
(environment-mutable? (scheme-environment))   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`copy-environment`](#copy-environment).

### `environment-symbols`

```scheme
(environment-symbols env)
```

`environment-symbols` returns a list of the symbols bound in an environment.

Returns a list.

```scheme
(length (environment-symbols (scheme-environment)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`apropos-list`](../library/17-debugging-and-profiling.md#apropos-list).

## The top level

### `top-level-bound?`

```scheme
(top-level-bound? symbol)
(top-level-bound? symbol env)
```

`top-level-bound?` returns `#t` when `symbol` is bound as a variable at the top level of `env`, by default the interaction environment.

Returns `#t` or `#f`.

```scheme
(top-level-bound? 'car)              ; => #t
(top-level-bound? 'no-such-thing)    ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`top-level-value`](#top-level-value), [`define-top-level-value`](#define-top-level-value).

### `top-level-value`

```scheme
(top-level-value symbol)
(top-level-value symbol env)
```

`top-level-value` returns the value of the top-level variable `symbol` in `env`.

Returns the value.

```scheme
((top-level-value 'car) '(1 2))      ; => 1
```

Errors: An unbound symbol raises a condition: `variable x is not bound`.

See also: [`set-top-level-value!`](#set-top-level-value), [`top-level-bound?`](#top-level-bound).

### `set-top-level-value!`

```scheme
(set-top-level-value! symbol obj)
(set-top-level-value! symbol obj env)
```

`set-top-level-value!` assigns `obj` to the top-level variable `symbol`, which must already be bound in `env`.

Returns an unspecified value.

```scheme
(define counter 0)
(set-top-level-value! 'counter 5)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`define-top-level-value`](#define-top-level-value).

### `define-top-level-value`

```scheme
(define-top-level-value symbol obj)
(define-top-level-value symbol obj env)
```

`define-top-level-value` defines `symbol` as a top-level variable with the value `obj` in `env`, as a top-level `define` would. Use it to define a variable whose name is computed.

Returns an unspecified value.

```scheme
(for-each (lambda (n) (define-top-level-value (string->symbol (format "v~a" n)) n)) '(1 2))
v2                                   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`top-level-value`](#top-level-value).

### `top-level-mutable?`

```scheme
(top-level-mutable? symbol)
(top-level-mutable? symbol env)
```

`top-level-mutable?` returns `#t` when the top-level variable `symbol` can be assigned in `env`.

Returns `#t` or `#f`.

```scheme
(top-level-mutable? 'car (scheme-environment))   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`top-level-bound?`](#top-level-bound).

### `top-level-syntax`

```scheme
(top-level-syntax symbol)
(top-level-syntax symbol env)
```

`top-level-syntax` returns the transformer, or other syntactic binding, of `symbol` at the top level of `env`.

Returns a transformer.

```scheme
(top-level-syntax 'when)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`top-level-syntax?`](#top-level-syntax-1), [`define-top-level-syntax`](#define-top-level-syntax).

### `top-level-syntax?`

```scheme
(top-level-syntax? symbol)
(top-level-syntax? symbol env)
```

`top-level-syntax?` returns `#t` when `symbol` is bound to syntax at the top level of `env`.

Returns `#t` or `#f`.

```scheme
(top-level-syntax? 'when)            ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`top-level-syntax`](#top-level-syntax).

### `define-top-level-syntax`

```scheme
(define-top-level-syntax symbol transformer)
(define-top-level-syntax symbol transformer env)
```

`define-top-level-syntax` binds `symbol` to syntax at the top level of `env`, as `define-syntax` would.

Returns an unspecified value.

```scheme
(define-top-level-syntax 'always-one (lambda (x) #'1))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`define-syntax`](06-macros.md#define-syntax).

## Expanding

### `expand`

```scheme
(expand obj)
(expand obj env)
```

`expand` expands all the macros in `obj` and returns the core form that results, as a datum. It is useful for seeing what a macro does.

Returns a datum.

```scheme
(expand '(when a b))                 ; => (if a b (#2%void)) or similar
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expand/optimize`](#expandoptimize), [`sc-expand`](#sc-expand).

### `sc-expand`

```scheme
(sc-expand obj)
(sc-expand obj env)
```

`sc-expand` is the expander itself, which `expand` calls by default.

Returns a datum.

```scheme
(sc-expand '(unless a b))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expand`](#expand), [`current-expand`](#current-expand).

### `current-expand`

```scheme
(current-expand)
(current-expand procedure)
```

`current-expand` is a parameter whose value is the procedure used to expand forms before they are compiled or interpreted. The default is `sc-expand`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (current-expand) sc-expand)     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expand`](#expand).

### `expand/optimize`

```scheme
(expand/optimize obj)
(expand/optimize obj env)
```

`expand/optimize` expands `obj` and then runs the source optimiser over it, and returns the result. It shows how the compiler simplifies code.

Returns a datum.

```scheme
(expand/optimize '(let ([x 3]) (* x x)))   ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expand`](#expand), [`run-cp0`](../library/16-compiling.md#run-cp0).

### `expand-output`

```scheme
(expand-output)
(expand-output port)
```

`expand-output` is a parameter whose value is a port to which the compiler writes the expanded form of everything it compiles, or `#f` (the default) for none.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([expand-output (current-output-port)]) (compile '(when #t 1)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expand/optimize-output`](#expandoptimize-output).

### `expand/optimize-output`

```scheme
(expand/optimize-output)
(expand/optimize-output port)
```

`expand/optimize-output` is a parameter whose value is a port to which the compiler writes the optimised form of everything it compiles, or `#f` for none.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([expand/optimize-output (current-output-port)]) (compile '(+ 1 2)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`expand-output`](#expand-output).

## Loading

### `load`

```scheme
(load path)
(load path eval-procedure)
```

`load` reads and evaluates each form of the file at `path`, a Linux path, in order. The file may be source or compiled code. `*Scheme --load FILE`, the IDE's Run buffer and the libraries loaded by `load-module` all use `load`. A relative path is relative to the current directory.

Returns an unspecified value.

```scheme
(load "/tmp/hanoi.ss")
```

Errors: A missing file raises a condition with a message such as `failed for "/tmp/x.ss": no such file or directory`. A condition raised by a form stops the load at that form.

See also: [`load-module`](../library/20-roslin-library.md#load-module), [`load-library`](#load-library), [`load-program`](#load-program), [`include`](08-libraries-and-modules.md#include).

### `load-library`

```scheme
(load-library path)
(load-library path eval-procedure)
```

`load-library` loads a file of `library` forms. Unlike `load`, it treats the forms as libraries to be registered, even when the file contains expressions as well.

Returns an unspecified value.

```scheme
(load-library "/tmp/lib/util/maths.sls")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`library`](08-libraries-and-modules.md#library), [`load`](#load).

### `load-program`

```scheme
(load-program path)
(load-program path eval-procedure)
```

`load-program` loads and runs an R6RS top-level program, which is a file that starts with an `import` form.

Returns an unspecified value.

```scheme
(load-program "/tmp/prog.sps")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`top-level-program`](08-libraries-and-modules.md#top-level-program), [`compile-program`](../library/16-compiling.md#compile-program).

### `load-shared-object`

```scheme
(load-shared-object path)
```

`load-shared-object` loads a Linux shared library, so that `foreign-procedure` can find its entry points. The engine is a static program linked with musl, which cannot load shared libraries, so this fails on ROSLIN.

Returns an unspecified value.

```scheme
(load-shared-object "libm.so")       ; fails in the static engine
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-procedure`](../library/19-foreign-interface.md#foreign-procedure), [`foreign-entry?`](../library/19-foreign-interface.md#foreign-entry).

### `load-compiled-from-port`

```scheme
(load-compiled-from-port port)
(load-compiled-from-port port externals)
```

`load-compiled-from-port` loads compiled code from a binary input port, as `load` does for a compiled file, and returns the values of its last expression.

Returns the values of the last expression.

```scheme
(load-compiled-from-port (open-file-input-port "/tmp/prog.so"))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-to-port`](../library/16-compiling.md#compile-to-port), [`load`](#load).

### `visit`

```scheme
(visit path)
```

`visit` loads only the compile-time parts of a compiled file, that is, its macro definitions but not its run-time code.

Returns an unspecified value.

```scheme
(visit "/tmp/macros.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`revisit`](#revisit), [`load`](#load).

### `revisit`

```scheme
(revisit path)
```

`revisit` loads only the run-time parts of a compiled file.

Returns an unspecified value.

```scheme
(revisit "/tmp/macros.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`visit`](#visit).

### `visit-compiled-from-port`

```scheme
(visit-compiled-from-port port)
```

`visit-compiled-from-port` loads only the compile-time parts of compiled code from a port.

Returns the values of the last expression.

```scheme
(visit-compiled-from-port (open-file-input-port "/tmp/m.so"))
```

See also: [`visit`](#visit).

### `revisit-compiled-from-port`

```scheme
(revisit-compiled-from-port port)
```

`revisit-compiled-from-port` loads only the run-time parts of compiled code from a port.

Returns the values of the last expression.

```scheme
(revisit-compiled-from-port (open-file-input-port "/tmp/m.so"))
```

See also: [`revisit`](#revisit).

### `source-directories`

```scheme
(source-directories)
(source-directories list)
```

`source-directories` is a parameter whose value is the list of directories in which `load`, `include` and the debugger look for a source file given by a relative path. The default is `(".")`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(source-directories)                 ; => (".")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`include`](08-libraries-and-modules.md#include), [`with-source-path`](#with-source-path).

### `with-source-path`

```scheme
(with-source-path who path procedure)
```

`with-source-path` finds `path` in the source directories and calls `procedure` with the full path found. `who` names the caller in the error raised when the file is not found.

Returns the values of the procedure.

```scheme
(with-source-path 'mine "hanoi.ss" (lambda (p) p))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-directories`](#source-directories).

## Reader and expander settings

### `case-sensitive`

```scheme
(case-sensitive)
(case-sensitive obj)
```

`case-sensitive` is a parameter. When it is true (the default), the reader keeps the case of identifiers, so `Apple` and `apple` are different. When it is `#f`, the reader folds them to lower case. The directives `#!fold-case` and `#!no-fold-case` change the same thing for one port.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(case-sensitive)                     ; => #t
```

See also: [`read`](../library/10-reading-and-writing.md#read).

### `self-evaluating-vectors`

```scheme
(self-evaluating-vectors)
(self-evaluating-vectors obj)
```

`self-evaluating-vectors` is a parameter. When it is true, an unquoted vector such as `#(1 2)` evaluates to itself. The default is `#f`, as R6RS requires, and an unquoted vector is then an error.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(self-evaluating-vectors)            ; => #f
```

See also: [`quote`](03-expressions-and-control.md#quote).

### `internal-defines-as-letrec*`

```scheme
(internal-defines-as-letrec*)
(internal-defines-as-letrec* obj)
```

`internal-defines-as-letrec*` is a parameter. When it is true (the default), definitions inside a body are evaluated as `letrec*`, from left to right. When it is `#f`, they are evaluated as `letrec`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(internal-defines-as-letrec*)        ; => #t
```

See also: [`letrec*`](04-binding.md#letrec-1).

### `undefined-variable-warnings`

```scheme
(undefined-variable-warnings)
(undefined-variable-warnings obj)
```

`undefined-variable-warnings` is a parameter. When it is true, the compiler warns about references to variables that are not bound when the code is compiled. The default is `#f`, so a procedure may refer to one defined later.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(undefined-variable-warnings)        ; => #f
```

See also: [`top-level-bound?`](#top-level-bound).

### `eval-syntax-expanders-when`

```scheme
(eval-syntax-expanders-when)
(eval-syntax-expanders-when list)
```

`eval-syntax-expanders-when` is a parameter whose value is the list of situations, from `compile`, `load` and `eval`, in which `define-syntax` forms met by `eval` are also evaluated. The default is all three.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eval-syntax-expanders-when)         ; => (compile load eval)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eval-when`](08-libraries-and-modules.md#eval-when).

### `subset-mode`

```scheme
(subset-mode)
(subset-mode symbol)
```

`subset-mode` is a parameter. It is normally `#f`. The value `system` makes the system's own internal procedures visible, which is meant only for building Chez Scheme itself.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(subset-mode)                        ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`interaction-environment`](#interaction-environment).

## Primitive references

### `$primitive`

```scheme
($primitive name)
($primitive level name)
#%name
#3%name
```

`$primitive` is syntax that refers to Chez Scheme's own primitive procedure `name`, whatever `name` is bound to where the form appears. A program can therefore reach the built-in `car` even after it has defined its own `car`. The reader turns `#%name` into `($primitive name)`, and `#2%name` or `#3%name` into `($primitive 2 name)` or `($primitive 3 name)`. `level` is the optimisation level of the reference, 2 or 3. At level 3 the call is not checked, so wrong arguments can crash the engine instead of raising a condition.

Returns the primitive procedure.

```scheme
(define car (lambda (x) 'mine))
(car '(1 2))                         ; => mine
(#%car '(1 2))                       ; => 1
(($primitive car) '(1 2))            ; => 1
```

Errors: A name that is not a primitive raises a syntax error. At level 3 an argument of the wrong type is not detected.

See also: [`optimize-level`](../library/16-compiling.md#optimize-level), [`$system`](#system).

### `$system`

```scheme
(import $system)
```

`$system` is the name of the library that holds Chez Scheme's internal procedures and syntax, whose names mostly start with `$`. Importing it makes those names visible. It exists for building and debugging Chez Scheme itself. Programs do not need it, and its contents are not described in this manual.

```scheme
(import $system)
```

Errors: Using `$system` as an expression raises `invalid syntax $system`.

See also: [`subset-mode`](#subset-mode), [`$primitive`](#primitive).

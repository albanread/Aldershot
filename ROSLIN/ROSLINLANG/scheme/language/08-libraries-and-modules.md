# Libraries and modules

Scheme code is grouped in three ways. An R6RS library is a named unit with explicit exports and imports, usually in its own file. A Chez Scheme module is a lighter unit that can be written anywhere, even inside a procedure body. A `!Scheme` module is a source file in the Scheme tree's `lib` directory, loaded with [`load-module`](../library/20-roslin-library.md#load-module). The [ROSLIN library chapter](../library/20-roslin-library.md) describes these modules.

## Libraries

An R6RS library is found by its name. `(import (util maths))` searches each directory of [`library-directories`](#library-directories) for `util/maths` with each of the extensions of [`library-extensions`](#library-extensions). In `!Scheme` the first directory is the Scheme tree's `lib`, so a library file there can be imported by name.

The standard libraries are all present: `(rnrs)` and its parts, such as `(rnrs base)`, `(rnrs lists)` and `(rnrs hashtables)`, and `(chezscheme)` for the whole of Chez Scheme. The REPL already sees everything in `(chezscheme)`, so importing is needed only inside libraries and to rename.

### `library`

```scheme
(library (name ... version) (export export-spec ...) (import import-spec ...) body ...)
```

`library` defines an R6RS library. Its name is a list of identifiers, optionally followed by a version, a list of exact integers such as `(1 0)`. The `export` form lists the names other code may import. The `import` form lists the libraries this one uses. The body contains definitions followed by expressions.

A library's body runs once, when the library is first needed, not when it is defined. A library usually has its own file, whose path matches its name, such as `lib/util/strings.sls` for `(util strings)`, found through `library-directories`.

Returns an unspecified value.

```scheme
(library (util maths)
  (export square cube)
  (import (chezscheme))
  (define (square x) (* x x))
  (define (cube x) (* x x x)))
(import (util maths))
(cube 3)                             ; => 27
```

Errors: Importing a library that cannot be found raises a condition with a message such as `library (util maths) not found`.

See also: [`import`](#import), [`export`](#export), [`library-directories`](#library-directories), [`module`](#module).

### `export`

```scheme
(export export-spec ...)
export-spec: identifier | (rename (internal external) ...)
```

`export` names the bindings that a library or module makes visible. In a library it is the second subform. In Chez Scheme it may also appear in the body of a library or module, and then adds exports. `(rename (a b))` exports the binding `a` under the name `b`. Both variables and keywords can be exported.

```scheme
(library (shapes) (export (rename (make-circle circle)) area) (import (chezscheme))
  (define (make-circle r) (list 'circle r))
  (define (area c) (* 3.14159 (cadr c) (cadr c))))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`library`](#library), [`import`](#import), [`indirect-export`](#indirect-export), [`implicit-exports`](#implicit-exports).

### `import`

```scheme
(import import-spec ...)
import-spec: library-name | (only import-spec id ...) | (except import-spec id ...) | (prefix import-spec prefix) | (rename import-spec (old new) ...) | (alias import-spec (old new) ...) | (add-prefix import-spec prefix) | (drop-prefix import-spec prefix)
```

`import` makes the exports of libraries or modules visible. In a `library` form it is the third subform. At the REPL, and in a body, Chez Scheme accepts it as a definition. The import specs can filter and rename what is imported.

When a library that is not yet loaded is imported at the REPL, Chez Scheme searches `library-directories` for it and loads it.

Returns an unspecified value.

```scheme
(import (only (rnrs) car cdr))
(import (prefix (rnrs lists) l:))
(l:fold-left + 0 '(1 2 3))           ; => 6
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`library`](#library), [`only`](#only), [`except`](#except), [`prefix`](#prefix), [`rename`](#rename), [`module`](#module).

### `only`

```scheme
(only import-spec identifier ...)
```

`only` is an import spec. It imports only the listed identifiers from `import-spec`.

```scheme
(import (only (rnrs lists) filter partition))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`import`](#import), [`except`](#except).

### `except`

```scheme
(except import-spec identifier ...)
```

`except` is an import spec. It imports everything from `import-spec` except the listed identifiers.

```scheme
(import (except (rnrs) display))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`import`](#import), [`only`](#only).

### `prefix`

```scheme
(prefix import-spec prefix)
(define-record name (field ...) () ((prefix "string")))
```

As an import spec, `prefix` imports everything from `import-spec` with the identifier `prefix` added to the front of each name.

As an option of `define-record`, `(prefix "string")` uses `string` in place of `name-` at the front of the accessor and mutator names.

```scheme
(import (prefix (rnrs lists) l:))
(l:remq 'a '(a b a))                 ; => (b)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`import`](#import), [`add-prefix`](#add-prefix), [`drop-prefix`](#drop-prefix), [`define-record`](07-records.md#define-record).

### `rename`

```scheme
(rename import-spec (old new) ...)
(export (rename (internal external) ...))
```

As an import spec, `rename` imports everything from `import-spec`, with each `old` name replaced by `new`. In an `export` form it exports a binding under another name.

```scheme
(import (rename (only (rnrs) car cdr) (car first) (cdr rest)))
(first '(1 2))                       ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`import`](#import), [`alias`](#alias), [`export`](#export).

### `alias`

```scheme
(alias new-identifier old-identifier)
(alias import-spec (old new) ...)
```

As a definition, `alias` makes `new-identifier` another name for the binding of `old-identifier`, which may be a variable or a keyword. As an import spec, Chez Scheme's `alias` is like `rename`, but keeps the old names as well as adding the new ones.

Returns an unspecified value.

```scheme
(alias first car)
(first '(a b))                       ; => a
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`rename`](#rename), [`define`](04-binding.md#define).

### `add-prefix`

```scheme
(add-prefix import-spec prefix)
```

`add-prefix` is Chez Scheme's import spec that adds `prefix` to every imported name. It behaves as `prefix` does.

```scheme
(import (add-prefix (rnrs lists) list:))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`drop-prefix`](#drop-prefix), [`prefix`](#prefix).

### `drop-prefix`

```scheme
(drop-prefix import-spec prefix)
```

`drop-prefix` is Chez Scheme's import spec that removes `prefix` from the front of every imported name. Every exported name must begin with it.

```scheme
(module m (m:a) (define m:a 1))
(import (drop-prefix m m:))
a                                    ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`add-prefix`](#add-prefix).

## The built-in library names

### `scheme`

```scheme
(import (scheme))
```

`(scheme)` is the library of the whole Chez Scheme language, with the same bindings as `(chezscheme)`. The interaction environment of the REPL is a mutable copy of it.

```scheme
(eval '(add1 1) (environment '(scheme)))   ; => 2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`interaction-environment`](11-evaluation-and-environments.md#interaction-environment), [`scheme-environment`](11-evaluation-and-environments.md#scheme-environment).

### `ieee`

```scheme
(import ieee)
```

`ieee` is a [module](#module) that Chez Scheme provides. It exports the bindings of the IEEE Scheme standard, IEEE 1178-1990. It is a module and not a library, so its name is written without parentheses, and `environment` does not accept it.

```scheme
(let () (import ieee) (car '(1 2)))  ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`r5rs`](#r5rs), [`scheme`](#scheme), [`ieee-environment`](11-evaluation-and-environments.md#ieee-environment).

### `r5rs`

```scheme
(import r5rs)
```

`r5rs` is a module, as [`ieee`](#ieee) is, of the bindings of the Revised^5 Report on Scheme, the standard before R6RS.

```scheme
(let () (import r5rs) (exact->inexact 1/3))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`r5rs-syntax`](#r5rs-syntax), [`scheme-report-environment`](11-evaluation-and-environments.md#scheme-report-environment).

### `r5rs-syntax`

```scheme
(import r5rs-syntax)
```

`r5rs-syntax` is a module, as [`ieee`](#ieee) is, of only the syntactic forms of the Revised^5 Report.

```scheme
(let () (import r5rs-syntax) (if #t 1 2))   ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`r5rs`](#r5rs), [`null-environment`](11-evaluation-and-environments.md#null-environment).

## Modules

### `module`

```scheme
(module name (export ...) body ...)
(module (export ...) body ...)
```

`module` defines a Chez Scheme module, which is a set of definitions with a list of exports, written inside any body or at the top level. A named module is bound to `name` and its exports are made visible with `(import name)`. An anonymous module makes its exports visible immediately, and hides the rest.

Modules are lighter than libraries. They are expanded where they appear, may be nested, and do not need a separate file.

Returns an unspecified value.

```scheme
(module counter (next!)
  (define n 0)
  (define (next!) (set! n (+ n 1)) n))
(import counter)
(next!)                              ; => 1
(next!)                              ; => 2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`import`](#import), [`library`](#library), [`import-only`](#import-only).

### `import-only`

```scheme
(import-only import-spec ...)
```

`import-only` is like `import`, but also hides every other binding in the scope where it appears, so the body sees only what is imported. It is useful for checking that a piece of code uses only what it declares.

Returns an unspecified value.

```scheme
(let () (import-only (only (chezscheme) + list)) (list (+ 1 2)))   ; => (3)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`import`](#import).

### `implicit-exports`

```scheme
(implicit-exports boolean)
```

`implicit-exports` appears in a module or library body. With `#t`, bindings that exported macros refer to are exported implicitly, so the macros work where they are imported. The default is `#t` for modules and `#f` for libraries.

```scheme
(module m (get) (implicit-exports #t) (define secret 7) (define-syntax get (identifier-syntax secret)))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`indirect-export`](#indirect-export), [`export`](#export).

### `indirect-export`

```scheme
(indirect-export identifier1 identifier2 ...)
```

`indirect-export` declares that the bindings `identifier2 ...` are exported indirectly through `identifier1`, a macro that refers to them. They are then available to the macro's expansion where it is used, but not imported by name.

```scheme
(module m (get) (define secret 7) (define-syntax get (identifier-syntax secret)) (indirect-export get secret))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`implicit-exports`](#implicit-exports).

## Including and staging

### `include`

```scheme
(include path)
```

`include` reads the forms from the file at `path`, a string, at expansion time, and inserts them in place of the `include` form as if they were written there. A relative path is looked up in the directory of the file being compiled or loaded, then through `source-directories`.

Returns the value of the last form included.

```scheme
(include "helpers.ss")
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`load`](11-evaluation-and-environments.md#load), [`source-directories`](11-evaluation-and-environments.md#source-directories).

### `top-level-program`

```scheme
(top-level-program (import import-spec ...) body ...)
```

`top-level-program` marks an R6RS top-level program inside a file. The program consists of its imports, then definitions and expressions, which run in order. A file of that shape can also be run with `load-program`.

Returns the value of the last form.

```scheme
(top-level-program (import (rnrs)) (display "hi") (newline))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`load-program`](11-evaluation-and-environments.md#load-program), [`library`](#library).

### `eval-when`

```scheme
(eval-when (situation ...) form ...)
```

`eval-when` controls when its forms are evaluated. Each situation is one of `compile`, `load`, `eval`, `visit` and `revisit`. `compile` evaluates the forms while a file is being compiled. `load` includes them in the compiled file. `eval` evaluates them when they are evaluated directly, as at the REPL or by `load` of a source file.

Returns the value of the last form, when evaluated.

```scheme
(eval-when (compile eval) (define build-date "2026-11-18"))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`compile-file`](../library/16-compiling.md#compile-file), [`meta`](06-macros.md#meta), [`load`](11-evaluation-and-environments.md#load).

## Finding and loading libraries

### `library-directories`

```scheme
(library-directories)
(library-directories obj)
```

`library-directories` is a parameter. Its value is a list of pairs, each a source directory and an object directory, where `import` looks for libraries. A string in place of a pair is used as both directories. When the parameter is set, the value may be a list, or a string of directories separated by colons.

In `!Scheme`, the engine adds the Scheme tree's `lib` directory to the front of the list at start-up.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(library-directories)
; => (("/…/!Scheme/Scheme/lib" . "/…/!Scheme/Scheme/lib") ("." . "."))
```

See also: [`library-extensions`](#library-extensions), [`import`](#import), [`load-module`](../library/20-roslin-library.md#load-module).

### `library-extensions`

```scheme
(library-extensions)
(library-extensions obj)
```

`library-extensions` is a parameter. Its value is a list of pairs of a source extension and an object extension, tried in order when a library's file is searched for. The default list is `.chezscheme.sls`, `.ss`, `.sls`, `.scm` and `.sch`, in that order. Each source extension's object extension is `.so`, or `.chezscheme.so` for the first.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(map car (library-extensions))
```

See also: [`library-directories`](#library-directories).

### `library-search-handler`

```scheme
(library-search-handler)
(library-search-handler procedure)
```

`library-search-handler` is a parameter. Its value is the procedure that finds a library's source and object files. It takes the procedure's name for messages, the library name, the source directories and the extensions, and returns the source path, the object path and whether the object exists. The default is `default-library-search-handler`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (library-search-handler) default-library-search-handler)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`default-library-search-handler`](#default-library-search-handler), [`library-directories`](#library-directories).

### `default-library-search-handler`

```scheme
(default-library-search-handler who library-name directories extensions)
```

`default-library-search-handler` is the standard library search. It tries each directory and extension in turn, and returns three values: the source path or `#f`, the object path or `#f`, and whether the object file exists.

Returns three values.

```scheme
(default-library-search-handler 'import '(nothing here) (library-directories) (library-extensions))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`library-search-handler`](#library-search-handler).

### `library-timestamp-mode`

```scheme
(library-timestamp-mode)
(library-timestamp-mode symbol)
```

`library-timestamp-mode` is a parameter. It controls how Chez Scheme decides that a compiled library is out of date, either by comparing modification times (`modification-time`, the default) or never (`exists`).

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(library-timestamp-mode)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-imported-libraries`](#compile-imported-libraries).

### `compile-imported-libraries`

```scheme
(compile-imported-libraries)
(compile-imported-libraries obj)
```

`compile-imported-libraries` is a parameter. When it is true, a library imported from source is compiled to an object file, which is used next time. The default is `#f`, so libraries are expanded from source each time.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compile-imported-libraries)         ; => #f
```

See also: [`compile-library`](../library/16-compiling.md#compile-library), [`library-directories`](#library-directories).

### `import-notify`

```scheme
(import-notify)
(import-notify obj)
```

`import-notify` is a parameter. When it is true, Chez Scheme prints a message on the console for each place it looks while searching for a library. This helps to show why a library is not found.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([import-notify #t]) (guard (c [#t 'not-found]) (eval '(import (no such lib)))))
```

See also: [`library-directories`](#library-directories).

### `invoke-library`

```scheme
(invoke-library library-name)
```

`invoke-library` runs the body of a library, if it has not run yet, without importing its bindings.

Returns an unspecified value.

```scheme
(invoke-library '(rnrs))
```

See also: [`library`](#library).

### `verify-loadability`

```scheme
(verify-loadability situation object-file ...)
```

`verify-loadability` checks, without loading anything, that the compiled files could be loaded, and that the libraries they need can be found and are consistent. `situation` is `load`, `visit` or `revisit`.

Returns an unspecified value.

```scheme
(verify-loadability 'load "prog.so")
```

Errors: A missing or inconsistent library raises a condition naming it.

See also: [`load`](11-evaluation-and-environments.md#load), [`compile-file`](../library/16-compiling.md#compile-file).

### `expand-omit-library-invocations`

```scheme
(expand-omit-library-invocations)
(expand-omit-library-invocations obj)
```

`expand-omit-library-invocations` is a parameter. When it is true, the expander omits the calls that ensure an imported library's body has run. It is used when code is known to run only after the libraries are invoked.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(expand-omit-library-invocations)    ; => #f
```

See also: [`invoke-library`](#invoke-library).

## Inspecting libraries

### `library-list`

```scheme
(library-list)
```

`library-list` returns a list of the names of the libraries that are loaded or defined.

Returns a list.

```scheme
(member '(rnrs) (library-list))
```

See also: [`library-exports`](#library-exports), [`library-version`](#library-version).

### `library-exports`

```scheme
(library-exports library-name)
```

`library-exports` returns the list of identifiers that a loaded library exports.

Returns a list of symbols.

```scheme
(length (library-exports '(rnrs lists)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`library-list`](#library-list).

### `library-version`

```scheme
(library-version library-name)
```

`library-version` returns the version of a loaded library, a list of exact integers, which is empty when the library has no version.

Returns a list.

```scheme
(library-version '(rnrs))            ; => (6)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`library-list`](#library-list).

### `library-requirements`

```scheme
(library-requirements library-name)
(library-requirements library-name options)
```

`library-requirements` returns the names of the libraries that a loaded library needs, as a list. `options` is a `library-requirements-options` set that selects which kinds of requirement are listed: `import`, `visit@visit`, `invoke@visit` and `invoke`.

Returns a list.

```scheme
(library-requirements '(rnrs lists))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`library-requirements-options`](#library-requirements-options).

### `library-requirements-options`

```scheme
(library-requirements-options option ...)
```

`library-requirements-options` creates an enumeration set of options for `library-requirements`. The options are `import`, `visit@visit`, `invoke@visit` and `invoke`.

Returns an enumeration set.

```scheme
(library-requirements '(rnrs lists) (library-requirements-options import))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`library-requirements`](#library-requirements).

### `library-object-filename`

```scheme
(library-object-filename library-name)
```

`library-object-filename` returns the path of the compiled file a library was loaded from, or `#f` when it was loaded from source or defined at the REPL.

Returns a string or `#f`.

```scheme
(library-object-filename '(rnrs))    ; => #f, it is built in
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-library`](../library/16-compiling.md#compile-library).

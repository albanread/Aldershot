# Compiling

Chez Scheme compiles Scheme to native machine code. Every form the REPL evaluates is compiled first. Files can also be compiled to object files, which load faster, and whole programs can be optimised together. The parameters here control the compiler.

On ROSLIN, a compiled object file is specific to the machine type, `tarm64le` or `ta6le`, of the engine that wrote it.

## Compiling files

### `compile-file`

```scheme
(compile-file input-path)
(compile-file input-path output-path)
(compile-file input-path output-path machine)
```

`compile-file` compiles the source file `input-path` to an object file, by default with the same name and the extension `.so`. Loading the object file is faster than loading the source.

Returns an unspecified value.

```scheme
(compile-file "/tmp/hanoi.ss")       ; writes /tmp/hanoi.so
(load "/tmp/hanoi.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`load`](../language/11-evaluation-and-environments.md#load), [`compile-library`](#compile-library), [`maybe-compile-file`](#maybe-compile-file).

### `compile-library`

```scheme
(compile-library input-path)
(compile-library input-path output-path)
(compile-library input-path output-path machine)
```

`compile-library` compiles a file of one or more libraries to an object file.

Returns an unspecified value.

```scheme
(compile-library "/tmp/lib/util/maths.sls")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-file`](#compile-file), [`compile-imported-libraries`](../language/08-libraries-and-modules.md#compile-imported-libraries).

### `compile-program`

```scheme
(compile-program input-path)
(compile-program input-path output-path)
(compile-program input-path output-path machine)
```

`compile-program` compiles a top-level program file, and returns the list of libraries the program needs.

Returns a list.

```scheme
(compile-program "/tmp/prog.sps")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`load-program`](../language/11-evaluation-and-environments.md#load-program).

### `compile-script`

```scheme
(compile-script input-path)
(compile-script input-path output-path)
(compile-script input-path output-path machine)
```

`compile-script` is like `compile-file`, but copies a `#!` line at the start of the source to the object file, so that the result can be run as a script.

Returns an unspecified value.

```scheme
(compile-script "/tmp/tool.ss")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-file`](#compile-file).

### `maybe-compile-file`

```scheme
(maybe-compile-file input-path)
(maybe-compile-file input-path output-path)
```

`maybe-compile-file` compiles a source file only when its object file is missing or older than the source or the files it depends on.

Returns an unspecified value.

```scheme
(maybe-compile-file "/tmp/hanoi.ss")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-file`](#compile-file).

### `maybe-compile-library`

```scheme
(maybe-compile-library input-path)
(maybe-compile-library input-path output-path)
```

`maybe-compile-library` compiles a library file only when its object file is out of date.

Returns an unspecified value.

```scheme
(maybe-compile-library "/tmp/lib/util/maths.sls")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-library`](#compile-library).

### `maybe-compile-program`

```scheme
(maybe-compile-program input-path)
(maybe-compile-program input-path output-path)
```

`maybe-compile-program` compiles a program file only when its object file is out of date.

Returns an unspecified value.

```scheme
(maybe-compile-program "/tmp/prog.sps")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-program`](#compile-program).

### `compile-port`

```scheme
(compile-port input-port output-port)
(compile-port input-port output-port sfd)
(compile-port input-port output-port sfd wpo-port)
```

`compile-port` compiles the forms read from a textual input port to a binary output port, as `compile-file` does for files.

Returns an unspecified value.

```scheme
(compile-port (open-input-string "(display 1)") (open-file-output-port "/tmp/one.so" (file-options no-fail)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-file`](#compile-file), [`compile-to-port`](#compile-to-port).

### `compile-to-port`

```scheme
(compile-to-port forms output-port)
(compile-to-port forms output-port sfd)
(compile-to-port forms output-port sfd wpo-port)
```

`compile-to-port` compiles a list of forms to a binary output port.

Returns an unspecified value, or a list of needed libraries.

```scheme
(compile-to-port '((define x 1)) (open-file-output-port "/tmp/x.so" (file-options no-fail)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`load-compiled-from-port`](../language/11-evaluation-and-environments.md#load-compiled-from-port).

### `compile-to-file`

```scheme
(compile-to-file forms output-path)
(compile-to-file forms output-path sfd)
(compile-to-file forms output-path sfd force-host-out?)
```

`compile-to-file` compiles a list of forms to the object file `output-path`.

Returns an unspecified value, or a list of needed libraries.

```scheme
(compile-to-file '((display "hi")) "/tmp/hi.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-to-port`](#compile-to-port).

### `compile-whole-program`

```scheme
(compile-whole-program wpo-path output-path)
(compile-whole-program wpo-path output-path libs-visible?)
```

`compile-whole-program` combines a program's `.wpo` file with those of the libraries it uses into one object file, optimising across them. It returns the libraries that could not be included.

Returns a list.

```scheme
(compile-whole-program "/tmp/prog.wpo" "/tmp/prog-all.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`generate-wpo-files`](#generate-wpo-files), [`compile-whole-library`](#compile-whole-library).

### `compile-whole-library`

```scheme
(compile-whole-library wpo-path output-path)
```

`compile-whole-library` combines a library's `.wpo` file with those of the libraries it uses into one object file.

Returns a list.

```scheme
(compile-whole-library "/tmp/lib.wpo" "/tmp/lib-all.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-whole-program`](#compile-whole-program).

### `concatenate-object-files`

```scheme
(concatenate-object-files out-path in-path1 in-path2 ...)
```

`concatenate-object-files` joins compiled files into one, which loads as the sequence of them.

Returns an unspecified value.

```scheme
(concatenate-object-files "/tmp/all.so" "/tmp/a.so" "/tmp/b.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-file`](#compile-file).

### `strip-fasl-file`

```scheme
(strip-fasl-file in-path out-path options)
```

`strip-fasl-file` copies a compiled or fasl file, omitting the parts named by `options`, a `fasl-strip-options` set, to make it smaller.

Returns an unspecified value.

```scheme
(strip-fasl-file "prog.so" "prog-small.so" (fasl-strip-options inspector-source source-annotations))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fasl-strip-options`](10-reading-and-writing.md#fasl-strip-options).

### `compile-file-message`

```scheme
(compile-file-message)
(compile-file-message obj)
```

`compile-file-message` is a parameter. When it is true (the default), the compile procedures print a message naming each file they compile.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compile-file-message)               ; => #t
```

See also: [`compile-file`](#compile-file).

### `compile-library-handler`

```scheme
(compile-library-handler)
(compile-library-handler procedure)
```

`compile-library-handler` is a parameter whose value is the procedure that compiles a library when `compile-imported-libraries` needs one compiled. The default calls `compile-library`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (compile-library-handler))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-imported-libraries`](../language/08-libraries-and-modules.md#compile-imported-libraries).

### `compile-program-handler`

```scheme
(compile-program-handler)
(compile-program-handler procedure)
```

`compile-program-handler` is a parameter whose value is the procedure `compile-program` uses to do its work.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (compile-program-handler))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compile-program`](#compile-program).

### `compile-omit-concatenate-support`

```scheme
(compile-omit-concatenate-support)
(compile-omit-concatenate-support obj)
```

`compile-omit-concatenate-support` is a parameter. When it is true, object files are written without the information that `concatenate-object-files` needs.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compile-omit-concatenate-support)   ; => #f
```

See also: [`concatenate-object-files`](#concatenate-object-files).

### `compile-procedure-realm`

```scheme
(compile-procedure-realm)
(compile-procedure-realm obj)
```

`compile-procedure-realm` is a parameter whose value is a symbol, or `#f`, recorded as the realm of each procedure compiled. Error messages and the inspector can show it.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(compile-procedure-realm)            ; => #f
```

See also: [`compile`](../language/11-evaluation-and-environments.md#compile).

### `generate-wpo-files`

```scheme
(generate-wpo-files)
(generate-wpo-files obj)
```

`generate-wpo-files` is a parameter. When it is true, compiling a library or program also writes a whole-program-optimisation file, `.wpo`, for `compile-whole-program`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-wpo-files)                 ; => #f
```

See also: [`compile-whole-program`](#compile-whole-program).

## Optimisation and safety

### `optimize-level`

```scheme
(optimize-level)
(optimize-level n)
```

`optimize-level` is a parameter, from 0 to 3. Levels 0, 1 and 2 produce safe code, which checks the types of arguments and raises conditions. Level 3 produces unsafe code that does not check, and may crash on wrong input. The default is 0. Keep it below 3 in the IDE, where a crash ends the engine.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(optimize-level)                     ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`debug-level`](#debug-level), [`enable-type-recovery`](#enable-type-recovery).

### `debug-level`

```scheme
(debug-level)
(debug-level n)
```

`debug-level` is a parameter, from 0 to 3, that controls how much the compiler keeps for the debugger and for error messages, at some cost in speed. The default is 1.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(debug-level)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`optimize-level`](#optimize-level), [`generate-inspector-information`](#generate-inspector-information).

### `commonization-level`

```scheme
(commonization-level)
(commonization-level n)
```

`commonization-level` is a parameter, from 0 to 9, that controls how much the compiler merges procedures with the same code. The default, 0, merges none.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(commonization-level)                ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`optimize-level`](#optimize-level).

### `enable-type-recovery`

```scheme
(enable-type-recovery)
(enable-type-recovery obj)
```

`enable-type-recovery` is a parameter. When it is true (the default), the compiler works out the types of expressions and removes checks it can prove unnecessary.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-type-recovery)               ; => #t
```

See also: [`optimize-level`](#optimize-level).

### `enable-cross-library-optimization`

```scheme
(enable-cross-library-optimization)
(enable-cross-library-optimization obj)
```

`enable-cross-library-optimization` is a parameter. When it is true (the default), the compiler may inline small procedures across library boundaries.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-cross-library-optimization)  ; => #t
```

See also: [`compile-library`](#compile-library).

### `enable-arithmetic-left-associative`

```scheme
(enable-arithmetic-left-associative)
(enable-arithmetic-left-associative obj)
```

`enable-arithmetic-left-associative` is a parameter. When it is true, the compiler always evaluates arithmetic with several arguments from left to right, so that rounding of inexact results does not depend on the optimiser.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-arithmetic-left-associative) ; => #f
```

See also: [`optimize-level`](#optimize-level).

### `enable-unsafe-application`

```scheme
(enable-unsafe-application)
(enable-unsafe-application obj)
```

`enable-unsafe-application` is a parameter. When it is true, the compiler does not check that the value called in a procedure call is a procedure.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-unsafe-application)          ; => #f
```

See also: [`optimize-level`](#optimize-level).

### `enable-unsafe-variable-reference`

```scheme
(enable-unsafe-variable-reference)
(enable-unsafe-variable-reference obj)
```

`enable-unsafe-variable-reference` is a parameter. When it is true, the compiler does not check that a `letrec` variable has its value before it is used.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-unsafe-variable-reference)   ; => #f
```

See also: [`letrec`](../language/04-binding.md#letrec).

### `enable-error-source-expression`

```scheme
(enable-error-source-expression)
(enable-error-source-expression obj)
```

`enable-error-source-expression` is a parameter. When it is true (the default), error messages from compiled code can include the source expression that failed.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-error-source-expression)
```

See also: [`debug-level`](#debug-level).

### `generate-interrupt-trap`

```scheme
(generate-interrupt-trap)
(generate-interrupt-trap obj)
```

`generate-interrupt-trap` is a parameter. When it is true (the default), compiled code checks for interrupts in loops and calls. The engine's Escape needs these checks, so code compiled with `#f` cannot be stopped.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-interrupt-trap)            ; => #t
```

See also: [`set-timer`](14-threads-engines-and-interrupts.md#set-timer).

### `generate-inspector-information`

```scheme
(generate-inspector-information)
(generate-inspector-information obj)
```

`generate-inspector-information` is a parameter. When it is true, the compiler keeps the source and variable names of each procedure, which the inspector and debugger show. The default is `#t`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-inspector-information)     ; => #t
```

See also: [`inspect`](17-debugging-and-profiling.md#inspect), [`generate-procedure-source-information`](#generate-procedure-source-information).

### `generate-procedure-source-information`

```scheme
(generate-procedure-source-information)
(generate-procedure-source-information obj)
```

`generate-procedure-source-information` is a parameter. When it is true and `generate-inspector-information` is `#f`, the compiler keeps only the source position of each procedure, a lighter form of inspector information.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(generate-procedure-source-information)
```

See also: [`generate-inspector-information`](#generate-inspector-information).

## The source optimiser

### `run-cp0`

```scheme
(run-cp0)
(run-cp0 procedure)
```

`run-cp0` is a parameter whose value is the procedure that runs the source optimiser, called cp0, during compilation. Setting it to `(lambda (cp0 x) x)` turns the optimiser off.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([run-cp0 (lambda (cp0 x) x)]) (expand/optimize '(+ 1 2)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cp0-effort-limit`](#cp0-effort-limit), [`expand/optimize`](../language/11-evaluation-and-environments.md#expandoptimize).

### `cp0-effort-limit`

```scheme
(cp0-effort-limit)
(cp0-effort-limit n)
```

`cp0-effort-limit` is a parameter that sets how much work the source optimiser may do to try to inline a procedure. The default is 200.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(cp0-effort-limit)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cp0-score-limit`](#cp0-score-limit), [`run-cp0`](#run-cp0).

### `cp0-score-limit`

```scheme
(cp0-score-limit)
(cp0-score-limit n)
```

`cp0-score-limit` is a parameter that sets how large a procedure body may be and still be inlined. The default is 20.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(cp0-score-limit)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cp0-effort-limit`](#cp0-effort-limit).

### `cp0-outer-unroll-limit`

```scheme
(cp0-outer-unroll-limit)
(cp0-outer-unroll-limit n)
```

`cp0-outer-unroll-limit` is a parameter that sets how many times the optimiser may unroll a recursive procedure from outside. The default is 0.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(cp0-outer-unroll-limit)             ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cp0-score-limit`](#cp0-score-limit).

## Boot files

### `make-boot-file`

```scheme
(make-boot-file out-path base-boot-names in-path ...)
```

`make-boot-file` creates a boot file, the kind of file Chez Scheme starts from, from compiled files. `base-boot-names` is a list of the names of the boot files it builds on, such as `("petite" "scheme")`. The engine carries its two boot files inside itself and cannot start from another.

Returns an unspecified value.

```scheme
(make-boot-file "/tmp/app.boot" '("scheme") "/tmp/app.so")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-boot-header`](#make-boot-header).

### `make-boot-header`

```scheme
(make-boot-header out-path base-boot1 base-boot2 ...)
```

`make-boot-header` writes a boot-file header that names the base boot files, without code.

Returns an unspecified value.

```scheme
(make-boot-header "/tmp/hdr.boot" "petite.boot")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-boot-file`](#make-boot-file).

### `vfasl-convert-file`

```scheme
(vfasl-convert-file in-path out-path bootfile-names)
```

`vfasl-convert-file` converts a boot or fasl file into vfasl form, which loads very fast because it can be copied into memory almost unchanged.

Returns an unspecified value.

```scheme
(vfasl-convert-file "/tmp/app.boot" "/tmp/app.vboot" '("petite" "scheme"))
```

See also: [`make-boot-file`](#make-boot-file).

### `pbchunk-convert-file`

```scheme
(pbchunk-convert-file in-path out-path c-paths names start-index)
```

`pbchunk-convert-file` converts the portable-bytecode code in a fasl file into C source files, so that the bytecode runs as compiled C. It is a tool for building Chez Scheme on new machines, and returns the next chunk index.

Returns a non-negative fixnum.

```scheme
; used when building Chez Scheme, not in programs
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-boot-file`](#make-boot-file).

### `scheme-start`

```scheme
(scheme-start)
(scheme-start procedure)
```

`scheme-start` is a parameter whose value is the procedure Chez Scheme's own start-up calls with the command-line arguments. The engine does not start that way, so changing it has no effect.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (scheme-start))          ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`scheme-script`](#scheme-script), [`scheme-program`](#scheme-program).

### `scheme-script`

```scheme
(scheme-script)
(scheme-script procedure)
```

`scheme-script` is a parameter whose value is the procedure Chez Scheme's `--script` option calls to run a script. The engine has no such option.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (scheme-script))         ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`scheme-start`](#scheme-start).

### `scheme-program`

```scheme
(scheme-program)
(scheme-program procedure)
```

`scheme-program` is a parameter whose value is the procedure Chez Scheme's `--program` option calls. The engine has no such option.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (scheme-program))        ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`scheme-start`](#scheme-start).

## Identifiers made by the expander

### `current-generate-id`

```scheme
(current-generate-id)
(current-generate-id procedure)
```

`current-generate-id` is a parameter whose value is the procedure the expander uses to create the unique names of nongenerative records and of library bindings. It receives a symbol and returns a gensym.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (current-generate-id))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`gensym`](04-symbols.md#gensym), [`nongenerative`](../language/07-records.md#nongenerative).

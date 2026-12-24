# The foreign interface

The foreign interface lets Scheme call C functions, lets C call Scheme procedures, and lets a program read and write C data in memory. On ROSLIN its scope is limited. The engine is a static Linux program linked with musl, so it cannot load shared libraries, and the only C entries it registers are its own four, `scheme_box_output`, `scheme_box_poll`, `scheme_box_send` and `scheme_box_ask`, which the engine's prelude uses to define [`%box-out`](20-roslin-library.md#box-out), [`%box-poll`](20-roslin-library.md#box-poll), [`%box-send`](20-roslin-library.md#box-send) and [`%box-ask`](20-roslin-library.md#box-ask). Memory outside the heap and foreign data layouts work fully, and are useful for binary formats.

## Calling C

### `foreign-procedure`

```scheme
(foreign-procedure entry (param-type ...) result-type)
(foreign-procedure conv ... entry (param-type ...) result-type)
```

`foreign-procedure` creates a Scheme procedure that calls a C function. `entry` is the function's name as a string, or its address as an integer. The parameter and result types describe how values are converted. Examples are `int`, `unsigned-32`, `double`, `string` and `utf-8` (a string passed as a pointer to its bytes), `uptr` (an address), `scheme-object`, `void`, and ftype pointers such as `(* point)`.

A name is looked up among the entries registered with the C function `Sforeign_symbol` and those loaded by `load-shared-object`. The `!Scheme` engine is a static program. It registers its own four entries, `scheme_box_output`, `scheme_box_poll`, `scheme_box_send` and `scheme_box_ask`, which its prelude reaches this way, and it cannot load shared libraries.

Returns a procedure.

```scheme
(define box-send (foreign-procedure "scheme_box_send" (utf-8) boolean))
(procedure? box-send)                ; => #t
```

Errors: An entry that cannot be found raises a condition: `no entry for "name"`.

See also: [`foreign-entry?`](#foreign-entry), [`foreign-callable`](#foreign-callable), [`define-ftype`](#define-ftype).

### `foreign-callable`

```scheme
(foreign-callable conv ... procedure (param-type ...) result-type)
```

`foreign-callable` wraps a Scheme procedure so that C code can call it. Its value is a code object, and `foreign-callable-entry-point` returns the address to pass to C. The code object must be locked, or kept immobile, while C may call it.

Returns a code object.

```scheme
(define cb (foreign-callable (lambda (x) (* x 2)) (int) int))
(lock-object cb)
(define addr (foreign-callable-entry-point cb))
((foreign-procedure addr (int) int) 21)   ; => 42
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`foreign-callable-entry-point`](#foreign-callable-entry-point), [`foreign-procedure`](#foreign-procedure).

### `foreign-callable-entry-point`

```scheme
(foreign-callable-entry-point code)
```

`foreign-callable-entry-point` returns the machine address at which C can call a code object created by `foreign-callable`.

Returns a non-negative exact integer.

```scheme
(foreign-callable-entry-point cb)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-callable`](#foreign-callable), [`foreign-callable-code-object`](#foreign-callable-code-object).

### `foreign-callable-code-object`

```scheme
(foreign-callable-code-object int)
```

`foreign-callable-code-object` returns the code object whose entry point is the address `int`.

Returns a code object.

```scheme
(eq? cb (foreign-callable-code-object (foreign-callable-entry-point cb)))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-callable-entry-point`](#foreign-callable-entry-point).

### `foreign-entry?`

```scheme
(foreign-entry? string)
```

`foreign-entry?` returns `#t` when a foreign entry with the name `string` can be found.

Returns `#t` or `#f`.

```scheme
(foreign-entry? "scheme_box_poll")   ; => #t in the engine
(foreign-entry? "printf")            ; may be #f: the static engine has no dynamic symbol table
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-entry`](#foreign-entry-1), [`foreign-procedure`](#foreign-procedure).

### `foreign-entry`

```scheme
(foreign-entry string)
```

`foreign-entry` returns the address of the foreign entry named `string`.

Returns a non-negative exact integer.

```scheme
(foreign-entry "scheme_box_poll")
```

Errors: An unknown name raises a condition: `no entry for "name"`.

See also: [`foreign-entry?`](#foreign-entry), [`foreign-address-name`](#foreign-address-name).

### `foreign-address-name`

```scheme
(foreign-address-name address)
```

`foreign-address-name` returns the name of the foreign entry at an address, or `#f`.

Returns a string, or `#f`.

```scheme
(foreign-address-name (foreign-entry "scheme_box_poll"))   ; => "scheme_box_poll"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-entry`](#foreign-entry-1).

### `remove-foreign-entry`

```scheme
(remove-foreign-entry name)
```

`remove-foreign-entry` removes a registered foreign entry, so that later lookups of the name fail. Removing one of the engine's entries breaks the IDE.

Returns an unspecified value.

```scheme
; do not remove the engine's own entries
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-entry?`](#foreign-entry).

## Foreign memory

### `foreign-alloc`

```scheme
(foreign-alloc n)
```

`foreign-alloc` allocates `n` bytes of memory outside Scheme's heap, with the C library's `malloc`, and returns its address. The collector never touches this memory, so free it with `foreign-free`.

Returns an address, an exact integer.

```scheme
(define p (foreign-alloc 16))
(foreign-set! 'int p 0 1234)
(foreign-ref 'int p 0)               ; => 1234
(foreign-free p)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-free`](#foreign-free), [`foreign-ref`](#foreign-ref), [`foreign-set!`](#foreign-set).

### `foreign-free`

```scheme
(foreign-free address)
```

`foreign-free` frees memory allocated by `foreign-alloc`.

Returns an unspecified value.

```scheme
(foreign-free p)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-alloc`](#foreign-alloc).

### `foreign-ref`

```scheme
(foreign-ref type address offset)
```

`foreign-ref` reads a value of the foreign type `type`, a symbol such as `char`, `int`, `unsigned-8`, `integer-32`, `double-float`, `uptr` or `void*`, from memory at `address` plus `offset` bytes.

Returns the value read.

```scheme
(foreign-ref 'unsigned-8 p 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-set!`](#foreign-set), [`foreign-sizeof`](#foreign-sizeof).

### `foreign-set!`

```scheme
(foreign-set! type address offset value)
```

`foreign-set!` writes `value` as the foreign type `type` to memory at `address` plus `offset`.

Returns an unspecified value.

```scheme
(foreign-set! 'double-float p 8 2.5)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-ref`](#foreign-ref).

### `foreign-sizeof`

```scheme
(foreign-sizeof type)
```

`foreign-sizeof` returns the size in bytes of a foreign type, such as 4 for `int` and 8 for `void*` on ROSLIN's machines.

Returns a fixnum.

```scheme
(foreign-sizeof 'void*)              ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-alignof`](#foreign-alignof), [`ftype-sizeof`](#ftype-sizeof).

### `foreign-alignof`

```scheme
(foreign-alignof type)
```

`foreign-alignof` returns the alignment in bytes of a foreign type.

Returns a fixnum.

```scheme
(foreign-alignof 'double)            ; => 8
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`foreign-sizeof`](#foreign-sizeof).

## Foreign types

### `define-ftype`

```scheme
(define-ftype name ftype)
(define-ftype (name ftype) ...)
```

`define-ftype` defines a foreign type, which describes a C data layout such as a `struct`, `union`, `array`, `bits` or pointer `(* type)`, built from base types like `int`, `double` and `unsigned-8`. Ftypes are used with ftype pointers to read and write C data in memory.

Returns an unspecified value.

```scheme
(define-ftype point (struct [x double] [y double]))
(define pt (make-ftype-pointer point (foreign-alloc (ftype-sizeof point))))
(ftype-set! point (x) pt 3.0)
(ftype-ref point (x) pt)             ; => 3.0
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-ftype-pointer`](#make-ftype-pointer), [`ftype-ref`](#ftype-ref), [`ftype-sizeof`](#ftype-sizeof).

### `ftype-sizeof`

```scheme
(ftype-sizeof ftype-name)
```

`ftype-sizeof` returns the size in bytes of a foreign type defined with `define-ftype`.

Returns a fixnum.

```scheme
(define-ftype point (struct [x double] [y double]))
(ftype-sizeof point)                 ; => 16
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-ftype`](#define-ftype).

### `make-ftype-pointer`

```scheme
(make-ftype-pointer ftype-name address)
```

`make-ftype-pointer` creates an ftype pointer, which is a Scheme object that points to C data of the given foreign type at `address`.

Returns an ftype pointer.

```scheme
(make-ftype-pointer point (foreign-alloc 16))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-ftype`](#define-ftype), [`ftype-pointer-address`](#ftype-pointer-address).

### `make-ftype-scheme-object-pointer`

```scheme
(make-ftype-scheme-object-pointer ftype-name obj)
(make-ftype-scheme-object-pointer ftype-name obj offset)
```

`make-ftype-scheme-object-pointer` creates an ftype pointer into the data of a Scheme object, such as a bytevector, at `offset` bytes. The collector keeps the pointer valid when the object moves.

Returns an ftype pointer.

```scheme
(define bv (make-bytevector 16 0))
(define pt (make-ftype-scheme-object-pointer point bv))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-scheme-object-pointer?`](#ftype-scheme-object-pointer), [`make-ftype-pointer`](#make-ftype-pointer).

### `ftype-pointer?`

```scheme
(ftype-pointer? obj)
(ftype-pointer? ftype-name obj)
```

`ftype-pointer?` returns `#t` when `obj` is an ftype pointer, of the given ftype when one is named.

Returns `#t` or `#f`.

```scheme
(ftype-pointer? point pt)            ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-ftype-pointer`](#make-ftype-pointer).

### `ftype-scheme-object-pointer?`

```scheme
(ftype-scheme-object-pointer? obj)
(ftype-scheme-object-pointer? ftype-name obj)
```

`ftype-scheme-object-pointer?` returns `#t` when `obj` is an ftype pointer into a Scheme object, of the given ftype when one is named.

Returns `#t` or `#f`.

```scheme
(ftype-scheme-object-pointer? pt)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-ftype-scheme-object-pointer`](#make-ftype-scheme-object-pointer).

### `ftype-scheme-object-pointer-object`

```scheme
(ftype-scheme-object-pointer-object fptr)
```

`ftype-scheme-object-pointer-object` returns the Scheme object an ftype pointer points into.

Returns an object.

```scheme
(ftype-scheme-object-pointer-object pt)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-ftype-scheme-object-pointer`](#make-ftype-scheme-object-pointer).

### `ftype-scheme-object-pointer-offset`

```scheme
(ftype-scheme-object-pointer-offset fptr)
```

`ftype-scheme-object-pointer-offset` returns the offset in bytes of an ftype pointer into its Scheme object.

Returns an exact integer.

```scheme
(ftype-scheme-object-pointer-offset pt)   ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-ftype-scheme-object-pointer`](#make-ftype-scheme-object-pointer).

### `ftype-pointer-address`

```scheme
(ftype-pointer-address fptr)
```

`ftype-pointer-address` returns the address an ftype pointer points to.

Returns an exact integer.

```scheme
(ftype-pointer-address pt)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-ftype-pointer`](#make-ftype-pointer).

### `ftype-pointer-null?`

```scheme
(ftype-pointer-null? fptr)
```

`ftype-pointer-null?` returns `#t` when an ftype pointer's address is 0.

Returns `#t` or `#f`.

```scheme
(ftype-pointer-null? (make-ftype-pointer point 0))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ftype-pointer-address`](#ftype-pointer-address).

### `ftype-pointer=?`

```scheme
(ftype-pointer=? fptr1 fptr2)
```

`ftype-pointer=?` returns `#t` when two ftype pointers have the same address.

Returns `#t` or `#f`.

```scheme
(ftype-pointer=? pt pt)              ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ftype-pointer-address`](#ftype-pointer-address).

### `ftype-pointer-ftype`

```scheme
(ftype-pointer-ftype fptr)
```

`ftype-pointer-ftype` returns the description of the foreign type an ftype pointer points to.

Returns a symbol or a list.

```scheme
(ftype-pointer-ftype pt)             ; => (struct (x double) (y double))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`define-ftype`](#define-ftype).

### `ftype-pointer->sexpr`

```scheme
(ftype-pointer->sexpr fptr)
```

`ftype-pointer->sexpr` returns a Scheme representation of the C data an ftype pointer points to, as nested lists of field names and values.

Returns an object.

```scheme
(ftype-pointer->sexpr pt)            ; => (struct [x 3.0] [y 0.0]) or similar
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ftype-ref`](#ftype-ref).

### `ftype-ref`

```scheme
(ftype-ref ftype-name (accessor ...) fptr)
(ftype-ref ftype-name (accessor ...) fptr index)
```

`ftype-ref` reads a field of the C data an ftype pointer points to. The accessors name struct fields, union members and array indexes, in order, to reach the field. `index` steps over whole objects, as C's `p[i]` does.

Returns the field's value.

```scheme
(ftype-ref point (y) pt)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-set!`](#ftype-set), [`ftype-&ref`](#ftype-ref-1).

### `ftype-set!`

```scheme
(ftype-set! ftype-name (accessor ...) fptr value)
(ftype-set! ftype-name (accessor ...) fptr index value)
```

`ftype-set!` writes a field of the C data an ftype pointer points to.

Returns an unspecified value.

```scheme
(ftype-set! point (y) pt 4.0)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-ref`](#ftype-ref).

### `ftype-&ref`

```scheme
(ftype-&ref ftype-name (accessor ...) fptr)
(ftype-&ref ftype-name (accessor ...) fptr index)
```

`ftype-&ref` returns an ftype pointer to a field, as C's `&p->field` does.

Returns an ftype pointer.

```scheme
(ftype-&ref point (y) pt)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-ref`](#ftype-ref).

### `ftype-any-ref`

```scheme
(ftype-any-ref ftype-name (accessor ...) fptr)
```

`ftype-any-ref` is like `ftype-ref`, but accepts a pointer of any ftype and checks the type at run time instead of at expansion time.

Returns the field's value.

```scheme
(ftype-any-ref point (x) pt)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-ref`](#ftype-ref).

### `ftype-any-set!`

```scheme
(ftype-any-set! ftype-name (accessor ...) fptr value)
```

`ftype-any-set!` is like `ftype-set!`, with the type checked at run time.

Returns an unspecified value.

```scheme
(ftype-any-set! point (x) pt 1.0)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-set!`](#ftype-set).

### `ftype-guardian`

```scheme
(ftype-guardian ftype-name)
```

`ftype-guardian` creates a guardian for ftype pointers to data that starts with a reference count, of type `uptr`. A pointer registered with it is added to its queue when it becomes unreachable and its count is zero, so the C data can then be freed.

Returns a guardian.

```scheme
(define-ftype rc (struct [count uptr] [data int]))
(define g (ftype-guardian rc))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-guardian`](15-storage-management.md#make-guardian), [`ftype-locked-decr!`](#ftype-locked-decr).

## Locks in foreign memory

### `ftype-init-lock!`

```scheme
(ftype-init-lock! ftype-name (accessor ...) fptr)
```

`ftype-init-lock!` initialises a field of type `uptr` as an unlocked spin lock, for locking between threads or with C code.

Returns an unspecified value.

```scheme
(define-ftype locked (struct [lock uptr] [n int]))
(ftype-init-lock! locked (lock) lp)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-lock!`](#ftype-lock), [`ftype-spin-lock!`](#ftype-spin-lock), [`ftype-unlock!`](#ftype-unlock).

### `ftype-lock!`

```scheme
(ftype-lock! ftype-name (accessor ...) fptr)
```

`ftype-lock!` tries once to take a spin lock initialised by `ftype-init-lock!`, and returns `#t` if it succeeded.

Returns `#t` or `#f`.

```scheme
(ftype-lock! locked (lock) lp)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-spin-lock!`](#ftype-spin-lock).

### `ftype-spin-lock!`

```scheme
(ftype-spin-lock! ftype-name (accessor ...) fptr)
```

`ftype-spin-lock!` takes a spin lock, trying until it succeeds.

Returns an unspecified value.

```scheme
(ftype-spin-lock! locked (lock) lp)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-unlock!`](#ftype-unlock).

### `ftype-unlock!`

```scheme
(ftype-unlock! ftype-name (accessor ...) fptr)
```

`ftype-unlock!` releases a spin lock.

Returns an unspecified value.

```scheme
(ftype-unlock! locked (lock) lp)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-lock!`](#ftype-lock).

### `ftype-locked-incr!`

```scheme
(ftype-locked-incr! ftype-name (accessor ...) fptr)
```

`ftype-locked-incr!` adds 1 to an integer field atomically, and returns `#t` when the result is zero.

Returns `#t` or `#f`.

```scheme
(ftype-locked-incr! rc (count) p)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-locked-decr!`](#ftype-locked-decr).

### `ftype-locked-decr!`

```scheme
(ftype-locked-decr! ftype-name (accessor ...) fptr)
```

`ftype-locked-decr!` subtracts 1 from an integer field atomically, and returns `#t` when the result is zero.

Returns `#t` or `#f`.

```scheme
(ftype-locked-decr! rc (count) p)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`ftype-locked-incr!`](#ftype-locked-incr).

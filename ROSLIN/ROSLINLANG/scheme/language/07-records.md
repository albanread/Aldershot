# Records

A record is an object with named fields, of a type the program defines. Records are how Scheme programs define their own data types. Chez Scheme provides the three R6RS layers (syntactic, procedural and inspection) and its own older forms.

A record type is described by a record-type descriptor (rtd). The way its constructor works is described by a record-constructor descriptor (rcd). The syntactic layer creates both for you.

## Defining record types

### `define-record-type`

```scheme
(define-record-type name clause ...)
(define-record-type (name constructor predicate) clause ...)
```

`define-record-type` defines a new record type, a kind of object with named fields. The first form names the constructor `make-name` and the predicate `name?`. The second form gives both names explicitly.

The clauses are `fields`, `parent`, `protocol`, `sealed`, `opaque`, `nongenerative`, `parent-rtd`, and Chez Scheme's own clauses for equality and hashing are set with `record-type-equal-procedure` after the definition. Each clause may appear at most once.

For each field, an accessor `name-field` is defined, and for each mutable field a mutator `name-field-set!`, unless the `fields` clause names them.

`name` is also bound, as a keyword, to information about the type, which `record-type-descriptor` and `record-constructor-descriptor` read.

Returns an unspecified value.

```scheme
(define-record-type point (fields x (mutable y)))
(define p (make-point 1 2))
(point? p)                           ; => #t
(point-x p)                          ; => 1
(point-y-set! p 5)
(point-y p)                          ; => 5
p                                    ; prints #[#{point ...} 1 5]
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`fields`](#fields), [`parent`](#parent), [`protocol`](#protocol), [`define-record`](#define-record), [`record-type-descriptor`](#record-type-descriptor).

### `fields`

```scheme
(fields field-spec ...)
field-spec: name | (immutable name) | (immutable name accessor) | (mutable name) | (mutable name accessor mutator)
```

`fields` is a clause of `define-record-type`. It lists the record's fields in order. A bare name declares an immutable field. A mutator is defined for each `mutable` field. When accessor or mutator names are not given, they are formed from the record and field names.

```scheme
(define-record-type account (fields id (mutable balance)))
(define a (make-account 7 100))
(account-balance-set! a 150)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-record-type`](#define-record-type), [`mutable`](#mutable), [`immutable`](#immutable).

### `mutable`

```scheme
(mutable name)
(mutable name accessor mutator)
```

`mutable` marks a field of a `fields` clause as one that can be changed. A mutator is defined for it.

```scheme
(define-record-type cell (fields (mutable value get-value set-value!)))
(define c (make-cell 1))
(set-value! c 2)
(get-value c)                        ; => 2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`fields`](#fields), [`immutable`](#immutable).

### `immutable`

```scheme
(immutable name)
(immutable name accessor)
```

`immutable` marks a field of a `fields` clause as one that cannot be changed after construction. Only an accessor is defined for it.

```scheme
(define-record-type pt (fields (immutable x pt-x-of)))
(pt-x-of (make-pt 3))                ; => 3
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`fields`](#fields), [`mutable`](#mutable).

### `parent`

```scheme
(parent parent-name)
```

`parent` is a clause of `define-record-type`. It makes the new type a subtype of `parent-name`, another record type defined with `define-record-type`. The new type has the parent's fields first, then its own. The parent's predicate and accessors work on records of the new type.

```scheme
(define-record-type animal (fields name))
(define-record-type dog (parent animal) (fields breed))
(define d (make-dog "Rex" "collie"))
(animal-name d)                      ; => "Rex"
(animal? d)                          ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`parent-rtd`](#parent-rtd), [`protocol`](#protocol), [`define-record-type`](#define-record-type).

### `protocol`

```scheme
(protocol expression)
```

`protocol` is a clause of `define-record-type`. `expression` evaluates to a procedure that receives the raw constructor, or for a subtype a procedure that builds the parent's part, and returns the constructor that becomes `make-name`. It lets a constructor take other arguments, check them, or supply defaults.

```scheme
(define-record-type range (fields lo hi)
  (protocol (lambda (new) (lambda (lo hi) (assert (<= lo hi)) (new lo hi)))))
(make-range 1 5)
(define-record-type range3 (parent range) (fields step)
  (protocol (lambda (pnew) (lambda (lo hi) ((pnew lo hi) 1)))))
(range3-step (make-range3 0 10))     ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-record-type`](#define-record-type), [`parent`](#parent).

### `sealed`

```scheme
(sealed boolean)
```

`sealed` is a clause of `define-record-type`. `(sealed #t)` forbids subtypes of the new type. The compiler can then make the predicate faster.

```scheme
(define-record-type token (sealed #t) (fields kind text))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`opaque`](#opaque), [`define-record-type`](#define-record-type).

### `opaque`

```scheme
(opaque boolean)
```

`opaque` is a clause of `define-record-type`. `(opaque #t)` hides the record's type from inspection, so `record?` returns `#f` for its instances and `record-rtd` rejects them.

```scheme
(define-record-type secret (opaque #t) (fields key))
(record? (make-secret 1))            ; => #f
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`sealed`](#sealed), [`record?`](#record).

### `nongenerative`

```scheme
(nongenerative)
(nongenerative uid)
```

`nongenerative` is a clause of `define-record-type`. Normally each evaluation of a `define-record-type` form creates a new, distinct type. With `nongenerative`, the type has the unique name `uid` (a symbol), and evaluating the definition again produces the same type, provided the fields and other attributes agree. Without a `uid`, one is generated from the form.

This matters when a file is loaded twice, or when data written with `fasl-write` is read back by another run.

```scheme
(define-record-type colour (nongenerative colour-v1) (fields r g b))
```

Errors: Redefining a nongenerative type with a different shape raises a condition: `incompatible record type`.

See also: [`define-record-type`](#define-record-type), [`record-type-uid`](#record-type-uid), [`require-nongenerative-clause`](#require-nongenerative-clause).

### `parent-rtd`

```scheme
(parent-rtd rtd rcd)
```

`parent-rtd` is a clause of `define-record-type`, used in place of `parent` when the parent type is known only as a record-type descriptor `rtd` and constructor descriptor `rcd`, for example one made with `make-record-type-descriptor`.

```scheme
(define base-rtd (make-record-type-descriptor 'base #f #f #f #f '#((immutable a))))
(define base-rcd (make-record-constructor-descriptor base-rtd #f #f))
(define-record-type derived (parent-rtd base-rtd base-rcd) (fields b))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`parent`](#parent), [`make-record-type-descriptor`](#make-record-type-descriptor).

### `record-type-descriptor`

```scheme
(record-type-descriptor record-name)
```

As syntax, `(record-type-descriptor record-name)` returns the record-type descriptor (rtd) of a type defined with `define-record-type`. An rtd is the object that describes a record type, and is what the procedural and inspection layers work with.

The `(chezscheme csv7)` compatibility library has a procedure of this name that returns the rtd of a record instance. In the interaction environment it is [`csv7:record-type-descriptor`](#csv7record-type-descriptor), and the main environment's name for it is `record-rtd`.

Returns a record-type descriptor.

```scheme
(define-record-type point (fields x y))
(record-type-name (record-type-descriptor point))   ; => point
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`record-constructor-descriptor`](#record-constructor-descriptor), [`record-rtd`](#record-rtd), [`type-descriptor`](#type-descriptor).

### `record-constructor-descriptor`

```scheme
(record-constructor-descriptor record-name)
```

`record-constructor-descriptor` returns the record-constructor descriptor (rcd) of a type defined with `define-record-type`. An rcd describes how the type's constructor is built, including its protocol.

Returns a record-constructor descriptor.

```scheme
(define-record-type point (fields x y))
((record-constructor (record-constructor-descriptor point)) 1 2)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`record-type-descriptor`](#record-type-descriptor), [`record-constructor`](#record-constructor).

## Chez Scheme's record definitions

### `define-record`

```scheme
(define-record name (field ...))
(define-record name parent-name (field ...) ((field init) ...) (option ...))
```

`define-record` is Chez Scheme's own record definition. It defines `make-name`, which takes one argument for each field of the first list, `name?`, and for each field an accessor `name-field` and a mutator `set-name-field!`. Fields are mutable unless declared `(immutable field)`.

The optional second list gives fields that the constructor fills from `init` expressions. The options include `(prefix "string")` to change the prefix of the defined names, `(constructor name)` and `(predicate name)`.

Returns an unspecified value.

```scheme
(define-record point (x y))
(define p (make-point 3 4))
(set-point-x! p 10)
(point-x p)                          ; => 10
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-record-type`](#define-record-type), [`define-structure`](#define-structure), [`constructor`](#constructor), [`predicate`](#predicate), [`prefix`](08-libraries-and-modules.md#prefix).

### `define-structure`

```scheme
(define-structure (name field ...))
(define-structure (name field ...) ((field init) ...))
```

`define-structure` is an older Chez Scheme form, kept for compatibility. It defines `make-name`, `name?`, `name-field` and `set-name-field!`, like `define-record`. The second form adds fields that are initialised from expressions.

Returns an unspecified value.

```scheme
(define-structure (pair2 a b))
(pair2-a (make-pair2 1 2))           ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-record`](#define-record).

### `constructor`

```scheme
(constructor name)
```

`constructor` is an option of `define-record`. It gives the constructor the name `name` in place of `make-record-name`.

```scheme
(define-record point (x y) () ((constructor new-point)))
(point-x (new-point 1 2))            ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-record`](#define-record), [`predicate`](#predicate), [`prefix`](08-libraries-and-modules.md#prefix).

### `predicate`

```scheme
(predicate name)
```

`predicate` is an option of `define-record`. It gives the type predicate the name `name` in place of `record-name?`.

```scheme
(define-record point (x y) () ((predicate is-point?)))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-record`](#define-record), [`constructor`](#constructor).

### `type-descriptor`

```scheme
(type-descriptor name)
```

`type-descriptor` returns the record-type descriptor of a record type defined with `define-record-type` or Chez Scheme's `define-record`.

Returns a record-type descriptor.

```scheme
(define-record point (x y))
(record-type-name (type-descriptor point))   ; => point
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`record-type-descriptor`](#record-type-descriptor), [`define-record`](#define-record).

## The procedural layer

### `make-record-type-descriptor`

```scheme
(make-record-type-descriptor name parent uid sealed? opaque? fields)
```

`make-record-type-descriptor` creates a record type procedurally. `name` is a symbol. `parent` is an rtd or `#f`. `uid` is a symbol for a nongenerative type, or `#f`. `sealed?` and `opaque?` are booleans. `fields` is a vector of field specifications, each `(mutable name)` or `(immutable name)`.

| Operand | Meaning |
|---|---|
| `name` | a symbol naming the type |
| `parent` | the parent's rtd, or `#f` |
| `uid` | a symbol for a nongenerative type, or `#f` |
| `sealed?` | `#t` to forbid subtypes |
| `opaque?` | `#t` to hide the type from inspection |
| `fields` | a vector of `(mutable name)` and `(immutable name)` lists |

Returns a record-type descriptor.

```scheme
(define rtd (make-record-type-descriptor 'pt #f #f #f #f '#((immutable x) (mutable y))))
(define rcd (make-record-constructor-descriptor rtd #f #f))
(define make-pt (record-constructor rcd))
((record-accessor rtd 1) (make-pt 1 2))   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-record-constructor-descriptor`](#make-record-constructor-descriptor), [`record-constructor`](#record-constructor), [`record-accessor`](#record-accessor).

### `record-type-descriptor?`

```scheme
(record-type-descriptor? obj)
```

`record-type-descriptor?` returns `#t` when `obj` is a record-type descriptor.

Returns `#t` or `#f`.

```scheme
(record-type-descriptor? (make-record-type-descriptor 't #f #f #f #f '#()))   ; => #t
```

See also: [`make-record-type-descriptor`](#make-record-type-descriptor).

### `make-record-constructor-descriptor`

```scheme
(make-record-constructor-descriptor rtd parent-rcd protocol)
```

`make-record-constructor-descriptor` creates a constructor descriptor for `rtd`. `parent-rcd` is the parent type's constructor descriptor, or `#f` for the default. `protocol` is a protocol procedure, as in the `protocol` clause, or `#f` for the default constructor, which takes one argument for each field.

Returns a record-constructor descriptor.

```scheme
(define rtd (make-record-type-descriptor 'v #f #f #f #f '#((immutable a))))
(define rcd (make-record-constructor-descriptor rtd #f #f))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-constructor`](#record-constructor), [`protocol`](#protocol).

### `record-constructor-descriptor?`

```scheme
(record-constructor-descriptor? obj)
```

`record-constructor-descriptor?` returns `#t` when `obj` is a record-constructor descriptor.

Returns `#t` or `#f`.

```scheme
(define-record-type p (fields x))
(record-constructor-descriptor? (record-constructor-descriptor p))   ; => #t
```

See also: [`make-record-constructor-descriptor`](#make-record-constructor-descriptor).

### `record-constructor`

```scheme
(record-constructor rcd)
```

`record-constructor` returns the constructor procedure described by a record-constructor descriptor. In Chez Scheme it also accepts an rtd, and then returns a constructor that takes one argument for each field.

Returns a procedure.

```scheme
(define rtd (make-record-type-descriptor 'v #f #f #f #f '#((immutable a))))
((record-constructor rtd) 1)
```

See also: [`make-record-constructor-descriptor`](#make-record-constructor-descriptor), [`record-predicate`](#record-predicate).

### `record-predicate`

```scheme
(record-predicate rtd)
```

`record-predicate` returns a procedure of one argument that returns `#t` for records of the type `rtd` or of its subtypes.

Returns a procedure.

```scheme
(define rtd (make-record-type-descriptor 'v #f #f #f #f '#()))
((record-predicate rtd) 5)           ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-constructor`](#record-constructor), [`record?`](#record).

### `record-accessor`

```scheme
(record-accessor rtd index)
```

`record-accessor` returns a procedure that reads field `index` of records of type `rtd`. Fields are numbered from 0 among the type's own fields, not counting the parent's. Chez Scheme also accepts the field's name, a symbol, in place of the index.

Returns a procedure.

```scheme
(define rtd (make-record-type-descriptor 'v #f #f #f #f '#((immutable a))))
((record-accessor rtd 0) ((record-constructor rtd) 'hello))   ; => hello
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-mutator`](#record-mutator), [`record-type-field-names`](#record-type-field-names).

### `record-mutator`

```scheme
(record-mutator rtd index)
```

`record-mutator` returns a procedure of two arguments that sets field `index` of a record of type `rtd`. The field must be mutable.

Returns a procedure.

```scheme
(define rtd (make-record-type-descriptor 'v #f #f #f #f '#((mutable a))))
(define r ((record-constructor rtd) 1))
((record-mutator rtd 0) r 2)
```

Errors: Asking for a mutator of an immutable field raises a condition of type `&assertion`.

See also: [`record-accessor`](#record-accessor), [`record-field-mutable?`](#record-field-mutable).

## Inspecting records

### `record?`

```scheme
(record? obj)
(record? obj rtd)
```

With one argument, `record?` returns `#t` when `obj` is a record whose type is not opaque. With an rtd as the second argument, a Chez Scheme extension, it returns `#t` when `obj` is a record of that type or one of its subtypes, opaque or not.

Returns `#t` or `#f`.

```scheme
(define-record-type point (fields x))
(record? (make-point 1))             ; => #t
(record? (make-point 1) (record-type-descriptor point))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-rtd`](#record-rtd), [`record-instance?`](#record-instance), [`opaque`](#opaque).

### `record-instance?`

```scheme
(record-instance? record rtd)
```

`record-instance?` returns `#t` when `record` is an instance of `rtd` or of one of its subtypes. Unlike `record?`, its first argument must already be known to be a record.

Returns `#t` or `#f`.

```scheme
(define-record-type point (fields x))
(record-instance? (make-point 1) (record-type-descriptor point))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record?`](#record).

### `record-rtd`

```scheme
(record-rtd record)
```

`record-rtd` returns the record-type descriptor of a record that is not opaque.

Returns a record-type descriptor.

```scheme
(define-record-type point (fields x))
(record-type-name (record-rtd (make-point 1)))   ; => point
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-descriptor`](#record-type-descriptor), [`record?`](#record).

### `record-type-name`

```scheme
(record-type-name rtd)
```

`record-type-name` returns the name of a record type, as a symbol. (The name in the `(chezscheme csv7)` library returns it as a string.)

Returns a symbol.

```scheme
(record-type-name (make-record-type-descriptor 'node #f #f #f #f '#()))   ; => node
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-uid`](#record-type-uid), [`record-rtd`](#record-rtd).

### `record-type-parent`

```scheme
(record-type-parent rtd)
```

`record-type-parent` returns the rtd of a record type's parent, or `#f` when it has none.

Returns an object.

```scheme
(record-type-parent (make-record-type-descriptor 'node #f #f #f #f '#()))   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`parent`](#parent).

### `record-type-uid`

```scheme
(record-type-uid rtd)
```

`record-type-uid` returns the unique name of a record type, which is the `uid` of a nongenerative type or a gensym generated for a generative one.

Returns a symbol.

```scheme
(define-record-type colour (nongenerative colour-v1) (fields r))
(record-type-uid (record-type-descriptor colour))   ; => colour-v1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`nongenerative`](#nongenerative).

### `record-type-generative?`

```scheme
(record-type-generative? rtd)
```

`record-type-generative?` returns `#t` when the type is generative, that is, created anew each time its definition is evaluated.

Returns `#t` or `#f`.

```scheme
(record-type-generative? (make-record-type-descriptor 'n #f #f #f #f '#()))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`nongenerative`](#nongenerative).

### `record-type-sealed?`

```scheme
(record-type-sealed? rtd)
```

`record-type-sealed?` returns `#t` when the record type was declared sealed.

Returns `#t` or `#f`.

```scheme
(record-type-sealed? (make-record-type-descriptor 'n #f #f #t #f '#()))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sealed`](#sealed).

### `record-type-opaque?`

```scheme
(record-type-opaque? rtd)
```

`record-type-opaque?` returns `#t` when the record type was declared opaque.

Returns `#t` or `#f`.

```scheme
(record-type-opaque? (make-record-type-descriptor 'n #f #f #f #t '#()))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`opaque`](#opaque).

### `record-type-field-names`

```scheme
(record-type-field-names rtd)
```

`record-type-field-names` returns a vector of the names, as symbols, of the type's own fields, not counting the parent's. (The name in the `(chezscheme csv7)` library returns a list of all the fields.)

Returns a vector of symbols.

```scheme
(record-type-field-names (make-record-type-descriptor 'p #f #f #f #f '#((immutable x) (mutable y))))
; => #(x y)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`csv7:record-type-field-decls`](#csv7record-type-field-decls), [`record-accessor`](#record-accessor).

### `record-field-mutable?`

```scheme
(record-field-mutable? rtd index)
```

`record-field-mutable?` returns `#t` when field `index` of the type's own fields is mutable. Chez Scheme accepts a field name in place of the index.

Returns `#t` or `#f`.

```scheme
(record-field-mutable? (make-record-type-descriptor 'p #f #f #f #f '#((mutable y))) 0)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-mutator`](#record-mutator).

### `record-type-has-named-fields?`

```scheme
(record-type-has-named-fields? rtd)
```

`record-type-has-named-fields?` returns `#t` when the record type's fields have names. A type made with an integer field count in place of a field vector has anonymous fields.

Returns `#t` or `#f`.

```scheme
(record-type-has-named-fields? (make-record-type-descriptor 'p #f #f #f #f '#((mutable y))))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-field-names`](#record-type-field-names).

## Printing, reading, equality and hashing

### `record-writer`

```scheme
(record-writer rtd)
(record-writer rtd procedure)
```

`record-writer` reads or sets the procedure that prints records of type `rtd`. The procedure takes the record, a port and a procedure to write the record's parts with, and writes the record's printed form. Setting it to `#f` restores the default, which prints `#[name field ...]`.

Returns the writer, or an unspecified value when setting.

```scheme
(define-record-type point (fields x y))
(record-writer (record-type-descriptor point)
  (lambda (r p wr) (display "#<point " p) (wr (point-x r) p) (display " " p) (wr (point-y r) p) (display ">" p)))
(make-point 1 2)                     ; prints #<point 1 2>
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`print-record`](../library/10-reading-and-writing.md#print-record), [`record-reader`](#record-reader).

### `record-reader`

```scheme
(record-reader name)
(record-reader name rtd)
```

`record-reader` reads or sets the record type that the reader uses for the syntax `#[name field ...]`. With an rtd, records written in that form are read back as records of the type. Passing `#f` removes the association.

Returns the rtd, or an unspecified value when setting.

```scheme
(define-record-type point (nongenerative point-v1) (fields x y))
(record-reader 'point (record-type-descriptor point))
```

See also: [`record-writer`](#record-writer).

### `record-type-equal-procedure`

```scheme
(record-type-equal-procedure rtd)
(record-type-equal-procedure rtd procedure)
```

`record-type-equal-procedure` reads or sets how `equal?` compares records of type `rtd`. The procedure takes the two records and an `equal?` procedure to compare their parts, and returns `#t` or `#f`. `#f` means records of the type are compared with `eq?`.

Returns the procedure, or an unspecified value when setting.

```scheme
(define-record-type point (fields x y))
(record-type-equal-procedure (record-type-descriptor point)
  (lambda (a b eql?) (and (eql? (point-x a) (point-x b)) (eql? (point-y a) (point-y b)))))
(equal? (make-point 1 2) (make-point 1 2))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-hash-procedure`](#record-type-hash-procedure), [`default-record-equal-procedure`](#default-record-equal-procedure).

### `record-type-hash-procedure`

```scheme
(record-type-hash-procedure rtd)
(record-type-hash-procedure rtd procedure)
```

`record-type-hash-procedure` reads or sets how `equal-hash` hashes records of type `rtd`. The procedure takes the record and a hash procedure for its parts, and returns an exact non-negative integer. Records that are `equal?` must have the same hash.

Returns the procedure, or an unspecified value when setting.

```scheme
(define-record-type point (fields x y))
(record-type-hash-procedure (record-type-descriptor point)
  (lambda (r hash) (+ (hash (point-x r)) (* 31 (hash (point-y r))))))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-equal-procedure`](#record-type-equal-procedure).

### `record-equal-procedure`

```scheme
(record-equal-procedure record1 record2)
```

`record-equal-procedure` returns the equality procedure that `equal?` would use to compare two records, or `#f` when there is none and the records are compared with `eq?`. The procedure comes from the record types' `record-type-equal-procedure` settings or from `default-record-equal-procedure`.

Returns a procedure, or `#f`.

```scheme
(define-record-type p (fields x))
(record-equal-procedure (make-p 1) (make-p 1))   ; => #f by default
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-equal-procedure`](#record-type-equal-procedure), [`default-record-equal-procedure`](#default-record-equal-procedure).

### `record-hash-procedure`

```scheme
(record-hash-procedure record)
```

`record-hash-procedure` returns the hash procedure that `equal-hash` would use for `record`, or `#f` when there is none.

Returns a procedure, or `#f`.

```scheme
(define-record-type p (fields x))
(record-hash-procedure (make-p 1))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-hash-procedure`](#record-type-hash-procedure), [`equal-hash`](../library/08-boxes-hashtables-and-enumerations.md#equal-hash).

### `default-record-equal-procedure`

```scheme
(default-record-equal-procedure)
(default-record-equal-procedure procedure)
```

`default-record-equal-procedure` is a parameter. Its value, `#f` or a procedure like those of `record-type-equal-procedure`, is used to compare records whose types have no equality procedure. The default, `#f`, compares them with `eq?`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(default-record-equal-procedure)     ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-equal-procedure`](#record-type-equal-procedure), [`default-record-hash-procedure`](#default-record-hash-procedure).

### `default-record-hash-procedure`

```scheme
(default-record-hash-procedure)
(default-record-hash-procedure procedure)
```

`default-record-hash-procedure` is a parameter. Its value, `#f` or a hash procedure, is used to hash records whose types have no hash procedure.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(default-record-hash-procedure)      ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-hash-procedure`](#record-type-hash-procedure).

### `require-nongenerative-clause`

```scheme
(require-nongenerative-clause)
(require-nongenerative-clause obj)
```

`require-nongenerative-clause` is a parameter. When it is true, a `define-record-type` without a `nongenerative` clause is a syntax error. The default is `#f`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(require-nongenerative-clause)       ; => #f
```

See also: [`nongenerative`](#nongenerative).

## The older procedural interface

These procedures belong to Chez Scheme's compatibility library `(chezscheme csv7)`. The interaction environment, where the REPL and `!Scheme` programs run, does not bind their plain names. Instead it binds each one under its name with the prefix `csv7:`, such as `csv7:record-field-accessor`. A library or program that imports `(chezscheme csv7)` can use the plain names, and `(import (prefix (chezscheme csv7) old:))` gives them another prefix. `record-type-descriptor`, `record-type-name`, `record-type-field-names` and `record-field-mutable?` of that library share their names with procedures of the main environment but return different results, so they have their own entries below.

### `make-record-type`

```scheme
(make-record-type type-name fields)
(make-record-type parent type-name fields)
```

`make-record-type` is Chez Scheme's older procedural interface. `type-name` is a string or symbol, and `fields` is a list of field names or of `(mutable name)` and `(immutable name)` lists. It returns an rtd, which is used with `record-constructor`, `record-predicate`, `csv7:record-field-accessor` and the other older procedures.

Returns a record-type descriptor.

```scheme
(define rtd (make-record-type "pt" '(x y)))
((csv7:record-field-accessor rtd 'x) ((record-constructor rtd) 1 2))   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-record-type-descriptor`](#make-record-type-descriptor), [`csv7:record-field-accessor`](#csv7record-field-accessor).

### `csv7:record-field-accessor`

```scheme
(csv7:record-field-accessor rtd field)
```

`csv7:record-field-accessor` is `record-field-accessor` of the older interface, the library `(chezscheme csv7)`. `field` is a field's name or its index, counting the parent's fields. It returns an accessor procedure.

Returns a procedure.

```scheme
(define rtd (make-record-type "pt" '(x y)))
((csv7:record-field-accessor rtd 'y) ((record-constructor rtd) 1 2))   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`csv7:record-field-mutator`](#csv7record-field-mutator), [`record-accessor`](#record-accessor).

### `csv7:record-field-mutator`

```scheme
(csv7:record-field-mutator rtd field)
```

`csv7:record-field-mutator` is `record-field-mutator` of the older interface, the library `(chezscheme csv7)`. It returns a mutator procedure for the field named or numbered by `field`.

Returns a procedure.

```scheme
(define rtd (make-record-type "pt" '(x y)))
(define r ((record-constructor rtd) 1 2))
((csv7:record-field-mutator rtd 'x) r 9)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`csv7:record-field-accessor`](#csv7record-field-accessor), [`record-mutator`](#record-mutator).

### `csv7:record-field-accessible?`

```scheme
(csv7:record-field-accessible? rtd field)
```

`csv7:record-field-accessible?` is `record-field-accessible?` of the older interface, the library `(chezscheme csv7)`. It returns `#t` when the field can be read, that is, when the compiler has not removed it as unused.

Returns `#t` or `#f`.

```scheme
(csv7:record-field-accessible? (make-record-type "pt" '(x)) 'x)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`csv7:record-field-accessor`](#csv7record-field-accessor).

### `csv7:record-type-field-decls`

```scheme
(csv7:record-type-field-decls rtd)
```

`csv7:record-type-field-decls` is `record-type-field-decls` of the older interface, the library `(chezscheme csv7)`. It returns a list of the declarations of all the type's fields, each a list of the mutability, the field's representation type and its name.

Returns a list.

```scheme
(csv7:record-type-field-decls (make-record-type "pt" '(x)))   ; => ((mutable scheme-object x))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-field-names`](#record-type-field-names).

### `csv7:record-type-symbol`

```scheme
(csv7:record-type-symbol rtd)
```

`csv7:record-type-symbol` is `record-type-symbol` of the older interface, the library `(chezscheme csv7)`. It returns the type's unique symbol, as `record-type-uid` does.

Returns a symbol.

```scheme
(symbol? (csv7:record-type-symbol (make-record-type "pt" '(x))))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`record-type-uid`](#record-type-uid).

### `csv7:record-type-descriptor`

```scheme
(csv7:record-type-descriptor record)
```

`csv7:record-type-descriptor` is `record-type-descriptor` of the older interface. It is a procedure, and returns the record-type descriptor of a record instance, as `record-rtd` does.

Returns a record-type descriptor.

```scheme
(define rtd (make-record-type "pt" '(x y)))
(eq? (csv7:record-type-descriptor ((record-constructor rtd) 1 2)) rtd)   ; => #t
```

Errors: An argument that is not a record raises a condition of type `&assertion`.

See also: [`record-rtd`](#record-rtd), [`record-type-descriptor`](#record-type-descriptor).

### `csv7:record-type-name`

```scheme
(csv7:record-type-name rtd)
```

`csv7:record-type-name` is `record-type-name` of the older interface. It returns the type's name as a string, where the main environment's `record-type-name` returns a symbol.

Returns a string.

```scheme
(csv7:record-type-name (make-record-type "pt" '(x)))   ; => "pt"
```

Errors: An argument that is not a record-type descriptor raises a condition of type `&assertion`.

See also: [`record-type-name`](#record-type-name).

### `csv7:record-type-field-names`

```scheme
(csv7:record-type-field-names rtd)
```

`csv7:record-type-field-names` is `record-type-field-names` of the older interface. It returns a list of the names of all the type's fields, the parent's included, where the main environment's procedure returns a vector of the type's own fields.

Returns a list of symbols.

```scheme
(csv7:record-type-field-names (make-record-type "pt" '(x y)))   ; => (x y)
```

Errors: An argument that is not a record-type descriptor raises a condition of type `&assertion`.

See also: [`record-type-field-names`](#record-type-field-names), [`csv7:record-type-field-decls`](#csv7record-type-field-decls).

### `csv7:record-field-mutable?`

```scheme
(csv7:record-field-mutable? rtd field)
```

`csv7:record-field-mutable?` is `record-field-mutable?` of the older interface. `field` is a field's name or its index, counting the parent's fields. It returns `#t` when the field is mutable.

Returns `#t` or `#f`.

```scheme
(define rtd (make-record-type "pt" '(x (immutable y))))
(list (csv7:record-field-mutable? rtd 'x) (csv7:record-field-mutable? rtd 'y))   ; => (#t #f)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`.

See also: [`record-field-mutable?`](#record-field-mutable), [`csv7:record-field-mutator`](#csv7record-field-mutator).

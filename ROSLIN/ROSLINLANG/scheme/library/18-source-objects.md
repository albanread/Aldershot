# Source objects

A source object records where a piece of program text came from, as a source-file descriptor for the file and character positions within it. The reader can wrap each datum it reads in an annotation that carries its source object. The compiler uses them in error messages, in the debugger and in profiles. A program uses these procedures to build tools that work on source code with its positions.

## Source-file descriptors

### `make-source-file-descriptor`

```scheme
(make-source-file-descriptor path port)
(make-source-file-descriptor path port reset?)
```

`make-source-file-descriptor` creates a source-file descriptor (sfd) for the file `path`, whose contents are read from `port`, a binary input port. An sfd records a file's name and a checksum of its contents, so that positions in it can be shown later. When `reset?` is true, the port is moved back to its start afterwards.

Returns a source-file descriptor.

```scheme
(define sfd (make-source-file-descriptor "/tmp/x.ss" (open-file-input-port "/tmp/x.ss") #t))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-file-descriptor`](#source-file-descriptor), [`make-source-object`](#make-source-object).

### `source-file-descriptor`

```scheme
(source-file-descriptor path checksum)
```

`source-file-descriptor` creates a source-file descriptor from a path and a known checksum.

Returns a source-file descriptor.

```scheme
(source-file-descriptor "/tmp/x.ss" 12345)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-source-file-descriptor`](#make-source-file-descriptor).

### `source-file-descriptor?`

```scheme
(source-file-descriptor? obj)
```

`source-file-descriptor?` returns `#t` when `obj` is a source-file descriptor.

Returns `#t` or `#f`.

```scheme
(source-file-descriptor? sfd)
```

See also: [`make-source-file-descriptor`](#make-source-file-descriptor).

### `source-file-descriptor-path`

```scheme
(source-file-descriptor-path sfd)
```

`source-file-descriptor-path` returns the path a source-file descriptor names.

Returns an object.

```scheme
(source-file-descriptor-path sfd)    ; => "/tmp/x.ss"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-file-descriptor-checksum`](#source-file-descriptor-checksum).

### `source-file-descriptor-checksum`

```scheme
(source-file-descriptor-checksum sfd)
```

`source-file-descriptor-checksum` returns the checksum of a source-file descriptor.

Returns an exact integer.

```scheme
(source-file-descriptor-checksum sfd)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-file-descriptor-path`](#source-file-descriptor-path).

### `open-source-file`

```scheme
(open-source-file sfd)
```

`open-source-file` opens the file that a source-file descriptor names as a textual input port, if it can find the file with the same checksum. Otherwise it returns `#f`.

Returns a port, or `#f`.

```scheme
(open-source-file sfd)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-source-file-descriptor`](#make-source-file-descriptor).

## Source objects

### `make-source-object`

```scheme
(make-source-object sfd start end)
(make-source-object sfd start end line column)
```

`make-source-object` creates a source object, which records where a piece of source text lies as a source-file descriptor and the character positions where it starts and ends, and optionally its line and column.

Returns a source object.

```scheme
(make-source-object sfd 0 10 1 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-object-bfp`](#source-object-bfp), [`annotation-source`](#annotation-source).

### `source-object?`

```scheme
(source-object? obj)
```

`source-object?` returns `#t` when `obj` is a source object.

Returns `#t` or `#f`.

```scheme
(source-object? (make-source-object sfd 0 1))   ; => #t
```

See also: [`make-source-object`](#make-source-object).

### `source-object-sfd`

```scheme
(source-object-sfd source)
```

`source-object-sfd` returns the source-file descriptor of a source object.

Returns a source-file descriptor.

```scheme
(source-object-sfd src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-source-object`](#make-source-object).

### `source-object-bfp`

```scheme
(source-object-bfp source)
```

`source-object-bfp` returns the character position where a source object's text begins.

Returns a non-negative exact integer.

```scheme
(source-object-bfp src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-object-efp`](#source-object-efp).

### `source-object-efp`

```scheme
(source-object-efp source)
```

`source-object-efp` returns the character position just after a source object's text.

Returns a non-negative exact integer.

```scheme
(source-object-efp src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-object-bfp`](#source-object-bfp).

### `source-object-line`

```scheme
(source-object-line source)
```

`source-object-line` returns the line of a source object, or `#f` when it was not recorded.

Returns a non-negative integer, or `#f`.

```scheme
(source-object-line src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-object-column`](#source-object-column).

### `source-object-column`

```scheme
(source-object-column source)
```

`source-object-column` returns the column of a source object, or `#f`.

Returns a non-negative integer, or `#f`.

```scheme
(source-object-column src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-object-line`](#source-object-line).

### `current-make-source-object`

```scheme
(current-make-source-object)
(current-make-source-object procedure)
```

`current-make-source-object` is a parameter that holds the procedure the reader uses to create source objects.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (current-make-source-object))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-source-object`](#make-source-object).

### `locate-source`

```scheme
(locate-source sfd position)
(locate-source sfd position use-cache?)
```

`locate-source` finds a character position in a source file, and returns three values: the file's path, the line and the column. It returns no values when the file cannot be found.

Returns three values, or none.

```scheme
(locate-source sfd 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`locate-source-object-source`](#locate-source-object-source).

### `locate-source-object-source`

```scheme
(locate-source-object-source source get-start? use-cache?)
```

`locate-source-object-source` returns, for a source object, the path, line and column of its start (or end, when `get-start?` is `#f`), as three values, or none when the file cannot be found.

Returns three values, or none.

```scheme
(locate-source-object-source src #t #t)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`locate-source`](#locate-source).

### `current-locate-source-object-source`

```scheme
(current-locate-source-object-source)
(current-locate-source-object-source procedure)
```

`current-locate-source-object-source` is a parameter that holds the procedure used to find where a source object lies, for error messages. The default is `locate-source-object-source`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (current-locate-source-object-source) locate-source-object-source)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`locate-source-object-source`](#locate-source-object-source).

## Annotations

### `make-annotation`

```scheme
(make-annotation expression source stripped)
(make-annotation expression source stripped options)
```

`make-annotation` creates an annotation, which is an expression together with its source object and its plain form with all annotations removed. The reader creates annotations when it records source positions, and the compiler uses them in error messages and profiles.

Returns an annotation.

```scheme
(make-annotation 'x (make-source-object sfd 0 1) 'x)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`annotation?`](#annotation), [`annotation-source`](#annotation-source), [`get-datum/annotations`](10-reading-and-writing.md#get-datumannotations).

### `annotation?`

```scheme
(annotation? obj)
```

`annotation?` returns `#t` when `obj` is an annotation.

Returns `#t` or `#f`.

```scheme
(annotation? 'x)                     ; => #f
```

See also: [`make-annotation`](#make-annotation).

### `annotation-expression`

```scheme
(annotation-expression annotation)
```

`annotation-expression` returns the expression of an annotation, whose parts may themselves be annotations.

Returns an object.

```scheme
(annotation-expression a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`annotation-stripped`](#annotation-stripped).

### `annotation-stripped`

```scheme
(annotation-stripped annotation)
```

`annotation-stripped` returns the plain form of an annotation, with no annotations inside.

Returns an object.

```scheme
(annotation-stripped a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`annotation-expression`](#annotation-expression).

### `annotation-source`

```scheme
(annotation-source annotation)
```

`annotation-source` returns the source object of an annotation.

Returns a source object.

```scheme
(annotation-source a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-source-object`](#make-source-object).

### `annotation-option-set`

```scheme
(annotation-option-set annotation)
```

`annotation-option-set` returns the options of an annotation, an `annotation-options` set.

Returns an annotation-options set.

```scheme
(annotation-option-set a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`annotation-options`](#annotation-options).

### `annotation-options`

```scheme
(annotation-options option ...)
```

`annotation-options` creates a set of options for `make-annotation`. The options are `debug`, which uses the annotation in error messages and the inspector, and `profile`, which uses it for profile counts. Both are on by default.

Returns an enumeration set.

```scheme
(make-annotation 'x src 'x (annotation-options debug))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-annotation`](#make-annotation).

## Source tables

### `make-source-table`

```scheme
(make-source-table)
```

`make-source-table` creates a source table, which is a hashtable whose keys are source objects, compared by file and position.

Returns a source table.

```scheme
(define st (make-source-table))
```

See also: [`source-table-set!`](#source-table-set), [`source-table-ref`](#source-table-ref).

### `source-table?`

```scheme
(source-table? obj)
```

`source-table?` returns `#t` when `obj` is a source table.

Returns `#t` or `#f`.

```scheme
(source-table? (make-source-table))  ; => #t
```

See also: [`make-source-table`](#make-source-table).

### `source-table-set!`

```scheme
(source-table-set! table source value)
```

`source-table-set!` stores `value` under a source object.

Returns an unspecified value.

```scheme
(source-table-set! st src 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-table-ref`](#source-table-ref).

### `source-table-ref`

```scheme
(source-table-ref table source default)
```

`source-table-ref` returns the value stored under a source object, or `default`.

Returns the value, or the default.

```scheme
(source-table-ref st src 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-table-set!`](#source-table-set).

### `source-table-contains?`

```scheme
(source-table-contains? table source)
```

`source-table-contains?` returns `#t` when the table has an entry for the source object.

Returns `#t` or `#f`.

```scheme
(source-table-contains? st src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-table-ref`](#source-table-ref).

### `source-table-delete!`

```scheme
(source-table-delete! table source)
```

`source-table-delete!` removes the entry for a source object.

Returns an unspecified value.

```scheme
(source-table-delete! st src)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`source-table-set!`](#source-table-set).

### `source-table-cell`

```scheme
(source-table-cell table source default)
```

`source-table-cell` returns the pair that holds the source object and its value, first adding an entry with `default` when there is none.

Returns a pair.

```scheme
(source-table-cell st src 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-cell`](08-boxes-hashtables-and-enumerations.md#hashtable-cell).

### `source-table-size`

```scheme
(source-table-size table)
```

`source-table-size` returns the number of entries in a source table.

Returns a non-negative exact integer.

```scheme
(source-table-size st)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-source-table`](#make-source-table).

### `source-table-dump`

```scheme
(source-table-dump table)
```

`source-table-dump` returns the entries of a source table as a list of pairs.

Returns a list.

```scheme
(source-table-dump st)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-source-table`](#put-source-table).

### `put-source-table`

```scheme
(put-source-table port table)
```

`put-source-table` writes a source table to a textual output port, in a form that `get-source-table!` reads back.

Returns an unspecified value.

```scheme
(put-source-table (current-output-port) st)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-source-table!`](#get-source-table).

### `get-source-table!`

```scheme
(get-source-table! port table)
(get-source-table! port table combine)
```

`get-source-table!` reads entries written by `put-source-table` into `table`. When an entry already exists, `combine`, if given, is called with the old and new values.

Returns an unspecified value.

```scheme
(get-source-table! (open-input-file "/tmp/st.txt") st +)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-source-table`](#put-source-table).

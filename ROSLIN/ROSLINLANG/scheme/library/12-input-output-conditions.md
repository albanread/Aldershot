# Input and output conditions

The input and output procedures raise conditions whose types show what went wrong: a file that is missing, a file that exists already, a permission refused, a position that cannot be reached, or text that cannot be encoded. They are all subtypes of `&i/o`, which is a subtype of `&error`. [Condition types](../language/10-condition-types.md) describes the rest of the hierarchy.

```scheme
(guard (c [(i/o-file-does-not-exist-error? c)
           (printf "no such file: ~a~%" (i/o-error-filename c))])
  (open-input-file "/tmp/missing.txt"))
```

## The types

### `&i/o`

```scheme
&i/o
```

`&i/o` is the condition type of input and output errors. It is a subtype of `&error`, and the parent of the other `&i/o` types. Its constructor is `make-i/o-error` and its predicate is `i/o-error?`.

```scheme
(guard (c [(i/o-error? c) 'io-failed]) (open-input-file "/no/such/file"))   ; => io-failed
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o-filename`](#io-filename), [`&i/o-port`](#io-port).

### `&i/o-read`

```scheme
&i/o-read
```

`&i/o-read` is the condition type of an error while reading.

```scheme
(i/o-read-error? (make-i/o-read-error))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o`](#io).

### `&i/o-write`

```scheme
&i/o-write
```

`&i/o-write` is the condition type of an error while writing.

```scheme
(i/o-write-error? (make-i/o-write-error))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o`](#io).

### `&i/o-invalid-position`

```scheme
&i/o-invalid-position
```

`&i/o-invalid-position` is the condition type raised when a port is asked to move to a position it cannot reach. Its field is the position, read with `i/o-error-position`.

```scheme
(i/o-error-position (make-i/o-invalid-position-error 99))   ; => 99
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`set-port-position!`](09-ports-and-transcoders.md#set-port-position).

### `&i/o-filename`

```scheme
&i/o-filename
```

`&i/o-filename` is the condition type of an error about a named file. Its field is the file name, read with `i/o-error-filename`. Its subtypes show what went wrong.

```scheme
(guard (c [(i/o-filename-error? c) (i/o-error-filename c)]) (open-input-file "/no/such"))   ; => "/no/such"
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o-file-does-not-exist`](#io-file-does-not-exist), [`&i/o-file-protection`](#io-file-protection).

### `&i/o-file-protection`

```scheme
&i/o-file-protection
```

`&i/o-file-protection` is the condition type raised when the system's permissions forbid opening a file.

```scheme
(i/o-file-protection-error? (make-i/o-file-protection-error "/root/x"))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o-filename`](#io-filename).

### `&i/o-file-is-read-only`

```scheme
&i/o-file-is-read-only
```

`&i/o-file-is-read-only` is the condition type raised when a read-only file is opened for writing.

```scheme
(i/o-file-is-read-only-error? (make-i/o-file-is-read-only-error "f"))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o-file-protection`](#io-file-protection).

### `&i/o-file-already-exists`

```scheme
&i/o-file-already-exists
```

`&i/o-file-already-exists` is the condition type raised when a file that should be new exists already.

```scheme
(guard (c [(i/o-file-already-exists-error? c) 'exists]) (open-output-file "/etc/hostname"))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`open-output-file`](09-ports-and-transcoders.md#open-output-file), [`file-options`](09-ports-and-transcoders.md#file-options).

### `&i/o-file-does-not-exist`

```scheme
&i/o-file-does-not-exist
```

`&i/o-file-does-not-exist` is the condition type raised when a file to be read does not exist.

```scheme
(guard (c [(i/o-file-does-not-exist-error? c) 'missing]) (open-input-file "/no/such"))   ; => missing
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`file-exists?`](11-files-and-the-system.md#file-exists).

### `&i/o-port`

```scheme
&i/o-port
```

`&i/o-port` is the condition type of an error on a port. Its field is the port, read with `i/o-error-port`.

```scheme
(i/o-port-error? (make-i/o-port-error (current-output-port)))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&i/o`](#io).

### `&i/o-decoding`

```scheme
&i/o-decoding
```

`&i/o-decoding` is the condition type raised when a transcoder in `raise` mode meets bytes it cannot decode. It is a subtype of `&i/o-port`.

```scheme
(i/o-decoding-error? (make-i/o-decoding-error (current-input-port)))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`error-handling-mode`](09-ports-and-transcoders.md#error-handling-mode).

### `&i/o-encoding`

```scheme
&i/o-encoding
```

`&i/o-encoding` is the condition type raised when a transcoder in `raise` mode meets a character it cannot encode. Its field is the character, read with `i/o-encoding-error-char`.

```scheme
(i/o-encoding-error-char (make-i/o-encoding-error (current-output-port) #\λ))   ; => #\λ
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`latin-1-codec`](09-ports-and-transcoders.md#latin-1-codec).

## Constructors, predicates and fields

#### `make-i/o-error`

```scheme
(make-i/o-error)
```

`make-i/o-error` creates an `&i/o` condition.

Returns a condition.

```scheme
(i/o-error? (make-i/o-error))        ; => #t
```

See also: [`&i/o`](#io).

#### `i/o-error?`

```scheme
(i/o-error? obj)
```

`i/o-error?` returns `#t` when `obj` is a condition with an `&i/o` component.

Returns `#t` or `#f`.

```scheme
(i/o-error? (make-error))            ; => #f
```

See also: [`&i/o`](#io).

#### `make-i/o-read-error`

```scheme
(make-i/o-read-error)
```

`make-i/o-read-error` creates an `&i/o-read` condition.

Returns a condition.

```scheme
(make-i/o-read-error)
```

See also: [`&i/o-read`](#io-read).

#### `i/o-read-error?`

```scheme
(i/o-read-error? obj)
```

`i/o-read-error?` returns `#t` when `obj` is a condition with an `&i/o-read` component.

Returns `#t` or `#f`.

```scheme
(i/o-read-error? (make-i/o-error))   ; => #f
```

See also: [`&i/o-read`](#io-read).

#### `make-i/o-write-error`

```scheme
(make-i/o-write-error)
```

`make-i/o-write-error` creates an `&i/o-write` condition.

Returns a condition.

```scheme
(make-i/o-write-error)
```

See also: [`&i/o-write`](#io-write).

#### `i/o-write-error?`

```scheme
(i/o-write-error? obj)
```

`i/o-write-error?` returns `#t` when `obj` is a condition with an `&i/o-write` component.

Returns `#t` or `#f`.

```scheme
(i/o-write-error? (make-i/o-write-error))   ; => #t
```

See also: [`&i/o-write`](#io-write).

#### `make-i/o-invalid-position-error`

```scheme
(make-i/o-invalid-position-error obj)
```

`make-i/o-invalid-position-error` creates an `&i/o-invalid-position` condition for the position `obj`.

Returns a condition.

```scheme
(make-i/o-invalid-position-error 10)
```

See also: [`&i/o-invalid-position`](#io-invalid-position).

#### `i/o-invalid-position-error?`

```scheme
(i/o-invalid-position-error? obj)
```

`i/o-invalid-position-error?` returns `#t` when `obj` is a condition with an `&i/o-invalid-position` component.

Returns `#t` or `#f`.

```scheme
(i/o-invalid-position-error? (make-i/o-invalid-position-error 1))   ; => #t
```

See also: [`&i/o-invalid-position`](#io-invalid-position).

#### `i/o-error-position`

```scheme
(i/o-error-position condition)
```

`i/o-error-position` returns the position held by an `&i/o-invalid-position` condition.

Returns an object.

```scheme
(i/o-error-position (make-i/o-invalid-position-error 5))   ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`&i/o-invalid-position`](#io-invalid-position).

#### `make-i/o-filename-error`

```scheme
(make-i/o-filename-error obj)
```

`make-i/o-filename-error` creates an `&i/o-filename` condition for the file name `obj`.

Returns a condition.

```scheme
(make-i/o-filename-error "data.txt")
```

See also: [`&i/o-filename`](#io-filename).

#### `i/o-filename-error?`

```scheme
(i/o-filename-error? obj)
```

`i/o-filename-error?` returns `#t` when `obj` is a condition with an `&i/o-filename` component.

Returns `#t` or `#f`.

```scheme
(i/o-filename-error? (make-i/o-filename-error "f"))   ; => #t
```

See also: [`&i/o-filename`](#io-filename).

#### `i/o-error-filename`

```scheme
(i/o-error-filename condition)
```

`i/o-error-filename` returns the file name held by an `&i/o-filename` condition.

Returns an object.

```scheme
(i/o-error-filename (make-i/o-filename-error "f"))   ; => "f"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`&i/o-filename`](#io-filename).

#### `make-i/o-file-protection-error`

```scheme
(make-i/o-file-protection-error obj)
```

`make-i/o-file-protection-error` creates an `&i/o-file-protection` condition for the file name `obj`.

Returns a condition.

```scheme
(make-i/o-file-protection-error "f")
```

See also: [`&i/o-file-protection`](#io-file-protection).

#### `i/o-file-protection-error?`

```scheme
(i/o-file-protection-error? obj)
```

`i/o-file-protection-error?` returns `#t` when `obj` is a condition with an `&i/o-file-protection` component.

Returns `#t` or `#f`.

```scheme
(i/o-file-protection-error? (make-error))   ; => #f
```

See also: [`&i/o-file-protection`](#io-file-protection).

#### `make-i/o-file-is-read-only-error`

```scheme
(make-i/o-file-is-read-only-error obj)
```

`make-i/o-file-is-read-only-error` creates an `&i/o-file-is-read-only` condition for the file name `obj`.

Returns a condition.

```scheme
(make-i/o-file-is-read-only-error "f")
```

See also: [`&i/o-file-is-read-only`](#io-file-is-read-only).

#### `i/o-file-is-read-only-error?`

```scheme
(i/o-file-is-read-only-error? obj)
```

`i/o-file-is-read-only-error?` returns `#t` when `obj` is a condition with an `&i/o-file-is-read-only` component.

Returns `#t` or `#f`.

```scheme
(i/o-file-is-read-only-error? (make-error))   ; => #f
```

See also: [`&i/o-file-is-read-only`](#io-file-is-read-only).

#### `make-i/o-file-already-exists-error`

```scheme
(make-i/o-file-already-exists-error obj)
```

`make-i/o-file-already-exists-error` creates an `&i/o-file-already-exists` condition for the file name `obj`.

Returns a condition.

```scheme
(make-i/o-file-already-exists-error "f")
```

See also: [`&i/o-file-already-exists`](#io-file-already-exists).

#### `i/o-file-already-exists-error?`

```scheme
(i/o-file-already-exists-error? obj)
```

`i/o-file-already-exists-error?` returns `#t` when `obj` is a condition with an `&i/o-file-already-exists` component.

Returns `#t` or `#f`.

```scheme
(i/o-file-already-exists-error? (make-error))   ; => #f
```

See also: [`&i/o-file-already-exists`](#io-file-already-exists).

#### `make-i/o-file-does-not-exist-error`

```scheme
(make-i/o-file-does-not-exist-error obj)
```

`make-i/o-file-does-not-exist-error` creates an `&i/o-file-does-not-exist` condition for the file name `obj`.

Returns a condition.

```scheme
(make-i/o-file-does-not-exist-error "f")
```

See also: [`&i/o-file-does-not-exist`](#io-file-does-not-exist).

#### `i/o-file-does-not-exist-error?`

```scheme
(i/o-file-does-not-exist-error? obj)
```

`i/o-file-does-not-exist-error?` returns `#t` when `obj` is a condition with an `&i/o-file-does-not-exist` component.

Returns `#t` or `#f`.

```scheme
(i/o-file-does-not-exist-error? (make-error))   ; => #f
```

See also: [`&i/o-file-does-not-exist`](#io-file-does-not-exist).

#### `make-i/o-port-error`

```scheme
(make-i/o-port-error obj)
```

`make-i/o-port-error` creates an `&i/o-port` condition for the port `obj`.

Returns a condition.

```scheme
(make-i/o-port-error (current-output-port))
```

See also: [`&i/o-port`](#io-port).

#### `i/o-port-error?`

```scheme
(i/o-port-error? obj)
```

`i/o-port-error?` returns `#t` when `obj` is a condition with an `&i/o-port` component.

Returns `#t` or `#f`.

```scheme
(i/o-port-error? (make-error))       ; => #f
```

See also: [`&i/o-port`](#io-port).

#### `i/o-error-port`

```scheme
(i/o-error-port condition)
```

`i/o-error-port` returns the port held by an `&i/o-port` condition.

Returns an object.

```scheme
(i/o-error-port (make-i/o-port-error (current-output-port)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`&i/o-port`](#io-port).

#### `make-i/o-decoding-error`

```scheme
(make-i/o-decoding-error obj)
```

`make-i/o-decoding-error` creates an `&i/o-decoding` condition for the port `obj`.

Returns a condition.

```scheme
(make-i/o-decoding-error (current-input-port))
```

See also: [`&i/o-decoding`](#io-decoding).

#### `i/o-decoding-error?`

```scheme
(i/o-decoding-error? obj)
```

`i/o-decoding-error?` returns `#t` when `obj` is a condition with an `&i/o-decoding` component.

Returns `#t` or `#f`.

```scheme
(i/o-decoding-error? (make-error))   ; => #f
```

See also: [`&i/o-decoding`](#io-decoding).

#### `make-i/o-encoding-error`

```scheme
(make-i/o-encoding-error port char)
```

`make-i/o-encoding-error` creates an `&i/o-encoding` condition for the port and the character that could not be encoded.

Returns a condition.

```scheme
(make-i/o-encoding-error (current-output-port) #\x2603)
```

See also: [`&i/o-encoding`](#io-encoding).

#### `i/o-encoding-error?`

```scheme
(i/o-encoding-error? obj)
```

`i/o-encoding-error?` returns `#t` when `obj` is a condition with an `&i/o-encoding` component.

Returns `#t` or `#f`.

```scheme
(i/o-encoding-error? (make-error))   ; => #f
```

See also: [`&i/o-encoding`](#io-encoding).

#### `i/o-encoding-error-char`

```scheme
(i/o-encoding-error-char condition)
```

`i/o-encoding-error-char` returns the character held by an `&i/o-encoding` condition.

Returns an object.

```scheme
(i/o-encoding-error-char (make-i/o-encoding-error (current-output-port) #\a))   ; => #\a
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`&i/o-encoding`](#io-encoding).

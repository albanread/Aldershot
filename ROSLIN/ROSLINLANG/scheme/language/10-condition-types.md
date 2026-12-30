# Condition types

Every condition type is a record type whose ancestor is `&condition`. A compound condition combines several simple ones, so one object can be an error, carry a message, name its procedure and list its irritants all at once. Each type has a constructor and a predicate. The predicate is true of any condition, simple or compound, that has a component of the type.

The input and output condition types are in [Input and output conditions](../library/12-input-output-conditions.md), and `&riscos-error` is in [SWIs from Scheme](../riscos/03-swis.md).

```mermaid
flowchart TD
    C["&condition"] --> W["&warning"]
    C --> S["&serious"]
    C --> M["&message"]
    C --> I["&irritants"]
    C --> WH["&who"]
    S --> E["&error"]
    S --> V["&violation"]
    V --> A["&assertion"]
    V --> N["&non-continuable"]
    V --> IR["&implementation-restriction"]
    V --> L["&lexical"]
    V --> SY["&syntax"]
    V --> U["&undefined"]
    E --> IO["&i/o"]
```

## The standard types

### `&condition`

```scheme
&condition
```

`&condition` is the root of the condition type hierarchy. Every condition type has it as an ancestor.

```scheme
(define-condition-type &mine &condition make-mine mine?)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-condition-type`](09-errors-and-conditions.md#define-condition-type), [`&serious`](#serious).

### `&message`

```scheme
&message
```

`&message` is the condition type that carries a message, read with `condition-message`. Its constructor is `make-message-condition` and its predicate `message-condition?`.

```scheme
(message-condition? (make-message-condition "hi"))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-message-condition`](#make-message-condition), [`condition-message`](09-errors-and-conditions.md#condition-message).

### `&warning`

```scheme
&warning
```

`&warning` is the condition type of warnings, which are conditions that do not stop the program. Its constructor is `make-warning` and its predicate `warning?`.

```scheme
(warning? (make-warning))            ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`warning`](09-errors-and-conditions.md#warning), [`make-warning`](#make-warning).

### `&serious`

```scheme
&serious
```

`&serious` is the condition type of conditions that cannot safely be ignored. `&error` and `&violation` are its subtypes. Its constructor is `make-serious-condition` and its predicate `serious-condition?`.

```scheme
(serious-condition? (make-error))    ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&error`](#error), [`&violation`](#violation).

### `&error`

```scheme
&error
```

`&error` is the condition type of errors that the program's environment causes, such as a missing file. `error` raises it. Its constructor is `make-error` and its predicate `error?`.

```scheme
(guard (c [(error? c) 'an-error]) (error #f "failed"))   ; => an-error
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`error`](09-errors-and-conditions.md#error), [`make-error`](#make-error), [`&serious`](#serious).

### `&violation`

```scheme
&violation
```

`&violation` is the condition type of errors in the program itself. `&assertion`, `&lexical`, `&syntax` and `&undefined` are its subtypes. Its constructor is `make-violation` and its predicate `violation?`.

```scheme
(guard (c [(violation? c) 'bug]) (vector-ref (vector) 0))   ; => bug
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&assertion`](#assertion), [`&serious`](#serious).

### `&assertion`

```scheme
&assertion
```

`&assertion` is the condition type of an invalid use of a procedure, such as an argument of the wrong type or out of range. Built-in procedures raise it, as do `assert` and `assertion-violation`. Its constructor is `make-assertion-violation` and its predicate `assertion-violation?`.

```scheme
(guard (c [(assertion-violation? c) (condition-who c)]) (+ 'a 1))   ; => +
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`assertion-violation`](09-errors-and-conditions.md#assertion-violation), [`assert`](09-errors-and-conditions.md#assert).

### `&irritants`

```scheme
&irritants
```

`&irritants` is the condition type that carries the list of objects that explain an error, read with `condition-irritants`.

```scheme
(irritants-condition? (make-irritants-condition '(1 2)))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`condition-irritants`](09-errors-and-conditions.md#condition-irritants).

### `&who`

```scheme
&who
```

`&who` is the condition type that names the procedure or form that raised a condition, read with `condition-who`.

```scheme
(condition-who (make-who-condition 'open))   ; => open
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`condition-who`](09-errors-and-conditions.md#condition-who).

### `&non-continuable`

```scheme
&non-continuable
```

`&non-continuable` is the condition type raised when an exception handler returns from a non-continuable `raise`.

```scheme
(guard (c [(non-continuable-violation? c) 'returned])
  (with-exception-handler (lambda (x) 0) (lambda () (raise 'oops))))   ; => returned
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`raise`](09-errors-and-conditions.md#raise).

### `&implementation-restriction`

```scheme
&implementation-restriction
```

`&implementation-restriction` is the condition type raised when a valid operation exceeds a limit of the implementation, such as a string longer than can be created.

```scheme
(implementation-restriction-violation? (make-implementation-restriction-violation))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&violation`](#violation).

### `&lexical`

```scheme
&lexical
```

`&lexical` is the condition type of a syntax error in the text being read, such as an unbalanced parenthesis.

```scheme
(guard (c [(lexical-violation? c) 'bad-text]) (read (open-input-string "#<")))   ; => bad-text
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`read`](../library/10-reading-and-writing.md#read).

### `&syntax`

```scheme
&syntax
```

`&syntax` is the condition type of an invalid form found while expanding, raised by `syntax-violation`. Its fields are the form and the subform, read with `syntax-violation-form` and `syntax-violation-subform`.

```scheme
(guard (c [(syntax-violation? c) (syntax-violation-form c)]) (eval '(if)))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-violation`](06-macros.md#syntax-violation).

### `&undefined`

```scheme
&undefined
```

`&undefined` is the condition type raised when the expander finds an identifier with no binding in a library, or in an environment made by [`environment`](11-evaluation-and-environments.md#environment). At the top level, a reference to an unbound variable raises an `&assertion` instead, with the message `variable x is not bound`.

```scheme
(guard (c [(undefined-violation? c) 'unbound])
  (eval 'no-such-variable (environment '(rnrs))))   ; => unbound
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`&violation`](#violation).

## Constructors and predicates

#### `make-message-condition`

```scheme
(make-message-condition obj)
```

`make-message-condition` creates a `&message` condition whose message is `obj`.

Returns a condition.

```scheme
(condition-message (make-message-condition "hello"))   ; => "hello"
```

See also: [`&message`](#message).

#### `message-condition?`

```scheme
(message-condition? obj)
```

`message-condition?` returns `#t` when `obj` is a condition with a `&message` component.

Returns `#t` or `#f`.

```scheme
(message-condition? (make-message-condition "hi"))   ; => #t
```

See also: [`&message`](#message).

#### `make-warning`

```scheme
(make-warning)
```

`make-warning` creates a `&warning` condition.

Returns a condition.

```scheme
(warning? (make-warning))            ; => #t
```

See also: [`&warning`](#warning).

#### `warning?`

```scheme
(warning? obj)
```

`warning?` returns `#t` when `obj` is a condition with a `&warning` component.

Returns `#t` or `#f`.

```scheme
(warning? (make-error))              ; => #f
```

See also: [`&warning`](#warning).

#### `make-serious-condition`

```scheme
(make-serious-condition)
```

`make-serious-condition` creates a `&serious` condition.

Returns a condition.

```scheme
(serious-condition? (make-serious-condition))   ; => #t
```

See also: [`&serious`](#serious).

#### `serious-condition?`

```scheme
(serious-condition? obj)
```

`serious-condition?` returns `#t` when `obj` is a condition with a `&serious` component, which includes every error and violation.

Returns `#t` or `#f`.

```scheme
(serious-condition? (make-warning))  ; => #f
```

See also: [`&serious`](#serious).

#### `make-error`

```scheme
(make-error)
```

`make-error` creates an `&error` condition with no other fields. `error` creates a compound condition that includes one.

Returns a condition.

```scheme
(error? (make-error))                ; => #t
```

See also: [`&error`](#error), [`error`](09-errors-and-conditions.md#error).

#### `error?`

```scheme
(error? obj)
```

`error?` returns `#t` when `obj` is a condition with an `&error` component.

Returns `#t` or `#f`.

```scheme
(guard (c [#t (error? c)]) (error 'x "y"))   ; => #t
```

See also: [`&error`](#error).

#### `make-violation`

```scheme
(make-violation)
```

`make-violation` creates a `&violation` condition.

Returns a condition.

```scheme
(violation? (make-violation))        ; => #t
```

See also: [`&violation`](#violation).

#### `violation?`

```scheme
(violation? obj)
```

`violation?` returns `#t` when `obj` is a condition with a `&violation` component.

Returns `#t` or `#f`.

```scheme
(violation? (make-assertion-violation))   ; => #t
```

See also: [`&violation`](#violation).

#### `make-assertion-violation`

```scheme
(make-assertion-violation)
```

`make-assertion-violation` creates an `&assertion` condition.

Returns a condition.

```scheme
(assertion-violation? (make-assertion-violation))   ; => #t
```

See also: [`&assertion`](#assertion).

#### `assertion-violation?`

```scheme
(assertion-violation? obj)
```

`assertion-violation?` returns `#t` when `obj` is a condition with an `&assertion` component.

Returns `#t` or `#f`.

```scheme
(guard (c [#t (assertion-violation? c)]) (car 1))   ; => #t
```

See also: [`&assertion`](#assertion).

#### `make-irritants-condition`

```scheme
(make-irritants-condition obj)
```

`make-irritants-condition` creates an `&irritants` condition whose irritants are the list `obj`.

Returns a condition.

```scheme
(condition-irritants (make-irritants-condition '(a b)))   ; => (a b)
```

See also: [`&irritants`](#irritants).

#### `irritants-condition?`

```scheme
(irritants-condition? obj)
```

`irritants-condition?` returns `#t` when `obj` is a condition with an `&irritants` component.

Returns `#t` or `#f`.

```scheme
(irritants-condition? (make-error))  ; => #f
```

See also: [`&irritants`](#irritants).

#### `make-who-condition`

```scheme
(make-who-condition obj)
```

`make-who-condition` creates a `&who` condition whose `who` is `obj`, which is a symbol, a string or `#f`.

Returns a condition.

```scheme
(condition-who (make-who-condition 'reader))   ; => reader
```

See also: [`&who`](#who).

#### `who-condition?`

```scheme
(who-condition? obj)
```

`who-condition?` returns `#t` when `obj` is a condition with a `&who` component.

Returns `#t` or `#f`.

```scheme
(who-condition? (make-who-condition 'f))   ; => #t
```

See also: [`&who`](#who).

#### `make-non-continuable-violation`

```scheme
(make-non-continuable-violation)
```

`make-non-continuable-violation` creates a `&non-continuable` condition.

Returns a condition.

```scheme
(non-continuable-violation? (make-non-continuable-violation))   ; => #t
```

See also: [`&non-continuable`](#non-continuable).

#### `non-continuable-violation?`

```scheme
(non-continuable-violation? obj)
```

`non-continuable-violation?` returns `#t` when `obj` is a condition with a `&non-continuable` component.

Returns `#t` or `#f`.

```scheme
(non-continuable-violation? (make-error))   ; => #f
```

See also: [`&non-continuable`](#non-continuable).

#### `make-implementation-restriction-violation`

```scheme
(make-implementation-restriction-violation)
```

`make-implementation-restriction-violation` creates an `&implementation-restriction` condition.

Returns a condition.

```scheme
(make-implementation-restriction-violation)
```

See also: [`&implementation-restriction`](#implementation-restriction).

#### `implementation-restriction-violation?`

```scheme
(implementation-restriction-violation? obj)
```

`implementation-restriction-violation?` returns `#t` when `obj` is a condition with an `&implementation-restriction` component.

Returns `#t` or `#f`.

```scheme
(implementation-restriction-violation? (make-error))   ; => #f
```

See also: [`&implementation-restriction`](#implementation-restriction).

#### `make-lexical-violation`

```scheme
(make-lexical-violation)
```

`make-lexical-violation` creates a `&lexical` condition.

Returns a condition.

```scheme
(lexical-violation? (make-lexical-violation))   ; => #t
```

See also: [`&lexical`](#lexical).

#### `lexical-violation?`

```scheme
(lexical-violation? obj)
```

`lexical-violation?` returns `#t` when `obj` is a condition with a `&lexical` component.

Returns `#t` or `#f`.

```scheme
(lexical-violation? (make-error))    ; => #f
```

See also: [`&lexical`](#lexical).

#### `make-syntax-violation`

```scheme
(make-syntax-violation form subform)
```

`make-syntax-violation` creates a `&syntax` condition with the given form and subform. `subform` may be `#f`.

Returns a condition.

```scheme
(syntax-violation-form (make-syntax-violation '(if) #f))   ; => (if)
```

See also: [`&syntax`](#syntax), [`syntax-violation`](06-macros.md#syntax-violation).

#### `syntax-violation?`

```scheme
(syntax-violation? obj)
```

`syntax-violation?` returns `#t` when `obj` is a condition with a `&syntax` component.

Returns `#t` or `#f`.

```scheme
(guard (c [#t (syntax-violation? c)]) (eval '(lambda)))   ; => #t
```

See also: [`&syntax`](#syntax).

#### `syntax-violation-form`

```scheme
(syntax-violation-form condition)
```

`syntax-violation-form` returns the form of a `&syntax` condition, which is the whole form that was invalid.

Returns an object.

```scheme
(syntax-violation-form (make-syntax-violation '(let x) 'x))   ; => (let x)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`syntax-violation-subform`](#syntax-violation-subform).

#### `syntax-violation-subform`

```scheme
(syntax-violation-subform condition)
```

`syntax-violation-subform` returns the subform of a `&syntax` condition, which is the part of the form that was at fault, or `#f`.

Returns an object.

```scheme
(syntax-violation-subform (make-syntax-violation '(let x) 'x))   ; => x
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`syntax-violation-form`](#syntax-violation-form).

#### `make-undefined-violation`

```scheme
(make-undefined-violation)
```

`make-undefined-violation` creates an `&undefined` condition.

Returns a condition.

```scheme
(undefined-violation? (make-undefined-violation))   ; => #t
```

See also: [`&undefined`](#undefined).

#### `undefined-violation?`

```scheme
(undefined-violation? obj)
```

`undefined-violation?` returns `#t` when `obj` is a condition with an `&undefined` component.

Returns `#t` or `#f`.

```scheme
(guard (c [#t (undefined-violation? c)])
  (eval 'zzz-unbound (environment '(rnrs))))        ; => #t
```

See also: [`&undefined`](#undefined).

## Chez Scheme's types

### `&continuation`

```scheme
&continuation
```

`&continuation` is a Chez Scheme condition type that carries the continuation at the point where a condition was raised. The debugger uses it to show the stack. Its constructor is `make-continuation-condition` and its predicate `continuation-condition?`.

```scheme
(continuation-condition? (make-continuation-condition #f))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`condition-continuation`](#condition-continuation), [`debug`](09-errors-and-conditions.md#debug).

### `make-continuation-condition`

```scheme
(make-continuation-condition obj)
```

`make-continuation-condition` creates a `&continuation` condition that holds `obj`, normally a continuation.

Returns a condition.

```scheme
(call/cc (lambda (k) (make-continuation-condition k)))
```

See also: [`&continuation`](#continuation).

### `continuation-condition?`

```scheme
(continuation-condition? obj)
```

`continuation-condition?` returns `#t` when `obj` is a condition with a `&continuation` component. Conditions raised by Chez Scheme's built-in procedures have one.

Returns `#t` or `#f`.

```scheme
(guard (c [#t (continuation-condition? c)]) (car 1))   ; => #t
```

See also: [`&continuation`](#continuation).

### `condition-continuation`

```scheme
(condition-continuation condition)
```

`condition-continuation` returns the continuation held by a `&continuation` condition.

Returns an object.

```scheme
(guard (c [#t (procedure? (condition-continuation c))]) (car 1))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`&continuation`](#continuation).

### `&format`

```scheme
&format
```

`&format` is a Chez Scheme condition type that marks a condition's message as a format string, with the irritants as its arguments. `errorf`, `warningf` and the built-in procedures raise conditions with it, and `display-condition` formats the message.

```scheme
(guard (c [#t (format-condition? c)]) (errorf 'f "~a" 1))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`errorf`](09-errors-and-conditions.md#errorf), [`make-format-condition`](#make-format-condition).

### `make-format-condition`

```scheme
(make-format-condition)
```

`make-format-condition` creates a `&format` condition.

Returns a condition.

```scheme
(format-condition? (make-format-condition))   ; => #t
```

See also: [`&format`](#format).

### `format-condition?`

```scheme
(format-condition? obj)
```

`format-condition?` returns `#t` when `obj` is a condition with a `&format` component.

Returns `#t` or `#f`.

```scheme
(format-condition? (make-error))     ; => #f
```

See also: [`&format`](#format).

### `&source`

```scheme
&source
```

`&source` is a Chez Scheme condition type that carries the source form, or source object, where a condition arose. Its constructor is `make-source-condition` and its predicate `source-condition?`.

```scheme
(source-condition? (make-source-condition 'here))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`source-condition-form`](#source-condition-form).

### `make-source-condition`

```scheme
(make-source-condition obj)
```

`make-source-condition` creates a `&source` condition that holds `obj`, a form or source object.

Returns a condition.

```scheme
(source-condition-form (make-source-condition '(f x)))   ; => (f x)
```

See also: [`&source`](#source).

### `source-condition?`

```scheme
(source-condition? obj)
```

`source-condition?` returns `#t` when `obj` is a condition with a `&source` component.

Returns `#t` or `#f`.

```scheme
(source-condition? (make-error))     ; => #f
```

See also: [`&source`](#source).

### `source-condition-form`

```scheme
(source-condition-form condition)
```

`source-condition-form` returns the form held by a `&source` condition.

Returns an object.

```scheme
(source-condition-form (make-source-condition 'x))   ; => x
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`&source`](#source).

## Flonum condition types

### `&no-infinities`

```scheme
&no-infinities
```

`&no-infinities` is the condition type raised by a flonum operation that cannot represent an infinity. Chez Scheme's flonums do have infinities, so its own operations do not raise it.

```scheme
(no-infinities-violation? (make-no-infinities-violation))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-no-infinities-violation`](#make-no-infinities-violation), [`&no-nans`](#no-nans).

### `make-no-infinities-violation`

```scheme
(make-no-infinities-violation)
```

`make-no-infinities-violation` creates a `&no-infinities` condition.

Returns a condition.

```scheme
(make-no-infinities-violation)
```

See also: [`&no-infinities`](#no-infinities).

### `no-infinities-violation?`

```scheme
(no-infinities-violation? obj)
```

`no-infinities-violation?` returns `#t` when `obj` is a condition with a `&no-infinities` component.

Returns `#t` or `#f`.

```scheme
(no-infinities-violation? 1)         ; => #f
```

See also: [`&no-infinities`](#no-infinities).

### `&no-nans`

```scheme
&no-nans
```

`&no-nans` is the condition type raised by a flonum operation that cannot represent a NaN. Chez Scheme's flonums do have NaNs, so its own operations do not raise it.

```scheme
(no-nans-violation? (make-no-nans-violation))   ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-no-nans-violation`](#make-no-nans-violation), [`&no-infinities`](#no-infinities).

### `make-no-nans-violation`

```scheme
(make-no-nans-violation)
```

`make-no-nans-violation` creates a `&no-nans` condition.

Returns a condition.

```scheme
(make-no-nans-violation)
```

See also: [`&no-nans`](#no-nans).

### `no-nans-violation?`

```scheme
(no-nans-violation? obj)
```

`no-nans-violation?` returns `#t` when `obj` is a condition with a `&no-nans` component.

Returns `#t` or `#f`.

```scheme
(no-nans-violation? 1)               ; => #f
```

See also: [`&no-nans`](#no-nans).

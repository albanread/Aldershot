# Procedures and continuations

Procedures are values, so they can be passed as arguments, returned and stored in data structures. A continuation is the rest of a computation, captured as a procedure. This chapter describes how procedures are made and called, the tools for multiple values and dynamic state, and continuations.

## Making procedures

### `lambda`

```scheme
(lambda formals body1 body2 ...)
```

`lambda` makes a procedure. When the procedure is called, a new environment binds the formal parameters to the arguments, and the body is evaluated in it. The value of the last body form is the procedure's result.

`formals` takes one of three shapes. `(x y z)` takes exactly three arguments. `args`, a single identifier, takes any number and binds them as a list. `(x y . rest)` takes at least two, and binds the rest as a list.

The body may begin with definitions, which are local to the procedure.

| Operand | Meaning |
|---|---|
| `formals` | the parameter list, in one of the three shapes |
| `body` | one or more forms, which may begin with definitions |

Returns a procedure.

```scheme
((lambda (x y) (+ x y)) 3 4)        ; => 7
((lambda args args) 1 2 3)          ; => (1 2 3)
((lambda (a . rest) rest) 1 2 3)    ; => (2 3)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`case-lambda`](#case-lambda), [`define`](04-binding.md#define), [`let`](04-binding.md#let).

### `case-lambda`

```scheme
(case-lambda (formals body1 body2 ...) ...)
```

`case-lambda` makes a procedure that accepts several different numbers of arguments. Each clause is like a `lambda`. When the procedure is called, the first clause whose formals accept the number of arguments given is used.

Returns a procedure.

```scheme
(define area
  (case-lambda
    [(r) (* 3.14159 r r)]
    [(w h) (* w h)]))
(area 2 3)                          ; => 6
```

Errors: A call that matches no clause raises a condition such as `incorrect number of arguments 3 to #<procedure area>`.

See also: [`lambda`](#lambda).

## Calling procedures

### `apply`

```scheme
(apply procedure obj ... list)
```

`apply` calls `procedure` with the objects followed by the elements of `list` as its arguments, and returns its values.

Returns the values of the call.

```scheme
(apply + 1 2 '(3 4))                 ; => 10
(apply max '(3 9 2))                 ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`map`](../library/03-pairs-and-lists.md#map), [`call-with-values`](#call-with-values).

### `procedure?`

```scheme
(procedure? obj)
```

`procedure?` returns `#t` when `obj` is a procedure, including a continuation and a parameter.

Returns `#t` or `#f`.

```scheme
(procedure? car)                     ; => #t
(procedure? 'car)                    ; => #f
```

See also: [`procedure-arity-mask`](#procedure-arity-mask).

## Multiple values

### `values`

```scheme
(values obj ...)
```

`values` returns its arguments as multiple values to its continuation. `(values x)` is the same as `x`. Multiple values are received by `call-with-values`, `let-values`, `define-values` and `receive`-like forms. At the REPL each value is shown on a separate line.

Returns the arguments, as values.

```scheme
(call-with-values (lambda () (values 1 2)) +)   ; => 3
```

See also: [`call-with-values`](#call-with-values), [`let-values`](04-binding.md#let-values).

### `call-with-values`

```scheme
(call-with-values producer consumer)
```

`call-with-values` calls `producer`, a procedure of no arguments, and passes the values it returns as the arguments of `consumer`.

Returns the values of the consumer.

```scheme
(call-with-values (lambda () (div-and-mod 17 5)) list)   ; => (3 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`values`](#values), [`let-values`](04-binding.md#let-values).

## Continuations

A continuation represents what happens next at some point in the computation. `call/cc` captures it as a procedure, and calling that procedure later jumps back to that point. Continuations are the basis of non-local exits, generators, coroutines and Chez Scheme's error handling.

### `call-with-current-continuation`

```scheme
(call-with-current-continuation procedure)
```

`call-with-current-continuation` calls `procedure` with the current continuation, a procedure that stands for the rest of the computation from this point. Calling the continuation later, with values, abandons whatever is running at the time and returns those values from the `call-with-current-continuation` call. Continuations may be called more than once, and after the call has returned.

Returns the values passed to the continuation, or the values of the procedure.

```scheme
(+ 1 (call/cc (lambda (k) (+ 10 (k 2)))))   ; => 3
(define (find-first pred lst)
  (call/cc (lambda (return)
    (for-each (lambda (x) (when (pred x) (return x))) lst)
    #f)))
(find-first even? '(1 3 4 5))        ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call/cc`](#callcc), [`call/1cc`](#call1cc), [`dynamic-wind`](#dynamic-wind).

### `call/cc`

```scheme
(call/cc procedure)
```

`call/cc` is the short name of `call-with-current-continuation`.

Returns the values passed to the continuation, or the values of the procedure.

```scheme
(call/cc (lambda (k) (k 'escaped) 'not-reached))   ; => escaped
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call-with-current-continuation`](#call-with-current-continuation).

### `call/1cc`

```scheme
(call/1cc procedure)
```

`call/1cc` is like `call/cc`, but the continuation may be called only once, and only while the `call/1cc` call is still active, to escape from it. Such one-shot continuations are cheaper.

Returns the values passed to the continuation, or the values of the procedure.

```scheme
(call/1cc (lambda (k) (k 'early)))   ; => early
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call/cc`](#callcc).

### `call-in-continuation`

```scheme
(call-in-continuation continuation procedure)
(call-in-continuation continuation marks procedure)
```

`call-in-continuation` calls `procedure`, a procedure of no arguments, as if from inside `continuation`, and passes its values to that continuation. It is used to run code in the dynamic context of a captured continuation, for example to raise an error there.

It does not return to its caller.

```scheme
(call/cc (lambda (k) (call-in-continuation k (lambda () 'from-inside))))   ; => from-inside
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call/cc`](#callcc).

### `dynamic-wind`

```scheme
(dynamic-wind before thunk after)
(dynamic-wind critical? before thunk after)
```

`dynamic-wind` calls `before`, then `thunk`, then `after`, all procedures of no arguments, and returns the values of `thunk`. `after` is also called whenever control leaves `thunk` by a continuation or an error, and `before` is called again when control re-enters it. With Chez Scheme's `critical?` argument true, `before` and `after` run with interrupts disabled.

The `!Scheme` engine uses it to start and stop the timer that lets Escape stop a running evaluation.

Returns the values of the thunk.

```scheme
(dynamic-wind
  (lambda () (display "[in]"))
  (lambda () (display "body") 'result)
  (lambda () (display "[out]")))     ; prints [in]body[out], returns result
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`call/cc`](#callcc), [`fluid-let`](04-binding.md#fluid-let), [`parameterize`](04-binding.md#parameterize).

## Parameters

A parameter is a procedure that holds a value, which `parameterize` changes temporarily. Many of Chez Scheme's settings, such as [`print-radix`](../library/10-reading-and-writing.md#print-radix) and [`current-output-port`](../library/09-ports-and-transcoders.md#current-output-port), are parameters.

### `make-parameter`

```scheme
(make-parameter value)
(make-parameter value filter)
```

`make-parameter` makes a parameter, which is a procedure that returns its current value when called with no arguments, and sets it when called with one. `parameterize` gives it a new value temporarily. When a `filter` procedure is given, every new value, including the first, is passed through it first.

Returns a procedure.

```scheme
(define indent (make-parameter 0 (lambda (n) (assert (fixnum? n)) n)))
(indent)                             ; => 0
(parameterize ([indent 4]) (indent)) ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`parameterize`](04-binding.md#parameterize), [`make-thread-parameter`](#make-thread-parameter).

### `make-thread-parameter`

```scheme
(make-thread-parameter value)
(make-thread-parameter value filter)
```

`make-thread-parameter` makes a parameter whose value is separate in each thread. A new thread starts with the value its parent had.

Returns a parameter.

```scheme
(define current-worker (make-thread-parameter 'main))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-parameter`](#make-parameter), [`fork-thread`](../library/14-threads-engines-and-interrupts.md#fork-thread).

## The unspecified value

### `void`

```scheme
(void)
```

`void` returns the unspecified value, which the REPL does not print. Procedures called for their effect return it.

Returns the unspecified value.

```scheme
(eq? (void) (if #f #f))              ; => #t
```

See also: [`begin`](03-expressions-and-control.md#begin).

## Arity and wrapper procedures

### `procedure-arity-mask`

```scheme
(procedure-arity-mask procedure)
```

`procedure-arity-mask` returns an exact integer that describes how many arguments a procedure accepts. Bit `n` is set when it accepts `n` arguments. A procedure with a rest argument has a negative mask, with all the high bits set.

Returns an exact integer.

```scheme
(procedure-arity-mask (lambda (x y) x))   ; => 4
(procedure-arity-mask list)          ; => -1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-arity-wrapper-procedure`](#make-arity-wrapper-procedure).

### `procedure-known-single-valued?`

```scheme
(procedure-known-single-valued? procedure)
```

`procedure-known-single-valued?` returns `#t` when the compiler knows the procedure always returns exactly one value.

Returns `#t` or `#f`.

```scheme
(procedure-known-single-valued? car) ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`procedure-arity-mask`](#procedure-arity-mask).

### `make-wrapper-procedure`

```scheme
(make-wrapper-procedure procedure arity-mask data)
```

`make-wrapper-procedure` makes a procedure that behaves as `procedure` but reports `arity-mask` as its arity and carries `data`, any object, which `wrapper-procedure-data` reads. It is a way to attach information to a procedure.

Returns a procedure.

```scheme
(define w (make-wrapper-procedure (lambda (x) (* x 2)) 2 'doubler))
(w 4)                                ; => 8
(wrapper-procedure-data w)           ; => doubler
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`wrapper-procedure?`](#wrapper-procedure), [`make-arity-wrapper-procedure`](#make-arity-wrapper-procedure).

### `make-arity-wrapper-procedure`

```scheme
(make-arity-wrapper-procedure procedure arity-mask data)
```

`make-arity-wrapper-procedure` is like `make-wrapper-procedure`, but the wrapper checks the number of arguments against `arity-mask` before calling `procedure`.

Returns a procedure.

```scheme
(define f (make-arity-wrapper-procedure (lambda args args) 2 #f))
(f 1)                                ; => (1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-wrapper-procedure`](#make-wrapper-procedure).

### `wrapper-procedure?`

```scheme
(wrapper-procedure? obj)
```

`wrapper-procedure?` returns `#t` when `obj` is a procedure made by `make-wrapper-procedure` or `make-arity-wrapper-procedure`.

Returns `#t` or `#f`.

```scheme
(wrapper-procedure? car)             ; => #f
```

See also: [`make-wrapper-procedure`](#make-wrapper-procedure).

### `wrapper-procedure-procedure`

```scheme
(wrapper-procedure-procedure obj)
```

`wrapper-procedure-procedure` returns the procedure that a wrapper procedure calls.

Returns a procedure.

```scheme
(wrapper-procedure-procedure w)
```

See also: [`set-wrapper-procedure-procedure!`](#set-wrapper-procedure-procedure).

### `wrapper-procedure-data`

```scheme
(wrapper-procedure-data obj)
```

`wrapper-procedure-data` returns the data a wrapper procedure carries.

Returns an object.

```scheme
(wrapper-procedure-data w)
```

See also: [`set-wrapper-procedure-data!`](#set-wrapper-procedure-data).

### `set-wrapper-procedure-procedure!`

```scheme
(set-wrapper-procedure-procedure! wrapper procedure)
```

`set-wrapper-procedure-procedure!` changes the procedure that a wrapper procedure calls.

Returns an unspecified value.

```scheme
(set-wrapper-procedure-procedure! w (lambda (x) (* x 3)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`wrapper-procedure-procedure`](#wrapper-procedure-procedure).

### `set-wrapper-procedure-data!`

```scheme
(set-wrapper-procedure-data! wrapper obj)
```

`set-wrapper-procedure-data!` changes the data a wrapper procedure carries.

Returns an unspecified value.

```scheme
(set-wrapper-procedure-data! w 'tripler)
```

See also: [`wrapper-procedure-data`](#wrapper-procedure-data).

## Continuation marks

A continuation mark is a key and a value attached to a frame of the continuation. Code can read the marks of the frames that are active. Marks are a way to pass information down the stack without changing every call.

### `with-continuation-mark`

```scheme
(with-continuation-mark key value expression)
```

`with-continuation-mark` attaches a mark, a key and a value, to the current continuation frame, and evaluates `expression` in tail position. When the frame already has a mark for that key, the new value replaces it. The marks are read with `current-continuation-marks` and the procedures that accept a marks object.

Returns the values of the expression.

```scheme
(with-continuation-mark 'who 'outer
  (continuation-marks->list (current-continuation-marks) 'who))   ; => (outer)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`current-continuation-marks`](#current-continuation-marks), [`continuation-marks-first`](#continuation-marks-first), [`call-with-immediate-continuation-mark`](#call-with-immediate-continuation-mark).

### `current-continuation-marks`

```scheme
(current-continuation-marks)
```

`current-continuation-marks` returns the continuation marks of the current continuation, which are all the marks set by `with-continuation-mark` in the frames that are still active, innermost first.

Returns a continuation-marks object.

```scheme
(with-continuation-mark 'k 1 (continuation-marks->list (current-continuation-marks) 'k))   ; => (1)
```

See also: [`with-continuation-mark`](#with-continuation-mark), [`continuation-marks-first`](#continuation-marks-first).

### `continuation-marks?`

```scheme
(continuation-marks? obj)
```

`continuation-marks?` returns `#t` when `obj` is a set of continuation marks.

Returns `#t` or `#f`.

```scheme
(continuation-marks? (current-continuation-marks))   ; => #t
```

See also: [`current-continuation-marks`](#current-continuation-marks).

### `continuation-next-marks`

```scheme
(continuation-next-marks continuation)
```

`continuation-next-marks` returns the marks of a captured continuation, excluding any on its own frame.

Returns a continuation-marks object.

```scheme
(call/cc (lambda (k) (continuation-next-marks k)))
```

See also: [`current-continuation-marks`](#current-continuation-marks).

### `continuation-marks-first`

```scheme
(continuation-marks-first marks key)
(continuation-marks-first marks key default)
```

`continuation-marks-first` returns the innermost value of `key` in `marks`, a set of continuation marks. When there is none, it returns `default`, or `#f` if no default is given. To look in the current continuation, pass `(current-continuation-marks)` as `marks`.

Returns the value, or the default.

```scheme
(with-continuation-mark 'user "ann"
  (continuation-marks-first (current-continuation-marks) 'user))   ; => "ann"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`continuation-marks->list`](#continuation-marks-list).

### `continuation-marks->list`

```scheme
(continuation-marks->list marks key)
```

`continuation-marks->list` returns the values of `key` in `marks`, innermost first.

Returns a list.

```scheme
(with-continuation-mark 'k 'a (list (with-continuation-mark 'k 'b (continuation-marks->list (current-continuation-marks) 'k))))
; => ((b a))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`continuation-marks-first`](#continuation-marks-first).

### `continuation-marks->iterator`

```scheme
(continuation-marks->iterator marks keys)
(continuation-marks->iterator marks keys none)
```

`continuation-marks->iterator` returns an iterator over several keys at once. `keys` is a vector of keys. Calling the iterator returns two values: a vector of the keys' values in the next frame that has any of them (with `none`, default `#f`, for those it lacks), and the next iterator. At the end it returns `#f`.

Returns an iterator procedure.

```scheme
(define it (continuation-marks->iterator (current-continuation-marks) (vector 'a 'b)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`continuation-marks->list`](#continuation-marks-list).

### `call-with-immediate-continuation-mark`

```scheme
(call-with-immediate-continuation-mark key procedure)
(call-with-immediate-continuation-mark key default procedure)
```

`call-with-immediate-continuation-mark` calls `procedure` with the value of `key` in the mark of the current frame only, or `default` (`#f`) when that frame has no such mark. It lets a procedure see whether it was called in tail position from one that set a mark.

Returns the values of the procedure.

```scheme
(with-continuation-mark 'k 1 (call-with-immediate-continuation-mark 'k (lambda (v) v)))   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-continuation-mark`](#with-continuation-mark).

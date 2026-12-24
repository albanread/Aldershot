# Errors and conditions

When something goes wrong, Scheme raises an exception. Any object can be raised, but built-in procedures raise conditions, which are records whose types identify the kind of problem and which carry a message, the name of the procedure and the objects involved. A handler can catch the exception, examine it and decide what to do. This chapter describes raising, handling and the condition objects. The condition types are listed in [Condition types](10-condition-types.md).

## What happens to an unhandled error

When nothing in the program handles an exception, the engine reports it and stops the evaluation:

- in the IDE, the REPL shows it in red, in the form written by [`display-condition`](#display-condition), such as `Exception in car: 5 is not a pair`;
- in a `*Scheme` run, it is printed on standard error after `error: `, and the exit status becomes 1.

In both cases the engine continues. Definitions made before the error remain, and the next evaluation starts normally. A raised object that is not a condition is shown as `non-condition raised:` and the object.

The message format is `Exception in who: message`, followed by `with irritant obj` or `with irritants (obj ...)` when there are irritants. A warning starts `Warning in who:`.

```mermaid
flowchart TD
    R["raise or error"] --> H{"handler installed?"}
    H -->|"yes"| G["guard clause or handler runs"]
    H -->|"no"| E["engine reports the condition"]
    E --> S["evaluation stops; engine goes on"]
```

## Raising

### `raise`

```scheme
(raise obj)
```

`raise` raises `obj` as an exception, calling the current exception handler. Any object may be raised, though conditions are usual. The handler must not return.

When nothing handles it, the default handler reports the object. In the `!Scheme` IDE the report is shown in red in the REPL and the evaluation is abandoned. In a terminal run it is printed after `error:`, the rest of that option's forms are skipped, and the run continues with the next option.

It does not return to its caller.

```scheme
(guard (e [(string? e) e]) (raise "bad input"))   ; => "bad input"
```

See also: [`raise-continuable`](#raise-continuable), [`guard`](#guard), [`error`](#error).

### `raise-continuable`

```scheme
(raise-continuable obj)
```

`raise-continuable` raises `obj` like `raise`, but allows the handler to return. The handler's value becomes the value of the `raise-continuable` call.

Returns the value the handler returns.

```scheme
(with-exception-handler (lambda (c) 'default)
  (lambda () (raise-continuable 'missing)))   ; => default
```

See also: [`raise`](#raise), [`warning`](#warning).

### `error`

```scheme
(error who message irritant ...)
```

`error` raises a non-continuable condition of type `&error`. The condition also carries `who`, a symbol, string or `#f` naming the procedure that failed, `message`, a string, and the irritants, the objects that explain the error.

The REPL shows it as `Exception in who: message` followed by the irritants.

It does not return to its caller.

```scheme
(define (safe-div a b)
  (if (= b 0) (error 'safe-div "division by zero" a) (/ a b)))
(safe-div 1 0)
; Exception in safe-div: division by zero with irritant 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`errorf`](#errorf), [`assertion-violation`](#assertion-violation), [`guard`](#guard), [`condition-irritants`](#condition-irritants).

### `errorf`

```scheme
(errorf who format-string obj ...)
```

`errorf` is like `error`, but the message is built from `format-string` and the objects, as `format` builds it. The condition also has the `&format` type, so the message is shown formatted.

It does not return to its caller.

```scheme
(errorf 'parse "line ~a: unexpected ~s" 12 #\})
; Exception in parse: line 12: unexpected #\}
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`error`](#error), [`format`](../library/10-reading-and-writing.md#format), [`warningf`](#warningf).

### `assertion-violation`

```scheme
(assertion-violation who message irritant ...)
```

`assertion-violation` raises a non-continuable condition of type `&assertion`, which reports the wrong use of a procedure, such as an argument of the wrong type. It carries `who`, `message` and the irritants, as `error` does.

It does not return to its caller.

```scheme
(define (nth lst k)
  (unless (and (integer? k) (>= k 0))
    (assertion-violation 'nth "not a valid index" k))
  (list-ref lst k))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`assertion-violationf`](#assertion-violationf), [`error`](#error), [`assert`](#assert).

### `assertion-violationf`

```scheme
(assertion-violationf who format-string obj ...)
```

`assertion-violationf` is like `assertion-violation`, but the message is built from `format-string` and the objects, as `format` builds it.

It does not return to its caller.

```scheme
(assertion-violationf 'nth "~s is not a valid index" -1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`assertion-violation`](#assertion-violation), [`errorf`](#errorf).

### `warning`

```scheme
(warning who message irritant ...)
```

`warning` raises a continuable condition of type `&warning`. The default handler prints a warning message and then returns, so the program continues.

Returns an unspecified value when the handler returns.

```scheme
(warning 'config "setting ignored" 'colour)
; Warning in config: setting ignored with irritant colour
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`warningf`](#warningf), [`raise-continuable`](#raise-continuable).

### `warningf`

```scheme
(warningf who format-string obj ...)
```

`warningf` is like `warning`, but the message is built from `format-string` and the objects, as `format` builds it.

Returns an unspecified value when the handler returns.

```scheme
(warningf 'load "~a definitions skipped" 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`warning`](#warning), [`errorf`](#errorf).

### `assert`

```scheme
(assert expression)
```

`assert` evaluates `expression`. When the value is true it is returned. When it is `#f`, an `&assertion` condition is raised. Its message is `failed assertion` followed by the source of the expression when the reader recorded it.

Returns the value of the expression.

```scheme
(define (safe-sqrt x) (assert (>= x 0)) (sqrt x))
(safe-sqrt -1)                      ; Exception: failed assertion (>= x 0)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`assertion-violation`](#assertion-violation), [`error`](#error).

### `assert-unreachable`

```scheme
(assert-unreachable)
```

`assert-unreachable` marks a place in the program that should never be reached. In safe code, reaching it raises an `&assertion` condition. At optimisation level 3 the compiler may assume it is never reached.

It does not return to its caller.

```scheme
(define (colour-code c)
  (case c [(red) 1] [(green) 2] [else (assert-unreachable)]))
```

See also: [`assert`](#assert).

## Handling

### `guard`

```scheme
(guard (variable clause1 clause2 ...) body1 body2 ...)
```

`guard` evaluates its body with an exception handler installed. When the body raises an object, with `raise`, `error` or any failing built-in, the object is bound to `variable` and the clauses are tried as in `cond`. The value of the chosen clause becomes the value of the `guard` form.

When no clause is chosen and there is no `else`, the object is raised again, with `raise-continuable`, in the dynamic environment of the original `raise`.

Returns the value of the body, or of the chosen clause.

```scheme
(guard (c [(error? c) (condition-message c)])
  (error 'withdraw "insufficient funds" 30))   ; => "insufficient funds"
(guard (c [(symbol? c) (list 'caught c)])
  (raise 'oops))                     ; => (caught oops)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`raise`](#raise), [`with-exception-handler`](#with-exception-handler), [`error`](#error), [`condition-message`](#condition-message).

### `with-exception-handler`

```scheme
(with-exception-handler handler thunk)
```

`with-exception-handler` calls `thunk`, a procedure of no arguments, with `handler` installed as the current exception handler. When `raise` or `raise-continuable` is called inside, the handler is called with the raised object, in the dynamic environment of the raise but with the outer handler installed.

After `raise-continuable`, the handler's value is returned to the raiser. After `raise`, the handler must not return. If it does, a secondary `&non-continuable` condition is raised.

Returns the values of `thunk`.

```scheme
(with-exception-handler
  (lambda (c) 42)
  (lambda () (+ (raise-continuable 'need-a-number) 1)))   ; => 43
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`guard`](#guard), [`raise`](#raise), [`raise-continuable`](#raise-continuable).

## Condition objects

### `condition`

```scheme
(condition condition ...)
```

`condition` creates a compound condition from the simple conditions or compound conditions given. The result satisfies the predicate of each component type, and its accessors work on it.

Returns a condition.

```scheme
(define c (condition (make-error) (make-message-condition "disk full") (make-who-condition 'save)))
(list (error? c) (condition-message c) (condition-who c))   ; => (#t "disk full" save)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`simple-conditions`](#simple-conditions), [`define-condition-type`](#define-condition-type).

### `simple-conditions`

```scheme
(simple-conditions condition)
```

`simple-conditions` returns the list of the simple conditions that make up `condition`, in order. For a simple condition the list has one element.

Returns a list.

```scheme
(length (simple-conditions (condition (make-error) (make-message-condition "x"))))   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition`](#condition).

### `condition?`

```scheme
(condition? obj)
```

`condition?` returns `#t` when `obj` is a condition, simple or compound.

Returns `#t` or `#f`.

```scheme
(condition? (make-error))            ; => #t
(condition? 'oops)                   ; => #f
```

See also: [`condition`](#condition).

### `condition-predicate`

```scheme
(condition-predicate rtd)
```

`condition-predicate` returns a procedure that returns `#t` for any condition that has a component of the condition type `rtd`, the record-type descriptor of a condition type.

Returns a procedure.

```scheme
(define-condition-type &net &error make-net-error net-error?)
((condition-predicate (record-type-descriptor &net)) (make-net-error))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-accessor`](#condition-accessor), [`define-condition-type`](#define-condition-type).

### `condition-accessor`

```scheme
(condition-accessor rtd procedure)
```

`condition-accessor` returns a procedure that, given a condition with a component of type `rtd`, applies `procedure`, a field accessor of that record type, to that component.

Returns a procedure.

```scheme
(define-condition-type &net &error make-net-error net-error? (host net-host))
(define get-host (condition-accessor (record-type-descriptor &net) net-host))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-predicate`](#condition-predicate).

### `define-condition-type`

```scheme
(define-condition-type type-name supertype constructor predicate (field accessor) ...)
```

`define-condition-type` defines a new condition type, as a record type whose parent is `supertype`, such as `&error` or `&condition`. `constructor` takes one argument for each field. `predicate` and the accessors work on compound conditions that contain the new type.

Returns an unspecified value.

```scheme
(define-condition-type &http-error &error
  make-http-error http-error?
  (status http-error-status))
(guard (c [(http-error? c) (http-error-status c)])
  (raise (condition (make-http-error 404) (make-message-condition "not found"))))   ; => 404
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`condition`](#condition), [`raise`](#raise).

### `condition-message`

```scheme
(condition-message condition)
```

`condition-message` returns the message, usually a string, of a condition that has a `&message` component. For a condition raised by `errorf` or a built-in, the message may be a format string, with the irritants as its arguments.

Returns the message.

```scheme
(guard (c [#t (condition-message c)]) (error 'f "something failed"))   ; => "something failed"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`message-condition?`](10-condition-types.md#message-condition), [`condition-irritants`](#condition-irritants), [`condition-who`](#condition-who).

### `condition-irritants`

```scheme
(condition-irritants condition)
```

`condition-irritants` returns the list of irritants of a condition that has an `&irritants` component.

Returns a list.

```scheme
(guard (c [#t (condition-irritants c)]) (error 'f "bad values" 1 2))   ; => (1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-message`](#condition-message).

### `condition-who`

```scheme
(condition-who condition)
```

`condition-who` returns the `who` field of a condition that has a `&who` component, which is the name of the procedure or syntax that raised it.

Returns a symbol, a string or `#f`.

```scheme
(guard (c [#t (condition-who c)]) (car 1))   ; => car
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-message`](#condition-message).

### `display-condition`

```scheme
(display-condition obj)
(display-condition obj port)
```

`display-condition` writes a description of a condition to `port`, or to the current output port, in the form the REPL uses, for example `Exception in car: 5 is not a pair`. For an object that is not a condition it writes `Exception occurred with non-condition value` and the object. The `!Scheme` engine uses it to show conditions in the REPL. However, for a raised object that is not a condition, the engine writes `non-condition raised:` and the object itself.

Returns an unspecified value.

```scheme
(guard (c [#t (display-condition c) (newline)]) (car 5))
; prints: Exception in car: 5 is not a pair
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-message`](#condition-message), [`guard`](#guard).

## Handlers and the debugger

### `base-exception-handler`

```scheme
(base-exception-handler)
(base-exception-handler procedure)
```

`base-exception-handler` is a parameter. Its value is the exception handler used when no other is installed. The default is `default-exception-handler`. The `!Scheme` engine runs each evaluation inside its own `guard`, which catches every raised object, so this handler is not reached by a condition that the program leaves unhandled.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(eq? (base-exception-handler) default-exception-handler)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`default-exception-handler`](#default-exception-handler), [`with-exception-handler`](#with-exception-handler).

### `default-exception-handler`

```scheme
(default-exception-handler obj)
```

`default-exception-handler` is the standard exception handler. For a warning, it prints the warning and returns. For anything else, it prints the condition, or enters the debugger when `debug-on-exception` is true, and then resets to the REPL through `reset`.

Returns an unspecified value for a warning; otherwise it does not return.

```scheme
(with-exception-handler default-exception-handler (lambda () (warning 'w "careful")))
```

See also: [`base-exception-handler`](#base-exception-handler), [`debug-on-exception`](#debug-on-exception), [`reset`](../library/11-files-and-the-system.md#reset).

### `current-exception-state`

```scheme
(current-exception-state)
(current-exception-state state)
```

`current-exception-state` is a parameter. Its value contains the installed handlers. A program seldom uses it directly. `create-exception-state` creates a new one.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(current-exception-state)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`create-exception-state`](#create-exception-state), [`with-exception-handler`](#with-exception-handler).

### `create-exception-state`

```scheme
(create-exception-state)
(create-exception-state handler)
```

`create-exception-state` creates a new exception state with `handler` as its only handler, or the base handler when none is given. It is installed with `current-exception-state`.

Returns an exception state.

```scheme
(parameterize ([current-exception-state (create-exception-state)]) (car '(1)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-exception-state`](#current-exception-state).

### `debug-on-exception`

```scheme
(debug-on-exception)
(debug-on-exception obj)
```

`debug-on-exception` is a parameter. When it is true, the default exception handler enters the interactive debugger instead of printing the condition. The `!Scheme` IDE has no debugger window, so leave it at its default, `#f`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(debug-on-exception)                 ; => #f
```

See also: [`debug`](#debug), [`default-exception-handler`](#default-exception-handler).

### `debug-condition`

```scheme
(debug-condition)
(debug-condition obj)
```

`debug-condition` is a parameter that holds the last condition the default handler reported, for the debugger to inspect. Called with no argument it returns that condition.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(debug-condition)
```

See also: [`debug`](#debug).

### `debug`

```scheme
(debug)
```

`debug` starts Chez Scheme's interactive debugger on the condition held by `debug-condition`. The debugger reads commands from the console input port. In the `!Scheme` IDE the console is not a terminal, so `debug` is useful only in a terminal run of the engine.

Returns an unspecified value.

```scheme
(debug)
```

See also: [`debug-condition`](#debug-condition), [`inspect`](../library/17-debugging-and-profiling.md#inspect).

# Binding

A binding associates an identifier with a location that holds a value, or with a keyword. This chapter describes the forms that make bindings: top-level and internal definitions, the `let` family, and the forms that change a binding's value, permanently or temporarily.

## Scope

Scheme is lexically scoped. A reference to a variable refers to the nearest binding of that name in the text that surrounds it. A procedure remembers the bindings visible where it was made, even after the form that made them has returned. Such a procedure is a closure.

```scheme
(define (make-counter)
  (let ([n 0])
    (lambda () (set! n (+ n 1)) n)))
(define c (make-counter))
(c)    ; => 1
(c)    ; => 2
```

## The top level

The REPL's top level is the interaction environment. A `define` there creates or replaces a global binding, which every later evaluation sees. A reference to a top-level variable that has no binding yet is allowed inside a procedure body, and is checked only when the code runs, so procedures can be defined in any order.

```scheme
(define (f) (g))      ; g is not bound yet
(define (g) 'ok)
(f)                    ; => ok
```

A reference to an unbound variable at run time raises a condition: `Exception: variable g is not bound`.

## Internal definitions

A body, the forms of a `lambda`, `let` or similar, may begin with definitions. They are local to the body and visible throughout it, as with `letrec*`. The definitions must come before the body's expressions, and a body must contain at least one expression. At the top level, definitions and expressions may be mixed freely.

```scheme
(define (hypot a b)
  (define (sq x) (* x x))
  (sqrt (+ (sq a) (sq b))))
```

## Definitions

### `define`

```scheme
(define variable expression)
(define variable)
(define (variable . formals) body1 body2 ...)
```

`define` binds `variable`. At the top level it creates or replaces a global binding. Inside a body it creates a local binding, as `letrec*` does.

The third form is short for `(define variable (lambda formals body1 body2 ...))`. Curried forms such as `(define ((f a) b) ...)` are also accepted.

`(define variable)` binds `variable` to an unspecified value.

Returns an unspecified value. The REPL shows nothing for a definition.

```scheme
(define pi 3.14159)
(define (square x) (* x x))
(square 12)                         ; => 144
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`set!`](#set), [`define-values`](#define-values), [`lambda`](05-procedures-and-continuations.md#lambda).

### `define-values`

```scheme
(define-values formals expression)
```

`define-values` evaluates `expression`, which returns several values, and binds the variables of `formals` to them. `formals` has the shape of a `lambda` parameter list.

Returns an unspecified value.

```scheme
(define-values (q r) (div-and-mod 17 5))
(list q r)                          ; => (3 2)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let-values`](#let-values), [`define`](#define).

## Assignment

### `set!`

```scheme
(set! variable expression)
```

`set!` evaluates `expression` and stores its value in the location that `variable` is bound to. The variable must already be bound, locally or at the top level.

Returns an unspecified value.

```scheme
(define n 1)
(set! n (+ n 1))
n                                   ; => 2
```

Errors: Assigning an unbound top-level variable raises a condition with the message `variable x is not bound`, naming the variable. Assigning an immutable binding, such as one imported from a library, is a syntax violation.

See also: [`define`](#define), [`fluid-let`](#fluid-let).

## Local binding

### `let`

```scheme
(let ((variable init) ...) body1 body2 ...)
(let name ((variable init) ...) body1 body2 ...)
```

`let` evaluates each `init`, in an unspecified order, then binds each `variable` to its value in a new environment, and evaluates the body there. The variables are not visible to the inits.

The second form is a named `let`. It binds `name`, inside the body, to a procedure whose parameters are the variables and whose body is the body. It then calls that procedure with the inits. This is the usual way to write a loop.

Returns the value of the last body form.

```scheme
(let ([x 2] [y 3]) (* x y))         ; => 6
(let loop ([i 0] [acc '()])
  (if (= i 5) (reverse acc) (loop (+ i 1) (cons (* i i) acc))))
; => (0 1 4 9 16)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let*`](#let-1), [`letrec`](#letrec), [`define`](#define), [`let-values`](#let-values).

### `let*`

```scheme
(let* ((variable init) ...) body1 body2 ...)
```

`let*` is like `let`, but binds the variables one after another from left to right. Each init can refer to the variables bound before it. A variable may appear more than once.

Returns the value of the last body form.

```scheme
(let* ([x 2] [y (* x 10)]) (+ x y))   ; => 22
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let`](#let), [`letrec*`](#letrec-1).

### `letrec`

```scheme
(letrec ((variable init) ...) body1 body2 ...)
```

`letrec` binds the variables first, then evaluates the inits in an environment where all the variables are visible, and stores the values. It is used to define mutually recursive procedures.

No init may use the value of any of the variables while it is evaluated. Referring to a variable inside a `lambda` is safe, and is the usual practice.

Returns the value of the last body form.

```scheme
(letrec ([even? (lambda (n) (if (= n 0) #t (odd? (- n 1))))]
         [odd?  (lambda (n) (if (= n 0) #f (even? (- n 1))))])
  (even? 100))                      ; => #t
```

Errors: Using a variable's value before its init has finished raises a condition with a message such as `attempt to reference undefined variable even?`.

See also: [`letrec*`](#letrec-1), [`let`](#let), [`define`](#define).

### `letrec*`

```scheme
(letrec* ((variable init) ...) body1 body2 ...)
```

`letrec*` is like `letrec`, but evaluates the inits from left to right and stores each value before the next init is evaluated. A later init may therefore use the value of an earlier variable. Internal definitions in a body behave as `letrec*`.

Returns the value of the last body form.

```scheme
(letrec* ([a 1] [b (+ a 1)]) b)     ; => 2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`letrec`](#letrec), [`internal-defines-as-letrec*`](11-evaluation-and-environments.md#internal-defines-as-letrec).

### `rec`

```scheme
(rec variable expression)
```

`rec` evaluates `expression` in an environment where `variable` is bound to its own value, and returns the value. It is a short way to write a recursive procedure without naming it at the top level. `(rec v e)` is the same as `(letrec ([v e]) v)`.

Returns the value of the expression.

```scheme
(map (rec fact (lambda (n) (if (= n 0) 1 (* n (fact (- n 1))))))
     '(3 4 5))                      ; => (6 24 120)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`letrec`](#letrec).

## Multiple values

### `let-values`

```scheme
(let-values (((formals) expression) ...) body1 body2 ...)
```

`let-values` binds the values of several multiple-value expressions. Each `formals` has the shape of a `lambda` parameter list, and is bound to the values its expression returns. The expressions are evaluated in the outer environment.

Returns the value of the last body form.

```scheme
(let-values ([(q r) (div-and-mod 17 5)]
             [(all ...) (values 1 2)])
  (list q r))                       ; => (3 2)
```

Errors: When an expression returns a number of values that its formals cannot take, a condition is raised: `incorrect number of values received`.

See also: [`let*-values`](#let-values-1), [`define-values`](#define-values), [`values`](05-procedures-and-continuations.md#values), [`call-with-values`](05-procedures-and-continuations.md#call-with-values).

### `let*-values`

```scheme
(let*-values (((formals) expression) ...) body1 body2 ...)
```

`let*-values` is like `let-values`, but binds from left to right, so each expression can see the variables bound before it.

Returns the value of the last body form.

```scheme
(let*-values ([(a b) (values 1 2)] [(c) (values (+ a b))]) c)   ; => 3
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let-values`](#let-values).

## Dynamic binding

`fluid-let` and `parameterize` set a value while a body runs, and restore the old one however the body is left.

### `fluid-let`

```scheme
(fluid-let ((variable expression) ...) body1 body2 ...)
```

`fluid-let` assigns new values to existing variables while the body runs, and restores the old values afterwards. They are restored however the body is left, whether by a normal return, by an error or by a continuation. Code anywhere, not only in the body, sees the temporary values.

Returns the value of the last body form.

```scheme
(define depth 0)
(define (show) depth)
(fluid-let ([depth 5]) (show))      ; => 5
depth                               ; => 0
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`parameterize`](#parameterize), [`dynamic-wind`](05-procedures-and-continuations.md#dynamic-wind), [`set!`](#set).

### `parameterize`

```scheme
(parameterize ((parameter value) ...) body1 body2 ...)
```

`parameterize` gives each parameter a new value while the body runs. A parameter is a procedure made by `make-parameter`, or one of Chez Scheme's built-in parameters such as `current-output-port` or `print-radix`. The old values are restored when the body is left, however that happens.

When the parameter has a filter procedure, the new value is passed through it first.

Returns the value of the last body form.

```scheme
(parameterize ([print-radix 16]) (format "~s" 255))   ; => "#xFF"
(define p (make-parameter 10))
(parameterize ([p 20]) (p))         ; => 20
(p)                                 ; => 10
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-parameter`](05-procedures-and-continuations.md#make-parameter), [`fluid-let`](#fluid-let), [`make-thread-parameter`](05-procedures-and-continuations.md#make-thread-parameter).

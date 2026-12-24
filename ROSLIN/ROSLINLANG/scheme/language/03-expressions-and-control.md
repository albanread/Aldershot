# Expressions and control

A Scheme program is made of expressions. Each expression is a datum that Scheme evaluates to one or more values. This chapter describes how expressions are evaluated, then the special forms that choose and repeat, which are the keywords for conditionals, sequencing and iteration. The forms that bind variables are described in [Binding](04-binding.md), and `lambda` and the procedure tools are in [Procedures and continuations](05-procedures-and-continuations.md).

## How an expression is evaluated

There are four kinds of expression.

| Kind | Example | Value |
|---|---|---|
| A constant | `42`, `"hi"`, `#\a`, `#t` | The constant itself. |
| A variable | `x`, `car` | The value the variable is bound to. |
| A procedure call | `(f a b)` | The result of calling the value of `f` with the values of `a` and `b`. |
| A special form | `(if a b c)` | Determined by the keyword's rules. |

A list whose first element is a keyword, such as `if`, `define` or a macro's name, is a special form. Any other list is a procedure call. In a call, the operator and the operands are all evaluated, in an order that is not specified, and then the procedure is applied to the argument values.

There are no infix operators, and therefore no precedence. Every operation is written in prefix form, with its operands in order, and nesting shows the grouping:

```scheme
(+ (* 2 3) (/ 8 4))          ; 2*3 + 8/4 => 8
(< 1 x 10)                    ; 1 < x < 10
```

Procedures such as `+`, `*`, `<` and `=` take any number of arguments.

## Tail calls

A call in tail position, the last thing a procedure does, does not use stack space. Loops are therefore written as recursion, and a recursive loop runs in constant space:

```scheme
(define (count-down n)
  (if (= n 0)
      'done
      (count-down (- n 1))))   ; a tail call
(count-down 10000000)           ; => done
```

The tail positions are the last expression of a `lambda` body, the branches of `if`, the last expression of `cond`, `case`, `when`, `unless`, `and`, `or`, `begin` and `let`-like bodies, and so on.

## Multiple values

An expression may return several values, made by [`values`](05-procedures-and-continuations.md#values). Most contexts expect one value. The forms that accept several are [`call-with-values`](05-procedures-and-continuations.md#call-with-values), [`let-values`](04-binding.md#let-values), [`let*-values`](04-binding.md#let-values-1), [`define-values`](04-binding.md#define-values) and the body of a procedure, which passes them on.

## Quotation

### `quote`

```scheme
(quote datum)
'datum
```

`quote` returns `datum` itself, without evaluating it. The reader turns `'datum` into `(quote datum)`.

A quoted list, vector, string or bytevector is a constant. Changing it with a mutator such as `set-car!` has an unspecified effect, so copy it first.

Returns the datum.

```scheme
(quote (a b c))     ; => (a b c)
'(+ 1 2)            ; => (+ 1 2), not 3
'sym                ; => sym
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`quasiquote`](#quasiquote), [`syntax`](06-macros.md#syntax).

### `quasiquote`

```scheme
(quasiquote template)
`template
```

`quasiquote` builds a list or vector structure from `template`, like `quote`, but parts marked with `unquote` (`,`) are evaluated and inserted in place, and parts marked with `unquote-splicing` (`,@`) are evaluated and their elements spliced in.

Quasiquotes may be nested. Each inner `quasiquote` adds a level, and only an `unquote` at the outermost level is evaluated.

Returns the structure built.

```scheme
(let ([x 5] [ys '(a b)])
  `(x is ,x and ys are ,@ys #(,(* x 2))))
; => (x is 5 and ys are a b #(10))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`unquote`](#unquote), [`unquote-splicing`](#unquote-splicing), [`quote`](#quote).

### `unquote`

```scheme
(unquote expression)
,expression
```

`unquote` is valid only inside a `quasiquote` template. It marks `expression` to be evaluated, and its value takes the place of the `unquote` form.

```scheme
`(1 ,(+ 1 1) 3)                     ; => (1 2 3)
```

Errors: An `unquote` outside a quasiquote is a syntax violation, `invalid context for unquote`.

See also: [`quasiquote`](#quasiquote), [`unquote-splicing`](#unquote-splicing).

### `unquote-splicing`

```scheme
(unquote-splicing expression)
,@expression
```

`unquote-splicing` is valid only inside a list or vector of a `quasiquote` template. `expression` must evaluate to a list, whose elements are spliced into the structure in its place.

```scheme
`(1 ,@(map add1 '(1 2)) 4)          ; => (1 2 3 4)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`quasiquote`](#quasiquote), [`unquote`](#unquote).

## Conditionals

### `if`

```scheme
(if test consequent alternative)
(if test consequent)
```

`if` evaluates `test`. When its value is anything other than `#f`, `if` evaluates `consequent` and returns its value. Otherwise it evaluates `alternative`. Only `#f` counts as false, so the empty list `()` and `0` are true.

Without an alternative, the result of a false test is unspecified.

Returns the value of the branch evaluated.

```scheme
(if (> 3 2) 'yes 'no)               ; => yes
(if '() 'true 'false)               ; => true
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`cond`](#cond), [`when`](#when), [`unless`](#unless).

### `cond`

```scheme
(cond clause1 clause2 ...)
```

`cond` tests its clauses in order. The first clause whose test is true is chosen, and the value of its last expression is returned. If no clause is chosen, the result is unspecified.

A clause takes one of these shapes:

`(test expression ...)` evaluates the expressions when `test` is true. With no expressions, the value of `test` itself is returned.

`(test => procedure)` calls `procedure` with the value of `test`.

`(else expression1 expression2 ...)` must be last, and is chosen when no other clause is.

Returns the value of the chosen clause.

```scheme
(define (sign n)
  (cond [(< n 0) 'negative]
        [(= n 0) 'zero]
        [else 'positive]))
(sign -5)                           ; => negative
(cond [(assv 2 '((1 . one) (2 . two))) => cdr] [else #f])   ; => two
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`case`](#case), [`if`](#if), [`exclusive-cond`](#exclusive-cond), [`else`](#else), [`=>`](#).

### `else`

```scheme
(cond ... (else expression1 expression2 ...))
(case key ... (else expression1 expression2 ...))
(guard (variable ... (else expression1 expression2 ...)) body ...)
```

`else` is an auxiliary keyword. It marks the last clause of `cond`, `case`, `guard`, `exclusive-cond` and `record-case`, which is chosen when no other clause is. It is an error to use `else` as an expression.

```scheme
(case 7 [(1 2 3) 'small] [else 'big])   ; => big
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`cond`](#cond), [`case`](#case), [`guard`](09-errors-and-conditions.md#guard).

#### `=>`

```scheme
(cond ... (test => procedure) ...)
(case key ... ((datum ...) => procedure) ...)
```

`=>` is an auxiliary keyword. In a `cond` clause it passes the value of the test to `procedure`. In a `case` clause, and in `guard`, it passes the key or the condition. It is an error to use `=>` as an expression.

```scheme
(cond [(memv 3 '(1 2 3 4)) => length] [else 0])   ; => 2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`cond`](#cond), [`case`](#case).

### `case`

```scheme
(case key clause1 clause2 ...)
```

`case` evaluates `key` and compares it with the data of each clause in turn. A clause is `((datum ...) expression1 expression2 ...)`, and is chosen when one of its data is the same as the key. The expressions of the chosen clause are evaluated, and the value of the last is returned. An `else` clause may come last.

Chez Scheme compares with `equal?`, so strings and lists can be clause data. The R6RS form compares with `eqv?`. A datum that is not a list stands for a one-element list.

A clause may also be `((datum ...) => procedure)`, which calls `procedure` with the key.

Returns the value of the chosen clause, or an unspecified value when none is chosen.

```scheme
(define (kind c)
  (case c
    [(#\a #\e #\i #\o #\u) 'vowel]
    [(#\space #\newline) 'space]
    [else 'consonant]))
(kind #\e)                          ; => vowel
(case "two" [("one") 1] [("two") 2])   ; => 2
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`cond`](#cond), [`record-case`](#record-case), [`else`](#else).

### `when`

```scheme
(when test expression1 expression2 ...)
```

`when` evaluates `test`. When it is true, the expressions are evaluated in order, and the value of the last is returned. When it is false, the result is unspecified.

Returns the value of the last expression, or an unspecified value.

```scheme
(when (> 3 2) (display "bigger") (newline))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`unless`](#unless), [`if`](#if).

### `unless`

```scheme
(unless test expression1 expression2 ...)
```

`unless` evaluates `test`. When it is false, the expressions are evaluated in order, and the value of the last is returned. When it is true, the result is unspecified.

Returns the value of the last expression, or an unspecified value.

```scheme
(unless (file-exists? "/tmp/x") (display "no file"))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`when`](#when), [`if`](#if).

### `and`

```scheme
(and expression ...)
```

`and` evaluates its expressions from left to right. It stops at the first that is `#f` and returns `#f`. Otherwise it returns the value of the last. `(and)` is `#t`.

The last expression is in tail position.

Returns `#f`, or the value of the last expression.

```scheme
(and 1 2 'c)                        ; => c
(and (> 2 1) (< 2 1))               ; => #f
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`or`](#or), [`not`](02-data-types.md#not).

### `or`

```scheme
(or expression ...)
```

`or` evaluates its expressions from left to right, and returns the first value that is not `#f`. If all are `#f`, it returns `#f`. `(or)` is `#f`.

Returns the first true value, or `#f`.

```scheme
(or #f '() 3)                       ; => ()
(or (memv 5 '(1 2)) 'none)          ; => none
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`and`](#and).

### `exclusive-cond`

```scheme
(exclusive-cond clause1 clause2 ...)
```

`exclusive-cond` has the syntax and meaning of `cond`, but tells the compiler that at most one test can be true. The compiler may then test the clauses in any order, for example the most likely first when profiling data is loaded.

Returns the value of the chosen clause.

```scheme
(define (classify n)
  (exclusive-cond [(< n 0) 'neg] [(= n 0) 'zero] [(> n 0) 'pos]))
(classify 3)                        ; => pos
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`cond`](#cond).

### `record-case`

```scheme
(record-case expression clause1 clause2 ...)
```

`record-case` dispatches on the first element of a list. `expression` must evaluate to a pair whose car is a symbol, the tag. Each clause is `((key ...) formals body ...)`. The clause whose keys include the tag is chosen, and `formals` is bound to the rest of the list, as in `lambda`. An `else` clause may come last.

Returns the value of the chosen clause.

```scheme
(define (eval-op e)
  (record-case e
    [(add) (x y) (+ x y)]
    [(neg) (x) (- x)]
    [else 'unknown]))
(eval-op '(add 2 3))                ; => 5
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`case`](#case).

## Sequencing

### `begin`

```scheme
(begin form ...)
```

`begin` evaluates its forms from left to right and returns the value of the last. At the top level, or at the start of a body, a `begin` of definitions is spliced into the surrounding forms, so it may contain definitions. `(begin)` with no forms is allowed only where definitions are.

Returns the value of the last form.

```scheme
(begin (display "one ") (display "two") (newline) 'done)
; prints "one two" and returns done
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`lambda`](05-procedures-and-continuations.md#lambda).

### `pariah`

```scheme
(pariah expression1 expression2 ...)
```

`pariah` evaluates its expressions like `begin`. It tells the compiler that this code is seldom reached, so the compiler can arrange the more common path to run faster.

Returns the value of the last expression.

```scheme
(if (fixnum? x) (fx+ x 1) (pariah (slow-path x)))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`begin`](#begin).

## Iteration

Scheme's usual loop is a named `let`, described in [Binding](04-binding.md#let), or a recursive procedure. `do` is the built-in iteration form.

### `do`

```scheme
(do ((variable init step) ...) (test expression ...) command ...)
```

`do` is an iteration form. It binds each variable to its init. Then, on each pass, it evaluates `test`. When the test is true, the expressions after it are evaluated, and the value of the last is returned. Otherwise the commands are evaluated, each variable that has a step is rebound to the value of its step, and the next pass begins.

A variable without a step keeps its value from pass to pass.

Returns the value of the last expression after the test, or an unspecified value when there is none.

```scheme
(do ([i 0 (+ i 1)] [sum 0 (+ sum i)])
    ((= i 5) sum))                  ; => 10
(do ([v (make-vector 3)] [i 0 (+ i 1)])
    ((= i 3) v)
  (vector-set! v i (* i i)))        ; => #(0 1 4)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let`](04-binding.md#let).

## Promises

A promise delays a computation until its value is needed, and then remembers it.

### `delay`

```scheme
(delay expression)
```

`delay` returns a promise for `expression`. The expression is evaluated the first time the promise is forced with `force`, and its value is remembered and returned by every later `force`.

Returns a promise.

```scheme
(define p (delay (begin (display "computing ") 42)))
(force p)                           ; prints "computing " and returns 42
(force p)                           ; => 42
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`force`](#force).

### `force`

```scheme
(force procedure)
```

`force` returns the value of a promise made by `delay`, evaluating its expression the first time.

Returns an object.

```scheme
(force (delay (* 6 7)))              ; => 42
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`delay`](#delay).

## Timing

### `time`

```scheme
(time expression)
```

`time` evaluates `expression` and prints, on the console output port, how long it took and how much it allocated: the number of collections, the processor and real time, and the bytes allocated. It returns the values of the expression.

Returns the values of the expression.

```scheme
(time (let loop ([i 0]) (when (< i 1000000) (loop (+ i 1)))))
; prints lines such as "    0.003421000s elapsed cpu time"
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`statistics`](../library/13-time-and-dates.md#statistics), [`sstats-print`](../library/13-time-and-dates.md#sstats-print).

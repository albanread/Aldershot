# Macros

A macro is a keyword whose uses are rewritten, before the program runs, into other forms. Macros let you add new special forms to the language. Chez Scheme's macros are hygienic, which means that names introduced by a macro cannot clash with the names in the code that uses it.

There are two ways to write a transformer, the code that does the rewriting. `syntax-rules` matches the use against patterns and fills in templates. `syntax-case` does the same, but the output is an ordinary Scheme expression that runs at expansion time, so it can compute anything. Both work on syntax objects, which are data that carry, with each identifier, the lexical context it came from.

```mermaid
flowchart LR
    R["read: text to data"] --> X["expand: macros rewritten"]
    X --> C["compile or interpret"]
    C --> V["run: the values"]
```

[`expand`](11-evaluation-and-environments.md#expand) shows the result of expansion for any form.

## Defining macros

### `define-syntax`

```scheme
(define-syntax keyword transformer-expression)
```

`define-syntax` binds `keyword` to a macro. `transformer-expression` is evaluated at expansion time. Its value is a transformer. This is usually made by `syntax-rules`, or is a procedure of one argument that takes a syntax object and returns the expansion, which is where `syntax-case` is used.

At the top level the binding is global. Inside a body it is local, and is visible to the whole body, as an internal definition is.

Returns an unspecified value.

```scheme
(define-syntax swap!
  (syntax-rules ()
    [(_ a b) (let ([tmp a]) (set! a b) (set! b tmp))]))
(define x 1) (define y 2)
(swap! x y)
(list x y)                          ; => (2 1)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-rules`](#syntax-rules), [`syntax-case`](#syntax-case), [`let-syntax`](#let-syntax).

### `let-syntax`

```scheme
(let-syntax ((keyword transformer-expression) ...) form1 form2 ...)
```

`let-syntax` binds the keywords to macros for its forms only. The transformers are evaluated in the outer environment, so they cannot refer to each other. In Chez Scheme the forms are spliced into the surrounding body, like `begin`, so they may be definitions.

Returns the value of the last form.

```scheme
(let-syntax ([twice (syntax-rules () [(_ e) (begin e e)])])
  (twice (display "hi ")))          ; prints "hi hi "
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`letrec-syntax`](#letrec-syntax), [`define-syntax`](#define-syntax).

### `letrec-syntax`

```scheme
(letrec-syntax ((keyword transformer-expression) ...) form1 form2 ...)
```

`letrec-syntax` is like `let-syntax`, but the transformers are evaluated in an environment where all the new keywords are visible, so the macros may use each other and themselves.

Returns the value of the last form.

```scheme
(letrec-syntax ([my-or (syntax-rules ()
                         [(_) #f]
                         [(_ e) e]
                         [(_ e r ...) (let ([t e]) (if t t (my-or r ...)))])])
  (my-or #f 3))                     ; => 3
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let-syntax`](#let-syntax).

## Pattern-based macros

### `syntax-rules`

```scheme
(syntax-rules (literal ...) (pattern template) ...)
```

`syntax-rules` makes a transformer from a list of rules. The use of the macro is matched against each pattern in turn. The first pattern that matches is chosen, and its template, with the pattern variables replaced by what they matched, is the expansion.

In a pattern, an identifier is a pattern variable unless it is in the literal list, where it must match the same keyword. The first element of a pattern is ignored, and by custom it is written `_`. `pattern ...` matches zero or more of `pattern`. Vectors and dotted tails are allowed.

The expansion is hygienic. Identifiers the template introduces refer to the bindings visible where the macro was defined, and cannot capture the user's variables.

Chez Scheme also accepts a guard (fender) in a rule, written `(pattern fender template)`, where `fender` must be true for the rule to match.

Returns a transformer.

```scheme
(define-syntax my-while
  (syntax-rules ()
    [(_ test body ...)
     (let loop () (when test body ... (loop)))]))
(define i 0)
(my-while (< i 3) (display i) (set! i (+ i 1)))   ; prints 012
```

Errors: A use that matches no rule is a syntax violation, `invalid syntax`, naming the form.

See also: [`define-syntax`](#define-syntax), [`syntax-case`](#syntax-case), [`_`](#_), [`...`](#).

### `_`

```scheme
_
```

`_` is an auxiliary keyword of the macro system. In a `syntax-rules` or `syntax-case` pattern it matches anything and binds nothing. It is an error to use it as an expression.

```scheme
(define-syntax first-of (syntax-rules () [(_ a _ ...) a]))
(first-of 1 2 3)                    ; => 1
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-rules`](#syntax-rules), [`...`](#).

#### `...`

```scheme
pattern ...
```

The ellipsis `...` is an auxiliary keyword of the macro system. In a pattern, it follows a subpattern and matches zero or more copies of it. In a template, it follows a subtemplate and repeats it once for each match. The form `(... ...)` in a template stands for a literal ellipsis.

```scheme
(define-syntax my-list (syntax-rules () [(_ x ...) (list x ...)]))
(my-list 1 2 3)                     ; => (1 2 3)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-rules`](#syntax-rules), [`syntax-case`](#syntax-case), [`_`](#_).

### `identifier-syntax`

```scheme
(identifier-syntax template)
(identifier-syntax (id1 template1) ((set! id2 pattern) template2))
```

`identifier-syntax` makes a transformer for a keyword that is used as a variable. In the first form, every reference to the keyword expands to `template`. In the second, references expand to `template1` and an assignment `(set! keyword value)` is matched against the second clause.

Returns a transformer.

```scheme
(define v (vector 0))
(define-syntax counter
  (identifier-syntax
    [id (vector-ref v 0)]
    [(set! id e) (vector-set! v 0 e)]))
(set! counter 9)
counter                             ; => 9
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-variable-transformer`](#make-variable-transformer), [`define-syntax`](#define-syntax).

## Procedural macros

### `syntax-case`

```scheme
(syntax-case expression (literal ...) clause ...)
clause: (pattern output-expression)
clause: (pattern fender output-expression)
```

`syntax-case` takes apart a syntax object. `expression` is evaluated to a syntax object, usually the argument of a transformer procedure, and is matched against each pattern in turn, as `syntax-rules` matches. The first clause that matches, and whose fender is true, is chosen. Its output expression is evaluated, with the pattern variables bound, and its value is the result.

Unlike `syntax-rules`, the output is an ordinary expression. It uses `syntax` (`#'`) to build syntax from templates, and can run any Scheme code at expansion time.

Returns the value of the chosen output expression.

```scheme
(define-syntax my-if
  (lambda (x)
    (syntax-case x (then else)
      [(_ c then t else e) #'(if c t e)])))
(my-if #t then 'yes else 'no)        ; => yes
```

Errors: When no clause matches, a syntax violation is raised: `invalid syntax`.

See also: [`syntax`](#syntax), [`syntax-rules`](#syntax-rules), [`with-syntax`](#with-syntax), [`quasisyntax`](#quasisyntax).

### `syntax`

```scheme
(syntax template)
#'template
```

`syntax` builds a syntax object from `template`. Pattern variables bound by `syntax-case` or `with-syntax` are replaced by what they matched, with ellipses expanded. Other identifiers keep the lexical context of the macro definition, which makes the result hygienic.

Returns a syntax object.

```scheme
(define-syntax two (lambda (x) (syntax-case x () [(_ e) #'(list e e)])))
(two (+ 1 2))                        ; => (3 3)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-case`](#syntax-case), [`quasisyntax`](#quasisyntax), [`datum->syntax`](#datum-syntax).

### `quasisyntax`

```scheme
(quasisyntax template)
#`template
```

`quasisyntax` is like `syntax`, but parts of the template marked with `unsyntax` (`#,`) or `unsyntax-splicing` (`#,@`) are evaluated, as in `quasiquote`, and their values, which must be syntax objects or lists of them, are inserted in their place.

Returns a syntax object.

```scheme
(define-syntax const-sum
  (lambda (x)
    (syntax-case x ()
      [(_ a b) #`(quote #,(+ (syntax->datum #'a) (syntax->datum #'b)))])))
(const-sum 2 3)                      ; => 5, computed at expansion time
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax`](#syntax), [`unsyntax`](#unsyntax), [`unsyntax-splicing`](#unsyntax-splicing).

### `unsyntax`

```scheme
(unsyntax expression)
#,expression
```

`unsyntax` is valid only inside `quasisyntax`. It marks `expression` to be evaluated, and its value, a syntax object, takes its place.

```scheme
#`(+ 1 #,(datum->syntax #'here 2))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`quasisyntax`](#quasisyntax), [`unsyntax-splicing`](#unsyntax-splicing).

### `unsyntax-splicing`

```scheme
(unsyntax-splicing expression)
#,@expression
```

`unsyntax-splicing` is valid only inside a list in `quasisyntax`. `expression` must evaluate to a list of syntax objects, which are spliced in.

```scheme
#`(list #,@(list #'1 #'2))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`quasisyntax`](#quasisyntax), [`unsyntax`](#unsyntax).

### `with-syntax`

```scheme
(with-syntax ((pattern expression) ...) body1 body2 ...)
```

`with-syntax` binds pattern variables, as `syntax-case` does, by matching each `expression` against its pattern. The body may then use them in `syntax` templates. It is a convenient way to name intermediate pieces of syntax.

Returns the value of the last body form.

```scheme
(define-syntax make-pair-of
  (lambda (x)
    (syntax-case x ()
      [(_ e) (with-syntax ([(t) (generate-temporaries '(t))])
               #'(let ([t e]) (cons t t)))])))
(make-pair-of 5)                     ; => (5 . 5)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-case`](#syntax-case), [`generate-temporaries`](#generate-temporaries).

### `datum`

```scheme
(datum template)
```

`datum` is used inside a `syntax-case` output expression. `(datum template)` is the same as `(syntax->datum (syntax template))`, which builds the template and strips its lexical context.

Returns a datum.

```scheme
(define-syntax count-args
  (lambda (x) (syntax-case x () [(_ e ...) (length (datum (e ...)))])))
(count-args a b c)                   ; => 3
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax->datum`](#syntax-datum), [`syntax`](#syntax).

### `make-variable-transformer`

```scheme
(make-variable-transformer procedure)
```

`make-variable-transformer` wraps a transformer procedure so that the keyword it is bound to may also appear as the target of `set!`. The procedure then receives `(set! keyword expression)` forms as well as ordinary uses.

Returns an object.

```scheme
(define-syntax x
  (make-variable-transformer
    (lambda (s) (syntax-case s (set!) [(set! _ e) #'(display e)] [_ #'42]))))
(set! x 'hello)                      ; prints hello
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`identifier-syntax`](#identifier-syntax), [`define-syntax`](#define-syntax).

## Identifiers

### `identifier?`

```scheme
(identifier? obj)
```

`identifier?` returns `#t` when `obj` is a syntax object that represents an identifier, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(identifier? #'car)                  ; => #t
(identifier? #'(car x))              ; => #f
```

See also: [`bound-identifier=?`](#bound-identifier), [`free-identifier=?`](#free-identifier).

### `bound-identifier=?`

```scheme
(bound-identifier=? id1 id2)
```

`bound-identifier=?` returns `#t` when the two identifiers would bind each other, that is, when a binding of one would capture a reference to the other. It is used to detect duplicate names in a binding form.

Returns `#t` or `#f`.

```scheme
(bound-identifier=? #'x #'x)         ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`free-identifier=?`](#free-identifier), [`identifier?`](#identifier).

### `free-identifier=?`

```scheme
(free-identifier=? id1 id2)
```

`free-identifier=?` returns `#t` when the two identifiers refer to the same binding where they appear, or are both unbound and have the same name. Literals in `syntax-case` patterns are matched in this way.

Returns `#t` or `#f`.

```scheme
(free-identifier=? #'car #'car)      ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`bound-identifier=?`](#bound-identifier), [`literal-identifier=?`](#literal-identifier).

### `literal-identifier=?`

```scheme
(literal-identifier=? id1 id2)
```

`literal-identifier=?` returns `#t` when two identifiers match as literals of a pattern. In Chez Scheme it behaves as `free-identifier=?`, except that it treats two unbound identifiers with the same name as equal even across libraries.

Returns `#t` or `#f`.

```scheme
(literal-identifier=? #'else #'else) ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`free-identifier=?`](#free-identifier).

### `generate-temporaries`

```scheme
(generate-temporaries obj)
```

`generate-temporaries` returns a list of fresh identifiers, one for each element of `list`, which may be a list or a syntax object that is a list. The identifiers are distinct from every other identifier.

Returns a list.

```scheme
(length (generate-temporaries '(a b c)))   ; => 3
```

See also: [`with-syntax`](#with-syntax).

## Converting syntax and data

### `syntax->datum`

```scheme
(syntax->datum obj)
```

`syntax->datum` strips a syntax object of its lexical context and returns the plain datum it represents: symbols for identifiers, and lists, vectors and constants for the rest.

Returns an object.

```scheme
(syntax->datum #'(a (b) 3))          ; => (a (b) 3)
```

See also: [`datum->syntax`](#datum-syntax), [`syntax-object->datum`](#syntax-object-datum).

### `syntax-object->datum`

```scheme
(syntax-object->datum obj)
```

`syntax-object->datum` is Chez Scheme's older name for `syntax->datum`.

Returns an object.

```scheme
(syntax-object->datum #'x)           ; => x
```

See also: [`syntax->datum`](#syntax-datum).

### `datum->syntax`

```scheme
(datum->syntax id obj)
```

`datum->syntax` makes a syntax object from `obj` with the lexical context of the identifier `id`. A macro uses it to introduce an identifier that is meant to capture, or be captured by, the user's code.

Returns a syntax object.

```scheme
(define-syntax with-it
  (lambda (x)
    (syntax-case x ()
      [(k e body) (with-syntax ([it (datum->syntax #'k 'it)])
                    #'(let ([it e]) body))])))
(with-it 10 (* it it))               ; => 100
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`syntax->datum`](#syntax-datum), [`datum->syntax-object`](#datum-syntax-object).

### `datum->syntax-object`

```scheme
(datum->syntax-object id obj)
```

`datum->syntax-object` is Chez Scheme's older name for `datum->syntax`.

Returns a syntax object.

```scheme
(datum->syntax-object #'here 'name)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`datum->syntax`](#datum-syntax).

### `syntax->list`

```scheme
(syntax->list obj)
```

`syntax->list` turns a syntax object that represents a proper list into a list of syntax objects. It is useful when a transformer walks the elements itself.

Returns a list.

```scheme
(map syntax->datum (syntax->list #'(a b c)))   ; => (a b c)
```

See also: [`syntax->vector`](#syntax-vector).

### `syntax->vector`

```scheme
(syntax->vector obj)
```

`syntax->vector` turns a syntax object that represents a vector into a vector of syntax objects.

Returns a vector.

```scheme
(vector-length (syntax->vector #'#(1 2 3)))   ; => 3
```

See also: [`syntax->list`](#syntax-list).

### `syntax->annotation`

```scheme
(syntax->annotation obj)
```

`syntax->annotation` returns the annotation that a syntax object carries, which records the source position of the form, or `#f` when it has none.

Returns an object.

```scheme
(syntax->annotation #'x)
```

See also: [`annotation?`](../library/18-source-objects.md#annotation), [`annotation-source`](../library/18-source-objects.md#annotation-source).

### `quote-syntax`

```scheme
(quote-syntax datum)
```

`quote-syntax` returns a syntax object for `datum`, with the lexical context of the place where it appears, but without replacing pattern variables. It is the primitive on which `syntax` is built.

Returns a syntax object.

```scheme
(identifier? (quote-syntax car))     ; => #t
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax`](#syntax).

### `with-implicit`

```scheme
(with-implicit (id identifier ...) body1 body2 ...)
```

`with-implicit` binds each `identifier` in the body to an identifier with that name and the lexical context of `id`. It is a short way to write the common use of `datum->syntax` that lets a macro bind a name its user can see.

Returns the value of the last body form.

```scheme
(define-syntax loop-forever
  (lambda (x)
    (syntax-case x ()
      [(k e ...) (with-implicit (k break)
                   #'(call/cc (lambda (break) (let f () e ... (f)))))])))
(let ([n 0]) (loop-forever (set! n (+ n 1)) (when (= n 3) (break n))))   ; => 3
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`datum->syntax`](#datum-syntax).

## Reporting errors

### `syntax-violation`

```scheme
(syntax-violation who message form)
(syntax-violation who message form subform)
```

`syntax-violation` raises a condition of type `&syntax`, with `&who` and `&message` conditions. A transformer calls it to report a malformed use. `who` is a symbol, a string or `#f`. When it is `#f`, the name is taken from `form`.

It does not return to its caller.

```scheme
(define-syntax only-symbols
  (lambda (x)
    (syntax-case x ()
      [(_ e) (if (symbol? (syntax->datum #'e)) #''ok
                 (syntax-violation 'only-symbols "not a symbol" x #'e))])))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`syntax-error`](#syntax-error), [`&syntax`](10-condition-types.md#syntax).

### `syntax-error`

```scheme
(syntax-error form string ...)
```

`syntax-error` is Chez Scheme's simpler way to report a syntax error. The strings are joined to make the message, which is reported with `form`.

It does not return to its caller.

```scheme
(syntax-error #'(bad form) "invalid use of " "bad")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`syntax-violation`](#syntax-violation).

## Expansion-time tools

### `fluid-let-syntax`

```scheme
(fluid-let-syntax ((keyword transformer-expression) ...) form1 form2 ...)
```

`fluid-let-syntax` rebinds keywords that are already bound, for the expansion of its forms. Unlike `let-syntax`, the new binding is seen by every reference to the keyword, including those introduced by other macros expanded inside.

Returns the value of the last form.

```scheme
(define-syntax current-name (identifier-syntax 'outer))
(define-syntax show (syntax-rules () [(_) current-name]))
(fluid-let-syntax ([current-name (identifier-syntax 'inner)]) (show))   ; => inner
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`let-syntax`](#let-syntax).

### `define-property`

```scheme
(define-property identifier key expression)
```

`define-property` attaches a property to the binding of `identifier`. `key` is another identifier, and the value of `expression`, evaluated at expansion time, is the property's value. A transformer can read it through the lookup procedure that a transformer of the form `(lambda (x) (lambda (lookup) ...))` receives.

Returns an unspecified value.

```scheme
(define info)
(define-property car info "takes the first element")
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`define-syntax`](#define-syntax).

### `meta`

```scheme
(meta definition)
```

`meta` marks a definition as one to be evaluated at expansion time, so that transformers defined after it can use it. The binding is not available at run time.

```scheme
(meta define (helper x) (list x x))
(define-syntax dbl
  (lambda (x)
    (syntax-case x ()
      [(_ e) #`(quote #,(datum->syntax #'e (helper (syntax->datum #'e))))])))
(dbl a)                              ; => (a a)
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`meta-cond`](#meta-cond), [`eval-when`](08-libraries-and-modules.md#eval-when).

### `meta-cond`

```scheme
(meta-cond clause1 clause2 ...)
```

`meta-cond` is a `cond` whose tests are evaluated at expansion time. The chosen clause's forms replace the `meta-cond`, and the other clauses are discarded without being expanded. It is used to choose code by machine type or by an option.

Returns the value of the chosen clause.

```scheme
(meta-cond
  [(eq? (machine-type) 'tarm64le) (define arch "arm")]
  [else (define arch "intel")])
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`meta`](#meta), [`cond`](03-expressions-and-control.md#cond).

### `make-compile-time-value`

```scheme
(make-compile-time-value obj)
```

`make-compile-time-value` wraps `obj` so that it can be bound with `define-syntax` without being mistaken for a transformer. A transformer can then look the value up with the lookup procedure it receives.

Returns a compile-time value.

```scheme
(define-syntax table-size (make-compile-time-value 64))
```

See also: [`compile-time-value?`](#compile-time-value), [`compile-time-value-value`](#compile-time-value-value).

### `compile-time-value?`

```scheme
(compile-time-value? obj)
```

`compile-time-value?` returns `#t` when `obj` was made by `make-compile-time-value`.

Returns `#t` or `#f`.

```scheme
(compile-time-value? (make-compile-time-value 1))   ; => #t
```

See also: [`make-compile-time-value`](#make-compile-time-value).

### `compile-time-value-value`

```scheme
(compile-time-value-value ctv)
```

`compile-time-value-value` returns the object that a compile-time value wraps.

Returns an object.

```scheme
(compile-time-value-value (make-compile-time-value 1))   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-compile-time-value`](#make-compile-time-value).

## Older forms

### `extend-syntax`

```scheme
(extend-syntax (name keyword ...) (pattern fender expansion) ...)
```

`extend-syntax` defines a macro in the older, non-hygienic style of Chez Scheme. Each clause has a pattern, an optional fender and an expansion. It remains for old programs, but new code uses `syntax-rules` or `syntax-case`.

```scheme
(extend-syntax (my-unless) [(my-unless test e ...) (if test #f (begin e ...))])
(my-unless #f 'ran)                  ; => ran
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`syntax-rules`](#syntax-rules).

# Pairs and lists

A pair holds two values, its car and its cdr. A list is a chain of pairs, each holding one element in its car and the rest of the list in its cdr, ending in the empty list `()`. Lists are Scheme's most common data structure, and Scheme programs are themselves lists.

```scheme
(cons 1 (cons 2 (cons 3 '())))   ; => (1 2 3)
```

An association list, or alist, is a list of pairs, each a key and a value. The Declaritive library's events, JSON objects and the cursor library's rows are alists.

## Pairs

### `pair?`

```scheme
(pair? obj)
```

`pair?` returns `#t` when `obj` is a pair. The empty list is not a pair.

Returns `#t` or `#f`.

```scheme
(pair? '(a))                         ; => #t
(pair? '())                          ; => #f
```

See also: [`null?`](#null), [`list?`](#list), [`cons`](#cons).

### `cons`

```scheme
(cons obj1 obj2)
```

`cons` creates a new pair whose car is `obj1` and whose cdr is `obj2`. A list is a chain of pairs ending in the empty list.

Returns a pair.

```scheme
(cons 1 '(2 3))                      ; => (1 2 3)
(cons 1 2)                           ; => (1 . 2)
```

See also: [`car`](#car), [`cdr`](#cdr), [`list`](#list-1), [`cons*`](#cons-1).

### `car`

```scheme
(car pair)
```

`car` returns the first field of a pair, which is the first element of a list.

Returns the car of the pair.

```scheme
(car '(a b c))                       ; => a
```

Errors: An argument that is not a pair raises a condition: `Exception in car: 5 is not a pair`.

See also: [`cdr`](#cdr), [`cadr`](#cadr), [`set-car!`](#set-car).

### `cdr`

```scheme
(cdr pair)
```

`cdr` returns the second field of a pair, which is the rest of a list after its first element.

Returns the cdr of the pair.

```scheme
(cdr '(a b c))                       ; => (b c)
```

Errors: An argument that is not a pair raises a condition: `Exception in cdr: () is not a pair`.

See also: [`car`](#car), [`cddr`](#cddr), [`set-cdr!`](#set-cdr).

### `set-car!`

```scheme
(set-car! pair obj)
```

`set-car!` stores `obj` in the car of `pair`. A pair from a quoted constant must not be changed.

Returns an unspecified value.

```scheme
(define p (list 1 2))
(set-car! p 'one)
p                                    ; => (one 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-cdr!`](#set-cdr), [`car`](#car).

### `set-cdr!`

```scheme
(set-cdr! pair obj)
```

`set-cdr!` stores `obj` in the cdr of `pair`.

Returns an unspecified value.

```scheme
(define p (list 1 2))
(set-cdr! p '(3))
p                                    ; => (1 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-car!`](#set-car), [`cdr`](#cdr).

### `car-cas!`

```scheme
(car-cas! pair old new)
```

`car-cas!` atomically replaces the car of `pair` with `new` when it is currently `eq?` to `old`, for use between threads. It returns `#t` when the replacement was made.

Returns `#t` or `#f`.

```scheme
(define p (cons 0 '()))
(car-cas! p 0 1)                     ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`cdr-cas!`](#cdr-cas), [`box-cas!`](08-boxes-hashtables-and-enumerations.md#box-cas).

### `cdr-cas!`

```scheme
(cdr-cas! pair old new)
```

`cdr-cas!` atomically replaces the cdr of `pair` with `new` when it is currently `eq?` to `old`. It returns `#t` when the replacement was made.

Returns `#t` or `#f`.

```scheme
(define p (cons 0 'a))
(cdr-cas! p 'b 'c)                   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`car-cas!`](#car-cas).

#### `caar`

```scheme
(caar pair)
```

`caar` composes 2 pair accessors. It applies `car` then `car` to `pair`, so `(caar x)` is `(car (car x))`.

Returns the object reached.

```scheme
(caar '((1 2) (3 4) 5 6))   ; => 1
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cadr`

```scheme
(cadr pair)
```

`cadr` composes 2 pair accessors. It applies `cdr` then `car` to `pair`, so `(cadr x)` is `(car (cdr x))`.

Returns the object reached.

```scheme
(cadr '((1 2) (3 4) 5 6))   ; => (3 4)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdar`

```scheme
(cdar pair)
```

`cdar` composes 2 pair accessors. It applies `car` then `cdr` to `pair`, so `(cdar x)` is `(cdr (car x))`.

Returns the object reached.

```scheme
(cdar '((1 2) (3 4) 5 6))   ; => (2)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cddr`

```scheme
(cddr pair)
```

`cddr` composes 2 pair accessors. It applies `cdr` then `cdr` to `pair`, so `(cddr x)` is `(cdr (cdr x))`.

Returns the object reached.

```scheme
(cddr '((1 2) (3 4) 5 6))   ; => (5 6)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caaar`

```scheme
(caaar pair)
```

`caaar` composes 3 pair accessors. It applies `car` then `car` then `car` to `pair`, so `(caaar x)` is `(car (car (car x)))`.

Returns the object reached.

```scheme
(caaar '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caadr`

```scheme
(caadr pair)
```

`caadr` composes 3 pair accessors. It applies `cdr` then `car` then `car` to `pair`, so `(caadr x)` is `(car (car (cdr x)))`.

Returns the object reached.

```scheme
(caadr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cadar`

```scheme
(cadar pair)
```

`cadar` composes 3 pair accessors. It applies `car` then `cdr` then `car` to `pair`, so `(cadar x)` is `(car (cdr (car x)))`.

Returns the object reached.

```scheme
(cadar '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caddr`

```scheme
(caddr pair)
```

`caddr` composes 3 pair accessors. It applies `cdr` then `cdr` then `car` to `pair`, so `(caddr x)` is `(car (cdr (cdr x)))`.

Returns the object reached.

```scheme
(caddr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdaar`

```scheme
(cdaar pair)
```

`cdaar` composes 3 pair accessors. It applies `car` then `car` then `cdr` to `pair`, so `(cdaar x)` is `(cdr (car (car x)))`.

Returns the object reached.

```scheme
(cdaar '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdadr`

```scheme
(cdadr pair)
```

`cdadr` composes 3 pair accessors. It applies `cdr` then `car` then `cdr` to `pair`, so `(cdadr x)` is `(cdr (car (cdr x)))`.

Returns the object reached.

```scheme
(cdadr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cddar`

```scheme
(cddar pair)
```

`cddar` composes 3 pair accessors. It applies `car` then `cdr` then `cdr` to `pair`, so `(cddar x)` is `(cdr (cdr (car x)))`.

Returns the object reached.

```scheme
(cddar '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdddr`

```scheme
(cdddr pair)
```

`cdddr` composes 3 pair accessors. It applies `cdr` then `cdr` then `cdr` to `pair`, so `(cdddr x)` is `(cdr (cdr (cdr x)))`.

Returns the object reached.

```scheme
(cdddr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caaaar`

```scheme
(caaaar pair)
```

`caaaar` composes 4 pair accessors. It applies `car` then `car` then `car` then `car` to `pair`, so `(caaaar x)` is `(car (car (car (car x))))`.

Returns the object reached.

```scheme
(caaaar '((((1)))))                  ; => 1
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caaadr`

```scheme
(caaadr pair)
```

`caaadr` composes 4 pair accessors. It applies `cdr` then `car` then `car` then `car` to `pair`, so `(caaadr x)` is `(car (car (car (cdr x))))`.

Returns the object reached.

```scheme
(caaadr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caadar`

```scheme
(caadar pair)
```

`caadar` composes 4 pair accessors. It applies `car` then `cdr` then `car` then `car` to `pair`, so `(caadar x)` is `(car (car (cdr (car x))))`.

Returns the object reached.

```scheme
(caadar '((1 (2))))                  ; => 2
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caaddr`

```scheme
(caaddr pair)
```

`caaddr` composes 4 pair accessors. It applies `cdr` then `cdr` then `car` then `car` to `pair`, so `(caaddr x)` is `(car (car (cdr (cdr x))))`.

Returns the object reached.

```scheme
(caaddr '(1 2 (3)))                  ; => 3
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cadaar`

```scheme
(cadaar pair)
```

`cadaar` composes 4 pair accessors. It applies `car` then `car` then `cdr` then `car` to `pair`, so `(cadaar x)` is `(car (cdr (car (car x))))`.

Returns the object reached.

```scheme
(cadaar '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cadadr`

```scheme
(cadadr pair)
```

`cadadr` composes 4 pair accessors. It applies `cdr` then `car` then `cdr` then `car` to `pair`, so `(cadadr x)` is `(car (cdr (car (cdr x))))`.

Returns the object reached.

```scheme
(cadadr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `caddar`

```scheme
(caddar pair)
```

`caddar` composes 4 pair accessors. It applies `car` then `cdr` then `cdr` then `car` to `pair`, so `(caddar x)` is `(car (cdr (cdr (car x))))`.

Returns the object reached.

```scheme
(caddar '((1 2 3)))                  ; => 3
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cadddr`

```scheme
(cadddr pair)
```

`cadddr` composes 4 pair accessors. It applies `cdr` then `cdr` then `cdr` then `car` to `pair`, so `(cadddr x)` is `(car (cdr (cdr (cdr x))))`.

Returns the object reached.

```scheme
(cadddr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdaaar`

```scheme
(cdaaar pair)
```

`cdaaar` composes 4 pair accessors. It applies `car` then `car` then `car` then `cdr` to `pair`, so `(cdaaar x)` is `(cdr (car (car (car x))))`.

Returns the object reached.

```scheme
(cdaaar '((((1 2)))))                ; => (2)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdaadr`

```scheme
(cdaadr pair)
```

`cdaadr` composes 4 pair accessors. It applies `cdr` then `car` then `car` then `cdr` to `pair`, so `(cdaadr x)` is `(cdr (car (car (cdr x))))`.

Returns the object reached.

```scheme
(cdaadr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdadar`

```scheme
(cdadar pair)
```

`cdadar` composes 4 pair accessors. It applies `car` then `cdr` then `car` then `cdr` to `pair`, so `(cdadar x)` is `(cdr (car (cdr (car x))))`.

Returns the object reached.

```scheme
(cdadar '((1 (2 3))))                ; => (3)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdaddr`

```scheme
(cdaddr pair)
```

`cdaddr` composes 4 pair accessors. It applies `cdr` then `cdr` then `car` then `cdr` to `pair`, so `(cdaddr x)` is `(cdr (car (cdr (cdr x))))`.

Returns the object reached.

```scheme
(cdaddr '(1 2 (3 4)))                ; => (4)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cddaar`

```scheme
(cddaar pair)
```

`cddaar` composes 4 pair accessors. It applies `car` then `car` then `cdr` then `cdr` to `pair`, so `(cddaar x)` is `(cdr (cdr (car (car x))))`.

Returns the object reached.

```scheme
(cddaar '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cddadr`

```scheme
(cddadr pair)
```

`cddadr` composes 4 pair accessors. It applies `cdr` then `car` then `cdr` then `cdr` to `pair`, so `(cddadr x)` is `(cdr (cdr (car (cdr x))))`.

Returns the object reached.

```scheme
(cddadr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cdddar`

```scheme
(cdddar pair)
```

`cdddar` composes 4 pair accessors. It applies `car` then `cdr` then `cdr` then `cdr` to `pair`, so `(cdddar x)` is `(cdr (cdr (cdr (car x))))`.

Returns the object reached.

```scheme
(cdddar '((1 2 3 4)))                ; => (4)
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

#### `cddddr`

```scheme
(cddddr pair)
```

`cddddr` composes 4 pair accessors. It applies `cdr` then `cdr` then `cdr` then `cdr` to `pair`, so `(cddddr x)` is `(cdr (cdr (cdr (cdr x))))`.

Returns the object reached.

```scheme
(cddddr '(((1 2) 3) ((4 5) 6) 7 8 9))
```

Errors: When a step reaches something that is not a pair, a condition of type `&assertion` is raised, naming the accessor.

See also: [`car`](#car), [`cdr`](#cdr).

## Lists

### `null?`

```scheme
(null? obj)
```

`null?` returns `#t` when `obj` is the empty list, `()`.

Returns `#t` or `#f`.

```scheme
(null? '())                          ; => #t
(null? '(a))                         ; => #f
```

See also: [`pair?`](#pair), [`list?`](#list).

### `list?`

```scheme
(list? obj)
```

`list?` returns `#t` when `obj` is a proper list, that is, a chain of pairs that ends in the empty list. It returns `#f` for a cyclic or dotted list.

Returns `#t` or `#f`.

```scheme
(list? '(1 2))                       ; => #t
(list? '(1 . 2))                     ; => #f
```

See also: [`pair?`](#pair), [`null?`](#null).

### `atom?`

```scheme
(atom? obj)
```

`atom?` returns `#t` when `obj` is not a pair. The empty list is an atom.

Returns `#t` or `#f`.

```scheme
(atom? 'x)                           ; => #t
(atom? '(x))                         ; => #f
```

See also: [`pair?`](#pair).

### `list`

```scheme
(list obj ...)
```

`list` returns a new list of its arguments.

Returns a list.

```scheme
(list 1 'two "three")                ; => (1 two "three")
```

See also: [`cons`](#cons), [`list*`](#list-2), [`make-list`](#make-list).

### `list*`

```scheme
(list* obj ... final)
```

`list*` returns a list of its arguments in which the last argument is the tail, not an element. With one argument it returns that argument. It is the same as `cons*`.

Returns a list, or the last argument.

```scheme
(list* 1 2 '(3 4))                   ; => (1 2 3 4)
(list* 1 2 3)                        ; => (1 2 . 3)
```

See also: [`cons*`](#cons-1), [`list`](#list-1).

### `cons*`

```scheme
(cons* obj ... final)
```

`cons*` returns a list of its arguments in which the last argument is the tail.

Returns a list, or the last argument.

```scheme
(cons* 'a 'b '(c))                   ; => (a b c)
```

See also: [`list*`](#list-2), [`cons`](#cons).

### `make-list`

```scheme
(make-list n)
(make-list n obj)
```

`make-list` returns a new list of `n` elements, each `obj`. Without `obj` the elements are unspecified.

Returns a list.

```scheme
(make-list 3 'x)                     ; => (x x x)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`iota`](#iota), [`list`](#list-1).

### `iota`

```scheme
(iota n)
```

`iota` returns the list of the exact integers from 0 up to `n - 1`.

Returns a list.

```scheme
(iota 5)                             ; => (0 1 2 3 4)
(map (lambda (i) (* i i)) (iota 4))  ; => (0 1 4 9)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-list`](#make-list), [`enumerate`](#enumerate).

### `enumerate`

```scheme
(enumerate list)
```

`enumerate` returns a list of the indexes of the elements of `list`, which is `(0 1 ... n-1)` for a list of `n` elements.

Returns a list.

```scheme
(enumerate '(a b c))                 ; => (0 1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`iota`](#iota).

### `length`

```scheme
(length list)
```

`length` returns the number of elements of a proper list.

Returns a non-negative exact integer.

```scheme
(length '(a b c))                    ; => 3
```

Errors: An improper or cyclic list raises a condition: `Exception in length: (a . b) is not a proper list`.

See also: [`list?`](#list).

### `list-copy`

```scheme
(list-copy list)
```

`list-copy` returns a copy of the pairs of a list. The elements themselves are shared.

Returns a list.

```scheme
(list-copy '(1 2 3))                 ; => (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`append`](#append).

## Joining, reversing and parts

### `append`

```scheme
(append list ... obj)
```

`append` returns a list of the elements of all the lists, in order. The last argument is not copied. It becomes the tail of the result, and may be any object. With no arguments it returns `()`.

Returns a list, or the last argument.

```scheme
(append '(1 2) '(3) '(4 5))          ; => (1 2 3 4 5)
(append '(1) 2)                      ; => (1 . 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`append!`](#append-1), [`list-copy`](#list-copy).

### `append!`

```scheme
(append! list ... obj)
```

`append!` is like `append`, but joins the lists by changing their last pairs rather than copying them. It is faster, but destroys its arguments.

Returns a list.

```scheme
(define a (list 1 2))
(append! a (list 3))                 ; => (1 2 3), and a is now (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`append`](#append).

### `reverse`

```scheme
(reverse list)
```

`reverse` returns a new list of the elements of `list` in reverse order.

Returns a list.

```scheme
(reverse '(1 2 3))                   ; => (3 2 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`reverse!`](#reverse-1).

### `reverse!`

```scheme
(reverse! list)
```

`reverse!` reverses a list in place, by changing its pairs, and returns the new first pair. The original list must not be used afterwards.

Returns a list.

```scheme
(reverse! (list 1 2 3))              ; => (3 2 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`reverse`](#reverse).

### `list-tail`

```scheme
(list-tail list k)
```

`list-tail` returns the part of `list` left after dropping its first `k` elements. It shares structure with `list`.

Returns a list.

```scheme
(list-tail '(a b c d) 2)             ; => (c d)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`list-head`](#list-head), [`list-ref`](#list-ref).

### `list-head`

```scheme
(list-head list k)
```

`list-head` returns a new list of the first `k` elements of `list`.

Returns a list.

```scheme
(list-head '(a b c d) 2)             ; => (a b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`list-tail`](#list-tail).

### `list-ref`

```scheme
(list-ref list k)
```

`list-ref` returns element `k` of `list`, counting from 0.

Returns the element.

```scheme
(list-ref '(a b c) 1)                ; => b
```

Errors: An index beyond the list raises a condition of type `&assertion`.

See also: [`list-tail`](#list-tail), [`vector-ref`](06-vectors.md#vector-ref).

### `last-pair`

```scheme
(last-pair pair)
```

`last-pair` returns the last pair of a non-empty list.

Returns a pair.

```scheme
(last-pair '(1 2 3))                 ; => (3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`list-tail`](#list-tail).

### `list-assuming-immutable?`

```scheme
(list-assuming-immutable? obj)
```

`list-assuming-immutable?` returns `#t` when `obj` is a proper list, like `list?`, but may remember the answer in the pairs on the assumption that they are never changed. It is faster for lists that are tested many times. Changing such a list afterwards can give wrong answers.

Returns `#t` or `#f`.

```scheme
(list-assuming-immutable? '(1 2 3))  ; => #t
```

See also: [`list?`](#list).

## Mapping and folding

### `map`

```scheme
(map procedure list1 list2 ...)
```

`map` applies `procedure` to the elements of the lists, taken one from each list in turn, and returns a list of the results. The lists must have the same length. The order in which the procedure is applied is unspecified.

Returns a list.

```scheme
(map + '(1 2 3) '(10 20 30))         ; => (11 22 33)
(map car '((a 1) (b 2)))             ; => (a b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`for-each`](#for-each), [`vector-map`](06-vectors.md#vector-map), [`fold-left`](#fold-left).

### `for-each`

```scheme
(for-each procedure list1 list2 ...)
```

`for-each` applies `procedure` to the elements of the lists in order, from first to last, for its effect.

Returns an unspecified value.

```scheme
(for-each (lambda (x) (display x) (newline)) '(1 2 3))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`map`](#map), [`vector-for-each`](06-vectors.md#vector-for-each).

### `andmap`

```scheme
(andmap procedure list1 list2 ...)
```

`andmap` applies `procedure` to the elements of the lists in order, and stops at the first result that is `#f`. It returns `#f`, or the last result, or `#t` for empty lists. It is Chez Scheme's name for `for-all`.

Returns `#f`, `#t` or the last result.

```scheme
(andmap positive? '(1 2 3))          ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`ormap`](#ormap), [`for-all`](#for-all).

### `ormap`

```scheme
(ormap procedure list1 list2 ...)
```

`ormap` applies `procedure` to the elements of the lists in order, and returns the first result that is not `#f`, or `#f` when there is none. It is Chez Scheme's name for `exists`.

Returns the first true result, or `#f`.

```scheme
(ormap (lambda (x) (and (> x 2) x)) '(1 3 5))   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`andmap`](#andmap), [`exists`](#exists).

### `for-all`

```scheme
(for-all procedure list1 list2 ...)
```

`for-all` returns `#t` when `procedure` returns true for every element, taken from the lists in step. It stops at the first `#f`. The last call is in tail position, so its value is returned.

Returns `#f`, or the last result, or `#t`.

```scheme
(for-all even? '(2 4 6))             ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`exists`](#exists), [`andmap`](#andmap).

### `exists`

```scheme
(exists procedure list1 list2 ...)
```

`exists` returns the first true result of applying `procedure` to the elements of the lists in step, or `#f` when every result is `#f`.

Returns the first true result, or `#f`.

```scheme
(exists (lambda (x y) (> x y)) '(1 5) '(2 3))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`for-all`](#for-all), [`ormap`](#ormap).

### `fold-left`

```scheme
(fold-left procedure init list1 list2 ...)
```

`fold-left` combines the elements of the lists from left to right. It calls `procedure` with the accumulated value and the next elements, starting with `init`, and returns the final accumulated value.

Returns the final value.

```scheme
(fold-left + 0 '(1 2 3))             ; => 6
(fold-left cons '() '(1 2 3))        ; => (((() . 1) . 2) . 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fold-right`](#fold-right), [`map`](#map).

### `fold-right`

```scheme
(fold-right procedure init list1 list2 ...)
```

`fold-right` combines the elements of the lists from right to left. It calls `procedure` with the next elements and the accumulated value, starting with `init`.

Returns the final value.

```scheme
(fold-right cons '() '(1 2 3))       ; => (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fold-left`](#fold-left).

## Searching

### `find`

```scheme
(find procedure list)
```

`find` returns the first element of `list` for which `procedure` returns true, or `#f` when there is none.

Returns the element, or `#f`.

```scheme
(find string? '(1 "two" 3))          ; => "two"
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`memp`](#memp), [`filter`](#filter).

### `memp`

```scheme
(memp procedure list)
```

`memp` returns the first tail of `list` whose car satisfies `procedure`, or `#f`.

Returns a list, or `#f`.

```scheme
(memp even? '(1 3 4 5))              ; => (4 5)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`member`](#member), [`find`](#find).

### `member`

```scheme
(member obj list)
```

`member` returns the first tail of `list` whose car is `equal?` to `obj`, or `#f` when there is none.

Returns a list, or `#f`.

```scheme
(member "b" '("a" "b" "c"))          ; => ("b" "c")
```

See also: [`memv`](#memv), [`memq`](#memq), [`memp`](#memp).

### `memv`

```scheme
(memv obj list)
```

`memv` returns the first tail of `list` whose car is `eqv?` to `obj`, or `#f`.

Returns a list, or `#f`.

```scheme
(memv 2.0 '(1.0 2.0 3.0))            ; => (2.0 3.0)
```

See also: [`member`](#member), [`memq`](#memq).

### `memq`

```scheme
(memq obj list)
```

`memq` returns the first tail of `list` whose car is `eq?` to `obj`, or `#f`.

Returns a list, or `#f`.

```scheme
(memq 'c '(a b c d))                 ; => (c d)
```

See also: [`member`](#member), [`memv`](#memv).

### `filter`

```scheme
(filter procedure list)
```

`filter` returns a list of the elements of `list` for which `procedure` returns true, in their order.

Returns a list.

```scheme
(filter odd? '(1 2 3 4 5))           ; => (1 3 5)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remp`](#remp), [`partition`](#partition).

### `partition`

```scheme
(partition procedure list)
```

`partition` returns two values: a list of the elements for which `procedure` returns true, and a list of the rest.

Returns two values, both lists.

```scheme
(partition odd? '(1 2 3 4))          ; returns (1 3) and (2 4)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`filter`](#filter).

## Removing

### `remp`

```scheme
(remp procedure list)
```

`remp` returns a list of the elements of `list` for which `procedure` returns `#f`.

Returns a list.

```scheme
(remp odd? '(1 2 3 4))               ; => (2 4)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`filter`](#filter), [`remove`](#remove).

### `remove`

```scheme
(remove obj list)
```

`remove` returns a list of the elements of `list` that are not `equal?` to `obj`.

Returns a list.

```scheme
(remove "b" '("a" "b" "c"))          ; => ("a" "c")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remv`](#remv), [`remq`](#remq), [`remove!`](#remove-1), [`remp`](#remp).

### `remv`

```scheme
(remv obj list)
```

`remv` returns a list of the elements of `list` that are not `eqv?` to `obj`.

Returns a list.

```scheme
(remv 2 '(1 2 3 2))                  ; => (1 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remove`](#remove), [`remq`](#remq).

### `remq`

```scheme
(remq obj list)
```

`remq` returns a list of the elements of `list` that are not `eq?` to `obj`.

Returns a list.

```scheme
(remq 'a '(a b a c))                 ; => (b c)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remove`](#remove), [`remv`](#remv).

### `remove!`

```scheme
(remove! obj list)
```

`remove!` is like `remove`, but may reuse the pairs of `list`.

Returns a list.

```scheme
(remove! 1 (list 1 2 1))             ; => (2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remove`](#remove).

### `remv!`

```scheme
(remv! obj list)
```

`remv!` is like `remv`, but may reuse the pairs of `list`.

Returns a list.

```scheme
(remv! 1 (list 1 2 1))               ; => (2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remv`](#remv).

### `remq!`

```scheme
(remq! obj list)
```

`remq!` is like `remq`, but may reuse the pairs of `list`.

Returns a list.

```scheme
(remq! 'a (list 'a 'b))              ; => (b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`remq`](#remq).

## Association lists

### `assp`

```scheme
(assp procedure alist)
```

`assp` returns the first pair of the association list `alist` whose car satisfies `procedure`, or `#f`. An association list is a list of pairs, each a key and a value.

Returns a pair, or `#f`.

```scheme
(assp even? '((1 . a) (2 . b)))      ; => (2 . b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`assoc`](#assoc).

### `assoc`

```scheme
(assoc obj alist)
```

`assoc` returns the first pair of `alist` whose car is `equal?` to `obj`, or `#f`.

Returns a pair, or `#f`.

```scheme
(assoc "b" '(("a" . 1) ("b" . 2)))   ; => ("b" . 2)
```

See also: [`assv`](#assv), [`assq`](#assq), [`assp`](#assp).

### `assv`

```scheme
(assv obj alist)
```

`assv` returns the first pair of `alist` whose car is `eqv?` to `obj`, or `#f`.

Returns a pair, or `#f`.

```scheme
(assv 2 '((1 . one) (2 . two)))      ; => (2 . two)
```

See also: [`assoc`](#assoc), [`assq`](#assq).

### `assq`

```scheme
(assq obj alist)
```

`assq` returns the first pair of `alist` whose car is `eq?` to `obj`, or `#f`. The Declaritive library reads its events with it.

Returns a pair, or `#f`.

```scheme
(assq 'b '((a . 1) (b . 2)))         ; => (b . 2)
```

See also: [`assoc`](#assoc), [`assv`](#assv), [`event-ref`](../riscos/04-declaritive-windows.md#event-ref).

## Substitution

### `subst`

```scheme
(subst new old tree)
```

`subst` returns a copy of the tree of pairs `tree` in which every part that is `equal?` to `old` is replaced by `new`.

Returns the new tree.

```scheme
(subst 'x 'a '(a (b a) c))           ; => (x (b x) c)
```

See also: [`substv`](#substv), [`substq`](#substq), [`subst!`](#subst-1).

### `substv`

```scheme
(substv new old tree)
```

`substv` is like `subst`, but compares with `eqv?`.

Returns the new tree.

```scheme
(substv 0 1 '(1 (2 1)))              ; => (0 (2 0))
```

See also: [`subst`](#subst).

### `substq`

```scheme
(substq new old tree)
```

`substq` is like `subst`, but compares with `eq?`.

Returns the new tree.

```scheme
(substq 'y 'x '(x (x)))              ; => (y (y))
```

See also: [`subst`](#subst).

### `subst!`

```scheme
(subst! new old tree)
```

`subst!` is like `subst`, but changes `tree` in place.

Returns the tree.

```scheme
(subst! 'x 'a (list 'a 'b))          ; => (x b)
```

See also: [`subst`](#subst).

### `substv!`

```scheme
(substv! new old tree)
```

`substv!` is like `substv`, but changes `tree` in place.

Returns the tree.

```scheme
(substv! 0 1 (list 1 2))             ; => (0 2)
```

See also: [`substv`](#substv).

### `substq!`

```scheme
(substq! new old tree)
```

`substq!` is like `substq`, but changes `tree` in place.

Returns the tree.

```scheme
(substq! 'y 'x (list 'x 'z))         ; => (y z)
```

See also: [`substq`](#substq).

## Sorting and merging

### `list-sort`

```scheme
(list-sort procedure list)
```

`list-sort` returns a new list of the elements of `list` sorted by `procedure`, a procedure of two arguments that returns true when the first should come before the second. The sort is stable, so equal elements keep their order.

Returns a list.

```scheme
(list-sort < '(3 1 2))               ; => (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sort`](#sort), [`vector-sort`](06-vectors.md#vector-sort), [`merge`](#merge).

### `sort`

```scheme
(sort procedure list)
```

`sort` is Chez Scheme's name for `list-sort`. It returns a new sorted list, and is stable.

Returns a list.

```scheme
(sort string<? '("pear" "apple" "fig"))   ; => ("apple" "fig" "pear")
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`list-sort`](#list-sort), [`sort!`](#sort-1).

### `sort!`

```scheme
(sort! procedure list)
```

`sort!` sorts a list in place, reusing its pairs, and returns the sorted list. The original list must not be used afterwards.

Returns a list.

```scheme
(sort! > (list 3 1 2))               ; => (3 2 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sort`](#sort).

### `merge`

```scheme
(merge procedure list1 list2)
```

`merge` merges two lists that are already sorted by `procedure` into one sorted list. Elements of `list1` come before equal elements of `list2`.

Returns a list.

```scheme
(merge < '(1 4 7) '(2 3 8))          ; => (1 2 3 4 7 8)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`merge!`](#merge-1), [`sort`](#sort).

### `merge!`

```scheme
(merge! procedure list1 list2)
```

`merge!` is like `merge`, but reuses the pairs of its arguments.

Returns a list.

```scheme
(merge! < (list 1 3) (list 2))       ; => (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`merge`](#merge).

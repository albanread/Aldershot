# Vectors

A vector is a fixed-length sequence of values, indexed from 0, with constant-time access to any element. Chez Scheme also has fxvectors and flvectors, which are vectors specialised to fixnums and flonums, and stencil vectors, which are small sparse vectors used to build other data structures.

## Vectors

### `vector?`

```scheme
(vector? obj)
```

`vector?` returns `#t` when `obj` is a vector, mutable or immutable.

Returns `#t` or `#f`.

```scheme
(vector? '#(1 2))                     ; => #t
```

See also: [`mutable-vector?`](#mutable-vector), [`immutable-vector?`](#immutable-vector).

### `mutable-vector?`

```scheme
(mutable-vector? obj)
```

`mutable-vector?` returns `#t` when `obj` is a vector that can be changed.

Returns `#t` or `#f`.

```scheme
(mutable-vector? (vector 1))         ; => #t
```

See also: [`immutable-vector?`](#immutable-vector).

### `immutable-vector?`

```scheme
(immutable-vector? obj)
```

`immutable-vector?` returns `#t` when `obj` is an immutable vector.

Returns `#t` or `#f`.

```scheme
(immutable-vector? (vector->immutable-vector (vector 1)))   ; => #t
```

See also: [`vector->immutable-vector`](#vector-immutable-vector).

### `make-vector`

```scheme
(make-vector n)
(make-vector n obj)
```

`make-vector` returns a new vector of `n` elements, each `obj`. Without `obj` each element is 0.

Returns a vector.

```scheme
(make-vector 3 'x)                   ; => #(x x x)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector`](#vector-1), [`make-immobile-vector`](#make-immobile-vector).

### `vector`

```scheme
(vector obj ...)
```

`vector` returns a new vector of its arguments.

Returns a vector.

```scheme
(vector 1 "two" 'three)              ; => #(1 "two" three)
```

See also: [`make-vector`](#make-vector), [`list->vector`](#list-vector).

### `vector-length`

```scheme
(vector-length vector)
```

`vector-length` returns the number of elements of a vector.

Returns a non-negative exact integer.

```scheme
(vector-length '#(a b c))             ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-ref`](#vector-ref).

### `vector-ref`

```scheme
(vector-ref vector index)
```

`vector-ref` returns element `index` of a vector, counting from 0.

Returns an object.

```scheme
(vector-ref '#(a b c) 2)              ; => c
```

Errors: An index out of range raises a condition: `Exception in vector-ref: 3 is not a valid index for #(a b c)`.

See also: [`vector-set!`](#vector-set), [`vector-length`](#vector-length).

### `vector-set!`

```scheme
(vector-set! vector index obj)
```

`vector-set!` stores `obj` as element `index` of a mutable vector.

Returns an unspecified value.

```scheme
(define v (vector 1 2 3))
(vector-set! v 0 'one)
v                                    ; => #(one 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-ref`](#vector-ref), [`vector-set-fixnum!`](#vector-set-fixnum).

### `vector-set-fixnum!`

```scheme
(vector-set-fixnum! vector index fx)
```

`vector-set-fixnum!` stores a fixnum in a vector. It is faster than `vector-set!` because the collector does not need to be notified when a fixnum is stored.

Returns an unspecified value.

```scheme
(define v (make-vector 2 0))
(vector-set-fixnum! v 1 42)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-set!`](#vector-set).

### `vector-cas!`

```scheme
(vector-cas! vector index old new)
```

`vector-cas!` atomically replaces element `index` of a vector with `new` when it is currently `eq?` to `old`. It returns `#t` when the replacement was made.

Returns `#t` or `#f`.

```scheme
(define v (vector 0))
(vector-cas! v 0 0 1)                ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`box-cas!`](08-boxes-hashtables-and-enumerations.md#box-cas).

### `vector-fill!`

```scheme
(vector-fill! vector obj)
```

`vector-fill!` stores `obj` in every element of a mutable vector.

Returns an unspecified value.

```scheme
(define v (make-vector 3))
(vector-fill! v 7)
v                                    ; => #(7 7 7)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-vector`](#make-vector).

### `vector->list`

```scheme
(vector->list vector)
```

`vector->list` returns a list of the elements of a vector.

Returns a list.

```scheme
(vector->list '#(1 2 3))              ; => (1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`list->vector`](#list-vector).

### `list->vector`

```scheme
(list->vector list)
```

`list->vector` returns a new vector of the elements of `list`.

Returns a vector.

```scheme
(list->vector '(a b))                ; => #(a b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector->list`](#vector-list).

## Copying and building

### `vector-copy`

```scheme
(vector-copy vector)
(vector-copy vector start end)
```

`vector-copy` returns a new vector with the elements of `vector`, or of its part from `start` up to `end`.

Returns a vector.

```scheme
(vector-copy '#(a b c d) 1 3)         ; => #(b c)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-copy!`](#vector-copy-1), [`vector-append`](#vector-append).

### `vector-copy!`

```scheme
(vector-copy! src src-start dst dst-start n)
```

`vector-copy!` copies `n` elements of `src`, from `src-start`, into `dst` from `dst-start`. The ranges may overlap.

Returns an unspecified value.

```scheme
(define d (make-vector 4 0))
(vector-copy! '#(1 2) 0 d 2 2)
d                                    ; => #(0 0 1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-copy`](#vector-copy).

### `vector-append`

```scheme
(vector-append vector ...)
```

`vector-append` returns a new vector of the elements of all its arguments, in order.

Returns a vector.

```scheme
(vector-append '#(1) '#(2 3))          ; => #(1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-copy`](#vector-copy).

### `vector-set/copy`

```scheme
(vector-set/copy vector index obj)
```

`vector-set/copy` returns a new vector, a copy of `vector` in which element `index` is `obj`. The original is not changed.

Returns a vector.

```scheme
(vector-set/copy '#(a b c) 1 'x)      ; => #(a x c)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`immutable-vector-set/copy`](#immutable-vector-setcopy).

### `vector->immutable-vector`

```scheme
(vector->immutable-vector vector)
```

`vector->immutable-vector` returns an immutable vector with the same elements, or the vector itself when it is already immutable.

Returns an immutable vector.

```scheme
(vector->immutable-vector (vector 1 2))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`immutable-vector`](#immutable-vector-1).

### `immutable-vector`

```scheme
(immutable-vector obj ...)
```

`immutable-vector` returns an immutable vector of its arguments.

Returns an immutable vector.

```scheme
(immutable-vector 1 2 3)             ; => #(1 2 3)
```

See also: [`vector->immutable-vector`](#vector-immutable-vector).

### `immutable-vector-copy`

```scheme
(immutable-vector-copy vector)
(immutable-vector-copy vector start end)
```

`immutable-vector-copy` is like `vector-copy`, but returns an immutable vector.

Returns an immutable vector.

```scheme
(immutable-vector-copy '#(1 2 3) 0 2) ; => #(1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-copy`](#vector-copy).

### `immutable-vector-append`

```scheme
(immutable-vector-append vector ...)
```

`immutable-vector-append` is like `vector-append`, but returns an immutable vector.

Returns an immutable vector.

```scheme
(immutable-vector-append '#(1) '#(2))  ; => #(1 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-append`](#vector-append).

### `immutable-vector-set/copy`

```scheme
(immutable-vector-set/copy vector index obj)
```

`immutable-vector-set/copy` is like `vector-set/copy`, but returns an immutable vector.

Returns an immutable vector.

```scheme
(immutable-vector-set/copy '#(1 2) 0 9)   ; => #(9 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-set/copy`](#vector-setcopy).

### `make-immobile-vector`

```scheme
(make-immobile-vector n)
(make-immobile-vector n obj)
```

`make-immobile-vector` is like `make-vector`, but the vector is never moved by the collector. Its address may then be passed to foreign code.

Returns a vector.

```scheme
(make-immobile-vector 4 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-vector`](#make-vector), [`make-immobile-bytevector`](07-bytevectors.md#make-immobile-bytevector).

## Mapping and sorting

### `vector-map`

```scheme
(vector-map procedure vector1 vector2 ...)
```

`vector-map` applies `procedure` to the elements of the vectors, taken one from each in turn, and returns a new vector of the results. The vectors must have the same length.

Returns a vector.

```scheme
(vector-map * '#(1 2 3) '#(4 5 6))     ; => #(4 10 18)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-for-each`](#vector-for-each), [`map`](03-pairs-and-lists.md#map).

### `vector-for-each`

```scheme
(vector-for-each procedure vector1 vector2 ...)
```

`vector-for-each` applies `procedure` to the elements of the vectors in order, for its effect.

Returns an unspecified value.

```scheme
(vector-for-each (lambda (x) (display x)) '#(1 2 3))   ; prints 123
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-map`](#vector-map).

### `vector-sort`

```scheme
(vector-sort procedure vector)
```

`vector-sort` returns a new vector of the elements of `vector`, sorted by `procedure`. The sort is stable.

Returns a vector.

```scheme
(vector-sort < '#(3 1 2))             ; => #(1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-sort!`](#vector-sort-1), [`list-sort`](03-pairs-and-lists.md#list-sort).

### `vector-sort!`

```scheme
(vector-sort! procedure vector)
```

`vector-sort!` sorts a mutable vector in place.

Returns an unspecified value.

```scheme
(define v (vector 3 1 2))
(vector-sort! < v)
v                                    ; => #(1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`vector-sort`](#vector-sort).

## fxvectors

### `fxvector?`

```scheme
(fxvector? obj)
```

`fxvector?` returns `#t` when `obj` is an fxvector, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(fxvector? #vfx(1 2 3))   ; => #t
```

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `make-fxvector`

```scheme
(make-fxvector n)
(make-fxvector n fx)
```

`make-fxvector` returns a new fxvector of `n` elements. Each element is `fx` when it is given. Otherwise the contents are unspecified.

An fxvector is a vector specialised to fixnums. It stores them unboxed, so `fxvector-ref` and `fxvector-set!` allocate nothing.

Returns an fxvector.

```scheme
(make-fxvector 3 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`fxvector`](#fxvector-1), [`fxvector-ref`](#fxvector-ref), [`fxvector-set!`](#fxvector-set).

### `fxvector`

```scheme
(fxvector fx ...)
```

`fxvector` returns a new fxvector that holds its arguments, which must all be fixnums.

Returns an fxvector.

```scheme
(fxvector 1 2 3)   ; => #vfx(1 2 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector-length`

```scheme
(fxvector-length fxvector)
```

`fxvector-length` returns the number of elements of an fxvector.

Returns a non-negative exact integer.

```scheme
(fxvector-length #vfx(1 2 3))   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector-ref`

```scheme
(fxvector-ref fxvector index)
```

`fxvector-ref` returns element `index` of an fxvector. Indexes start at 0.

Returns a fixnum.

```scheme
(fxvector-ref #vfx(1 2 3) 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector-set!`

```scheme
(fxvector-set! fxvector index fx)
```

`fxvector-set!` stores the fixnum `fx` as element `index` of an fxvector.

Returns an unspecified value.

```scheme
(define v (make-fxvector 2 0))
(fxvector-set! v 0 7)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector-fill!`

```scheme
(fxvector-fill! fxvector fx)
```

`fxvector-fill!` stores `fx` in every element of an fxvector.

Returns an unspecified value.

```scheme
(define v (make-fxvector 4))
(fxvector-fill! v 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector-copy`

```scheme
(fxvector-copy fxvector)
```

`fxvector-copy` returns a new fxvector with the same elements.

Returns an fxvector.

```scheme
(fxvector-copy #vfx(1 2 3))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector-copy!`

```scheme
(fxvector-copy! src src-start dst dst-start n)
```

`fxvector-copy!` copies `n` elements of `src`, from `src-start`, into `dst` from `dst-start`. The two ranges may overlap.

Returns an unspecified value.

```scheme
(define d (make-fxvector 3 0))
(fxvector-copy! #vfx(1 2 3) 0 d 0 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `fxvector->list`

```scheme
(fxvector->list fxvector)
```

`fxvector->list` returns a new list of the elements of an fxvector, in order.

Returns a list.

```scheme
(fxvector->list #vfx(1 2 3))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

### `list->fxvector`

```scheme
(list->fxvector list)
```

`list->fxvector` returns a new fxvector of the elements of `list`, which must all be fixnums.

Returns an fxvector.

```scheme
(list->fxvector '(1 2 3))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-fxvector`](#make-fxvector), [`fxvector-ref`](#fxvector-ref), [`vector`](#vector-1).

## flvectors

### `flvector?`

```scheme
(flvector? obj)
```

`flvector?` returns `#t` when `obj` is an flvector, and `#f` otherwise.

Returns `#t` or `#f`.

```scheme
(flvector? #vfl(1.0 2.0 3.0))   ; => #t
```

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `make-flvector`

```scheme
(make-flvector n)
(make-flvector n fl)
```

`make-flvector` returns a new flvector of `n` elements. Each element is `fl` when it is given. Otherwise the contents are unspecified.

An flvector is a vector specialised to flonums. It stores them unboxed, so `flvector-ref` and `flvector-set!` allocate nothing.

Returns an flvector.

```scheme
(make-flvector 3 0.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`flvector`](#flvector-1), [`flvector-ref`](#flvector-ref), [`flvector-set!`](#flvector-set).

### `flvector`

```scheme
(flvector fl ...)
```

`flvector` returns a new flvector that holds its arguments, which must all be flonums.

Returns an flvector.

```scheme
(flvector 1.0 2.0 3.0)   ; => #vfl(1.0 2.0 3.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector-length`

```scheme
(flvector-length flvector)
```

`flvector-length` returns the number of elements of an flvector.

Returns a non-negative exact integer.

```scheme
(flvector-length #vfl(1.0 2.0 3.0))   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector-ref`

```scheme
(flvector-ref flvector index)
```

`flvector-ref` returns element `index` of an flvector. Indexes start at 0.

Returns a flonum.

```scheme
(flvector-ref #vfl(1.0 2.0 3.0) 1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector-set!`

```scheme
(flvector-set! flvector index fl)
```

`flvector-set!` stores the flonum `fl` as element `index` of an flvector.

Returns an unspecified value.

```scheme
(define v (make-flvector 2 0.0))
(flvector-set! v 0 7.5)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector-fill!`

```scheme
(flvector-fill! flvector fl)
```

`flvector-fill!` stores `fl` in every element of an flvector.

Returns an unspecified value.

```scheme
(define v (make-flvector 4))
(flvector-fill! v 1.0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector-copy`

```scheme
(flvector-copy flvector)
```

`flvector-copy` returns a new flvector with the same elements.

Returns an flvector.

```scheme
(flvector-copy #vfl(1.0 2.0 3.0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector-copy!`

```scheme
(flvector-copy! src src-start dst dst-start n)
```

`flvector-copy!` copies `n` elements of `src`, from `src-start`, into `dst` from `dst-start`. The two ranges may overlap.

Returns an unspecified value.

```scheme
(define d (make-flvector 3 0.0))
(flvector-copy! #vfl(1.0 2.0 3.0) 0 d 0 3)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `flvector->list`

```scheme
(flvector->list flvector)
```

`flvector->list` returns a new list of the elements of an flvector, in order.

Returns a list.

```scheme
(flvector->list #vfl(1.0 2.0 3.0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

### `list->flvector`

```scheme
(list->flvector list)
```

`list->flvector` returns a new flvector of the elements of `list`, which must all be flonums.

Returns an flvector.

```scheme
(list->flvector '(1.0 2.0 3.0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-flvector`](#make-flvector), [`flvector-ref`](#flvector-ref), [`vector`](#vector-1).

## Stencil vectors

### `stencil-vector`

```scheme
(stencil-vector mask obj ...)
```

`stencil-vector` makes a stencil vector, which is a compact vector whose elements correspond to the 1 bits of `mask`. There must be one `obj` for each 1 bit. Stencil vectors are used to build persistent data structures such as hash tries.

Returns a stencil vector.

```scheme
(define s (stencil-vector #b101 'a 'b))
(stencil-vector-ref s 1)             ; => b
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector-ref`](#stencil-vector-ref), [`stencil-vector-mask`](#stencil-vector-mask), [`stencil-vector-update`](#stencil-vector-update).

### `stencil-vector?`

```scheme
(stencil-vector? obj)
```

`stencil-vector?` returns `#t` when `obj` is a stencil vector.

Returns `#t` or `#f`.

```scheme
(stencil-vector? (stencil-vector 1 'a))   ; => #t
```

See also: [`stencil-vector`](#stencil-vector).

### `stencil-vector-length`

```scheme
(stencil-vector-length stencil)
```

`stencil-vector-length` returns the number of elements of a stencil vector, which is the number of 1 bits in its mask.

Returns a non-negative exact integer.

```scheme
(stencil-vector-length (stencil-vector #b111 1 2 3))   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector-mask`](#stencil-vector-mask).

### `stencil-vector-mask`

```scheme
(stencil-vector-mask stencil)
```

`stencil-vector-mask` returns the mask of a stencil vector.

Returns a non-negative exact integer.

```scheme
(stencil-vector-mask (stencil-vector #b101 'a 'b))   ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector-length`](#stencil-vector-length).

### `stencil-vector-mask-width`

```scheme
(stencil-vector-mask-width)
```

`stencil-vector-mask-width` returns the number of bits a stencil vector's mask may have. It is always less than `(fixnum-width)`, so a mask is always a fixnum.

Returns a fixnum.

```scheme
(stencil-vector-mask-width)
```

See also: [`stencil-vector`](#stencil-vector).

### `stencil-vector-ref`

```scheme
(stencil-vector-ref stencil index)
```

`stencil-vector-ref` returns element `index` of a stencil vector, counting from 0 among its elements (not among the mask bits).

Returns the element.

```scheme
(stencil-vector-ref (stencil-vector #b110 'x 'y) 0)   ; => x
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector-set!`](#stencil-vector-set).

### `stencil-vector-set!`

```scheme
(stencil-vector-set! stencil index obj)
```

`stencil-vector-set!` stores `obj` as element `index` of a stencil vector.

Returns an unspecified value.

```scheme
(define s (stencil-vector #b11 1 2))
(stencil-vector-set! s 0 'one)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector-ref`](#stencil-vector-ref).

### `stencil-vector-update`

```scheme
(stencil-vector-update stencil remove-mask add-mask obj ...)
```

`stencil-vector-update` returns a new stencil vector made from `stencil` by removing the elements for the bits of `remove-mask` and adding the objects, one for each bit of `add-mask`. The two masks may share bits, in which case those elements are replaced.

Returns a stencil vector.

```scheme
(define s (stencil-vector #b01 'a))
(stencil-vector-mask (stencil-vector-update s 0 #b10 'b))   ; => 3
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector`](#stencil-vector).

### `stencil-vector-truncate!`

```scheme
(stencil-vector-truncate! stencil mask)
```

`stencil-vector-truncate!` shrinks a stencil vector in place to the elements of its low bits, giving it the new, smaller `mask`. The new mask must have no more 1 bits than the old one.

Returns an unspecified value.

```scheme
(define s (stencil-vector #b111 1 2 3))
(stencil-vector-truncate! s #b1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`stencil-vector-update`](#stencil-vector-update).

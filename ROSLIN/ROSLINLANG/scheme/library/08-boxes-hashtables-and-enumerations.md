# Boxes, hashtables and enumerations

A box is a single mutable cell. A hashtable maps keys to values, with lookup in constant time on average. An enumeration set is a set of symbols drawn from a fixed universe.

## Boxes

### `box`

```scheme
(box obj)
```

`box` returns a new box holding `obj`. A box is a single mutable cell.

Returns a box.

```scheme
(define b (box 0))
(set-box! b (+ (unbox b) 1))
(unbox b)                            ; => 1
```

See also: [`unbox`](#unbox), [`set-box!`](#set-box), [`box-immutable`](#box-immutable).

### `box?`

```scheme
(box? obj)
```

`box?` returns `#t` when `obj` is a box.

Returns `#t` or `#f`.

```scheme
(box? (box 1))                       ; => #t
```

See also: [`box`](#box).

### `unbox`

```scheme
(unbox box)
```

`unbox` returns the contents of a box.

Returns an object.

```scheme
(unbox (box 'x))                     ; => x
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-box!`](#set-box).

### `set-box!`

```scheme
(set-box! box obj)
```

`set-box!` stores `obj` in a mutable box.

Returns an unspecified value.

```scheme
(define b (box 1))
(set-box! b 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`unbox`](#unbox), [`box-cas!`](#box-cas).

### `box-cas!`

```scheme
(box-cas! box old new)
```

`box-cas!` atomically replaces the contents of a mutable box with `new` when they are currently `eq?` to `old`. It returns `#t` when the replacement was made. It is the basis for lock-free updates between threads.

Returns `#t` or `#f`.

```scheme
(define b (box 0))
(box-cas! b 0 1)                     ; => #t
(box-cas! b 0 2)                     ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-box!`](#set-box), [`vector-cas!`](06-vectors.md#vector-cas).

### `box-immutable`

```scheme
(box-immutable obj)
```

`box-immutable` returns a new box holding `obj` that cannot be changed.

Returns an immutable box.

```scheme
(immutable-box? (box-immutable 1))   ; => #t
```

See also: [`box`](#box).

### `box-immobile`

```scheme
(box-immobile obj)
```

`box-immobile` returns a new box that the collector never moves.

Returns a box.

```scheme
(box-immobile 0)
```

See also: [`box`](#box).

### `mutable-box?`

```scheme
(mutable-box? obj)
```

`mutable-box?` returns `#t` when `obj` is a box that can be changed.

Returns `#t` or `#f`.

```scheme
(mutable-box? (box 1))               ; => #t
```

See also: [`immutable-box?`](#immutable-box).

### `immutable-box?`

```scheme
(immutable-box? obj)
```

`immutable-box?` returns `#t` when `obj` is an immutable box.

Returns `#t` or `#f`.

```scheme
(immutable-box? (box 1))             ; => #f
```

See also: [`box-immutable`](#box-immutable).

## Making hashtables

A hashtable compares keys with an equivalence procedure. `eq?` tables suit symbols and objects compared by identity, and `eqv?` tables suit numbers and characters. General tables take a hash procedure and an equivalence, such as [`string-hash`](05-characters-and-strings.md#string-hash) with [`string=?`](05-characters-and-strings.md#string-2) or [`equal-hash`](#equal-hash) with [`equal?`](../language/02-data-types.md#equal). Weak and ephemeron tables let the collector remove entries whose keys nothing else refers to.

### `make-eq-hashtable`

```scheme
(make-eq-hashtable)
(make-eq-hashtable size)
```

`make-eq-hashtable` returns a new mutable hashtable whose keys are compared with `eq?`. It suits symbols and other objects compared by identity. `size` is a hint of how many entries it will hold.

Returns a hashtable.

```scheme
(define h (make-eq-hashtable))
(hashtable-set! h 'red 1)
(hashtable-ref h 'red 0)             ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-eqv-hashtable`](#make-eqv-hashtable), [`make-hashtable`](#make-hashtable), [`make-weak-eq-hashtable`](#make-weak-eq-hashtable).

### `make-eqv-hashtable`

```scheme
(make-eqv-hashtable)
(make-eqv-hashtable size)
```

`make-eqv-hashtable` returns a new mutable hashtable whose keys are compared with `eqv?`, so numbers and characters work as keys. The Declaritive library keeps its window handlers in one.

Returns a hashtable.

```scheme
(define h (make-eqv-hashtable))
(hashtable-set! h 1.5 'x)
(hashtable-ref h 1.5 #f)             ; => x
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-eq-hashtable`](#make-eq-hashtable).

### `make-hashtable`

```scheme
(make-hashtable hash equiv)
(make-hashtable hash equiv size)
```

`make-hashtable` returns a new mutable hashtable that uses `hash`, a procedure from a key to a non-negative exact integer, and `equiv`, a procedure that compares two keys. Keys that are equivalent must have the same hash.

Returns a hashtable.

```scheme
(define h (make-hashtable string-hash string=?))
(hashtable-set! h "apple" 3)
(hashtable-ref h "apple" 0)          ; => 3
(define g (make-hashtable equal-hash equal?))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`string-hash`](05-characters-and-strings.md#string-hash), [`equal-hash`](#equal-hash), [`symbol-hash`](04-symbols.md#symbol-hash), [`make-weak-hashtable`](#make-weak-hashtable).

### `make-weak-eq-hashtable`

```scheme
(make-weak-eq-hashtable)
(make-weak-eq-hashtable size)
```

`make-weak-eq-hashtable` returns an `eq?` hashtable that holds its keys weakly. An entry is removed once the collector has run, if nothing else refers to its key.

Returns a hashtable.

```scheme
(define cache (make-weak-eq-hashtable))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-ephemeron-eq-hashtable`](#make-ephemeron-eq-hashtable), [`weak-cons`](15-storage-management.md#weak-cons).

### `make-weak-eqv-hashtable`

```scheme
(make-weak-eqv-hashtable)
(make-weak-eqv-hashtable size)
```

`make-weak-eqv-hashtable` returns an `eqv?` hashtable that holds its keys weakly.

Returns a hashtable.

```scheme
(make-weak-eqv-hashtable)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-weak-eq-hashtable`](#make-weak-eq-hashtable).

### `make-weak-hashtable`

```scheme
(make-weak-hashtable hash equiv)
(make-weak-hashtable hash equiv size)
```

`make-weak-hashtable` returns a hashtable with the given hash and equivalence procedures that holds its keys weakly.

Returns a hashtable.

```scheme
(make-weak-hashtable equal-hash equal?)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-hashtable`](#make-hashtable).

### `make-ephemeron-eq-hashtable`

```scheme
(make-ephemeron-eq-hashtable)
(make-ephemeron-eq-hashtable size)
```

`make-ephemeron-eq-hashtable` returns an `eq?` hashtable whose entries are ephemerons. An entry is dropped when its key is unreachable, even if the value refers back to the key. A weak table would keep such an entry.

Returns a hashtable.

```scheme
(define props (make-ephemeron-eq-hashtable))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-weak-eq-hashtable`](#make-weak-eq-hashtable), [`ephemeron-cons`](15-storage-management.md#ephemeron-cons).

### `make-ephemeron-eqv-hashtable`

```scheme
(make-ephemeron-eqv-hashtable)
(make-ephemeron-eqv-hashtable size)
```

`make-ephemeron-eqv-hashtable` returns an `eqv?` hashtable whose entries are ephemerons.

Returns a hashtable.

```scheme
(make-ephemeron-eqv-hashtable)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-ephemeron-eq-hashtable`](#make-ephemeron-eq-hashtable).

### `make-ephemeron-hashtable`

```scheme
(make-ephemeron-hashtable hash equiv)
(make-ephemeron-hashtable hash equiv size)
```

`make-ephemeron-hashtable` returns a hashtable with the given hash and equivalence procedures whose entries are ephemerons.

Returns a hashtable.

```scheme
(make-ephemeron-hashtable equal-hash equal?)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-hashtable`](#make-hashtable).

### `equal-hash`

```scheme
(equal-hash obj)
```

`equal-hash` returns a hash value for any object. The value is consistent with `equal?`, so objects that are `equal?` have the same hash.

Returns a non-negative exact integer.

```scheme
(= (equal-hash '(1 2)) (equal-hash (list 1 2)))   ; => #t
```

See also: [`make-hashtable`](#make-hashtable), [`equal?`](../language/02-data-types.md#equal).

## Using hashtables

### `hashtable?`

```scheme
(hashtable? obj)
```

`hashtable?` returns `#t` when `obj` is a hashtable.

Returns `#t` or `#f`.

```scheme
(hashtable? (make-eq-hashtable))     ; => #t
```

See also: [`eq-hashtable?`](#eq-hashtable), [`symbol-hashtable?`](#symbol-hashtable).

### `hashtable-size`

```scheme
(hashtable-size hashtable)
```

`hashtable-size` returns the number of entries in a hashtable.

Returns a non-negative exact integer.

```scheme
(define h (make-eq-hashtable))
(hashtable-set! h 'a 1)
(hashtable-size h)                   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-keys`](#hashtable-keys).

### `hashtable-ref`

```scheme
(hashtable-ref hashtable key default)
```

`hashtable-ref` returns the value stored under `key`, or `default` when there is none.

Returns the value, or the default.

```scheme
(hashtable-ref (make-eq-hashtable) 'missing 'none)   ; => none
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-set!`](#hashtable-set), [`hashtable-contains?`](#hashtable-contains).

### `hashtable-set!`

```scheme
(hashtable-set! hashtable key value)
```

`hashtable-set!` stores `value` under `key`, replacing any value there before.

Returns an unspecified value.

```scheme
(define h (make-hashtable string-hash string=?))
(hashtable-set! h "k" 1)
(hashtable-set! h "k" 2)
(hashtable-ref h "k" #f)              ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref`](#hashtable-ref), [`hashtable-update!`](#hashtable-update).

### `hashtable-delete!`

```scheme
(hashtable-delete! hashtable key)
```

`hashtable-delete!` removes the entry for `key`, if there is one.

Returns an unspecified value.

```scheme
(hashtable-delete! h 'red)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-clear!`](#hashtable-clear).

### `hashtable-contains?`

```scheme
(hashtable-contains? hashtable key)
```

`hashtable-contains?` returns `#t` when the hashtable has an entry for `key`.

Returns `#t` or `#f`.

```scheme
(hashtable-contains? (make-eq-hashtable) 'x)   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref`](#hashtable-ref).

### `hashtable-update!`

```scheme
(hashtable-update! hashtable key procedure default)
```

`hashtable-update!` replaces the value under `key` with the result of calling `procedure` on it, or on `default` when there is no entry. It is the usual way to count.

Returns an unspecified value.

```scheme
(define counts (make-eq-hashtable))
(for-each (lambda (w) (hashtable-update! counts w add1 0)) '(a b a))
(hashtable-ref counts 'a 0)          ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-set!`](#hashtable-set).

### `hashtable-cell`

```scheme
(hashtable-cell hashtable key default)
```

`hashtable-cell` returns the pair that holds `key` and its value in the table, adding an entry with `default` first when there is none. Changing the pair's cdr changes the stored value.

Returns a pair.

```scheme
(define h (make-eq-hashtable))
(set-cdr! (hashtable-cell h 'n 0) 5)
(hashtable-ref h 'n #f)              ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref-cell`](#hashtable-ref-cell), [`hashtable-cells`](#hashtable-cells).

### `hashtable-ref-cell`

```scheme
(hashtable-ref-cell hashtable key)
```

`hashtable-ref-cell` returns the pair that holds `key` and its value, or `#f` when there is no entry. It does not add one.

Returns a pair, or `#f`.

```scheme
(hashtable-ref-cell (make-eq-hashtable) 'x)   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-cell`](#hashtable-cell).

### `hashtable-copy`

```scheme
(hashtable-copy hashtable)
(hashtable-copy hashtable mutable?)
```

`hashtable-copy` returns a copy of a hashtable. The copy is immutable unless `mutable?` is true.

Returns a hashtable.

```scheme
(define snapshot (hashtable-copy h))
(hashtable-mutable? snapshot)        ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-mutable?`](#hashtable-mutable).

### `hashtable-clear!`

```scheme
(hashtable-clear! hashtable)
(hashtable-clear! hashtable size)
```

`hashtable-clear!` removes every entry from a mutable hashtable. `size` is a hint for its new capacity.

Returns an unspecified value.

```scheme
(hashtable-clear! h)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-delete!`](#hashtable-delete).

### `hashtable-keys`

```scheme
(hashtable-keys hashtable)
(hashtable-keys hashtable size)
```

`hashtable-keys` returns a vector of the keys of a hashtable, in no particular order. With `size`, at most that many are returned.

Returns a vector.

```scheme
(define h (make-eq-hashtable))
(hashtable-set! h 'a 1)
(hashtable-keys h)                   ; => #(a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-values`](#hashtable-values), [`hashtable-entries`](#hashtable-entries).

### `hashtable-values`

```scheme
(hashtable-values hashtable)
(hashtable-values hashtable size)
```

`hashtable-values` returns a vector of the values of a hashtable, in no particular order.

Returns a vector.

```scheme
(hashtable-values h)                 ; => #(1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-keys`](#hashtable-keys).

### `hashtable-entries`

```scheme
(hashtable-entries hashtable)
(hashtable-entries hashtable size)
```

`hashtable-entries` returns two vectors of the same length: the keys and, in the same order, their values.

Returns two values, both vectors.

```scheme
(let-values ([(ks vs) (hashtable-entries h)]) (vector->list ks))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-cells`](#hashtable-cells).

### `hashtable-cells`

```scheme
(hashtable-cells hashtable)
(hashtable-cells hashtable size)
```

`hashtable-cells` returns a vector of the pairs that hold the entries, each a key and its value.

Returns a vector.

```scheme
(hashtable-cells h)                  ; => #((a . 1))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-entries`](#hashtable-entries), [`hashtable-cell`](#hashtable-cell).

## Inspecting hashtables

### `hashtable-equivalence-function`

```scheme
(hashtable-equivalence-function hashtable)
```

`hashtable-equivalence-function` returns the procedure a hashtable compares keys with.

Returns an object.

```scheme
(hashtable-equivalence-function (make-eq-hashtable))   ; => #<procedure eq?>
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-hash-function`](#hashtable-hash-function).

### `hashtable-hash-function`

```scheme
(hashtable-hash-function hashtable)
```

`hashtable-hash-function` returns the hash procedure of a hashtable, or `#f` for an `eq?` or `eqv?` table.

Returns an object.

```scheme
(hashtable-hash-function (make-hashtable string-hash string=?))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-equivalence-function`](#hashtable-equivalence-function).

### `hashtable-mutable?`

```scheme
(hashtable-mutable? hashtable)
```

`hashtable-mutable?` returns `#t` when the hashtable can be changed.

Returns `#t` or `#f`.

```scheme
(hashtable-mutable? (make-eq-hashtable))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-copy`](#hashtable-copy).

### `hashtable-weak?`

```scheme
(hashtable-weak? hashtable)
```

`hashtable-weak?` returns `#t` when the hashtable holds its keys weakly.

Returns `#t` or `#f`.

```scheme
(hashtable-weak? (make-weak-eq-hashtable))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-weak-hashtable`](#make-weak-hashtable).

### `hashtable-ephemeron?`

```scheme
(hashtable-ephemeron? hashtable)
```

`hashtable-ephemeron?` returns `#t` when the hashtable's entries are ephemerons.

Returns `#t` or `#f`.

```scheme
(hashtable-ephemeron? (make-ephemeron-eq-hashtable))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-ephemeron-hashtable`](#make-ephemeron-hashtable).

### `eq-hashtable?`

```scheme
(eq-hashtable? obj)
```

`eq-hashtable?` returns `#t` when `obj` is a hashtable that compares keys with `eq?`.

Returns `#t` or `#f`.

```scheme
(eq-hashtable? (make-eq-hashtable))  ; => #t
```

See also: [`hashtable?`](#hashtable).

### `symbol-hashtable?`

```scheme
(symbol-hashtable? obj)
```

`symbol-hashtable?` returns `#t` when `obj` is a hashtable made with `symbol-hash` as its hash procedure, whose keys must be symbols.

Returns `#t` or `#f`.

```scheme
(symbol-hashtable? (make-hashtable symbol-hash eq?))   ; => #t
```

See also: [`symbol-hash`](04-symbols.md#symbol-hash).

### `eq-hashtable-weak?`

```scheme
(eq-hashtable-weak? hashtable)
```

`eq-hashtable-weak?` returns `#t` when an `eq?` hashtable holds its keys weakly.

Returns `#t` or `#f`.

```scheme
(eq-hashtable-weak? (make-weak-eq-hashtable))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-weak?`](#hashtable-weak).

### `eq-hashtable-ephemeron?`

```scheme
(eq-hashtable-ephemeron? hashtable)
```

`eq-hashtable-ephemeron?` returns `#t` when an `eq?` hashtable's entries are ephemerons.

Returns `#t` or `#f`.

```scheme
(eq-hashtable-ephemeron? (make-eq-hashtable))   ; => #f
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ephemeron?`](#hashtable-ephemeron).

## Specialised hashtable procedures

#### `eq-hashtable-ref`

```scheme
(eq-hashtable-ref hashtable obj default)
```

`eq-hashtable-ref` returns the value stored under the key, or `default` when there is none. It works only on an `eq?` hashtable, and is a faster form of `hashtable-ref`, which works on any hashtable.

Returns an object.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-ref h 'a 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref`](#hashtable-ref), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-set!`

```scheme
(eq-hashtable-set! hashtable obj value)
```

`eq-hashtable-set!` stores `value` under the key, replacing any value already there. It works only on an `eq?` hashtable, and is a faster form of `hashtable-set!`, which works on any hashtable.

Returns an unspecified value.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-ref h 'a #f)   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-set!`](#hashtable-set), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-delete!`

```scheme
(eq-hashtable-delete! hashtable obj)
```

`eq-hashtable-delete!` removes the key and its value, if present. It works only on an `eq?` hashtable, and is a faster form of `hashtable-delete!`, which works on any hashtable.

Returns an unspecified value.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-delete! h 'a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-delete!`](#hashtable-delete), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-contains?`

```scheme
(eq-hashtable-contains? hashtable obj)
```

`eq-hashtable-contains?` returns `#t` when the key is present. It works only on an `eq?` hashtable, and is a faster form of `hashtable-contains?`, which works on any hashtable.

Returns `#t` or `#f`.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-contains? h 'a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-contains?`](#hashtable-contains), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-update!`

```scheme
(eq-hashtable-update! hashtable obj procedure default)
```

`eq-hashtable-update!` stores the result of applying `procedure` to the current value, or to `default` when the key is absent. It works only on an `eq?` hashtable, and is a faster form of `hashtable-update!`, which works on any hashtable.

Returns an unspecified value.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-update! h 'a add1 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-update!`](#hashtable-update), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-cell`

```scheme
(eq-hashtable-cell hashtable obj default)
```

`eq-hashtable-cell` returns the pair that holds the key and its value, adding the key with `default` first if it is absent. It works only on an `eq?` hashtable, and is a faster form of `hashtable-cell`, which works on any hashtable.

Returns a pair.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-cell h 'a 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-cell`](#hashtable-cell), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-ref-cell`

```scheme
(eq-hashtable-ref-cell hashtable obj)
```

`eq-hashtable-ref-cell` returns the pair that holds the key and its value, or `#f` when the key is absent. It works only on an `eq?` hashtable, and is a faster form of `hashtable-ref-cell`, which works on any hashtable.

Returns an object.

```scheme
(define h (make-eq-hashtable))
(eq-hashtable-set! h 'a 1)
(eq-hashtable-ref-cell h 'a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref-cell`](#hashtable-ref-cell), [`make-eq-hashtable`](#make-eq-hashtable).

#### `eq-hashtable-try-atomic-cell`

```scheme
(eq-hashtable-try-atomic-cell hashtable key default)
```

`eq-hashtable-try-atomic-cell` tries, without blocking, to find or add the entry for `key` in an `eq?` hashtable that several threads share. It returns the entry's pair, as `hashtable-cell` does, or `#f` when the table is busy and the caller should try again.

Returns a pair, or `#f`.

```scheme
(eq-hashtable-try-atomic-cell (make-eq-hashtable) 'k 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`eq-hashtable-cell`](#eq-hashtable-cell).

#### `symbol-hashtable-ref`

```scheme
(symbol-hashtable-ref hashtable symbol default)
```

`symbol-hashtable-ref` returns the value stored under the key, or `default` when there is none. It works only on a symbol hashtable, and is a faster form of `hashtable-ref`, which works on any hashtable.

Returns an object.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-ref h 'a 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref`](#hashtable-ref), [`symbol-hash`](04-symbols.md#symbol-hash).

#### `symbol-hashtable-set!`

```scheme
(symbol-hashtable-set! hashtable symbol value)
```

`symbol-hashtable-set!` stores `value` under the key, replacing any value already there. It works only on a symbol hashtable, and is a faster form of `hashtable-set!`, which works on any hashtable.

Returns an unspecified value.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-ref h 'a #f)   ; => 1
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-set!`](#hashtable-set), [`symbol-hash`](04-symbols.md#symbol-hash).

#### `symbol-hashtable-delete!`

```scheme
(symbol-hashtable-delete! hashtable symbol)
```

`symbol-hashtable-delete!` removes the key and its value, if present. It works only on a symbol hashtable, and is a faster form of `hashtable-delete!`, which works on any hashtable.

Returns an unspecified value.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-delete! h 'a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-delete!`](#hashtable-delete), [`symbol-hash`](04-symbols.md#symbol-hash).

#### `symbol-hashtable-contains?`

```scheme
(symbol-hashtable-contains? hashtable symbol)
```

`symbol-hashtable-contains?` returns `#t` when the key is present. It works only on a symbol hashtable, and is a faster form of `hashtable-contains?`, which works on any hashtable.

Returns `#t` or `#f`.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-contains? h 'a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-contains?`](#hashtable-contains), [`symbol-hash`](04-symbols.md#symbol-hash).

#### `symbol-hashtable-update!`

```scheme
(symbol-hashtable-update! hashtable symbol procedure default)
```

`symbol-hashtable-update!` stores the result of applying `procedure` to the current value, or to `default` when the key is absent. It works only on a symbol hashtable, and is a faster form of `hashtable-update!`, which works on any hashtable.

Returns an unspecified value.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-update! h 'a add1 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-update!`](#hashtable-update), [`symbol-hash`](04-symbols.md#symbol-hash).

#### `symbol-hashtable-cell`

```scheme
(symbol-hashtable-cell hashtable symbol default)
```

`symbol-hashtable-cell` returns the pair that holds the key and its value, adding the key with `default` first if it is absent. It works only on a symbol hashtable, and is a faster form of `hashtable-cell`, which works on any hashtable.

Returns a pair.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-cell h 'a 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-cell`](#hashtable-cell), [`symbol-hash`](04-symbols.md#symbol-hash).

#### `symbol-hashtable-ref-cell`

```scheme
(symbol-hashtable-ref-cell hashtable symbol)
```

`symbol-hashtable-ref-cell` returns the pair that holds the key and its value, or `#f` when the key is absent. It works only on a symbol hashtable, and is a faster form of `hashtable-ref-cell`, which works on any hashtable.

Returns an object.

```scheme
(define h (make-hashtable symbol-hash eq?))
(symbol-hashtable-set! h 'a 1)
(symbol-hashtable-ref-cell h 'a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hashtable-ref-cell`](#hashtable-ref-cell), [`symbol-hash`](04-symbols.md#symbol-hash).

## The older hash-table interface

### `make-hash-table`

```scheme
(make-hash-table)
(make-hash-table weak?)
```

`make-hash-table` makes a hash table of Chez Scheme's older interface, which compares keys with `eq?`. With `weak?` true the keys are held weakly. New programs should use `make-eq-hashtable` instead.

Returns a hash table.

```scheme
(define t (make-hash-table))
(put-hash-table! t 'a 1)
(get-hash-table t 'a #f)             ; => 1
```

See also: [`make-eq-hashtable`](#make-eq-hashtable).

### `hash-table?`

```scheme
(hash-table? obj)
```

`hash-table?` returns `#t` when `obj` is a hash table of the older interface. Such tables are `eq?` hashtables, so the newer procedures work on them too.

Returns `#t` or `#f`.

```scheme
(hash-table? (make-hash-table))      ; => #t
```

See also: [`make-hash-table`](#make-hash-table).

### `get-hash-table`

```scheme
(get-hash-table hashtable key default)
```

`get-hash-table` returns the value stored under `key` in an older-style hash table, or `default` when there is none.

Returns the value, or the default.

```scheme
(get-hash-table t 'missing 'none)    ; => none
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-hash-table!`](#put-hash-table), [`hashtable-ref`](#hashtable-ref).

### `put-hash-table!`

```scheme
(put-hash-table! hashtable key value)
```

`put-hash-table!` stores `value` under `key` in an older-style hash table.

Returns an unspecified value.

```scheme
(put-hash-table! t 'b 2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`get-hash-table`](#get-hash-table).

### `remove-hash-table!`

```scheme
(remove-hash-table! hashtable key)
```

`remove-hash-table!` removes the entry for `key` from an older-style hash table.

Returns an unspecified value.

```scheme
(remove-hash-table! t 'b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`put-hash-table!`](#put-hash-table).

### `hash-table-map`

```scheme
(hash-table-map hashtable procedure)
```

`hash-table-map` calls `procedure` with the key and value of each entry of an older-style hash table, and returns a list of the results.

Returns a list.

```scheme
(hash-table-map t (lambda (k v) k))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hash-table-for-each`](#hash-table-for-each).

### `hash-table-for-each`

```scheme
(hash-table-for-each hashtable procedure)
```

`hash-table-for-each` calls `procedure` with the key and value of each entry of an older-style hash table, for its effect.

Returns an unspecified value.

```scheme
(hash-table-for-each t (lambda (k v) (printf "~a=~a~%" k v)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`hash-table-map`](#hash-table-map).

## Enumerations

### `define-enumeration`

```scheme
(define-enumeration type-name (symbol ...) constructor-syntax)
```

`define-enumeration` defines an enumeration type, which is a fixed, ordered set of symbols. `type-name` becomes a keyword such that `(type-name symbol)` checks at expansion time that `symbol` belongs to the set, and returns it. `constructor-syntax` becomes a keyword that makes an enumeration set from listed members, such as `(constructor-syntax a c)`.

Returns an unspecified value.

```scheme
(define-enumeration weekday (mon tue wed thu fri) weekdays)
(weekday tue)                        ; => tue
(enum-set->list (weekdays fri mon))  ; => (mon fri)
```

Errors: A symbol that is not in the set is a syntax violation.

See also: [`make-enumeration`](#make-enumeration), [`enum-set-member?`](#enum-set-member).

### `make-enumeration`

```scheme
(make-enumeration list)
```

`make-enumeration` makes an enumeration set from a list of symbols. The set's universe, the full set of possible members, is the same list, in that order.

Returns an enumeration set.

```scheme
(define colours (make-enumeration '(red green blue)))
(enum-set->list colours)             ; => (red green blue)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-universe`](#enum-set-universe), [`enum-set-constructor`](#enum-set-constructor).

### `enum-set?`

```scheme
(enum-set? obj)
```

`enum-set?` returns `#t` when `obj` is an enumeration set.

Returns `#t` or `#f`.

```scheme
(enum-set? (make-enumeration '(a)))  ; => #t
```

See also: [`make-enumeration`](#make-enumeration).

### `enum-set-universe`

```scheme
(enum-set-universe enum-set)
```

`enum-set-universe` returns the universe of an enumeration set, which is the set of every symbol it could hold.

Returns an enumeration set.

```scheme
(enum-set->list (enum-set-universe (make-enumeration '(a b))))   ; => (a b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-enumeration`](#make-enumeration).

### `enum-set-indexer`

```scheme
(enum-set-indexer enum-set)
```

`enum-set-indexer` returns a procedure that maps a symbol of the set's universe to its position, from 0, or to `#f` for any other symbol.

Returns a procedure.

```scheme
((enum-set-indexer (make-enumeration '(a b c))) 'c)   ; => 2
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-constructor`](#enum-set-constructor).

### `enum-set-constructor`

```scheme
(enum-set-constructor enum-set)
```

`enum-set-constructor` returns a procedure that takes a list of symbols of the set's universe and returns the enumeration set of them.

Returns a procedure.

```scheme
(define make-colours (enum-set-constructor (make-enumeration '(red green blue))))
(enum-set->list (make-colours '(blue red)))   ; => (red blue)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-indexer`](#enum-set-indexer).

### `enum-set->list`

```scheme
(enum-set->list enum-set)
```

`enum-set->list` returns a list of the members of an enumeration set, in the order of its universe.

Returns a list.

```scheme
(enum-set->list (make-enumeration '(x y)))   ; => (x y)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-member?`](#enum-set-member).

### `enum-set-member?`

```scheme
(enum-set-member? symbol enum-set)
```

`enum-set-member?` returns `#t` when `symbol` is a member of the set.

Returns `#t` or `#f`.

```scheme
(enum-set-member? 'b (make-enumeration '(a b)))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set->list`](#enum-set-list).

### `enum-set-subset?`

```scheme
(enum-set-subset? enum-set1 enum-set2)
```

`enum-set-subset?` returns `#t` when every member of the first set is in the second, and the first set's universe is part of the second's.

Returns `#t` or `#f`.

```scheme
(define u (make-enumeration '(a b c)))
(enum-set-subset? ((enum-set-constructor u) '(a)) u)   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set=?`](#enum-set-1).

### `enum-set=?`

```scheme
(enum-set=? enum-set1 enum-set2)
```

`enum-set=?` returns `#t` when each set is a subset of the other.

Returns `#t` or `#f`.

```scheme
(enum-set=? (make-enumeration '(a b)) (make-enumeration '(b a)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-subset?`](#enum-set-subset).

### `enum-set-union`

```scheme
(enum-set-union enum-set1 enum-set2)
```

`enum-set-union` returns the set of members in either set. Both must have the same universe.

Returns an enumeration set.

```scheme
(define c (enum-set-constructor (make-enumeration '(a b c))))
(enum-set->list (enum-set-union (c '(a)) (c '(c))))   ; => (a c)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-intersection`](#enum-set-intersection).

### `enum-set-intersection`

```scheme
(enum-set-intersection enum-set1 enum-set2)
```

`enum-set-intersection` returns the set of members in both sets.

Returns an enumeration set.

```scheme
(enum-set->list (enum-set-intersection (c '(a b)) (c '(b c))))   ; => (b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-union`](#enum-set-union).

### `enum-set-difference`

```scheme
(enum-set-difference enum-set1 enum-set2)
```

`enum-set-difference` returns the set of members of the first set that are not in the second.

Returns an enumeration set.

```scheme
(enum-set->list (enum-set-difference (c '(a b)) (c '(b))))   ; => (a)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-complement`](#enum-set-complement).

### `enum-set-complement`

```scheme
(enum-set-complement enum-set)
```

`enum-set-complement` returns the set of the universe's symbols that are not in the set.

Returns an enumeration set.

```scheme
(enum-set->list (enum-set-complement (c '(a))))   ; => (b c)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-difference`](#enum-set-difference).

### `enum-set-projection`

```scheme
(enum-set-projection enum-set1 enum-set2)
```

`enum-set-projection` returns the members of the first set that are in the universe of the second, as a set of the second's universe.

Returns an enumeration set.

```scheme
(enum-set->list (enum-set-projection (c '(a b)) (make-enumeration '(b z))))   ; => (b)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`enum-set-universe`](#enum-set-universe).

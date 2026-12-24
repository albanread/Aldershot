# Storage management

Chez Scheme allocates objects on a heap and reclaims them with a garbage collector when nothing refers to them any more. The collector is generational. New objects are in generation 0 and objects that survive move to older generations, which are collected less often. It moves objects as it compacts memory. A program seldom needs to think about this, but the procedures here let it measure memory, tune the collector, keep objects in place for foreign code, and learn when objects are reclaimed.

The engine itself relies on these rules: it keeps no Scheme object between calls, and locks with [`lock-object`](#lock-object) what it holds while it calls into Scheme.

## Collection

### `collect`

```scheme
(collect)
(collect generation)
(collect generation target)
(collect generation target objects)
```

`collect` runs the garbage collector, which reclaims the memory of objects the program cannot reach. Chez Scheme's collector is generational. New objects are in generation 0 and survivors move to older generations. With no argument it collects the generations that are due. With `generation` it collects that one and all younger ones into `target`. The collector runs by itself, so programs seldom call this.

Returns an unspecified value, or a list when `objects` is given.

```scheme
(collect)
(collect (collect-maximum-generation))   ; a full collection
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect-request-handler`](#collect-request-handler), [`bytes-allocated`](#bytes-allocated), [`make-guardian`](#make-guardian).

### `collect-rendezvous`

```scheme
(collect-rendezvous)
```

`collect-rendezvous` asks for a collection and waits until every thread has reached a point where it can take place, then runs the collect request handler.

Returns an unspecified value.

```scheme
(collect-rendezvous)
```

See also: [`collect`](#collect).

### `collections`

```scheme
(collections)
```

`collections` returns the number of collections so far.

Returns a non-negative exact integer.

```scheme
(collections)
```

See also: [`collect`](#collect).

### `collect-request-handler`

```scheme
(collect-request-handler)
(collect-request-handler procedure)
```

`collect-request-handler` is a parameter whose value is the procedure called when enough has been allocated that a collection is due. The default calls `collect`. Setting it to `void` stops automatic collection.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(procedure? (collect-request-handler))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect`](#collect), [`collect-trip-bytes`](#collect-trip-bytes).

### `collect-trip-bytes`

```scheme
(collect-trip-bytes)
(collect-trip-bytes n)
```

`collect-trip-bytes` is a parameter that sets how many bytes may be allocated between collection requests.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(collect-trip-bytes)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect-request-handler`](#collect-request-handler).

### `collect-generation-radix`

```scheme
(collect-generation-radix)
(collect-generation-radix n)
```

`collect-generation-radix` is a parameter that sets how often older generations are collected. With the default, 4, generation 1 is collected every 4th collection, generation 2 every 16th, and so on.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(collect-generation-radix)           ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect-maximum-generation`](#collect-maximum-generation).

### `collect-maximum-generation`

```scheme
(collect-maximum-generation)
(collect-maximum-generation n)
```

`collect-maximum-generation` is a parameter whose value is the oldest generation, from 1 to 6. The default is 4. Objects that survive into it stay there until a full collection.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(collect-maximum-generation)         ; => 4
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect`](#collect).

### `collect-maximum-generation-threshold-factor`

```scheme
(collect-maximum-generation-threshold-factor)
(collect-maximum-generation-threshold-factor x)
```

`collect-maximum-generation-threshold-factor` is a parameter that sets how much the oldest generation may grow, as a factor of its size after the last collection of it, before it is collected again.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(collect-maximum-generation-threshold-factor)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect-maximum-generation`](#collect-maximum-generation).

### `collect-notify`

```scheme
(collect-notify)
(collect-notify obj)
```

`collect-notify` is a parameter. When it is true, a message is printed at each collection. The default is `#f`.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(collect-notify)                     ; => #f
```

See also: [`collect`](#collect).

### `in-place-minimum-generation`

```scheme
(in-place-minimum-generation)
(in-place-minimum-generation n)
```

`in-place-minimum-generation` is a parameter whose value is the youngest generation that the collector may compact in place instead of copying, which saves memory when objects are large.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(in-place-minimum-generation)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect`](#collect).

### `release-minimum-generation`

```scheme
(release-minimum-generation)
(release-minimum-generation n)
```

`release-minimum-generation` is a parameter. After collecting the generation it names or an older one, the collector returns unused memory to the system.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(release-minimum-generation)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`collect`](#collect).

### `heap-reserve-ratio`

```scheme
(heap-reserve-ratio)
(heap-reserve-ratio z)
```

`heap-reserve-ratio` is a parameter that sets how much memory, as a ratio of the memory in use, the collector keeps in reserve instead of returning it to the system. The default is 1.0.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(heap-reserve-ratio)                 ; => 1.0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`release-minimum-generation`](#release-minimum-generation).

## Measuring memory

### `bytes-allocated`

```scheme
(bytes-allocated)
(bytes-allocated generation)
(bytes-allocated generation space)
```

`bytes-allocated` returns the number of bytes in use by Scheme objects, in all generations or in one.

Returns a non-negative exact integer.

```scheme
(bytes-allocated)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-memory-bytes`](#current-memory-bytes), [`statistics`](13-time-and-dates.md#statistics).

### `bytes-deallocated`

```scheme
(bytes-deallocated)
```

`bytes-deallocated` returns the total number of bytes the collector has reclaimed so far.

Returns a non-negative exact integer.

```scheme
(bytes-deallocated)
```

See also: [`bytes-allocated`](#bytes-allocated).

### `bytes-finalized`

```scheme
(bytes-finalized)
```

`bytes-finalized` returns the number of bytes of objects held by guardians that the collector found unreachable.

Returns a non-negative exact integer.

```scheme
(bytes-finalized)
```

See also: [`make-guardian`](#make-guardian).

### `initial-bytes-allocated`

```scheme
(initial-bytes-allocated)
```

`initial-bytes-allocated` returns the number of bytes that were in use when Chez Scheme had finished starting.

Returns a non-negative exact integer.

```scheme
(initial-bytes-allocated)
```

See also: [`bytes-allocated`](#bytes-allocated).

### `current-memory-bytes`

```scheme
(current-memory-bytes)
```

`current-memory-bytes` returns the number of bytes of memory Chez Scheme has taken from the system, for objects and its own use.

Returns a non-negative exact integer.

```scheme
(current-memory-bytes)
```

See also: [`maximum-memory-bytes`](#maximum-memory-bytes).

### `maximum-memory-bytes`

```scheme
(maximum-memory-bytes)
```

`maximum-memory-bytes` returns the most memory, in bytes, that Chez Scheme has taken from the system at any time since it started or since `reset-maximum-memory-bytes!`.

Returns a non-negative exact integer.

```scheme
(maximum-memory-bytes)
```

See also: [`reset-maximum-memory-bytes!`](#reset-maximum-memory-bytes).

### `reset-maximum-memory-bytes!`

```scheme
(reset-maximum-memory-bytes!)
```

`reset-maximum-memory-bytes!` sets the high-water mark that `maximum-memory-bytes` returns to the current use.

Returns an unspecified value.

```scheme
(reset-maximum-memory-bytes!)
```

See also: [`maximum-memory-bytes`](#maximum-memory-bytes).

### `compute-size`

```scheme
(compute-size obj)
(compute-size obj generation)
```

`compute-size` returns the number of bytes that `obj` and everything reachable from it take up, counting objects in generations up to `generation`.

Returns a non-negative exact integer.

```scheme
(compute-size (make-vector 10 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compute-composition`](#compute-composition), [`compute-size-increments`](#compute-size-increments).

### `compute-size-increments`

```scheme
(compute-size-increments list)
(compute-size-increments list generation)
```

`compute-size-increments` returns, for each object of `list` in turn, how many bytes it adds to those already counted for the objects before it.

Returns a list.

```scheme
(compute-size-increments (list (iota 10) (iota 20)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compute-size`](#compute-size).

### `compute-composition`

```scheme
(compute-composition obj)
(compute-composition obj generation)
```

`compute-composition` returns a list that describes what `obj` and everything reachable from it is made of, giving for each type the count of objects and their bytes.

Returns a list.

```scheme
(compute-composition (list "a" '#(1 2)))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`compute-size`](#compute-size).

### `object-counts`

```scheme
(object-counts)
```

`object-counts` returns, after a collection with `enable-object-counts` true, the counts of objects of each type in each generation.

Returns a list.

```scheme
(parameterize ([enable-object-counts #t]) (collect) (object-counts))
```

See also: [`enable-object-counts`](#enable-object-counts).

### `object-backreferences`

```scheme
(object-backreferences)
```

`object-backreferences` returns, after a collection with `enable-object-backreferences` true, for each generation, a list of pairs of an object and one object that refers to it.

Returns a list.

```scheme
(parameterize ([enable-object-backreferences #t]) (collect) (length (object-backreferences)))
```

See also: [`enable-object-backreferences`](#enable-object-backreferences).

### `enable-object-counts`

```scheme
(enable-object-counts)
(enable-object-counts obj)
```

`enable-object-counts` is a parameter. When it is true, the collector counts the objects of each type it finds, which `object-counts` returns.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(parameterize ([enable-object-counts #t]) (collect) (length (object-counts)))
```

See also: [`object-counts`](#object-counts).

### `enable-object-backreferences`

```scheme
(enable-object-backreferences)
(enable-object-backreferences obj)
```

`enable-object-backreferences` is a parameter. When it is true, the collector records, for each object, one object that refers to it, which `object-backreferences` returns. This helps to find what keeps memory alive.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(enable-object-backreferences)       ; => #f
```

See also: [`object-backreferences`](#object-backreferences).

### `make-object-finder`

```scheme
(make-object-finder predicate)
(make-object-finder predicate root)
(make-object-finder predicate root generation)
```

`make-object-finder` returns a procedure that searches the objects reachable from `root` for ones that satisfy `predicate`. Each call returns the path to the next one found, as a list from the object back to the root, or `#f` when there are no more.

Returns a procedure.

```scheme
(define find (make-object-finder string? '(1 ("x"))))
(find)                               ; a path from "x" back to the root
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`inspect`](17-debugging-and-profiling.md#inspect).

## Guardians

### `make-guardian`

```scheme
(make-guardian)
(make-guardian ordered?)
```

`make-guardian` creates a guardian, which is a procedure that watches over objects. Call it with an object to register it. When the collector finds a registered object unreachable, it keeps the object and adds it to the guardian's queue. Calling the guardian with no argument returns the next object from the queue, or `#f`. This lets a program clean up after objects, for example to close a file.

Returns a guardian procedure.

```scheme
(define g (make-guardian))
(g (make-bytevector 100))
(collect)
(g)                                  ; => #vu8(...) once it has been collected, else #f
```

See also: [`guardian?`](#guardian), [`unregister-guardian`](#unregister-guardian), [`weak-cons`](#weak-cons).

### `guardian?`

```scheme
(guardian? obj)
```

`guardian?` returns `#t` when `obj` is a guardian.

Returns `#t` or `#f`.

```scheme
(guardian? (make-guardian))          ; => #t
```

See also: [`make-guardian`](#make-guardian).

### `unregister-guardian`

```scheme
(unregister-guardian guardian)
```

`unregister-guardian` removes every object registered with the guardian and not yet found unreachable, and returns them as a list.

Returns a list.

```scheme
(unregister-guardian g)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-guardian`](#make-guardian).

## Weak and ephemeron pairs

### `weak-cons`

```scheme
(weak-cons obj1 obj2)
```

`weak-cons` creates a weak pair. Its car does not keep its object alive, so when nothing else refers to the object, the collector replaces the car with the broken-weak-pointer object, which `bwp-object?` recognises. The cdr is an ordinary reference.

Returns a pair.

```scheme
(define w (weak-cons (list 1) '()))
(collect)
(bwp-object? (car w))                ; => #t once collected
```

See also: [`weak-pair?`](#weak-pair), [`ephemeron-cons`](#ephemeron-cons), [`bwp-object?`](#bwp-object).

### `weak-pair?`

```scheme
(weak-pair? obj)
```

`weak-pair?` returns `#t` when `obj` is a weak pair.

Returns `#t` or `#f`.

```scheme
(weak-pair? (weak-cons 1 2))         ; => #t
```

See also: [`weak-cons`](#weak-cons).

### `ephemeron-cons`

```scheme
(ephemeron-cons key value)
```

`ephemeron-cons` creates an ephemeron pair. Its car is held weakly, and its cdr is kept alive only while the car is reachable from elsewhere. Unlike a weak pair, a cdr that refers to the car does not keep the car alive.

Returns a pair.

```scheme
(define k (list 'key))
(define e (ephemeron-cons k (list k 'data)))
```

See also: [`ephemeron-pair?`](#ephemeron-pair), [`weak-cons`](#weak-cons), [`make-ephemeron-eq-hashtable`](08-boxes-hashtables-and-enumerations.md#make-ephemeron-eq-hashtable).

### `ephemeron-pair?`

```scheme
(ephemeron-pair? obj)
```

`ephemeron-pair?` returns `#t` when `obj` is an ephemeron pair.

Returns `#t` or `#f`.

```scheme
(ephemeron-pair? (ephemeron-cons 1 2))   ; => #t
```

See also: [`ephemeron-cons`](#ephemeron-cons).

### `bwp-object?`

```scheme
(bwp-object? obj)
```

`bwp-object?` returns `#t` when `obj` is the broken-weak-pointer object, which takes the place of a weakly held object after it has been collected.

Returns `#t` or `#f`.

```scheme
(bwp-object? #f)                     ; => #f
```

See also: [`weak-cons`](#weak-cons).

## Keeping objects in place

### `lock-object`

```scheme
(lock-object obj)
```

`lock-object` stops the collector from moving or freeing `obj` until it is unlocked. Locks are counted, so each call needs its own `unlock-object`. The engine locks the objects it holds while it calls into Scheme from Rust.

Returns an unspecified value.

```scheme
(define b (make-bytevector 16))
(lock-object b)
(unlock-object b)
```

See also: [`unlock-object`](#unlock-object), [`locked-object?`](#locked-object), [`make-immobile-bytevector`](07-bytevectors.md#make-immobile-bytevector).

### `unlock-object`

```scheme
(unlock-object obj)
```

`unlock-object` removes one lock from `obj`.

Returns an unspecified value.

```scheme
(unlock-object b)
```

See also: [`lock-object`](#lock-object).

### `locked-object?`

```scheme
(locked-object? obj)
```

`locked-object?` returns `#t` when `obj` is locked.

Returns `#t` or `#f`.

```scheme
(locked-object? (make-bytevector 1)) ; => #f
```

See also: [`lock-object`](#lock-object).

### `keep-live`

```scheme
(keep-live obj)
```

`keep-live` ensures that `obj` is still reachable at this point of the program, so that the collector does not reclaim it earlier, for example while foreign code uses its address.

Returns an unspecified value.

```scheme
(keep-live b)
```

See also: [`lock-object`](#lock-object).

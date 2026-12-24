# Threads, engines and interrupts

Chez Scheme can run several computations at once in two ways. Threads are operating-system threads that run at the same time on different processors, sharing memory. Engines time-share computations within one thread, where each runs for a given amount of fuel and then pauses. Both depend on Chez Scheme's interrupts, which also provide the IDE's Stop.

The `!Scheme` engine evaluates everything in one thread, its worker thread. A program may start more threads, but their output reaches the REPL only through ports, and only while an evaluation runs.

## Threads

### `fork-thread`

```scheme
(fork-thread thunk)
```

`fork-thread` starts a new thread that calls `thunk`, and returns the thread. Chez Scheme's threads are operating-system threads that run at the same time. Shared data must be protected with mutexes. The engine on ROSLIN is built with threads.

Output from other threads is sent to the port that the thread's `current-output-port` names. In the IDE, the REPL port receives text only while an evaluation runs.

Returns a thread.

```scheme
(define t (fork-thread (lambda () (let loop ([i 0]) (when (< i 1000000) (loop (+ i 1)))))))
(thread-join t)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`thread-join`](#thread-join), [`make-mutex`](#make-mutex), [`threaded?`](11-files-and-the-system.md#threaded).

### `thread?`

```scheme
(thread? obj)
```

`thread?` returns `#t` when `obj` is a thread.

Returns `#t` or `#f`.

```scheme
(thread? (get-initial-thread))       ; => #t
```

See also: [`fork-thread`](#fork-thread).

### `thread-join`

```scheme
(thread-join thread)
```

`thread-join` waits until `thread` has finished.

Returns an unspecified value.

```scheme
(thread-join (fork-thread (lambda () 'done)))
```

See also: [`fork-thread`](#fork-thread).

### `get-initial-thread`

```scheme
(get-initial-thread)
```

`get-initial-thread` returns the thread that Chez Scheme started in. In the engine this is the IDE's worker thread, where all evaluation happens.

Returns a thread.

```scheme
(eq? (get-initial-thread) (get-initial-thread))   ; => #t
```

See also: [`get-thread-id`](#get-thread-id).

### `get-thread-id`

```scheme
(get-thread-id)
```

`get-thread-id` returns a small integer that identifies the current thread.

Returns a non-negative exact integer.

```scheme
(get-thread-id)
```

See also: [`get-initial-thread`](#get-initial-thread).

### `thread-preserve-ownership!`

```scheme
(thread-preserve-ownership!)
(thread-preserve-ownership! thread)
```

`thread-preserve-ownership!` asks the collector to keep the objects the thread allocates in its own area of memory, which can help programs whose threads each work on their own data.

Returns an unspecified value.

```scheme
(thread-preserve-ownership!)
```

See also: [`fork-thread`](#fork-thread).

## Mutexes and condition variables

### `make-mutex`

```scheme
(make-mutex)
(make-mutex name)
```

`make-mutex` creates a mutex, a lock that one thread at a time may hold. `name`, a symbol, is used when it is printed.

Returns a mutex.

```scheme
(define m (make-mutex 'counter))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`with-mutex`](#with-mutex), [`mutex-acquire`](#mutex-acquire).

### `mutex?`

```scheme
(mutex? obj)
```

`mutex?` returns `#t` when `obj` is a mutex.

Returns `#t` or `#f`.

```scheme
(mutex? (make-mutex))                ; => #t
```

See also: [`make-mutex`](#make-mutex).

### `mutex-name`

```scheme
(mutex-name mutex)
```

`mutex-name` returns the name of a mutex, or `#f`.

Returns a symbol, or `#f`.

```scheme
(mutex-name (make-mutex 'm))         ; => m
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-mutex`](#make-mutex).

### `mutex-acquire`

```scheme
(mutex-acquire mutex)
(mutex-acquire mutex block?)
```

`mutex-acquire` acquires the mutex, waiting until it is free. With `block?` false it does not wait, and returns `#t` when it acquired the mutex and `#f` when another thread holds it. A thread may acquire a mutex it already holds, but it must then release it the same number of times.

Returns `#t`, `#f` or an unspecified value.

```scheme
(mutex-acquire m)
(mutex-release m)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mutex-release`](#mutex-release), [`with-mutex`](#with-mutex).

### `mutex-release`

```scheme
(mutex-release mutex)
```

`mutex-release` releases a mutex the current thread holds.

Returns an unspecified value.

```scheme
(mutex-release m)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`mutex-acquire`](#mutex-acquire).

### `with-mutex`

```scheme
(with-mutex mutex body1 body2 ...)
```

`with-mutex` acquires `mutex`, evaluates the body, and releases the mutex however the body is left.

Returns the value of the last body form.

```scheme
(define total 0)
(define m (make-mutex))
(define (add! n) (with-mutex m (set! total (+ total n))))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`make-mutex`](#make-mutex).

### `make-condition`

```scheme
(make-condition)
(make-condition name)
```

`make-condition` creates a condition variable, which threads use to wait for a change made by another thread. (This is not an exception condition.)

Returns a condition variable.

```scheme
(define ready (make-condition))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-wait`](#condition-wait), [`condition-signal`](#condition-signal).

### `thread-condition?`

```scheme
(thread-condition? obj)
```

`thread-condition?` returns `#t` when `obj` is a condition variable created by `make-condition`.

Returns `#t` or `#f`.

```scheme
(thread-condition? (make-condition)) ; => #t
```

See also: [`make-condition`](#make-condition).

### `condition-name`

```scheme
(condition-name cond)
```

`condition-name` returns the name of a condition variable, or `#f`.

Returns a symbol, or `#f`.

```scheme
(condition-name (make-condition 'ready))   ; => ready
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-condition`](#make-condition).

### `condition-wait`

```scheme
(condition-wait cond mutex)
(condition-wait cond mutex timeout)
```

`condition-wait` releases `mutex`, which the thread must hold, waits until `cond` is signalled, and acquires the mutex again. With `timeout`, a time object of type `time-duration` or `time-utc`, it stops waiting at that time. It returns `#t` when signalled and `#f` on time-out. Waiting may also end without a signal, so test the awaited state in a loop.

Returns `#t` or `#f`.

```scheme
(with-mutex m (let loop () (unless done? (condition-wait ready m) (loop))))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-signal`](#condition-signal), [`condition-broadcast`](#condition-broadcast).

### `condition-signal`

```scheme
(condition-signal cond)
```

`condition-signal` wakes one thread waiting on the condition variable.

Returns an unspecified value.

```scheme
(with-mutex m (set! done? #t) (condition-signal ready))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-wait`](#condition-wait), [`condition-broadcast`](#condition-broadcast).

### `condition-broadcast`

```scheme
(condition-broadcast cond)
```

`condition-broadcast` wakes every thread waiting on the condition variable.

Returns an unspecified value.

```scheme
(condition-broadcast ready)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`condition-signal`](#condition-signal).

## Memory ordering

### `memory-order-acquire`

```scheme
(memory-order-acquire)
```

`memory-order-acquire` is a memory barrier. Reads after it are not moved before it by the processor. It pairs with `memory-order-release` in lock-free code between threads.

Returns an unspecified value.

```scheme
(memory-order-acquire)
```

See also: [`memory-order-release`](#memory-order-release).

### `memory-order-release`

```scheme
(memory-order-release)
```

`memory-order-release` is a memory barrier. Writes before it are made visible to other threads before later writes.

Returns an unspecified value.

```scheme
(memory-order-release)
```

See also: [`memory-order-acquire`](#memory-order-acquire).

## Engines

### `make-engine`

```scheme
(make-engine thunk)
```

`make-engine` creates an engine, which is a computation that can be run for a limited amount of fuel, a number of timer ticks, and then paused. An engine is a procedure of three arguments: `ticks`, `complete` and `expire`. Running it calls `thunk`. If `thunk` finishes within the ticks, `complete` is called with the ticks left and the thunk's values. If the ticks run out first, `expire` is called with a new engine that continues the computation.

Engines are Chez Scheme's tool for time-sharing between computations in one thread. The `!Scheme` engine uses the same timer for Escape, so a program that uses engines should not expect Escape to work while one runs.

Returns an engine.

```scheme
(define (fib n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))
(define e (make-engine (lambda () (fib 25))))
(e 1000 (lambda (left v) (list 'done v)) (lambda (next) 'ran-out))   ; => ran-out
; giving it more fuel, or running the returned engine again, finishes it
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`engine-block`](#engine-block), [`engine-return`](#engine-return), [`set-timer`](#set-timer).

### `engine-block`

```scheme
(engine-block)
```

`engine-block` called inside a running engine makes it give up the rest of its ticks immediately, as if they had run out. The `expire` procedure receives an engine that continues after the call.

Returns an unspecified value when the engine is resumed.

```scheme
(define e (make-engine (lambda () (engine-block) 'resumed)))
(e 100 (lambda (t v) v) (lambda (next) (next 100 (lambda (t v) v) (lambda (n) 'again))))   ; => resumed
```

See also: [`make-engine`](#make-engine).

### `engine-return`

```scheme
(engine-return obj ...)
```

`engine-return` called inside a running engine ends it immediately, as if its thunk had returned the objects. `complete` is called with them.

It does not return to its caller.

```scheme
(define e (make-engine (lambda () (engine-return 'early) 'late)))
(e 100 (lambda (t v) v) (lambda (n) #f))   ; => early
```

See also: [`make-engine`](#make-engine).

## Timers and interrupts

### `set-timer`

```scheme
(set-timer ticks)
```

`set-timer` starts the timer, which calls `timer-interrupt-handler` after `ticks` ticks of work, and returns the ticks that were left on the timer. A value of 0 stops it. The `!Scheme` engine uses the timer, with 20000 ticks, to look for Escape while Scheme runs, so changing it can make Escape stop working until the next evaluation.

Returns a non-negative fixnum.

```scheme
(set-timer 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`timer-interrupt-handler`](#timer-interrupt-handler), [`make-engine`](#make-engine).

### `timer-interrupt-handler`

```scheme
(timer-interrupt-handler)
(timer-interrupt-handler procedure)
```

`timer-interrupt-handler` is a parameter whose value is the procedure, of no arguments, called when the timer set by `set-timer` runs out. The `!Scheme` engine installs its own while it evaluates, which checks whether Escape was pressed and, if not, sets the timer again.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(timer-interrupt-handler)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-timer`](#set-timer).

### `keyboard-interrupt-handler`

```scheme
(keyboard-interrupt-handler)
(keyboard-interrupt-handler procedure)
```

`keyboard-interrupt-handler` is a parameter whose value is the procedure called when the user interrupts from the keyboard, with Ctrl-C in a terminal. The default enters a break. In the IDE, Escape does not use this handler, because it works through the timer.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(keyboard-interrupt-handler)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`break-handler`](#break-handler), [`timer-interrupt-handler`](#timer-interrupt-handler).

### `break-handler`

```scheme
(break-handler)
(break-handler procedure)
```

`break-handler` is a parameter whose value is the procedure called by `break`. While the `!Scheme` engine evaluates, its break handler abandons the evaluation and shows `break` in the REPL.

Returns the current value when called with no argument. With one argument it sets the value and returns an unspecified value.

```scheme
(break-handler)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`break`](#break).

### `break`

```scheme
(break)
(break who message obj ...)
```

`break` calls the break handler. In a terminal Chez Scheme session this enters an interactive break. In the IDE it abandons the evaluation and the REPL shows `break`.

Returns the values of the handler, if it returns.

```scheme
(break)
```

See also: [`break-handler`](#break-handler).

### `disable-interrupts`

```scheme
(disable-interrupts)
```

`disable-interrupts` stops interrupts, including the timer and collection requests, from being handled, and returns the number of times interrupts have now been disabled. Each call must be matched by `enable-interrupts`.

Returns a non-negative exact integer.

```scheme
(disable-interrupts)
(enable-interrupts)
```

See also: [`enable-interrupts`](#enable-interrupts), [`critical-section`](#critical-section).

### `enable-interrupts`

```scheme
(enable-interrupts)
```

`enable-interrupts` undoes one `disable-interrupts`, and returns the count left. Interrupts are handled again when the count reaches 0.

Returns a non-negative exact integer.

```scheme
(enable-interrupts)
```

See also: [`disable-interrupts`](#disable-interrupts).

### `critical-section`

```scheme
(critical-section body1 body2 ...)
```

`critical-section` evaluates its body with interrupts disabled, then enables them again, and returns the value of the last form. Timer, keyboard and collection interrupts that arrive meanwhile wait until the end. In the IDE, this also means Escape cannot stop the body, because the engine's Stop is a timer interrupt.

Returns the value of the last body form.

```scheme
(critical-section (vector-set! v 0 1) (vector-set! v 1 2))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`with-interrupts-disabled`](#with-interrupts-disabled), [`disable-interrupts`](#disable-interrupts).

### `with-interrupts-disabled`

```scheme
(with-interrupts-disabled body1 body2 ...)
```

`with-interrupts-disabled` is another name for `critical-section`.

Returns the value of the last body form.

```scheme
(with-interrupts-disabled (set! counter (+ counter 1)))
```

Errors: A form that does not match the syntax shown is a syntax violation, reported when the form is expanded.

See also: [`critical-section`](#critical-section).

### `register-signal-handler`

```scheme
(register-signal-handler signal procedure)
```

`register-signal-handler` arranges for `procedure` to be called, with the signal number, when the engine's process receives the Linux signal `signal`, a number such as 10 for `SIGUSR1`. The handler runs at the next point where interrupts are handled.

Returns an unspecified value.

```scheme
(register-signal-handler 10 (lambda (sig) (display "got SIGUSR1")))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`keyboard-interrupt-handler`](#keyboard-interrupt-handler).

## Benchmarking

### `black-box`

```scheme
(black-box obj)
```

`black-box` returns `obj` unchanged, but hides it from the compiler's optimiser, so that a benchmark's work is not optimised away.

Returns an object.

```scheme
(black-box 42)                       ; => 42
```

See also: [`time`](../language/03-expressions-and-control.md#time).

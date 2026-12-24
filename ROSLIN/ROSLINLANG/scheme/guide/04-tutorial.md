# A first session

This chapter takes you through a first session with `!Scheme`. It assumes you can program in some language, and introduces Scheme's ideas as they come up. Each step can be typed in the REPL or into the editor and run.

## 1. Evaluate an expression

Start `!Scheme` and click in the REPL, below the divider. Type this and press Return:

```scheme
(+ 1 2 3)
```

The REPL shows `6`. In Scheme every expression in parentheses is a call, in which the first element names the procedure and the rest are its arguments. There are no operators with precedence. For example, `(* 2 (+ 3 4))` is 14 because the inner call is evaluated first. The [expressions chapter](../language/03-expressions-and-control.md) explains the rules.

Numbers are exact unless you write a decimal point or an exponent:

```scheme
(/ 1 3)          ; => 1/3, an exact fraction
(/ 1.0 3)        ; => 0.3333333333333333
(expt 2 100)     ; => 1267650600228229401496703205376
```

## 2. Define a procedure

Definitions give names to values and procedures:

```scheme
(define (square x) (* x x))
(square 12)                    ; => 144
(map square '(1 2 3 4))        ; => (1 4 9 16)
```

`'(1 2 3 4)` is a quoted list. The quote prevents it from being evaluated as a call. [`map`](../library/03-pairs-and-lists.md#map) applies a procedure to each element of a list.

## 3. Write a program in the editor

Click in the editor and type a small program:

```scheme
(define (fizzbuzz n)
  (cond [(= 0 (modulo n 15)) "FizzBuzz"]
        [(= 0 (modulo n 3)) "Fizz"]
        [(= 0 (modulo n 5)) "Buzz"]
        [else n]))

(do ([i 1 (+ i 1)]) ((> i 15))
  (display (fizzbuzz i))
  (newline))
```

Press Ctrl-R. The REPL shows `; run buffer` and then the fifteen lines. Square brackets and parentheses mean the same. By convention, square brackets mark the clauses of `cond` and the bindings of `let` and `do`.

Put the caret inside the `fizzbuzz` definition and press Ctrl-Return to evaluate only that form. This is how to change one procedure of a larger program and try it immediately.

## 4. Use the structural editor

Put the caret just before `(display (fizzbuzz i))` and press Ctrl-Shift-W. The form is wrapped in a new pair of parentheses, ready to become, for example, `(when (odd? i) (display (fizzbuzz i)))`. Ctrl-Right and Ctrl-Left move over whole forms, and Ctrl-Up selects the form around the caret. The keys are listed in [the IDE chapter](02-the-ide.md#structural-editing-keys).

## 5. Make a mistake

Type in the REPL:

```scheme
(car '())
```

The REPL shows, in red, `Exception in car: () is not a pair`. An error stops the evaluation but nothing else, and the definitions made so far remain. To handle an error in the program itself, use [`guard`](../language/09-errors-and-conditions.md#guard):

```scheme
(guard (e [(error? e) (condition-message e)])
  (error 'withdraw "insufficient funds" 30))
; => "insufficient funds"
```

## 6. Stop a runaway loop

Type `(let loop () (loop))` in the REPL. The status shows `Running (Escape stops)`. Press Escape. The REPL shows `Interrupted (Escape or Stop)` and the engine is ready again.

## 7. Save and run elsewhere

Press F3, type a name such as `fizz`, and drag the file icon to a Filer window. The file is saved with the type &ED1. Choose Run in > A task window. A task window opens, and a separate engine runs the saved file there. Double-clicking the saved file later starts `!Scheme` with it.

## 8. Use a library

The Scheme tree's modules are loaded with [`load-module`](../library/20-roslin-library.md#load-module). For example, to use JSON:

```scheme
(load-module 'json)
(define data (json-read-string "{\"name\": \"pi\", \"value\": 3.14159}"))
(json-object-ref data "value")            ; => 3.14159
(json->string (list (cons "squares" (list->vector (map square '(1 2 3))))))
; => "{\"squares\":[1,4,9]}"
```

## 9. Open a window

Open the directory `Scheme.demos` inside `!Scheme` in the Filer, drag `decl-hello/ss` onto the `!Scheme` window to open it in a new tab, and run it with Ctrl-R. A window called `Hello from Scheme` opens, with a field and a Greet button. Type a name and press Greet, and the Scheme handler sets the message. [Declaritive windows](../riscos/04-declaritive-windows.md) describes how it works.

## 10. Draw in the game pane

Type this into a new buffer (Ctrl-T), save it, and choose Run in > GamePane:

```scheme
(load-module 'gamepane)
(gp-open)
(gp-colour 1 255 80 0)
(let loop ([x 0])
  (when (< x 600)
    (gp-clear 0)
    (gp-rect x 160 40 40 1)
    (gp-text 10 10 "Scheme in the game pane" 255 255 255 2)
    (gp-present)
    (gp-wait)
    (loop (+ x 2))))
```

An orange square crosses the pane at about 60 frames a second. [The game pane](../riscos/05-game-pane.md) lists the drawing procedures.

## Where to go next

- [Lexical syntax](../language/01-lexical-syntax.md) and [data types](../language/02-data-types.md) describe what can be written.
- [Procedures and continuations](../language/05-procedures-and-continuations.md) and [macros](../language/06-macros.md) describe Scheme's most distinctive features.
- The [library chapters](../library/01-numbers.md) list every built-in procedure, group by group.

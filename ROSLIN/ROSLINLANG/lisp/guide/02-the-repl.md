# The REPL

The lower half of !Lisp's window is a REPL. A form typed at its prompt is read
by Lem and sent to the user's Lisp, which prints its value below it. The Lisp
is a second SBCL, which the editor starts with ROSLIN's entry loaded and
communicates with through micros. The editor evaluates nothing in its own
image.

## A form

```
CL-USER> (+ 20 22)
42
```

The prompt names the package the REPL reads in, `COMMON-LISP-USER` by default.
A symbol is printed as SBCL prints it, in upper case, and a keyword is printed
with its colon:

```lisp
(list 'ada :lisp 2.5)   ; => (ADA :LISP 2.5)
```

A function defined at the REPL stays defined in the Lisp. The editor sends the
form at the caret with `Ctrl-Return`, and a later form can call it:

```lisp
(defun twice (x) (* 2 x))   ; => TWICE
(twice 21)   ; => 42
```

## Errors and the debugger

A form that signals an error opens Lem's debugger in the window above the
REPL, with the condition, the restarts and the backtrace. Its keys are one
letter each: `a` aborts the thread and returns to the prompt, `c` continues,
a digit chooses its restart, `q` quits the debugger, `n` and `p` move through
the backtrace, `v` shows a frame's source and `e` evaluates a form in it.
`Escape` in the REPL interrupts whatever the Lisp is doing, a `(loop)` for
instance, and opens the same debugger on the interrupt.

In a program, a condition is handled in the usual Common Lisp way:

```lisp
(handler-case (/ 1 0)
  (division-by-zero () "caught"))   ; => "caught"
```

## The packages

The REPL reads in `COMMON-LISP-USER`, and ROSLIN's three packages are
available beside the standard ones:

```lisp
(list (package-name :riscos) (package-name :declaritive) (package-name :gamepane))   ; => ("RISCOS" "DECLARITIVE" "GAMEPANE")
```

A call into a package is written with the package's name and a colon, as in
the chapters that follow. After `(in-package :riscos)`, the forms that follow
are read in that package.

## What the Lisp is

```lisp
(lisp-implementation-type)   ; => "SBCL"
```

The box's Lisp is Debian's build, `2.6.4.debian` at the time of writing, and
the version is the one Debian shipped when the image was made. Threads, Unicode
and ASDF are included, as SBCL's manual describes them. For what ROSLIN's Lisp
does not have, see [limits](../appendix/limits.md).

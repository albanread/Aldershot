# Scheme

*24 December 2026*

## Introduction

Scheme is the small, clean dialect of Lisp. ROSLIN's Scheme is Chez
Scheme, which compiles every expression to machine code, inside an editor
and REPL of our own. It is the application !Scheme.

This article covers:

- the language and where it came from;
- how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Scheme was designed by Guy Steele and Gerald Jay Sussman at the MIT
Artificial Intelligence Laboratory in 1975, while they studied Carl
Hewitt's actor model. It took Lisp and made it smaller and more regular:

- variables are lexically scoped, as in ALGOL;
- functions are values like any other, and closures are made freely;
- a call in tail position does not grow the stack, so a loop can be
  written as recursion;
- continuations are first-class, from which other control structures can
  be built;
- macros are hygienic: a macro's names cannot clash with the program's.

Scheme is defined by a series of short reports, the latest R7RS of 2013.
It was the language of Abelson and Sussman's *Structure and
Interpretation of Computer Programs* (1985), used to teach programming at
MIT and many other universities, and it influenced JavaScript, Racket,
Clojure and others.

Chez Scheme was written by R. Kent Dybvig, from 1985, and sold by his
company, Cadence Research Systems. Cisco bought the company and released
Chez Scheme as open source in 2016. It is one of the fastest Scheme
compilers, and Racket now runs on it.

---

## 2 Scheme in ROSLIN

| | |
| --- | --- |
| Application | !Scheme |
| Command | `*Scheme` (a prompt), `*Scheme --load FILE`, `*Scheme --eval EXPR` |
| File type | &ED1 (`.ss`, `.scm`) |
| Runs as | Chez Scheme 10.4.1, each expression compiled to machine code, on `aarch64` and `x86_64` |
| Licence | Chez Scheme: Apache License 2.0. ROSLIN's own parts: MIT OR Apache-2.0 |

!Scheme is two processes. The engine is a Linux program of ours, written
in Rust, which holds Chez Scheme's kernel and boot files, runs the user's
Scheme and draws the editor. The window is a Wimp task of ours, written in
C++. Chez Scheme itself is upstream's, unchanged.

- The editor, above, is structured: it works on whole expressions.
  The REPL is below. Ctrl-R runs the buffer.
- `(load-module 'declaritive)` opens Declaritive windows from Scheme.
- `(load-module 'gamepane)` draws on the game pane.
- JSON, CSV and command-line libraries come with it, and Chez's own
  foreign interface.
- !Code knows Scheme: colouring, indenting, F1 and Run.

Scheme's `riscos` module, which calls SWIs, is there, but on ROSLIN each
call reports that SWIs from the engine are not on ROSLIN yet.

The manual, [*Scheme*](../../../ROSLIN/ROSLINLANG/scheme/README.md), covers
the IDE, the language and a large library, and a part on RISC OS and
ROSLIN: files, SWIs, Declaritive and the game pane.

---

## 3 What it is good for

- Learning and teaching: *Structure and Interpretation of Computer
  Programs* can be worked through in !Scheme.
- Interpreters, compilers and small languages, Scheme's oldest use.
- Programs in the functional style, where recursion and closures do the
  work.
- Quick numerical and symbolic work: Chez's integers have no limit, and
  its compiled code is fast.

---

## 4 An example

From the manual:

```scheme
(define (greet name)
  (string-append "Hello, " name "!"))
(display (greet "ROSLIN"))
(newline)

(define (fib n)
  (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))
(printf "fib(30) = ~a~%" (fib 30))
(printf "2^100 = ~a~%" (expt 2 100))
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!Scheme: the program above run from the editor, and an expression evaluated in the REPL](scheme-ide.png)

*!Scheme: the program above run from the editor, and an expression evaluated
in the REPL.*

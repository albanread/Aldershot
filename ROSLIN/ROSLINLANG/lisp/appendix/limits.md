# Limits

This appendix lists what ROSLIN's Lisp does not have, and where the language
is documented.

## No sound

There is no sound in the three packages. The SWIs that play and record are
called like any other SWI, through `riscos:swi`, with whatever libriscos
returns for them, and nothing in ROSLIN wraps them.

## One thread in libriscos

libriscos is not designed for use by two threads. Every call to the `riscos`
package and to the `declaritive` package is made under one lock, and a thread
that calls while another is in the library waits for it. A Declaritive
program's loop polls in one thread and the REPL's calls are served between
its polls. Two programs with their own windows in one Lisp are not supported.

## Blocks below 2 GB

RISC OS blocks are 32-bit words, and a host address above 4 GB would not fit
in one. `riscos:with-block` therefore allocates its memory below 2 GB, from
an arena the engine keeps, and frees it when the form ends. A register given
to a SWI is an integer, a string or a pathname, and a string is copied below
2 GB for the call in the same way. A Lisp list, vector or structure is not a
block, and is not passed to a SWI.

## Ten registers, and no debugger at a prompt

A SWI takes at most ten registers. A file run with `*Lisp --load` does not
enter the debugger when a form fails, because nobody is at a prompt to answer
it, and the Lisp ends with the code 1. The debugger is available only in the
REPL, either in !Lisp or in `*Lisp` on its own.

## Classes, and the package desktop

All of the Common Lisp Object System is here: classes that change while there
are objects of them, `change-class`, every kind of method combination, the
metaobject protocol (the package `sb-mop`) and streams that are classes of your
own (`sb-gray`). These are its costs, measured on an Intel Mac mini:

- A call of a generic function takes about 15 nanoseconds, and making an object
  about the same.
- The first call of a generic function that has `:before`, `:after` or `:around`
  methods takes 1.5 thousandths of a second, because Lisp compiles how its
  methods go together. A program with a hundred of them starts a sixth of a second
  later. An image keeps what was called before it was saved, so a function called
  as the program is loaded is ready in its image.
- A condition is not an ordinary object. It is defined by `define-condition`, and
  `slot-value` and `change-class` are not for it.

The package `desktop` has these limits:

- One application runs in a Lisp at a time.
- A window made by !Glazier keeps its layout while the program runs. Change it in
  !Glazier, and run the program again.
- `press` cannot work a canvas, a surface or a drawing. A test calls `pressed` or
  `item-clicked` itself.
- A document is read and written as text, in UTF-8. For another kind of file,
  write methods of `load-file` and `save-file`.

## The image is Debian's

ROSLIN's Lisp is Debian's build of SBCL with its own core, not an image made
by ROSLIN. It has whatever Debian's build has, and its contribs are beside it
in `lib/sbcl/contrib`. Threads, Unicode, ASDF and the foreign function
interface are included. Your own program can be saved as a separate image,
built from its application's source. See
[Lisp applications](../guide/08-lisp-applications.md).

## The language

The language is ANSI Common Lisp as SBCL implements it. It is documented in:

* [SBCL's manual](https://www.sbcl.org/manual/): the compiler, the debugger and
  its restarts, threads, sockets, `sb-alien` (the foreign function interface
  with which the three packages are written), `save-lisp-and-die`, and every
  extension to the standard;
* the [Common Lisp HyperSpec](https://www.lispworks.com/documentation/HyperSpec/Front/index.htm),
  the standard itself: every function, macro, special form and type of ANSI
  Common Lisp, which SBCL implements.

# Lisp applications

A Lisp program can be made into a RISC OS application, which is a directory
whose name begins with `!`, with an icon, that runs when it is
double-clicked. Its program remains Lisp source, and !Lisp's engine runs it.
This chapter creates one from !Lisp's template, reads it through, runs it,
changes it while it runs, builds its image, which makes it start
immediately, and deploys it into Apps. !Lisp includes twelve samples to
read and change.

## Three ways to keep a program

| Form | What it is | When |
|---|---|---|
| A source application | `!MyApp`, with its system (`myapp.asd`) or one `Main.lisp`, run from its source. Its compiled code is kept in Choices | always, because this is the application |
| An image | `Image-aarch64` or `Image-x86_64` in the application, a Lisp saved with the program loaded | to start immediately |
| A bundle | one FASL of a system, made by ASDF | to give a library to others without its source |

The source is always the application. The compiled code and the image are
built from it, and are rebuilt when the source, the processor or the Lisp
changes. Either may be deleted at any time.

The REPL's Lisp is never saved as an image. It has threads (micros' server,
a window's poll loop), and its contents are whatever was typed, in the order
it was typed, so nobody could reproduce it or say what it contains. Anything
worth keeping from the REPL should be put into the source.

## Making one

In !Lisp, File > New application... opens a save box with an application's
icon, named `!MyApp` in your workspace (the directory Lisp in your Home,
which File > Open workspace shows). Change the name and click OK to create
the application there, or drag the icon to a Filer window to create it
somewhere else. Its program opens in a tab. The same can be done from a
command line:

```
*Lisp --new-app $.Apps.!Hello
```

The name is `!` followed by up to nine letters, digits, `-` and `_`, starting
with a letter. This is because the small icon's sprite is named `sm!hello`,
and a sprite name has at most twelve characters. A name that already exists
is refused, so nothing is overwritten. Here the application is `!Hello`:

```
!Hello
  !Boot          the icon, and Hello$Dir
  !Run           runs it: LispApp <Obey$Dir> %*0
  !Help          what it is
  !SpritesV      its icon, !Lisp's own named for it
  hello.asd      the system: its files, and the function it starts with
  src/main.lisp  the program
```

## The system

`hello.asd` is read by ASDF. It names the program's files, in the order they
are loaded, and its entry point, the function the application starts with:

```common-lisp
(defsystem "hello"
  :description "!Hello: a Lisp application made from !Lisp's template"
  :version "0.1"
  :depends-on ()
  :components ((:module "src"
                :components ((:file "main"))))
  :entry-point "hello:main")
```

A file added to `src/` must also be named in `:components`. Without
`:entry-point`, the function is `main` in the package named after the system.
An application of one file may instead have `Main.lisp` and no `.asd`, in
which case its `main` is in `COMMON-LISP-USER`.

## The program

`src/main.lisp` is a Declaritive window with an icon on the icon bar, as
[Declaritive windows](05-declaritive-windows.md) describes them:

```common-lisp
(defpackage :hello
  (:use :cl)
  (:export #:main))

(in-package :hello)

(defparameter *window*
  (concatenate 'string
    "{'type':'window','id':'main','title':'Hello','open':false,'width':400,'scrollbar':false,"
    " 'iconbar':{'sprite':'!hello','text':'Hello','menu':[{'id':'quit','text':'Quit'}]},"
    " 'body':{'type':'form','children':["
    "   {'type':'input','id':'name','label':'Your name','value':'World'},"
    "   {'type':'button','id':'greet','text':'Greet','default':true},"
    "   {'type':'button','id':'leave','text':'Quit'}]}}"))

(defun greeting (name)
  (format nil "Hello, ~a!" (if (string= name "") "World" name)))

(defun main ()
  (declaritive:task "Hello"
    (let ((win (declaritive:window *window*)))
      (declaritive:bind win "greet"
                        (lambda (kind)
                          (declare (ignore kind))
                          (declaritive:set win "" "title" (greeting (declaritive:get win "name" "value")))
                          nil)
                        :click)
      (declaritive:bind win "leave" (lambda (kind) (declare (ignore kind)) t) :click)
      (declaritive:bind win "main" (lambda (kind) (declare (ignore kind)) (declaritive:close-window win) nil) :close)
      (declaritive:bind win "main" (lambda (kind) (declare (ignore kind)) (declaritive:open-window win) nil) :iconbar)
      (declaritive:open-window win)
      (declaritive:run)))
  0)
```

`main` creates the window and binds its buttons. Greet shows the name in the
title, and Quit returns true, which ends the loop. The close icon hides the
window and the icon on the icon bar shows it again. Quit on the icon's menu
also ends the task. The value `main` returns is the exit code, when it is an
integer.

## Running it

Double-click the application to run it, or choose Application > Run in !Lisp
with any of its files as the current buffer. !Lisp must have been seen,
because its !Boot sets the alias `LispApp`, which the application's !Run
uses. The first run compiles the program, into

```
<Choices$Write>.Lisp.Cache.<the Lisp's name>...
```

a cache for each processor and each version of SBCL (the Lisp's name is
ASDF's, such as `sbcl-2.6.4.debian-linux-arm64`). Later runs load the
compiled code, and a file is recompiled only when it has changed. The cache
can be deleted at any time.

An error that reaches the top of the program is reported in an error box
titled with the application's name, and the application ends. To find the
cause, run the program in the REPL, where the debugger catches it.

## Working on it

The program is changed in the REPL. With a file of the application as the
current buffer, choose Application > Run in REPL. The REPL receives

```
(roslin:live "/home/.../Lisp/!Hello")
```

as if you had typed it. The program is loaded from its source and its
window opens, while the REPL stays responsive beside it. Change a function
in the file and evaluate it again with Ctrl-Return. The next click calls the
new version, because the program's buttons call its functions by name. Save
the file and choose Run in REPL again, and the changes are loaded into the
running program, which is not started a second time. An error in the program
opens the REPL's debugger.

Typed by hand, the equivalent is

```
(asdf:load-system "hello")
(hello:main)
```

where the REPL waits while the window is open. [Declaritive windows](05-declaritive-windows.md)
shows `start-task`, which keeps it responsive.

Application > Check compiles only the current file and runs none of it, as
`*Lisp --check` does. Its notes are listed in the window below the editor,
each as `FILE:LINE:COL: kind: message`, and the caret stays in the file.
Clicking a note and pressing Return moves to its line. A file that uses the
packages of earlier files is better checked by loading the system in the
REPL.

## Files inside the application

`riscos:app-path` returns the pathname of a file in the application's
directory, wherever the application has been copied to, and
`riscos:app-name` returns its name. `riscos:app-arguments` returns the
arguments the application received after its directory, such as a file
dropped on its icon. In a Lisp that is not running an application they
report this:

```lisp
(riscos:app-name)   ; => NIL
(riscos:app-arguments)   ; => NIL
(riscos:app-path "Templates")   ; signals ERROR
```

In the application, `(riscos:app-path "Templates")` is the file Templates
beside its !Run, and `(riscos:app-path)` is the directory itself. Common
Lisp's own `open`, `load` and `probe-file` accept the value it returns.

## The image

Application > Build image, or `*Lisp --build-image $.Apps.!Hello`, builds
`Image-aarch64` or `Image-x86_64` for the processor it runs on. A fresh Lisp
is started for this. It loads the program from its source, as a run does, and
saves itself with `main` as the function it calls when it starts. Nothing
from the REPL is included. The template's image is about 10 MB, compressed (SBCL's own core is 34
MB), is built in a second or two, and opens its window in about a third of
the time it takes from source.

The image is used only while it is current:

* its name matches this processor;
* it was built by this !Lisp, which means that `Image-aarch64.id` is the same
  as !Lisp's `Lisp-id`, which names the version of SBCL and of ROSLIN's
  packages;
* no `.lisp` or `.asd` file in the application is newer than it.

Otherwise the application runs from its source, and an error box gives the
reason. *Continue* runs it, and *Build image* rebuilds the image in a task
window beside it, so that the next run uses the new image. An application
never fails to run for lack of an image. Moving it to another computer, or to
a new !Lisp, at worst makes it start a little more slowly until its image is
rebuilt.

The image contains Lisp, not the C libraries. Those belong to !Lisp, and are
opened from wherever !Lisp is each time the image starts. The application and
!Lisp can therefore each be moved.

## Deploying it

Application > Deploy to Apps installs the application where you and the
Filer will look for it, in one step. In a task window it

* builds its image, if the existing one is not current;
* copies it into Apps (the Apps directory in your Home, which the Filer's
  Apps shows among the system's applications), with a file `Deployed` that
  records where it came from;
* boots the copy, as the Filer boots an application it sees, so that its
  icon, and any file type its !Boot claims, are known immediately;
* opens the directory, where a double-click runs it.

From a command line, use `*Lisp --deploy $.Lisp.!Hello`. Deploy again after
a change and the copy is replaced. An application of the same name in Apps
that !Lisp did not deploy is not replaced, because it is yours.

To give the application its own file type, remove the `|` from the two lines
the template's !Boot has for it and insert your type's number:

```
Set File$Type_XXX HelloDoc
Set Alias$@RunType_XXX /<Hello$Dir>.!Run %%*0
```

Double-clicking a file of that type then runs the application with the
file, which `riscos:app-arguments` returns.

## The samples

The Samples menu has twelve applications made in the same way as the template,
each a small real program:

| Sample | What it does, and what it shows |
|---|---|
| !Calc | a calculator that keeps fractions exact (1/3 + 1/6 is 1/2, 2^200 in full): its own parser, Lisp's ratios and bignums, buttons and keys |
| !ToDo | a list of things to do in a table, saved after each change in a file with its own type, ToDoList: a save box, files dropped and double-clicked |
| !Life | Conway's Game of Life, drawn on a canvas: a bit array, the window's tick, a slider and a menu of patterns |
| !Words | the words of a text counted and ranked: a hash table, a file dropped on the window or the icon |
| !Reversi | the board game against the computer: a search in two short functions, and players that are functions |
| !Tortoise | trees, snowflakes and curves, in a small language made with two macros |
| !Plot | a formula you type, its curve and its slope: a program that reads and writes Lisp |
| !Orbits | suns, planets and comets that pull on each other: classes and methods |
| !Easel | a drawing program: each shape is an object that draws itself, and can become another kind of shape |
| !Pond | weed, minnows and a pike that live, eat and breed: each creature lives by its own method |
| !Cardfile | people and firms on cards: a window drawn in !Glazier, with a class |
| !Burrow | a game of digging, turnips and foxes: what happens when two things meet is a method on both |

The last four are made with the package `desktop`, which
[Objects and windows](09-objects-and-windows.md) teaches.

Choosing one copies it into your workspace and opens its program. The copy
is yours to change, and choosing the sample again opens your copy unchanged.
Run it in the REPL, change it, build it and deploy it as you would your own.
The start of each file suggests what to try live.

!LispIDE has the same samples in a window with their pictures. Choose
Samples... on its tool bar and double-click one: it is copied, opened as the
project, and run. Run application (Ctrl-F5) runs it again. One application
runs in a Lisp at a time, so the next one you run asks the last to quit.

The sections below are for some of them, running from
!LispIDE. Type the forms in its Listener. In !Lisp, use Run in REPL and type
them in the REPL.

### !Reversi: a player is a function

`src/rules.lisp` has the rules, `src/search.lisp` how the computer chooses,
and `src/main.lisp` the window. Make a move or two, then give White another
player:

```
(in-package :reversi)
(setf *white* 'greedy-player)
```

White's next answer comes from the new player, which takes as many discs as
it can and is easy to beat. A player is any function of a board and a side
that answers a square. This one plays the last move there is:

```
(defun last-player (board side)
  (first (last (moves board side))))
(setf *white* 'last-player)
```

`look-ahead` makes the players that the Level menu chooses, each a closure
that remembers how far it looks. `contest` plays two players against each
other with no window, and gives their discs:

```
(contest (look-ahead 3) 'last-player)
```

If your player answers with a square that is not a move, the game stops in
the debugger with two ways on. Mend the function, evaluate it, and choose
ASK-AGAIN: the game goes on from where it was.

### !Tortoise: a language made with macros

A picture is a few lines in `src/pictures.lisp`. `define-picture` gives it a
name and its sliders, each with its least, its most and its first value. Type
one, and it is in the window at once:

```
(in-package :tortoise)
(define-picture "Star" ((points 5 25 9))
  (pen 3 "#C04020")
  (dotimes (i points) (forward 100) (right (- 180 (/ 180 points)))))
```

`branch` runs its body and then puts the turtle back where it was, which is
all a tree needs. Both macros are in `src/language.lisp`.

### !Plot: a program that writes programs

A formula in Lisp is a list, so a function can take it apart and make another:

```
(in-package :plot)
(slope '(sin (* 2 x)))
```

answers `(* (cos (* 2 x)) 2)`. Each function's rule is one line of
`src/slope.lisp`, written with `define-slope`. `compiled` makes a formula
into a compiled function. Where a formula has no value, the error comes with
two ways on:

```
(value-at (compiled '(/ 1 x)) 0)
```

The window chooses LEAVE-A-GAP for itself. In the Listener the choice is
yours, in the debugger.

### !Orbits: classes, and objects that change class

Everything in the sky is an object in `*bodies*`, and a new method is used
from the next moment:

```
(in-package :orbits)
(change-class (second *bodies*) 'comet)
(setf (mass (first *bodies*)) 200)
```

The first makes a planet a comet, which is drawn as one. The second makes the
sun lighter, and the planets leave it. What two bodies do when they meet is
the generic function `meets`, which chooses its method by the classes of
both.

### !Easel: add a kind of shape

A new class is a new kind of shape, and everything the program does with shapes it
does with the new one:

```
(in-package :easel)
(defclass kite (pointed) ())
(defmethod corners ((s kite)) '((1/2 0) (1 1/3) (1/2 1) (0 1/3)))
(setf *kinds* (append *kinds* '(("kite" "Kite"))))
(desktop:remake-window (desktop:part-window *sheet*))
```

Kite is in both lists. Choose a star and make it a kite.

## A bundle for a library

A library given to others without its source can be built as one FASL by
ASDF, for the processor and the SBCL it is built with, in the REPL:

```
(asdf:operate 'asdf:compile-bundle-op "mylib")
```

The FASL is written to the cache, beside the library's other compiled files.
!Lisp does not build bundles, because an application has its image, and a
library is best supplied as source, which each user's Lisp compiles once.

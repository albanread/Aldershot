# Objects and windows

Common Lisp has objects: classes, and functions that choose what to do by the
class of what they are given. The standard calls this the Common Lisp Object
System, CLOS. This chapter teaches it from the beginning by making one desktop
program, a windowsill of plants that want water. No knowledge of objects is
needed, only of Lisp's functions and lists.

![The finished program: three plants, one of them dry](../pictures/windowsill.png)

The program is `examples/windowsill.lisp`, about 180 lines. The windows come
from the package `desktop`, in which an application, its windows and the parts
of a window are objects too. [The desktop package](10-the-desktop-package.md)
lists everything in it.

To follow the chapter, open !LispIDE or !Lisp and type the examples in the
Listener or the REPL. The text after `; =>` is what Lisp answers.

## A package to work in

`require` loads the package `desktop`, which is not loaded until a program asks
for it. The program then has a package of its own that uses it.

```lisp
(require "desktop")

(defpackage :windowsill
  (:use :cl :desktop))

(in-package :windowsill)
```

## A class, and objects made from it

A class says what a kind of thing has. Each thing it has is a slot.

```lisp
(defclass plant ()
  ((name :initarg :name :accessor name)
   (interval :initarg :interval :initform 7 :accessor interval)
   (dry :initarg :dry :initform 0 :accessor dry)))
```

A plant has a name, the days it can go without water, and the days since it had
any. Each slot has options:

| Option | What it gives |
|---|---|
| `:initarg :name` | the keyword that sets the slot when an object is made |
| `:initform 7` | what the slot holds when nothing was given |
| `:accessor name` | a function that reads the slot, and that `setf` can change |

`make-instance` makes an object of the class:

```lisp
(defvar *fern* (make-instance 'plant :name "Fern" :dry 5))

(name *fern*)            ; => "Fern"
(interval *fern*)        ; => 7
(setf (dry *fern*) 6)    ; => 6
(incf (dry *fern*))      ; => 7
```

A slot with no `:initform` that was not given a value has none, and to read it
is an error:

```lisp
(name (make-instance 'plant))   ; signals UNBOUND-SLOT
```

## A generic function, and its methods

How thirsty is a plant? A function whose answer depends on the kind of plant is
a generic function. `defgeneric` names it and says what it is for. A method,
made by `defmethod`, says what it does for one class.

```lisp
(defgeneric thirst (plant)
  (:documentation "How much PLANT wants water: 0 not at all, 1 or more now."))

(defmethod thirst ((p plant))
  (/ (dry p) (interval p)))

(thirst *fern*)   ; => 1
```

`(p plant)` in the method's list says that this method is for a plant. The
function is called like any other. In Lisp a method does not belong to a class:
`thirst` is a function, and stands on its own.

A generic function with no method for what it was given says so:

```lisp
(thirst "a stone")   ; signals NO-APPLICABLE-METHOD
```

## A class made from another

A cactus is a plant that can go a month without water. `defclass` takes the
classes that a new one is made from, in the brackets after its name:

```lisp
(defclass cactus (plant) ()
  (:default-initargs :interval 30))

(defvar *spike* (make-instance 'cactus :name "Spike" :dry 15))

(name *spike*)               ; => "Spike"
(thirst *spike*)             ; => 1/2
(typep *spike* 'plant)       ; => T
```

The cactus has every slot of a plant, and every method for a plant is for a
cactus as well. `:default-initargs` gives a cactus another interval.

A cactus also rests in winter. That is a method of its own, and Lisp chooses
the method for the nearest class. `call-next-method` calls the one that would
have been chosen without it:

```lisp
(defvar *winter* nil)

(defmethod thirst ((p cactus))
  (if *winter* 0 (call-next-method)))

(thirst *spike*)                          ; => 1/2
(let ((*winter* t)) (thirst *spike*))     ; => 0
(let ((*winter* t)) (thirst *fern*))      ; => 1
```

Nothing in the program will ask "is it a cactus?". It asks for the plant's
thirst, and the plant's class decides. A new kind of plant can be added later
without a change to any function that is there.

## Before and after

An orchid counts its waterings, and is fed at every third. `water` for a plant
is:

```lisp
(defgeneric water (plant)
  (:documentation "PLANT is watered. Answers what to tell the user."))

(defmethod water ((p plant))
  (setf (dry p) 0)
  (format nil "~a has been watered" (name p)))
```

A method marked `:before` is called before the one that does the work, and one
marked `:after` is called after it. They add something and leave the answer
alone:

```lisp
(defclass orchid (plant)
  ((waterings :initarg :waterings :initform 0 :accessor waterings)))

(defmethod water :before ((p orchid))
  (incf (waterings p)))

(defmethod water ((p orchid))
  (if (zerop (mod (waterings p) 3))
      (format nil "~a, and fed" (call-next-method))
      (call-next-method)))

(defvar *ophelia* (make-instance 'orchid :name "Ophelia"))

(water *ophelia*)   ; => "Ophelia has been watered"
(water *ophelia*)   ; => "Ophelia has been watered"
(water *ophelia*)   ; => "Ophelia has been watered, and fed"
```

When a generic function is called, this happens in order:

1. every `:before` method, the nearest class first;
2. the main method of the nearest class, which may use `call-next-method`;
3. every `:after` method, the nearest class last.

A method marked `:around` is outside all of these. It is called first, and the
rest happens only when it uses `call-next-method`.

## Functions that Lisp calls itself

Some generic functions are Lisp's own, and a program may give them methods.
`print-object` is how an object is shown, in the Listener too:

```lisp
(defmethod print-object ((p plant) stream)
  (print-unreadable-object (p stream :type t)
    (format stream "~a, dry for ~d day~:p" (name p) (dry p))))

*spike*   ; => #<CACTUS Spike, dry for 15 days>
```

`initialize-instance` fills a new object's slots. An `:after` method checks
them, or works something out from them:

```lisp
(defmethod initialize-instance :after ((p plant) &key)
  (unless (plusp (interval p))
    (error "~a must go at least a day without water" (name p))))

(make-instance 'plant :name "Moss" :interval 0)   ; signals SIMPLE-ERROR
```

## A window is an object

`define-window` makes a class of window. It is `defclass` with a few options
more, which say what is in the window. A small one first:

```lisp
(define-window watering (window)
  ((plant :initarg :plant :accessor plant))
  (:title "Watering")
  (:body '(:column
           (:text :said "Is it dry?" :width 500)
           (:row (:button :water "Water" :default t)
                 (:button :day "Next day")))))
```

The body is a list, and each part of the window a list in it: the kind of part,
its name, its words, its properties, and then the parts inside it. The names are
keywords, and the program knows the parts by them.

`(make-instance 'watering :plant *fern*)` makes such a window, not yet on the
screen, and `part` finds a part of it:

```lisp
(defvar *w* (make-instance 'watering :plant *fern*))

(text (part *w* :water))                  ; => "Water"
(text (part *w* :said))                   ; => "Is it dry?"
(setf (text (part *w* :said)) "Let us see")
(text (part *w* :said))                   ; => "Let us see"
```

## What a button does is a method

When the user clicks a button, the package calls the generic function `command`
with the window and the button's name. The program gives it a method:

```lisp
(defmethod command ((w watering) (name (eql :water)))
  (setf (text (part w :said)) (water (plant w))))

(defmethod command ((w watering) (name (eql :day)))
  (incf (dry (plant w)))
  (setf (text (part w :said)) (princ-to-string (plant w))))
```

`(name (eql :water))` says that the method is for one thing and not for a class:
the keyword `:water`. A method may ask something of each of its arguments. These
two are chosen by the window's class and by the button's name together.

It is an ordinary function, so it can be tried with no window on the screen:

```lisp
(command *w* :water)
(text (part *w* :said))   ; => "Fern has been watered"
(command *w* :day)
(text (part *w* :said))   ; => "#<PLANT Fern, dry for 1 day>"
```

To see it, run it as an application. The form ends when the window is closed.

```common-lisp
(run-application 'application :name "Watering" :main-window *w*)
```

An item of a menu, a key and Return in a field all come to `command` in the same
way, so one method serves the button and the menu's item of that name.

## A part of your own

The windowsill itself, with its pots, is a picture the program draws. It is a
class made from `drawing`, one of the views in the package, and its picture is
made by a method of `draw`:

```lisp
(defclass sill (drawing) ())

(defgeneric draw-plant (plant x)
  (:documentation "PLANT is drawn in the room for one, which begins at X."))

(defmethod draw ((s sill))
  (draw-background "#DCE9F2")
  (loop for p in (plants (part-window s))
        for x from 20 by 200
        do (draw-plant p x)))
```

The body then names it as it names any other kind of part, by its class:
`(sill :sill :width 1040 :height 400)`.

Each kind of plant has its own method of `draw-plant`. The pot is drawn for every
plant by a `:before` method, so that the plant stands in front of it:

```lisp
(defmethod draw-plant :before ((p plant) x)
  (draw-polygon (list (list (+ x 50) 250) (list (+ x 150) 250)
                      (list (+ x 135) 340) (list (+ x 65) 340))
                :fill "#B5562C" :for p)
  (draw-text (+ x 100) 362 (name p) :anchor :centre :for p))

(defmethod draw-plant ((p cactus) x)
  (draw-rectangle (+ x 75) 90 50 180 :fill "#4C8C5A" :for p)
  (draw-rectangle (+ x 35) 150 45 26 :fill "#4C8C5A" :for p)
  (draw-rectangle (+ x 35) 110 24 50 :fill "#4C8C5A" :for p))
```

The orchid is drawn as any leafy plant is, and an `:after` method puts the flower
on it. `:for p` says which object a shape belongs to. When the user clicks the
shape, `item-clicked` is called with the plant itself, and the program need not
work out what was at that place:

```lisp
(defmethod item-clicked ((s sill) plant x y)
  (declare (ignore x y))
  (choose (part-window s) plant))
```

A method of `draw` is called when the view is first shown and whenever the
program has called `redraw`. The program never draws at any other time: it
changes its objects, and asks for the picture again.

## The whole window

```lisp
(define-window windowsill (document)
  ((plants :initform (list (make-instance 'plant :name "Fern" :dry 5)
                           (make-instance 'cactus :name "Spike" :dry 12)
                           (make-instance 'orchid :name "Ophelia" :dry 2))
           :accessor plants)
   (chosen :initform nil :accessor chosen))
  (:title "Windowsill")
  (:body '(:column
           (sill :sill :width 1040 :height 400)
           (:row (:button :water "Water" :default t :help "Waters the plant you chose.")
                 (:button :day "Next day")
                 (:button :new "New plant...")
                 (:checkbox :winter "It is winter"))
           (:text :said "Click a plant to choose it" :width 900)))
  (:values (said :said)))
```

Two things are new here. `:values` makes `said` an accessor of what the part
`:said` holds, so that the program writes `(setf (said w) "...")`. And the
window is made from `document`, which is a window on something that is kept in a
file.

Its commands are methods as before. The two that change a plant have one thing
in common, and an `:after` method says it once:

```lisp
(defmethod command :after ((w windowsill) name)
  (when (member name '(:water :day))
    (modified w)
    (redraw w)))
```

A checkbox, a slider or a list calls `changed` with its new value, as Lisp has
it. For a checkbox that is `T` or `NIL`:

```lisp
(defmethod changed ((w windowsill) (name (eql :winter)) value)
  (setf *winter* value)
  (redraw w))
```

## Files, and work not saved

`modified` says that the document has changed. Its title then has a star. A
`document` knows the rest: the menu has Save, F3 opens a save box, Ctrl-S saves,
a file dropped on the window is opened, and closing the window or quitting asks
first about work that is not saved. The program says only how the plants are
written and read:

```lisp
(defgeneric facts (plant)
  (:method-combination append))
(defmethod facts append ((p plant)) (list :name (name p) :interval (interval p) :dry (dry p)))
(defmethod facts append ((p orchid)) (list :waterings (waterings p)))

(facts *spike*)     ; => (:NAME "Spike" :INTERVAL 30 :DRY 15)
(facts *ophelia*)   ; => (:WATERINGS 3 :NAME "Ophelia" :INTERVAL 7 :DRY 0)
```

`(:method-combination append)` is another way for methods to work together. Every
method that is for the object is called, and their lists are joined. The orchid
adds its own fact, and need not know what the others are.

```lisp
(defmethod write-document ((w windowsill) stream)
  (dolist (p (plants w))
    (format stream "~s~%" (cons (symbol-name (class-name (class-of p))) (facts p)))))

(defmethod read-document ((w windowsill) stream)
  (setf (chosen w) nil
        (plants w) (let ((*read-eval* nil))
                     (loop for (kind . facts) = (read stream nil)
                           while kind
                           collect (apply #'make-instance (intern kind :windowsill) facts)))))
```

`*read-eval*` is `NIL` while the file is read, so that a file from somebody else
cannot run anything. What is written, for a sill with one plant on it:

```lisp
(defvar *sill* (make-instance 'windowsill))
(setf (plants *sill*) (list *spike*))
(with-output-to-string (out) (write-document *sill* out))   ; => "(\"CACTUS\" :NAME \"Spike\" :INTERVAL 30 :DRY 15) "
```

## A dialogue box

New plant... opens a box with a name and a kind. A box is a window made from
`dialogue`. It has an owner, the window it belongs to, and its button `:ok` calls
`accepted`:

```lisp
(define-window new-plant (dialogue) ()
  (:title "New plant")
  (:body '(:form
           (:input :name "Name")
           (:select :kind "Kind" :value "plant"
            :options ((plant "A leafy plant") (cactus "A cactus") (orchid "An orchid")))
           (:row (:button :cancel "Cancel") (:button :ok "Add" :default t))))
  (:values (name :name) (kind :kind)))

(defmethod command ((w windowsill) (name (eql :new)))
  (open-window (make-instance 'new-plant :owner w)))

(defmethod accepted ((box new-plant))
  (when (string= (name box) "") (refuse "Give the plant a name."))
  (let ((plant (make-instance (intern (string-upcase (kind box)) :windowsill) :name (name box))))
    (setf (plants (owner box)) (append (plants (owner box)) (list plant)))
    (modified (owner box))
    (redraw (owner box))))
```

`refuse` shows a message and leaves the box open for another try. Note that `name`
is now the name of a plant and the name in a box: one generic function with
methods for two classes that are not related.

## Run it

```common-lisp
(run-application 'application :name "Windowsill" :main-window 'windowsill
                              :purpose "Says which plants want water" :author "ROSLIN" :version "1.00"
                              :icon-bar '(:text "Windowsill"))
```

`run-application` puts the icon on the icon bar, opens the main window, and calls
the methods for what the user does until the program is quitted. The class
`application` is the package's own. A program with something of its own to keep
or to do at its start makes a class from it.

If a method fails, the user is told in an error box, with Continue and Quit, and
the program goes on. In !LispIDE and !Lisp the debugger opens instead, at the
method that failed, and Leave this event goes on with the program.

## Change it while it runs

Run the program from !LispIDE or in !Lisp's REPL, and evaluate a method again
while its window is open. Nothing needs to be started again. Make the cactus
taller, and it grows as the form is evaluated:

```
(in-package :windowsill)

(defmethod draw-plant ((p cactus) x)
  (draw-rectangle (+ x 75) 40 50 230 :fill "#4C8C5A" :for p))

(redraw (main-window *application*))
```

A new method of `draw`, `window-title`, `window-body` or `window-menu` is shown
at once without `redraw`. Evaluate the whole `define-window` with one button more,
and the open window has the button, with its plants as they were.

An object can become another kind of thing. `change-class` keeps every slot that
both classes have:

```lisp
(change-class *fern* 'orchid)
(name *fern*)        ; => "Fern"
(waterings *fern*)   ; => 0
```

And a class can be changed when there are objects of it. Give a plant a new slot
by evaluating its `defclass` again, and the plants that are there have it, with
the value of its `:initform`:

```lisp
(defclass plant ()
  ((name :initarg :name :accessor name)
   (interval :initarg :interval :initform 7 :accessor interval)
   (dry :initarg :dry :initform 0 :accessor dry)
   (window-side :initform :south :accessor window-side)))

(window-side *spike*)   ; => :SOUTH
```

## Things to try

- Let a plant that has been dry for twice its interval fall over: a method of
  `draw-plant` for `plant` that looks at `thirst`.
- Add a class `fern` that likes company, and is less thirsty beside another one.
- Drag the plants into another order: give each shape `:drag t` and write a
  method of `item-moved`.
- Look at !Easel, !Pond, !Cardfile and !Burrow in !LispIDE's Samples window. Each
  is a program made in this way.

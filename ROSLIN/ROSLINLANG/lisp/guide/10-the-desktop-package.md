# The desktop package

The package `desktop` is ROSLIN's desktop as Lisp's objects. This chapter lists
everything in it. [Objects and windows](09-objects-and-windows.md) teaches it by
an example.

```lisp
(require "desktop")
```

It is a layer over the package `declaritive`, whose functions stay as they are
and can be used beside it. It is loaded by `require` alone, and is in every image that !Lisp builds from a program that
asks for it. A program's package uses it: `(:use :cl :desktop)`.

```lisp
(defpackage :notes (:use :cl :desktop))
(in-package :notes)
```

## A program in short

```common-lisp
(define-window greeter () ()
  (:title "Greeter")
  (:body '(:column (:input :who "Your name" :value "World")
                   (:button :greet "Greet" :default t)
                   (:text :said "Nothing said yet" :width 400)))
  (:values (who :who) (said :said)))

(defmethod command ((w greeter) (name (eql :greet)))
  (setf (said w) (format nil "Hello, ~a" (who w))))

(run-application 'application :name "Greeter" :main-window 'greeter)
```

## The application

| Name | What it is |
|---|---|
| `application` | the class of a program. A program makes its own class from it when it has something to keep or to do |
| `run-application` application `&rest` initargs | runs an application until it ends, and returns 0. The argument is an object, or a class's name and what `make-instance` is given with it |
| `*application*` | the application that is running |
| `quit` | ends the program, if `quitting` lets it. Returns whether it will end |
| `main-window` application | its main window, made the first time it is asked for |
| `windows` `&optional` application | its windows that are on the screen, without its dialogue boxes |

`make-instance` takes these for an application:

| Initarg | What it is | Read by |
|---|---|---|
| `:name` | the name in the Task Manager and in messages; the directory's name when it is not given | `application-name` |
| `:main-window` | the class of its main window, or a window | `main-window` |
| `:icon-bar` | `NIL` for no icon; or a list of `:sprite`, `:text` and `:menu`. The menu has Info and Quit when none is given | `application-icon-bar` |
| `:purpose`, `:author`, `:version` | what the Info box shows | `application-purpose`, `application-author`, `application-version` |

A program with no icon on the icon bar ends when its last window is closed.

These generic functions may be given methods for the program's own class:

| Generic function | When it is called | The method there is |
|---|---|---|
| `started` application arguments | at the start, with the files the program was given | opens each file, or the main window |
| `new-main-window` application | when a main window is wanted | makes one of the class `:main-window` |
| `open-file` application path | for a file given at the start, or dropped on the icon or on a document | loads it in a new main window, or in the one there is while it is empty |
| `icon-bar-clicked` application button | at a click on the icon: `:select` or `:adjust` | opens the main window |
| `application-icon-bar` application | when the icon is made | returns `:icon-bar` |
| `quitting` application | before the program ends, for any reason | asks about each document not saved. `NIL` keeps the program running |

## Windows

`window` is the class of a window, and `define-window` makes a class from it.

```
(define-window NAME (SUPERCLASSES) (SLOTS)
  OPTIONS)
```

It is `defclass`, with these options besides `:documentation` and
`:default-initargs`. A FORM is evaluated when a window is made, and NAME is that
window in it. A list must be quoted, or made with a backquote.

| Option | What it gives | The generic function |
|---|---|---|
| `(:title FORM)` | the title | `window-title` |
| `(:body FORM)` | what is in the window, as [a body](#a-body) | `window-body` |
| `(:menu FORM)` | the menu, as [a menu](#a-menu) | `window-menu` |
| `(:keys FORM)` | what keys do: a list of `(KEY COMMAND)` | `window-keys` |
| `(:layout FILE ID)` | the window is the layout ID in FILE, made by !Glazier | `window-layout` |
| `(:values (ACCESSOR PART) ...)` | an accessor of what each part holds | `window-parts` |
| `(:width FORM)`, `(:tick FORM)`, `(:toolbar FORM)` ... | any other property that Declaritive gives a window | `window-options` |

Each option makes a method of the generic function beside it, and a program may
write that method itself, or give `make-instance` the same words: `:title`,
`:body`, `:menu`, `:keys`, `:layout` and `:options`. `window-keys`,
`window-options` and `window-parts` join the lists of every class the window is
made from, so each class adds its own.

| Function | What it does |
|---|---|
| `open-window` window `&key` at | shows it, made first if it was not. `:at :pointer` puts it at the pointer. Returns the window |
| `close-window` window | closes it as its close icon does: `closing` is asked first. Returns whether it closed |
| `discard-window` window | takes it off the screen for good. The object stays, and can be opened as new |
| `open-p` window | whether it is on the screen |
| `title` window | its title; `setf` changes it |
| `part` window name | its part, or its menu's item, of that name. An error when there is none |
| `parts` window | all its parts that have names |
| `remake-window` window | asks for its body and menu again, and shows them. Parts of the same name and class stay the same objects, and fields keep what they hold |
| `redraw` window | draws every view in it again |
| `focus` window | gives it the keys, with no field using them |
| `tick-every` window centiseconds | has `ticked` called so often; 0 ends it |
| `application-of` window | its application |
| `window-handle` window | its number, for the functions of the package `declaritive`; `NIL` until it is made |

A window made by `make-instance` is not on the screen. Its parts are there all the
same, and can be read and set.

### Useful properties of a window

`:width` and `:height` in OS units; `:resizable`; `:tick`, in hundredths of a
second; `:toolbar`, `:left`, `:right` and `:bottom`, each a part, for a bar or a
pane that does not scroll with the body. The
[reference of Declaritive](../../declaritive/reference/02-types-and-properties.md)
has them all. Its names are written as keywords here, as in `:label-position`.

## A body

A body is a part, written as a list:

```
(KIND NAME "words" :property value ... PART ...)
```

Everything but the kind may be left out. The name is a keyword, and one word
in a window. The words are what the user reads: a button's text, a field's label
or a group's title. A string alone is a text.

```lisp
(defvar *w* (make-instance 'window :title "Paper"
                                   :body '(:form
                                           (:input :who "Name" :value "Ada")
                                           (:select :size "Size" :options ((a4 "A4 sheet") (a5 "A5 sheet")) :value "a5")
                                           (:slider :copies "Copies" :min 1 :max 9 :value 3)
                                           (:row (:checkbox :colour "In colour" :checked t)
                                                 (:button :print "Print" :default t)))))

(value (part *w* :who))        ; => "Ada"
(value (part *w* :size))       ; => "a5"
(value (part *w* :copies))     ; => 3
(value (part *w* :colour))     ; => T
```

| Kinds that hold others | What they are |
|---|---|
| `:column` (or `:stack`), `:row` | one below another, and side by side |
| `:form` | a column with the labels in line |
| `:grid` | rows and columns: `:columns` |
| `:group`, `:card` | a box with a title |
| `:tabs`, with a `:page` for each | pages, one shown at a time: `(:tabs :which (:page :first "First" ...) ...)` |
| `:fold` | a heading that opens and shuts |
| `:split` | two parts with a bar between them to drag |
| `:toolbar`, `:properties`, `:cards`, `:gallery`, `:tile`, `:item`, `:sprite-row` | as in Declaritive |

| Kinds that hold something, or are pressed | What `value` is |
|---|---|
| `:text` (or `:label`), `:heading`, `:badge`, `:link` | the words |
| `:button`, `:icon-button`, `:image`, `:picture`, `:picture-card` | nothing |
| `:tool-button` | `T` while it is pressed in |
| `:input` (or `:field`), `:textarea`, `:colour` | a string |
| `:number-input`, `:slider`, `:progress` | a number |
| `:checkbox`, `:option`, `:switch` | `T` or `NIL` |
| `:radio-group`, `:select`, `:list-box` (or `:list`), `:table`, `:tree`, `:tiles`, `:picture-grid`, `:sections`, `:tabs` | the choice, a string; `NIL` when there is none |
| `:rich-text`, `:code` | the text |
| `:divider`, `:spacer`, `:size-grip`, `:lamp`, `:document`, `:swatches`, `:parts-bar` | as in Declaritive |
| `:canvas`, `:surface`, `:drawing`, `:view3d` | a [view](#views) with nothing drawn in it; use a class of your own |

A class that a program makes from one of these is a kind too, by its own name and
not a keyword: `(sheet :paper :width 600 :height 400)`.

A program writes `,@` in a backquoted body to put a list of parts there. A part
so made may have no name: `(:column nil ,@parts)`.

## Parts

`part` is the class of everything in a window. `control` is made from it for what
the user works or reads, `container` for what holds others, and `menu-item` for
an item of a menu.

| Accessor | What it is |
|---|---|
| `value` | what the part holds, as Lisp has it: see the table above |
| `text`, `label`, `title` | its words |
| `help` | what interactive help says of it |
| `enabled` | `NIL` shades it |
| `hidden` | `T` takes it away, with its room |
| `options` | what a list offers: strings, or lists of a value and its words |
| `rows`, `columns` | a table's or a tree's |
| `items` | the items of `:tiles`, or of a menu |
| `checked` | whether there is a tick |
| `minimum`, `maximum` | the ends of a slider or a number |
| `state` | a lamp's colour |
| `property` part name | any other property, by Declaritive's name for it as a keyword |

`setf` changes each of them, on the screen as well when the window is made.

```lisp
(setf (enabled (part *w* :print)) nil)
(enabled (part *w* :print))                                ; => NIL
(setf (options (part *w* :size)) '((a3 "A3 sheet")))
(setf (value (part *w* :size)) "a3")
(value (part *w* :size))                                   ; => "a3"
(part *w* :paper)                                          ; signals SIMPLE-ERROR
```

| Function | What it does |
|---|---|
| `part-id` part | its name, as a keyword |
| `part-window` part | the window it is in |
| `focus` part | puts the caret in it |
| `position-of` part | four values: x and y from the window's top left, width, height |
| `press` part `&optional` value | does what the user's click does, or gives it a choice or a text, and calls its methods. For a test |

## A menu

A menu is a list of items, each `(NAME "words" :property value ... ITEM ...)`. The
items inside an item are its submenu, and `:line` draws a line under the item
before. An item's `:dialogue` is a class of `dialogue`, which opens from it as a
submenu does.

```lisp
(defvar *m* (make-instance 'window :menu '((:info "Info") :line
                                           (:view "View" (:large "Large") (:small "Small" :ticked t))
                                           (:quit "Quit"))))
(text (part *m* :large))    ; => "Large"
```

`:info` and `:quit` need no method: the application shows its Info box, and
quits.

## Events

What happens in a window is a call of one of these generic functions. A program
gives them methods for its own class of window. A name is a keyword, the part's
or the item's, and a method for one of them is written with `eql`:
`(name (eql :print))`.

| Generic function | When it is called | The method there is |
|---|---|---|
| `command` window name | for a button, a link, a menu's item, a key of `window-keys`, Return in a field | gives it to the application; for `:info` and `:quit` it does them |
| `clicked` window name | for a click alone | calls `command` |
| `menu-chosen` window name | for a menu's item alone | calls `command` |
| `submitted` window name value | for Return in a field | calls `command` |
| `changed` window name value | when a control has a new value, as `value` gives it | does nothing |
| `key-pressed` window key | for a key that no field took: a character, or a keyword such as `:f3`, `:ctrl-s`, `:shift-f1`, `:left`, `:return`, `:escape`, `:page-up` | looks in `window-keys`, and gives other keys to the other programs |
| `ticked` window | when the window's `:tick` comes round | does nothing |
| `dropped` window path type | when a file is let go on the window | a document opens one of its own type |
| `text-dropped` window text | when text is let go on it | calls `pasted` |
| `pasted` window text | after `paste-text` | does nothing |
| `closing` window | before it closes: `NIL` keeps it open | a document asks about work not saved |
| `closed` window | after it has closed | a document is discarded |
| `model-changed` window name value | when a model has a new value | does nothing |
| `part-event` window name value | about a piece of a control. The name has a dot in it, as `:files.open` when a row of the tree `:files` is opened | does nothing |

A menu's item and a button of the same name do the same, by one method of
`command`. A method of `changed` for no name in particular, marked `:after`, is
the place for what follows any change.

### An event as an object

Each of those is called by a method of `handle-event` window event. A program
that wants all of an event, or to see it before anything else does, gives
`handle-event` a method for its window and one of these classes, all made from
`event`:

`click-event`, `change-event`, `submit-event`, `menu-event`, `close-event`,
`icon-bar-event`, `drop-event`, `tick-event`, `key-event`, `canvas-event`,
`pointer-event`, `resize-event`, `save-event`, `paste-event`, `model-event`,
`frame-event`, `detail-event`.

| Reader | What it is |
|---|---|
| `event-window`, `event-part` | the objects it happened to |
| `event-id`, `event-name` | the part's name, and the event's when the part has one of its own |
| `event-value`, `event-number` | its text and its number, as Declaritive gives them |
| `event-x`, `event-y` | where |

An `:around` method that does not use `call-next-method` keeps the event from
everything else:

```common-lisp
(defmethod handle-event :around ((w greeter) (e click-event))
  (if (ready-p w) (call-next-method) (say "Not yet.")))
```

### When a method fails

An error in a method ends that event, and not the program. A program started from
the desktop shows an error box with the error's words, with Continue and Quit. An
error in `draw`, `frame` or `ticked`, which would come again and again, is said
once. In !Lisp and !LispIDE the debugger opens, with the restart Leave this event.

`leave-event` does the same on purpose: nothing more is done about the event.

## Views

A view is a part whose picture the program draws. Make a class from one of these:

| Class | What it is for |
|---|---|
| `drawing` | shapes that belong to objects, and can be clicked and dragged. Antialiased, any size of text |
| `canvas` | a simple picture of lines, boxes and circles, and where it was clicked |
| `surface` | a picture that follows the pointer, and changes its size with the window |
| `scene-view` | a 3D view: see [below](#3d-views) |
| `view` | what the four are made from |

| Generic function | When it is called |
|---|---|
| `draw` view | when the view is first shown, has a new size, or `redraw` asked |
| `redraw` view | a program calls it: the view is drawn once, after the event, however often it is asked |
| `item-clicked` view object x y | in a drawing, for a click on what was drawn `:for` object; `NIL` where there is nothing |
| `item-moved` view object across down | in a drawing, when what was drawn `:for` object with `:drag t` has been dragged. The view is drawn again after it |
| `pressed` view x y button | in a canvas and a surface: `:select` or `:adjust` |
| `double-clicked` view x y button | in a surface. The method there is calls `pressed` |
| `dragged` view x y, `released` view x y | in a surface, while the button is held, and when it is let go |
| `pointer-moved` view x y | in a surface, with no button held |
| `resized` view width height | in a surface. The method there is calls `redraw` |

`view-width` and `view-height` are the view's size. Coordinates are in OS units
from its top left, and y goes down.

A quick drag may be a press and a release with no `dragged` between them, so do
in `released` what must be done at the end.

These draw, in a method of `draw`:

| Function | Drawing | Canvas and surface |
|---|---|---|
| `draw-background` colour | yes | yes |
| `draw-line` x1 y1 x2 y2 | yes | yes |
| `draw-lines` points | yes | yes |
| `draw-rectangle` x y width height | yes | yes |
| `draw-circle` x y radius | yes | yes |
| `draw-oval` x y width height | yes | a circle alone |
| `draw-polygon` points | yes | its outline alone |
| `draw-text` x y text | yes | yes, with no size or style |
| `draw-sprite` x y sprite | yes | no |

Points are a list of `(x y)`. The keywords are `:fill` and `:outline` for shapes,
`:colour` for lines and text, and `:thickness`. Text in a drawing also has
`:size`, `:bold`, `:italic` and `:anchor`, which is `:topleft`, `:centre` or
`:topright`. Everything in a drawing takes `:for` object, `:drag t`, `:help` text
and `:tags`.

A colour is a string, `"#RRGGBB"`, or what `rgb` red green blue makes from three
numbers from 0 to 255:

```lisp
(rgb 255 128 0)    ; => "#FF8000"
```

### 3D views

A `scene-view` shows a scene by the package `scene3d`, on the machine's graphics
hardware.

| Name | What it does |
|---|---|
| `build-scene` view | a generic function, called once, when the view is made: a method makes the scene |
| `frame` view seconds | a generic function, called before each picture where there is a method for the class: a method moves things |
| `tell` view words ... | sends the scene words, such as `(tell v "box 1 1 1 name brick")` |
| `ask` view words ... | the same, and returns the answer in words |
| `scene` view | the scene itself, for the functions of `scene3d` |

The words are listed in
[3D views](../../declaritive/controls/13-3d-views.md). A window made without this
package uses the functions of `scene3d` themselves:

| Function | What it does |
|---|---|
| `scene3d:open-scene` window id `&key` frames | returns the scene of the window's `view3d` control. With `:frames t`, `declaritive:poll` returns `:frame` before each picture |
| `scene3d:new-scene` | returns a scene in no window, for its rays and its files |
| `scene3d:tell` scene words ... | sends the scene words, and returns a whole number |
| `scene3d:ask` scene words ... | the same, and returns the answer in words |
| `scene3d:in-quotes` text | returns text in quotes, for a file's name or words with spaces: `(scene3d:tell s "load" (scene3d:in-quotes path))` |
| `scene3d:close-scene` scene | closes it |

```common-lisp
(defclass room (scene-view) ())

(defmethod build-scene ((r room))
  (tell r "light 2 4 3 1 1 1 camera" 3 3 5 0 0 0 40)
  (tell r "box 1 1 1 colour 0.8 0.2 0.1 name brick"))

(defmethod frame ((r room) seconds)
  (tell r "thing brick turn" (* 40 seconds) 0 1 0))
```

## Dialogue boxes

| Name | What it is |
|---|---|
| `dialogue` | the class of a box: a window that opens at the pointer and has no size to change |
| `owner` dialogue | the window it belongs to, given as `:owner`. A command the box has no method for goes to it |
| `accepted` dialogue | a generic function, called for its button `:ok` and for Return. The box closes after it |
| `cancelled` dialogue | a generic function, called for its button `:cancel` and for Escape |
| `info-box` | the box that `:info` opens |
| `say` control arguments ... | shows a message, made as `format` makes it, with OK |
| `question` text buttons ... | asks, and returns the button chosen, a string. Return presses the first |
| `refuse` control arguments ... | shows a message and leaves the event, so a box whose `accepted` calls it stays open |

## Documents

`document` is a window on something kept in a file. Give it `:file-type`, a number
(&FFF, Text, when it is not given), and `:default-name`.

| Name | What it is |
|---|---|
| `write-document` document stream | a generic function: a method writes what the document holds |
| `read-document` document stream | a generic function: a method takes it from the file's characters |
| `modified` document | says that it has changed |
| `unsaved` document | whether it has. `setf` changes it |
| `path` document | the file it is kept in, or `NIL` |
| `file-type`, `default-name` | as given |
| `document-name` document | its file's leaf name, or the name it would have |
| `load-file` document path, `save-file` document path | generic functions that read and write a file. A method for a file that is not text replaces them |
| `save-box` document | its save box |

A document has these without being asked: a title with the file's name, and a star
when there is something to save; a menu with Info, Save and Quit; F3 for the save
box and Ctrl-S to save; an icon to drag from the save box to a Filer window or to
another program; a file of its type dropped on it opened; and the question about
work not saved when it is closed, when the program is quitted and when the desktop
is shut down.

A file is written beside the old one first, and takes its place when all of it is
written. An error in `write-document` leaves the old file as it was.

## The clipboard, time and threads

| Function | What it does |
|---|---|
| `copy-text` text | puts it on the clipboard |
| `paste-text` window | asks for the clipboard's text, which `pasted` is given |
| `later` seconds function | calls the function once, after that time, in the program's loop |
| `in-loop` function | calls it in the program's loop, between two events |

A program's methods are called in one thread, the loop's. Another thread that has
worked something out shows it by `in-loop`:

```common-lisp
(sb-thread:make-thread
 (lambda ()
   (let ((answer (work-it-out)))
     (in-loop (lambda () (setf (said w) answer))))))
```

## Windows from !Glazier

A window drawn in !Glazier is given a class by `:layout`, with the names of the
parts the program uses in `:values`:

```common-lisp
(define-window card-index (document) ()
  (:layout "Layout" "index")
  (:values (name-field :name) (telephone :telephone)))
```

The file is looked for in the application's directory, with the type &A8B after
its name or without. A part that `:values` names and the layout has not is an
error when the window is made, which says which one.

A name with a capital letter in it is written `:|saveName|`.

!Glazier writes this class and the methods itself: choose *Lisp, with classes* as
the language. See [the program's files](../../declaritive/glazier/06-the-programs-files.md).

## See also

- [Limits](../appendix/limits.md): what classes cost, and what this package does
  not do
- [Lisp applications](08-lisp-applications.md): the samples made with it

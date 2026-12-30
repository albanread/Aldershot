# Declaritive windows

There are two ways to make a window in Lisp. This chapter is about the functions of
the package `declaritive`, which are Declaritive's own calls. A program of any size
is easier to write with classes, by the package `desktop`: start with
[Objects and windows](09-objects-and-windows.md).

The package `declaritive` creates a window from Lisp as a RISC OS program
does, with Declaritive's C API underneath. The window is read from its JSON,
its nodes are bound to functions, and a poll loop in Lisp passes each event to
its function. Nothing is sent over an engine link, because the window belongs
to the Lisp itself.

## A window at the REPL

The whole program can be typed at the REPL. The last form returns a thread
immediately, and the REPL continues. The loop polls in the thread, the window
is on the desktop, and later forms can reach the window from the REPL.

```lisp
(defparameter *spec*
  (concatenate 'string
    "{'type':'window','id':'hello','title':'Hello','open':false,'width':360,"
    " 'body':{'type':'form','children':[{'type':'input','id':'name','label':'Your name','value':'Ada'},"
    " {'type':'button','id':'go','text':'Greet','default':true},{'type':'button','id':'bye','text':'Close'}]}}"))

(defvar *win* nil)

(declaritive:start-task "LispHello"
  (let ((win (declaritive:window *spec*)))
    (setf *win* win)
    (declaritive:bind win "go"
                      (lambda (kind)
                        (declare (ignore kind))
                        (declaritive:set win "" "title"
                                        (format nil "Hello, ~a!" (declaritive:get win "name" "value")))
                        nil)
                      :click)
    (declaritive:bind win "bye"
                      (lambda (kind)
                        (declare (ignore kind))
                        (declaritive:close-window win)
                        t)
                      :click)
    (declaritive:open-window win)
    (declaritive:run)))
```

`declaritive:window` creates the window from its specification and returns its
handle. `declaritive:bind` passes a node's events to a function, by the node's
id and by the kind of event (`:click`, `:change`, `:submit`, `:save`, ...), or
to a string naming an event the specification names. `declaritive:open-window`
shows it. `declaritive:run` polls in the thread that calls it until a binding
returns true. Here that is the click on *Close*, which closes the window and
ends the task. It also ends at Quit. A program with unsaved work calls
`(declaritive:stay)` in what `declaritive:on` gives to `"quit"`, and the loop
continues while it asks the user. See
[Work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved).

```lisp
(declaritive:bind *win* "name"
                  (lambda (kind)
                    (format t "~a: ~a~%" kind (declaritive:event-value))
                    nil)
                  :change)
```

## The window from the REPL

The REPL's thread is not the loop's thread. The Lisp's calls into the window
wait on the one lock, and wake the loop's poll when necessary:

```lisp
(sleep 0.5)
(declaritive:get *win* "name" "value")   ; => "Ada"
(declaritive:set *win* "name" "value" "Grace")   ; => "Grace"
(declaritive:get *win* "name" "value")   ; => "Grace"
(every #'plusp (multiple-value-list (declaritive:box *win* "go")))   ; => T
```

`declaritive:get` reads a property of a node as text, and `declaritive:set`
sets one. The window itself has the id `""`. `declaritive:box` returns four
values that give the position of a node on its window: its x and y from the
top left, and its width and height. `declaritive:press` generates the event of
a click on a node as Declaritive's port sees it. It returns the kind, and the
event's fields can be read afterwards until the next event. It does not call
the binding, because the loop calls the bindings, in its own thread, for the
events the desktop sends. A click on *Greet* in the window shows the name in
the title, and a click on *Close* ends the task, because its binding returns
true.

## An event in the loop

A binding is called with the kind of its event, once the event's fields can be
read: `declaritive:event-name`, `event-id`, `event-value`, `event-window`,
`event-number`, `event-x` and `event-y`. If it returns true, `run` ends. Any
other value continues to the next event. A field with `'live':true` in the
specification sends a `:change` for each character typed into it, whose
`event-value` is the field's text.

## A save box

A window of the type `save-as` is a save box. Its event, `"save"`, is sent
when the user drags its icon to a directory viewer, and its value is the path
to write to. Setting the box's property `saved` to that path marks it as
saved.

## A program of its own

A file run with `*Lisp --load` can contain the window. `declaritive:task` runs
the loop in the thread that called it, which is the one loading the file,
until a binding returns true, and the file then ends. `examples/greet.lisp` is
the window above as such a program:

```common-lisp
(declaritive:task "LispGreet"
  (let ((win (declaritive:window (concatenate 'string "..."))))
    (declaritive:bind win "go"
                      (lambda (kind)
                        (declare (ignore kind))
                        (declaritive:set win "" "title"
                                        (format nil "Hello, ~a!" (declaritive:get win "name" "value")))
                        nil)
                      :click)
    (declaritive:bind win "bye" (lambda (kind) (declare (ignore kind)) t) :click)
    (declaritive:open-window win)
    (declaritive:run)))
```

## The rest of the package

| Name | What it does |
|---|---|
| `declaritive:start` function | calls `run` in a separate thread, and returns the thread |
| `declaritive:report` message title | shows an error box, and returns `:ok` or `:cancel` |
| `declaritive:box` win id | returns four values giving a node's position on its window: x, y, width, height |
| `declaritive:poll` | returns one event: its kind as a keyword, `:none`, or `:not-ours` |
| `declaritive:load-window` file `&optional` id | creates a window from a file of layouts (type Glazier, &A8B): the one called id, or otherwise the only or first one |
| `declaritive:model` win name | returns a model's value as text, and `setf` sets it |
| `declaritive:delete-window` win | deletes the window and its bindings |
| `declaritive:file-type` path | returns the type of a file, as `riscos:file-type` does |
| `declaritive:validate` spec | returns `T` if a window can be made from the description, and `NIL` if not. It makes nothing |
| `declaritive:update` win spec | gives the window a new description, and keeps what is unchanged |
| `declaritive:patch` win json | sets many properties at once: `"{'name':{'value':'Ada'},'go':{'enabled':false}}"` |
| `declaritive:find-window` name | returns the handle of the window whose `id` is name, or `NIL` |
| `declaritive:handles` win id | returns two values, the Wimp's window handle and icon handle for a node |

## A copy of unsaved work

A program can keep a copy of each document while it has changes that are not
saved, and offer the copies when it is next started after a fault. !LispIDE
does this. The calls are:

| Name | What it does |
|---|---|
| `declaritive:keep-start` program thing things | begins, once the program is a task. thing and things are words for the messages, such as `"file"` and `"files"` |
| `declaritive:keep-offer` | shows a window of the copies left by the last run, and returns `T` if there are any. Call it when the program is ready to open a document |
| `declaritive:keep` key name `&key` path kind head window id text | says that the document called key has changes. Its text is read from the node id of window when a copy is written, or is text when there is no window |
| `declaritive:keep-drop` key | says that the document is saved or discarded, so its copy is not needed |
| `declaritive:next-kept` | after a poll, returns a document that the user wants back, or `NIL`. It is a property list of `:key`, `:name`, `:path`, `:kind`, `:head`, `:text` and `:file` |
| `declaritive:kept-is` from key | says that the document that came back with the key from is open, under the program's own key. Its old copy is kept until then |

path is the document's file, or `""` when it has none. kind and head are the
program's own, and come back as they were given.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed

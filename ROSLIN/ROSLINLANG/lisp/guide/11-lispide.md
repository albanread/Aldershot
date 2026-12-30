# !LispIDE

!LispIDE is an editor and a Listener for Common Lisp, in windows like those of
the desktop's other applications. It uses the same Lisp as !Lisp. What it adds is
that a value is an object you can choose: click one, and its commands and its
parts are shown at the right of the window.

Your Lisp is a program of its own beside !LispIDE. If it loops or fails, the
editor goes on, and *Restart the Lisp* on the Lisp menu gives you a new one.

!LispIDE is in the Languages directory of Apps. It needs !Lisp to have been seen,
which is so on ROSLIN, as !Lisp is in the same directory.

## Starting it

Double-click !LispIDE. Its icon appears on the icon bar, and a click on that opens
its window. Drop a Lisp file on the icon or on the window to open the file. The
files that it takes have names ending in `.lisp`, `.lsp` or `.asd`.

The icon bar menu has:

| Item | What it does |
|---|---|
| `Info` | shows the version |
| `Help...` | opens its !Help |
| `New file...` | makes a file in the project |
| `Samples...` | opens the window of samples |
| `Quit` | leaves !LispIDE and ends your Lisp |

The Close icon puts the window away, and !LispIDE stays on the icon bar with
everything as you left it.

## The window

| Part | What it is |
|---|---|
| the toolbar | `Save`, `Run`, `Eval form`, `Stop`, `Samples...`, and the name of the file, with a star when it is not saved |
| the left | the Lisp files of the project. Click one to edit it |
| the middle | the file |
| the right | the value you have chosen: its commands, and under them its parts |
| the foot | the Listener, with a line to type on, and the list of problems |
| the status line | what was done last, or the arguments of the call the caret is in |

`Run application` joins the toolbar when the project is an application.

## Projects

A project is a directory of Lisp files. The first one is
`Home.projects.lisp.Scratch`, with a file `scratch.lisp`. The list at the left
shows the Lisp files in the directory and in its `src` directory.

To change project, drop one of its files on !LispIDE. The file's directory becomes
the project. When the file is in the `src` directory of an application, the
application is the project.

`New file...` asks for a name, and adds `.lisp` when the name has no ending. The new file
begins with `(in-package :cl-user)`.

You may go from one file to another without saving. Each keeps its changes, and
its star, until you save it.

## Writing Lisp

Return begins a new line, indented as Lisp is indented. *Indent the form*, on the
Structure menu, sets out a whole form again.

When the caret is in a call, the status line shows the function's arguments and
which of them you are typing.

The Structure keys go by forms and not by letters:

| Key | What it does |
|---|---|
| `F6` | selects the form round the caret. Press it again for the form round that |
| `Shift-F6` | goes over the next form |

## Running a file

Press F5. !LispIDE saves the file, compiles it and loads it into your Lisp. What
the compiler says is written under the line it is about, in red for an error and
in yellow for a warning, and in the Problems list at the foot. F8 and Shift-F8 go to the next
problem and the previous one, and a click in the list goes to one.

A file with warnings is loaded. A file with errors is not: put them right and
press F5 again.

To run one function again after changing it, put the caret anywhere in it and
press Ctrl-Return. The whole of the form that begins at the left margin is evaluated, in the
file's own package. The rest of the program goes on with the new function. This
works while the program is running, and is the usual way to change one.

Escape stops what the Lisp is doing.

## The Listener

Type a form on the line at the foot and press Return. If its brackets are not
closed yet, Return begins another line. What the form prints appears above, and
then its values, in blue. The prompt is the name of the package you are in.

```
CL-USER> (list 1 "two" :three)
(1 "two" :THREE)
```

Ctrl-P and Ctrl-N go back and on through the forms you typed before. Ctrl-L moves
the caret to the Listener from the file. When a program reads a line, you type
that line in the same place.

*Clear the Listener*, on the Lisp menu, empties it.

## Values are objects

Click a value in the Listener. It appears at the right, with a list of what can be
done to it. The list depends on what it is:

| A value | Its commands |
|---|---|
| any | `Inspect`, `Use it`, and for most `Describe` |
| a symbol | `Apropos` and, when it names a function, `Its documentation`, `Go to its definition` and `Who calls it` |
| a function | `Disassemble`, `Go to its definition`, `Who calls it` |
| an instance or a class | `Its class`, `Its methods` |
| a package | `Make it the Listener's`, `Its symbols` |
| the pathname of a Lisp file | `Open it` |
| a condition | `Its report`, `Its class` |

Under the commands are its parts: the elements of a list, the slots of an
instance, the entries of a hash table. Click a part to look inside that. `Back` and
`Forward` go between the values you have looked at.

`Use it` writes the value into the line you are typing, as a form such as
`(lispide:object 7)`. That form is the object itself and not a copy. Change a slot of it, and
the one in your program has changed.

### Commands of your own

A program can add commands for its own classes. Type this in the Listener, or put
it in a file that you load with F5:

```common-lisp
(defclass city ()
  ((name :initarg :name :reader name)
   (people :initarg :people :accessor people)))

(lispide:define-object-command "How many live there" (c city)
  (format t "~a: ~:d~%" (name c) (people c)))
```

Then evaluate `(make-instance 'city :name "York" :people 141000)` and click the
value. *How many live there* is among its commands.

The package `lispide` is in the Lisp of !LispIDE only, so keep such forms in a file
apart from the program.

## When something goes wrong

An error stops the form, and the Listener shows three things: what went wrong, the
ways on, and the calls that led there.

- Click one of the ways on, which Lisp calls restarts, to take it.
- Click a call to print its variables in the Listener. They are values like any
  others, and can be chosen.
- Press Escape to give up the form.

[The REPL](02-the-repl.md) explains restarts.

## Finding things

| Key | What it does |
|---|---|
| `F1` | describes the name at the caret, in the Listener |
| `F4` | goes to where the name is defined. When there are several places the Listener lists them, and a click goes to one |
| `Shift-F4` | lists what calls the function |
| `Ctrl-F`, `Ctrl-G` | finds text in the file, and finds it again |
| `Ctrl-J` | goes to a line |

## Applications and samples

When the project is an application, Ctrl-F5 or `Run application` saves its files,
loads all of it and starts it. One application runs at a time. While it runs, change
a function and press Ctrl-Return.
[Lisp applications](08-lisp-applications.md) says how one is made.

`Samples...` opens a window of twelve programs with their pictures. Choose one, and click
`Open` to read it or `Open and run` to run it as well. A double-click does the
second. You are given a copy of your own in `Home.Lisp`, and the same copy the next time.
[The samples](08-lisp-applications.md) are described with the applications.

## Work that is not saved

If you quit with files that are not saved, or shut the computer down, !LispIDE asks whether to
save them, to discard them or to cancel.

It also keeps a copy of each file while it has changes that are not saved. If
!LispIDE or the computer stops without warning, it offers those copies when you next start it.
Each opens in its project, and is not saved until you save it. If the file itself
has been changed since, yours opens beside it, under a name ending in
"recovered".

## All the keys

| Key | What it does |
|---|---|
| `F1` | describes the name at the caret |
| `F3` | saves the file |
| `F4`, `Shift-F4` | the name's definition, and what calls it |
| `F5` | saves, compiles and loads the file |
| `Ctrl-F5` | runs the application |
| `F6`, `Shift-F6` | selects the form round the caret, and goes over the next one |
| `F8`, `Shift-F8` | the next problem, and the previous one |
| `Ctrl-Return` | evaluates the form at the caret |
| `Escape` | stops the Lisp, or leaves the debugger |
| `Ctrl-F`, `Ctrl-G` | find, and find again |
| `Ctrl-J` | goes to a line |
| `Ctrl-L` | goes to the Listener |
| `Ctrl-Z`, `Ctrl-Y` | undo, and redo |
| `Ctrl-F2` | closes the window |
| `Ctrl-P`, `Ctrl-N` | in the Listener, the forms you typed before |

## See also

- [!Lisp](01-lisp-the-application.md): the other editor, which works like Emacs
- [Objects and windows](09-objects-and-windows.md): a desktop program made step by step, which can be followed in !LispIDE

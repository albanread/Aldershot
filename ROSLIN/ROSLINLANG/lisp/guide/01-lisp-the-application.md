# !Lisp

!Lisp is the editor and the REPL of ROSLIN's Lisp. It is Lem, an editor
written in Lisp, started with its Lisp face. The editor is above and the REPL below, and
the user's Lisp is a second SBCL that the editor communicates with through
micros.

## Starting it

Double-click !Lisp in the Filer. A moment later the window shows an
untitled buffer in Lisp mode above and the REPL below. The REPL's prompt,
`CL-USER>`, appears when the Lisp has loaded micros, which takes a second or
two. At the first start micros is compiled from its source,
which takes longer, and the modeline shows `The Lisp is starting` until it has
finished.

A file can be named on the command line, and a file with Lisp's file type
opens in !Lisp when it is double-clicked (!Boot sets the type's run action):

```
*Lisp
*Lisp myfile.lisp
```

The file opens in a tab in the editor's window, beside the untitled buffer.

## The window

The upper half is Lem's editor, with a tab for each buffer. It has Lem's usual
editing and its Lisp mode, in which paredit keeps the parentheses balanced
(typing `(` inserts `()`, and deleting one of a pair deletes both). The lower
half is the REPL, described in [the next chapter](02-the-repl.md). The status
bar below them names the current buffer.

## The keys

A shifted letter is written here as its capital. For example, `Ctrl-Shift-W`
wraps.

| Key | In the editor | In the REPL |
|---|---|---|
| `Ctrl-Return` | evaluates the form at the caret in the Lisp | Return evaluates the form typed |
| `Ctrl-R` | runs the buffer: its forms are evaluated in order, and their output appears in the REPL | |
| `Escape` | leaves the debugger, if it is open | interrupts the Lisp and opens the debugger |
| `Ctrl-Right`, `Ctrl-Left` | moves past the next form, back over the last one | the same |
| `Ctrl-Up` | marks the form at the caret | the same |
| `Ctrl-Shift-Right`, `Ctrl-Shift-Left` | slurps the next form into the list at the caret, or barfs the last one out of it | the same |
| `Ctrl-Shift-W` | wraps the form at the caret in `( )` | the same |
| `Ctrl-Shift-S` | splices: removes the parentheses round the caret | the same |
| `Ctrl-Shift-R` | raises the form at the caret to replace the list round it | the same |
| `Tab` | indents the line or the selection | the same |
| `Ctrl-E` | the editor's window | goes to the editor's window |
| `Ctrl-L` | goes to the REPL's window | the REPL's window |
| `Ctrl-K` | kills to the end of the line, as Lem does | clears the REPL's text |
| `F8`, `Shift-F8` | goes to the next or the previous note that Check found | |

Lem's own keys are also available: `Ctrl-T` for a new buffer, `Ctrl-Z` to
undo, `Ctrl-Y` to redo, `Ctrl-X`, `Ctrl-C`, `Ctrl-V`, `Ctrl-F` to find, `Ctrl-G`
to find the next, `Ctrl-J` to go to a line, `F3` to save and `Ctrl-W` to close
the buffer, as the menus show beside their items.

## The menus

| Menu | Its items |
|---|---|
| File | New buffer, New application... ([Lisp applications](08-lisp-applications.md)), Open workspace, Save, Save as..., Close buffer |
| Edit | Undo, Redo, Cut, Copy, Paste, Select all, Find, Find next, Go to line..., Comment |
| Structure | Forward form, Back a form, Select form, Wrap in ( ), Splice, Raise, Slurp, Barf, Indent |
| Eval | Run buffer, Eval form, Stop, Clear REPL |
| Run in | The REPL, A task window, GraphTask, GamePane (see [running a file](03-running-a-file.md)) |
| Application | Run, Run in REPL, Build image, Deploy to Apps, Check, for the application that contains the current file (see [Lisp applications](08-lisp-applications.md)) |
| Samples | twelve sample applications, each copied into `Home.Lisp` and opened (see [the samples](08-lisp-applications.md#the-samples)) |
| View | Editor, REPL, Choices |
| Help | About Lisp |

The toolbar has the first of each: a new buffer, save, undo, redo, Run, Eval
form, Stop and Clear REPL, and the two panes of the editor, Files and the
properties of the buffer in front.

## Where your files go

!Lisp keeps nothing in its own directory, which is read-only on an installed
system. It uses two directories in Home, and creates them when it starts if
they do not exist:

| Place | What it contains |
|---|---|
| `Home.Lisp` | the workspace. It is the working directory of the editor and of the Lisp, so a new buffer is saved there unless you choose another place, and `(load "name.lisp")` and `(open "name")` find their files there |
| `Home.Choices.Lisp` | the editor's own files: its logs and state, and `init.lisp`, which !Lisp writes at each start. Put your own settings for the editor in `user.lisp` beside it, which is loaded last, after the face, and is never written by !Lisp |

The editor's Choices (View > Choices: the text size, light or dark, and
RISC OS or Emacs keys) belong to !Lem, and are kept in
`Home.Choices.Lem.Choices` for both applications.

## When the Lisp stops

The Lisp is a separate process, and it can end, either because a form calls
`(sb-ext:exit)` or because of a fault. The editor carries on, and the REPL
reports that the Lisp has stopped. The next form you evaluate, or View > REPL,
starts a new Lisp. The form is kept while it starts and is evaluated when the
new Lisp responds. The definitions in the old Lisp are lost, so run the buffer
again. If the new Lisp cannot be started, the line under the window shows
"The Lisp did not start", the reason, and how many of the forms typed were not
evaluated.

## About and the licence

Help > About Lisp describes !Lisp and tells you that this manual is in
!ViewHelp. Its Licence button opens the licences of Lem, SBCL and the other
components of !Lisp, as a page in !Browser.

## What is in the application's directory

| File | What it is |
|---|---|
| `!RunImage` | the window: Lem's front end |
| `lem.core` | Lem's image, the editor |
| `Engine-aarch64` or `Engine-x86_64` | the launcher: starts SBCL for the editor with `lem.core`, and for the Lisp with SBCL's own core |
| `lib/sbcl/` | SBCL's runtime and its own core: the user's Lisp |
| `lisp-face/init.lisp` | the face, which makes Lem the IDE. Lem loads it at every start |
| `micros/` | micros, the protocol between an editor and a Lisp, compiled by the user's Lisp at its first start |
| `head.lisp`, `decl.lisp`, `riscos.lisp`, `swi-names.lisp`, `gamepane.lisp`, `command.lisp` | ROSLIN's entry, loaded by the user's Lisp before it answers: its packages |
| `apps.lisp`, `desktop.lisp` | loaded when they are asked for: Lisp applications, and the `desktop` package |
| `AppTemplate/`, `Samples/` | what a new application is copied from, and the twelve samples |
| `libroslin_lisp.so` | the library the entry opens: libriscos's task side and Declaritive, behind a shim |

## Two processes

The editor and the Lisp are two processes. The Lisp behind the REPL is the
user's own. It contains ROSLIN's packages but not Lem's, which shows that
nothing is evaluated in the editor's image:

```lisp
(list (and (find-package :lem) :lem) (and (find-package :roslin) :roslin))   ; => (NIL :ROSLIN)
```

Quit from the icon bar's menu closes the window and ends the Lisp.

`!Lisp` keeps a copy of each buffer that is changed and not saved. If it stops, or the machine does, it offers them when you next start it. Open puts each in a buffer, not saved, for you to look at. What you typed at the REPL is not in the copies.

## !LispIDE

!LispIDE is a second editor for the same Lisp, and needs !Lisp to have been
seen. Its project is a directory of Lisp files, `Home.projects.lisp.Scratch` at
first. The files are at the left of its window, the editor is in the middle, the
inspector is at the right, and the Listener, where you type forms, is at the
foot.

| Key | What it does |
|---|---|
| `F3` | saves the file |
| `F5` | saves, compiles and loads the file; what the compiler says is put under its line and listed at the foot |
| `Ctrl-F5` | runs the application that the project is |
| `Ctrl-Return` | evaluates the form at the caret |
| `Escape` | stops what the Lisp is doing |
| `F8`, `Shift-F8` | goes to the next or the previous problem |
| `F4` | goes to where the name at the caret is defined |
| `F1` | describes the name at the caret |

Its Samples window offers the same twelve samples. [!LispIDE](11-lispide.md)
describes all of it, and says how to add commands of your own.

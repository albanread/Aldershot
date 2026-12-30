# Common Lisp on ROSLIN

ROSLIN's Lisp is SBCL (Steel Bank Common Lisp), in Debian's build for Linux.
It is an ANSI Common Lisp that runs in the process, with no engine link and no
interpreter written for ROSLIN. Three ROSLIN packages are loaded into it when
it starts, and provide what a program has beyond the language:

| Package | What it provides |
|---|---|
| `riscos` | the SWIs, by name or by number; strings and blocks below 2 GB; VDU codes; files' types and system variables |
| `declaritive` | Declaritive windows from Lisp: a window from its JSON, bindings on its nodes, and a poll loop that leaves the REPL responsive |
| `gamepane` | !GamePane's canvas and !GraphTask's screen: frames, drawing, tiles, input |

Two smaller packages are loaded with them: `gamepad` reads
[game controllers](guide/06-the-game-pane.md), and `scene3d` draws in a window's
[3D view](guide/10-the-desktop-package.md#3d-views).
Another, `desktop`, is loaded by `(require "desktop")`. It makes applications,
windows and their parts Lisp's own objects, with methods for what the user does.

!Lisp is its editor. It is Lem's front end, with a REPL that uses this Lisp,
running as a second SBCL that the editor communicates with through micros.
[!LispIDE](guide/11-lispide.md) is another editor for the
same Lisp, with an inspector and a list of problems.

## The chapters

| Chapter | What it covers |
|---|---|
| [!Lisp](guide/01-lisp-the-application.md) | starting it, its window, its menus and keys |
| [The REPL](guide/02-the-repl.md) | the user's Lisp, a form, the debugger, the interrupt |
| [Running a file](guide/03-running-a-file.md) | in the REPL, as a command, in !GraphTask, in !GamePane, from !Code |
| [The riscos package](guide/04-the-riscos-package.md) | SWIs, blocks, errors as conditions, VDU |
| [Declaritive windows](guide/05-declaritive-windows.md) | a window from Lisp, its events, the REPL beside the loop |
| [The game pane](guide/06-the-game-pane.md) | frames and drawing in !GamePane and !GraphTask |
| [Files and path names](guide/07-files-and-path-names.md) | the file type, RISC OS names as the Lisp sees them, where things are |
| [Lisp applications](guide/08-lisp-applications.md) | an application made from !Lisp's template, run from its source and from its image |
| [Objects and windows](guide/09-objects-and-windows.md) | Lisp's classes and generic functions from the beginning, by making a desktop program |
| [The desktop package](guide/10-the-desktop-package.md) | every class and function for windows made of objects |
| [!LispIDE](guide/11-lispide.md) | the editor with an inspector: its window, its Listener, values as objects, problems, samples |
| [Limits](appendix/limits.md) | what ROSLIN's Lisp does not have, and where the language is documented |

## The language

This manual describes what is particular to ROSLIN. The language itself is
ANSI Common Lisp as SBCL implements it, and is documented in SBCL's own manual
(its extensions, the compiler, the debugger, threads, sockets and the foreign
function interface) and in the Common Lisp HyperSpec, the standard.
[Limits](appendix/limits.md) gives references to both.

## The examples

Every example in a `lisp` block is run by our own check on a Mac, in ROSLIN's
Lisp, against the Mac's own wimpd where a SWI is called. The text after `; =>`
is the value the Lisp returned, and the text after `; prints` is what it
printed. A block marked `common-lisp` is a whole program for a pane or for a
file. The check compiles it.

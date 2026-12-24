# M46 Lisp's classes for the desktop

The package `desktop` gives a Common Lisp program its application, windows, parts and events as objects of the Common Lisp Object System. It is a layer over the `declaritive` package of [M08](M08-languages.md) and so over [Declaritive](../key/K13-declaritive.md). The design, with the reasons for it, is `docs/LISP-CLOS.md`. The users' reference is chapter 10 of `ROSLINLANG/lisp`.

## 1. Purpose

A program says what is in a window as a list, and what the user's actions do as methods. A method can be changed while the program runs.

| Path | Content |
|---|---|
| `apps/lisp/lisp/desktop.lisp` | The package |
| `apps/lisp/lisp/decl.lisp` | `declaritive`, with the hooks `*quit-hook*` and `*poll-hook*` |
| `apps/lisp/lisp/lisp-clos.lisp` | The check |
| `apps/lisp/Samples/` | !Easel, !Pond, !Cardfile and !Burrow |
| `apps/glazier/Languages/lispclasses` | !Glazier's maker |

- A **part** is an object for one node of a window.
- A **view** is a part whose picture a method of `draw` makes.
- A **document** is a window on something kept in a file.

## 2. Context

```mermaid
flowchart LR
    P["the program: classes and methods"] --> D["the package desktop"]
    D -->|"a window as JSON, properties"| L["the package declaritive"]
    L --> W["Declaritive and the Wimp"]
    W -->|"events"| L
    L -->|"one event"| D
    D -->|"generic functions"| P
    D -->|"words"| V["3D views"]
```

## 3. Behaviour

1. `(require "desktop")` loads the package. The engine's provider looks beside its own files, so an application needs no copy.
2. `run-application` makes the task, calls `started`, and polls until `quit` or the last window's closing ends it.
3. An event becomes an object of its class, and is given to `handle-event` with its window. The methods there call the short generic functions, such as `command`.
4. A name is a keyword. One with capitals is kept as it is written.
5. After each event, the functions given to `in-loop` are called, and then each view that `redraw` marked is drawn once.
6. When a method is added to or removed from `draw`, `window-title`, `window-body`, `window-menu` or `window-options`, the open windows of its class are drawn or made again.
7. A file is written beside the old one and then renamed over it.

## 4. Requirements

| ID | Requirement |
|---|---|
| M46-R01 | The functions of `declaritive` shall work as they did, in a program that uses the package and in one that does not. |
| M46-R02 | A program that does not ask for the package shall not load it. |
| M46-R03 | An error in a method that an event called shall not end the program, and shall be told to the user. |
| M46-R04 | An error in `draw`, `frame` or `ticked` that comes again shall be told once. |
| M46-R05 | Where a debugger is open to the user, an error shall go to it, with a restart that leaves the event. |
| M46-R06 | A method defined while the program runs shall be used from the next event, and one that a window is made from shall be seen at once. |
| M46-R07 | When a window is made again, its fields shall keep what they hold, and parts of the same name and class shall be the same objects. |
| M46-R08 | A document with work not saved shall ask before it closes, before the program quits and before the desktop shuts down. |
| M46-R09 | A file that could not be written whole shall leave the old one as it was. |
| M46-R10 | A layout without a part that the program names shall be refused, with the part's name. |
| M46-R11 | Work done in another thread shall reach the windows between two events only. |

## 5. Tests

| Suite | What |
|---|---|
| `lisp-clos` | The package, in a program of its own on the desktop |
| `lisp-samples`, `lisp-deploy` | The samples, from source and from images |
| `tests/lispide-samples-host.sh` | R05 and R06, from !LispIDE |
| `apps/glazier/gentest.sh` | What !Glazier makes |

## 6. Limits

- One application runs in a Lisp at a time.
- A window from a layout is not made again when the file changes.
- The first call of a generic function with `:before`, `:after` or `:around` methods takes about 1.5 ms. An image keeps it ready.

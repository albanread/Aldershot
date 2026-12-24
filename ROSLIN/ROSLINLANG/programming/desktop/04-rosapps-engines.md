# ROSAPPS engines

ROSAPPS is the family of document applications that ROSLIN shares with BOX, such as `!Draft` for Markdown. Each ROSAPPS application is two programs. The **shell** owns the windows, the menus, the toolbar and every desktop protocol: saving, loading, printing, drags and the clipboard. The **engine** owns the document and draws its page. One shell program serves every ROSAPPS application, and each application has its own engine. `!GraphTask`, `!GamePane` and `!BASIC` are also built this way, with ROSLIN's own engines.

This chapter describes the split, what an engine is, and what a program in another language can do with an engine.

## The shell and the engine

```mermaid
flowchart LR
    U["User"] --> SH["Shell: !RunImage"]
    SH -->|"lines on descriptor 3"| EN["Engine"]
    EN -->|"lines on descriptor 3"| SH
    EN -->|"page pixels, descriptor 4"| SH
    SH --> W["wimpd"]
```

The shell starts the engine as a child process and gives it two descriptors:

| Descriptor | Holds |
|---|---|
| 3 | A Unix stream socket that carries lines of text both ways |
| 4 | The page buffer: shared memory in which the engine draws its page |

The shell tells the engine the page's size with a `page` line. The engine draws into the buffer and sends `damage X0 Y0 X1 Y1` for the part that changed. The shell displays it and replies `shown`. The engine draws nothing more into the page until then, so a frame is never shown half drawn. All the other lines belong to the application. The shell sends `open PATH`, `save PATH`, `key K M`, `press X Y M` and many more, and the engine sends `doc`, `title`, `modified 0` or `1`, `inspect` for the status strip, `error TEXT` and others.

An application directory of this kind contains the shell as `!RunImage`, the engine as `Engine-<processor>`, such as `Engine-aarch64`, and a text file `AppConfig`. `AppConfig` gives the shell the application's name, its icon, the file types it opens and saves, its tools, its menus and its exports, with one setting on each line. The shell builds the windows and menus from it, so an engine has no desktop code at all.

`!GraphTask`'s engine runs a program and draws its VDU codes into the page. `!GamePane`'s engine plays a game, or runs a program and draws its game pane. Those are the engines that [GraphTask](../graphtask/01-what-graphtask-is.md) and [the game pane](../gamepane/01-what-the-game-pane-is.md) describe from the program's side.

## Using an engine from a program

| Language | What it can do |
|---|---|
| Tcl | The `rosapps` package starts an application's engine with no window, loads a document into it and exports it, such as a Markdown document to HTML. It can also drive a document that a person has open |
| Common Lisp, Scheme, Smalltalk | Their front ends use the engine link, so the language runs as an engine behind the front end's window |

This Tcl script converts a Markdown document to HTML:

```tcl
package require rosapps
set d [rosapps::open Draft Home.Notes.Report/md]
rosapps::export $d html /tmp/Report.html
rosapps::close $d
```

## Writing an engine

An engine is any program that speaks the line protocol on descriptor 3 and draws its page in the buffer on descriptor 4. ROSLIN's own engines are written in C and C++, and BOX's in Rust. No language manual describes writing one, and `!Code` has no project type for one. The `AppConfig` files of BOX's applications are written by a tool from BOX's sources, whereas those of `!GraphTask`, `!GamePane` and `!BASIC` are written by hand. A program that only needs windows and controls is simpler to write with [Declaritive](02-declaritive-windows.md).

## See also

- [The life of a task](01-the-life-of-a-task.md)
- [ROSAPPS applications](../../tcl/riscos/07-rosapps.md) in the Tcl manual

# The kinds of program

Every program on ROSLIN is a Linux process. What the program does with its output, its keyboard and the desktop decides what kind of program it is, where it runs, and which parts of the system it uses. This chapter describes the five kinds, and how to choose between them.

## The five kinds

| Kind | Where it shows | Its output | Its input | Started by |
|---|---|---|---|---|
| A command-line program | A [task window](../glossary.md#t) | Text, on standard output | Lines typed in the task window | Its name at a `*` prompt, a double-click, or `!Code`'s Run |
| A GraphTask program | `!GraphTask`'s window, its own RISC OS screen | [VDU codes](../glossary.md#v): text and graphics | The keys typed in the window, on standard input | Dragging it onto `!GraphTask`, or `!Code`'s Run in GraphTask |
| A game pane program | `!GamePane`'s window, a 640 by 360 picture | Drawing calls, frame by frame | Keys and the pointer, through the drawing calls | Dragging it onto `!GamePane`, or `!Code`'s Run in GamePane |
| A desktop application | Its own windows on the desktop, and perhaps an icon on the icon bar | Whatever its windows show | Clicks, keys, menus, drags and messages, from the window manager | A double-click on its application directory |
| A service | No window: `!Services` and the Task Manager show it | A log, kept by the service manager | Network connections, on the ports it is given | The service manager, at boot or when asked |

```mermaid
flowchart TD
    Q1{"Does it need a window of its own?"}
    Q1 -->|"no"| Q2{"Should it keep running with no one watching?"}
    Q2 -->|"yes"| SV["A service"]
    Q2 -->|"no"| CL["A command-line program"]
    Q1 -->|"yes"| Q3{"Does it draw a whole screen or a game?"}
    Q3 -->|"a RISC OS screen, with VDU codes"| GT["A GraphTask program"]
    Q3 -->|"a game: frames, sprites, sound"| GP["A game pane program"]
    Q3 -->|"no: windows, icons and menus"| DA["A desktop application"]
```

### Command-line programs

A command-line program reads its arguments and standard input, does its work and prints its results. It is the simplest kind, and can be written in every language on ROSLIN. It runs in a task window, which is a terminal inside the desktop. [Command-line programs](02-command-line-programs.md) describes how.

### GraphTask programs

A GraphTask program draws in the same way as a program on a RISC OS machine, by writing VDU codes: `MODE`, colours, lines, rectangles, circles and text at the cursor. `!GraphTask` runs it and draws the codes in a window that is the program's screen. It suits demonstrations, plotting, turtle graphics and programs carried over from a RISC OS machine. [What GraphTask is](../graphtask/01-what-graphtask-is.md) describes it.

### Game pane programs

A game pane program draws a picture of 640 by 360 pixels sixty times a second, in colour numbers through a palette, with sprites, tile layers, backdrop scenes, text and two sound chips. `!GamePane` runs it. The same program also runs in `!GraphTask`, with fewer features. [What the game pane is](../gamepane/01-what-the-game-pane-is.md) describes it.

### Desktop applications

A desktop application is a Wimp [task](../glossary.md#t). It has windows, menus and perhaps an icon on the icon bar, and shares the desktop with other tasks. It is the usual kind of RISC OS program. It can be written with the window manager's calls directly, with Declaritive, which creates windows from a description, or with Tk. It is usually packed in an [application directory](../glossary.md#a). [The life of a task](../desktop/01-the-life-of-a-task.md) describes it.

### Services

A service runs in the background, with no window, under the service manager, which starts it at boot or when asked, restarts it when it fails, provides its network ports and keeps its log. It suits a web page for the local network, a fetcher of feeds or a backup. [What a service is](../services/01-what-a-service-is.md) describes it.

## Choosing a kind

| The program | Choose |
|---|---|
| Works on files or data and prints a result | A command-line program |
| Is a tool for other programs or scripts to run | A command-line program |
| Draws pictures, graphs or patterns, or comes from a RISC OS machine and uses `MODE` and `PLOT` | A GraphTask program |
| Is a game, or an animation with sprites and music | A game pane program |
| Is used with the mouse, has documents, or needs menus, dialogue boxes, drags and the icon bar | A desktop application |
| Answers other machines or programs, or works on a timer, whether or not anyone is logged in at the desktop | A service |

One program can be more than one kind. A desktop application can start a command-line program and read what it prints. A program that uses the game pane runs in GraphTask as well. A service can have a desktop application beside it that starts it and shows what it serves, as `!Livebook` does for the Livebook service.

## What each language can write

Not every language has a binding for every kind. The table gives the general picture. [Targets by language](../languages/01-targets-by-language.md) lists the chapter of each language's manual for each kind.

| Language | Command line | GraphTask | Game pane | Desktop | Service |
|---|---|---|---|---|---|
| BBC BASIC | Yes | Draws in `!BASIC`'s own window | Yes | Yes | No |
| FasterBASIC | Yes | Yes | Yes | Yes | No |
| Python 3 | Yes | Yes | Yes | Yes | Yes |
| Lua (LuaJIT) | Yes | Yes | Yes | Yes | Jobs with no ports |
| Tcl | Yes | Yes | Yes | Yes | Yes |
| C and C++ | Yes | Yes | Yes | Yes | Yes |
| Mojo | Yes | Yes | Yes | Yes | Yes, as a compiled program |
| BCPL | Yes | Yes | Yes | Yes | No |
| Modula-2 | Yes | Yes | Yes | Yes | No |
| Oberon | Yes | No | No | Yes | No |
| Pascal | Yes | Yes | No | No | No |
| Beef | Yes | No | No | Yes | No |
| Dylan | Yes | No | Yes | Yes | No |
| Forth | Yes | Yes | Yes | Yes | No |
| Common Lisp | Yes | Yes | Yes | Yes | No |
| Scheme | Yes | Yes | Yes | Yes | No |
| Smalltalk | Yes | Yes | Yes | Yes | No |
| Logo | Yes | Yes, the turtle | Yes, the turtle | Yes | No |
| Gleam | Yes | No | No | No | Yes, recommended |
| Elixir | Yes | No | No | No | Yes, recommended |
| Erlang | Yes | No | No | No | Yes |

"No" under Service means that the service manager has no command for that language and that its programs have not been tried as services. [What a service is](../services/01-what-a-service-is.md#the-languages-to-write-a-service-in) explains why Gleam and Elixir are recommended.

## See also

- [Command-line programs](02-command-line-programs.md)
- [Application directories and file types](03-applications-and-file-types.md)
- [Projects in !Code](04-projects-in-code.md)

# Application directories and file types

A program that the user starts from the desktop is usually packed in an application directory, and a document that a program reads has a file type, which tells the desktop which program opens it. This chapter describes both, and the system variables that connect them.

## Application directories

An application directory is a directory whose name starts with `!`, such as `!Hello`. The Filer shows it as a single icon, the application's own, and double-clicking it runs the application. Inside it, a few files have fixed names:

| File | Type | Purpose |
|---|---|---|
| `!Boot` | Obey, &FEB | Run when the Filer first sees the application. It sets the application's variables and loads its icons, so that its file types are known before it runs |
| `!Run` | Obey, &FEB | Run when the application is double-clicked, or when a file it owns is opened. It sets its variables, loads its icons and starts the program |
| `!Sprites` | Sprite, &FF9 | The application's icons: `!name` for the large icon and `sm!name` for the small one, where `name` is the application's name in lower case without the `!` |
| `!RunImage` | Any | The program itself, by convention. `!Run` starts it |
| `!Help` | Text | Optional. The text that Help on the Filer's menu shows |

An Obey file is a text file of `*` commands, which are obeyed in turn. Within it, `<Obey$Dir>` is the directory that contains the file, so an application does not need to know where it has been placed.

A desktop application made by `!Code`'s `c-wimp` template has this `!Boot`:

```
| !Boot for !Hello: run when the Filer first sees the application
Set Hello$Dir <Obey$Dir>
IconSprites <Hello$Dir>.!Sprites
```

and this `!Run`:

```
| !Run for !Hello: run when it is double-clicked
Set Hello$Dir <Obey$Dir>
IconSprites <Hello$Dir>.!Sprites
Run <Hello$Dir>.!RunImage
```

`Hello$Dir` is the application's directory variable. The program and other programs use `<Hello$Dir>` to find the application's files, such as `<Hello$Dir>.Templates`. `IconSprites` adds the sprites to the desktop's icons.

`WimpSlot -min 4000K` in a `!Run` file asks for memory, as on RISC OS. `!GraphTask`'s and `!GamePane`'s own `!Run` files have this line. On ROSLIN a program is a Linux process with its own memory, so most programs need no `WimpSlot` line.

The name of an application whose icons are found by name must be short, because `sm!name` is a sprite name, and a sprite name has at most 12 characters. `!Code`'s `c-wimp` template therefore accepts names of at most 9 characters.

### An application for each kind of program

| The program | Its `!Run` ends with |
|---|---|
| A desktop application | `Run <Name$Dir>.!RunImage %*0` |
| A GraphTask program | `Run <GraphTask$Dir> <Obey$Dir>/!RunImage %*0`, which runs it in `!GraphTask` |
| A game pane program | `Run <GamePane$Dir>.!RunImage <Obey$Dir>/!RunImage %*0`, which runs it in `!GamePane` |
| A BBC BASIC desktop application | `Run <BASIC$Dir>.!RunImage -run <Name$Dir>.!RunImage`, which runs the BASIC program as a task with no `!BASIC` window |

`%*0` passes on every argument that `!Run` was given, so a file dropped on the application's icon reaches the program. `!Code`'s Build for writes these `!Run` files, with Ctrl-F6 for the desktop and Shift-F6 for GraphTask or the game pane. `!GraphTask` titles a program named `!RunImage` with the name of its application, so `!Shapes.!RunImage` runs in a window titled `Shapes`.

A service is also a directory whose name starts with `!`, but it has a `!Service` file in place of `!Run`, and the Filer neither boots nor runs it. [What a service is](../services/01-what-a-service-is.md) describes it.

## File types

Every file has a file type, a number from &000 to &FFF that identifies what the file contains. The Filer shows each type with its own icon. On ROSLIN a file's type is kept in its Linux name, as a suffix of a comma and three hexadecimal digits. For example, `Squares,ffb` is a BBC BASIC program and `notes,fff` is text. A file with no suffix takes its type from the end of its name where a language defines one, so a Linux name ending in `.py` is a Python file.

| Type | Contains | Opened by |
|---|---|---|
| &FFB | A BBC BASIC program, tokenised | `!BASIC` |
| &FD1 | A BBC BASIC program as text | `!BASIC` |
| &A75 | A FasterBASIC program | `!FasterBASIC` |
| &A73 | A Python program | `!Python3`, in a task window |
| &18C | A Lua program | `!LuaJIT` |
| &A6D | A Tcl script | `!Tcl`, in a task window |
| &A6B | A Tk script | `!Tcl`'s `wish`, with no task window |
| &A6E | A Mojo program | `!Code` |
| &A76 | A BCPL program | `!BCPL` |
| &A7B | A Modula-2 program | `!Modula2` |
| &A8A | An Oberon module | `!Oberon`, in a task window |
| &A89 | A Pascal program | `!Pascal`, in a task window |
| &A8D | A Beef program | `!Beef`, in a task window |
| &A88 | A Dylan program | `!Dylan`, in a task window |
| &D22 | A Common Lisp program | `!Lisp` |
| &A72 | A Logo program | `!Logo` |
| &A74 | A Forth program | `!Forth` |
| &ED1 | A Scheme program | `!Scheme` |
| &A71 | A Smalltalk program | `!Smalltalk` |
| &A69 | A Gleam program | `!Code` |
| &A68 | An Elixir program | `!Elixir`, in a task window |
| &A8B | A layout, the windows of a program | `!Glazier` |
| &A62 | A 3D scene | `!Diorama` |
| &E1F | A Linux executable, or a bundle that `!Code` builds | Run directly. `!GraphTask` and `!GamePane` run it in their windows |
| &FE6 | A Unix executable | Run directly |
| &FF8 | A RISC OS ARM program, an Absolute | `runarm32` |
| &FEB | An Obey file of `*` commands | The command line |
| &FF9 | Sprites | `!Paint` |
| &FFF | Text | A text editor |

Each language's manual lists its own types and how its files are named.

## Run actions

The action of a double-click on a file is set by a system variable, `Alias$@RunType_XXX`, where `XXX` is the file type in hexadecimal. An application's `!Boot` sets it for the types it owns. `!Python3`'s `!Boot` contains:

```
Set Python3$Dir <Obey$Dir>
Set Alias$Python3 Run <Python3$Dir>.bin.python3 %%*0
Set Alias$@RunType_A73 TaskWindow "<Python3$Dir>.bin.python3 %%0" -name Python3
IconSprites <Python3$Dir>.!Sprites
```

The third line makes a double-click on a Python file open a task window named `Python3` and run the file in it. `%%0` is replaced by the file's name when the action runs. The second line defines the `*Python3` command, an alias.

`!LuaJIT`'s `!Boot` runs a Lua file directly, with no task window:

```
Set Alias$LuaJIT <LuaJIT$Dir>.luajit %%*0
Set Alias$@RunType_18C <LuaJIT$Dir>.luajit %%*0
Set File$Type_18C Lua
```

`File$Type_18C` gives the type its name, which the Filer shows. Holding Shift while double-clicking opens a file for editing instead of running it.

Your own program claims a type in the same way. Its `!Boot` sets `Alias$@RunType_XXX` to run its `!Run` with the file. In this `!Boot`, `XXX` stands for the three hexadecimal digits of the type that the application's documents have:

```
Set Notes$Dir <Obey$Dir>
Set File$Type_XXX Notes
Set Alias$@RunType_XXX Run <Notes$Dir>.!Run %%*0
IconSprites <Notes$Dir>.!Sprites
```

The type must be one that no other application uses. The table above and each language's manual list the types that ROSLIN's applications use. A desktop application is also told about files dropped on it, and files opened while it runs, through Wimp messages, as [The life of a task](../desktop/01-the-life-of-a-task.md#messages-and-files) describes.

## See also

- [The kinds of program](01-kinds-of-program.md)
- [Projects in !Code](04-projects-in-code.md)
- [Application directories](../glossary.md#a) and [file types](../glossary.md#f) in the glossary

# The !Smalltalk application

`!Smalltalk` is the Smalltalk language on ROSLIN's desktop. It is an application directory (a directory whose name starts with `!`, which the desktop shows as one object) that holds a Wimp front end, the Smalltalk engine for each processor, the world's sources, demonstrations and example programs. It runs in two ways: as an IDE (an integrated development environment) of Workspaces, App editors, a class Browser, an Inspector and a Transcript, or as the runner of one program.

## Starting the IDE

1. Open the directory that holds `!Smalltalk`. On a ROSLIN machine it is among the system's applications.
2. Double-click `!Smalltalk`. Its icon appears on the icon bar, and a Workspace opens with a welcome text.
3. Click the icon to open another Workspace. Press Menu on it for the other tools.

Hold Shift while `!Smalltalk` starts to use the world as shipped, without your changes, for this session (see [your world](04-your-world.md#the-world-as-shipped)).

## The icon bar menu

| Item | What it does |
|---|---|
| Info | Shows the application's name, purpose, author and version |
| Workspace | Opens a new Workspace |
| Browser | Opens a class Browser |
| Transcript | Opens the Transcript |
| Your changes | Opens the list of everything your layer changes |
| World as shipped | Sets your changes aside, as the file `Changes-old`, and restarts the engine with the world as shipped |
| App editor | Opens an [App editor](02-the-workspace.md#the-app-editor) with a small application to change |
| File in and run... | Opens a window that files in and runs each Smalltalk file you drag into it |
| Demos | Lists the programs in `!Smalltalk.Demos`. Choosing one runs it, as a double-click does |
| Examples | Lists the programs in `!Smalltalk.Examples`. Choosing one runs it |
| Benchmarks | Runs the world's seven benchmarks and shows their times in a Workspace |
| Restart | Restarts the engine. What you accepted or filed in is kept. Text in a Workspace or an App editor that is not saved is offered to you |
| Quit | Ends Smalltalk. If the text in a Workspace or an App editor is not saved, it asks first |

Dropping a file on the icon bar icon opens it in a Workspace.

## The *Smalltalk command

### *Smalltalk

```
*Smalltalk [-in wimp|graphtask|gamepane] [-class NAME] [-base] [FILE [ARGUMENT ...]]
*Smalltalk -edit FILE
*Smalltalk -app FILE
*Smalltalk
```

`*Smalltalk` is an alias that `!Smalltalk`'s `!Boot` file defines. It runs `<Smalltalk$Dir>.!RunImage` with the command's arguments. With no file, it starts the IDE. With a file, it runs that file as a program (see [running programs](05-running-programs.md)).

| Option | Meaning |
|---|---|
| `-in wimp` | Run the program as a Wimp application, whatever the file says |
| `-in graphtask` | Run the program in a `!GraphTask` window |
| `-in gamepane` | Run the program in a `!GamePane` window |
| `-class NAME` | Send `start` or `start:` to the class NAME instead of the last class that defines one |
| `-base` | Run over the world as shipped, without your changes |
| `-edit FILE` | Start the IDE with the file in a Workspace |
| `-app FILE` | Start the IDE with the file in an App editor |
| `ARGUMENT ...` | Strings passed to the program's `start:` |

The file can be given as a RISC OS file name or as a Linux path, and the front end converts it.

```
*Smalltalk Hello one two
*Smalltalk -in graphtask Rosette
*Smalltalk -edit Hello
```

## File types

A Smalltalk program is a text file of type &A71, named `Smalltlk`, or a file whose name ends `.mst` or `.st`. `!Boot` sets `File$Type_A71` to `Smalltlk` and `Alias$@RunType_A71` to `Smalltalk %*0`, so double-clicking such a file runs it with `*Smalltalk`. A program file can also be of type Text and run with `*Smalltalk`.

## When the engine stops

The IDE's engine can stop by itself, for example when endless recursion runs out of stack. The front end then restarts it and reports this in the Transcript. What you accepted or filed in is still there, because it is kept in your layer. After the third restart within a minute of the first, it stops and reports `Smalltalk's engine keeps stopping: Restart from the icon bar menu to try again.` If the IDE stops responding altogether, choose Restart.

`!Smalltalk` keeps a copy of the text in each Workspace and App editor that you have changed and not saved. If the engine or the whole program stops, or the machine does, it offers you the text when it has started again. Open puts it in a window, not saved, for you to look at. Text typed in a Browser is not in the copies, so accept it. Quit asks if there is text that is not saved, and so does the desktop when it shuts down. Cancel goes back, so that you can save it. Discard ends Smalltalk, and the copies go too. Quit does not ask about text typed in a Browser.

When the engine cannot be started at all, the front end reports `Smalltalk's engine could not be started.`

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> Restarting : the engine stops
    Restarting --> Running : restart within the limit
    Restarting --> Stopped : third restart within a minute
    Stopped --> Running : Restart from the icon bar menu
    Running --> [*] : Quit
```

## Two copies at once

Each start of `!Smalltalk` is a task with its own engine. Programs run with `*Smalltalk` each have their own engine too, so a program that fails affects nothing else. Every engine uses the same layer of your changes.

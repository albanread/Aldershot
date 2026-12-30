# The Oberon IDE

`!OberonIDE` is an editor for a program of several modules. It is written in Oberon, with the same library that your own applications use. `!Oberon` must also be present, because it contains the compiler.

![A module and its types](../pictures/ide.png)

A project is a directory that contains your modules. Drag the directory, or one of its modules, to the icon of `!OberonIDE`. Otherwise it opens the project that you used last, or the first time a first project, in `Programs` in your home.

**New project** creates another project there, either a program or an application with a window, a menu and documents. The new project runs before you have changed anything.

**Open project**, in the window's menu, lists the projects in `Programs`, and those that you opened most recently from elsewhere.

**Examples**, in the window's menu and the icon's menu, opens a copy of an [example](04-examples.md) as a project, also in `Programs`. Your changes to it are kept for the next time.

| | |
|---|---|
| Left | the modules, with their types and procedures. Click one to go to it |
| Middle | the module. Mistakes are marked as you type, and described under the line |
| Right | the module's records as a diagram, each below the record that it extends, with its fields and procedures. The record that contains the caret is orange. Click a box, or a name in it, to go there. The diagram can be dragged. Below it is the item at the caret, with its comment |
| Foot | the problems in all the modules, the program's output, and the results of Find. Click a line to go there |

| Key | |
|---|---|
| F5 | saves the modules and runs the program. The program is the current module if no other module imports it, and otherwise a module that no other imports |
| Escape | stops the program, if the caret is in the editor. If the program has the caret, use the Stop button |
| Ctrl-F9 | saves the modules and builds an application, for both kinds of computer, and opens the directory that contains it. Ctrl-F6 does the same |
| Ctrl-E | opens the program's window in `!Glazier`, if it has a [layout](../desktop/05-windows-and-programs.md). The layout is the one selected in the project, or the one that the module names. Ctrl-L does the same |
| Ctrl-Z, Ctrl-Y | undo and redo, separately for each module |
| Ctrl-X, Ctrl-C, Ctrl-V, Ctrl-A | cut, copy, paste and select all. These and Undo are in the menu under Edit |
| F3 | saves every module that has changes |
| F8, Shift-F8 | go to the next problem, and to the previous one |
| Ctrl-F | finds words, in all the project's modules or in the current one. The results are listed at the foot. Click one to go there |
| Ctrl-G | goes to the next result |
| Ctrl-J | goes to a line |
| F4 | goes to the declaration of the name at the caret, including names in the library |
| Ctrl-B | returns to where the caret was before F4, a click or a search moved it |
| Shift-F4 | lists where that name is used, excluding other items with the same name |
| F2, Ctrl-R | renames it in every module of the project that uses it. The modules must have no mistakes. If the new name would mean something else somewhere, nothing is changed and the reason is shown |

Show types, in the menu, hides and shows the diagram, which gives more room on a small screen. A `*` after a module's name in the project means that it has unsaved changes.

`!Glazier`, `!Code` or another editor can have the same files open. The IDE checks them every two seconds, and before it saves, runs or builds:

| | |
|---|---|
| Changed there, and not here | the file is read again, and the line at the foot reports this. Undo reverses the change |
| Changed in both | nothing is done until you save, run or build. You then choose to keep yours, to take the file's, or to take the file's and keep yours beside it, as `Main-mine` |
| The file is gone | the line at the foot reports this, and F3 creates it again |
| A new module | it appears in the project's list |

If the program stops with a trap, the module is shown at that line, with the reason. The trap stays in the list of problems until you change that module or run the program again.

You are asked about unsaved work when you close the window, when you quit, and when the desktop is shut down. A save writes a new file first, which then replaces the old one, so if it cannot be written the old file is unchanged.

`!Oberon`'s own editor is quicker for a single file, and it can build a plain program, which the IDE cannot yet do. The IDE has one project open at a time, and does not complete names as you type, as `!Code` does.

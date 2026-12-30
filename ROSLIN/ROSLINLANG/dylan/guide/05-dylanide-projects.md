# !DylanIDE: projects and definitions

`!DylanIDE` shows a program as its definitions: its classes, generic functions, methods and the rest. Which file each is in matters less. The files remain ordinary files, and any editor can be used alongside it.

It is itself written in Dylan, and needs `!Dylan` on the same machine.

## Projects

A project is a library, which is named by its `.lid`, or a single Dylan file. Open one in any of these ways:

- Drop it on the icon on the icon bar, or on the Projects window.
- Type its name in the Projects window and press Return.
- Double-click it in the list of the last twelve.

To begin a new project, type a name beside Name in the Projects window and click Make. It is made in `Home.projects.dylan`, with a program to begin with.

The window also lists [the samples](08-samples.md). Double-click one, or choose it and click Open example, to copy it into `Home.projects.dylan` and open it as a project of your own. If the copy is there already, it is opened as you left it.

![The Projects window](../pictures/projects.jpg)

Remove from this list, in the window's menu, removes an entry. The project itself is not affected.

## The project's window

![The project shapes, with its class shape selected](../pictures/project.jpg)

The three choices at the top set how the definitions are arranged:

| Choice | Shows |
|---|---|
| Modules | Each module's definitions by kind, and after them the libraries that are used. `dylan` is the language's own library, and can be browsed like any other |
| Files | Each file's definitions, in their order |
| Kinds | All the definitions of the project by kind |

Click a definition to see its source below. Double-click it to open it in its own window, which for a class or a generic function is its [browser](06-dylanide-browsers.md).

The narrow column beside a definition shows a mark when there is something to report about it:

| Mark | Means |
|---|---|
| `!` | Something is wrong with it, and the reason is beside it. The other definitions are not affected |
| `*` | It has been changed in its window, and not saved |
| `+` | The same, and the change is in the running program |

![The definitions by file. The last one in geometry has an error](../pictures/files.jpg)

| Key | Button | |
|---|---|---|
| F5 | Run | Runs the program in a task window |
| F9 | Read again | Reads the files again, after they were changed elsewhere |
| F2 | Errors | Lists what is wrong with the project |
| F3, Ctrl-F | | Finds a definition |
| F6 | Listener | Opens the [listener](07-dylanide-listener.md) |
| F7 | | Shows what uses the definition, and what it uses |

These work in the other windows too.

## Changing a definition

Double-click a method or a function, or choose Open definition in the menu of a browser. Its window shows its source, which you can edit.

![The method area, changed and compiled](../pictures/definition.jpg)

| Key | Button | |
|---|---|---|
| F8 | Compile | Replaces the old definition in the running program. Every later call uses the new one |
| Ctrl-S | Save | Writes it to its file. The rest of the file is not changed |

The two are deliberately separate. Try a change in the program, and save it when it is right. If it has a mistake, Compile reports where, and the program continues with the old definition.

If the file has been changed by another editor since it was read, Save does not write it, and tells you. Choose Read again in the menu.

A class can be changed in the running program too, and its slots with it, as long as there is no object of the class or of its subclasses. Everything that names the class is compiled again. The values that the listener remembers are objects as well, and Forget values, in its menu, releases them. If there are objects that cannot be released, save the class and choose Restart in the listener.

Closing a window, the project or the application with changes that are not saved asks what to do with them: Save, Discard or Cancel.

DylanIDE keeps a copy of each definition that is changed and not saved. If it stops, or the machine does, it offers them when you next start it, and each opens in its window, not saved, for you to look at. If the definition's file has been changed since, the window says so, and Save does not write over it.

## Errors

F2 compiles the whole project and lists each definition that has an error, with the reason and the line. Nothing is run.

![Two errors, one of them a name that nothing defines](../pictures/errors.jpg)

Click one to see its source, and double-click it to change it. While the window is open, the project is checked again whenever you save a definition or press F9. Send to editor sends the list to an editor that accepts it, such as `!Code`.

Unsaved changes are not checked.

## References

Save reference, in the menus, saves the name of a definition as a small file of type DylanRef. Double-click it to open the project at that definition. You can put one in a letter, or beside your notes. It records the project's present location, so it does not work after the project has been moved.

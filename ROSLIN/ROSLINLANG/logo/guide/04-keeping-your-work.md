# Keeping your work

The procedures, variables and properties that you have made are the **workspace**. It is lost when the window is closed, so `!Logo` asks first if it contains procedures that you have not saved.

**Save**, on the File menu, writes the workspace as a Logo file. The file is text, and can be read and edited in any editor. Double-click it to open it in `!Logo`, or drop it on a window.

From a program or at the `?`, `save` and `load` do the same:

```logo
? to hi
> print "hi
> end
hi defined
? save "work
? erase "hi
? hi
I don't know how  to hi
? load "work
? hi
hi
```

`load` runs the file as if it had been typed, so a file can also contain instructions to run as it is loaded.

## The editor

`edit "hi` opens a procedure in the editor, which fills the window. Edit it and press Ctrl-F2 to define it, or Escape to leave it unchanged. `edit [hi lo]` opens several procedures, and `edall` opens everything. `(edit)` opens the last text again.

**Edit all in !Code**, on the Workspace menu, opens the whole workspace in `!Code`. Each time you save there, the procedures are defined in Logo.

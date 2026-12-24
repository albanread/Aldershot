# Limits, and editors' task windows

## What the Task window does not do yet

The Task window's design describes a little more than has been built. These parts are not available yet:

- **The kinds of a command's words.** The list offers commands, files, folders and variables. It does not yet know that the second word of `*SetType` is a file type, or that `*Filer_Run` expects an application. The help line does not mark the word you are typing, and F1 does not open a command's page.
- **The nearest name.** A mistyped command fails with `File 'NAME' not found`, and the window does not yet suggest the command you may have meant.
- **Folding a block**, and saving or stopping one block from its own menu. **Session**, **Copy output** copies one block's output; **File**, **Save** saves the whole window.

## `*TaskWindow`

`*TaskWindow` also opens a Task window. If you give it a command, that command becomes its first block:

```
TaskWindow "Cat"
TaskWindow "Python3" -name Python -quit
```

`-name` names the window and its task, which the Task Manager then shows. With `-quit` the window closes when the command ends; without it the window stays open at its prompt. Each of these windows is a separate task.

## Editors' task windows

`!Edit` and `!StrongED` have their own task windows, which show the text in the editor's own window and work as they always have. While one of these editors is running, `*TaskWindow` passes its command to that editor, as on RISC OS.

## Opening a Task window with a command in it

`!TaskWin`'s `!Run` takes a command, which becomes the first block of the new window:

```
Run <TaskWin$Dir>.!Run Cat
```

## Files

| File | Contents |
|---|---|
| `Choices.TaskWindow.History` | The last 1,000 lines entered, for Up and Ctrl-R. Only you can read it |
| `!TaskWin`, in the `Tools` folder of `Apps` | The application |

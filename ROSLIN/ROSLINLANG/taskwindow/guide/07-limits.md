# Editors' task windows, and the Obey editor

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

## The Obey editor

An Obey file is a file of `*` commands. Hold Shift and double-click one in the filer to open it in the Task window's Obey editor. A plain double-click still obeys it.

| To | Do this |
|---|---|
| Run the whole file | Press F5. The file is saved, and obeyed in a Task window beside the editor. If a line fails, the editor marks it |
| Run the line at the caret, or the selected lines | Press Shift-F5 |
| Obey one line at a time | Press F6. The line's output is shown under it, and the caret moves on. **Step from the top** in the menu starts again |
| Read about a command | Press F1 with the caret in it |
| Start a new file | Choose **File**, **New** |

[!TaskWin's help page](../../rosapps/apps/taskwin.md#obey-files) describes the rest.

## Files

| File | Contents |
|---|---|
| `Choices.TaskWindow.History` | The last 1,000 lines entered, for Up and Ctrl-R. Only you can read it |
| `!TaskWin`, in the `Tools` folder of `Apps` | The application |

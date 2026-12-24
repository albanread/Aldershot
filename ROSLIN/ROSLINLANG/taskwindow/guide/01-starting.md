# Starting

## Opening a Task window

There are four ways to open a Task window. Each opens a new window, with its own command line.

| Way | What to do |
|---|---|
| The keyboard | Press Ctrl-F12, anywhere in the desktop |
| The Task Manager | Click MENU on the Task Manager's icon, at the right of the icon bar, and choose **New task window** |
| The application | Double-click `!TaskWin` in the `Tools` folder of `Apps` |
| Another window | Choose **New** from the menu of `!TaskWin`'s icon on the icon bar |

The window opens with the line `Starting the command line...` at its foot. A moment later a `*` appears at the top. This is the prompt, and it means the window is ready for a command. The line at the foot now shows the current directory, which is the folder that commands work in unless you name another. The window's title shows it as well.

## Your first commands

Type each of these at the prompt and press Return. You do not need to type the `*`, because the window adds one before every line.

```
Cat
```

`*Cat` prints the catalogue of the current directory, which lists the files and folders in it. The line `*Cat` stays in the window, in bold, with the catalogue under it, and `ok` appears at the right of the line. That line and the output below it make up one block.

```
Help Copy
```

`*Help` prints a command's help, which gives its syntax and describes what it does. Its block appears below the first.

```
Copi
```

There is no command called `Copi`, so this block prints an error, `File 'Copi' not found`, and the right of its line says `failed` in red. Nothing else has changed, and the prompt is ready again below it.

## Closing it

Close the window with its close icon. If a command is still running, the window asks first, because closing it stops the command. At the prompt it closes immediately and its contents are lost, so use **File**, **Save** first if you want to keep them ([Menus and keys](05-menus-and-keys.md)).

Typing `Quit` or `Exit` at the prompt ends the command line but leaves the window open, with the message `The session has ended. Press Return to start another.` Return starts a new command line in the same window, below the existing text.

## Next

[The window](02-the-window.md) describes what you see. [Worked examples](06-worked-examples.md) has more exercises.

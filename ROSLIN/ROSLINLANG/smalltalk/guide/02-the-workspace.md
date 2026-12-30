# The Workspace, the Transcript and the Inspector

A Workspace is a window of Smalltalk text that you run a piece at a time. It is the place to try expressions, test classes and write programs. An App editor is a window for one application's file. The Transcript shows what the system and your code write. An Inspector shows the contents of an object.

## The Workspace

### Running code

Place the caret on a line, or select some text, and then:

| Key | Menu item | What it does |
|---|---|---|
| Ctrl-D | Do it | Runs the line, or the selection |
| Ctrl-P | Print it | Runs it and inserts the printed form of its value after it |
| Ctrl-G | Inspect it | Runs it and opens an Inspector on its value |
| | File it in | Runs the whole text as a file, compiling its classes and methods into the system |

```smalltalk
3 + 4.
(1 to: 10) inject: 0 into: [ :a :b | a + b ].
100 factorial printString size.
Transcript showCr: 'Hello from Smalltalk'.
```

Print it on the first line inserts ` 7`, and on the third line ` 158`. When several statements are selected they are all run, and Print it shows the value of the last.

An error in the code you run is shown in the Transcript as `Error: ` and its text, followed by the place where it happened. Text that does not compile is not run, and the Transcript shows the compiler's message with its line and column.

### Workspace variables

A Workspace keeps the variables you assign without declaring them. Run `x := 3 @ 4.` on one line and `x + 1` on another, and the second line sees `x`. Each Workspace has its own variables, and they last as long as the Workspace. A name must start with a lower-case letter to be kept in this way. A name starting with a capital letter that you assign at the top level becomes a global of the whole system.

A text that starts with a declaration, `| a b |`, declares its own temporaries instead, which last for that one run.

### The menu

| Item | What it does |
|---|---|
| Do it ^D, Print it ^P, Inspect it ^G | The same as the keys |
| File it in | Runs the whole text as a file of class definitions and statements |
| Run as an application | Saves the Workspace's file and runs it as a Wimp application |
| Run in GraphTask | Saves the file and runs it in a `!GraphTask` window |
| Run in GamePane | Saves the file and runs it in a `!GamePane` window |
| Save as | Saves the text as a Text file |
| Browser | Opens a Browser |
| New workspace | Opens an empty Workspace |
| Clear | Empties the Workspace |

If another program has changed the Workspace's file since it was read or saved here, Save as asks what to do. Keep mine writes your text, Take the file's discards your text, and Keep both saves your text beside the file, with `-mine` after its name. If you had not changed the text, the file's text is loaded without asking. File it in also asks before it writes the file.

The three Run items run the program in a separate task, as `*Smalltalk -in` does. The Workspace must have a file, so use Save as first. Otherwise the Workspace reports `Save the workspace first (Save as): a program is run from its file.`

### File it in

File it in compiles the whole text. Its classes and methods are compiled into the running system, and its top-level statements are run. What it does with the text depends on whether the Workspace has a file:

- A Workspace with no file: the classes and methods are kept in your layer, as your changes to the world, and the Transcript shows `Filed in.`
- A Workspace that shows a program's file: the text is saved to the file first, and its classes belong to the file. The Browser shows them as a package named after the file, and what you accept in them is written back into the file. They are not kept in your layer, so when Smalltalk starts again they are absent until you file the file in again.

Statements filed in are run but not kept.

### Files

Drop a text file on an empty Workspace to load it. If the Workspace already contains text, the file is inserted at the caret. `*Smalltalk -edit FILE` opens the IDE with the file in a Workspace. Save as saves the Workspace's text.

When the Browser writes a method into a file that a Workspace shows, the Workspace shows the new text unless it has its own changes. In that case it keeps them, and the Transcript reports this.

### Keys in a code pane

The same keys work in every code pane: the Workspace, the App editor, the Browser's source, the Transcript and the version windows.

| Keys | Action |
|---|---|
| Arrows | Move the caret |
| Shift-Left, Shift-Right | Extend the selection by a character |
| Ctrl-Left, Ctrl-Right | The start and end of the line |
| Home, Copy (End) | The start and end of the line |
| Ctrl-Up, Ctrl-Down | The start and end of the text |
| Page Up, Page Down | A page up or down |
| Ctrl-C, Ctrl-X, Ctrl-V | Copy, cut and paste, through the clipboard |
| Ctrl-Z, Ctrl-Y | Undo and redo |
| Ctrl-A | Select all |
| Return | A new line, indented like the line before it |
| Tab | Four spaces |
| Backspace, Delete | Delete the character before the caret, or the one after it |
| Escape | Interrupt the running code, which ends with the error `Interrupted (Escape)` |

Double-clicking selects a word. Dragging with the pointer selects text, and the scroll wheel scrolls.

## The App editor

An App editor is a window for one application's file. Open it with App editor on the icon bar menu, or start the IDE with `*Smalltalk -app FILE`. A new one contains a small application, a window with a button, for you to change. A file dragged into the window replaces its text.

| Button | What it does |
|---|---|
| File in | Compiles the whole text into the system. If the text has a file, it is saved to it and its classes belong to the file |
| Run | Files the text in, then runs the file in a task of its own, in the place that its `Run in:` comment states (see [where a program runs](05-running-programs.md#where-a-program-runs)) |
| Save | Saves the text to its file. If it has none, a save box opens |

The line beside the buttons says what happened. When the text does not compile, the line gives the compiler's message and the number of the line, and the caret is put at the error. An application is run from its file, so save it before you run it. Otherwise the App editor reports `Save it first: an application is run from its file.`

The window's menu has the same three items, and Ctrl-S also saves. Run as an application, Run in GraphTask and Run in GamePane run the file in the place you choose. Save as gives the text a new file, and New workspace and Browser open those windows.

File in and run... on the icon bar menu opens an App editor that has no text. Each Smalltalk file dragged into it is filed in and run at once.

## The Transcript

The Transcript is a read-only code pane that shows what is sent to `Transcript`, and the IDE's own messages: errors, notices, and what happened to your changes as the engine started. It opens automatically the first time there is something to show. Its menu has one item, Clear.

```smalltalk
Transcript show: 'Total: '; show: 42 printString; cr.
Transcript showCr: 'done'.
```

## The Inspector

Inspect it opens an Inspector on a value. Its title is `Inspecting` followed by the object's class. The list on the left holds `self`, each named instance variable, and the first 200 elements of a collection. Choosing one shows its value on the right. Double-click a field, or choose Inspect it from the menu, to inspect that field's value. Again shows the object's current values.

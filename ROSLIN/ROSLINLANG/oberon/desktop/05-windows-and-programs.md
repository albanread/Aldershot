# Windows and programs

This chapter describes what `Wimp` provides besides its [controls](04-controls.md).

## What a window replaces

None of these is required, except `Read` and `Write` in a `Document`. Each must have the parameters shown, and is called by `Wimp`:

```
PROCEDURE (w: Main) Build;
PROCEDURE (w: Main) Menu (m: Wimp.Menu);
PROCEDURE (w: Main) Do (IN command: ARRAY OF CHAR);
PROCEDURE (w: Main) Edited (g: Wimp.Gadget);
PROCEDURE (w: Main) Activated (g: Wimp.Gadget);
PROCEDURE (w: Main) Opened (g: Wimp.Tree);
PROCEDURE (w: Main) Update;
PROCEDURE (w: Main) Key (key: INTEGER; VAR used: BOOLEAN);
PROCEDURE (w: Main) Tick;
PROCEDURE (w: Main) Dropped (IN path: ARRAY OF CHAR; type: INTEGER);
PROCEDURE (w: Main) Closing (VAR ok: BOOLEAN);
PROCEDURE (w: Main) Closed;
PROCEDURE (w: Main) Clicked (g: Wimp.Drawing; IN name: ARRAY OF CHAR);
PROCEDURE (w: Main) Moved (g: Wimp.Drawing; IN name: ARRAY OF CHAR; dx, dy: INTEGER);
PROCEDURE (p: Page) Read (VAR r: Files.Rider; OUT ok: BOOLEAN);
PROCEDURE (p: Page) Write (VAR r: Files.Rider);
```

| | Is called |
|---|---|
| `Build` | once, before the window is shown |
| `Menu(m)` | once, for its menu |
| `Do(command)` | for a button, a menu entry or a key |
| `Edited(g)` | when the user has changed the control g |
| `Activated(g)` | for a double click on a row of g, or Return in a field |
| `Opened(g)` | when the user has shown or hidden what is in a row of the tree g |
| `Update` | after each of these, and after anything else that happens in the window |
| `Key(key, used)` | for a key that has no command. Set `used` to `TRUE`, or the key is passed to other programs |
| `Tick` | when the time set by `SetTick` has passed |
| `Dropped(path, type)` | when a file that is not the program's own was dropped on it |
| `Closing(ok)` | when the user closes it. It stays open if you set `ok` to `FALSE` |
| `Closed` | when it has closed |
| `Clicked(g, name)`, `Moved(g, name, dx, dy)` | in a [Drawing](03-drawing.md) |
| `Picked(g, name, button)`, `Shifted(g, name, before)`, `Carried(g, name, x, y, window)` | when a [tile](04-controls.md) was clicked or dragged |
| `Read(r, ok)`, `Write(r)` | for a [document](02-documents.md) |

`Wimp.Gadget` is any control. In `Edited`, `IF g = w.name THEN` identifies the control.

`Edited` reports what the user does. It is not called when the program sets a control, except for a Text's `Press`, which acts as if the user had pressed a key.

## What a program calls

| A window's | |
|---|---|
| `Open` | opens it, or brings it to the front, with the caret |
| `Close` | closes it, as its close icon does |
| `IsOpen()` | |
| `SetTitle(title)` | a document's title is its file's name |
| `Enable(command, on)` | `FALSE` shades each button and menu entry that sends the command, and disables its key |
| `Mark(command, on)` | shows a tick beside its menu entry |
| `ShowPane(which, on)` | whether `"leftpane"`, `"rightpane"`, `"foot"` or a [Part](04-controls.md#where-they-go) of a Split is shown |
| `SetTick(time)` | in hundredths of a second, or 0 for none |
| `Refresh` | calls `Update`, when what it shows was changed by another window |
| `Changed`, `IsChanged()`, `Save`, `GetPath(path)` | for documents only |

| | |
|---|---|
| `Wimp.Report(message)` | shows a box with a message |
| `Wimp.Ask(question)` | shows a box with OK and Cancel, and returns `TRUE` for OK |
| `Wimp.PutChoice(name, value)`, `Wimp.GetChoice(name, value)` | save and recall a setting for the next time. If it was never saved, `value` is unchanged |
| `Wimp.GiveFile(path, type, x, y, window)` | drops a file on a window, as the Filer does |
| `Wimp.Watch(p, w)` | for [another program](../library/06-programs-and-json.md) that is running |

## The applications of the computer

`Apps` lists them, as the Filer shows them.

| | |
|---|---|
| `Apps.List(text)` | all of them, by name. Each has `path`, `name`, `folder`, `words` for what it does, `picture` for its sprite, and `next`. `text` is another text when something has changed |
| `Apps.Folders()` | the folders, separated by `\|`, as in `"Office\|Media"` |
| `Apps.Start(a, error)` | starts one, as double-clicking on it does |
| `Apps.Used()`, `Apps.Forget` | the directories of those that the user started most recently, one to a line |

`IconAtLeft`, called before `Run`, places your application's icon at the left of the icon bar, with the discs. `IconNamed` shows its name under the icon, and `IconHelp(text)` sets what !Help shows for it (its name, if not given). `Told(action)` is called with a desktop message that `Wimp` does not use.

!Launch is built with these.

## Work in a window that is no document

A window may hold work that is not a single file, as an editor of many files does. If it replaces these, the user is asked about its unsaved work too.

| | |
|---|---|
| `Unsaved (): INTEGER` | returns the number of unsaved items in it |
| `GetUnsaved (OUT name: ARRAY OF CHAR)` | the name of the first |
| `SaveUnsaved (OUT ok: BOOLEAN)` | saves the first. Set `ok` to `FALSE` if it cannot be saved |
| `Keep (VAR kept: ARRAY OF CHAR)` | the program is ending with a trap. Write the work to other files, and add their names to `kept` |

A window that opens because of a user action receives the caret, in its first field or text or, if it has neither, for the keys of its menu. A window that is not a document and has nothing to type in leaves the caret in another window of your program. In `Tick` and in a `Watcher`'s `Ready` the user has done nothing, and may be typing elsewhere, so a window opened there does not take the caret. If it should, call `Focus` on one of its fields after `Open`.

A closed window keeps its contents for the next `Open`. `Discard` is for a window that will not be needed again.

## Menus and keys

| | |
|---|---|
| `m.Item(text, command)` | |
| `m.Line` | a line after the previous item |
| `m.Sub(text)` | the items up to `m.End` form a submenu |

If the text ends with a key, as `"Delete ^K"` does, that key sends the command. `^` is Ctrl and `⇧` is Shift, as in `F4`, `^F4`, `⇧F4`, `^K`. Do not use `^H`, `^I`, `^J` or `^M`, which are Delete, Tab and Return on some keyboards.

A document's menu has Info and Save `F3` before the program's own items, and Close `^F2` after them, so do not add those. Any other window's menu has only the program's items. `info`, `save`, `close` and `quit` are `Wimp`'s own commands. A button may send them, and `Do` is not called.

## The program

The program extends `Wimp.Application`, and can replace these:

| | |
|---|---|
| `NewDocument (): Wimp.Document` | returns a new document, for a program that has documents |
| `Start` | the program was started without a file |
| `Opening (IN path: ARRAY OF CHAR; VAR done: BOOLEAN)` | a file was opened. Set `done` to `TRUE` if you have dealt with it |
| `Menu (m: Wimp.Menu)`, `Do (IN command: ARRAY OF CHAR)` | more items for the icon's menu |
| `Clicked` | the icon was clicked |

| It calls | |
|---|---|
| `Run(name, purpose, type)` | once. `type` is 0 if it has no files |
| `OpenFile(name)` | opens a file in a new window |
| `Quit` | asks about unsaved work, and ends |

## A window from a layout

A window can also be designed in `!Glazier`, by dragging its controls, and kept in a file beside the module. Ctrl-L in either editor opens it, or starts `!Glazier` if there is none yet. Clicking on its icon then creates one, to be saved beside the module. `Build` then loads it, and finds its controls by their names in the layout:

```
PROCEDURE (w: Main) Build;
BEGIN
  w.Layout("<Expenses$Dir>.Layout", "expenses");
  w.cost := w.FindField("cost"); w.table := w.FindTable("spent", "what|cost")
END Build;
```

There are `FindLabel`, `FindField`, `FindOption`, `FindChoice`, `FindSlider`, `FindTable`, `FindTree`, `FindTiles`, `FindText`, `FindDrawing` and `FindView`. A control that is not in the layout, or is of another kind there, stops the program with a message that names it.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows that are drawn instead of typed

# Menus, save boxes and files

An application has a menu, an icon on the icon bar, files that are saved by dragging them, and work that must not be lost when the desktop is shut down. Declaritive handles the Wimp's part of each.

## Menus

A window's `menu` is the list that the Menu button opens over it. Each entry is one of:

- an object, with the keys below
- a string, which is both the id and the text
- `"-"`, a dotted line under the preceding entry

| Key | Meaning |
|---|---|
| `id` | the item's name |
| `text` | the text it shows |
| `event` | the event's name. Without one it is the `id` |
| `checked` | a tick beside it |
| `enabled` | `false` shades it |
| `items` | a submenu |
| `dialog` | the id of another of the program's windows, which opens as the submenu, such as a save box or an information box |

A key that does the same thing is shown in the item's text after some spaces, as `Save    F3`. The program handles the key itself, as shown below.

Choosing an item sends a **menu** event. An item and a button that do the same thing have separate ids and the same `event`, so that one handler serves both. An item whose id is `quit` sends a **quit** event.

Set changes an item as it does a node, using the item's id: `win.set("grid", "checked", "1")`. A choice made with ADJUST leaves the menu open, as everywhere in RISC OS.

## The icon bar

`iconbar` gives the program an icon: `{ "sprite": "!edit", "text": "Notes", "event": "open", "menu": [...] }`. With `"side": "left"` the icon is at the left end, with the discs. A click sends an **iconbar** event.

A program with an icon continues to run when its windows are closed, until Quit is chosen. A program without one ends when its last window is closed.

## A program that saves

This is a small text editor. It has a menu, a save box, the icon bar and the F3 key, and it accepts files that are dropped on it.

```python program jotter
import os
import declaritive as ui

app = ui.App("Jotter")
win = app.window("""
{ 'type': 'window', 'id': 'main', 'title': 'Jotter', 'width': 700, 'height': 400, 'keys': true, 'scrollbar': false,
  'iconbar': { 'sprite': '!edit', 'event': 'show', 'menu': [ { 'id': 'quit', 'text': 'Quit' } ] },
  'menu': [ { 'id': 'saving', 'text': 'Save    F3', 'dialog': 'saveas' },
            { 'id': 'clear', 'text': 'Clear' } ],
  'body': { 'type': 'rich-text', 'id': 'doc', 'event': 'typed', 'grow': 1, 'width': 400 } }
""")
box = app.window("{ 'type': 'save-as', 'id': 'saveas', 'filetype': 'fff', 'name': 'Jottings' }")


def unsaved(yes):
    win.set("", "title", "Jotter *" if yes else "Jotter")


@app.on("typed")
def typed(event):
    unsaved(True)


@app.on("clear")
def clear(event):
    win["doc"] = ""


@app.on("show")
def show(event):
    win.open()


@app.on("key")
def key(event):
    if event.number == 0x183:           # F3
        box.open(at_pointer=True)


@app.on("save")
def save(event):
    with open(event.value, "w", encoding="utf-8") as f:
        f.write(win["doc"])
    box.set("", "saved", event.value)
    unsaved(False)


@app.on("drop")
def drop(event):
    if event.number == 0xFFF and os.path.exists(event.value):
        with open(event.value, encoding="utf-8") as f:
            win["doc"] = f.read()
        unsaved(False)


app.run()
```

### The save box

`save-as` is a separate window. It is the save box that the Style Guide describes, with the file's icon, its name, Cancel and OK. It opens from the menu item whose `dialog` is its id, or with Open at the pointer.

| Property | Meaning |
|---|---|
| `id` | its name (`saveas`) |
| `title` | `Save as` by default |
| `filetype` | the file type in hex, which also selects the icon (`fff`) |
| `name` | the initial name (`Untitled`) |
| `event` | the name of its event (`save`) |
| `width` | the name field's width (400) |

When the user drags the icon to a directory or to another application, or presses Return on a full name, the program receives a **save** event with the pathname. It writes the file there, and then sets the box's `saved` to the pathname. Declaritive completes the exchange with the other application and closes the box. Do not set `saved` if the file could not be written.

The name is the node `saveas/name`. Set its `value` before the box opens to offer the file's own name.

### Files dropped on a window

A file dropped on the window sends a **drop** event, with the pathname as the value and the file type as the number. If it was dropped on a control that has an `event`, the event has that name.

## Work that is not saved

A program states how many unsaved documents it has with the window's `unsaved`: `win.set("", "unsaved", 1)`. Get returns the number. While it is more than 0 the program receives a **quit** event whenever it is asked to quit, and may refuse.

A program can be asked in four ways. The event's id and number show which:

| `id` | `number` | Who asks |
|---|---|---|
| `quit` | 0 | the program's own menu, by an item whose id is `quit` |
| `prequit` | 1 | the desktop, which is shutting down |
| `prequit` | 0 | the Task Manager, for this program alone |
| nothing | 0 | nobody. The desktop has told the program to end, and it does |

Without a handler the program ends in every case. With one, the handler calls `app.stay()` to keep the program running, opens a box that asks the user, and returns. The box's buttons then decide what happens:

```python program keeper
import declaritive as ui

app = ui.App("Keeper")
win = app.window("""
{ 'type': 'window', 'id': 'main', 'title': 'Keeper', 'width': 600, 'height': 300, 'scrollbar': false,
  'menu': [ { 'id': 'quit', 'text': 'Quit' } ],
  'body': { 'type': 'rich-text', 'id': 'doc', 'event': 'typed', 'grow': 1, 'width': 400 } }
""")
box = app.window("""
{ 'type': 'window', 'id': 'ask', 'title': 'Message from Keeper', 'open': false, 'resizable': false,
  'body': { 'type': 'stack', 'gap': 16, 'children': [
    { 'type': 'text', 'text': 'Your text has not been saved.' },
    { 'type': 'row', 'align': 'end', 'children': [
      { 'type': 'button', 'id': 'discard', 'text': 'Discard', 'event': 'discard' },
      { 'type': 'button', 'id': 'cancel', 'text': 'Cancel', 'event': 'cancel', 'default': true } ] } ] } }
""")
shutdown = False


@app.on("typed")
def typed(event):
    win.set("", "unsaved", 1)


@app.on("quit")
def leaving(event):
    global shutdown
    if win.number("", "unsaved"):
        shutdown = event.id == "prequit" and event.number == 1
        app.stay()
        box.open()


@app.on("cancel")
def cancel(event):
    box.close()
    win.set("", "unsaved", -1)


@app.on("discard")
def discard(event):
    box.close()
    win.set("", "unsaved", 0)
    if not shutdown:
        app.quit()


app.run()
```

![The question, over the window with the text](../pictures/keeper.png)

A shutdown waits for the program's answer, which is given with the same property:

| Set `unsaved` to | When |
|---|---|
| `0` | everything is saved or discarded. The shutdown continues |
| `agree` | the program allows the shutdown to continue as things are |
| `-1` | the user chose Cancel. The shutdown is abandoned, and `unsaved` keeps its previous number |

Other programs are asked too, and any of them may refuse. A program therefore does not end itself during a shutdown. After `0` or `agree` it continues to run until the desktop tells it to end, which is the quit with no id. In the other two cases no other program is asked, and the program calls `app.quit()`.

A handler that saves the work immediately, without asking, sets `unsaved` to `0` and does not call `app.stay()`. The program then ends when it should.

`app.stay()` also works in the handler of a **close**, where closing the last window would end the program.

[The calls in each language](../reference/01-the-calls-in-each-language.md#keeping-the-program-from-a-quit) gives the name of `stay` in the other languages. `!Glazier` gives a program a handler for Quit [when the menu's item asks for one](../glazier/06-the-programs-files.md#quit).

## The clipboard

Fields and rich text already respond to the clipboard keys. A program places its own text on the clipboard by setting the window's `clipboard`. It requests the clipboard's text by setting the window's `paste`, and the text arrives as a **paste** event.

Text can also be dragged in, for example a tile from !Clipboard. Over a field, a rich text or a source text it goes in where it is let go, and the program receives the same change event as for typing. Over any other part of the window the program receives a **drop** event with the data itself as the value.

## Windows in files

An application keeps its windows in a file beside its program, such as `<MyApp$Dir>.Layout`. The file's type is Glazier, &A8B. This is the file that `!Glazier` creates, and it can also be read and edited in a text editor. It contains one window, or several:

```json
{ "windows": [ { "type": "window", "id": "main", "title": "Jotter", "body": { "type": "rich-text", "id": "doc" } },
               { "type": "save-as", "id": "saveas", "name": "Jottings" } ] }
```

The program loads each window by its id, or the first window if no id is given:

```python more
win = app.load("<Jotter$Dir>.Layout", "main")
box = app.load("<Jotter$Dir>.Layout", "saveas")
```

The file is in UTF-8. A key called `editor` holds `!Glazier`'s own notes, and Declaritive ignores it.

With its windows in a file, a program can be given different wording, or a different arrangement, without any change to the program. The ids are the agreement between the two, and the program works as long as the nodes it names are present.

## See also

- [The program's files](../glazier/06-the-programs-files.md), for the code that `!Glazier` makes from such a file
- [Declaritive windows](../../programming/desktop/02-declaritive-windows.md), in the book of desktop programming

# Events

A program that uses Declaritive does not see the Wimp's events. Instead it sees events of its own, such as a button pressed, a choice changed or a file saved. Each has a name, and a program responds to it by name.

## What an event holds

| Part | Meaning |
|---|---|
| kind | what sort of thing happened, from the table below |
| name | the node's `event`, or the kind when it has none |
| id | the id of the node (or the menu item) |
| value | text, such as the new value, the row's id or the pathname |
| number | an accompanying number, such as a row's position |
| window | which of the program's windows it was in |
| x, y | a position, for an event that has one |
| linked | true if a link caused it and not the user. See [Links and models](05-links-and-models.md) |
| part | true if it concerns a part of the control and not its value. See below |

In Python these are `event.kind`, `event.name` and so on. [The calls in each language](../reference/01-the-calls-in-each-language.md) gives them for the other languages.

```python program orders
import declaritive as ui

app = ui.App("Orders")
win = app.window(
    ui.form(
        ui.select(id="drink", label="Drink", options=["Tea", "Coffee", "Water"], value="Tea", event="drink"),
        ui.checkbox(id="milk", text="With milk"),
        ui.button(id="order", text="Order", default=True)),
    ui.text(id="log", text="Nothing has happened yet"),
    title="Orders")


@app.on("drink")
def drink(event):
    win["log"] = "%s: the drink is now %s, choice %d" % (event.name, event.value, event.number)


@app.on("change")
def changed(event):
    win["log"] = "%s of %s to %s" % (event.kind, event.id, event.value)


@app.on("*")
def other(event):
    win["log"] = "%s, named %s" % (event.kind, event.name)


app.run()
```

The select has an `event`, so its handler is called by that name. The check box has none, so its event is named `change`. The button's event is `click`, for which no handler was supplied, so it is passed to `*`, which receives whatever the other handlers do not.

## The kinds

| Number | Kind | When | Value |
|---|---|---|---|
| 1 | click | a button, a link, a tile or an item clicked, or a row activated by a double click or Return | the node's value, or its id |
| 2 | change | the user changed a value | the new value |
| 3 | submit | Return in a field | the field's text |
| 4 | menu | an item chosen | the item's text |
| 5 | close | the window's close icon, when the window has been closed | |
| 6 | iconbar | a click on the icon bar icon | |
| 7 | quit | the program should end | |
| 8 | drop | a file dropped on the window or a control | the pathname, with the file type as the number |
| 9 | tick | the window's `tick` interval has passed | |
| 10 | key | a key that no field used, for a window with `"keys": true` or a surface | the number is the key's code |
| 11 | canvas | a click on a canvas | `x,y` |
| 12 | pointer | the pointer on a surface | `press X,Y` and others |
| 13 | resize | a surface laid out at a new size | `size W,H` |
| 14 | save | a save box has a name to save to | the pathname |
| 15 | paste | the clipboard's text has arrived | the text |
| 16 | model | a model has a new value | the value |
| 17 | (none) | a [3D view](../controls/13-3d-views.md) that was opened without functions of the program's has a frame to draw. The name is `start`, `draw`, `stopped` or, for a scene, `step` | the time in seconds, or for `stopped` the reason |

The numbers are for the languages that see them, such as BBC BASIC, where they are R0 of `Declaritive_Dispatch`.

A tree, a list and a table send a **change** when a row is selected and a **click** when it is activated. The two events have the same name if the control has an `event`, so a program that acts only on a double click checks the kind:

```python more
@app.on("files")
def files(event):
    if event.kind == "click":
        show(event.value)
```

## Events about part of a control

Some controls tell the program more than their value. A tree reports that a row was opened, or that rows were dragged to another position. A drawing reports that an item was moved. These events are named after the control's own event, followed by a dot and what happened. For example, a tree whose `event` is `files` sends `files.open` and `files.move`.

Such an event has `part` set. This matters to a program that handles every change of a control in one place. The control's value has not changed, and links and models do not see these events.

| Control | Its part events |
|---|---|
| `tree` | `.open`, `.close`, `.lazy`, `.sort`, `.menu`, `.move`, `.drop` |
| `rich-text`, `code` | `.select`, `.margin`, `.offer` |
| `document` | `.link`, `.click`, `.select`, and with `edit` `.edit`, `.choose`, `.refused` |
| `drawing` | `.moved` |
| `tiles` | `.moved`, `.dropped` |
| `split` | its own name, when a bar is released |
| a side pane that is sized | `ID.width` |

## Events a program makes

With Press, a program can do to a control what a click would do:

```python more
event = win.press("order")
```

The event is returned, and its handler is not called. Some controls also accept a word. For example, `win.press("doc", "undo")` undoes a change in a rich text. A script presses controls in the same way, through `appscript`, which is how a program's windows are tested.

Set does not generate an event. If the program itself sets a slider to 40, it is not told about it. The exception is a value that a [link](05-links-and-models.md) then passes on elsewhere.

## Time

A window with `"tick": 100` sends a **tick** event every 100 centiseconds, whether it is open or not. This is useful for a clock, or for a value that is read from elsewhere. Set `tick` of the window changes the interval, and 0 stops the events.

```python program clock
import time
import declaritive as ui

app = ui.App("Clock")
win = app.window(ui.heading(id="now", text="00:00:00"), title="Clock", tick=50, resizable=False)


@app.on("tick")
def tick(event):
    win["now"] = time.strftime("%H:%M:%S")


app.run()
```

## See also

- [Links and models](05-links-and-models.md)
- [The life of a task](../../programming/desktop/01-the-life-of-a-task.md), for what lies under this

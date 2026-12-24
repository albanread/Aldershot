# Declaritive windows

The module `declaritive` makes desktop windows from a description. The program describes the contents of a window, and Declaritive, ROSLIN's library for such windows, lays it out, draws it and handles it. The program is told only about the events that matter to it, such as a button being pressed or a value being changed. The module is part of `!Python3`, so there is nothing to install.

## A first program

```python
import declaritive as ui

app = ui.App("Counter")
count = 0
win = app.window(
    ui.heading(id="count", text="Not pressed yet"),
    ui.button(text="Press me", event="press", default=True),
    title="Counter")


@app.on("press")
def press(event):
    global count
    count += 1
    win["count"] = "Pressed %d times" % count


app.run()
```

Save it as a Python file, of type &A73, and double-click it. A task window opens for Python, and the program's window opens beside it. Closing the window ends the program.

## A window from a file

The description may be kept in a file of layouts, of type Glazier (&A8B), instead of in the program:

```python
win = app.load("<Expenses$Dir>.Layout")
```

The file contains the JSON of one window, or of several as `{"windows": [...]}`. The program finds the controls by their ids.

## Describing a window

A part of a window is created by the function named after its type, such as `ui.stack`, `ui.row`, `ui.button`, `ui.input`, `ui.select`, `ui.table` and so on. Its keyword arguments are its properties, and its positional arguments are its children. A type with a hyphen in its name has an underscore here, so `ui.list_box` is a `list-box`. `ui.node(type, ...)` creates a part from its type's name.

Every type and its properties are described in the C manual, in [Declaritive specs](../../c/riscos/08-declaritive-specs.md). They are the same in all languages.

`ui.option(value, text)`, `ui.tab(value, text, content)`, `ui.column(key, title)` and `ui.item(id, text)` create an option, a page of a `tabs`, a table's column and a menu's item respectively.

## App

| Call | What it does |
|---|---|
| `App(name)` | Makes the program a desktop task |
| `app.window(*parts, **properties)` | Creates a window of those parts. It also accepts a window made by `ui.window`, or JSON text. Returns a `Window` |
| `app.load(file, id="", closed=False)` | Loads a window from a file of layouts: the one called `id`, or else the only or first one. `file` is a RISC OS name or a Linux one |
| `app.on(name, function)` | Sets the function for an event. Without a function, it is a decorator |
| `app.run()` | Waits for events and calls their functions, until the program ends |
| `app.poll()` | Waits for one event, and returns an `Event` or `None`. For a program with its own loop |
| `app.deliver(event)` | Calls the function for an event |
| `app.quit()` | Ends `app.run()` |
| `app.stay()` | Called in the function for a `quit` or a `close`, it keeps the program running because it has unsaved work |
| `app.close()` | Ends the task. `app.run()` does this itself |
| `app.report(text)` | Shows an error box |

An event goes to the function for its name, then to the one for its kind, then to the one for `"*"`. Its name is the part's `event`, or the menu item's id, or else the kind: `click`, `change`, `submit`.

`app.run()` ends when the desktop asks the program to quit, when an item called `quit` is chosen, or when the last window is closed and there is no icon on the icon bar. A function for `quit` may call `app.stay()` and ask the user first, as [Work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved) describes. An error in a function is shown in an error box, and the program continues.

## Event

| Attribute | Meaning |
|---|---|
| `kind` | `"click"`, `"change"`, `"submit"`, `"menu"`, `"close"`, `"quit"`, `"drop"`, `"tick"`, `"key"`, `"save"`, `"model"` and so on |
| `name`, `id` | the event's name, and the part's id |
| `value`, `number` | its value as text, and as a whole number |
| `window` | the `Window` |
| `x`, `y` | a position in a canvas or surface |
| `linked` | true if a link caused it, rather than the user |
| `part` | true if it concerns a part of the control, such as a row being opened |

## Window

| Call | What it does |
|---|---|
| `win[id]` | A control's value, as text |
| `win[id] = value` | Sets it |
| `win.get(id, property)`, `win.number(id, property)` | Any property, as text or as a whole number. With an id of `""`, the window's own |
| `win.set(id, property, value)` | Sets it. A list or a dictionary is passed as JSON, as a table's `rows` are |
| `win.model(name)`, `win.model_set(name, value, quiet=False)` | A model's value, by its name |
| `win.patch({id: {property: value}})` | Sets several properties at once |
| `win.update(part)` | Replaces the contents of the window |
| `win.press(id, value="")` | Has the effect of a click. Returns the event and calls no function |
| `win.draw(id, commands)` | Sets what a canvas shows, from `ui.draw.line` and the others |
| `win.open()`, `win.close()`, `win.delete()` | Opens, closes and deletes it |

## 3D views

The module `scene3d` fills a `ui.view3d` with a scene of boxes, balls, wheels and your own shapes, with light and shadows, which can move and be clicked.

```python
import declaritive as ui
import scene3d

app = ui.App("Cube")
win = app.window(ui.view3d(id="view", width=720, height=600, grow=1), title="Cube", padding=0)
scene = scene3d.Scene(win, "view")
cube = scene.box(1, 1, 1, colour=(0.75, 0.12, 0.06))
scene.orbit(distance=4.5)
scene.step(lambda frame: cube.turn(frame.time * 40))
scene.animate()
app.run()
```

[3D views](../../declaritive/controls/13-3d-views.md) describes it in full, and `help(scene3d)` lists the functions. The samples Knots and Cradle can be created with New from sample in `!Code`.

## Errors and threads

A description that cannot be shown, an id that does not exist and a file that cannot be read each raise `declaritive.Error`, whose text explains what was wrong and where.

The module must be used from one thread, the thread that created the `App`. A call from another thread raises `RuntimeError`. The program's other threads run while it waits for an event, so a long piece of work can be done in one of them. Pass its result to the window from a `tick` event, with `tick=20` among the window's properties.

A program can use either `declaritive` or `tkinter`, but not both.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn instead of typed
- [tkinter](06-tkinter.md)
- [Declaritive windows in other languages](../../programming/desktop/02-declaritive-windows.md)

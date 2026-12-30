# riscos.declaritive

`riscos.declaritive` makes a desktop program from windows described in JSON. The program passes a window's description, its spec, to Declaritive, ROSLIN's declared-window library. Declaritive creates the Wimp window and its icons, lays them out, redraws them, handles menus, scrolling and the keyboard, and returns to the program only the events it should act on, such as a button pressed or a value changed. It is the quickest way to give a Mojo program a window of controls.

On ROSLIN this module is ROSLIN's own, `apps/mojo/riscos/declaritive.mojo`. It has the same names and meanings as Declaritive's own Mojo binding on BOX, and calls Declaritive's C directly through `apps/mojo/mojo_os.c`, instead of through its SWIs.

```mojo
from riscos.declaritive import App, report


def main():
    try:
        var app = App("Hello")
        var win = app.window(
            "{'type':'window','title':'Hello','body':{'type':'stack','children':["
            "{'type':'text','id':'msg','text':'Press the button'},"
            "{'type':'button','text':'Greet','event':'greet','default':true}]}}")
        while app.running:
            var ev = app.poll()
            if ev.name == "greet":
                win.set("msg", "text", "Hello there")
        app.close_down()
    except e:
        report(String(e))
```

## Specs

A spec is a JSON object. Declaritive's reader accepts single quotes as well as double quotes, which keeps specs readable inside Mojo strings. A window's spec has `'type':'window'` and these main keys:

| Key | Meaning |
|---|---|
| `title` | The window's title |
| `body` | The node tree: one node, usually a container |
| `id` | A name for the window, which Declaritive_Find looks up |
| `menu` | The window's menu: a list of items, each `{'id':..., 'text':...}`, with `'-'` for a separator |
| `menuBar` | A bar of menus |
| `iconbar` | An icon on the icon bar for the program |
| `toolbar`, `left`, `right`, `bottom` | Panes on each side of the window |
| `tick` | A time in centiseconds. A TICK event arrives at this interval |
| `open` | `false` to create the window closed, to be opened later with `open()` |
| `resizable`, `closable` | Whether the window has a size icon and a close icon |
| `keys` | Whether the window accepts keys |
| `width`, `height`, `padding` | Its size and the space around its contents |
| `fit` | The window is as tall as its contents, with no size icon |
| `scrollbar` | `false` for no vertical scroll bar |
| `menuTitle` | The title of the window's menu |

A spec of type `save-as` makes a save box.

The node types are these:

| Group | Types |
|---|---|
| Containers | `stack`, `row`, `grid`, `form`, `card`, `split`, `toolbar`, `tabs`, `properties`, `cards` |
| Furniture | `divider`, `spacer`, `text`, `heading`, `link`, `badge`, `image` |
| Controls | `button`, `checkbox` (also `switch` and `option`), `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `table`, `tool-button`, `colour`, `tile` |
| Drawn areas | `canvas`, `surface` |
| ROSLIN's additions | `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `lamp`, `icon-button`, `parts-bar`, `fold`, `sprite-row`, `tree`, `rich-text`, `code`, `drawing`, `tiles`, `document`, `view3d` |

Common keys of a node are `id`, by which the program reaches it; `text`, its text; `label`, a label beside it in a form; `event`, the event name it reports; `value`; `default`, for the button that Return presses; `width`; and `grow`, its share of spare room. A container's nodes are in `children`. The book [Declaritive and !Glazier](../../declaritive/README.md) describes every type and key.

## Events

### Event

```
struct Event(Copyable, Movable)
```

An event, as `App.poll` returns it.

| Field | Meaning |
|---|---|
| `kind` | The kind of event: one of the constants below |
| `name` | The event's name: the node's `event` key, or the kind's default name |
| `id` | The id of the node it happened to |
| `value` | Its text: a field's text, a choice, `1` or `0` for a checkbox, a file's name |
| `number` | A number: a choice's index, a slider's value, a file type, a key code, the buttons |
| `window` | The handle of the window it happened in |
| `linked` | Whether a [link](../../declaritive/guide/05-links-and-models.md) in the window has already acted on it |
| `part` | Whether it concerns a part of the node, such as a row that was moved |

### Event kinds

| Constant | Value | Default name | Meaning |
|---|---|---|---|
| `NONE` | 0 | | Nothing for the program |
| `CLICK` | 1 | `click` | A button, link, image, tile or list row was activated |
| `CHANGE` | 2 | `change` | A control's value changed |
| `SUBMIT` | 3 | `submit` | Return was pressed in a field |
| `MENU` | 4 | the item's id | A menu item was chosen |
| `CLOSE` | 5 | `close` | A window's close icon was clicked |
| `ICONBAR` | 6 | the spec's icon bar event name | The icon bar icon was clicked with Select or Adjust. The value is `select` or `adjust` |
| `QUIT` | 7 | `quit` | Message_Quit arrived, or a menu item with the id `quit` was chosen. `app.running` is then false, unless the program calls `app.stay()` because it has [work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved) |
| `DROP` | 8 | `drop` | A file, or another task's data, was dropped on the window |
| `TICK` | 9 | `tick` | The window's tick is due. The number is the monotonic time in centiseconds |
| `KEY` | 10 | `key` | A key in a window that accepts keys. The number is the key code |
| `CANVAS` | 11 | `canvas` | A click on a canvas |
| `POINTER` | 12 | `pointer` | Pointer activity in a surface |
| `RESIZE` | 13 | `resize` | A surface changed size |
| `SAVE` | 14 | the save box's event name | A save box's file is to be written. The value is the path |
| `PASTE` | 15 | `paste` | Pasted text has arrived. The number is its length |
| `MODEL` | 16 | the model's name | A model has a new value, which is the event's value |

## App

### App

```
App(name: String) raises
```

The program as a Wimp task, and its poll loop. Creating an `App` starts the task, with the given name (`decl_initialise`).

| Field | Meaning |
|---|---|
| `task` | The task handle |
| `running` | True until the program should end |
| `open_windows` | How many of the program's windows are open, as the App counts them |
| `iconbar` | Whether a window's spec put an icon on the icon bar |

`running` becomes False when a QUIT event arrives, and when the last open window is closed, unless a spec mentions `iconbar`. A program with an icon bar icon continues to run with no windows open, as RISC OS programs do.

#### App.window

```
app.window(spec: String) raises -> Window
```

Creates a window from its spec (`decl_create`) and returns it. The window opens immediately unless its spec contains `'open':false`. A spec that Declaritive cannot read raises the reader's message.

See also: [App.poll](#apppoll).

#### App.load

```
app.load(file: String, id: String = "") raises -> Window
```

Creates a window from a file of layouts (`decl_load`) and returns it. The file has the type Glazier (&A8B). `id` names the window wanted from the file. Without one, the only window, or the first, is used. `file` is a RISC OS name, such as `<MyApp$Dir>.Layout`, or a Linux one.

#### App.poll

```
app.poll() raises -> Event
```

Waits for the next event that the program should handle (`decl_poll`). Redraws, window moves, menus, scrolling and similar events are handled by Declaritive, and do not return. Between events the program uses no processor time, because the poll asks for null events only when a window has a tick or another need for them.

See also: [App.window](#appwindow), [App.stay](#appstay).

#### App.stay

```
app.stay() -> None
```

Keeps the program running after a QUIT or CLOSE event, by setting `running` to True. A program calls it when it has work that is not saved.

See also: [App.poll](#apppoll), [App.close_down](#appclose_down).

#### App.close_down

```
app.close_down() -> None
```

Deletes every window, and ends the task (`decl_closedown`).

See also: [App.poll](#apppoll).

## Window

### Window

```
struct Window(Copyable, Movable)
```

A window that Declaritive created. Its field `handle` is Declaritive's handle for it, not the Wimp's. Copies of a `Window` refer to the same window.

#### Window.set

```
win.set(id: String, prop: String, value: String) raises -> None
```

Sets a node's property: `set("msg", "text", "Hello")`. An id of `""` names the window itself, for its title or its tick. The window's layout is updated if the change needs it. It raises Declaritive's error for an id or property it does not recognise, or a value it cannot accept.

See also: [Window.set_number](#windowset_number).

#### Window.set_number

```
win.set_number(id: String, prop: String, value: Int) raises -> None
```

Sets a property to a number, such as a slider's value or a progress bar's value.

See also: [Window.set](#windowset), [Window.get](#windowget).

#### Window.get

```
win.get(id: String, prop: String = "value") raises -> String
```

A node's property, as text, such as a field's text or a select's choice.

See also: [Window.set_number](#windowset_number), [Window.get_number](#windowget_number).

#### Window.get_number

```
win.get_number(id: String, prop: String = "value") raises -> Int
```

A node's property as a whole number, such as a slider's value, a choice's index or a checkbox's 1 or 0.

See also: [Window.get](#windowget), [Window.patch](#windowpatch).

#### Window.patch

```
win.patch(json: String) raises -> None
```

Sets many properties at once: `{'id': {'prop': value, ...}, ...}`. It is quicker than many `set` calls, because the window is laid out once.

See also: [Window.get_number](#windowget_number), [Window.update](#windowupdate).

#### Window.update

```
win.update(spec: String) raises -> None
```

Replaces the window's contents with a new spec.

See also: [Window.patch](#windowpatch), [Window.model_set](#windowmodel_set).

#### Window.model_set

```
win.model_set(name: String, value: String, quiet: Bool = False) raises -> None
```

Sets a [model](../../declaritive/guide/05-links-and-models.md) of the window. Every node bound to the model shows the value, and the program receives a MODEL event unless `quiet` is True.

See also: [Window.update](#windowupdate), [Window.model](#windowmodel).

#### Window.model

```
win.model(name: String) raises -> String
```

A model's value.

See also: [Window.model_set](#windowmodel_set), [Window.press](#windowpress).

#### Window.press

```
win.press(id: String, value: String = "") raises -> Event
```

Does what the user's click on a node would do, and returns its event. A program's own tests use it.

See also: [Window.model](#windowmodel), [Window.open](#windowopen).

#### Window.open

```
win.open() raises -> None
```

Opens the window, or brings it to the front.

See also: [Window.press](#windowpress), [Window.close](#windowclose).

#### Window.close

```
win.close() raises -> None
```

Closes the window. It can be opened again.

See also: [Window.open](#windowopen).

## Controls with parts

Three structs name the properties of a control that has parts, so that a program does not write them as text. Each is made from a window and a node's id, as `Tree(win, "files")`.

| Struct | Node | Methods |
|---|---|---|
| `RichText` | [`rich-text`](../../declaritive/controls/05-rich-text.md), and [`code`](../../declaritive/controls/06-source-code.md), which has no styles | `text`, `set_text`, `length`, `insert`, `insert_styled`, `erase`, `apply`, `remove`, `range`, `styles`, `select`, `selected`, `caret`, `mark`, `mark_at`, `act` |
| `Drawing` | [`drawing`](../../declaritive/controls/07-drawings.md) | `add`, `item`, `remove`, `move`, `moveto`, `raise_item`, `lower`, `tag`, `find`, `at`, `bbox`, `drag` |
| `Tree` | [`tree`](../../declaritive/controls/04-the-tree.md) | `rows`, `add`, `remove`, `select`, `selection`, `children`, `cell` |

A position in a `RichText` is a number of characters, given as text, or `end`, `caret`, `anchor` or a mark's name. The linked chapters describe what each method's property does.

## report

### report

```
report(message: String) -> None
```

Shows a message in an error box titled `Declaritive`, as RISC OS shows errors (Wimp_ReportError). The message is truncated to 250 bytes.

## SWIs

ROSLIN's `mojo_os.c` answers two Declaritive SWIs for a program that calls them through [riscos.swi](02-swi.md):

| SWI | Number | Registers |
|---|---|---|
| Declaritive_Find | &C038E | In: R1 a window's name (its spec's `id`). Out: R0 its handle, or 0 |
| Declaritive_Open | &C0384 | In: R0 a window's handle, R1 flags |

A scene in a `view3d` node is made and changed with the View3D SWIs, as [SWIs on ROSLIN](12-swis-on-roslin.md#other-modules) lists them.

## A complete program

This program shows a form, counts the clicks on a button, and updates a progress bar from a slider. Its window's menu has a Quit item, which ends the program.

```mojo
from riscos.declaritive import App, Window, report, CLICK, CHANGE

comptime SPEC = (
    "{'type':'window','id':'counter','title':'Counter',"
    "'menu':[{'id':'about','text':'About'},'-',{'id':'quit','text':'Quit'}],"
    "'body':{'type':'stack','children':["
    "{'type':'form','children':["
    "{'type':'text','id':'count','label':'Clicks','text':'0'},"
    "{'type':'slider','id':'level','label':'Level','value':50,'event':'level'},"
    "{'type':'progress','id':'bar','label':'Shown','value':50,'width':200}]},"
    "{'type':'row','children':[{'type':'spacer'},"
    "{'type':'button','id':'add','text':'Add one','default':true,'event':'add'}]}]}}"
)


def main():
    try:
        var app = App("Counter")
        var win = app.window(SPEC)
        var clicks = 0
        while app.running:
            var ev = app.poll()
            if ev.kind == CLICK and ev.name == "add":
                clicks += 1
                win.set("count", "text", String(clicks))
            elif ev.kind == CHANGE and ev.name == "level":
                win.set_number("bar", "value", win.get_number("level"))
            elif ev.name == "about":
                report("Counter, a Declaritive program in Mojo.")
        app.close_down()
    except e:
        report(String(e))
```

The SysInfo application that comes with ROSLIN is a larger example. Its window shows the machine's uptime, memory, screen and tasks, updated by a tick every two seconds, from OS_ReadMonotonicTime, OS_ReadMemMapInfo, OS_ReadDynamicArea, OS_ReadModeVariable and TaskManager_EnumerateTasks.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
- [Desktop applications](07-desktop-applications.md), for windows the program draws
- [The riscos package](01-the-riscos-package.md)
- [Tutorial](../guide/05-tutorial.md)

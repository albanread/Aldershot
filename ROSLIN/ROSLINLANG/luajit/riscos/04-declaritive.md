# Declaritive windows

Declaritive is ROSLIN's way to build desktop windows from a description instead of drawing them by hand. A program describes a window as a tree of nodes, such as stacks, rows, text, buttons and fields. Declaritive lays it out in the RISC OS style, draws it, handles the mouse and keyboard, and reports events such as a click on a button to the program. The `declaritive` module provides this description to Lua as ordinary Lua tables.

```lua
local ui = require "declaritive"
```

The module is the file `lib/declaritive.lua` inside `!LuaJIT`, so `require` finds it without any change to `package.path`. It communicates with Declaritive through its SWIs, `Declaritive_Initialise` to `Declaritive_Patch`, which `libriscos` handles.

## A complete program

```lua
local ui = require "declaritive"

local app = ui.app("Counter")
local count = 0

local win = app:window{ id = "counter", title = "Counter",
  menu = { ui.item("reset", "Reset"), ui.separator, ui.item("quit", "Quit") },
  ui.stack{
    ui.heading{ id = "value", text = "0" },
    ui.row{
      ui.button{ text = "-1", event = "down" },
      ui.button{ text = "+1", event = "up", default = true } } } }

local function show() win:set("value", "text", tostring(count)) end
app:on("up", function() count += 1; show() end)
app:on("down", function() count -= 1; show() end)
app:on("reset", function() count = 0; show() end)
app:run()
```

Save it as a Lua file and double-click it. The window opens with a number and two buttons. Return presses the default button. The menu, opened with the middle mouse button, resets the count or quits. Closing the window ends the program.

## How a program runs

```mermaid
sequenceDiagram
    participant L as Lua program
    participant M as declaritive.lua
    participant D as Declaritive in libriscos
    participant W as wimpd
    L->>M: ui.app, app:window
    M->>D: Declaritive_Initialise, Declaritive_Create with JSON
    D->>W: a task and its windows
    L->>M: app:run
    loop until the program quits
        M->>W: Wimp_Poll
        W-->>M: a Wimp event
        M->>D: Declaritive_Dispatch
        D-->>M: an event for the program, or none
        M->>L: the handler for the event
    end
    M->>D: Declaritive_CloseDown
```

1. `ui.app` registers the program as a desktop task.
2. `app:window` converts a table to JSON, Declaritive's spec format, and creates the window.
3. `app:run` waits for events with `Wimp_Poll`, passes each one to Declaritive, and calls the program's handler for each event that Declaritive returns.
4. A handler changes the window with `win:set` and the other window methods.

## Nodes

A node is a Lua table. Its named fields are the node's properties, and the values in its array part are its children. `ui.button{ text = "OK" }` is the same as `{ type = "button", text = "OK" }`.

### Node makers

Each maker takes a table, sets its `type` field and returns it.

| Maker | Type | What it is |
|---|---|---|
| `ui.window` | `window` | A window; `app:window` sets the type itself |
| `ui.stack` | `stack` | Children from top to bottom |
| `ui.row` | `row` | Children from left to right |
| `ui.grid` | `grid` | Children in `columns` columns |
| `ui.form` | `form` | Labelled controls, with their labels in a first column |
| `ui.card` | `card` | Children in a box with a `title` |
| `ui.toolbar` | `toolbar` | A row of tool buttons |
| `ui.tabs` | `tabs` | One page at a time, under a row of tabs |
| `ui.divider` | `divider` | A line between groups |
| `ui.spacer` | `spacer` | Space that grows |
| `ui.text` | `text` | Text, a line for each `\n` |
| `ui.heading` | `heading` | Text in the heading font |
| `ui.link` | `link` | Text that can be clicked |
| `ui.badge` | `badge` | Text in a box |
| `ui.button` | `button` | An action button |
| `ui.checkbox` | `checkbox` | An option button |
| `ui.switch` | `switch` | An option button |
| `ui.radioGroup`, `ui.radio` | `radio-group` | Radio buttons, one chosen |
| `ui.input` | `input` | A writable field |
| `ui.numberInput`, `ui.number` | `number-input` | A number field with arrows |
| `ui.slider` | `slider` | A bar dragged to a value |
| `ui.progress` | `progress` | A bar that shows a value |
| `ui.select` | `select` | A field with a pop-up menu |
| `ui.listBox`, `ui.list` | `list-box` | A list, one row chosen |
| `ui.textarea` | `textarea` | Text in a box, wrapped |
| `ui.image` | `image` | A sprite |
| `ui.canvas` | `canvas` | An area drawn from a list of commands |
| `ui.table` | `table` | Rows of columns |

Declaritive knows more node types than these makers, such as `surface`, `view3d`, `tool-button`, `colour`, `tile`, `cards`, `properties`, `tree`, `rich-text`, `drawing` and `fold`. Write them as plain tables, for example `{ type = "tool-button", sprite = "save" }`.

### Common properties

| Property | Meaning |
|---|---|
| `id` | The node's name, used by `win:set` and `win:get` and reported in events |
| `event` | The name of the node's events. Without it, events are named by their kind, such as `click` |
| `hidden` | Not shown, and taking no space |
| `enabled`, `disabled` | Whether the node responds to clicks. A disabled node is shaded |
| `grow` | How much of the spare space the node takes along its container |
| `align` | `start`, `centre`, `end` or `fill`, across its container |
| `width`, `height` | The minimum size |
| `help` | The text that `!Help` shows for the node |
| `label` | In a form, the label shown in the first column |

### Properties of controls

| Node | Main properties | Events |
|---|---|---|
| `text`, `heading`, `badge` | `text` | |
| `link` | `text`, `href` | `click`, value `href` |
| `button` | `text`, `default` (Return presses it), `cancel` (Escape presses it), `sprite` | `click` |
| `checkbox`, `switch` | `text`, `checked` | `change`, value `1` or `0` |
| `radio-group` | `options`, `value`, `orientation` | `change`, value the option |
| `input` | `value`, `maxLength` (255), `password`, `live` | `submit` on Return; `change` as typed when `live` |
| `number-input` | `value`, `min`, `max`, `step` | `change` |
| `slider`, `progress` | `value`, `min` (0), `max` (100), `step`, `colour` | `change` (slider) |
| `select` | `options`, `value` | `change` |
| `list-box` | `options`, `value`, `rows` (5) | `change`; `click` on a double-click |
| `table` | `columns`, `rows`, `visibleRows` | `change`, value the row's id; `click` on a double-click |
| `textarea` | `value`, `rows` (4) | |
| `image` | `sprite`, `width`, `height` | `click` |
| `canvas` | `width`, `height`, `commands` | `canvas`, value `x,y` |

A canvas draws a list of commands, each a table with an `op`: `clear` (`colour`), `fill` and `rect` (`x`, `y`, `w`, `h`, `colour`), `line` (`x`, `y`, `x2`, `y2`, `colour`), `polyline` (`points`, `colour`), `circle` and `disc` (`x`, `y`, `r`, `colour`) and `text` (`x`, `y`, `text`, `colour`). Coordinates start at the canvas's top left. A colour is `"#RRGGBB"`.

### Window properties

| Property | Default | Meaning |
|---|---|---|
| `id` | `window` | The window's name |
| `title` | | The title bar's text |
| `resizable` | `true` | A size icon |
| `closable` | `true` | A close icon |
| `width`, `height` | 0 | The size to open at |
| `padding` | 16 | The space around the body |
| `menu` | | The menu that the middle button opens, as a list of items |
| `iconbar` | | An icon bar icon: `{ sprite = ..., text = ..., event = ..., menu = ... }` |
| `tick` | 0 | Centiseconds between `tick` events |
| `keys` | `false` | Send keys that no field takes as `key` events |
| `open` | `true` | Open the window when it is created |
| `links`, `models` | | One control follows another, or shares its value. See [Links and models](#links-and-models) |
| `toolbar`, `left`, `right`, `bottom` | | Panes attached to the window |

The window's children form its body. A single child is the body itself, and several are placed in a stack.

### Helpers

#### ui.option

```lua
ui.option(value [, text])
```

Returns an option for `select`, `radio-group` and `list-box`: `{ value = value, text = text }`. `text` defaults to `value`.

#### ui.tab

```lua
ui.tab(value, text, content)
```

Returns a tab for `tabs`: its value, the text on the tab and the node shown under it.

#### ui.column

```lua
ui.column(key [, title])
```

Returns a column for `table`. `key` names the field of each row that the column shows, and `title` is its heading, which is `key` by default.

#### ui.item

```lua
ui.item(id [, text [, extra]])
```

Returns a menu item. Choosing it sends an event named `id`. `text` defaults to `id`. `extra` is a table of further fields, such as `checked`, `enabled` or `items` for a submenu. An item with the id `quit` ends the program.

#### ui.separator

This is the string `"-"`. In a menu it draws a dotted line after the preceding item.

#### ui.json

```lua
ui.json(value)
```

Returns `value` as JSON text, as the module sends it to Declaritive. A node's named fields come first, `type` before the others, then its children as `children`, or as `body` for a window with one child. Use it to set properties that take JSON, such as a canvas's `commands`.

```lua
print(ui.json(ui.button{ text = "OK" }))   --> {"type":"button","text":"OK"}
```

Errors: `declaritive: cannot write a function as JSON`.

## The application

### ui.app

```lua
ui.app([name])
```

Starts a desktop task called `name`, `"Lua"` by default, and returns an application object. Each program has one.

```lua
local app = ui.app("Notes")
```

Errors: `Declaritive_Initialise: ...` when the task cannot start, for example outside the desktop.

#### app:window

```lua
app:window(spec)
```

Creates a window from `spec`, a table or a JSON string, and returns a window object. The window opens immediately unless the spec contains `open = false`.

#### app:load

```lua
app:load(filename, id)
```

Creates a window from a file of layouts (type Glazier, &A8B), a RISC OS name or a Linux path. The file contains the JSON of one window, or of several as `{"windows": [...]}`. `id` names the window wanted. Without it, the only window, or the first, is used. Returns the window object.

#### app:on

```lua
app:on(name, handler)
```

Sets the function that handles events called `name`, and returns `app`. The handler is called with an [event table](#events). When an event arrives, `app:run` looks for a handler in this order:

1. one for the event's name, such as a node's `event` property or a menu item's id;
2. one for the event's kind, such as `click` or `change`;
3. one for `"*"`, which takes every event that no other handler took.

```lua
app:on("*", function(ev) print(ev.kind, ev.name, ev.id, ev.value) end)
```

#### app:run

```lua
app:run()
```

Runs the event loop until the program quits, then closes the task down. The loop ends when:

- a `quit` event arrives, from the desktop's Quit message or a menu item called `quit`;
- the last open window is closed, unless the program has an icon bar icon;
- a handler calls `app:quit()`.

A handler that calls `app:stay()` prevents the first two, except when the desktop's Quit message has arrived.

An error raised in a handler does not end the loop. It is shown in an error box, and the loop continues.

#### app:quit

```lua
app:quit()
```

Makes `app:run` return after the current event.

#### app:stay

```lua
app:stay()
```

Called in the handler of a `quit` or a `close`, it keeps the loop running because the program has work that is not saved. The program then asks the user, and calls `app:quit()` if the answer is to leave. [Work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved) describes this in full.

#### app:poll

```lua
app:poll()
```

Waits for one Wimp event, lets Declaritive handle it, and returns the event table for the program, or `nil` and the Wimp's reason code when there is nothing for the program. `app:run` calls it in a loop. A program with its own loop calls it instead of `app:run`, and calls `Declaritive_CloseDown` when it ends.

#### app:report

```lua
app:report(text)
```

Shows `text` in an error box with an OK button, titled `Declaritive`. Text beyond 250 characters is cut off.

## Windows

#### win:set

```lua
win:set(id, property, value)
```

Sets a property of the node `id`, and returns `win`. `value` is converted with `tostring`. An `id` of `""` means the window itself, whose `title` and `tick` can be set. Most properties can be set: `text`, `label`, `value`, `checked`, `enabled`, `disabled`, `hidden`, `visible`, `title`, `options`, `selected`, `scroll`, `min`, `max`, `step`, `colour`, `help`, `event`, `sprite`, `width`, `height`, `grow`, a canvas's `commands`, and a table's `rows` and `columns`. Lists such as `options` and `commands` are given as JSON.

```lua
win:set("status", "text", "Saved")
win:set("save", "enabled", "0")
win:set("pad", "commands", ui.json{ { op = "disc", x = 50, y = 50, r = 20, colour = "#D84A3A" } })
```

#### win:get

```lua
win:get(id [, property])
```

Returns a property of node `id` as a string, `value` by default, and a number. The properties that can be read include `value`, `text`, `label`, `title`, `checked`, `hidden`, `enabled`, `selected`, `scroll`, `count`, `type`, `min`, `max`, and `x`, `y`, `width` and `height` where the node was laid out.

```lua
local name = win:get("name")               -- the field's text
local on = win:get("shout", "checked") == "1"
```

#### win:patch

```lua
win:patch(changes)
```

Sets many properties at once. `changes` is a table of node ids, each mapping to a table of properties and values. Returns `win`.

```lua
win:patch{ status = { text = "Ready" }, go = { enabled = true } }
```

#### win:update

```lua
win:update(spec)
```

Replaces the window's contents with a new spec, a table or a JSON string. A table that is not a window becomes the window's body. Returns `win`.

#### win:model

```lua
win:model(name)
```

Returns the value of the window's model `name` as a string. See [Links and models](#links-and-models).

#### win:model_set

```lua
win:model_set(name, value [, quiet])
```

Sets the model `name` to `value`, converted with `tostring`, and returns `win`. Every control that shares the model follows it, and the program receives a `model` event unless `quiet` is true.

#### win:open

```lua
win:open([centre])
```

Opens the window, in the middle of the screen when `centre` is true. Returns `win`.

#### win:close

```lua
win:close()
```

Closes the window. It can be opened again. Returns `win`.

#### win:delete

```lua
win:delete()
```

Deletes the window. The object must not be used afterwards.

## Events

A handler receives one argument, a table with these fields:

| Field | Meaning |
|---|---|
| `kind` | The kind of event, a string from the table below |
| `name` | The event's name: the node's `event`, or the kind, or a menu item's id |
| `id` | The id of the node the event came from |
| `value` | The event's text: a button's text, `1` or `0`, the option chosen, the text typed, a file's path |
| `number` | A number: the buttons, the index chosen, the key code, a file type, or a time |
| `window` | The window object the event came from |
| `linked` | `true` when a [link](#links-and-models) caused the event and not the user |

| Kind | When |
|---|---|
| `click` | A button, link, image, tile or list row was activated |
| `change` | A control's value changed |
| `submit` | Return was pressed in a field |
| `menu` | A menu item was chosen; `name` is its id |
| `close` | A window's close icon was clicked |
| `iconbar` | The icon bar icon was clicked; `value` is `select` or `adjust` |
| `quit` | The desktop asked the program to quit, or the `quit` menu item was chosen |
| `drop` | A file or data was dropped on the window |
| `tick` | The window's `tick` interval elapsed; `number` is the time in centiseconds |
| `key` | A key that no field took, in a window with `keys = true`; `number` is the key code |
| `canvas` | A click on a canvas; `value` is `x,y` |
| `pointer` | Pointer activity in a surface |
| `resize` | A surface changed size |
| `save` | A save box's file is to be written |
| `paste` | Pasted text arrived; `value` is the text |
| `model` | A model has a new value; `name` is the model's name and `value` its value |

```lua
app:on("drop", function(ev)
  win:set("status", "text", "Dropped " .. ev.value)
end)
app:on("tick", function(ev)
  win:set("clock", "text", os.date("%H:%M:%S"))
end)
```

## Links and models

A window's `links` state that one control follows another, and its `models` are named values that several controls share. Declaritive carries both out, so the program needs no handler for them:

```lua
local win = app:window{ id = "units", title = "Units",
  models = { unit = "km" },
  links = {
    { when = "@unit", set = "shown.text",
      to = { km = "In kilometres", mi = "In miles" } } },
  ui.stack{
    ui.select{ id = "choice", model = "unit",
      options = { ui.option("km", "Kilometres"),
                  ui.option("mi", "Miles") } },
    ui.text{ id = "shown", text = "In kilometres" } } }

app:on("unit", function(ev) print("The unit is now " .. ev.value) end)
win:model_set("unit", "mi")
```

[Links and models](../../declaritive/guide/05-links-and-models.md), in the Declaritive manual, describes everything that a link may say.

## 3D views

A `view3d` node shows a 3D scene. The module `scene3d`, the file `lib/scene3d.lua` inside `!LuaJIT`, describes the scene in words:

```lua
local ui = require "declaritive"
local scene3d = require "scene3d"

local app = ui.app("Cube")
local win = app:window{ title = "Cube", padding = 0,
  { type = "view3d", id = "view", width = 720, height = 600, grow = 1 } }

local s = scene3d.open(win, "view")
s:add("sheet 30 30 colour 0.2 0.3 0.3")
s:add("box 1 1 1 place 0 0.5 0 colour 0.8 0.2 0.1")
s:add("turning 9 0 1 0 name cube")
s:add("camera 2 2 4  0 0.5 0  40 play 1")
app:run()
```

| Call | What it does |
|---|---|
| `scene3d.open(win, id [, frames])` | Returns the scene of the `view3d` called `id`. When `frames` is true, each frame first sends an event named `step`, whose `kind` is 17. |
| `scene3d.new()` | Returns a scene that is in no window, for its rays and its files |
| `scene3d.text(t)` | Returns `t` in double quotes, for a text or a file name among the words |
| `s:add(...)` | Gives the scene words, in one string or several, and numbers among them. Returns the answer as a whole number. |
| `s:ask(...)` | Does the same, and returns the answer in words |
| `s:close()` | Closes the scene |

[A scene in words](../../declaritive/controls/13-3d-views.md#a-scene-in-words) lists the words.

## A desktop application in Lua

A Lua program can be an application in its own right, with an icon and a `!Run` file:

1. Create a directory called `!MyApp`.
2. Save the program in it as `!RunImage`, of type Lua.
3. Add a `!Run` Obey file:

   ```text
   Set MyApp$Dir <Obey$Dir>
   IconSprites <MyApp$Dir>.!Sprites
   LuaJIT <MyApp$Dir>.!RunImage
   ```

4. Add a `!Sprites` file with a sprite called `!myapp` for the icon.

Declaritive's example `!Units`, a unit converter, is built this way.

See also: [SWI calls](02-swi-calls.md), [files and path names](03-files-and-paths.md).

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn instead of typed

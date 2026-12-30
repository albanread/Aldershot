# Windows

A Tcl script on ROSLIN can open the desktop's own windows, with icons, buttons, fields, menus, an icon on the icon bar and a save box. The windows are created by Declaritive, ROSLIN's library of declared windows. The script describes a window as data, and binds scripts to what happens in it. The package is `declaritive`, version 1.1.

```tcl
package require declaritive
declaritive::task Hello
set w [declaritive::window {
    type window id hello title Hello
    children {
        {type text id msg text "Press the button"}
        {type button id greet text Greet default true}
    }
}]
declaritive::bind $w greet {declaritive::set %W msg text "Hello there"}
```

Saved as a file of type Tcl and double-clicked, this opens a window with a line of text and a button. Clicking the button changes the text. Closing the window ends the program. Typed line by line at Tcl's prompt, it does the same, and the prompt stays usable while the window is open.

The package needs ROSLIN's `tclsh`, which has Declaritive built in. In any other Tcl, `package require declaritive` fails with `the declaritive package needs ROSLIN's tclsh (!Tcl), which has Declaritive built in`.

## How a program runs

```mermaid
sequenceDiagram
    participant S as Script
    participant P as declaritive package
    participant D as Declaritive
    participant W as Window server
    S->>P: declaritive::task Name
    P->>D: Wimp_Initialise
    S->>P: declaritive::window spec
    P->>D: Create from JSON
    D->>W: Wimp_CreateWindow, icons
    S->>P: declaritive::bind w id script
    Note over S: the script ends, and Tcl goes on with events
    W->>D: a click, through Wimp_Poll
    D->>P: an event, queued for Tcl
    P->>S: the bound script runs
```

1. [declaritive::task](#declaritivetask) makes the program a Wimp task, the desktop's kind of program. [declaritive::window](#declaritivewindow) does this itself if it has not been done.
2. Each window is described by a spec, a Tcl dict or JSON, and created with `declaritive::window`.
3. [declaritive::bind](#declaritivebind) attaches scripts to events: a button clicked, a field submitted, a menu item chosen, a file dropped.
4. When the script's last line has run and the task is still running, Tcl continues to handle events, as Tk's `wish` does, until the task ends. [declaritive::run](#declaritiverun) does the same from inside a script.
5. The task ends on [declaritive::quit](#declaritivequit), on a menu item called `quit`, when the desktop asks the program to quit, or when the last window that keeps it open is closed while no window has an icon bar icon.

The package does not have a separate loop. Tcl's event loop waits inside the Wimp's poll, so every wait in Tcl, `vwait`, `update`, the prompt and the main loop, keeps the windows working. A bound script runs from Tcl's event queue, never inside the Wimp's poll, so it may itself wait. A script that blocks without the event loop, with `after 1000` alone, `gets stdin` or a long loop, freezes every window until it returns. See [The one loop](10-the-event-loop.md).

## Specs as Tcl dicts

A spec describes one window. Each node of the window, the window itself included, is a dict of properties. The package converts the dict to the JSON that Declaritive reads, using these rules:

| Property | Contains | Written as |
|---|---|---|
| `children`, `tabs`, `rows`, `columns`, `cells`, `commands`, `links` | A list of nodes | A list of dicts |
| `menu`, `items`, `options`, `points`, `menuBar`, `extent` | A list of items | Each item a word, such as `Info`, `-` or `quit`, or a dict |
| `body`, `content`, `toolbar`, `left`, `right`, `bottom`, `iconbar`, `models` | One node | A dict |
| `tags`, and a rich text's `styles` in a run | A list of names | A list of words |
| `actions`, and a rich text's `styles` | Names, each with its own properties | A dict of dicts |
| `text`, `title`, `label`, `value`, `name`, `id`, `event`, `help`, `href`, `sprite`, `placeholder`, `filetype`, `type`, `dialog`, `key`, `colour`, `color`, `tick`, `labelPosition`, `orientation`, `align`, `model`, `when`, `set`, `press`, `report` | Text | Always a string, so `007` stays `007` |
| Anything else | A value | `true`, `false` or `null`; a whole number; or else a string |

An element of a list of items is treated as a dict when it has an even number of words and its first word is one of the item properties: `type`, `id`, `text`, `value`, `key`, `title`, `items`, `dialog`, `checked`, `enabled`, `disabled`, `separator`, `sprite`, `event`, `content`, `help`, `label`, `op` or `kind`. Therefore `{id save text Save}` is a dict and `"Save as"` is a word. A list property whose value is a whole number, such as a text area's `rows 8`, stays a number.

A value that already looks like JSON, starting `{"` or `[`, is passed through unchanged, and so is a whole spec given as JSON. Anything the dict form cannot express can be written that way. [declaritive::json](#declaritivejson) shows the JSON a dict becomes.

```tcl
declaritive::json {type text id msg text 007}
;# {"type":"text","id":"msg","text":"007"}
```

### Window properties

| Property | Meaning |
|---|---|
| `type` | `window`, or `save-as` for a save box |
| `id` | The window's name, by which commands can refer to it |
| `title` | The title bar's text |
| `children` or `body` | The window's contents |
| `menu` | The window's menu, opened by the Menu button |
| `menuBar` | A menu bar along the top |
| `iconbar` | An icon bar icon: a node with `sprite`, `text`, `event` and `menu` |
| `toolbar`, `left`, `right`, `bottom` | Panes around the main area |
| `width`, `height`, `padding` | The size and the space around the contents, in OS units |
| `resizable`, `closable` | Whether the window has a size icon and a close icon |
| `open` | `false` to create the window without opening it |
| `tick` | A time in centiseconds. The window receives a `tick` event at that interval |
| `keys` | Whether the window accepts key presses |
| `fit` | The window is as tall as its contents and has no size icon |
| `scrollbar` | `false` for no vertical scroll bar |
| `menuTitle` | The title of the window's menu |
| `links`, `models` | One control follows another, or shares its value. See [Links and models](#links-and-models) |

A save box's spec has `type save-as`, an `id`, a `title`, a `filetype` (three hexadecimal digits) and a `name` (the file's leaf name).

### Node types

| Kind | Types |
|---|---|
| Containers | `stack`, `row`, `grid`, `form`, `card`, `toolbar`, `tabs`, `properties`, `cards`, `fold`, `sections` |
| Text and decoration | `text`, `heading`, `link`, `badge`, `image`, `divider`, `spacer` |
| Controls | `button`, `checkbox` (also `switch` and `option`), `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `table`, `tool-button`, `colour`, `tile`, `icon-button` |
| Pictures | `picture`, `picture-card`, `picture-grid`, `swatches`, `lamp`, `parts-bar`, `sprite-row` |
| Trees and long texts | `tree`, `rich-text`, `code`, `document` |
| Drawn areas | `canvas`, `surface`, `drawing`, `view3d` |

Common node properties are `id`, `text`, `label`, `value`, `event` (a name for the node's event, used by `bind`), `default` (the button that Return presses), `enabled` and `help`. [Every type and its properties](../../declaritive/reference/02-types-and-properties.md), in the Declaritive manual, lists them all.

## Events and bindings

Declaritive reports what the user does as events. Each event has a kind, a window, a name, the node's id, a value, a number and a position.

| Kind | Happens when | Value | Number |
|---|---|---|---|
| `click` | A button, link, image, tile or list row is activated | A button's text | The mouse buttons |
| `change` | A control's value changes | The new value: `1` or `0`, or the option chosen | The index chosen, or the value |
| `submit` | Return is pressed in a field | The field's text | |
| `menu` | A menu item is chosen. The event's name is the item's id. | | |
| `close` | The window's close icon is clicked | | |
| `iconbar` | The icon bar icon is clicked with Select or Adjust | `select` or `adjust` | The buttons |
| `quit` | The desktop asks the task to quit, or an item called `quit` is chosen | | |
| `drop` | A file is dropped on the window, or another program's data arrives | The file's path, or the data itself | The file type |
| `tick` | The window's tick falls due | The time in centiseconds | The same |
| `key` | A key is pressed in a window that accepts keys | | The key code |
| `canvas` | A canvas is clicked | | |
| `pointer` | The pointer moves in a surface | | |
| `resize` | A surface changes size | | |
| `save` | A save box's file is to be written | Where to write it | The size, or -1 |
| `paste` | Pasted text arrives | The text | Its length |
| `model` | A model has a new value. The event's name is the model's. | The value | |

### Which binding runs

For each event, the package looks for a binding in the event's window, and then in the window `*`. In each, it tries these names in order, and runs the first script it finds:

1. The event's own name, if the node's `event` property gave it one.
2. The node's id, or the menu item's id.
3. The kind of event, such as `click` or `drop`.
4. `*`.

The script runs at the global level. Before it runs, these codes in it are replaced, each by one Tcl word, as Tk's `bind` does:

| Code | Replaced by |
|---|---|
| `%W` | The window's handle |
| `%w` | The window's id |
| `%n` | The event's name |
| `%i` | The node's id |
| `%v` | The value |
| `%k` | The kind |
| `%N` | The number |
| `%x`, `%y` | The position, or for a drop the data's length and its sort |
| `%l` | 1 when a link caused the event and not the user, otherwise 0 |
| `%p` | 1 when the event is about [part of a control](../../declaritive/guide/04-events.md#events-about-part-of-a-control) and not its value, otherwise 0 |
| `%%` | A `%` |

Because each code becomes a whole word, write `"%v"` inside a quoted string as `[declaritive::event value]` instead.

After the script has run, a `quit` event ends the task, unless the script called [declaritive::stay](#declaritivestay), and a `close` event of a window that keeps the task removes it from the open windows, which may end the task.

An error that Declaritive encounters while it handles a Wimp event is also a background error, with the message `Declaritive: ` and Declaritive's text, and the error code `RISCOS number message`.

An error in a bound script is a background error. At the prompt it is printed. In a program started from the Filer, which has nobody to read its output, it is also shown in an error box titled with the task's name.

A file name that another program sent as a RISC OS name, in a `save` or a `drop` event, is converted to a Linux path before the script sees it, so it can be passed directly to `open`.

## The commands

A window `w` is given as its handle, which is an integer, or as its spec's `id`.

### declaritive::task

```tcl
declaritive::task ?name?
```

Makes the program a Wimp task called `name`, once, and returns the task's handle. Without a name, the name is taken from the script's file name, without a `,xxx` suffix or a leading `!`. For a script called `!RunImage` it is the name of its application directory, and with no script it is `Tcl`. If the process is a task already, such as one created by another toolkit, Declaritive starts inside that task instead.

It also tells the prompt to run the event loop while waiting, and, when Tcl is not being used interactively, sends background errors to an error box.

Errors: Declaritive's error, with the error code `RISCOS number message`. `Declaritive could not start in this task`.

See also: [declaritive::window](#declaritivewindow), [declaritive::load](#declaritiveload).

### declaritive::window

```tcl
declaritive::window spec ?-closed?
```

Creates a window from `spec`, a Tcl dict or JSON, and returns its handle. The window opens immediately unless `-closed` is given or the spec has `open false`. A save box is never opened here.

```tcl
set box [declaritive::window {type save-as id savebox title "Save notes" filetype fff name Notes} -closed]
```

Errors: `declaritive::window: unknown option -x: should be -closed`. `a node must be a dict of properties: "..."`, with the error code `DECLARITIVE spec value`. Declaritive's error for a spec it cannot show.

See also: [declaritive::task](#declaritivetask), [declaritive::load](#declaritiveload).

### declaritive::load

```tcl
declaritive::load file ?id? ?-closed?
```

Creates a window from a file of layouts (type Glazier, &A8B), given as a RISC OS name or a Linux path. The file contains the JSON of one window, or of several as `{"windows": [...]}`. `id` names the window wanted. Without it, the file's only window, or its first, is used.

See also: [declaritive::window](#declaritivewindow), [declaritive::json](#declaritivejson).

### declaritive::json

```tcl
declaritive::json spec
```

Returns the JSON that `spec` becomes.

See also: [declaritive::load](#declaritiveload), [declaritive::validate](#declaritivevalidate).

### declaritive::validate

```tcl
declaritive::validate spec
```

Returns an empty string if Declaritive can show the spec, or a message saying what is wrong in it and where.

See also: [declaritive::json](#declaritivejson), [declaritive::bind](#declaritivebind).

### declaritive::bind

```tcl
declaritive::bind w event ?script?
```

Binds `script` to `event` in window `w`. `w` may be `*`, for every window, and `event` may be a node's id, a menu item's id, an event name, a kind, or `*`. With no script, it returns the bound script. With an empty script, it removes the binding.

```tcl
declaritive::bind $w save { declaritive::open $box -pointer }
declaritive::bind * quit { puts "bye" }
```

Errors: `wrong # args: should be "declaritive::bind window event ?script?"`.

See also: [declaritive::validate](#declaritivevalidate), [declaritive::event](#declaritiveevent).

### declaritive::event

```tcl
declaritive::event ?key?
```

Inside a bound script, returns the event being handled, as a dict with the keys `window`, `id`, `name`, `node`, `value`, `kind`, `number`, `x`, `y`, `linked` and `part`, or, when `key` is given, the value of that key. Outside a bound script it returns an empty string.

```tcl
declaritive::bind $w line { puts "typed: [declaritive::event value]" }
```

See also: [declaritive::bind](#declaritivebind), [declaritive::open](#declaritiveopen).

### declaritive::open

```tcl
declaritive::open w ?-centre? ?-pointer? ?-menu?
```

Opens the window in the centre of the screen with `-centre` (or `-center`), at the pointer with `-pointer`, or as a menu with `-menu`. A save box is usually opened with `-pointer`, as F3 opens one.

Errors: `declaritive::open: unknown option -x: should be -centre, -pointer or -menu`.

See also: [declaritive::event](#declaritiveevent), [declaritive::front](#declaritivefront).

### declaritive::front

```tcl
declaritive::front w
```

Brings the window to the front.

See also: [declaritive::open](#declaritiveopen), [declaritive::close](#declaritiveclose).

### declaritive::close

```tcl
declaritive::close w
```

Closes the window. It can be opened again.

See also: [declaritive::front](#declaritivefront), [declaritive::delete](#declaritivedelete).

### declaritive::delete

```tcl
declaritive::delete w
```

Deletes the window and its bindings. If no window that keeps the task is left, and none has an icon bar icon, the task ends.

See also: [declaritive::close](#declaritiveclose), [declaritive::get](#declaritiveget).

### declaritive::get

```tcl
declaritive::get w id ?property?
```

Returns a node's property as text, by default its `value`. With `id` empty, it returns a window property: `title`, `open`, `id`, `scroll`, `menutitle` or `wimp`. A menu item has the properties `help`, `checked`, `enabled` and `text`.

```tcl
set name [string trim [declaritive::get $w line]]
```

Errors: `no node ID in window WID`, with the error code `RISCOS 0xC0386 ...`. `ID has no property P` or `a window has no property P`, with `RISCOS 0xC0385 ...`. `Declaritive window N not known`, with `RISCOS 0xC0384 ...`.

See also: [declaritive::delete](#declaritivedelete), [declaritive::number](#declaritivenumber).

### declaritive::number

```tcl
declaritive::number w id ?property?
```

Returns a node's property as a number, by default its `value`: the index of a choice, the state of a check box, the position of a slider.

See also: [declaritive::get](#declaritiveget), [declaritive::set](#declaritiveset).

### declaritive::set

```tcl
declaritive::set w id property value
```

Sets a node's property while the window is up, and redraws or lays out the window as needed. With `id` empty, it sets a window property: `title`, `clipboard` (text offered to other programs), `paste` (asks for the clipboard's text, which arrives as a `paste` event), `saved`, `iconhelp`, `tick`, `menutitle`, `menufirst`, `openmenu`, `leafok`, `at "X Y"`, `size "W H"` or `scroll "X Y"`. A menu item accepts `checked`, `enabled`, `disabled`, `text`, `items` and `help`.

```tcl
declaritive::set $w msg text "Saved."
declaritive::set $w {} title "Notes (changed)"
declaritive::set $w autosave checked 1
```

Errors: as for [declaritive::get](#declaritiveget).

See also: [declaritive::number](#declaritivenumber), [declaritive::patch](#declaritivepatch).

### declaritive::patch

```tcl
declaritive::patch w changes
```

Sets several properties of several nodes at once. `changes` is a dict of node ids, each with a dict of properties and values, or the same in JSON. The first error stops the patch.

```tcl
declaritive::patch $w {msg {text "Done"} add {enabled false}}
```

See also: [declaritive::set](#declaritiveset), [declaritive::update](#declaritiveupdate).

### declaritive::update

```tcl
declaritive::update w spec
```

Rebuilds the window from a new spec, keeping its handle.

See also: [declaritive::patch](#declaritivepatch), [declaritive::model](#declaritivemodel).

### declaritive::model

```tcl
declaritive::model w name ?value? ?-quiet?
```

Returns the value of the window's model `name`. With `value`, sets it instead: every control that shares the model follows it, and the program receives a `model` event unless `-quiet` is given. See [Links and models](#links-and-models).

```tcl
declaritive::model $w unit mi
puts [declaritive::model $w unit]        ;# mi
```

See also: [declaritive::update](#declaritiveupdate), [declaritive::links](#declaritivelinks).

### declaritive::links

```tcl
declaritive::links w
```

Returns the window's links and models as text, one to a line.

See also: [declaritive::model](#declaritivemodel), [declaritive::press](#declaritivepress).

### declaritive::press

```tcl
declaritive::press w id ?value?
```

Performs a user's action: it clicks a button, sets an option, makes a choice, types `value` into a field followed by Return, or chooses a menu item. The bindings run before it returns. It returns the name of the event generated. It is useful for testing a program.

```tcl
declaritive::set $w line value "milk"
declaritive::press $w add
```

See also: [declaritive::update](#declaritiveupdate), [declaritive::wait](#declaritivewait).

### declaritive::wait

```tcl
declaritive::wait w id property pattern ?timeout?
```

Waits, while the windows remain responsive, until the node's property matches the glob pattern, and returns its value. `timeout` is in milliseconds, by default 5000.

Errors: `declaritive::wait: W ID PROP is "value", not pattern`, with the error code `DECLARITIVE timeout w id prop`.

See also: [declaritive::press](#declaritivepress), [declaritive::saved](#declaritivesaved).

### declaritive::saved

```tcl
declaritive::saved w path
```

Tells a save box that its file has been written to `path`, so that Declaritive can finish the transfer with the program or Filer window that received the drag. It closes the save box.

See also: [declaritive::wait](#declaritivewait), [declaritive::box](#declaritivebox).

### declaritive::box

```tcl
declaritive::box w id
```

Returns the box of the node's icon on the screen, in OS units, and its text, as the Wimp has them: `x0 y0 x1 y1 text`.

Errors: `ID has no icon of its own`.

See also: [declaritive::saved](#declaritivesaved), [declaritive::windows](#declaritivewindows).

### declaritive::text

```tcl
declaritive::text w id command ?arg ...?
```

Works on a `rich-text` or `code` node. A position is a number of characters from the start, or `end`, `caret`, `anchor` or a mark's name. [Rich text](../../declaritive/controls/05-rich-text.md) describes styles and positions.

| Command | What it does |
|---|---|
| `get ?from to?` | Returns the text, or the part between two positions |
| `insert at text ?style ...?` | Inserts `text`, in the styles named |
| `delete from to` | Deletes the text between two positions |
| `apply style from to`, `remove style from to` | Applies a style to some text, or removes it |
| `style name dict` | Sets how a style looks |
| `styles at` | Returns the styles at a position |
| `select from to`, `selection`, `selected` | Selects text; returns the selection's place; returns its text |
| `caret ?at?`, `mark name ?at?` | Returns or sets the caret or a mark |
| `length`, `see at` | Returns the number of characters; brings a position into view |
| `undo`, `redo`, `cut`, `copy`, `paste`, `toggle style` | Does what the user's keys do |

See also: [declaritive::box](#declaritivebox), [declaritive::draw](#declaritivedraw).

### declaritive::draw

```tcl
declaritive::draw w id command ?arg ...?
```

Works on the items of a `drawing` node, each named by its id or a tag. [Drawings](../../declaritive/controls/07-drawings.md) describes the items.

| Command | What it does |
|---|---|
| `create kind dict` | Adds an item, such as a `line` or a `rect`, and returns its id |
| `item id dict` | Changes some of an item's properties |
| `delete id ...` | Removes items |
| `move id dx dy`, `moveto id x y` | Moves an item by an amount, or to a place |
| `coords id n ...` | Sets an item's points |
| `raise id ?other?`, `lower id ?other?` | Changes the order of the items |
| `tag tag id`, `untag tag id` | Gives an item a tag, or takes one away |
| `action tag dict` | Sets what a tag does |
| `ids`, `find tag`, `tags id`, `at x y` | Return all the ids, those with a tag, an item's tags, and the item at a place |
| `bbox id`, `items` | Return the box around an item, and all the items as JSON |

See also: [declaritive::text](#declaritivetext), [declaritive::tree](#declaritivetree).

### declaritive::tree

```tcl
declaritive::tree w id command ?arg ...?
```

Works on the rows of a `tree` node. A list of rows is a list of dicts, or JSON. [The tree](../../declaritive/controls/04-the-tree.md) describes a row.

| Command | What it does |
|---|---|
| `rows list` | Replaces all the rows |
| `add list ?under?` | Adds rows, at the top level or in the row `under` |
| `children ?id? ?list?` | Returns the ids of a row's children, or replaces them |
| `remove id ...` | Removes rows and their children |
| `select id ...`, `selection` | Selects rows; returns the ids selected |
| `open id ?bool?` | Opens a row, or closes it when the last word is 0 |
| `reveal id` | Brings a row into view |
| `cell id key` | Returns a cell's text |

See also: [declaritive::draw](#declaritivedraw), [declaritive::windows](#declaritivewindows).

### declaritive::windows

```tcl
declaritive::windows
```

Returns the program's windows, each as a list of its handle, its id, the task's handle and its title.

See also: [declaritive::box](#declaritivebox), [declaritive::nodes](#declaritivenodes).

### declaritive::nodes

```tcl
declaritive::nodes w
```

Returns the window's nodes, in the order of the spec, each as a list of its id, its type and its value.

See also: [declaritive::windows](#declaritivewindows), [declaritive::report](#declaritivereport).

### declaritive::report

```tcl
declaritive::report text
```

Shows `text` in an error box and waits for it to be dismissed.

See also: [declaritive::nodes](#declaritivenodes), [declaritive::run](#declaritiverun).

### declaritive::run

```tcl
declaritive::run
```

Handles events until the task ends. A script does not need it at its end, since Tcl does the same there. It is intended for a script that has more to do after its windows close.

See also: [declaritive::report](#declaritivereport), [declaritive::quit](#declaritivequit).

### declaritive::quit

```tcl
declaritive::quit
```

Ends the task. It deletes the windows, discards the bindings, and calls `Wimp_CloseDown` if the task was created by the package. Typed at the prompt, it leaves the prompt unchanged.

See also: [declaritive::run](#declaritiverun), [declaritive::swi](#declaritiveswi).

### declaritive::swi

```tcl
declaritive::swi name r0 ?string ...?
```

Calls a SWI with `r0` in R0 and each string in a separate block in the following registers. It is kept for BOX's examples that call Declaritive's SWIs directly.

See also: [declaritive::quit](#declaritivequit), [declaritive::run](#declaritiverun).

### declaritive::stay

```tcl
declaritive::stay
```

Inside a script bound to `quit` or `close`, keeps the task running because it has work that is not saved. The script asks the user, and calls [declaritive::quit](#declaritivequit) if the answer is to leave. [Work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved) describes this in full. The desktop's Quit message, whose event has no `node`, still ends the task.

```tcl
declaritive::bind * quit {
    if {[declaritive::get $w "" unsaved]} { declaritive::stay; declaritive::open $ask }
}
```

See also: [declaritive::quit](#declaritivequit), [declaritive::bind](#declaritivebind).

## Links and models

A window's `links` state that one control follows another, and its `models` are named values that several controls share. Declaritive carries both out, so the script needs no binding for them. A link's table of values, its `to`, is written as JSON:

```tcl
set w [declaritive::window {
    type window id units title Units
    models {unit km}
    links {
        {when @unit set shown.text
         to {{"km": "In kilometres", "mi": "In miles"}}}
    }
    children {
        {type select id choice model unit options {
            {value km text Kilometres} {value mi text Miles}}}
        {type text id shown text "In kilometres"}
    }
}]
declaritive::bind $w unit {puts "The unit is now [declaritive::event value]"}
```

[Links and models](../../declaritive/guide/05-links-and-models.md), in the Declaritive manual, describes everything that a link may say.

## 3D views

A `view3d` node shows a 3D scene. The package `scene3d`, version 1.0, describes the scene in words:

```tcl
package require declaritive
package require scene3d
declaritive::task Cube
set w [declaritive::window {
    type window id cube title Cube padding 0
    children {{type view3d id view width 720 height 600 grow 1}}
}]
set s [scene3d::open $w view]
scene3d::do $s "sheet 30 30 colour 0.2 0.3 0.3"
scene3d::do $s "box 1 1 1 place 0 0.5 0 colour 0.8 0.2 0.1"
scene3d::do $s "turning 9 0 1 0 name cube"
scene3d::do $s "camera 2 2 4  0 0.5 0  40 play 1"
```

| Procedure | What it does |
|---|---|
| `scene3d::open w id ?frames?` | Returns the scene of the `view3d` called `id`. `w` is the window's handle. When `frames` is 1, each frame first sends an event named `step`, to which a script can be bound. |
| `scene3d::new` | Returns a scene that is in no window, for its rays and its files |
| `scene3d::do s words` | Gives the scene words, and returns the answer as a whole number |
| `scene3d::ask s words` | Does the same, and returns the answer in words |
| `scene3d::text t` | Returns `t` in double quotes, for a text or a file name among the words |
| `scene3d::close s` | Closes the scene |

[A scene in words](../../declaritive/controls/13-3d-views.md#a-scene-in-words) lists the words.

## Save boxes and dropped files

A save box lets the user save a file by dragging its icon to a directory or to another program.

1. Create it with `type save-as` and `-closed`.
2. Open it from a menu item's `dialog` property, which names the save box's id, or with `declaritive::open $box -pointer`.
3. When the user drags the icon to a directory display, or types a full path and clicks OK, the save box receives a `save` event whose value is the path to write.
4. The bound script writes the file and calls `declaritive::saved %W %v`.

```tcl
declaritive::bind $box save {
    set f [open %v w]
    puts -nonewline $f $text
    close $f
    declaritive::saved %W %v
}
```

When the receiver is another program that accepts the data in memory, the path is a temporary file that Declaritive reads and sends on after `saved`. A name without a directory, typed into the save box, is refused with the message `To save, drag the icon to a directory display.`, unless the window property `leafok` is set.

A file dropped on a window produces a `drop` event whose value is the file's path and whose number is its type, and `%y` is 0. Data sent from another program's save box arrives as a `drop` event whose value is the data itself, with `%x` its length and `%y` 1.

## The C commands

The commands above are built on the package's C half, which is part of `tclsh`. Its commands start with a capital letter and are used by the package itself:

| Command | Purpose |
|---|---|
| `declaritive::Task name` | `Wimp_Initialise` once, and the event filters; the task's handle |
| `declaritive::Closedown` | Deletes the windows and ends the task, if it was made here |
| `declaritive::Running` | The task's handle, or 0 |
| `declaritive::Create flags json` | Creates a window. Flag bit 0 creates it closed |
| `declaritive::Delete w`, `Open w flags`, `Close w` | Window operations. Open's flags: 1 centre, 2 at the pointer, 4 as a menu. |
| `declaritive::Set w id prop value`, `Get w id prop`, `Number w id prop` | Properties |
| `declaritive::Patch w json`, `Update w json`, `Validate json` | Changes and checks in JSON |
| `declaritive::Press w id value` | Performs a click and returns the event as `kind window name id value number x y flags` |
| `declaritive::ModelGet w name`, `ModelSet w name value ?quiet?`, `Links w` | Models and links |
| `declaritive::Load flags file id` | Creates a window from a file of layouts |
| `declaritive::Find name` | A window's handle by its id |
| `declaritive::Windows`, `Nodes w`, `Box w id` | Lists and boxes |
| `declaritive::Report text ?title?` | An error box |
| `declaritive::Event kind window name id value number x y ?flags?` | Called by the C half for each event; it finds and runs the binding |

Errors from these: `not a task: declaritive::task first`, with the error code `DECLARITIVE notask`, and `wrong # args: should be "declaritive::..."`.

## An example program

`!Jotter`, in the Samples directory under `Examples.Tcl`, is a complete program: a window with a field, buttons, a text area and a menu, an icon bar icon with its own menu, and a save box. Its `!Run` file is:

```text
If "<Tcl$Dir>" = "" Then Error !Tcl has not been seen: open the directory that holds it (Apps), then run !Jotter again
Tclsh <Obey$Dir>.!RunImage
```

Its `!RunImage` is a Tcl script, part of which is:

```tcl
package require declaritive
declaritive::task Jotter

set win [declaritive::window {
    type window id jotter title Jotter width 640
    menu {
        {id info text "About Jotter"}
        {id save text Save dialog jottersave}
        -
        {id clearall text "Clear the notes"}
        quit
    }
    iconbar {sprite !tcl text Jotter event iconbar menu {{id info text "About Jotter"} quit}}
    children {
        {type text id msg text "Type a line and press Return, or click Add."}
        {type input id line label Line value ""}
        {type row children {
            {type button id add text Add}
            {type button id undo text "Take back"}
        }}
        {type textarea id notes rows 8 value ""}
    }
}]
set box [declaritive::window {type save-as id jottersave title "Save notes" filetype fff name Notes} -closed]
set lines {}

proc add {} {
    global win lines
    set text [string trim [declaritive::get $win line]]
    if {$text eq {}} return
    lappend lines $text
    declaritive::set $win line value ""
    declaritive::set $win notes value [join $lines \n]
}
declaritive::bind $win add { add }
declaritive::bind $win line { add }
declaritive::bind $win iconbar { declaritive::open %W -centre }
declaritive::bind $box save {
    set f [open %v w]
    puts -nonewline $f [join $lines \n]\n
    close $f
    declaritive::saved %W %v
}
```

Because the window has an icon bar icon, closing it does not end the program. Clicking the icon opens it again, and Quit from either menu ends the program.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
- [The one loop](10-the-event-loop.md)
- [The event loop](../language/12-events.md)
- [The wimp package](06-the-wimp-package.md), for driving other programs' windows

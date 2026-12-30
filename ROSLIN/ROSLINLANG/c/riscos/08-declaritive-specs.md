# Declaritive specs

A spec is the JSON text that describes a Declaritive window, which is the window itself and a tree of *nodes* inside it. This chapter lists everything a spec can contain: the window's properties, menus, save boxes, the properties every node has, the containers that lay nodes out, the controls, canvases and surfaces, the panes around a window, links and models, and the properties a program can set and read while it runs. [Declaritive](07-declaritive.md) describes the C calls. The book [Declaritive and !Glazier](../../declaritive/README.md) shows each control at work with a picture and an example, and explains how to draw a window in `!Glazier` and have its JSON written for you.

## The text

A spec is JSON, relaxed in three ways for writing it inside a C string:

- strings may be in single quotes as well as double: `{'type':'button'}`;
- comments, `//` to the end of the line and `/* ... */`, are allowed;
- a `\u` escape from `\u0080` to `\u00FF` is that byte of the desktop's Latin-1 alphabet, and higher ones are UTF-8.

Sizes are in OS units, two to a desktop pixel. A colour is `"#RRGGBB"`, or a number `&BBGGRR00`.

## The window

```json
{ "type": "window", "id": "units", "title": "Units", "body": { "type": "stack", "children": [] } }
```

| Property | Default | Meaning |
|---|---|---|
| `id` | `window` | The window's name, in events and to other tasks |
| `title` | | The title bar's text |
| `body` | | The node the window shows, or `children`, which are placed in a stack |
| `resizable` | true | A size icon. The body is laid out again at the new size, and scrolls when the window is smaller than it |
| `closable` | true | A close icon |
| `width`, `height` | 0 | The size to open at, if bigger than the smallest that holds the body |
| `padding` | 16 | Between the window's edge and the body |
| `menu` | | The menu that Menu opens over the window |
| `iconbar` | | An icon bar icon: `{"sprite", "text", "event", "menu", "side"}`; `side` is `right`, or `left` for one among the discs |
| `fit` | false | As big as what it holds, following it as it changes, with no size icon |
| `scrollbar` | true | `false` for a resizable window with no vertical scroll bar |
| `tick` | 0 | Centiseconds between `tick` events; 0 for none |
| `keys` | false | Keys that no field uses are sent to the program as `key` events |
| `open` | true | Open the window when it is created |
| `toolbar` | | A node shown as a toolbar across the top |
| `left`, `right`, `bottom` | | Nodes shown as panes against the window's sides and foot |
| `links`, `models` | | Relations between nodes, and named values: see below |

A spec that is not a window is treated as a window's body. Two nodes with the same `id` in one spec are rejected.

## Menus

A menu is a list of items. An item is one of:

- `{"id": "save", "text": "Save", "event": "save", "checked": false, "enabled": true, "items": [...]}`, where `items` defines a submenu;
- a string, which is both its id and its text;
- `"-"`, a dotted line after the previous item.

Choosing an item sends an event named by its `event`, or by its id if it has none. An item and a button that do the same thing may have the same `event`. An item with `"dialog": "saveas"` has the window of that id, a save box, as its submenu. An item whose id is `quit` ends the program. Adjust keeps the menu open.

```c
#define MENU "[{'id':'info','text':'Info'},{'id':'save','text':'Save','dialog':'saveas'},'-',{'id':'quit','text':'Quit'}]"
```

## Save boxes

```json
{ "type": "save-as", "id": "saveas", "filetype": "fff", "name": "Untitled" }
```

This is a save box as RISC OS's Style Guide draws it, with the file's icon, its name in a field, Cancel and OK. Declaritive handles the protocol. Dragging the icon to a directory display or another application's window, or clicking OK with a full pathname, sends the program a `save` event with the pathname to write. The program then writes the file and calls `dk_saved()`. A leaf name alone with OK is answered "To save, drag the icon to a directory display."

| Property | Default | Meaning |
|---|---|---|
| `id` | `saveas` | The box's id, and the prefix of its nodes' ids |
| `title` | `Save as` | The title bar's text |
| `filetype` | `fff` | The file type, in hexadecimal: the icon shown, and the type the receiver is told |
| `name` | `Untitled` | The name the box starts with |
| `event` | `save` | The save event's name |
| `width` | 400 | The name field's width |

The box's nodes are `ID/icon`, `ID/name`, `ID/cancel` and `ID/ok`. Set `ID/name`'s `value` to name the document before the box opens.

## Every node

| Property | Meaning |
|---|---|
| `type` | What the node is |
| `id` | Its name. One is generated from its position (`units/body/2`) when it has none |
| `event` | The name its events have; without one, the kind's (`click`, `change`) |
| `hidden` | Not shown, and taking no room |
| `enabled`, `disabled` | Shaded, and not answering clicks |
| `grow` | A weight: how much of the room left over it takes, along its container |
| `align` | `start`, `centre`, `end` or `fill`, across its container |
| `width`, `height` | At least this big (also `minWidth`, `minHeight`) |
| `maxWidth`, `maxHeight` | At most this big |
| `help` | The text `!Help` shows for it |
| `label`, `labelPosition` | A control's label: in a form's first column, else to its left, or above it with `"labelPosition": "above"` |
| `span` | In a form, across both columns |
| `row`, `column`, `rowSpan`, `columnSpan` | In a grid, its cell, from 1, and how many it covers |
| `model` | The model it shows and changes |

## Containers

| Type | Lays its children out | Its own properties |
|---|---|---|
| `stack` (`column`) | Top to bottom | `padding`, `gap` (8) |
| `row` | Left to right; with nothing growing, its `align` places them | `padding`, `gap`, `label`, `columns` |
| `grid` | In columns, each as wide as its widest cell. A child may name its cell; the others take the free ones in order | `columns` (2), `gap` |
| `form` | Top to bottom, each label in a first column, so that the controls line up | |
| `card` (`group`) | In a box with a title, top to bottom | `title` |
| `tabs` | One at a time, under a row of tabs. With `wrap`, tabs that do not fit are placed on another row | `tabs`: `[{"value", "text", "content"}]`, `value`, `wrap` |
| `split` | Side by side, with a bar between each two that the user drags | `sizes`: a width for each child; `padding` |
| `fold` | Its `content` shown or hidden under a heading | `text`, `open`, `content` |
| `toolbar` | As a row, with tool buttons close together | |
| `properties` | A pane of rows, like ROSAPPS' properties pane | `rows` |
| `cards` (`gallery`) | Tiles, as many to a row as the width holds | `tileWidth`, `gap` (16) |
| `tile` (`item`) | A card clicked as a whole: a picture, a title, text, then its children | `title`, `text`, `sprite`, `value`, `checked`, `width` (280) |

A row with a `label` has several controls for one label, and in a form its label is in the first column. Rows with `"columns": "shared"` in one container have the same columns, so their cells line up.

In a form, other containers, headings, dividers, text without a label, tables and canvases span both columns.

## Controls

| Type | What it is | Its own properties | Its events |
|---|---|---|---|
| `text` (`label`) | Text; a line for each `\n`. With `"wrap": true` it wraps to the width it is given | `text`, `wrap` | |
| `heading` | Text in the heading font | `text`, `wrap` | |
| `link` | Blue text that can be clicked | `text`, `href` | click, the value its `href` |
| `badge` | Text in a box. With `"align": "fill"` the box fills the available room | `text`, `label` | |
| `button` | An action button | `text`, `default` (Return presses it), `cancel` (Escape), `sprite` | click |
| `checkbox` (`switch`, `option`) | An option button | `text`, `checked` | change: `1` or `0` |
| `radio-group` | Radio buttons, one chosen | `options`, `value`, `orientation` (`horizontal`) | change: the value |
| `input` | A writable field, 200 wide, or `chars` characters wide | `value`, `chars`, `maxLength` (255), `password`, `live`, `more` | submit on Return; change as typed, with `live`; click on the `...` button of `more` |
| `number-input` | A field with arrows | `value`, `min`, `max`, `step` | change |
| `slider` | A bar dragged to a value | `value`, `min` (0), `max` (100), `step`, `colour` | change |
| `progress` | A bar | `value`, `min`, `max`, `colour` | |
| `select` | A field with a pop-up menu | `options`, `value` | change |
| `list-box` | A list, one chosen | `options`, `value`, `rows` (5) | change; click on a double-click |
| `table` | Rows of columns | `columns`: `[{"key", "title", "width", "grow", "align"}]`, `rows`: `[{"id", key: text ...}]`, `visibleRows` | change: the row's id; click on a double-click |
| `textarea` | Text in a box, wrapped | `value`, `rows` (4) | |
| `image` | A sprite from the desktop's pool | `sprite`, `width`, `height` | click |
| `canvas` | A picture drawn from commands | `width`, `height`, `commands` | canvas: `x`, `y` |
| `surface` | An area the program draws in | `width` (320), `height` (200) | pointer, key, resize, drop |
| `view3d` | A 3D picture: see [3D views](07-declaritive.md#3d-views) | a surface's, and `samples` (4) | pointer, key, resize |
| `tool-button` | A picture in a button's border | `sprite`, `toggle`, `pressed`, `group`, `shows` | click; change for a toggle or group |
| `colour` | A swatch and its value; a click opens the colour picker | `value` (`#RRGGBB`) | change |
| `divider` | A line across, or between groups in a row | | |
| `spacer` | Room that grows | `grow` (1) | |

`options` is a list of strings, or of `{"value", "text"}`. When set as a property at run time, it is one option to a line, either `value=text` or the text alone. A `list-box` option may also have a `font`, in which its row is drawn.

A list, table or text area with more rows than it shows has a scroll bar. Setting `scroll` sets the first row shown (`end` for the last page), and setting `selected` or `value` brings the chosen row into view.

## Trees, text, drawings and tiles

These five are ROSLIN's own. Each is a window inside the window, with its own scroll bars, and each has a chapter in [Declaritive and !Glazier](../../declaritive/README.md) with an example, all its properties and its events.

| Type | What it is | The main properties | Its events |
|---|---|---|---|
| [`tree`](../../declaritive/controls/04-the-tree.md) | Rows in rows, with columns, sorted, dragged and reordered | `rows`, `columns`, `multiple`, `drag`, `reorder`, `visibleRows` | change: the row chosen; click: a double click; `.open`, `.close`, `.lazy`, `.sort`, `.menu`, `.move`, `.drop` |
| [`rich-text`](../../declaritive/controls/05-rich-text.md) | Text with styles, typed in and undone | `text`, `content`, `styles`, `visibleLines`, `readOnly` | change: the text; `.select` |
| [`code`](../../declaritive/controls/06-source-code.md) | The text of a program, with line numbers, the language's colours, notes and breakpoints | `lineNumbers`, `syntax`, `notes`, `margin`, `brackets` | change: the length is the number; `.margin`, `.offer` |
| [`drawing`](../../declaritive/controls/07-drawings.md) | Lines, shapes, text and sprites, clicked and dragged | `items`, `extent`, `actions` | click: the item; `.moved` |
| [`tiles`](../../declaritive/controls/09-tiles-and-cards.md) | Pictures with names, as many to a row as fit | `items`, `tileWidth`, `pictureSize`, `drag` | click, change, `.moved`, `.dropped` |

The program changes them with `dk_set()`, using properties that specify what to do:

```c
dk_set(w, "files", "add", "{'id':'new','text':'Notes'}");
dk_set(w, "notes", "insert", "{'at':'end','text':'Done\\n','styles':['bold']}");
dk_set(w, "board", "move", "ring 16 0");
```

An event whose name ends in a word after a dot concerns a part of the control. Bit 1 of its `flags` is set.

## Pictures and states

ROSLIN also has `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `icon-button`, `sprite-row`, `lamp` and `parts-bar`. They are described in [Picture widgets](../../declaritive/controls/11-picture-widgets.md). `document` shows a page of Markdown for reading, as [Documents](../../declaritive/controls/12-documents.md) describes, and `view3d` shows a scene in 3D, as [3D views](../../declaritive/controls/13-3d-views.md) describes.

## Canvas commands

A canvas's `commands` is a list of drawing commands, drawn in order, with coordinates from the canvas's top left and y counting down:

| `op` | Properties |
|---|---|
| `clear` | `colour` |
| `fill`, `rect` | `x`, `y`, `w`, `h`, `colour` |
| `line` | `x`, `y`, `x2`, `y2`, `colour` |
| `polyline` | `points`: `[x0, y0, x1, y1, ...]`, `colour` |
| `circle`, `disc` | `x`, `y`, `r`, `colour`: an outline, or filled |
| `text` | `x`, `y`, `text`, `colour` |

The program sets `commands` again whenever the picture changes.

## Surfaces

A `surface` is a child window without furniture, laid out like any node and growing in both directions. Its picture belongs to the program. The window handle (`dk_get(w, id, "window")`) is used for drawing in it with `riscos_wimp.h`, or for binding an engine's picture or a game pane to it. It reports these events:

| Event | When | `value` |
|---|---|---|
| pointer | Select or Adjust on it, a drag, its end | `press X,Y`, `double X,Y`, `drag X,Y`, `move X,Y`, `release X,Y`, in OS units from its top left; buttons in `number` |
| key | A key while it has the caret | the code in `number` |
| resize | Laid out at a new size, and when first shown | `size W,H` |
| drop | A file dropped on it | the path |

## Panes around a window

A window's `toolbar` is a node shown across its top, inside it. `left`, `right` and `bottom` are nodes shown in panes against the window's frame, outside it, which move with it. Where the screen has no room for a pane there, it folds in over the work area. A pane's nodes belong to the window, so their events carry the window's handle and they are set by their ids. Hiding a pane's node closes the pane. A toggle tool button with `"shows": "<id>"` shows and hides a pane.

A `left` or `right` with `"resizable": true` is made wider or narrower by dragging its inner edge, between its `minWidth` and `maxWidth`. The program then receives a change event named `ID.width`, with the width as its number.

Tool buttons show a sprite from the desktop's pool, 56 OS units square. Declaritive supplies a set that every program may name: `rs_new`, `rs_save`, `rs_print`, `rs_cut`, `rs_copy`, `rs_paste`, `rs_undo`, `rs_redo`, `rs_zoomin`, `rs_zoomout`, `rs_grid`, `rs_props`, `rs_info`, and tools such as `rs_select`, `rs_pen`, `rs_line`, `rs_rect`, `rs_ellipse`, `rs_text`, `rs_fill`, `rs_eraser`.

## Properties panes

A `properties` node is a pane of rows, which the program sets as a whole, as JSON, whenever what it describes changes:

| A row with | Is | Its event |
|---|---|---|
| `heading` | A heading | |
| `label` and `text` | A value shown | |
| `value` | A field | submit |
| `options` and `value` | A pop-up menu | change |
| `checked` | An option button | change |
| `colour` | A swatch | change |
| `button` | An action button; with `sprite`, that picture alone (give it `help`) | click |
| `divider` | A line | |
| `type` | Any node | its own |

Setting `rows` again with rows of the same shape shows the new values in place.

The rows wrap and flow to the pane's width, so nothing in them is cut off. At a window's side the pane has a scroll bar when its rows are taller than it, and its edges are dragged to make it wider or narrower. The program then receives a change event named `ID.width`, with the width in OS units as its number (bit 1 of its flags is set, because the event concerns the pane, not its value). Keep the width, and supply it as the pane's `width` the next time. The value `0` selects the width that suits the desktop's font.

## Links and models

A window may declare relations between its nodes, which Declaritive carries out by itself. The program is still told of every change.

```json
"links": [
  { "when": "soundon.checked", "set": "soundlevel.enabled" },
  { "when": "soundlevel", "set": "soundwhat.text", "to": "Volume {}%" },
  { "when": "reset!click", "press": "defaults" } ]
```

| Key | Meaning |
|---|---|
| `when` | The trigger: `ID.PROP`, `ID` (its value), `ID!EVENT`, or `@MODEL` |
| `is`, `isnot` | Fire only when the new value is, or is not, this |
| `set` | `ID.PROP`, `ID`, `.PROP` for the window's own, or `WINDOW:ID.PROP` |
| `press` | `ID` or `WINDOW:ID`: what a click on it would do |
| `report` | An event name: the program receives a click event of that name |
| `to` | The value given: the trigger's own; `"!"` its opposite; a text with `{}` for the value; an object to look the value up in, `"*"` for the rest; any other text |
| `quiet` | The change produces no event itself |

A link fires when its trigger takes a new value by any means. Within one chain of changes each link fires once at most, and a chain stops eight links deep. An event made by a link has `DK_LINKED` in its flags.

```json
"models": { "tint": "none", "task.units": "km" }
```

A *model* is a named value. Each node with `"model": "tint"` shows it. When the user changes the node, the model changes, every other node bound to it follows, and the program receives one `model` event. A model whose name starts `task.` is shared by all the program's windows. `dk_model_set()` and `dk_model_get()` set and read one.

## The clipboard

Setting a window's `clipboard` property copies text to the desktop's clipboard (`dk_clipboard()`), and setting `paste` asks for the clipboard's text (`dk_paste()`), which arrives as a `paste` event on a null event.

## Properties at run time

`dk_set()` sets any of these on a node: `text`, `label`, `value`, `checked`, `enabled`, `disabled`, `hidden`, `visible`, `title`, `options`, `selected` (an index), `scroll`, `min`, `max`, `step`, `colour`, `help`, `event`, `sprite`, `width`, `height`, `grow`; a surface's `bind`; a tool button's `pressed`, `toggle` and `group`; a canvas's `commands`; a table's `rows` and `columns`; a properties pane's `rows`. On the window itself, with the id `""`, it sets `title`, `tick`, `clipboard`, `paste`, and a save box's `saved`.

`dk_get()` reads `value`, `text`, `label`, `title`, `checked`, `hidden`, `enabled`, `selected`, `scroll`, `count` (of options or rows), `type`, `min`, `max`, `x`, `y`, `width`, `height` (where the node was laid out) and a surface's `window`.

## See also

- [Declaritive](07-declaritive.md)
- [Declaritive and !Glazier](../../declaritive/README.md)
- [Tutorial: a desktop application](../guide/07-tutorial.md)

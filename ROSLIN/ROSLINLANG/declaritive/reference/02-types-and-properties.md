# Every type and its properties

A property that is omitted has the value shown in brackets, if there is one. Sizes are in OS units.

## The window

| Property | What it is |
|---|---|
| `type` | `window`. `save-as` is a [save box](../guide/06-menus-save-boxes-and-files.md#the-save-box) |
| `id` | its name (`window`) |
| `title` | the title bar's text |
| `body`, or `children` | its contents. `children` are placed in a stack |
| `width`, `height` | the size at which it opens, if that is larger than the minimum |
| `padding` | the space between the window's edge and the body (16) |
| `resizable` | a size icon and a scroll bar (true) |
| `scrollbar` | false: no vertical scroll bar in a window that is resizable (true) |
| `plain` | true: the work area is filled with its colour alone, without the theme's tile. This is for a window whose pictures are redrawn often, where the tile under them costs more to draw than they do (false) |
| `toggleSize` | true: the window has the toggle-size icon, for a window whose content does not scroll with it. One click expands the window to the whole screen, and another restores its previous size and position. The window has no horizontal scroll bar and no size icon, so a [`size-grip`](#a-size-grip) in its contents acts as its size icon (false) |
| `minWidth` | The least width, in OS units, that the window can be given, though its toolbar or foot pane is wider and is then cut off at the window's edge. For a program that hides some of its buttons in a narrow window: it hears of the new size only after the window has it. |
| `fit` | the window is the size of its contents and follows them, with no size icon (false) |
| `closable` | a close icon (true) |
| `open` | it opens when it is created (true) |
| `toolbar`, `left`, `right`, `bottom` | [bars and panes](../guide/03-bars-panes-and-splits.md), each a node |
| `menu`, `menuTitle` | [the menu](../guide/06-menus-save-boxes-and-files.md#menus), and its title (the window's) |
| `iconbar` | [an icon on the icon bar](../guide/06-menus-save-boxes-and-files.md#the-icon-bar) |
| `models`, `links` | [links and models](../guide/05-links-and-models.md) |
| `tick` | centiseconds between its `tick` events (0, for none) |
| `keys` | keys that no field uses are sent as `key` events (false) |

With an `id` of `""`, Set and Get apply to the window. Besides its `title`, the program may set `unsaved`, `saved` and `clipboard`, which [Menus, save boxes and files](../guide/06-menus-save-boxes-and-files.md) describes.

## Every node

| Property | What it is |
|---|---|
| `id` | its name. If it has none, one is made from its position |
| `event` | its events' name. Without one they are named after their kind |
| `hidden` | not shown, and takes no room (false) |
| `enabled` | false: shaded, and does not respond (true) |
| `help` | the text that interactive help shows for it |
| `grow` | its share of the spare room along its container (0) |
| `align` | `start`, `centre`, `end` or `fill`, across its container |
| `width`, `height` | at least this large |
| `maxWidth`, `maxHeight` | at most this large (0, for no limit) |
| `span` | in a form, it extends across both columns |
| `row`, `column`, `rowSpan`, `columnSpan` | its cell in a grid |
| `model` | the model that it shares its value with |

A field, slider, progress bar, choice, list, table or text area also has a `label`, which is placed in a form's first column, and elsewhere before the control. `"labelPosition": "above"` places it above the control.

## Containers

| Type | Its children are placed | Its own properties |
|---|---|---|
| `stack`, or `column` | one below another | `gap` (8), `padding` |
| `row` | side by side | `gap`, `padding`, `label`, `columns` (`shared`) |
| `form` | one below another, labels lined up | `gap`, `padding` |
| `grid` | in cells | `columns` (2), `gap` |
| `card`, or `group` | in a box | `title`, `ground` |
| `tabs` | one page at a time | `tabs`, each with a `value`, `text` and `content`; `value`; `wrap` |
| `split` | side by side, with bars between them that can be dragged | `sizes`, `padding` |
| `toolbar` | as a row, for a window's `toolbar` | |
| `properties` | [rows about one thing](../controls/10-properties-panes.md) | `rows` |
| `cards`, or `gallery` | [tiles, flowing to the width](../controls/09-tiles-and-cards.md#cards) | `tileWidth`, `gap` (16) |
| `fold` | shown and hidden in place | `text`, `open`, `content` |
| `divider`, `spacer` | (none) a line; room that grows | |

See [Arranging a window](../guide/02-arranging-a-window.md).

## Controls

| Type | Its own properties | Its events |
|---|---|---|
| `text`, or `label` | `text`, `wrap` | |
| `heading` | `text`, `wrap` | |
| `badge` | `text` | |
| `link` | `text`, `href` | click: the `href` |
| `button` | `text`, `default`, `cancel`, `sprite` | click |
| `checkbox`, or `option`, `switch` | `text`, `checked` | change: `1` or `0` |
| `radio-group` | `options`, `value`, `orientation` (`horizontal`, or else down) | change: the value |
| `input`, or `field` | `value`, `chars`, `maxLength` (255), `password`, `live`, `more` | submit; change with `live`; click on the `...` of `more` |
| `number-input` | `value`, `chars`, `min`, `max`, `step` | change |
| `slider` | `value`, `min` (0), `max` (100), `step`, `colour` | change |
| `progress` | `value`, `min` (0), `max` (100), `colour` | |
| `select` | `options`, `value` | change |
| `list-box`, or `list` | `options`, `value`, `rows` (5) | change |
| `textarea` | `value`, `rows` (4) | |
| `colour` | `value` | change: `#RRGGBB` |
| `tool-button` | `sprite`, `toggle`, `pressed`, `group`, `shows`, `width`, `height` (56) | click; change with `toggle` or `group` |
| `image` | `sprite`, `width`, `height` | click |

An `options` is a list of texts, or of objects with a `value` and a `text`. In a `list-box` an option may also have a `font`.

## Lists, text and drawings

| Type | Its own properties | Its events | Described in |
|---|---|---|---|
| `table` | `columns`, `rows`, `value`, `visibleRows` | change: the row's id | [Lists and tables](../controls/03-lists-and-tables.md) |
| `tree` | `rows`, `columns`, `header`, `value`, `multiple`, `visibleRows`, `rowHeight`, `indent`, `sort`, `menu`, `drag`, `reorder`, `into`, `drop` | change, click, and `.open`, `.close`, `.lazy`, `.sort`, `.menu`, `.move`, `.drop` | [The tree](../controls/04-the-tree.md) |
| `rich-text` | `text`, `content`, `styles`, `font`, `size`, `visibleLines`, `readOnly`, `undo`, `selectEvents` | change, and `.select` | [Rich text](../controls/05-rich-text.md) |
| `code` | as `rich-text`, and `lineNumbers`, `firstLine`, `tabWidth`, `indents`, `brackets`, `wrapIndent`, `syntax`, `notes`, `margin` | change, with the text's length, and `.select`, `.margin`: the line, `.offer`: the text chosen | [Source code](../controls/06-source-code.md) |
| `document` | `text`, `file`, `base`, `size`, `visibleLines`, `edit` | `.link`: the address, `.click`, `.select`: the length, and with `edit` `.edit`, `.choose`, `.refused` | [Documents](../controls/12-documents.md) |
| `drawing` | `items`, `extent`, `background`, `actions` | click, `.moved` | [Drawings](../controls/07-drawings.md) |
| `tiles` | `items`, `tileWidth`, `pictureSize`, `columns`, `visibleRows`, `drag`, `scrolls` | click, change, `.moved`, `.dropped` | [Tiles and cards](../controls/09-tiles-and-cards.md) |
| `tile`, or `item` | `title`, `text`, `sprite`, `value`, `checked`, `children` | click | [Tiles and cards](../controls/09-tiles-and-cards.md#cards) |
| `canvas` | `commands` | canvas: the position | [Canvases and surfaces](../controls/08-canvases-and-surfaces.md) |
| `surface` | `painter`, `commands`, `bind` | pointer, key, resize, drop | [Canvases and surfaces](../controls/08-canvases-and-surfaces.md#a-surface) |
| `view3d` | `samples`, `scene` | pointer, key, resize | [3D views](../controls/13-3d-views.md) |

A property that can only be set or read once the window has been created, such as a tree's `add` and `reveal`, is described in the chapter named.

## A size-grip

| Type | Its own properties | Its events | Described in |
|---|---|---|---|
| `size-grip` | `size` (as wide as a scroll bar) | | |

This is a window's size icon, placed in the window's own content. A drag with Select resizes the window as a drag of the size icon does. It is for a window with `toggleSize`, which has no horizontal scroll bar to carry the icon. It has no value.

## Pictures

| Type | Its own properties | Its events |
|---|---|---|
| `picture`, `picture-card` | `picture`, `title`, `pictureHeight`, `checked`, `value` | click |
| `picture-grid` | `items`, `value`, `cardWidth` (380), `columns`, `aspect`, `pictureHeight`, `visibleRows`, `style` | change |
| `sections` | `items`, each with a `value`, `text`, `picture` and `shows`; `value` | change |
| `swatches` | `colours`, `value`, `picker` (true), `size` (60), `columns` | change |
| `icon-button` | `picture`, `size` (56) | click |
| `sprite-row` | `sprite`, `text`, `children` | |
| `lamp` | `state`, `size` (32) | |
| `parts-bar` | `parts`, `max` | |

They are described in [Picture widgets](../controls/11-picture-widgets.md).

## Which are ROSLIN's own

RISC OS 5's Declaritive module has the containers and the controls above, together with `table`, `canvas`, `surface`, `cards` and `tile`. It does not have `tree`, `rich-text`, `code`, `document`, `drawing`, `view3d`, `tiles`, `size-grip`, `fold` or the pictures, and a `split`'s bars do not move there. A window that is to be shown on both systems must use only the rest.

## See also

- [Declaritive and the Toolbox](../controls/01-declaritive-and-the-toolbox.md)
- [Parts, properties and keys](../glazier/07-parts-properties-and-keys.md), for the words that `!Glazier` has for these

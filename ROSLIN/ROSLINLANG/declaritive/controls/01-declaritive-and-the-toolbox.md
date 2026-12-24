# Declaritive and the Toolbox

The RISC OS Toolbox has gadgets, and Declaritive has nodes. This chapter compares them, for a programmer who knows the Toolbox, and then lists the controls for which the Toolbox has no gadget. The rest of this part of the book describes those controls.

## Each gadget, and what to use

| Toolbox gadget | In Declaritive |
|---|---|
| Action Button | `button`, with `default` and `cancel` for the two special ones |
| Option Button | `checkbox` |
| Radio Button | `radio-group`, one node for the whole set |
| Labelled Box | `card` |
| Label | `text` or `heading`, or a control's own `label` |
| Display Field | `badge`, or a `text` |
| Writable Field | `input` |
| Number Range | `number-input` |
| Adjuster Arrow | part of `number-input` |
| Slider | `slider`, and `progress` for one that the user cannot change |
| String Set, Pop-up Menu | `select` |
| Button, Tool Action | `tool-button`, `icon-button`, `image` |
| Draggable | an item of a `drawing`, or a tile, with `"drag": true` |
| Scroll List | `list-box` |
| Text Area | `textarea` to show text, `rich-text` to edit it, `code` for a program |
| Scrollbar | none is needed, because a control scrolls itself |
| Tabs | `tabs` |
| Tree View | `tree` |

The other Toolbox objects have equivalents too. A Menu is a window's `menu`, an Iconbar icon is its `iconbar`, a SaveAs box is a `save-as`, a Colour Dialogue is a `colour` or `swatches`, and a Toolbar is a window's `toolbar`, `left`, `right` or `bottom`. A Window's template is a [file of layouts](../guide/06-menus-save-boxes-and-files.md#windows-in-files).

There are two large differences. A gadget has a position and a size in its template, whereas a node has neither, because it is [arranged](../guide/02-arranging-a-window.md). A Toolbox event is a number that the template assigns, whereas a Declaritive event is a name.

## What the Toolbox lacks

| Control | What it is | Described in |
|---|---|---|
| `table` | rows of columns with titles, each column with its width and alignment | [Lists and tables](03-lists-and-tables.md) |
| `tree` | the Tree View's nested rows, and also columns, bars, sorting, rows supplied when they are opened, reordering and dragging between trees | [The tree](04-the-tree.md) |
| `rich-text` | text in many styles, which can be typed, undone, searched and marked | [Rich text](05-rich-text.md) |
| `code` | the text of a program, with line numbers, words coloured by the language, notes under lines, breakpoints and a list for completing a word | [Source code](06-source-code.md) |
| `document` | a page of Markdown to read, with links, tables, pictures and diagrams | [Documents](12-documents.md) |
| `drawing` | lines, shapes, text and sprites that are clicked and dragged as objects | [Drawings](07-drawings.md) |
| `canvas`, `surface` | an area that the program draws in | [Canvases and surfaces](08-canvases-and-surfaces.md) |
| `view3d` | a 3D picture, still or moving | [3D views](13-3d-views.md) |
| `tiles` | pictures with names, as many to a row as fit, which can be chosen and dragged | [Tiles and cards](09-tiles-and-cards.md) |
| `cards`, `tile` | cards of text and controls, which flow to the window's width | [Tiles and cards](09-tiles-and-cards.md) |
| `properties` | a pane of rows that shows what is chosen and changes it | [Properties panes](10-properties-panes.md) |
| `picture`, `picture-card`, `picture-grid` | pictures, and a choice among them | [Picture widgets](11-picture-widgets.md) |
| `sections` | a window's pages as a list of icons at its side | [Picture widgets](11-picture-widgets.md) |
| `swatches`, `colour` | a choice of colour | [Picture widgets](11-picture-widgets.md), [The simple controls](02-the-simple-controls.md) |
| `lamp`, `parts-bar`, `badge`, `progress` | a state, a share, a word and an amount | [Picture widgets](11-picture-widgets.md), [The simple controls](02-the-simple-controls.md) |
| `fold` | a part of the window that opens in place | [Picture widgets](11-picture-widgets.md) |
| `split` | parts side by side, with bars between them that can be dragged | [Bars, panes and splits](../guide/03-bars-panes-and-splits.md) |
| `stack`, `row`, `form`, `grid` | the containers that arrange the rest | [Arranging a window](../guide/02-arranging-a-window.md) |

Besides the controls, every window has these features, which have no equivalent in the Toolbox:

- The layout, which follows the font, the theme and the window's size.
- [Links and models](../guide/05-links-and-models.md).
- Side panes and splits that the user can widen.
- Scroll bars that appear only while they are needed.
- One set of calls for every language, and a way for a script to press and read any control.

## What Declaritive lacks

A `list-box` has one choice only, so a list that allows several choices is a `tree` with `"multiple": true`. There is no control that combines a pop-up list with a field for typing. A Text Area in the Toolbox can be typed in, but `textarea` here only displays text, so use `rich-text` instead. The Toolbox's Font Dialogue, Print and Scale boxes have no node. A program creates its own window for those, or uses the ones that the desktop provides.

## See also

- [Every type and its properties](../reference/02-types-and-properties.md)
- [Parts, properties and keys](../glazier/07-parts-properties-and-keys.md), for the names that `!Glazier` gives them

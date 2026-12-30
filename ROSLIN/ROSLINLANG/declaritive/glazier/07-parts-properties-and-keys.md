# Parts, properties and keys

## The parts

These tables list each part, the [type](../reference/02-types-and-properties.md) that it has in the file, and the properties that are specific to it.

### Arrange

| Part | Type | Its properties | What it is |
|---|---|---|---|
| Stack | `stack` | Between them, Margin | Its children one below another |
| Row | `row` | Label, Lines up with other rows, Between them, Margin | Its children side by side. *Lines up with other rows* makes it share its columns with the rows beside it |
| Form | `form` | Between them, Margin | One below another, with the labels lined up |
| Grid | `grid` | Columns, Between them | Cells, with Row, Column and spans on each child |
| Group box | `card` | Title | A frame with a title |
| Tabs | `tabs` | Tab titles, Page shown, More rows if needed | Pages, one shown at a time |
| Side by side, dragged | `split` | Margin | Two parts with a bar between them that can be dragged |
| Space | `spacer` |  | Space between two items |
| Line | `divider` |  | A line across, or down in a row |

### Controls

| Part | Type | Its properties | What it is |
|---|---|---|---|
| Button | `button` | Text, Return presses it, Escape presses it, Picture |  |
| Text | `text` | Text, Label, Goes on to more lines | Words that the program can set |
| Heading | `heading` | Text, Goes on to more lines |  |
| Text in a box | `badge` | Text, Label | A text in a sunken box |
| Field | `input` | Label, Value at first, Characters wide, Most characters, For a password, Says each key typed | One line of typed text. *Says each key typed* sends an event for each key, not only when the field is left |
| Number | `number-input` | Label, Value at first, Least, Most, Step | A number with arrows |
| Option | `checkbox` | Text, Ticked at first | A tick |
| Radio buttons | `radio-group` | Label, Choices, Chosen at first, They go | One of a few, all shown |
| Choice | `select` | Label, Choices, Chosen at first | One of several, from a menu |
| Slider | `slider` | Label, Value at first, Least, Most, Step |  |
| Progress bar | `progress` | Label, Value at first, Least, Most | The program sets it |
| Colour | `colour` | Label, Colour at first | A swatch that opens the colour picker |
| Toolbar button | `tool-button` | Picture, Stays pressed in, One of the group, Shows and hides | A picture, for a toolbar. Buttons with the same *One of the group* allow only one to be pressed in at a time. *Shows and hides* names a pane or another item |

### Lists

| Part | Type | Its properties | What it is |
|---|---|---|---|
| List | `list-box` | Label, Lines, Lines shown, Chosen at first | Lines, one of which is chosen |
| Table | `table` | Columns, Rows shown | Rows with columns. [Lists and tables](../controls/03-lists-and-tables.md) |
| Tree | `tree` | Columns, Rows shown, Has titles, Several may be chosen | Nested rows. [The tree](../controls/04-the-tree.md) |
| Tiles | `tiles` | Tiles, Tiles to a row, Rows shown, Tile's width, Picture's size, Can be dragged, Window's scroll bar | Pictures with names, as in a launcher. [Tiles](../controls/09-tiles-and-cards.md). *Window's scroll bar* is for tiles that are the window's only contents |
| Text to read | `textarea` | Label, Text at first, Lines shown | Text that wraps, which the program sets |
| Text to edit | `rich-text` | Lines shown, Numbers its lines, Keeps the indent, Shows pairs of brackets, Characters to a tab, Indents a long line's rest, Has a column for marks | Styled text that the user types. [Rich text](../controls/05-rich-text.md) |
| Source code | `code` | Lines shown, Numbers its lines, Keeps the indent, Shows pairs of brackets, Characters to a tab, Has a column for marks | The text of a program. [Source code](../controls/06-source-code.md) |

### Pictures

| Part | Type | Its properties | What it is |
|---|---|---|---|
| Picture | `image` | Picture | A sprite |
| Surface | `surface` | Painted by | A picture that the program draws. [Surfaces](../controls/08-canvases-and-surfaces.md) |
| 3D view | `view3d` | Scene file | A picture with depth, shown from a scene file or made by the program. Drop the file on the window. *Edit the scene...* opens the file in `!Diorama`. [3D views](../controls/13-3d-views.md), [Making a scene by hand](../controls/14-making-a-scene.md) |
| Drawing | `drawing` |  | Items that are clicked and dragged. [Drawings](../controls/07-drawings.md) |

## Properties that every part has

| Property | In the file | What it is |
|---|---|---|
| Name | `id` | The name by which the program and the links refer to it |
| Can be used | `enabled` | When unticked, the part is shaded at first |
| Hidden at first | `hidden` | It takes no room while it is hidden |
| Help | `help` | The text that interactive help shows for it. A vertical bar and `M` starts a new line |
| Takes spare room | `grow` | It grows with the window. A share other than 1 is typed in the file |
| Across, Up and down | `align` | Its position within the room it has |
| Width at least, Height at least | `width`, `height` | In OS units |
| Across both columns | `span` | In a form, it takes the whole line |
| Row, Column, Rows down, Columns across | `row`, `column`, `rowSpan`, `columnSpan` | In a grid |
| Handler | `event` | The procedure that is called in the program |
| Shares its value as | `model` | [A model](04-menus-links-and-models.md#a-model) |

Anything else that the file has for an item is listed at the end, under *Also in the file*. `!Glazier` preserves it.

## The window's properties

| Property | In the file | What it is |
|---|---|---|
| Name | `id` | The window's name, and that of the program's files |
| Title | `title` | |
| Opens this wide, And this high | `width`, `height` | If omitted, the window is the size of its contents |
| Can be resized | `resizable` | When unticked, the window is a dialogue box, with no size icon and no scroll bar |
| Has a close icon | `closable` | |
| Opens at once | `open` | When unticked, the window is opened by the program, a menu or the icon bar |
| Takes keys | `keys` | The program receives the keys that no control uses |
| Scroll bar up and down | `scrollbar` | |
| Holds a document | (a note for `!Glazier`) | For a window that has its own file, as an editor's window has. Oberon's files differ for the two cases |
| Toolbar, Left pane, Right pane, Foot | `toolbar`, `left`, `right`, `bottom` | [Bars and panes](03-arranging.md#bars-and-panes) |
| A menu, An icon on the icon bar | `menu`, `iconbar` | [Menus, links and models](04-menus-links-and-models.md) |

Below them are the buttons **New model** and **New link**.

## Keys

These keys work while the editor has the caret:

| Key | What it does |
|---|---|
| F3, Ctrl-S | Saves, or opens the save box if there is no file yet |
| F5 | Tries the window, and stops trying it |
| Ctrl-Z, Ctrl-Y | Undo, and redo |
| Ctrl-K | Deletes the chosen item |
| Ctrl-U | Clears the field that has the caret |
| Return, Tab | Accepts the property that was typed. Clicking elsewhere does the same |

## The mouse

| | What it does |
|---|---|
| SELECT on a thing | Chooses it |
| ADJUST on what is chosen | Chooses the layout that contains it |
| SELECT dragged | Moves it |
| A double click on a part | Adds it to the chosen item, or after it |
| MENU over the editor | Opens the menu |
| The inner edge of the parts or the properties, dragged | Makes them wider or narrower. The width is kept for next time |

## When the file changes outside

If another program changes the layout while it is open, `!Glazier` reads it again. If you have made changes yourself, you are asked what to do when you save:

| Button | What it does |
|---|---|
| Keep mine | Overwrites the file with your version |
| Take the file's | Discards your changes |
| Keep both | Writes your version to a second file beside it, with `-mine` added to its name |

## If !Glazier is stopped

`!Glazier` keeps a copy of each window that has unsaved changes, and rewrites it about once a minute while you work. If `!Glazier` is stopped by a fault or a power cut, it offers you the copies when you next start it. **Open** opens one as unsaved work, so your own file does not change until you save. **Later** keeps the copies for the next time. Saving, discarding the changes and quitting remove them.

## See also

- [Every type and its properties](../reference/02-types-and-properties.md), with those that `!Glazier` has no words for
- [Menus, links and models](04-menus-links-and-models.md)

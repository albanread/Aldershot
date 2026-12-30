# M44 !Trammel, the diagram editor

!Trammel is a desktop application of ROSLIN's own, written in C++ with Declaritive. This chapter specifies it. The plan of the work, with how far each part of it is, is `docs/TRAMMEL-SPRINTS.md`.

!Trammel makes diagrams of processes and of computers, from one page with ten shapes to a set of linked pages with thousands. The user drags symbols on to a page, joins them, and changes everything about them where they are or in a pane beside them. It writes SVG, PNG and PDF. A trammel is a drawing instrument, with two pins that slide in crossed grooves, for drawing ovals.

The symbols, and the form of their files, are in [M44a](M44a-trammel-stencils.md).

![The window, with a small process](M44-trammel/mockups/1-small-process.svg)

## 1. Purpose

| Path | Content |
|---|---|
| `M44-trammel/mockups/` | Drawings of the windows, the menus and the direct editing |
| `M44-trammel/examples/` | Two example documents, and their pages as SVG |
| `M44-trammel/stencils/` | The stencils |
| `M44-trammel/tools/` | The reference drawer. It is Python, and it shows that the files and the routing rules here are enough to draw with |

The application's own files are in `apps/trammel/`, and [section 10](#10-the-parts-of-the-program) lists them.

- A **shape** is a symbol placed on a page, with its own size, words and properties.
- A **connector** is a line whose ends are joined to shapes, or to places on the page.
- A **ring** is a connection point while it is shown.
- A **container** is a shape that holds others.
- To **select** something is to say that it is what the next command is for. To **choose** is to take an entry from a menu, as in the rest of ROSLIN's book, and in what !Draft, !Paint and the Filer say.

### 1.1 What it is not

| Program | What it is for | Why !Trammel is separate |
|---|---|---|
| !Draft | Diagrams that live in Markdown as words | The words are the document. A box may have a place, but there are no layers, no stencils and no properties for each thing |
| !Trace | Free drawing with curves | It has no connectors and no symbols with properties |
| !Publish | Pages of text and pictures | It takes a diagram as a picture |

There is no diagram language in !Trammel. The document is a text file so that it can be compared and repaired, and nobody has to write one.

### 1.2 What every part follows

1. The thing itself is what the user handles. Anything that can be dragged is dragged as itself, not as an outline.
2. There are no modes, and so no tools to pick up. The pointer selects, moves, joins and writes, and what it does depends only on what is under it, which shows beforehand.
3. Everything that can be changed is in the properties pane, and changes at once.
4. A thing that was placed by hand stays where it was put.
5. Each step can be undone.

## 2. The document

### 2.1 What it contains

```mermaid
flowchart TD
    D[Document] --> P[Pages, in order]
    D --> L[Layers, in order]
    D --> S[Styles and colours]
    D --> G[Grid]
    D --> K[Copies of the symbols used]
    D --> I[Pictures]
    P --> O[Objects, from back to front]
    O --> A[Shape]
    O --> C[Connector]
    O --> R[Group]
    O --> M[Picture]
    O -->|is on one| L
    C -->|ends at| A
```

| Part | What it has |
|---|---|
| Page | A name, a size or "as large as its content", a paper colour, guides, and its objects |
| Layer | A name, show, lock, print, a colour to mark it, an opacity, "on every page", "connectors go here", and a grid of its own if it has one |
| Shape | Its symbol, place, size, turn, flip, words, properties, style, layer, container and link |
| Connector | Its kind, its two ends, the bends placed by hand, labels, style and layer |
| Group | The objects in it. A group may be in a group |
| Picture | A PNG, JPEG or SVG that the file contains, with its place and size |
| Style | A name, and any of the properties of a look |
| Colour | A name and a value. There are sixteen at first, and the user may change them |

Text on its own is a shape too, of the symbol Words, so that it can be joined, aligned and styled like any other.

### 2.2 Layers belong to the document

**The document has one list of layers, and every page uses it.** A diagram of a computer has blocks, data paths, interrupts and power on several pages. With one list the user hides Power once, and it is hidden in all of them and in the export. With a list for each page the lists would drift apart, and an export of selected layers would have to ask about each page.

- An object is on one layer. The layers are drawn from the bottom of the list to the top, and objects from back to front within each.
- A layer that is "on every page" repeats its objects on all pages. A frame and a title block go there, and the words `{=page}`, `{=pages}`, `{=title}`, `{=author}` and `{=date}` in them are filled in for each page.
- A locked layer is seen and can be joined to, and nothing on it can be selected or changed.
- A hidden layer is not drawn, and cannot be selected. **Its shapes still count when connectors find their way**, so nothing moves when a layer is hidden or shown.
- A connector is hidden while a shape at either end is hidden, so that no line ends in the air.
- Print says whether the layer is in a print, and is the first setting for an export.
- The order of the layers always decides what is drawn over what, for containers as well. A shape that is dropped into a container on a higher layer is moved to that layer, and the foot says so.
- An object with "Shown: no" is treated as if it were on a hidden layer.
- Deleting a layer that has objects asks whether to move them to the layer below or to delete them. Merge moves them to the layer below, and is one step for undo.
- New objects go on the current layer, which is marked in the list. If a layer is marked "connectors go here", new connectors go to that one.

### 2.3 The file

A document is one UTF-8 text file in JSON, of type &A93, with the suffix `.trammel` on other systems. Neither &A93 nor &A94 is used in ROSLIN. ROOL's list of allocated types has not been checked.

```json
{"trammel": 1, "title": "Mending a bicycle", "stencils": ["flow"],
 "layers": [
{"id": "blocks", "name": "Steps", "colour": "#2a5f9e"}
 ],
 "symbols": {
"flow/step": {"id": "step", "name": "Step", "size": [32, 16], "art": [{"rect": "0 0 w h"}]}
 },
 "lines": {
"flow/next": {"id": "next", "name": "Next", "look": {"end": "arrow"}}
 },
 "pages": [
{"id": "p1", "name": "Repairs", "size": [297, 210], "objects": [
{"id": "look", "kind": "symbol", "layer": "blocks", "symbol": "flow/step", "at": [24, 95], "size": [32, 16], "text": {"main": "Look it over"}},
{"id": "fit", "kind": "symbol", "layer": "blocks", "symbol": "flow/step", "at": [80, 95], "size": [32, 16], "text": {"main": "Fit the parts"}},
{"id": "c2", "kind": "line", "layer": "blocks", "line": "flow/next", "from": ["look", "e"], "to": ["fit", "w"], "way": [[56, 103], [80, 103]]}
]}
]}
```

- **Each object is on a line of its own**, and so is each style, layer, symbol, kind of line and picture. A line that does not end with an opening bracket is whole. Keys are always in the same order. A change to one shape changes its line and those of the connectors that were routed again for it, so `diff` and a version store such as Git show what was done.
- Lengths are in millimetres, whatever unit is shown, and are written to a thousandth, but for a grid's step.
- An id is letters, digits, `-`, `_` and `.`. !Trammel makes ids of eight letters and digits. It is one of a kind among things of its sort, so a layer and a shape may both be `lines`. **An id never changes and is never used again** in its document. The user may give an object a name as well.
- The symbols that the document uses are copied into `symbols`, so it opens the same on a computer without the stencil, and does not change when the stencil does. "Bring symbols up to date", in the Edit menu, takes the newer ones in one step, and first says which symbols have changed and how many shapes they are. The same is asked once when such a symbol is dragged from the pane, because the new shape is as the others in the diagram are.
- Pictures are in the file in base 64, each once.
- **Versions.** `trammel` is the version of the form. An older file is brought up to date when it is opened, and is only written in the new form when it is saved. A file from a newer version opens to be looked at and exported, and !Trammel says why it cannot be saved over. Keys that !Trammel does not know are kept, after the ones that it does, and their numbers are not rounded.
- A file is checked as it is read. A fault is reported with its line, and the rest is opened if it can be. What is wrong in a line stays in it, so a faulty line costs one object at the most, and usually only one property, which then has its first value. A list whose brackets are damaged is put together again from its lines. A connector whose shape is missing keeps its last place, which is the end of its `way`. A document that was mended counts as changed. The file has at most 256 MB, 5,000,000 values and 64 levels of brackets.
- Saving writes a new file beside the old one, and then puts it in its place.

### 2.4 Every key in the file

This is the whole form. A key that has its first value is not written, but what is marked "needed", the `size` of a page and the `text` and `at` of a label always are. No place or size is over 1,000,000 mm. A place or a size is `[x, y]`, and a colour is `"#rrggbb"`, `"#rrggbbaa"` or `"@name"`, a colour of the document. The order here is the order in the file.

**The document**

| Key | Value | First |
|---|---|---|
| `trammel` | 1 | needed |
| `title`, `author`, `date` | Text | empty |
| `units` | `mm`, `cm`, `m`, `in`, `pt`, `px`. An inch has 96 px. Only what is shown changes | `mm` |
| `stencils` | The ids of the stencils that the pane shows | `[]` |
| `palette` | `{name: "#rrggbb"}`, over the sixteen that every document has | `{}` |
| `styles` | `{id: {"name": text, "look": look}}` | `{}` |
| `grid` | A grid | squares of 5 mm |
| `layers` | A list of layers, the lowest first. There is at least one | needed |
| `symbols` | `{"stencil/id": symbol}`, the copies, in the form of [M44a](M44a-trammel-stencils.md#21-a-symbol) | `{}` |
| `lines` | `{"stencil/id": kind of line}`, the copies | `{}` |
| `pictures` | `{id: {"type": "png", "jpeg" or "svg", "data": base 64}}` | `{}` |
| `pages` | A list of pages | needed |

**A layer**: `id`, `name`, `show` (true), `lock` (false), `print` (true), `colour`, `opacity` (1), `everywhere` (false: on every page), `connectors` (false: new connectors go here), `grid` (left out: the document's; `false`: none; or a grid).

**A grid**: `kind` (`lines`, `dots`, `crosses`, `iso`, `none`), `step` `[5, 5]`, `parts` (1), `unit` (the document's), `origin` `[0, 0]`, `colour`, `pull` (2), `snap` (a list of `grid`, `shapes`, `gaps`, `sizes`; all four). `step` and `origin` are in millimetres. **`step` is the one length that is not rounded to a thousandth**: a point is 0.35277... mm, and a grid of 0.353 would be a line out after 1,600 steps. From the whole number and `unit` the step is found again exactly, to a millionth of its unit.

**A page**: `id`, `name`, `size` (`[297, 210]`, or `"content"`), `paper` (`"#ffffff"`; a colour, or `null` for none), `guides` (`{"across": [y, ...], "down": [x, ...]}`), `objects`, from back to front.

**Every object**

| Key | Value | First |
|---|---|---|
| `id` | As section 2.3 says. It is one of a kind in the document | needed |
| `kind` | `symbol`, `line`, `group`, `picture` | needed |
| `name`, `note` | Text | empty |
| `layer` | The id of a layer | needed |
| `in` | The id of the group or the container that it is in | none |
| `lane` | The lane's number from 0, if the container has lanes | by its place |
| `lock`, `hide` | true or false | false |
| `style` | The id of a style | none |
| `look` | The object's own look, over its style | `{}` |
| `link` | `{"page": id}`, `{"object": id}`, `{"file": path}` or `{"address": address}` | none |
| `data` | `[[name, value], ...]` | `[]` |

**A shape** (`symbol`) also has `symbol`, `at`, `size`, `turn` (degrees clockwise about its middle, 0), `flip` (`""`, `"x"`, `"y"` or `"xy"`), `props` (`{id: value}`), `text` (`{place: words}`), `points` (the user's own, in the form of a symbol's, added to its own; a sixth part, `"in"` or `"out"`, says which way data goes, and then the fifth is `["i", "1", "1"]` for a point that is not repeated) and, if it is a container, `holds` (true), `grow` (false), `margin` (5) and `closed` (false). `at` is the top left before it is turned.

**A picture** also has `picture`, `at`, `size`, `turn`, `flip` and `cut` `[left, top, right, bottom]`, as parts of 1. An object whose picture is not in the file is left out.

**A group** has only the keys of every object. Its members name it with `in`. They stay where they are in the order, and a group has no order of its own.

**A connector** (`line`) also has:

| Key | Value | First |
|---|---|---|
| `line` | The kind, `"stencil/id"` | `shapes/line` |
| `from`, `to` | `["shape", "point"]`, `["shape"]` for the shape as a whole, or `{"at": [x, y]}` for a place on the page | needed |
| `via` | The bends placed by hand, `[[x, y], ...]` | `[]` |
| `way` | The whole way that was found for a square connector, from end to end, `[[x, y], ...]`. It is used as it is when the file is opened, and is worked out again if it is missing or if its ends are not where the shapes' points are. A straight or curved connector that is joined to a shape as a whole has it too, from end to end through its bends, because it says which of the points it has | none |
| `labels` | A list of `{"text": words, "at": 0 to 1 along it, "off": [x, y] in mm across and down the page, "paper": true, "look": look}` | `[]` |

If the shape of an end is missing, its place is in `"was": {"from": [x, y], "to": [x, y]}`, which comes after `to`. It is written only for an end that has lost its shape, and `from` or `to` still names the shape. An end is joined to a shape or a picture on its own page.

What is drawn when something is hidden or missing:

- What is in a hidden group or container is hidden with it. A connector is hidden with either of its shapes, whether that is hidden itself or its layer is.
- In a closed container nothing is drawn. The container itself is drawn as its heading only, at the top of its place, which the shapes round it keep free. It has no handles, and to be made another size it has to be opened. A connector to a shape in it goes to the nearest point of the container, and one between two shapes in it is not drawn. A connector that has its way keeps that way, and stops where it meets the container's edge.
- A shape whose symbol is not in the document is a dashed box with its words and its connectors.
- A square connector whose `way` does not fit its ends is stretched to them until it is routed again, and one with no `way` is a plain elbow through its `via`.
- A picture is joined at the middles of its sides, which are called `n`, `e`, `s` and `w`, as a box's are.

**Words** are text, with `*` round a bold part, `_` round a slanted part, and `\` before one of those that is meant as itself. A new line is a new line. A mark opens only before a letter or a sign, and not straight after a letter or a digit, and closes only where it ends one, so `3*4*5` and `file_name_2` are as they are written, and a mark with no other is itself. A word is therefore bold or slanted as a whole. When words are written, `\` is put only where they would be read wrongly without it. `{=title}` and the document's other fields are filled in, and so is `{name}` for a name in the object's data. Marks in what is filled in are not marks.

**A look** has any of these. Each is a property of section 4.3.

| Key | Value | First |
|---|---|---|
| `fill` | A colour, `"none"`, or `{"kind": "linear", "radial", "conical" or "diamond", "stops": [[0 to 1, colour], ...], "angle": 0, "middle": [0.5, 0.5], "repeat": "once", "reflect" or "repeat"}` | the symbol's |
| `opacity` | 0 to 1 | 1 |
| `line` | A colour, or `"none"` | the symbol's |
| `width` | mm | 0.35 |
| `dash` | Up to 16 lengths in mm, `"3 1.5"`, or `"none"` | none |
| `join` | `round`, `square`, `cut` | `round` |
| `double` | true or false | false |
| `corner` | mm | the symbol's. 1.5 for a connector |
| `shadow` | `{"colour": colour, "at": [x, y], "blur": mm}`, or `"none"` | none |
| `font`, `size` | A name, and points | Source Sans 3, 9 |
| `bold`, `italic` | true or false | the symbol's |
| `text` | A colour | `@ink` |
| `across`, `down` | `left`, `centre`, `right`; `top`, `middle`, `bottom` | the symbol's |
| `place` | `in`, `above`, `below`, `left`, `right`, or `[x, y]` from the middle | the symbol's |
| `margins` | `[left, top, right, bottom]` in mm | the symbol's |
| `spacing` | 0.8 to 3 | 1.2 |
| `long` | `over`, `shrink`, `grow`, `dots` | `over` |
| `scale` | true: the words grow with the shape | false |
| `route` | `square`, `straight`, `curve` | `square` |
| `start`, `end` | `none`, `arrow`, `open`, `hollow`, `diamond`, `hollow-diamond`, `dot`, `ring`, `bar`, `cross`, `half`, `socket`, `one`, `many`, `many-one` (one or many), `one-none` (none or one), `many-none` (none or many) | `none`, `arrow` |
| `ends` | Their size, 1 for 100% | 1 |
| `round` | true: it goes round shapes | true |
| `jumps` | `arc`, `gap`, `none` | `arc` |
| `join-own` | true: it runs with its own kind | true |
| `keep` | true: when its width is changed, its height changes with it. It is the object's alone, so a style does not have it, and it is not copied with a look | the symbol's. true for a picture |

What the keys do together:

- A gradient's `angle` is in degrees anticlockwise from left to right, as in ROSLIN's other fills. It runs over the shape's box, once for all the parts that are drawn with `fill`. A role that mixes the fill with another colour uses the colour in the middle of the gradient.
- `margins` go further in from the symbol's place for words. `place` moves only the first of its places, which with `above`, `below`, `left` and `right` is 1 mm from the shape and at least 40 mm wide. `across`, `down` and the font act on all of them.
- `long`: `shrink` makes the words smaller, but not below 3 points, and leaves out the words of a place that is too low for one line of 3 points. `dots` leaves out the lines that do not fit and ends the last with "…". `grow` makes the shape higher.
- `scale` makes the words larger by the lesser of the shape's width and height, each against the symbol's first size.
- `corner` acts on the rectangles of a symbol that are as large as its whole picture, and not on small parts.
- A shadow is of the drawing and not of its words, and falls to the same side when the shape is turned.
- `flip` turns the drawing, the points and the places for words round, and never the letters.
- `turn` turns everything, the words too.

A value is looked for in the object's `look`, then in its style, then in the symbol or the kind of line, and then in this table. Only what differs is written, so a change of a connector's kind changes how it looks.

`at` is a place on the page, also for a shape in a container or a group. A list of rows in `props` has its rows as lists, in the order of the columns.

### 2.5 Undo

Every change is an **operation** that can be reversed: add, remove, set, move in order. A gesture, a menu choice or a value typed is one step with a name, so that the menu can say "Undo Move 3 shapes". A drag is one step, however long it is, and typing is one step for each stay in a shape's words. A slider is one step for each drag. A field is one step from when the caret enters it to Return or to when it leaves, and Escape puts the first value back. What a menu shows while the pointer passes over its entries is not a step, and goes if the menu is closed without a choice.

- Undo uses at most 64 MB, which is room for many thousands of steps. The oldest go first. The last step is always kept, even if it alone is larger.
- Undo brings back what was selected, and shows the place if it is out of sight.
- Changing the view, the choice or the current layer is not a step. Hiding, locking and adding a layer are.
- An object is deleted with all that is in it, and with every connector that is joined to any of those. A layer, a style, a symbol or a picture that is in use cannot be deleted, and nor can the last page or the last layer.
- An object can go to another page if no connector joins it to one that stays.
- The copy of a symbol stays in the document when nothing uses it any longer, until it is deleted.
- A copy of a changed document is kept in `Choices`, and is offered after a fault or a power cut (section 9.5). It is written when nothing has changed for a second and a half, and at least every ten seconds while changes go on, or less often for a document so large that writing would take more than a twentieth of the time. It is deleted when the document is saved or its changes are thrown away.

## 3. Editing on the page

![Nine kinds of direct editing](M44-trammel/mockups/3-direct-editing.svg)

### 3.1 What the pointer does

SELECT is the left button, MENU the middle and ADJUST the right. This is the whole list.

| Where | Button | Does |
|---|---|---|
| A shape, connector or group | SELECT click | Selects it, and nothing else |
| | ADJUST click, or Shift and SELECT click | Adds it to what is selected, or takes it out |
| | Alt and SELECT click | Selects what is beneath. Again goes further down |
| | SELECT double-click | Edits the words under the pointer |
| | MENU click | Selects it if it is not selected, and opens its menu |
| | SELECT drag | Moves what is selected. If the shape is not selected, it is selected first |
| | ADJUST drag | Leaves a copy, and moves the copy |
| A shape in a group | SELECT click, when the group is already selected | Selects the shape within the group |
| The page, or the inside of a container | SELECT click | Selects nothing |
| | SELECT drag | Selects all that is wholly within the rectangle |
| | ADJUST drag | The same, added to what is selected |
| | SELECT double-click | Starts Words there |
| | MENU click | Opens the main menu |
| | SELECT drag with Space held | Moves the page under the window. A Space that is let go without a drag does nothing |
| A container's heading, or its edge if it is not selected | As a shape | Moves the container and all that it holds |
| A ring | SELECT drag | Draws a connector from it |
| | SELECT click | Offers the shapes that commonly come next, under the title “Join a shape”, and puts the one that is picked beside it, joined |
| | Alt and SELECT drag, if the point was added to this shape | Moves the point along the edge |
| A corner handle, or an edge of a selected shape between its rings | SELECT drag | Changes the size. The opposite corner or side stays |
| | ADJUST drag | Changes the size about the middle |
| | Alt and SELECT drag, on a picture | Cuts it: that side goes over the picture, which stays where it is and as large |
| The round handle | SELECT drag | Turns, in steps of 15 degrees |
| A violet grip | SELECT drag | Changes one property of the symbol, or the gap between shapes |
| Part of a connector | SELECT drag | Slides that part, square to itself |
| A connector's end | SELECT drag | Joins it to another place |
| A bend placed by hand | SELECT double-click | Gives it back to the routing |
| A connector's label | SELECT drag | Moves it along the line, or away from it |
| A ruler | SELECT drag | Pulls out a guide. Dragging it back removes it. If the guides are hidden, a new one shows them again |
| A symbol in the stencil | SELECT drag | Brings a new shape to the page |
| | SELECT double-click | Puts one in the middle of the window, or after the selected shape and joined to it |
| A kind of line in the stencil | SELECT click | The next connectors are of this kind. If connectors are selected, they change to it |
| | SELECT drag | Brings one to the page with both its ends free |
| A link's arrow | SELECT click | Goes to where it leads |

Where several of these are in one place, the first of this order has the press: a link's arrow, a violet grip, an end of the selected connector, a ring, a corner, the round handle, an edge of what is selected, a bend, a label of the selected connector, the topmost object, a guide. An end comes before a ring because it nearly always lies on one. The line between two lanes of a selected container can be taken anywhere along it. Rings and corners are never in the same place, because a shape has handles at its corners only. Where rings are less than 12 pixels apart, only those nearest the pointer show. A shape that is less than 24 pixels high or wide on the screen has its handles outside it, and its rings 8 pixels off, so that there is something left to take hold of. The round handle is 22 pixels above the top. A container has none, because it does not turn. A ring that another shape covers does not have the press. Of several rings that are near, the nearest has it. Guides that are hidden, by Guides in the menu Show, are not taken hold of, and nothing snaps to them.

**The topmost object** is the topmost of those that the pointer is really on: within a shape that has a fill, or on a line to a pixel or so. If there are none, it is the nearest line or edge within 4 pixels, and after that a shape without a fill that the pointer is inside. So a connector that goes through an empty frame, or over a shape, is as easy to take hold of as one on the page. An object on a locked layer cannot be selected, but a connector can be joined to it. An object that is locked itself can be selected, to unlock it, and is not moved, sized or deleted, but it goes along with a container or a group that is moved. A group, or several objects, with something locked in it is not sized, turned or flipped, and a group or a container with something locked in it is not deleted. The foot says so. A connector that is locked does go when the shape that it is joined to is deleted, because it would have no end. When an object is hidden, or its layer is hidden or locked, it is no longer selected. A group can be selected as long as something in it can.

While dragging, these keys can be pressed and let go at any time:

| Key | Does |
|---|---|
| Shift | Moves only across or only down, keeps proportions, or turns freely |
| Ctrl | No snapping |
| Escape | Puts everything back as it was |

The foot says what the keys would do during a drag, so nobody has to remember this table. A drag begins after 3 pixels, or a quarter of a second. If the pointer is let go within 3 pixels it was a click, however long it took, and does just what a quick one does. A drag to the window's edge scrolls it, and Escape goes back to what was seen before. One drag is one step to undo, and one that ends where it began is none. Another button that is pressed during a drag does nothing.

The wheel scrolls, with Shift it scrolls across, and with Ctrl it enlarges about the pointer. Two fingers on a trackpad do the same.

### 3.2 What shows beforehand

A shape under the pointer has a thin outline and its rings. The pointer is a hand over something that moves, a cross over a ring, arrows over a handle, and a caret over the words that are being written. A container that will take a shape is outlined in green, and so is a connector that a shape will be put into.

### 3.3 Dragging a symbol from the stencil

The symbol follows the pointer at the page's scale, with its real colours, and snaps as it goes. It is let go:

- **on the page**: it is placed there, selected, and typing gives it words;
- **on a connector**: it is put into it. The connector becomes two, with the kind, the look and the label of the first on the part before the shape. If there is less than a grid step to spare, the shape after it moves along by what is missing. What can be reached from that one along the connectors and lies further on goes with it, and so does what one of these would otherwise come to lie on. Nothing else moves, and nothing that is locked. A container that they are in is made larger by what they need. The bends that were placed by hand stay, each with the part that it is on, except those that the new shape would cover;
- **on a ring**: it is placed beside that shape at the usual gap, and joined. The usual gap is 10 mm, or as little as 5 mm where the container has less room. The new shape belongs to the same container as the shape it is beside, and a click on a ring places its shape in the same way. If something is there already, it goes to the side of that;
- **on a container**: it goes into it.

Holding it still over a shape for half a second offers to change that shape into the new symbol. The words, the place, the connectors and the properties of the same name are kept. A connector whose point the new symbol does not have is joined to the nearest that it has, or to the shape as a whole if it has none. A container is laid on the shape instead, and does not offer to take its place. If a container is changed into something that is none, what was in it is in it no longer.

A shape on the page that has no connectors yet can be dragged into a connector in the same way.

### 3.4 Moving, sizing and turning

- What is joined follows. [Section 6.5](#65-when-something-moves) says how.
- A shape that is taken out of its container leaves it, and one dropped into a container belongs to it. The place of the pointer decides which container it is, and with the keys, or an X or Y typed in the foot, it is the middle of the shape. What is in a group stays in its group. What is dropped into a container comes in front of it, and goes to its layer if its own is below that. The foot says so. A container that grows by itself does so only if its property says so. One that is set to take nothing in keeps what it has.
- Changing the size of several shapes changes the sizes and the gaps between them. Words keep their size, unless "Text grows with the shape" is set.
- A turned shape is sized along its own sides.
- Bends placed by hand depend, like the shapes, only on where a drag began and where it is let go. If both ends of the connector are moved, sized or turned, its bends are too. If one is, a bend that is level with that end stays level with it. Bends that come together are one when it is let go.
- A lane is made wider by the line at its edge, and the shapes in the lanes after it move with it. The container grows by as much, and a lane is at least 5 mm. If the container itself is sized, its first or last lane has the difference, and the others stay as they are. Its edge stops where that lane is 5 mm, or as wide as it was if that was less. When a container is sized together with other shapes, its lanes keep their proportions.

### 3.5 Writing

A double-click, F2, or simply typing a letter or a number while one shape or connector is selected puts the caret in its words, on the page and at the page's scale. A double-click puts it where the pointer is, and what is typed on a selected shape goes after its words. Return starts a line. Escape, or a click elsewhere, ends. Tab goes to the shape's next place for words, or to the next cell of a table. Ctrl-B and Ctrl-I make part of the words bold or italic. The words are laid out as they are typed, in the way that they will be printed.

- **The caret** is worked out from the display list, so it is at the letters as they are drawn, in a shape that is turned, flipped or scaled too, and nothing moves when writing begins or ends. Words that are cut short with dots stay so while they are written, and the caret waits at the dots. A shape that is too low for any words still has a caret. One place has at most 200,000 bytes of words, and 2,000 lines.
- **What the caret steps over** is what a person takes for a character: a letter with its marks, a flag, a syllable of Hangul, or the consonants that a script of India joins into one sign. Backspace and Delete take the whole of one. A field, such as `{=title}`, is one character, and shows what it is filled in with.
- **The symbol's first words** are all selected when writing begins, so that what is typed takes their place. After words that the user wrote, the caret is at the end, and typing goes on from there. A shape that is opened and left keeps the symbol's words, and there is no step for undo. This is so for each cell of a table: a cell is the symbol's until its words are others. Where the symbol's words are a field, as in a title block, the field itself is what is selected, so words that are typed beside it leave it a field, and the title still follows the document.
- **Moving.** The cursor keys move by a character and a line, and there is a move by a word, to the ends of the line and to the ends of the words. With Shift they select. A press puts the caret, two select a word, three a line and four everything, and a drag after them goes on by the same. An apostrophe between letters and a point or a comma between digits are of the word: "don't", "3.5".
- **Bold and italic** are of whole words, because the file's marks cannot be within one. With nothing selected, the word that the caret is in changes, or else what is typed next. A part cannot begin or end between a sign and a letter, as in "(a)b". Where nothing can come of the key, !Trammel says so.
- **The next place.** Tab goes round the symbol's places, then the cells of its lists by rows, and Shift-Tab goes back. A place that shows a property, as the size of a cache does, is that property, so the pane and the page never differ. In a cell, Return goes to the cell beneath. A cell has one line, and no bold parts. On a connector, Tab goes to its next label. New words on a connector that would hide most of the part they are on go beside it: above, or to its right. A cell that is not shown when it is empty, such as the kind of a class, keeps its turn until writing ends.
- **Growing.** Only a shape whose words make it higher does so ("When too long" is `grow`). Its top stays where it is, also when it is turned. It gets lower again as words are taken out, but not lower than it was when writing began. With the words that it had then, it is as high as it was then, even if they did not fit.
- **Undo** while writing goes back by pieces: a word that was typed, a run of deletions, a new line, a paste. When writing ends, all of it is one step.
- **What is empty goes.** A label with no words, or with only spaces and new lines, is taken out when writing ends, and so is such a shape of the symbol Words, unless something is joined to it.

A connector is written on in the same way: a double-click on it starts a label at that place, and one within 1 mm of a label's words is in that label.

A double-click on the page puts a shape of the symbol Words there, with its first letter at the pointer. It is 30 mm wide, and gets higher with its words.

### 3.6 Connectors by hand

- Dragging from a ring shows the connector itself, routed, from the first pixel. All the rings of the shape under the pointer show, and the nearest within 5 mm on the screen turns green. The shape that the pointer is in comes before its neighbours, though a ring of theirs may be nearer. Only a shape that lies on it has its rings too, close by them. Where the pointer is in no shape, it is the nearest ring of all.
- Letting go **on a ring** joins it there. Letting go **on a shape's middle** joins it to the shape as a whole, and it takes the best side as things move. A shape that is let go over lanes goes into the lane that is outlined. A new shape that is let go near the edge of the page is put wholly on the page, but not with Ctrl. Letting go **on nothing** offers the shapes that commonly come next, and Escape there leaves the end free. What commonly comes next is, in this order: what follows such a shape elsewhere in the document, the same symbol again, what the stencil says, and the other symbols in use. Eight are offered at most. The connector, the shape that is taken and its place are one step to undo. A connector that is let go where it began is not made, and an end that is put on the other end goes back to where it was.
- An end that is dragged off its shape can be put on any other. What the line was joined to stays marked until it is let go.
- Any part of a line can be dragged. The parts beside it grow or shrink, and the bends that result are kept. They show as squares while the line is selected, and "Take bends out" gives the line back to the routing. A straight or curved connector gets a bend where it is dragged. A connector that is joined to nothing at either end moves as a whole.
- A shape has no limit to its connectors. New points can be added to any shape in the pane, and dragged along its edge.

### 3.7 Snapping and guides

A moving shape can snap by its left, middle and right, and by its top, middle and bottom. The middle goes to a line of the grid only if the shape's size is not a whole number of the steps that are drawn: a shape that can have both its edges on the grid would else come to rest with neither. Across and down are worked out separately, so a shape may be in line with one shape and level with another. For each:

1. A guide that the user pulled from a ruler, or the place that makes one of the shape's connectors straight, comes first if it is within the **pull** distance.
2. Otherwise the nearest of these has it: a line of the grid, the edge or the middle of a neighbour, and a gap equal to the one between two neighbours. When two are as near as a tenth of a millimetre, the grid has it.

A **neighbour** is the nearest shape above, below, to the left or to the right, within 50 mm, so there are at most four. It is level with some part of the shape: one that is off a corner is no neighbour, and does not hide one that is in the row, and one that the shape is over is none either. Of two as near, the one whose middle is more in line is the neighbour, and then the one with the lower number. Other shapes do not pull. If all the shapes in sight did, there would be one within reach nearly everywhere on a full page, and the grid would never be felt. On the large example's first page that is so at 97 places in 100.

A thin red line shows what the shape is in line with, whatever has hold of it, because on a page that was laid out on the grid it is nearly always the grid. There is one line for each neighbour, by the first of its edges and its middle that agrees, and one for all that are on the same line. A gap shows its size. The pull is measured on the page, and is held to between 4 and 12 pixels. A pull of 0 turns snapping off.

- **Where the shape is depends only on where the drag began and where the pointer is.** While the pointer is less than a pixel from where it began, across or down, the shape keeps its first place in that direction, so a drag there and back changes nothing, and a drag straight across does not pull a shape on to the grid downwards.
- **A gap** is the same as another in three ways: the shape is in the middle between two neighbours, or it is as far from one neighbour as that one is from the next shape behind it, on either side. The shapes have to be side by side.
- When two edges are as near, like goes with like: left with left before left with right.
- On an isometric grid a shape snaps to a place where the lines cross, across and down as one. If something else has hold of one direction, or that one does not move, the other goes to where a line that is drawn meets it: a slanting line, or a line down. A corner that is dragged does the same, and an edge goes to the nearest row of crossings or line down.
- Nothing is drawn for the grid or a guide, because those are seen already, nor for a connector that has become straight.

Sizes snap to those of the neighbours, and to the grid. The edge that is dragged also snaps to guides, to the neighbours' edges and middles, to equal gaps, and to where a connector becomes straight, by the same rules. With Shift, the size is that of the place on the shape's diagonal that is nearest to the pointer. Then whichever of the two directions snaps first decides, and the other goes with it. A size stops at 0.5 mm and does not turn over.

A shape that is turned by 90, 180 or 270 degrees has its sides along the page, and is sized as it is seen, by all of these rules. At any other angle nothing on the page is along its sides, so only its size snaps, to its neighbours' and to whole parts of the grid. Its neighbours are always those of what is seen, and the side that is not dragged stays where it is on the page. If the shape and its neighbour are both straight on the page, what is seen as a width goes with a width. If either is at another angle, their own widths go together, as the pane has them, and not those of the boxes round them.

### 3.8 Arranging

- **In line:** left, middle, right, top, centre and bottom. The object selected last stays, also if it is locked, and is outlined more heavily.
- **Evenly:** equal gaps across or down, with the ends fixed, or with a gap that is typed. A row of three or more has a violet grip in its last gap that changes all of them.
- **The same:** width, height or both, as the object selected last. Each keeps its middle, so straight connectors stay straight. It is the width that is seen, also of what is turned by 90 or 270 degrees. If either is at another angle, it is their own widths.
- **Order:** to the front, forward, backward, to the back, within the layer. Forward and backward go past the next object that it touches, because past any other there would be nothing to see. What is in a container goes with it, and stays in front of it. Several keep their order.
- **Turn** by 90 degrees either way, **flip** across or down. Several objects do it as one, about the middle of them all.
- **Group** and **ungroup**. **Put a container round** what is selected: it is behind all of that, on the lowest of its layers, with the container's usual margin. A group that has lost its last member goes too.
- **Tidy** puts what is selected on the grid with even gaps, and does not change the order of the shapes that lie on nothing. Two shapes are a row if the middle of each is level with some of the other, or if their tops or their bottoms are level, and a column in the same way. They get the same middle, which is that of the largest. Each row and column has a whole number of the grid's parts for its largest shape, with room for what lies on that and hangs over its side, and the gaps between them are what they were on the average, in whole parts, and one part at least. What lies on another shape goes with it, and may so come before or after something that it was not before or after. Tidy a second time changes nothing.

Evenly goes by the order of the middles. If there is no room, the shapes go over each other by the same amount. What is turned is arranged by the box that is round it. The grip is there when the shapes are side by side and none is over another. It stays under the pointer. The gap goes to a whole part of the grid where that takes the grip no further from the pointer than the pull, and is not less than nought. As in any drag, nothing changes while the pointer is within a pixel of where it began, so taking hold of the grip of an uneven row does not make it even.

### 3.9 The keyboard

Everything on the page can be done without a pointer.

| Key | Does |
|---|---|
| Tab, Shift-Tab | Selects the next or last shape, in reading order |
| Ctrl-Shift and a cursor key | Selects the nearest shape in that direction |
| Insert | Keeps what is selected, and adds to it what Tab or Ctrl-Shift and a cursor key selects next |
| Cursor keys | Move by one part of the grid. With Shift, by a whole step. With Ctrl, by 0.1 mm |
| A letter or a number, F2 | Edits the words |
| Ctrl-R, Ctrl-T | Makes the next shape, of the same symbol, to the right or below, joined, and edits its words |
| Ctrl-L | Joins the selected shapes, in the order in which they were selected |
| Ctrl-D | Makes a copy one step away. Again repeats the last step's distance |
| Ctrl-J, Ctrl-U | Group, ungroup |
| Ctrl-A, Escape | Selects all, or nothing |
| Ctrl-B, Ctrl-I | Bold, and slanting words: the part that is selected while they are edited, or else all of them |
| Ctrl-X, Ctrl-C, Ctrl-V | Cut, copy, paste. A paste goes to the pointer if it is over the page |
| F7, Shift-F7 | Picks up a look, and gives it to what is selected |
| Delete, Shift-Delete | Deletes. With Shift, the shapes on both sides are joined |
| Ctrl-Z or F8, Ctrl-Y or F9 | Undo, redo |
| Ctrl-G, Ctrl-K | Shows the grid, snaps |
| F5, Shift-F5, Ctrl-F5 | The whole page, what is selected, 100% |
| Page Up, Page Down | The page before or after |
| Ctrl-O | Back to where a link was followed from |
| F1, F4, F11 | Help, Find, full screen |
| F3, Ctrl-S | Save as, Save |
| F6 | From the page to the pane at the right, the pane at the left, the bar and the page tabs, and back to the page. A pane that is put away is passed |
| F10 | The menu of what is selected, beside it |
| Ctrl-P, Ctrl-E | Print, export as last time |
| Ctrl-F2 | Closes the window |

Tab goes along the rows of shapes from left to right, a container before what is in it, and then through the connectors, so that their words and bends can be reached. Insert keeps what is selected, and what Tab or Ctrl-Shift and a cursor key then selects is added to it, in order. With nothing selected, the cursor keys scroll, with Shift or Ctrl as well. The nearest shape is the one that is least far ahead, where being to the side counts twice. Undo and redo select what was selected then, and show it.

Most of these give a program a code of their own. Page Down and Shift-Down have the same one, and so have Page Up and Shift-Up, and Delete and Shift-Delete, so the program also asks whether Shift is held. Ctrl-H and Backspace do not, nor do Ctrl-Return and Return, nor Ctrl with a digit and the digit, so those are not used. A key that means nothing here is passed on to the desktop. Sizes are typed in the foot or the pane. The bends of a selected connector, and the points that its ends are joined to, are fields in the pane too.

## 4. Properties

### 4.1 The pane

The pane at the right of the window shows every property of what is selected, under headings that open and close, and stays as the user left it. There is no Apply button. The page changes when a field is left or Return is pressed.

With nothing selected, the pane has the page and the document, open, and under them the document's colours, the grid, the current layer by its name, the layer's grid and the guides, closed, so that all of it is seen at once.

- **What is open at first:** what the thing is, its place, its fill, line and text, and what only its kind has, as the ends of a connector. The others, as the shadow, are closed. What the user opens or closes stays so for every object, and is kept in Choices for the next time. A choice under Properties in the menu opens its heading.
- **What is typed in the pane has the connectors follow**, in the same step: the size of a shape, its points, and the ends, the bends and the route of a connector.
- **A list**, as the regions of a memory map, the colours of a gradient or the points of a shape, is a small table with New, Copy and Delete, and the cells of the row that is selected are fields under it. The last line is empty: what is typed in the fields there makes a new row. Return goes to the next field, the colour too, and from the last to the next row, so a table is filled in without the pointer. Where the rows share out the shape, as lanes and the areas of a memory map do, their sizes are those that are drawn. A size that is typed is drawn so: the shape grows or shrinks by the difference, and the other rows stay as they are. At most ten rows are seen, with a scroll bar, so that the fields stay beside them. A click gives the list the keys: the cursor keys, Page Up, Page Down and Home select a row, Delete takes it out and never the shape, Return goes to its fields, and Escape goes back to the page. Escape while a row is dragged leaves it where it was. A field that has a length already is come to with the caret after it, and a new length typed there takes its place. The columns are as wide as what is in them, lengths are without their unit, and the list does not get shorter while rows are taken out, so that Delete stays under the pointer. A drag of a row puts it in another place. Each of these is one step.
- **The ends** of a connector show the shape and have the point as a menu, or the place on the page when the end is free. **A link** has a kind (a page, a place on the web, a file or none) and then what suits that kind: the page and the shape are menus. In a menu the second of two with one name is shown as “Warm (2)”, for pages, layers, styles and shapes. When the page or the shape has been deleted, the pane says “(deleted)”; the link stays, so that Undo brings all of it back.
- **Return** in a field goes to the next one, and from the last back to the page. In every field for a figure or a colour, what is typed first takes the place of the old value, "Green" too; after a cursor key or Backspace the old value is changed.
- **A colour** is said by its name in the document, as Paper, Green or Deep teal, and a name can be typed. The squares under it are the document's colours, × is none, and “...” opens the colour picker.
- **A connection point** is said by its side: Top, Left 2. Its name in the file can be typed too.
- **What a symbol works out**, as a sum in its words, is shown as its result.
- **As the style** is always there for an object with a style, and is grey while nothing differs, so nothing moves.
- What cannot be used just now, as the angle of a flat fill, is left out. What is locked is shown in grey, but what would mean nothing for it is left out all the same.

- **Several objects.** The pane shows the properties that they all have. Where they differ, it says "mixed", or a tick has a bar in it. A value that is typed goes to all of them. `+5` or `*2` changes each from its own value, and if that is not possible for one of them, none is changed. Those that a setting means nothing to are passed over, as a flat fill is when an angle is set. X and Y are different, because the same place for all of them would stack them: X and Y are those of the box round everything that is selected, and a new value moves them all together. `+5` there moves them all by 5. The box is that of the shapes as they are turned, without those that are locked, and a line between two of them goes with them. X and Y are there as soon as one shape is selected, whatever lines are selected with it: those have no X and Y, and a free end of theirs moves with the shapes. What is not in the pane, because not all of them have it, cannot be set in another way either.
- **Locked.** A locked object can be selected. Only its lock can be changed until that is off, and it is passed over when several are changed. The lock of a group is that of all that is in it, and the lock of a container is only its own. A group with something locked in it, or something on a locked layer, is not moved, sized, turned, flipped or put on another layer, and the foot names what is in the way: it would come apart if that stayed behind. A container is not moved then either. A connector that is joined at both ends is not in the way, because it goes where its shapes go.
- **Numbers.** A field takes a number in the unit shown, or with a unit: `mm`, `cm`, `m`, `in`, `pt` or `px`. It takes a sum with `+ - * /` and brackets, such as `210/3` or `1in + 5`. What has no unit is in the one shown, which for a grid is the grid's own, and `1/4in` is a quarter of an inch. A length divided by a length is a number and not a length, so `/2in` is refused, and `3cm*(20mm/5mm)` is not. A text that begins with `+`, `*` or `/` goes on from the value that is there, for one object as for several, so five less is `+-5`, and `-5` is a place. If one of several objects cannot have its new value, none changes. A length is shown to a hundredth of a millimetre or better: two places in mm, pt and px, three in cm, four in inches and five in metres. The wheel and the cursor keys change it by one step, and by ten with Shift. An angle goes on after a whole turn, so 350 and 15 more is 5. A value that is not possible turns red, and the last good value stays.
- **Where a value comes from.** A value from a style or from the symbol is in grey, and one of the object's own is in black. "As the style" removes the object's own. Where several fields are one thing, as the four margins are, or the parts of a fill or of a shadow, each has its own colour of words and goes back alone, and the others stay. The kind of a fill goes back without its colour. A layer that uses the document's grid shows it in grey, and has a grid of its own as soon as something of it is changed.
- **The menu.** MENU on an object sets the properties that are changed most, for those who would rather not cross the screen. Its entry Properties has the headings of the pane, and opens the pane at the one that is chosen, so nothing is further away than that.
- **Copying a look.** F7 picks up a look, and Shift-F7 gives it to others.

### 4.2 Styles

A **style** is a named set of any of the properties of a look: fill, line, text, shadow, ends. An object has at most one style, and its own values over it. Changing a style changes all that use it. "New from selection" makes one, and "Change" takes what is selected as the style's new look. Styles are in the document, and can be kept with the choices for other documents. A colour that is different in the other document is taken there as its value.

- An object that is given a style loses its own values for what the style has, or it would not look like the style. The rest of its own stay.
- "New from selection" takes the style and the object's own values together, and the object then uses the new style. An object that has only its symbol's look gives no style.
- "Delete" asks about a style that is in use. The objects go on looking as they do, with the style's values as their own; or they go back to the look of their symbol; or they take another style. The first is what is offered. It is asked in a window of its own, with all the other styles in its menu.
- A look that is picked up with F7 is all that makes the object look as it does, wherever it comes from. The other object takes the style, and as its own only what neither the style nor its symbol says. A shape takes nothing that only a connector has, and the reverse. Where the words are, their margins, and how a connector finds its way are not copied.

The document's sixteen **colours** have names and work in the same way. A shape that is Blue changes when the document's Blue does, so a whole diagram is made paler, or grey for printing, in one step. The user may add colours. One that is deleted leaves its value with whatever was drawn in it. A colour that is given another name, in the document's list or in the Styles window, is still the same colour for all that is drawn in it, and keeps its place in the list. The sixteen cannot be deleted or renamed, and go back to their first values instead. A document's colour is always solid, so one of them that is made less solid for one object becomes a value there.

### 4.3 The properties by kind of object

"On the page" says how a property is changed without the pane. The key in the file is in [section 2.4](#24-every-key-in-the-file). S is a shape, C a connector, G a group, P a picture and K a container.

| Property | Values | For | On the page |
|---|---|---|---|
| **What it is** | | | |
| Words | Text, with bold and italic parts | S C K | Type |
| Name | Text, for Find and links | all | |
| Symbol | Any symbol | S K | Hold a new symbol over it |
| Lanes | Names, widths and colours. Across or down | K | Drag the line between two |
| Kind of line | Any kind in the stencils | C | |
| Its own properties | As [M44a](M44a-trammel-stencils.md#22-the-properties-of-a-symbol) says. A table's rows and cells are one | S K | Violet grips. Double-click a cell |
| Layer | A layer | all | |
| Style | A style, or none | S C K | |
| Locked | Yes, no | all | |
| Shown | Yes, no | all | |
| **Fill** | | | |
| Kind | None, flat, linear, radial, conical, diamond | S K | |
| Colour, or stops | Colours, each with an opacity | S K | Drop a colour on it |
| Angle, middle, repeat | Degrees, a place, once, reflected or repeated | S K | Two handles on the shape while Fill is open |
| Opacity | 0 to 100% | all | |
| **Line** | | | |
| Colour | A colour | S C K | |
| Width | 0 to 20 mm. 0 is none | S C K | |
| Dashes | None, dots (0.4 1), short (1.4 1), middling (2.6 1.4), long (5 2), dash and dot (2.6 1 0.5 1), dash and two dots (2.6 1 0.5 1 0.5 1), or lengths typed | S C K | |
| Corners of the line | Round, square, cut off | S C K | |
| Double | Yes, no | C | |
| **Shape** | | | |
| X, Y | A length, from the grid's origin | S G P K | Drag |
| Width, height | A length, 0.5 mm at least | S G P K | Corners and edges |
| Keep proportions | Yes, no | S G P K | Shift |
| Turned | Degrees. A container does not turn, because its members would have to | S G P | Round handle |
| Flipped | Across, down | S G P | |
| Corners | A radius, or as the symbol | S K | Violet grip |
| Shadow | None, or a colour, distance, angle and blur | S K P G | |
| **Text** | | | |
| Font, weight, slant | Any font installed | S C K | Ctrl-B, Ctrl-I |
| Size | Points | S C K | |
| Colour | A colour | S C K | |
| Across, down | Left, middle, right. Top, middle, bottom | S K | |
| Place | Within, or above, below, left or right of it | S K | Drag the words |
| Margins | Four lengths | S K | |
| Line spacing | 0.8 to 3 | S C K | |
| When too long | Goes over, shrinks, makes the shape higher, or ends in dots | S K | |
| Grows with the shape | Yes, no | S | |
| **Connector** | | | |
| Route | Square, straight, curved | C | |
| From, to | A shape and a point, a shape, or a place | C | Drag the end |
| Start, end | One of 17 ends, below | C | |
| Size of the ends | 50 to 300% | C | |
| Bends | Their places, or none | C | Drag a part |
| Corners | A radius | C | |
| Goes round shapes | Yes, no. For square routes only | C | |
| Jumps over lines | None, arc, gap | C | |
| Joins its own kind | Yes, no | C | |
| Labels | For each: words, place along it, distance from it, with or without paper behind, font, size and colour | C | Double-click, drag |
| **Container** | | | |
| Holds what is dropped | Yes, no | K | |
| Grows to fit | Yes, no | K | |
| Margin | A length | K | |
| Closed | Shows only its heading and one line for each connector | K | The arrow in its heading |
| **Connection points** | | | |
| Points | Name, place, direction, and which way data goes | S K | Drag along the edge |
| **Link** | | | |
| Goes to | A page, an object, a file or an address | all | |
| **Notes and data** | | | |
| Note | Text that is not drawn, shown when the pointer rests | all | |
| Data | Names and values, which `{name}` in the words shows | S C K | |
| **Picture** | | | |
| Cut | Four parts of the picture | P | Alt and a corner or an edge |
| **Layer** | | | |
| Name, mark, opacity | Text, a colour, 0 to 100% | layer | Double-click its name |
| See, lock, print | Yes, no | layer | The ticks |
| On every page, connectors go here | Yes, no | layer | |
| Grid | The document's, its own, or none | layer | |
| **Grid** | | | |
| All of section 5.1 | As it says | document, layer | |
| **Guide** | | | |
| Place | A length | page | Drag |
| **Page** | | | |
| Name, size, direction | A paper, a size, or "as large as its content" | page | Drag its tab |
| Paper colour | A colour, or none | page | |
| **Document** | | | |
| Title, author, date | Text | document | |
| Units | mm, cm, m, in, pt, px | document | |
| Colours | Sixteen or more, with names | document | |

- **Words** are in the first of the symbol's places for them. A symbol that says nothing about words, such as a step or a box, has them in its middle, and shows its name there at first. A table has no words of its own, only those of its cells.
- **A colour is dropped** from a square under a colour in the pane, or from the large patch of the colour picker. What would take it is outlined, and named at the foot. Inside a shape it is the fill, within 4 pixels of its edge the line, and on a connector the line. A shape that is only words gives its words the colour. Something locked is passed by, and the foot says so. One drop is one step, and Escape while it is dragged gives it up.
- **The document's colours** are a row of squares under each colour in the pane, with the one that is used now outlined in red, and a cross for none where that is possible. A click uses one, by its name, so the thing follows the document's colour.
- **Opacity and shadow of a group** are those of what is in it, because a group is not drawn itself. They are "mixed" when the members differ, and a shape that joins the group later has its own.
- **The shadow of a picture** is grey in the pane until it is drawn (section 15).
- **Corners** shows the radius that the symbol has, so `+1` makes it rounder by a millimetre. It is grey for a symbol that has no corners of that kind, such as a decision.
- **A font that is not installed** is taken, because the document may be for another computer, and the foot says that the words are shown in another.
- **A page** has "Its own size" among its sizes only when it has one. A new width or height gives it one.
- **X, Y, width and height of a group** are those of the box round its shapes. Changing them moves and sizes all that is in it. A group is turned about the middle of its members' middles, and does not turn if there is a container in it. Its layer is that of its members, so they go with it.
- **What moves with a shape**: all that is in it, and the bends of a line whose two ends both move. A width that is typed leaves X and Y as they were.
- **Another symbol**: a shape that still has its symbol's first size takes the first size of the new one, about the same middle, but it does not go over the top or the left of the page. One that has been sized keeps its size. Properties and words that the new symbol has no use for stay in the file, so changing back loses nothing. A connector whose point has gone goes to the nearest one.
- **A symbol with more rows**, as a memory map or a table has when areas are added, keeps its place and its size, and the rows share the room. This is so for every symbol that comes with !Trammel, and a test tries them all.
- **Lanes, across or down** changes the symbol for its partner, `lanes/lanes` and `lanes/lanes-down`, and the shapes in the lanes go with it.
- **A container that is put on a higher layer** takes with it those of its members that would be behind it.
- **Connectors go here** is on one layer at the most, so turning it on takes it from another.
- **Shadow** falls 1.4 mm to the lower right at first, with a blur of 1.5 mm, in the ink at a third of its opacity. At a distance of 0 it falls no way, so its angle is grey, and a new distance starts at 45 degrees.

The ends are none, arrow, open arrow, hollow arrow, diamond, hollow diamond, dot, ring, bar, cross, half arrow, socket, and the five of the crow's foot: one, many, one or many, none or one, and none or many.

## 5. The grid

![The Export, Grid, Find and Styles windows](M44-trammel/mockups/5-export-grid-find-styles.svg)

### 5.1 What can be chosen

| Setting | Values | First |
|---|---|---|
| Kind | Squares, dots, crosses, isometric, none | Squares |
| Every | Two lengths, across and down, from 0.1 mm to 1 m. Isometric has one, the first: the side of its triangles | 5 mm by 5 mm |
| Parts in each | 1 to 20 | 1 |
| Units | mm, cm, m, in, pt, px | mm |
| Starts at | A place on the page | Its top left |
| Colour | Any, with an opacity | Pale blue |
| Pull | 0 to 10 mm. 0 shows the grid and does not snap | 2 mm |
| Snap to | The grid, other shapes, equal gaps, sizes: each on or off | All |

The grid is behind the objects, and is never printed or exported. A million lines or marks are drawn at a time, which is more than any window has. What needs more, such as a large page of dots at a large scale, is drawn in strips, and is never left out without a word. Its lines keep their thickness at every scale. When they would be less than 6 pixels apart, the parts are left out, and then all but every second, fifth or tenth line, and so on with 20, 50 and 100. The lines across and the lines down are thinned separately, and always counted from where the grid starts. **Only the lines that are drawn pull** (M44-R09), so at a small scale a shape snaps to every second or fifth line.

Isometric has lines straight down and lines at 30 degrees either way from across. Three of them meet at each place. Dots and crosses are where the lines of the squares would cross, and those of the parts are smaller and paler.

The place of a grid line is worked out from its number and never by adding steps, so the hundredth line of a grid of a tenth of an inch is exact.

### 5.2 The grid and the layers

**There is one grid for the document, which all layers use at first, and any layer may have its own or none.** The current layer's grid is the one that is drawn, and the only one that snaps.

One grid for everything is right most of the time, because shapes on different layers have to line up. Yet a frame wants its own margins, isometric racks want an isometric grid, and notes want no grid. If the grids of several layers were drawn at once nobody could tell which one was pulling. So the grid that is seen is the grid that acts, and a click on another layer shows its grid.

The rulers start where the current grid starts.

The Grid window says at the top whether the document's grid or the current layer's is being set. For a layer that uses the document's, its own is made when the first setting is changed. A drag of the slider for the pull is one step.

## 6. Connectors and how they find their way

### 6.1 The three routes

- **Straight** goes from end to end, through any bends placed by hand.
- **Square** goes across and down only. It is the first setting.
- **Curved** is one smooth curve that leaves and arrives square to the shapes, through any bends.

### 6.2 Square routes

The router finds **the cheapest of all the ways that go across and down** from one end to the other. The cost of a way is:

| For | Cost, as millimetres |
|---|---|
| Its length | The length |
| Each bend | 9 |
| Each connector crossed | 5 |
| The same, less than 5 mm from an end of that connector, where its arrow is | 12 more |
| Each part along another connector that is not of its own tree, less than 1.6 mm from it | 14, and as much again as the length that it is so near |
| The same, less than 0.8 mm from it, where the two would be read as one | 40 more |
| Each time over a heading, or a container's title | 25 |
| Length along a connector of its own tree: one of the same kind with the same end | A fifth of the length |

The last makes the connectors from one shape to several run together as a tree, as a signal in a circuit does.

What costs something is always a box, and a part that only touches the edge of a box is not in it:

- A shape's box has the clearance round it, and no part may go into it.
- Each part of another connector has a box 1.6 mm round it. A part of the new way that goes into the box pays once: 14 if the two run in the same direction, and 5 if they cross. If they run in the same direction, each millimetre of it that is in the box costs 1 more.
- It has another box 0.8 mm round it. A part in the same direction that goes into that one pays 40 more.
- The last 5 mm at each end of another connector, or the whole of its part there if that is shorter, have a box 1.6 mm to each side. A part that crosses in it pays 12 more. This is not so if the two connectors share that end.
- The new way's own first and last part, from the point to where it may turn and 3 mm at least, have a box 1.6 mm to each side. A part that runs back in it pays 14. Without that a line could go back beside its own end.
- Words have a box 1 mm round them. Each part that goes into it pays 25.
- The way is counted from where it first may turn, to where it last may.

Two connectors may still lie on one another where they leave or reach a point that they share, or where both run along a third with which each is a tree, and where any other way costs more.

Every cost changes only at the edge of a box, so there is always a cheapest way made only of those edges, the two ends' own lines and the connectors of the tree. The router works on that net of lines, with a search that always goes on from the cheapest place reached so far, counting the least that is still to come (Dijkstra's search, with an estimate that is never too high). More lines in the net would not give a cheaper way, and a test shows it. (This is not so for a line that leaves a place and comes back to it in the same direction, as any loop could be made smaller. Such a line has a rule of its own, below.)

What costs much and is seldom met, which is the 0.8 mm boxes and those of the arrows, is left out at first, but for what is near the two ends. It only ever adds to the cost. So a way that is the cheapest without it, and goes into none, is the cheapest with it. If it goes into some, those are counted and it is looked for again.

The router looks only at a **region** round the two ends. It is so large that any way that leaves it costs more than the limit. The limit is at first a little more than the least the way could cost. If the way that is found costs more, that cost is the next limit. So the region changes the time and never the answer, but for the two rules that follow.

**No connector may keep the user waiting.** On a full page a way that costs much would need a region with thousands of things in it, and most of what is searched there is never used. So the search has limits, all of them counts and not times:

- A region that is made larger has 600 things in it at most. If it would have more, it grows by half as much, and so on.
- After 40,000 places of the net have been searched for a line that has a way, no other pair of points is tried for it, and the region does not grow again.
- While no way at all has been found the region goes on growing, but to 2,000 things at most, and after 100,000 places no other pair of points is tried. Then the line is drawn as one that has no way. This is met where many shapes have been put down on others, as by a paste: both ends are open, and what lies between them is not. Without it one such line searched 1.7 million places, for 0.2 s and with 160 MB. In a paste of 400 shapes on others 599 lines went through something with this limit, and 595 without it. On the large page itself no line meets it.

A connector that meets none of them has the cheapest way of all. On the large page of section 7.3 the ways with these limits are 422 m long together, and 426 m without them. They have 9,779 bends and not 9,683, and cross 9,514 times and not 9,166. 99 m of them are beside another line, and not 112 m. A few single lines pay for it: one of 1.6 m has 17 bends with the limits, and 9 without them.

**A line whose ends are more than 150 mm apart**, across and down together, is looked for in two steps, because on a full page it passes thousands of others. The first step finds the cheapest way, and the pair of points, as if there were no other connectors but its tree. The second finds the cheapest way with everything counted, among those that stay within 40 mm of the way that the first found, or nearer than that, but not than 15 mm, if it is longer than 1.5 m. So this one is not always the cheapest of all. On the large page of section 7.3, a hundred such lines were 28.9 m long with their bends, and 29.1 m when each was looked for in one step.

**Parts are put in the middle.** A part between two others that go on in the same direction can often slide without costing more or less. It is put in the middle of the room that it has, or in line with the nearest part of its tree in that room.

- A line leaves a point in the point's own direction, and goes 3 mm clear before it turns. If the point is inside its shape's box, the 3 mm are counted from the edge of the box. An end that is on no shape has no direction.
- It keeps 3 mm from shapes. Where there is no way on the whole page, it tries with half that, and then a fifth. The 3 mm before it turns are made less in the same way. The last time that it tries, a shape that an end is nearer to than that is kept from only by as much as the end is, on that side, so that a line can leave a place close to a shape. If there is still no way, it is drawn as a plain elbow, by the first of these clearances with which that goes through nothing, or else by the smallest.
- From the point to where it may turn it has no choice, and so there may be no other shape on that part either. If there is, that point has no way.
- **Two points that face each other**, in line, less than 6 mm apart and with no shape between them, are joined by a straight line, however near they are. This comes before all the rest, because there is no room there to go clear and turn.
- **The red mark** says that a line goes through a shape that is in its way. The line's own shapes count too, but not for the part that leaves the one or reaches the other. It depends only on the page as it is, so it is the same after a document has been opened. A line with bends placed by hand has none, because it goes where it was put. Nor has one that is only an elbow while something is dragged. The mark is not exported, but the Export window says which lines have one.
- **A line from a shape to itself**, joined to it as a whole, has two different points. If both its ends are one point, or two in one place with one direction, it is a square of 6 mm that begins 3 mm out from the point and is on the clockwise side of it.
- A point of a shape that has no direction goes out by the nearest side.
- **These are not in the way:** containers, headings, a shape that has either end wholly inside it, and shapes that say so.
- **All sums are in whole thousandths of a millimetre**, so both processors do the same. When two ways cost the same, the one with fewer bends has it, and then the one whose first different step comes first of right, down, left and up.
- Connectors are routed one after another, in their order in the file, because each has to consider those before it.
- **The way that is found is kept in the file**, as `way`. What is on the page depends on the order in which things were moved, and so a document that is opened again must not be worked out afresh. "Route again", in a connector's menu and for the whole page, does that when the user wants it.
- A turned shape is in the way with the box that is round it. The direction of a point on it is the nearest of the four to its turned direction. Of two as near, as at 45 degrees, the one that is further clockwise has it.
- **A line joined to a shape as a whole** may use any of the shape's points, or the middles of its sides if it has none. So may a line whose point the shape no longer has. The cheapest pair of points has it, and of two that cost the same, the one that comes first in the shape. The pairs are tried in the order of the least that each could cost by its distance and direction, until that is more than the best that was found. At most 24 are tried once there is a way, and that is every pair of two shapes that have the four middles of their sides. **Where nothing is looked for**, the pair whose least cost by distance and direction is the lowest has it, with the turns that the line has to make and without anything that is in between. That is so where there is no way, and for a line with bends placed by hand, where it is the least to the first bend and from the last one.
- Straight and curved connectors do not go round shapes, and square ones take no notice of them.

These rules, with these numbers, drew the example pages. (The reference drawer has the same rules, written a second time from this section. On all five example pages it finds the same ways as the program, 194 of 194, and those are the ways in the files. `tests/trammel/ways.py` compares the two on pages made by chance as well: shapes that are small, turned, flipped, in containers and in one another's way, points of the user's own, and bends placed by hand. The drawer differs on purpose in one thing: it has no quick first search for ends that are far apart, and always looks for the cheapest way. It is for whole pages as the file has them, and knows nothing of groups, hidden shapes, closed containers, pictures or drags. An earlier form had 3 for a crossing, and knew nothing of the arrows, the 0.8 mm and the length beside another. With those numbers the router drew one line on top of another, and two only 1 mm apart for 100 mm.) Without the ones about enclosing shapes, narrower gaps and trees, the large page had lines with no way through and pairs of lines that ran almost together.

### 6.3 Where lines cross and where they join

Where two connectors cross, the one that goes across has a small arc over the other, or a gap, or nothing. The connector that is higher in the layers does not decide it, so the drawing does not change when the order does. Lines that share an end do not jump, and where they part there is a dot if their kind asks for one. (No key in a look says so yet.)

A jump is 1.1 mm to each side of the line that it goes over, and there is none within 2.5 mm of a corner or an end. Lines that are less than 2.2 mm apart are jumped as one. A line on a hidden layer is not jumped.

### 6.4 Labels and ends

A connector has any number of labels, each at a part of its length from the start and at a distance from the line. A label has paper behind it, in the page's colour, so the line stops for the words. All the labels of a layer are drawn after everything else that is in it, so no line goes through words unless it is on a higher layer. When a line is routed again, a label stays at its part of the length, and moves along to the nearest straight part that has room. The words of a label are 8 points unless the connector or the label says otherwise, and its paper is 0.7 mm wider on each side. On a curve, the part of the length is that of the curve. An end has the size that section 4.3 gives it, times `ends`, however wide the line is, and its own lines are no wider than 0.5 mm. The line stops short of it where it is hollow or filled.

A curve leaves and reaches a shape straight, for 0.4 of the distance but at least 6 mm, and goes smoothly through its bends.

### 6.5 When something moves

1. While a shape is dragged, up to 20 of its own connectors are routed again for each picture, in their order in the file. The rest, and those whose ends are more than 400 mm apart, across and down together, are drawn as plain elbows until it is let go. So is each one for which more than 60,000 places of the net would have been searched for that picture. That is a count and not a time, so every computer shows the same. The others stay as they are.
2. When it is let go, the connectors that now pass through it are routed again too: those that go into its own box, without the clearance. So are those with a red mark, which may have a way now. No others change. **A connector that was not touched, and is not in anybody's way, never moves.**
3. A line with bends placed by hand keeps them. Only the parts that lead to the moved end stretch: the bend next to it slides along the part after it. This is worked out from how the bends were when the drag began, so that a drag through a place where two of them meet does not lose one. If they are together when it is let go, they are one. Such a line does not go round shapes. If both ends are moved together, the whole line goes with them, bends or none. One without bends that is then in a shape's way is routed again when it is let go. When a part next to an end is slid, up to 3 mm of it stay at the end.
4. A line that is joined to a shape as a whole may change to a better side, but only if the new way costs four fifths of the old or less, so that it does not flicker between two. When it is let go, the old side is the one that it had before the drag. So what is in the file does not depend on where the shape was dragged to on the way, or on how many pictures the computer made of it. A line changes its side only when something moves: while a part of it is slid, and when that is let go, it keeps the points that it has.
5. When a property changes a symbol's points, as when a field is put into a register, the same step joins each connector to the point of the same field in its new place. If its point has gone, it is joined to the nearest that is left, and the foot says how many were.
6. When a shape is deleted, its connectors are deleted too, unless Shift is held, which joins what was on both sides.

7. **Long work is done in pieces while the user goes on.** Letting go of 200 shapes, routing a page again, and opening a page whose file has no ways take the router a second or more. It searches 10,000 places at a time, for about 6 ms, and goes on when there is nothing else to do. Now and then the window shows what has come.
    - What only looks is done at once: scrolling, enlarging, the pointer over the page, and choosing.
    - **A rectangle** that is drawn meanwhile chooses at once what is certain to be in it: the shapes, and the connectors that have their way. When the last way is there it is looked at once more, before anything that waits is done. So Delete after it takes the same things whenever it was drawn. A click, or anything else that chooses, takes its place. What adds to what is chosen, or goes on from it, waits.
    - What would change the document waits until the ways are there, in its order and with the places where it was done. If something is chosen by other means than the page, as by Find or a link, what waits is done first, because it was meant for what was chosen then.
    - Paste and Duplicate are such work too. First all that is new gets its place and its container, and then the ways are looked for once. A connector that was copied with its way keeps it.
    - Whoever else wants the document has the work finished first, under the Hourglass: saving, exporting, printing, Undo and Redo, a value in the properties, a menu. So Undo takes back the whole of what was done, and nobody ever has half of it. The copy that is kept in case of a fault waits.
    - The ways are the same as if all had been done at once, because a connector that waits does not count for the others. So the file does not depend on how quick the computer is, or on what the user looked at meanwhile.
    - A page whose file has no ways is only looked at: its connectors are shown as the router finds them, and an export has the same, but the document has not changed. "Route again" puts them into the file. The full screen, the small pictures of the pages and the clipboard have the same ways. They and an export take those that the window has found. Those of a page that no window shows are looked for once by whoever draws it, and the full screen shows the Hourglass meanwhile.
    - If a piece of the work fails, because there is no memory for it, the user is told, the copy of what is not saved is kept, and the rest can still be done. The connectors that had no way yet stay as they are shown.

A document that is opened gives the router its shapes and connectors in any order. A connector that comes before its shape waits for it, and one whose shape never comes keeps the way that the file has.

## 7. Small and large diagrams

![A large diagram of a computer](M44-trammel/mockups/2-large-architecture.svg)

### 7.1 Finding the way

- **Scale** from 2% to 6400%. The scale is in the foot, and can be typed.
- **The whole page box** is a small picture of the page with the part in view marked. When a page as large as its content grows or shrinks, the old picture stays, in its place, until the new one is ready. Dragging the mark moves the view, and dragging a corner changes the scale. The opposite corner of the mark stays where it is, and the mark is never smaller than 6 pixels, so that it can be held.
- **Find** (F4) looks in words, names, notes, data and symbols, on all pages and in hidden layers. The results are a list, and a click shows the object. "Select all" selects them, so that all the caches can be changed at once. Replace changes words only, also those of cells and labels, as one step, and what is new looks as the first letter of what it replaces.
    - The results are in a fixed order: the pages, the objects of each from back to front, and for each its words in the order of Tab, its name, its note, its data and its symbol's name. The words that a symbol has at first are found too, and a replacement makes them the shape's own.
    - Large and small letters are the same unless it is asked for, and it can look for whole words only, which are those that two presses select. A letter is not found in the same letter with a mark, because they are different characters. A field is found by its name and not by what it shows, also in the words that the symbol has at first. All of a field can be replaced, with its brackets, but not a part of its name.
    - Things that are locked are found, and are not changed.
- **A shape is once in the list** for the name of its symbol, and only if none of its own words were found.
- **Find can also ask** for a symbol, a layer, a style, a kind of object, and a property with its value or with any. All that is asked for has to be so. A property of the look counts wherever the shape has it from: itself, its style or its symbol. So does the value that a symbol has for a property at first. What everything has if nobody says otherwise, as a line's black, counts only when that value is asked for. The list has these results by pages, then down the page and from left to right, and says which are hidden and which closed container has to be opened to see one. They are hidden by the same rules as on the page (section 2.4), so a connector to a hidden shape is hidden too, and one between two shapes in a closed container says that this has to be opened.
- **The Pages tab** has a small picture of each page, its name, and which page leads to it, or where it leads. A click shows the page and a drag puts it in another place in the order. New makes a page like the one that is seen, after it; Copy makes one with all that is on it; Delete has no question, because one Undo brings it back, but the foot says how many things on other pages led to it. The name is a field. The cursor keys go through the list, Return goes to the name, and Escape while a page is dragged leaves it where it was. In a document of a newer !Trammel, New, Copy, Delete and the name are grey.
- **The Find window** stays open while the user works. It moves to another side of the page when it would cover what was found, and Escape closes it and gives the page the keys. Return in the words goes to the next, and Return in the new words replaces.
    - Replace changes the one that is selected and goes to the next after what was put in, so that “core” becomes “Core X” once and not again. What cannot be changed is passed, and the window says why: it is locked, or a name, a note, data, a part of a field or a symbol's name. After the last it says so, and begins again only when Find next is used.
    - Replace all, and Select all, are for everything that was found. The list shows the first 1000. Replace all says how many were changed, and how many were left.
    - A shape whose own Shown is off is found, and Find can select it, so that Shown can be ticked again. A click or a rectangle on the page cannot. What is on a hidden or a locked layer is not selected, and the window says so.
    - The limits under “Only some of them” count when that part is closed too, so its heading names them. “All of them” takes them away.

### 7.2 Dividing a diagram

- **Links.** A shape that leads to another page has an arrow at its corner. Ctrl-O goes back, to the same place, scale and choice as before.
    - "Link to here" in the menu of a page makes what was selected last on another page lead to this one, or to the shape that is selected here. So a link is made by selecting at one end and going to the other.
- **"Make a page of these"** moves what is selected to a new page and leaves one shape in its place, with a link. The connectors that went to the outside are joined to that shape, and on the new page they end at named markers. The shape is no larger than what was there. The page has the name of the container, or of the only shape, that was selected, and otherwise "Page" and a number.
    - A connector that is cut becomes two. The first stays on the old page and goes to the new shape. The second is on the new page and ends at a marker, which has the name of the shape outside and a link to it. One marker serves all the connectors to the same shape.
    - What is moved stays as it was laid out, and is brought to the top left of the new page by whole steps of the grid. The new page is as large as the old one, or as its content if that does not go on it.
    - Nothing that is locked is changed. If one of the shapes is locked, or a connector that would be cut, moved or taken out of its group, or the layer of one of these, nothing is done and the reason is given. A shape outside may be locked, because only its connectors change. A marker is on the layer of the shape that it stands for, or, if that is locked, on that of the shapes that moved.
    - It is one step for Undo.
- **"Put a container round"** makes one that is behind what is selected, with room for its name. If all that is selected is in one container the new one is in it too.
- **Containers** hold shapes, move with them and can be **closed** to one box, with Closed under Arrange or in the pane. What is joined to the inside is then drawn to the box.
    - Only `closed` changes in the file. Every connector keeps its ends and its way, so that a container that is opened again is as it was.
    - A connector between two things in one closed container is not drawn. Of closed containers in each other the outermost is the one that is seen.
- **Lanes** are a container with parts. A shape belongs to the lane that it is in.

### 7.3 How fast

These are targets, for the slowest computer that ROSLIN supports at the time. The **large page** has 2,000 shapes and 3,000 connectors, and the **large document** has 50 pages and 20,000 objects.

| What | Target |
|---|---|
| Move 1 shape with 10 connectors, on the large page | Each picture in 16 ms |
| Move 200 shapes with 300 connectors | Each picture in 33 ms |
| Scroll or enlarge the large page | Each picture in 16 ms. Words may sharpen after 100 ms |
| Find what is under the pointer | 0.2 ms |
| Route 1 connector on the large page | 0.3 ms usually, 5 ms at most |
| Route the whole large page again | 2 s, in the background |
| Open the large document | 1 s to the first page |
| Save it | 0.5 s |
| Memory for it | 200 MB |

The reference drawer, in Python, routes 105 connectors among 102 shapes in 0.3 s, and the time grows faster than the number of shapes. The router in C++ therefore looks only at a region round the two ends (section 6.2).

It was measured on an Arm Mac of 14 processors, on a made page of 2,000 shapes, 30 mm by 17 mm on average, and 3,000 connectors. Of these, 2 in 100 go to a shape anywhere within 25 columns and rows, up to 2.3 m away. For a shape with 10 connectors, and one with 20, eight pages were made, each with such a shape in the middle, whose connectors go to shapes within 2 or within 6 columns and rows.

The router's times are the processor's own. The Mac was never at rest: the first figure of two is with about as much other work as it has processors, and the second with three times that.

| What | Target | Measured |
|---|---|---|
| Find what is under the pointer, among 18,524 boxes | 0.2 ms | 0.001 ms |
| Move 1 shape with 10 connectors | 16 ms | 4 to 12 ms usually, 14 or **22 ms at most** |
| Move 1 shape with 20 connectors | | 5 to 10 ms usually, 13 or 19 ms at most |
| Move 200 shapes with 390 connectors | 33 ms | 11 or 22 ms at most |
| Route 1 connector | 0.3 ms usually, 5 ms at most | **0.45 or 0.54 ms usually**, 4 or 5 ms for 19 in 20, **25 or 33 ms at most** |
| Route the whole page again | 2 s | 1.4 or 1.6 s |

The limit of section 6.5 on the work for a picture is what keeps a drag near its time. On this full page it leaves up to 4 of 10 connectors, and up to 17 of 20, as elbows until the shape is let go. The longest times for one connector are those of lines of a metre and more. The most memory that the whole test had was 125 MB.

When 200 shapes are let go, their lines take about half a second. That, and routing a page again, can be **done in pieces**: the router stops after so many places of the net, and goes on when it is next asked. Meanwhile the lines that wait are shown as they were, or as elbows, and do not count for the others, so the ways are the same in the end as if it had been done at once. The window does so (section 6.5, rule 7). One connector is the smallest piece, but for a very long one, which is two.

**The whole program without its window** was measured in the same way, on an Arm Mac with other work going on, but less than it has processors for: the hand, the router, the drawing and the painting, for a view of 1,600 by 1,000 pixels. `trammeltest DIR large-times`, with `TRAMMEL_TIMES` set, does it again. The page is another one, with two fifths of its shapes in containers. 3 in 100 of its connectors go to a shape anywhere on the page, which is 2.4 m wide.

| What | Target | Usually | At worst | |
|---|---|---|---|---|
| Move 1 shape with 10 connectors | 16 ms | 8.6 ms | 14.2 ms | Met |
| Move 200 shapes with 367 connectors | 33 ms | 24.9 ms | 27.7 ms | Met |
| Scroll by 40 pixels for each picture | 16 ms | 1.3 ms | 2.1 ms | Met, and always sharp |
| Paint all of the window, at 100% | 16 ms | 7.4 ms | 8.2 ms | Met |
| Paint all of the window, with the whole page in it (14%) | 16 ms | 13.2 ms | 16.1 ms | Met by 97 in 100 |
| Enlarge by 4% for each picture | 16 ms | 7.0 ms | 16.4 ms | Met by 99 in 100, and always sharp |
| Find what is under the pointer | 0.2 ms | 0.16 ms | 0.29 ms | Met by 99 in 100 |
| Route 1 connector | 0.3 ms usually, 5 ms at most | 0.30 ms | **51 ms** | **Missed** by 3 in 100 |
| Route the whole page again | 2 s | 1.5 s | 1.5 s | Met |
| One piece of that work | 20 ms | 1.3 ms | 22 ms | Met by 641 of 642 |
| Open the large document, to the first page | 1 s | 0.04 s | 0.06 s | Met. With the page's 240 connectors routed it is 0.09 s |
| Save it | 0.5 s | 0.014 s | 0.015 s | Met, without the disc |
| Memory for it | 200 MB | 147 MB | | Met, when all 50 pages have been seen |

**The window itself** is measured by `trammelwintest OUT PROGS large`, on the same page in a window that shows about 1,300 by 900 pixels of it. What counts is the processor's time in one pass of the main loop, because nothing else can be done during it. With `TRAMMEL_TIMES` set the test demands 50 ms at most.

| What the user does | The longest pass | On an old Mac |
|---|---|---|
| Opens the page from a file without ways, and scrolls while they are looked for | 25 ms | **131 ms** |
| Scrolls at 25%, 100% and 400% | 12, 6 and 3 ms, where the scale changes. Else 2 ms | **67**, 20 and 17 ms |
| Changes the scale by steps from 10% to 200% | 19 ms | **152 ms** |
| Routes the page again, and scrolls meanwhile | 31 ms | **177 ms** |
| Drags 1 shape, and lets it go | 10 ms | 39 ms |
| Drags 199 shapes with 196 connectors, lets them go, and scrolls while the ways are looked for | 26 ms | **126 ms** |
| Undoes that, and saves | 27 ms | **89 ms** |
| Chooses everything | 48 ms | **220 ms** |
| Moves 1 shape by a key, also with the list of the pages open | 27 ms | **79 ms**, and **128 ms** with the list |
| Moves 395 things by a key | 34 ms | **172 ms** |
| Pastes 401 things | 49 ms | **193 ms** |
| Duplicates them | 25 ms | **169 ms** |
| Puts them in a group | 31 ms | **85 ms** |
| Undoes one of these | 34 ms | **163 ms** |
| Saves while the whole page is still routed | 1.6 s, under the Hourglass | 6.2 s, under the Hourglass |

These are from one run, with nearly as much other work as the first Mac has processors. The program had 169 MB at most in it, and 147 MB on the old Mac. A search of the router gives its memory back when it is done: before that rule one paste left the program 310 MB larger. The old Mac is an Intel one of 2013, which had nothing else to do. It takes three to five times as long for everything, so on it **the targets are not met on the large page**, but for scrolling. The page can be worked on. Of what is in the table, only to choose everything stops it for more than a fifth of a second without the Hourglass. Routing the whole page takes 6.2 s there, one connector 1.1 ms usually, a move of 1 shape 30 ms and one of 200 shapes 121 ms.

- **One connector may still take 51 ms.** 5 ms is not met for 83 of the 3,000. The limits of section 6.2 were chosen for pieces of about 20 ms, with ways that are nearly as good as without them. Lower ones would keep to 5 ms, and give more connectors a way that is not the best. Nothing in the window waits for it: while something is dragged the limit for a picture applies (section 6.5, rule 1), and long work is done in pieces.
- **When 200 shapes move**, two thirds of the time goes to making the 200 shapes and 367 connectors into display lists again, and painting them.
- **A page of 8,000 shapes and 12,000 connectors** has no target. It scrolls in 12 ms for each picture, and all of the window takes 17 ms at 100% and 32 ms at 14%.

### 7.4 How it draws

1. Each object is turned into a **display list**: paths, words with their places, and pictures, in millimetres. The screen, the SVG, the PNG and the PDF are all made from it, and from nothing else.
2. The display list is made again only when the object changes.
3. **The window keeps one picture of the part of the page that it shows** (`kept.*`), and draws only what is new of it, straight from the display lists: the strip that is scrolled into view, and the places where something was and is. The Wimp has all of a window painted at every scroll, so the rest is copied, at the place where it is now. Everything is drawn again when the scale, the page, the paper or the grid changes.
    - What is chosen, the guides, and the words that are being written are drawn over the copy in the same pass. So nothing blinks, and nothing is ever older than the rest or blurred.
    - The picture needs 4 bytes for each pixel of the window, which is 5 MB for one of 1,300 by 900. Each window has its own.
    - It has the pixels that the page drawn in one piece would have, but for the soft edges of the lines that an edge of what is new cuts.
    - The page was to be drawn in tiles that are kept. They needed 64 MB for each window, and a page that is enlarged was blurred until they were ready, while all of a window is drawn in less than 16 ms on the computer of section 7.3. So the window does without them.
    - A picture of a drag changes the document up to three times. The window asks what is new once, when it draws.
    - **The small pictures** of the pages, in the list and in the whole-page box, are made when nothing else is to be done, a few milliseconds at a time. After a change they stay as they were until nothing has changed for a second. A page that has no picture yet is shown as an empty sheet.
    - A shape that has only moved keeps its drawing. So does everything else when a symbol or a kind of line comes into the document that nobody used before.
4. **The tiles** (`tiles.*`) can still make a page on other threads, at any scale, and keep it. Nothing in the window uses them. They are 256 pixels wide, are clear so that the paper and the grid are drawn under them, know which part of them is no longer right, and have a limit to their memory. Put together they are the page drawn in one piece, but for the soft edges of the shapes that the edge of a tile cuts.
5. Words that would be less than 3 pixels high are drawn as a grey bar. Shadows are left out below 25%. An export leaves nothing out.
6. A line of words is as wide as its letters, one after another, in the font's thousandths of the size. Pairs of letters are not drawn closer together, unless the font has a table of pairs of the old kind, which the ones that come with !Trammel have not. A word goes to the next line if the line would be more than 0.001 mm wider than its room with it. So a line breaks at the same word on every computer.
7. A grid of cells, each with the objects that touch it, answers "what is here", "what is in this rectangle" and "what is in the way". A connector is found within 4 pixels of its line.

## 8. Output

### 8.1 What can be written

Export writes the whole document, the page in view, some pages or only what is selected, with the layers that are ticked. It remembers its settings for each document, and Ctrl-E does the same again.

| | SVG | PNG | PDF |
|---|---|---|---|
| Several pages | A file each | A file each | One file |
| Size | The page's, in mm, times a scale | Dots to the inch, or a size in pixels | The page's, or fitted to a paper, or cut into sheets with an overlap |
| Edge | The page, or round what is drawn with a margin | The same | The same |
| Behind it | Nothing, or the paper colour | The same | The same |
| Opacity | Yes | Yes, 8 bits | Yes |
| Words | As text, or as outlines | Pixels | As text, with the parts of the fonts that are used |
| Links | Yes | No. A list of areas for a web page can be written beside it | Yes, to pages, objects and addresses |
| Layers | A named group for each | Merged | Merged |
| Words for those who do not see it | The title, and each shape's words and note | The title | The title. The words can be searched |

- **SVG.** It is written by !Trammel itself, in plain SVG 1.1 with nothing that only one program knows. Each object is a group that has its id. A gradient that SVG does not have is drawn as a picture. "As text" gives the font's name and two others in case it is missing, and "As outlines" looks the same everywhere.
- **PNG.** Skia draws it with the same calls as the screen, without the grid, at up to 20,000 pixels a side. It is drawn and written in bands of 512 lines, so that a large one does not need more memory than a small one.
- **PDF.** krilla writes it, which ROSLIN already uses in !Publish and !Trace. It includes only the characters that are used, and keeps words as words. The pages are the reader's list of contents. Links to a page, an object, or an address of the web or of mail work; a link to a file is left out, as the file may be elsewhere on another computer, and so is an address of any other kind. A gradient that repeats is written with all its colours, and a conical or a diamond one is a picture cut to the shape, as in the SVG. A shadow is a picture. These pictures have 300 dots to the inch of the paper, or 600 for a shadow with a sharp edge, whatever the scale is, and 4,000 dots a side at most. Each dash is a line of its own, because readers do not agree on where dashes come after a corner. A JPEG goes in as it is if all of it is seen, and any other picture as its pixels. What is cut away from a picture is not in the PDF, so a JPEG that is cut goes in as pixels too, which takes more room. An address is written in plain ASCII, with any other character as `%` and its bytes. There are no tags for those who do not see it beyond the title and the words, and notes are not in it. It has no date, and the same document gives the same bytes. The most for a page is 5,080 mm a side, which is PDF's own limit. Skia's own PDF writer, which printing from other programs uses, puts each font in whole as drawings, and our build of it makes no links. Layers cannot be turned on and off in the reader, because krilla does not write that.
- **Keep the diagram in the file.** An SVG or a PDF can contain the document. When it is opened, or dropped on the icon, that comes back as a new diagram with no name, with all its layers and notes. If another program has changed the drawing since, the diagram is still the one that was kept. An SVG without one is opened as shapes, and a PDF without one is refused. Dropped on a page, an SVG is put there as shapes also if it has one. It is off at first, and says plainly that **hidden layers and notes would be in the file too**.
- **The clipboard** has a copy in !Trammel's own form, SVG, PDF, PNG, Draw and as words, the best first. Its own form has the layers, symbols, styles, colours and pictures of what was copied, and connectors as they were drawn. In another diagram a layer is found by its name, or made. What is there under the same name but is different keeps its place, and the copy comes under another name. What is pasted is selected, and is one step. It goes to the pointer, or a step away from where it was; if the same thing lies exactly there already, it goes a step further, so that both are seen. A paste takes !Trammel's own form, SVG, Draw, PNG, JPEG, a sprite and words. A PNG or a JPEG is read before it is put on the page, and one that is damaged, or is over 64 MB, is refused.
- **A drag out of the window.** What is selected can be dragged to the page of another diagram, and is copied there; to a directory, which gets a diagram named Part; or to another program, which is offered SVG, then Draw, PNG, PDF and words, until it takes one. The diagram that it came from is as it was. A program for text may take the SVG as its source; the clipboard gives such a program the words.
- **Printing** goes the way of the PDF, with the layers marked Print, and by the printer that is selected in !Printers. A page is fitted to the paper, or is printed at its own size. What is selected is only made smaller to fit, never larger. If it is larger than the paper it is then cut into sheets, as below.
- **Layers.** At first the ones that are both shown and marked Print are ticked. For what is selected it is all that are shown, because it can be seen. The user may tick one that is hidden, and then the window says that it is in the export (M44-R08). Only the ticks that the user has changed are kept, so a layer that is made later is in the next export if it is shown and marked Print.
- **The page** is as it is on the screen. One whose colour is not known is white, and an empty one that is as large as its content is 297 by 210 mm.
- **Sheets.** The paper is turned if that takes fewer sheets. Each has an edge of 10 mm that is left white and has 10 mm in common with the next, and marks show where to cut. A line at the foot has the page's name, the row and the sheet. 500 sheets are the most. A link leads to the sheet that has the middle of its object.
- **Names.** Several files are the name, the page's number and the page's name: `tea-2-The-pot.svg`. Links between pages lead from one file to the other. The list of areas is a web page with the picture in it, `tea-2-The-pot.html`, and links to an object lead to its place on that picture. A link to something on an "every page" layer stays on its own page if that has it.
- A scale that is not above 0 is taken as 1.

### 8.2 What is left out, and saying so

The window says what the export will not have, before it is made. This is about layers, connectors whose shapes are hidden, objects outside the page, links, fonts, characters that no font has, and pictures that cannot be read (which an SVG has as they are). It also says what the file has that is not seen: a layer that is hidden on the screen but was ticked, the rest of an object that a region's edge goes through (in an SVG or a PDF), what is cut away from a picture (in an SVG), and notes (in an SVG). For example: "3 connectors are left out, because their shapes are on a hidden layer", "The font Trinity may not be on other computers. Outlines look the same everywhere".

### 8.3 Fonts

!Trammel offers two kinds of font. The words are UTF-8 in both.

- **Its own**: Source Sans 3, Source Serif 4 and JetBrains Mono, which ROSLIN has already for its other applications, as TrueType files. Source Sans 3 is the first.
- **The desktop's**: every outline font that is installed, such as Homerton and Trinity.

The width of a word is worked out in one place, from the font's own file, and the screen, the SVG and the PDF all place words by it. A character that the font does not have is taken from Source Sans 3, and if that does not have it, it is shown as a box and Export says so. In a PDF, the characters of a desktop's font that are used are made into a small TrueType one from their outlines. The box of a character that no font has says which one it is, but few readers copy it. In an SVG, a font is named, and followed by the two that are most like it.

### 8.4 How the results are checked

The three writers have the same display list. A test draws each example and each stencil by the screen's drawer at 300 dots to the inch, and compares:

- the PNG, which must be the same in every pixel;
- the SVG as resvg draws it, and the PDF as poppler (with cairo) and the Mac's own reader draw it: no more than 0.5% of the pixels may differ by more than a tenth, and none may do so more than 1 pixel from an edge;
- the words that are taken out of the PDF and the SVG with those of the document;
- the links and the contents with the document's, also to objects and to an address that is not ASCII;
- a page that is made larger, fitted to a paper and cut into sheets, with the PNG of the same size;
- an export with a layer hidden, which must have the same routes as the one without, and no word or id from the hidden layer.

`tests/trammel/exports.py` does this for the PDF on a Mac, for each stencil, each page of the examples, and pages of every symbol turned, each fill, shadows, gradients in things and layers that are part clear, the desktop's fonts and pictures. All the pictures are drawn at 600 dots to the inch there and made smaller to 300, because each drawer puts small letters and thin lines on whole pixels in its own way. Ghostscript and pdfinfo must find no fault in the files.

## 9. The windows and the menus

### 9.1 The main window

A document has one window, or more views of it. The page is in the middle, with a bar of tools above, the page tabs and the numbers below, one pane at the left and one at the right. The panes are attached to the window as in !Glazier and !Publish, and each can be put away with the buttons at the right of the bar. In a narrow window they slide over the page when they are wanted. On a screen that has no room for a pane beside the page, that pane is put away at first.

- **Left:** three tabs. Symbols has the stencil, a field that looks in all of them, and the kinds of line. Layers has the list, with See, Lock and Print. Pages has the pages.
- **Right:** the properties.
- **Foot:** the page tabs, a sentence about what is selected or what the drag is doing, and X, Y, W and H, which can be typed in.

The bar has Save, Export and Print; Undo and Redo; Line and Words; Group, In line, To the front and To the back; Grid and Snap; and the scale, Find and the panes. Line and Words are things and not tools: a drag brings one to the page, and a click puts one in the middle of the window.

- **A button does what its entry in the menu does**, and is grey when that is. Its help then says why.
- **In line** opens a menu of what the entries In line, Evenly, The same and Tidy have.
- **In a narrow window** the bar has only the buttons that it has room for. Save, Undo, Redo, the whole page and the panes always stay. The others go in an order of their own, those first that have a key everybody knows or that are quick to reach in the menu.

**How it is made.**

- The window opens at a size that suits the screen, with a pane beside it at each side and the whole page seen. On a screen that has no room for both panes the properties are put away at first. A pane that is shown where it has no room goes over the page, and "the whole page" then means the part that no pane covers. The page is in the middle of a grey field with room round it, so that something can be put down beside the page.
- The scale goes from 2% to 6400%. Ctrl and the wheel changes it about the pointer, the buttons and the field do so about the middle of the window. The field takes `150` or `150%`.
- The page tabs are in a row of their own above the sentence and the numbers, because a document with four pages has no room for them beside those. They end with +, which makes a page. Where there are too many for the row, those that are shown are always such that the current page is one of them, and the Pages tab has them all.
- The rulers have a step of 1, 2 or 5 by ten of the unit, so that the numbers have room, and count from the grid's origin. A mark in each follows the pointer. A guide is dragged from either.
- Lines of the grid that would be nearer than 6 pixels to each other are left out, first the parts and then all but every second, fifth or tenth.
- A symbol or a line is dragged from the pane to the page and can be put down as soon as the pointer is over it. While it is over the pane nothing is made.
- The name of the stencil is a button, with a menu of the document's own stencils and then all of them by their groups. A new window shows the first that the document names.
- In the properties' pane, and in X, Y, W, H and the scale, a value is changed by typing it and pressing Return, or by leaving the field in any way: Tab, a click elsewhere, Save, closing the window or Quit. A key that a field has no use for, as Ctrl-D, does nothing to the page, and the foot says that a field is being typed in. Escape drops what was typed. If it cannot be used, a box says why and the field is as it was. Closing the window or Quit then waits; a length can be a sum, or `+5`. Words of more than 250 letters are shown there and changed on the page, because a field of the Wimp holds 255 and would give back only those. [Section 4.1](#41-the-pane) has the rest.
- What a field gives is in the desktop's alphabet, RISC OS Latin-1 with Acorn's quotation marks and dashes, and a document is UTF-8. A character that the desktop does not have stays as it is on the way to a field and back.
- MENU has the one table of section 9.3 everywhere in the window. An entry that the window has nothing for yet is left out. MENU on what is not selected selects it first.
- While words are written, all keys but the function keys go to them. Escape, a click elsewhere or any other command ends the writing, and what was written is one step for Undo.
- An SVG, a Draw file, a PNG, a JPEG, a sprite or a text that is dropped on the page is put there, at the pointer, as one step. An SVG or a Draw file that is dropped on the icon becomes a new diagram with no name, on a page of its own size. What could not be brought is said, at most three things of it.
- **Full screen** shows the page alone, as large as it goes. Page Down, Space, Return, the cursor keys or a click go to the next page; Page Up or ADJUST go back, also on a link; Home and End go to the first and the last. A link is followed by a click with SELECT. An address of the web goes to the browser (`*BrowserOpen`), whose window has the keys until the page is clicked or that window is closed, and Backspace returns from it. A line at the foot says so for four seconds. Escape or F11 ends it, and the window then shows the page that was seen last. Layers are as in the window, and nothing can be changed.
- What another program saves straight to !Trammel, a diagram, an SVG or a Draw file, is opened as a new diagram with no name. It counts as not saved, because it is in no file.
- A save box, and the Export and Print windows, belong to the document that they were opened for, and go when that document is closed. The question about unsaved work is about one thing at a time: closing a second window, or Save, ends the wait of a first one for its name. Quit ends the writing of words and any drag before it asks.
- A document of a newer !Trammel is never written, under any name. Save is grey, and F3 says why.
- What is said of a document that has just been opened is said when its window has been painted.
- All the documents are in one program: opening some when !Trammel is running gives them to that one, whatever their number, kind and length of name. A document that is open already is brought to the front.

### 9.2 Layers

The list has the top layer first. A layer is dragged to its place. The three ticks are on each row, and a drag down a column of ticks sets them all. Objects can be dragged from the page to a layer in the list. Alt and a click on See shows only that layer, and again shows the others as they were. A double click on a layer, or on a page's tab, goes to its name.

- The first tick that a drag touches says what all become, so a column that is mixed becomes the same. A pointer that is faster than a row at a time misses none. The drag is one step, and Escape gives it up.
- "Show only this" in the menu is the same as Alt and a click, so either can end what the other began.
- While objects are dragged over the list, the layer that would take them has a green edge, and the foot names it. They stay where they were on the page. Something locked goes nowhere, and the foot says why.
- A double click on a layer goes to its name in the pane.

### 9.3 The menus

![The menus](M44-trammel/mockups/4-menus.svg)

The menu depends on what is under the pointer: a shape, a connector, or the page. Everything in the menus can be done by a key, in the pane or on the page. An entry that cannot be used is grey, and the foot says why. The menu for a mixture of shapes and connectors is the shape's, and its title says how many are selected.

| Menu | Entries |
|---|---|
| Shape | Words, Fill, Line, Text, Shape (change to another symbol), Layer, Style. Connect (the selected shapes in order, to the next shape right or below). Arrange (section 3.8), Turn. Copy, Duplicate, Delete, Link, Lock, Properties (the headings of the pane, which opens at the one that is chosen), Edit symbol, Make a symbol (of everything that is selected) |
| Connector | Words on it, Kind, Route, Ends, Line, Layer. Turn round (its ends change places), Put a shape in, Take bends out, Route again, Link, Lock, Properties, Delete |
| File | New, Open recent, Save, Save as, Export, Print, Document (its title, author, units and colours), Close |
| Edit | Undo and Redo, each with the name of its step, Cut, Copy, Paste, Duplicate, Delete, Select all, Select all like this, Find, Bring symbols up to date |
| Page | New, Copy, Delete, Rename, Size and paper, Make a page of these, Route again, Link to here |
| Object | What the shape's or the connector's menu has, for what is selected |
| Arrange | In line, Evenly, The same, Order, Turn, Group, Ungroup, Put a container round, Closed (a container), Tidy |
| Layers | A list of the layers, with a tick for the current one. New, Show all, Show only this |
| Show | Grid, Snap, Grid..., Rulers, Guides, Symbols and layers, Properties, Whole page box, Zoom, Full screen, Go to (a page, or back) |
| Choices | A window: the unit, the page and the grid of a new document, the colour round the page, what the wheel does, the room for Undo in MB, the rulers, and whether !Trammel begins with the starting window. Set uses them at once in the windows that are open, and ADJUST on Set keeps the window. The document has no font of its own, so there is none to choose |

### 9.4 The icon bar

SELECT on the icon opens a new page with the stencils that were used last. ADJUST opens a list of documents used lately. A document dropped on it is opened, and so is an SVG or a Draw file, as shapes where that is possible.

MENU has Info, Help..., New..., Open recent, Choices... and Quit. The twelve documents used last are kept in `Choices`. One whose file is not there is grey in the lists, with "not found" beside it, and stays in case its disc comes back.

### 9.5 Starting

A new document from New has a page of A4 on its side and the stencils that suit it: Flowchart, Lanes, Block diagram, Memory map, Network or Software layers. Each has the layers that such a diagram commonly has. The first kind of line of the first of its stencils that has any is the current one, so a new diagram for a process starts with Next, which has an arrow. An empty page starts with Line. SELECT on the icon opens a page at once. A double-click on !Trammel, the first or a later one, opens the starting window, and so do New... in the icon's menu and From a template... in the File menu. A choice turns it off for the first double-click. A double-click on a document opens only that.

**The starting window** has a tile for each empty document and each template, with its picture (160 by 110 pixels at 90 dpi), its name and a line about it. Up to six documents used lately come first, with a picture of their first page, then the empty ones, then Processes, Computers, Networks and Software. A field finds one by its name, its line or its other words. Letters go to the field, the cursor keys go through the tiles, Return opens the one that is selected and Escape closes the window. A double-click opens it as a document with no file and today's date, so a template is never written over. An empty page has no title. Where a title is shown, the name of its file stands in until one is typed.

The templates are ordinary documents in `!Trammel.Templates`, and `Contents` there lists them in the order of the window: `file`, `name`, `about`, `group`, `find`, `pages`, `picture` and `layer`, the layer that is drawn on first. (A document that is opened from the disc begins on the unlocked, printed layer with most shapes, not counting words alone.) A template whose file is missing is left out, and the window says so. An empty page needs no file, so there always is one. There are 14, with 19 pages: a flowchart, lanes, an order over four linked pages, a data flow, states, an organisation, a sequence, a processor's stages, a computer's buses, a system on a chip with its clocks and its power on layers, a memory map, timing, a network, and software in three levels. The 7 empty ones are made in the same way. `apps/trammel/TemplateSource/make.py` makes them all with the drawer of this chapter. It writes nothing if a line has no way, if words overrun or are crossed, if two shapes touch, if a line steps aside by less than 5 mm where its shapes could be level, or if two sorts of line end at one point. The picture of a template is the whole of its first page without the heading, or a part of it whose edge cuts no shape. A page that another opens has words that lead back, such as "Back to the whole order". An empty page has one line of grey words, "Drag a symbol here, or double-click to write", which goes when something is on the page.

**Work that was not saved.** Each changed document has a file of its own in `Choices:Trammel.Recovery`, which only the user can read, with the document's name, the place of its file and the time. The program holds a lock on it, so another !Trammel can tell a copy that is in use from one that was left behind. A new copy is complete before the old one goes, so a full disc leaves the last good one. A box then says once that no copy can be kept, and the foot says it for as long as that is so, before what is selected. When !Trammel starts and finds copies that were left, a window lists them, with Open, Open all, Later and Delete.... Open gives the document as it was, changed and with its old name. The user's own file is never written until they save, and saving asks first if that file is no longer the one that the work was begun from. Later keeps the copies. They are offered again at the next double-click on !Trammel, also while it runs, and when a document that one of them belongs to is opened by itself. A copy is also kept if the program is told to quit without the user having agreed to lose the work, and if the desktop itself stops.

- Of several copies for one file only the newest goes back to that file. The others are marked "older" in the list, and open as documents with no file, titled "Repairs (older, 23 December 15:59)". So does a copy whose file is open with other changes.
- A copy that is damaged opens with what can be read of it, titled "Repairs (damaged)", with no file, so that Ctrl-S cannot put it in place of a whole one. A box says so, and the damaged copy stays until the work is saved or thrown away.
- A copy that is the same as the user's file is what is left when the program is stopped just after saving. It is removed and not offered.

### 9.6 Export, Grid, Find and Styles

They are windows of their own, shown in [section 5](#5-the-grid). All but Export stay open while the user works on the page, and always show the diagram that was used last. The Grid window changes the page as it is used. Escape closes any of them. In all of them Ctrl-Z, Ctrl-Y, F8, F9, Ctrl-S, F3 and F4 do what they do in the page, and F6 goes from the fields to the lists of the window and back.

**The Styles window** has the document's styles, each with a picture of its fill and line and how many objects use it. Apply, or a double click, gives a style to what is selected. New from selection makes one of how a shape looks. Change makes the style look as the shape that is selected does, and all that use it follow. Delete asks, if it is used, whether they keep the look, go back to their symbols', or take another style. Under them are the document's colours: a name, a colour and how many use it, New and Delete, and Paler, Grey and As at first for all of them. The first sixteen can be changed but not renamed or deleted. The symbols have those in them, so of each it is only said for how many things it was chosen.

**Evenly, with a gap** (Arrange, Evenly) has one field and a direction, which is at first the way that the shapes lie.

**The Stencils window** has a list of all stencils: the user's own in `Choices:Trammel.Stencils`, those that an open document has brought and that are not here, and those that come with !Trammel. It is opened from the menu of the icon and from the menu of the pane. A tick puts a stencil in the menu of the pane, and all are ticked at first; Choices keeps which are not. New makes a stencil of the user's own, with the caret in its name. Copy makes one of any stencil in the list, and that is how the symbols that a document brought become the user's. Edit, a new name and Delete are for the user's own. Delete asks first, and diagrams keep their own copies of its symbols. A stencil with changes that are not saved in the symbol editor is not renamed or deleted. One that is open there without changes is renamed there, and its steps for Undo stay. No two stencils have one name. A stencil file that is dropped on the window, on a page or on the symbol editor is added. It keeps its id if no other stencil has it. An SVG or a Draw file that is dropped on the window becomes a symbol of the stencil that is selected, if that is the user's, or else of the one that was worked on last, and is opened in the symbol editor. "Save a copy" gives a stencil file to drag to a directory or to somebody else.

**Nothing of the user's is written over.** Files in `Choices:Trammel.Stencils` that are not used are in the list, under "Files that are not used", and the reason is given: one is damaged, is from a newer !Trammel, or has the same stencil as another file. Of two files with one stencil the good one is used before a damaged one, then the one that is called by the stencil's id, then the first by name; Copy makes a stencil of its own from the other. A new stencil never takes the name of a file that is there. If only some of a file can be read, that much is used, and before it is saved over, the file as it was is kept beside it as "NAME-damaged".

**Export** shows what the chosen kind has:

| Kind | Its own settings |
|---|---|
| SVG | Words as text or as outlines, the diagram kept in the file |
| PNG | Dots to the inch, or a width in pixels. A list of areas for a web page |
| PDF | The page's size, fitted to a paper, or cut into sheets with an overlap in mm. Links. The diagram kept in the file |

- At the right is a picture of each page, with the lines where sheets are cut, and below it its size in mm or in pixels and what is left out (section 8.2). For an SVG or a PDF there is also the number of bytes, if what is written has fewer than 3,000 objects; it is of the first file if there are several. The bytes of a PNG are not known before it is made.
- The file is saved by dragging its icon to a directory or to another program, or by a name, which is put beside the diagram if it has no directory of its own. When there are several files, a program that the icon is dragged to gets the first.
- The first time, the whole document is written, as a PDF. After that each document has the settings that it had last, in `Choices:Trammel.Exports` and not in the document, so that an export does not change it. Ctrl-E writes the same file again without the window, and says at the foot what is not in it, or how many such notes there are. It opens the window if there has been no export, if it was of what is selected and nothing is, or if none of the pages that were named is there any more. "The page that is seen" is a setting of its own, and never stands in for a page that has gone.
- Return in a field goes to the next one, and from the last, the name, it exports.
- An export that has no links has no link marks either.
- The settings are kept when something is written. Cancel and Escape leave them as they were, because Ctrl-E would otherwise write something else than the last time.
- A diagram that is saved for the first time keeps its settings. One that is saved under another name takes them along, but not the name of the file, so that a copy does not write over what the first one has exported.
- If there is a file already that this diagram's last export did not make, the window asks whether the export shall take its place. An export of several files asks once for all of them. If one of them cannot be written, the reason is given, with how many were written before it.
- A name is typed as the desktop writes it: `tea/svg` is the file `tea.svg`. One with `$`, `:` or `<`, or that begins with `/`, says also where the file goes.
- **Print** is a window like it, with the printer and its paper, the pages, the layers and the size. It keeps settings of its own.

### 9.7 The symbol editor

![The symbol editor](M44-trammel/mockups/6-stencil-editor.svg)

One window has one stencil of the user's. At the left are the things that a symbol is made of (a box, an oval, a line, a shape with corners, a place for words, letters, a connection point) and the symbols of the stencil. A thing is dragged on to the symbol, or clicked and then put in the middle; a point is clicked and then the place where lines are to join.

The symbol is in the middle, with its connection points and places for words. Its size, properties and points are at the right. Below, it is drawn at other sizes and settings: small, large or wide and high, and with its properties at both of their ends. A number that has no upper limit is tried at four times its first value, or at 12 if that is more.

- **Every change is a step** that can be undone, back to the bytes that the file had. A change that would leave a symbol that !Trammel cannot read is refused, and a sentence says why. So is a change to a stencil that comes with !Trammel.
- **What is typed in a field is kept** when the field is left in any way: by Tab, by a click, by Save, by closing the window or by Quit. Escape drops it. If it cannot be used, the caret stays and the reason is under the field; doing the same again goes on without it.
- **An id is new each time.** That of a new stencil or symbol is its name and a mark of eight letters and digits, `pump-4kx20qzt`, because a diagram that has a deleted symbol must not take another for it.
- **A saved stencil keeps the bytes of what was not changed.** Only the lines of the symbols that were changed are different, so a stencil can be kept under version control.
- **What is dragged stays held as it was.** `w-4` becomes `w-6`, `w/2` becomes `w*3/4`, and `lean+2` becomes `lean+3`. The user can choose another hold for it: so far from the near edge, so far from the far edge, a share of the whole, or a sum with a name. A connection point that is new is held by an edge that is nearer than 4 mm and than a fifth of the size, and is a share if there is none.
- **A property or a sum that is renamed** is renamed wherever it is used, and what it draws is the same. So a name is refused if anything in the symbol has it already: a property, a sum, a turn such as `r` in `["r", "rows"]`, the sum of a column such as `rows_bits`, or a function such as `min`.
- **No sum is needed.** What is dragged on to a symbol keeps its size and stays at the side, or in the middle, where it was let go; what fills more than half of the symbol stretches with it. The pane says so in words, across and down, and another can be chosen: stretches, at the left, in the middle or at the right, in proportion. The sums are under that, for those who want them. A corner that is dragged is drawn to a third or a quarter of the symbol only if it grows in proportion already, because it would otherwise grow away from the other corners.
- **A part can be repeated without a sum.** Where the symbol has a number or a table among its properties, a box, an oval, a place for words and a connection point have "Repeated": once, or down or across by that property. All of them together have the room that the one had. Words for each row of a table can have its columns put in. A table's columns and first rows are typed in the pane, a row with a bar between its columns, and at most 12 rows are shown. Lines, corners and letters, several parts together, and turns inside turns are repeated only in the stencil's file, and so are columns of other kinds than words.
- **A drawing's connection points are on it.** Where the middle of a side is in the air, the point is where something from that side first meets the drawing.
- **A new symbol** begins as a box with words in it, which can be saved as it is. A drawing that is dropped on it takes the place of the box, and gives the symbol its name.
- **A symbol that comes with !Trammel is copied.** Edit symbol puts a copy, "My cylinder", into the stencil that the user worked on last, or into a new one, "My symbols". When it is saved, the user is asked whether the shape that they began from should become the new symbol.
- **Documents are asked about when the stencil is saved.** For each open diagram that has shapes of a symbol that was changed, there is one question: draw them in the new way or not. Escape is Cancel, and changes nothing. The change is one step in that diagram. Diagrams that are not open keep the symbol as they have it (M44-R13).
- **A part that a property shows** is worked on with that property ticked or chosen, or it would be gone when "Shown" is set.
- **A number that is a handle on the page** is dragged in the editor too, and that changes its first value.
- **Keys** are those of a page: the arrows move by 0.5 mm, with Shift by 5 mm and with Ctrl by 0.1 mm; Tab selects the next part; Escape lets go, then selects nothing; F5 shows all of the symbol; Ctrl-S or F3 saves; Ctrl-F2 closes, and asks if there are changes.
- **It says what is wrong**, in sentences, and a click on one selects the part: a point outside the shape, two points or two places for words with one name, a sum that cannot be worked out at one of the sizes below, no room for the words, words that do not fit in it, a box of no width or height, a point where nothing is drawn, a property that nothing uses. What is wrong at several sizes is said once, the pictures that have it are red, and a fault of a sum is under its field. Two symbols of a stencil cannot have one name. The part is the smallest one that has the fault: one place for words, one point, one sum, or one part of a drawing inside a turn.

### 9.8 For everybody

- ROSLIN has no screen reader. What it has is interactive help, so every control has a help text. The page's says what is selected and what it is joined to, as the foot does, and with Tab the page can be gone through shape by shape.
- The panes can be used by keys alone. In the symbols and the lines the cursor keys select and Return does what a click does, and Tab goes on to the next list. In the layers the cursor keys select, and S, L and P change See, Lock and Print. Tab goes from the layers and from the pages to the buttons under them, and from the lines to the button with the name of the stencil. Page Up and Page Down go through the tabs, but the list of pages uses them itself and Tab goes from it to its buttons and then to the symbols. F6 comes to the lists of the Find, Grid and Styles windows, where the cursor keys select and Return does what a double click does. Cursor down in the Find field goes to the symbols. Escape goes back to the page. The list that has the keys has a blue edge. A menu that was opened by a key is worked by keys: Up, Down, Right, Left, Return and Escape.
- F6 also comes to the bar and to the page tabs. On a row of buttons, Left, Right, Home and End go along it, Return or Space does what a click does, Tab goes on and Escape goes back to the page. The button that has the keys is cream, and the foot says what it does. A grey button is passed. On the page tabs, Left and Right go from page to page, and Return on the + makes a new one.
- Colour is never the only sign. What is selected has handles, and a ring that will be joined grows.
- The page keeps its own colours when the desktop's theme is dark. The panes follow the theme.

## 10. The parts of the program

```mermaid
flowchart LR
    E[Pointer and keys] --> H[Gestures]
    V[Panes and menus] --> O
    H --> O[Operations]
    O --> M[Document]
    M --> R[Router]
    M --> Y[Symbols]
    R --> L[Display list]
    Y --> L
    L --> S[Screen, Skia]
    L --> A[SVG]
    L --> B[PNG, Skia]
    L --> C[PDF, krilla]
```

| Path | Content | Knows the Wimp |
|---|---|---|
| `apps/trammel/json.*` | JSON, read with limits and mended by lines, and numbers written the same in every country | No |
| `apps/trammel/model.*` | The document, its operations, undo, the file | No |
| `apps/trammel/symbol.*` | Stencils, sums, a symbol to a display list | No |
| `apps/trammel/route.*` | The router | No |
| `apps/trammel/place.*` | The index of places | No |
| `apps/trammel/display.*` | The display list and the layout of words | No |
| `apps/trammel/scene.*` | A page of the document to a display list: layers, looks, the ends of lines, jumps, labels, and what is kept from one picture to the next | No |
| `apps/trammel/paint.*` | The display list to Skia, PNG | No |
| `apps/trammel/tiles.*` | A page as tiles, made on other threads, and the whole page box. The window does not use them (section 7.4) | No |
| `apps/trammel/kept.*` | The picture of the page that a window shows, kept until something in it changes | No |
| `apps/trammel/busy.hpp` | The Hourglass, with a percentage, over work that nobody can go on with meanwhile | The Hourglass only |
| `apps/trammel/find.*` | Find by words, symbol, layer, style and property, and its results in order | No |
| `apps/trammel/divide.*` | Links and going back, "Make a page of these", closed containers, the list of pages | No |
| `apps/trammel/svg.*` | The display list to SVG | No |
| `apps/trammel/makesymbol.*` | What is under the symbol editor: changes to a stencil, what is wrong with a symbol, "Make a symbol", a drawing to a symbol or to objects | No |
| `apps/trammel/bench.*` | The symbol editor with no window: choosing, dragging, holds in words, the rows of its pane, its pictures | No |
| `apps/trammel/mine.*` | The user's own stencils: the list of the Stencils window, copies, documents that have an older form of a symbol | No |
| `apps/trammel/win_symbol.*`, `win_stencils.cpp` | The windows of those two | Yes |
| `apps/trammel/readsvg.*`, `readdraw.*` | SVG and Draw files to a display list | No |
| `apps/trammel/paths.*` | For those two: a filling by odd and even as a path that is filled by going round, dashes that begin elsewhere, and curves in a limited number of straight parts | No |
| `apps/trammel/pdf.*` | The display list to PDF, by the library below | No |
| `apps/trammel/output.*` | What an export has, its names, sheets and links, and what is left out | No |
| `apps/trammel/snap.*` | The grid, guides and snapping | No |
| `apps/trammel/arrange.*` | In line, evenly, the same size, turn, flip, tidy | No |
| `apps/trammel/length.*` | Units, and the lengths and sums that are typed | No |
| `apps/trammel/gesture.*` | Pointer and keys to operations | No |
| `apps/trammel/write.*` | Writing on the page, and Find and Replace | No |
| `apps/trammel/props.*` | One table of all properties. The pane, the menus and the file are made from it | No |
| `apps/trammel/clip.*` | What a copy has, for a diagram and for other programs, and what a paste makes of it | No |
| `apps/trammel/outset.*` | The settings of an export or a print, and how they are kept | No |
| `apps/trammel/win_out.*`, `win_clip.cpp` | Data given to other programs and taken from them; pictures decoded in the helper | Yes |
| `apps/trammel/win_export.cpp`, `win_print.cpp`, `win_show.cpp` | The Export and Print windows, and full screen | Yes |
| `apps/trammel/settings.*` | The choices, their file, and a new document made by them | No |
| `apps/trammel/recent.*` | The documents used lately | No |
| `apps/trammel/recover.hpp` | The copies of what is not saved, by `libriscos/riscos_recover.hpp`, which other programs use too | No |
| `apps/trammel/sum.*`, `connector.*`, `style.*`, `colours.*` | The sums of a stencil; a connector to a display list; named styles; a colour that is dropped | No |
| `apps/trammel/view.*`, `acts.*`, `layers.*`, `pane.*`, `bar.*`, `menus.*`, `menukeys.*`, `keys.*`, `listedit.*`, `typing.*` | What the window shows and what is done in it, without the window: the page, the panes, the bar, the menus, the keys and the fields | No |
| `apps/trammel/say.*` | What a shape is and is joined to, in words, and the cursor keys over the tiles | No |
| `apps/trammel/win_start.*`, `win_choices.*` | The starting window, the offer of work not saved, and the Choices window | Yes |
| The other `apps/trammel/win_*` files | The Find, Grid and Styles windows, the pages, the bar, the fields, the menus and the ColourPicker | Yes |
| `apps/trammel/trammel.cpp` | The main window, its panes and the menus | Yes |
| `apps/trammel/trammeldraw.cpp` | A page or a stencil's sheet to SVG or PNG, from the command line | No |
| `src/trammel-pdf/` | The display list to PDF, in Rust, linked as a static library | No |

It is one program. Nothing in it is linked with code under the GPL. All but the windows can be tested with no desktop.

A document from elsewhere is only data: it is checked as it is read, and its sums are the ones in [M44a](M44a-trammel-stencils.md#23-the-drawing). Its pictures and SVG files are decoded in a helper in a cell, as HLD-R23 asks, and only the pixels or the shapes come back. A link is opened only when the user follows it, and an address is shown first.

### 10.1 What Declaritive lacks

| What is needed | For | Until then |
|---|---|---|
| Events on a `surface` for a pointer that moves with no button | Rings and outlines before a press | The application asks for the pointer's place while it is over the page |
| The modifiers with a press, and with a key | Section 3.1 | They are read from the Wimp's own record when the event comes |
| The modifiers with `wheel` | The scale at the pointer | The same |
| A "mixed" state in fields, menus and ticks | Several objects | The application sets an empty field with grey words |
| Fields for numbers with units and sums | Every length | An ordinary field, read by the application |
| Opacity in the colour control | Fills | A slider beside it |
| A list with ticks in its rows | Layers | A `surface` of the application's own |
| Headings that open and close | The properties | Sets of rows that are shown and hidden |
| The place of a drop | Files and colours dropped on the page | Declaritive has given it since rr28 |

Each is useful elsewhere and belongs in Declaritive in the end. !Trammel does what the last column says first, so that it runs on a released ROSLIN.

## 11. Requirements

| ID | Requirement | From |
|---|---|---|
| M44-R01 | A document that is saved and opened shall be the same, and saving it again without a change shall write the same bytes. | |
| M44-R02 | A change to an object shall change only its own line in the file, those of its members if it moves them, and those of the connectors that are routed again. | |
| M44-R03 | Undo followed by redo shall give the same document, for every operation. | |
| M44-R04 | Every property in the table of section 4.3 shall be in the pane, and shall act on all that is selected, at once. | |
| M44-R05 | A connector joined to a shape shall stay joined through every change to that shape but its deletion. | |
| M44-R06 | A bend placed by hand shall not be moved by the router. | |
| M44-R07 | Hiding or showing a layer shall not change the place or the route of anything. | |
| M44-R08 | Nothing on a hidden layer shall be in an export, unless the user ticked that layer for it or asked for the document to be kept in it. | |
| M44-R09 | The grid that is drawn shall be the grid that snaps. | |
| M44-R10 | Opening a document shall not change a route, and routing the same page again shall give the same routes on both processors. | |
| M44-R11 | The screen, SVG, PNG and PDF shall be made from one display list, and shall agree within section 8.4. | |
| M44-R12 | A document or stencil shall not be able to run a program, open a file or use the network. | HLD-R23 |
| M44-R13 | A document shall open with its symbols on a computer that does not have their stencil. | |
| M44-R14 | Everything that is done on the page with the pointer shall be possible with keys, the pane or a menu. | |
| M44-R15 | Escape during a drag shall leave the document as it was, with no undo step. | |
| M44-R16 | The targets of section 7.3 shall be met on the large page, but that 3 connectors in 100 may take longer than 5 ms, and nothing that the user does there shall keep the window waiting for more than 50 ms, unless the Hourglass says so. This is met on an Arm Mac for all that is in the table of section 7.3, and not on an Intel one of 2013. | |
| M44-R17 | A fault in the file shall not lose the parts that can be read. | |

## 12. The two examples

They test this design. Both are drawn from their files by the reference drawer, which has the rules of section 6.

### 12.1 A small process

![Mending a bicycle](M44-trammel/examples/bicycle-repair-p1.svg)

It has 18 shapes and 18 connectors in three lanes. It showed that the lanes have to be a container whose parts have sizes, that a connector must be able to go back past two shapes, and that two lines into one shape should run together.

### 12.2 A large computer

![An eight-core desktop computer](M44-trammel/examples/desktop-computer-p1.svg)

It has four pages that are linked, 191 shapes and 177 connectors, and six layers. The others are [inside a core](M44-trammel/examples/desktop-computer-p2.svg), [the addresses](M44-trammel/examples/desktop-computer-p3.svg) and [the software and the network](M44-trammel/examples/desktop-computer-p4.svg).

It showed that:

- a bus has to be a shape with as many points as are wanted, and not a line;
- a shape round both ends must not be in the way;
- layers have to be the document's, because Power and Interrupts are on several pages;
- symbols need lists in their properties, for registers, memory maps and queues;
- the rules for trees and for words are needed before a page with a hundred connectors can be read.

## 13. Stages

Each stage gives something that can be used, and has its own tests.

| Stage | What the user can do | Tests |
|---|---|---|
| 1. Draws | Open a document, look at it at any scale, write SVG and PNG | The file there and back, every symbol and both examples against the reference drawer, faulty files |
| 2. Edits | Drag symbols, move, size, turn, write, join, copy, undo, save | Each row of section 3.1, as events with no desktop and once on the desktop. 10,000 random operations, all undone |
| 3. Routes | Lines that go round, bend by hand and jump. Insert into a line. Containers and lanes | The rules of section 6 one by one, both examples' routes, both processors the same |
| 4. Properties | The whole pane, mixed values, units, styles, layers, the grid, guides, arranging | Every property of section 4.3 set, undone, saved and exported, by a test that reads the table |
| 5. Output | PDF, the Export window, printing, the clipboard | Section 8.4 |
| 6. Large | Tiles, the whole page box, find, links, "Make a page of these", closed containers | Section 7.3, on a page that is made for it |
| 7. Stencils | The symbol editor, "Make a symbol", SVG and Draw files in | A symbol made by hand and used, every shipped symbol opened and saved |
| 8. Finished | Help, the user's guide, templates, help on every control, choices | A newcomer makes both examples with only the guide, on a real computer |

Stages 1 to 4 make it useful for small diagrams, and 5 and 6 for all of its purposes.

## 14. Decisions

| Question | Decided, or recommended |
|---|---|
| The name | !Trammel. It is not in use in ROSLIN, and no program of that name was found |
| A program of its own, or a part of !Draft | Its own, for the reasons in section 1.1. !Draft's documents can be opened as shapes later |
| Layers for the document or the page | The document (section 2.2) |
| A grid for the document or the layer | The document's, and a layer may have another (section 5.2) |
| The PDF writer | krilla (section 8.1) |
| The unit in the file | Millimetres |
| Other programs' files | SVG and Draw files are read in stage 7. Visio's `.vsdx` is not planned, because reading it well is a large work for few files |
| Several people at once in one document | Not planned. The file merges well in a version store |

## 15. Known limitations

- Declaritive's text layout has no joined scripts, such as Arabic, or text from right to left, and so !Trammel has none.
- A PDF cannot have layers that its reader turns on and off.
- There is no arranging of a whole diagram by the program. Tidy does not move shapes to new neighbours, and a tall shape beside a pile of short ones is in the row of only one of them, which makes that row as high as the tall one.
- Undo does not outlive the window.
- The pane has no sliders; a menu does not show on the page what its entries would do; the wheel does not change a number, and the cursor keys go from field to field.
- A gradient has no handles on the shape, words are not dragged to another place beside their shape, and a closed container has no arrow in its heading (section 4.3). All three are in the pane.
- Styles are in the document only. They are not kept with the choices for others (section 4.2).
- Tab in the pane goes through the fields only. The ticks, the headings, the menus beside a field and the squares of the colours need the pointer. (A colour's name can be typed, and the menu has a heading for most of the others.)
- What is beside or behind the window of a diagram can be another diagram's pane. The panes are windows of their own, as is usual on RISC OS.
- A page tab is not dragged. The Pages tab puts the pages in another order.
- A document has one window, not several views.
- A picture's shadow is kept in the file and is not drawn.
- The targets of section 7.3 are not met on the large page on an Intel Mac of 2013, but for scrolling.
- One picture of a drag may take longer than its target on a busy computer, and one connector usually takes longer than its own (section 7.3).
- A long line across a full page takes longer to route than its target, and is not always the cheapest (sections 6.2 and 7.3).
- The mock-ups were drawn with a font that is like Homerton. The sizes of the words in the windows will differ a little.

## 16. Related documents

- [The stencils](M44a-trammel-stencils.md)
- [!Purlin](M38-purlin.md), whose sums have the same limits
- [The high-level design](../01-high-level-design.md) and [security](../02-security.md)

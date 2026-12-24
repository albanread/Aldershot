# Declaritive and !Glazier

This book describes how to make the windows of desktop programs. Declaritive is the part of ROSLIN that creates a window from a description of it, and `!Glazier` is the application in which you draw the description instead of typing it. A program in any of ROSLIN's languages can use both.

The RISC OS Toolbox has the same purpose. With the Toolbox, a window's gadgets are described in a file, and the program is told what happens to them. Declaritive goes further. It positions the controls itself, at any size of window and in any desktop font. It has controls for which the Toolbox has no gadget, including styled text, drawings whose items can be dragged, tiles, properties panes and 3D views. A window can also state how its controls depend on each other, with no code in the program.

## Where to start

| You want to | Read |
|---|---|
| Draw a window, and have the program's files created | [A first window in !Glazier](glazier/02-a-first-window.md) |
| Understand how a window is described | [A first window](guide/01-a-first-window.md) |
| Find a control that does what you need | [Declaritive and the Toolbox](controls/01-declaritive-and-the-toolbox.md), which lists them all |
| Find the names of the calls in your language | [The calls in each language](reference/01-the-calls-in-each-language.md) |
| Look up a property | [Every type and its properties](reference/02-types-and-properties.md) |

## How this book is arranged

### Making windows

- [A first window](guide/01-a-first-window.md): a description, a program, and what happens between them.
- [Arranging a window](guide/02-arranging-a-window.md): stacks, rows, forms, grids with cells that span, tabs, and which control takes spare room.
- [Bars, panes and splits](guide/03-bars-panes-and-splits.md): toolbars, side panes that the user can widen, the foot, and bars dragged between two parts.
- [Events](guide/04-events.md): what a program is told, and what an event about part of a control is.
- [Links and models](guide/05-links-and-models.md): controls that depend on each other, with no code.
- [Menus, save boxes and files](guide/06-menus-save-boxes-and-files.md): the menu, the icon bar, saving, unsaved work, the clipboard, and windows kept in files.

### The controls

- [Declaritive and the Toolbox](controls/01-declaritive-and-the-toolbox.md): each Toolbox gadget and its Declaritive equivalent, and what the Toolbox lacks.
- [The simple controls](controls/02-the-simple-controls.md): text, buttons, fields, sliders, progress bars, badges and colours.
- [Lists and tables](controls/03-lists-and-tables.md)
- [The tree](controls/04-the-tree.md): nested rows, columns, dragging and reordering.
- [Rich text](controls/05-rich-text.md): styled text, with editing and undo.
- [Source code](controls/06-source-code.md): the text of a program, with line numbers, colouring, notes, breakpoints and completion.
- [Drawings](controls/07-drawings.md): items that are clicked and dragged.
- [Canvases and surfaces](controls/08-canvases-and-surfaces.md): what the program draws.
- [Tiles and cards](controls/09-tiles-and-cards.md)
- [Properties panes](controls/10-properties-panes.md)
- [Picture widgets](controls/11-picture-widgets.md): picture grids, sections, swatches, lamps, folds and others.
- [Documents](controls/12-documents.md): a page of Markdown with links, tables and diagrams, for reading.
- [3D views](controls/13-3d-views.md): objects with depth, light and shadow, which can be rotated and can move.
- [Making a scene by hand](controls/14-making-a-scene.md): `!Diorama`, in which a 3D scene is made with the mouse.

### !Glazier

- [What !Glazier is](glazier/01-what-glazier-is.md)
- [A first window in !Glazier](glazier/02-a-first-window.md): a working program in a quarter of an hour.
- [Arranging, in !Glazier](glazier/03-arranging.md): the tree, grids, tabs, panes and bars.
- [Menus, links and models](glazier/04-menus-links-and-models.md)
- [Trying a window, and the proof sheet](glazier/05-trying-and-the-proof-sheet.md)
- [The program's files](glazier/06-the-programs-files.md): what is created in each language, and what is never changed.
- [Parts, properties and keys](glazier/07-parts-properties-and-keys.md)

### Reference

- [The calls in each language](reference/01-the-calls-in-each-language.md)
- [Every type and its properties](reference/02-types-and-properties.md)

## The examples

Descriptions are in JSON, which is the same for every language. The programs are in Python, because it is short and needs no building. Each is complete, so you can save it as a file of type &A73 and double-click it. [The calls in each language](reference/01-the-calls-in-each-language.md) shows the same steps in the other languages.

We run every window and program in the book in a test, which also takes the pictures of them.

## Conventions

- Code, names and file paths are shown `like this`.
- Sizes are in OS units, two to a pixel of the desktop.
- A property's name is written as it appears in the JSON, for example `visibleRows`.
- An event's name is written as the program receives it. `EVENT.move` stands for the control's own event name followed by `.move`. For example, a tree whose `event` is `files` sends `files.move`.

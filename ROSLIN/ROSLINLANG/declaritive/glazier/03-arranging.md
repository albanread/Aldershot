# Arranging, in !Glazier

A window in `!Glazier` consists of layouts that contain other items, such as a row in a stack, and a field and a button in the row. The tree in the middle of the editor shows exactly this structure, and is the place to look when something is not where you expect.

## Putting a part in

There are three ways:

| Way | Where the part goes |
|---|---|
| Drag it to the window | Where the bar is shown, which is between two items or in an empty layout. If you drop it at the side of an item, the two are put in a row |
| Drag it to the tree | Before or after the row where the line is shown. A frame round a row means that the part is added inside it, at its end |
| Double-click it | At the end of the chosen item if that is a layout, and otherwise after it |

Anything empty shows *Empty: drag parts here* while the window is being made, so that it can be seen and parts can be dropped on it. Those words are not part of the layout.

To put a part after a whole layout, such as a button under a row, choose something beside the layout and double-click, or drag the part there.

## Choosing and moving

Click an item in the window or in the tree to choose it. A blue frame marks it. Click ADJUST on it again to choose the layout that contains it.

Drag an item to move it, in the window or in the tree. Press Ctrl-K, or click the button with the red cross, to delete it. Links to a deleted item are deleted with it, and the line at the foot reports this.

**Put round it**, on the menu, puts a row, a stack, a form or a group box round the chosen item. It is the quick way to make room beside something, because you can put a row round it and then double-click the next part.

## Stacks, rows and spare room

The parts under *Arrange* are the layouts of [Arranging a window](../guide/02-arranging-a-window.md):

| Part | Its children are placed |
|---|---|
| Stack | one below another |
| Row | side by side |
| Form | one below another, with their labels lined up |
| Grid | in cells |
| Group box | as in a stack, with a frame and a title round them |
| Tabs | one page at a time |
| Side by side, dragged | in two parts with a bar between them that the user drags |
| Space, Line | (these contain nothing: a space between two items, and a line across) |

How an item uses spare room is set under the heading *In its Stack*, or whatever layout it is in:

- **Takes spare room**: the item grows as the window does. Tick it for lists and text, and for the fields in a row.
- **Across** in a stack, or **Up and down** in a row: where the item is placed if it does not fill the room. *As usual* leaves the choice to Declaritive.
- **Width at least** and **Height at least**: minimum sizes in OS units, for an item that would otherwise be too small.

Resize the window being made to see the effect of each.

To put **OK** and **Cancel** at the right of a dialogue, put both in a row, and set the row's **Across** to Right.

A field, a number, a choice and similar controls have their own label, so they need no Text beside them. In a form the labels line up automatically.

## Grids

A grid shows its empty cells as boxes, with one more row below the last. Drag an item to a cell. An item moved to an occupied cell changes places with the item that is there.

![A button being dragged to a cell of a grid](../pictures/glazier-cells.png)

An item in a grid has its cell at the top of its properties:

| Property | What it is |
|---|---|
| Row, Column | The cell, counted from 1. With both empty, the item takes the next free cell. Either can be given alone |
| Rows down, Columns across | How many cells it covers |

In a grid the controls have no labels of their own. Put a Text in the cell before each.

The number of columns is the grid's own property, **Columns**.

## Tabs

The pages are set by the property **Tab titles**, separated by commas: `General, Appearance, Network`. Add a title to make a new page. Removing a title removes its page and everything on it. Undo restores both.

Choose a page in the tree, or anything on it, and the window shows that page.

If there are more tabs than fit across the window, tick **More rows if needed**.

## Bars and panes

A toolbar, a pane at the left or right, and a foot are not part of the body. Click the window, at the top of the tree, and tick them under *Bars and panes round it*. Each then has its own place in the tree, and accepts parts as the body does.

![A window with a toolbar, a pane at the left with a tree in it, and a foot](../pictures/glazier-panes.png)

| Bar | What it starts with | What goes in it |
|---|---|---|
| Toolbar | a button called `new` | Toolbar buttons, lines between them, and small fields and choices |
| Left pane, Right pane | nothing | A tree, a list or a properties pane, with **Takes spare room** ticked |
| Foot | a text called `status` | A text that the program sets, and perhaps a progress bar |

The user can widen a pane in the program if the pane's description in the file has `"resizable": true`. `!Glazier` has no tick box for this. [Bars, panes and splits](../guide/03-bars-panes-and-splits.md) describes what else a pane's description may contain.

A toolbar button has a picture and no words. Click **Choose a picture...** in its properties, and then one of the pictures that every program has. A button that still has the name it was created with, such as `tool1`, takes the picture's name, and so does its handler. For one of the program's own pictures, type its name in **Picture**.

## Tables, trees and tiles

A table's **Columns** are their titles, separated by commas. You can add, remove or change a title. A width is given in brackets after a title: `Subject, From (300)`. A column's *key*, by which the program identifies it, is derived from its first title, and does not change when the title does.

A table and a tree are empty until the program fills them. To see them with contents, type **Sample rows**, with `;` between the rows and `,` between the cells, as in `Ann, Hello; Bob, Hi`. In a tree, `>` places a row under the one before: `Inbox; > Work; > Home; Sent`. Sample rows are shown while you make the window and try it. The program never receives them.

A list's **Lines** and a choice's **Choices** are different, because they also appear in the program until it sets others.

**Tiles** are names separated by commas. A name that ends in `:` is a heading between the tiles. Each tile initially has the picture of an application, which the program or the file can change.

## Dialogues

A window that can be resized has a scroll bar. For a dialogue box, click the window in the tree and untick **Can be resized**. It then has no scroll bar and is the size of its contents.

For a window that can be resized but whose contents scroll themselves, as the body's text does in the picture above, untick **Scroll bar up and down**. The window then has a bar across its foot instead, because RISC OS keeps the size icon on a scroll bar.

## See also

- [Arranging a window](../guide/02-arranging-a-window.md), for the rules behind this
- [Parts, properties and keys](07-parts-properties-and-keys.md)

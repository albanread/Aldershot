# !Trammel

!Trammel is a diagram editor. It draws processes, computers, networks, software, plans and circuits, from one page with ten shapes to a set of linked pages with thousands. You drag symbols onto a page and join them with connectors, which stay joined when you move the shapes. It saves its own documents, and exports SVG, PNG and PDF.

!Trammel is a separate program, so its windows, menus and keys differ from those in [Working with the applications](../guide/01-working-with-the-applications.md). Two more pages go with this one. [Two examples for !Trammel](trammel-examples.md) describes how to make a small diagram and a large one, and [Choosing a stencil for !Trammel](trammel-stencils.md) helps you to find the symbols for your own diagram.

## The first five minutes

This example shows how a shop mends a bicycle, and who does each step.

1. Open `Apps.Office` and double-click !Trammel. Its icon appears on the icon bar, and the [New diagram window](#starting) opens. If it does not, press Menu on the icon and choose **New...** Double-click **Lanes**, under Empty pages. You get an empty A4 page on its side, with the symbols for lanes at the left of it.
2. Drag **Lanes across** to the page.
3. At the foot of the window, click the X field and type 10. Press Return, which goes on to Y. Type 28 there, then 277 in W and 170 in H, with Return after each one. What you type takes the place of the old value.
4. The pane on the right has a table of the lanes, and below it the fields of the row that is selected. The first row is First. Click its **Name**, press Ctrl-U to clear it, type `Customer` and press Return. Return goes on to the height, where you type 50, and then to the colour, where you type `Green`. The next Return goes on to the second row. Make that Workshop, 50 and Blue. Another Return makes a third row. Make that Stores, 70 and Violet.
5. Click the button above the symbols, which now says Lanes, and choose **Flowchart**. Drag a **Step** to the left end of the Workshop lane. Type `Look it over` and press Escape.
6. Move the pointer over the step. A small ring appears on each side of it. Click the ring on the right, and choose Decision from the menu. The decision is placed beside the step, already joined to it. What you type now takes the place of the word Decision, so type `Worth mending?` and press Escape.
7. Click the ring on the right of the decision, choose Step, type `List the parts` and press Escape.
8. Double-click the connector between the last two shapes, type `Yes` and press Escape. The word is above the line, because the line is too short to have it in the middle.
9. Drag the decision up and down. Its connectors follow it. Press Ctrl-Z to undo the move.
10. Press F3, type a name in the Save as box, and drag its icon to a Filer window to save the diagram.

![!Trammel's window, with a new step being dragged into the bicycle diagram](../pictures/trammel-01.jpg)

To finish the diagram, follow [The bicycle diagram](trammel-examples.md#the-bicycle-diagram) on the page of examples.

## Starting

![The New diagram window](../pictures/trammel-09.jpg)

The New diagram window has the documents that you used last, then empty pages, and then complete diagrams that you can change into your own. Each empty page has its own layers and symbols: for a flowchart, lanes, a block diagram, a memory map, a network or software layers. To look for one, type part of its name in Find. Double-click a picture to open it.

You can also click Select on the icon bar icon for an empty page, or Adjust for a menu of the documents that you used last. If you do not want this window each time that !Trammel starts, open **Choices...** from the menu of the icon and take the tick from "Begin with the window of new diagrams". Choices also sets the unit, page and grid of a new diagram, the colour round the page, whether the wheel scrolls or changes the scale, how much memory is kept for Undo, and the rulers.

## The window

- **The bar**, along the top, has Save, Export and Print, then Undo and Redo, Line and Words, Group, In line, To the front and To the back, Grid and Snap, three buttons for the scale (smaller, the whole page and larger), and Find. The last two buttons show and hide the panes. The left one is for the left pane, and the right one is for the right pane. Drag Line or Words to the page, or click one to put it in the middle. **In line** opens a menu that lines up, spaces and sizes the selected shapes. The help of a button that is grey says why it is. A narrow window has fewer buttons. Everything else is in the menus and on the keys.
- **The left pane** has three tabs. **Symbols** contains the symbols and the kinds of line, **Layers** the list of layers, and **Pages** a small picture of each page, with buttons to add, copy and delete one.
- **The page** is in the middle, with rulers along its top and left edges.
- **The right pane** shows the properties of whatever is selected. If nothing is selected, it shows those of the page, the document, the grid and the current layer.
- **The foot** has a tab for each page, a description of the selection, its position and size (X, Y, W and H), and the scale. You can type in all five fields, for example to give a shape an exact place. If several shapes are selected, X and Y are the position of the box round them all. During a drag, the description shows which keys you can press and what they do.

There are no tools to change between, because what the pointer does depends on what is under it. The pointer's shape shows this before you press a button: a hand over something that moves, a cross over a ring, arrows over a handle and a caret over text.

## Symbols and stencils

A **stencil** is a set of symbols and kinds of line for one sort of diagram, such as Flowchart or Processors. A shape is a symbol that you have placed on a page.

- Click the button above the symbols, and choose a stencil from its menu. Those that this document has used are at the top. The others are grouped by subject, so Flowchart, for example, is also in Processes.
- If you do not know which stencil to use, see [Which stencil do I need?](trammel-stencils.md#which-stencil-do-i-need)
- To look for a symbol in every stencil, type part of its name in **Find**, above the symbols. Other words for the same thing are also found.
- Drag a symbol to the page to place it. Double-click it to place it in the middle of the window or, if a shape is selected, beside that shape and joined to it.
- **Stencils...**, at the end of the same menu, opens a window with a list of all the stencils. Take the tick from those you do not want in the menu.

You can release a dragged symbol in four kinds of place:

| Place | Result |
|---|---|
| The page | It is placed there and selected. Type to give it text |
| A connector | It is inserted in the connector, which becomes two. If there is not enough room, the shapes after it move along |
| A ring of a shape | It is placed beside that shape and joined to it |
| A container, such as a lane | It is placed in the container |

To change a shape into another symbol, press Menu over it and choose from Shape. Its text, its place and its connectors are kept. You can also hold a dragged symbol still over the shape for half a second. If you release it sooner, it is placed on top of the shape as another one.

Some symbols have **violet grips** when they are selected. A grip changes one property of the symbol, such as the width of a field in a register or the slope of a parallelogram.

To add a picture, drag a PNG or a JPEG file from a Filer window to the page. The document then contains the picture, and does not need the file. To cut off part of a picture, hold Alt and drag a corner or an edge. An SVG or a Draw file is not kept as a picture. It becomes shapes, which you can change.

![Nine ways to edit on the page](../pictures/trammel-03.jpg)

## Connectors

### Drawing and joining

Move the pointer over a shape to show its rings, and drag from one of them. Where you release the button decides what the end joins:

- **On a ring**, the connector joins there and stays there.
- **On the middle of a shape**, it joins the shape as a whole, and uses the best side when things move.
- **On an empty part of the page**, !Trammel offers the shapes that commonly come next. Choose one to place it there, or press Escape to leave the end free.

To move an end to another shape, drag the end. To reverse a connector, press Menu over it and choose Turn round.

Click a kind of line in the list below the symbols to use it for the next connectors. A new diagram begins with the first kind in its stencil, such as Next, which has an arrow. An empty page begins with Line, which has none. If any connectors are selected, they change to that kind. The other properties of a connector, such as its colour, its width and the arrows at its ends, are in the right pane.

### Routes and bends

Route, on a connector's menu, has three choices:

| Route | How it runs |
|---|---|
| Square | across and down only. It avoids shapes. New connectors start this way |
| Straight | directly from end to end, over anything in its way |
| Curved | in one smooth curve, over anything in its way |

A square connector finds its own way and keeps clear of shapes. Connectors of the same kind that share an end run together and then branch. Where two connectors cross, one has a small arc over the other.

You can also choose the way yourself by dragging any part of the connector. The bends you make are kept, and are shown as small squares while the connector is selected. Double-click a square to remove that bend, or choose Take bends out from the menu to remove them all. Route again finds a new way, for one connector or, from the Page menu, for the whole page.

If you move a shape, its connectors follow. However, a connector that you did not touch does not move unless the shape is now in its way. If a connector cannot find a way round, it is drawn straight across the shapes, and has a red mark on the screen until you make room for it.

### Labels

Double-click a connector to start a label at that place. If the connector is too short for the words, they are placed beside it. A connector can have several labels. Drag one to move it along the line or away from it.

## Text on the page

A new shape shows a word of its symbol's, such as Step. What you type takes its place. To change the text later, double-click the shape, which puts the caret where you clicked, or select the shape and type, which adds to the end of its text. Return starts a new line. When you have finished, press Escape or click elsewhere. Tab moves to the next text in the same shape, or to the next cell of a table. Ctrl-B and Ctrl-I make text bold or italic.

For text on its own, double-click an empty part of the page. This places a shape called Words, which can be aligned, joined and styled like any other.

If the text is too long for its shape, **When too long**, under Text in the right pane, sets what happens. The text can go over the edge, shrink, make the shape higher or end in dots.

Text can include values that !Trammel fills in. `{=title}`, `{=author}`, `{=date}`, `{=page}` and `{=pages}` are the document's title, author and date, the page and the number of pages. If the document has no title, the name of its file is used. An object can also have data, which are names and values that you type under **Notes and data** in the right pane. For example, `{cost}` in its text shows the value called cost. You can type a note in the same place. It is not drawn, but it appears when the pointer rests on the object, and it is included in an [exported SVG](#exporting).

## Selecting, moving and arranging

- Click a shape to select it. Click others with Adjust, or with Shift held, to add them or remove them.
- Drag across an empty part of the page, or of a container, to select everything that is wholly inside the rectangle.
- Hold Alt and click to select what is underneath. Click again to select the next one down.
- Drag a shape to move the selection. Drag with Adjust to make a copy and move the copy.
- Drag a shape into a container, or out of it, to change what it belongs to. If you move it with the cursor keys, or type a place in X or Y at the foot, it belongs to the container that its middle is in.
- Drag a corner or an edge to change the size. With Adjust, the middle stays where it is.
- Drag the round handle above a shape to turn it, in steps of 15 degrees.
- Click a group to select it, then click a shape in it to select that shape alone.

Three keys can be pressed at any time during a drag. **Shift** keeps a move level or upright, keeps the proportions of a size, and lets a shape turn to any angle. **Ctrl** turns off snapping. **Escape** cancels the drag.

The Arrange menu puts several shapes in order:

| Item | What it does |
|---|---|
| In line | aligns the shapes with the one you selected last, by their edges or middles |
| Evenly | makes the gaps equal, across or down |
| The same | gives them the same width, height or both |
| Order | moves them in front of or behind other shapes on the layer |
| Turn | turns them by 90 degrees, or flips them |
| Group, Ungroup | makes them one object, or separates them again |
| Put a container round | places them in a new container |
| Tidy | moves them to the grid with even gaps, in the order they are in |

A row of three or more selected shapes has a violet grip in its last gap. Drag it to change all the gaps together.

## Properties

The right pane lists the properties of the selection under headings. Click a heading to open or close it. There is no Apply button: the page changes when you press Return or leave the field.

| Heading | What it contains |
|---|---|
| What it is | the text, a name, the symbol and its own properties, such as the size of a cache or a table of lanes, the layer, the style, and ticks for Locked and Shown |
| Fill | none, one colour or a gradient (linear, radial, conical or diamond), and the opacity |
| Line | the colour, the width and the dashes |
| Shape | the position, the width and height, the angle, whether the object is flipped, the radius of the corners, and the shadow's colour, distance, angle and blur |
| Text | the font, size and colour, the position inside or beside the shape, the margins, the line spacing, and what happens to text that is too long |
| Connector | the route, the arrow or other mark at each end, the radius of the corners, the bends, how it passes shapes and other lines, and the labels |
| Container | whether it holds what is dropped in it, whether it grows to fit, its margin, and whether it is closed |
| Connection points | the name, place and direction of each point. You can add points of your own |
| Link | where the object leads |
| Notes and data | a note, and names with their values |

Only the headings that apply to the selection are shown. When nothing is selected, the pane has the page, the document, its colours, the grid, the current layer and its grid, and the guides.

A field for a length takes a number in the unit shown, or another unit, such as `1 in`. It also takes a sum, such as `210/3`. When you click a field for a figure or a colour and type, the old value goes. To change it instead, press a cursor key or Backspace first. In a field for text you add to what is there, and Ctrl-U clears it.

**Return** uses what you typed and goes on to the next field. **Tab**, a click elsewhere and saving also use it. **Escape** puts back what was there. If a value is not possible, a message says why and the last good value is kept.

### Tables

Some properties are tables, such as the lanes of a process, the regions of a memory map or the fields of a register. The pane shows the rows, and below them the fields of the row that is selected. Return goes from field to field and then to the next row. After the last row it starts a new one, which has the size and colour of a plain row until you change them. New, Copy and Delete are buttons under the table. Drag a row to move it.

### Changing several at once

Select several objects and the pane shows the properties they have in common. If they differ, the field shows "mixed". What you type is set for all of them. Type `+5` to add 5 to each one's own value, or `*2` to double it. To subtract, type `+-5`, because `-5` is a value and not a change.

X and Y are different, because the same position for every object would place them on top of each other. They show the position of the box round the whole selection, and a new value moves all the objects together. The distances between them do not change, so you do not have to group shapes to give them an exact place.

To choose the objects, use Edit > Select all like this, which selects every shape of the same symbol, or connector of the same kind, on the page. Select all in the [Find window](#finding) selects by words.

### Styles and colours

A **style** is a named look, which can include the fill, line, text, shadow and ends. When you change a style, everything that uses it changes too. Give a shape the look that you want, and choose Style > New from selection from its menu. **Styles...**, in the same menu, opens the Styles window. There you can type a name for the style, and Apply gives it to the selection. Change makes it match the selection, and "Select those that use it" finds them. If a shape has a style and you change something of its own, **As the style** in the pane removes the change.

A document has sixteen named **colours**, and you can change them or add more. If you change the document's Blue, every shape whose colour is Blue changes. They are in the lower half of the Styles window. Double-click a colour there to change it. **Paler** and **Grey** change all of them together, for example for printing, and **As at first** brings them back.

You can type the name of a colour in the right pane, such as `Green`, or a value such as `#dff0d8`. Under each colour is a row of squares with the document's colours. Click one to use it for the selection, or drag it to anything on the page: the inside of a shape for its fill, the edge for its line, or a connector. What will take the colour is outlined, and named at the foot. The square with a cross is no colour, and the one with dots opens the colour picker. The large patch in the colour picker can be dragged in the same way.

To copy a look without naming it, select the object and press F7. Then select the others and press Shift-F7.

![The Export, Grid, Find and Styles windows](../pictures/trammel-06.jpg)

## Layers

Layers separate the parts of a diagram, so that you can hide or lock some of them. The document has one list of layers, which every page uses. Therefore, if you hide a layer called Power, it is hidden on all pages.

The Layers tab lists them with the top layer first. New objects are placed on the current layer, which is highlighted. Click a layer to make it the current one, and drag it to change the order. Each has three ticks, and you can drag down a column to change them all:

- **See** shows the layer. Hold Alt and click it to show only that layer, and again to restore the others.
- **Lock** protects the layer. You can still see its shapes and join connectors to them, but you cannot select or change them.
- **Print** includes the layer when you print, and is also the first setting for an export.

Three buttons below the list change the layers themselves:

- **New** adds a layer above the current one. To rename a layer, double-click it, and type in Name in the right pane.
- **Delete** removes the current layer. If it has objects, !Trammel asks whether to move them to the layer below or to delete them.
- **Merge** moves the objects to the layer below, and removes the layer.

When nothing is selected, the right pane has the current layer under a heading with its name, such as **Layer: Steps**. It has the name, a colour that marks the layer in the list, the opacity and the grid, with two more settings. **On every page** repeats the layer on all pages, which is useful for a frame and a title block. **Connectors go here** sends every new connector to that layer, whichever layer is current. Only one layer can have it, so ticking it for one layer takes it from another.

To move objects to another layer, drag them to it in the list, or change Layer in the right pane. Hiding a layer never moves anything else, because connectors still avoid its shapes. However, a connector is hidden while a shape at either of its ends is hidden.

In the bicycle diagram, the lanes, the steps and the arrows could each have a layer. With the lanes locked, you cannot move them by their names or edges by mistake. To protect a single object instead of a layer, choose Lock from its menu. You can still select it, and choose Lock again to release it. You can also put shapes into a container that is locked, or that is on a locked layer.

## The grid and snapping

Shapes snap to the grid and to other shapes as you drag them. A thin red line shows what a shape is in line with, and equal gaps show their size. A guide has priority over the grid, and so does the place that makes a connector straight.

- Ctrl-G shows and hides the grid, and Ctrl-K turns snapping on and off.
- Show > Grid... opens the Grid window. It sets the kind (squares, dots, crosses, isometric or none), the spacing, the parts in each step and the colour, and what shapes snap to. For, at the top, chooses the document or one of its layers. **Pull** sets how near a shape must be before it snaps.
- Drag from a ruler to pull out a guide. Drag it back to remove it.

Although a document has one grid at first, a layer can have its own. The grid you see is always the one that snaps, and it belongs to the current layer. The grid is not printed or exported.

## Containers and lanes

A **container** is a shape that holds others, such as a lane, a subnet or a processor. It is outlined in green when a shape will be placed in it. If you move the container by its heading or its edge, everything in it moves too. Drag a shape past the edge to take it out.

- **Grows to fit**, under Container in the right pane, makes a container larger when its contents need more room. It is off at first.
- **Closed**, in the right pane and in the Arrange menu, shows only the heading of a container. Connectors to the shapes inside are then joined to the heading. Take the tick away to open it again.
- Lanes are one container with several parts. The names, sizes and colours are in a table in the right pane. You can also double-click a name on the page to change it. Drag the line between two lanes to make the first larger. The lanes after it move along with what is in them, and the container grows by as much. If you change the size of the whole container, the lane at the edge you drag has the difference.
- To put shapes you already have into a container, select them and choose Arrange > Put a container round.

## Pages, links and finding

### Pages

A document can have many pages, and each has a tab at the foot of the window. Click **+** beside the tabs, or choose Page > New, to add one. Double-click a tab to rename its page. Drag the pictures on the Pages tab to change the order. Page Up and Page Down move between pages. Page > Size and paper goes to the size in the right pane. It can be a paper size, a width and height that you type, or as large as the content.

### Links

A shape can lead to a page, an object, a file or an Internet address. Select the shape and set **Goes to**, under Link in the right pane. A small arrow appears at the shape's corner. Click the arrow to follow the link, and press Ctrl-O to return. To make a link from the other end, select the shape, go to the page it should lead to, and choose Page > Link to here. Links to pages, objects and addresses also work in an exported PDF.

### Finding

Press F4 to open the Find window. It searches text, names, notes, data and symbols, on all pages and in hidden layers. Click a result to show it, or press Return to go to the next. **Only some of them** limits the search to one page, layer, kind, symbol or style, or to one value of a property, such as a Fill colour of Blue. Press Ctrl-U to clear the words before you look for others. **Select all** selects all those on the page you see, so that you can change them together, and Replace and **Replace all** put the text in "Replace with" in place of the text you looked for.

### Large diagrams

- Ctrl and the wheel change the scale about the pointer. F5 shows the whole page, Shift-F5 the selection, and Ctrl-F5 the page at 100%.
- Hold Space and drag to move the page.
- Show > Whole page box opens a small picture of the whole page with the part in view marked. Drag the mark to move the view.
- Page > Make a page of these moves the selected shapes to a new page and leaves one linked shape in their place. Connectors to the shapes outside are joined to the new shape.

### Full screen

Press F11 to show the diagram on the whole screen, for example to explain it to others. Page Down, Space or Return shows the next page, and Page Up the one before. Links work there too. Press Escape to go back to the window.

[The design of a computer](trammel-examples.md#the-design-of-a-computer) shows how layers, containers, links and Find work together in one large diagram.

## Saving and opening

Press Ctrl-S to save, or F3 to save under another name. Everything is in the one file, including the pictures and the symbols that you used. The document therefore opens on a computer that does not have your stencils.

To open a document, double-click it or drag it to !Trammel's icon. You can also drag an SVG or a Draw file to the icon, and it opens as shapes where that is possible. Drag it to a page to add its shapes to that page.

### After a fault

!Trammel keeps a copy of each document that has unsaved changes, and renews it every few seconds while you work. If the power fails or the computer stops, the window "Work that was not saved" lists the copies when you next start !Trammel. **Open** opens the one that is highlighted, **Later** keeps it for another time, and **Delete...** removes it. Your own file is as you last saved it, until you save again.

The file is text, with each object on its own line, so a version control system such as Git can show what changed.

## Exporting

Click Export on the bar, or choose File > Export and a format. Tick the layers to include, and choose the pages if there are several, or tick Only the selection. The window shows a small picture of the result and its size, and says if anything will be left out. Then type a name and drag the icon to a Filer window. If the document has been saved, you can click **Export** instead, which writes the file beside it. Ctrl-E exports again with the same settings.

The settings depend on the kind of file. **Edge** makes the file as large as the page, or only as large as what is drawn.

| If you want to | Use | Suggested settings |
|---|---|---|
| Put the diagram on a web page | SVG | Words as outlines, if it must look the same everywhere |
| Edit it in another drawing program | SVG | Words as text |
| Put it in a letter, a slide or a message | PNG | Size: By dots to the inch, 300 of them, for paper, or By its width for a screen |
| Send it to somebody to read or print | PDF | the whole document, with Links work ticked |
| Print a large page on small paper | PDF | Cut into sheets of paper, with an overlap to join them by |

SVG and PDF stay sharp at every size. However, a PNG does not, so export it at the size at which it will be used. SVG and PNG have a file for each page, and a PDF contains all the pages.

**Paper colour** is ticked at first, so the file has the colour of the page behind the diagram. Take the tick away if the page or window that you place it on should show through.

**Keep the diagram in it** adds the whole document to an SVG or a PDF, so that !Trammel can open it again. The file then also contains your hidden layers and notes. Do not use this setting if the reader must not see them.

An SVG always contains the notes of the shapes that are exported, even without that setting, because programs that read a page aloud use them. The Export window says how many notes there are. If a note is private, delete it before you export, or export a PNG or a PDF instead.

## Printing

Press Ctrl-P. The Print window is like the Export window, with a picture of what will be printed and the number of sheets. It names the printer and the paper chosen in !Printers. The layers whose Print is ticked are ticked at first. A page is made to fit the paper. You can also print it **At its own size**, and if it is then larger than the paper, it is cut into sheets with an overlap to join them by.

## Making your own symbols

The simplest method is to draw it. Place the shapes on a page, select them and choose **Make a symbol...** from the menu. The symbol editor opens with a symbol that is drawn like them, in a stencil of yours called My symbols. Give it a name, and press Ctrl-S to save it. The stencil is then in the menu above the symbols, under Mine.

To change an existing symbol, press Menu over a shape and choose **Edit symbol...**. The symbol editor opens with a copy, because the stencils supplied with !Trammel are not changed. To begin with an empty stencil, click New in the Stencils window, and then Edit.

![The symbol editor, with a cache](../pictures/trammel-07.jpg)

- The left pane has the parts to draw with. Drag one to the drawing: boxes, ovals, lines, corners, letters, places for words, and points where connectors join. Below them are the symbols of the stencil.
- The middle of the window has the drawing. Click a part to change it, or drag it.
- The right pane has what is selected. When that is the whole symbol, it has the name, other words to find it by, its first size and look, its own properties and where connectors join it.
- The lower part shows the symbol at other sizes and settings. Click one to work on it at that size. Look at it often, because a symbol that is right at one size can be wrong at another.

You can also drop an SVG or a Draw file on the Stencils window or on the symbol editor to make a symbol of it. Your stencils are kept in `Choices:Trammel.Stencils`. To give one to somebody else, click **Save a copy...** in the Stencils window. They can then add it by dropping the file on theirs.

## The pointer

| Where | Button | What it does |
|---|---|---|
| A shape, connector or group | Click Select | selects it |
| | Click Adjust, or hold Shift and click Select | adds it to the selection, or removes it |
| | Alt and click Select | selects what is underneath |
| | Double-click | edits the text |
| | Menu | opens its menu |
| | Drag with Select | moves the selection. A shape that is not selected is selected first |
| | Drag with Adjust | moves a copy |
| A shape in a group | Click Select, when the group is already selected | selects that shape alone |
| A container's heading, or its edge if it is not selected | As for a shape | selects or moves the container and everything in it |
| The page, or the inside of a container | Click Select | selects nothing |
| | Drag with Select | selects what is in the rectangle |
| | Drag with Adjust | adds what is in the rectangle to the selection |
| | Double-click | starts text there |
| | Menu | opens the main menu |
| | Space and drag | moves the page |
| A ring | Drag | draws a connector |
| | Click | offers the shapes that commonly come next |
| A corner or an edge | Drag with Select | changes the size |
| | Drag with Adjust | changes the size about the middle |
| The round handle | Drag | turns the shape |
| A violet grip | Drag | changes a property of the symbol, or the gaps in a row |
| Part of a connector | Drag | moves that part, and keeps it there |
| The end of a connector | Drag | joins it to another place |
| A bend you made | Double-click | removes it |
| A label | Drag | moves it along the line or away from it |
| A ruler | Drag | pulls out a guide |
| A symbol in the stencil | Drag | places a new shape |
| | Double-click | places one in the middle of the window, or joined to the selected shape |
| A kind of line in the stencil | Click | uses it for the next connectors, and for those selected |
| | Drag | places one with both ends free |
| A link's arrow | Click | follows the link |
| Anywhere | Wheel | scrolls. With Shift it scrolls across, and with Ctrl it enlarges |

## The keys

Everything on the page can be done without the pointer.

| Key | What it does |
|---|---|
| Tab, Shift-Tab | selects the next or the previous shape |
| Ctrl-Shift and a cursor key | selects the nearest shape in that direction |
| Cursor keys | move the selection by one part of the grid, by a whole step with Shift, or by 0.1 mm with Ctrl |
| A letter or a number, F2 | edits the text |
| Insert | keeps the selection, and adds what Tab, or Ctrl-Shift and a cursor key, selects next |
| Ctrl-R, Ctrl-T | adds the same symbol to the right or below, joined, and edits its text |
| Ctrl-L | joins the selected shapes, in the order you selected them |
| Ctrl-D | makes a copy one step away. Press it again to repeat the last distance |
| Ctrl-J, Ctrl-U | group, ungroup |
| Ctrl-A, Escape | selects everything, or nothing |
| Ctrl-B, Ctrl-I | make the text bold or italic |
| Ctrl-X, Ctrl-C, Ctrl-V | cut, copy, paste |
| F7, Shift-F7 | copies a look, and applies it |
| Delete | deletes the selection and its connectors |
| Shift-Delete | deletes it, and joins the shapes on both sides |
| Ctrl-Z or F8, Ctrl-Y or F9 | undo, redo |
| Ctrl-G, Ctrl-K | shows the grid, turns snapping on and off |
| F5, Shift-F5, Ctrl-F5 | shows the whole page, the selection, or the page at 100% |
| Page Up, Page Down | shows the page before or after |
| Ctrl-O | returns from a link |
| F1, F4, F11 | Help, Find, full screen |
| F10 | opens the menu of the selection |
| Ctrl-S, F3 | Save, Save as |
| Ctrl-P, Ctrl-E | prints, exports again with the same settings |
| F6 | moves from the page to the right pane, the left pane, the bar, the page tabs and back |
| Ctrl-F2 | closes the window |

## The menus

The menu depends on what is under the pointer.

![The menus](../pictures/trammel-08.jpg)

Everything in the menus can also be done with a key, in the right pane or on the page. These are the items whose names do not explain them:

| Menu | Item | What it does |
|---|---|---|
| A shape | Shape | changes it into another symbol, and keeps its text and connectors |
| | Connect | joins the selected shapes in order, or adds the next shape to the right or below |
| | Link | sets where the shape leads |
| | Lock | protects this one object, whichever layer it is on |
| | Edit symbol... | opens a copy of the symbol in the symbol editor |
| | Make a symbol... | makes a symbol of your own from the selected shapes |
| A connector | Kind | changes it into another kind of line, such as Data |
| | Ends | sets the arrow or other mark at each end |
| | Turn round | exchanges its two ends |
| | Put a shape in... | inserts a shape in the connector, which becomes two |
| | Take bends out | removes the bends you made |
| | Route again | finds a new way for it |

The main menu is opened over the page, or over an empty part of a container.

| Main menu | What it is for |
|---|---|
| File | opening, saving, exporting and printing. Document... sets the title, author, units and colours |
| Edit | undoing, copying and finding. Select all like this selects those of the same symbol or kind on the page. Bring symbols up to date... draws the symbols as their stencils have them now, if a stencil has changed since |
| Page | adding, copying, renaming and sizing pages. Route again finds new ways for all the connectors on the page. Link to here makes the shape you selected last on another page lead to this one |
| Object | the menu of the selected shape or connector. It is there only when something is selected |
| Arrange | the items described under [Selecting, moving and arranging](#selecting-moving-and-arranging) |
| Layers | choosing the current layer, adding one, and showing all of them or only this one |
| Show | the grid, rulers, guides and panes, the scale, and moving to another page |
| Choices... | the settings described under [Starting](#starting) |

The icon bar menu has Info, Help..., New..., Open recent, Stencils..., Choices... and Quit. New... opens the [New diagram window](#starting).

## Tips

- With one shape selected, Ctrl-R and Ctrl-T are the quickest way to type a row of steps. Each new shape is ready for its text.
- If a connector takes an awkward route, move a shape first, because a bend you make by hand stays there when the shapes around it change.
- Draw what you will hide on its own layer from the start.
- Use a style for each meaning, such as "Bought in" and "Ours", and not a colour for each shape. You can then change the look later in one step.
- To check a page before you export it, press F5 and look for red marks.
- Give important shapes a Name in the right pane. Find and links use it.

## What it does not do

- It does not arrange a whole diagram for you. Tidy only straightens what you have placed.
- It does not draw a diagram from text. Use [!Draft](draft.md) for that.
- It has no tools for free drawing. Use [!Trace](trace.md), save the drawing as SVG and drop it on the page.
- It does not read or write Visio files. It can open [SVG and Draw files](#saving-and-opening).
- Only one person can edit a document at a time.
- It cannot set text that runs from right to left, or joined scripts such as Arabic.
- The reader of a PDF cannot turn its layers on and off. Export a PDF for each view instead.
- Containers cannot be turned.
- Undo is lost when the window is closed.

## If something goes wrong

- **A connector has a red mark.** It could not find a way round the shapes. Move them further apart, or drag the connector to where you want it.
- **You cannot select a shape.** Its layer is locked. Take the tick from Lock in the Layers tab.
- **You can select a shape but not change it, and its fields are grey.** The shape itself is locked. Choose Lock from its menu.
- **A shape or a connector is missing.** Its layer may be hidden, or its own Shown may have no tick. Find searches both, so select it there and tick Shown.
- **The document opens but cannot be saved over.** It was made by a newer version of !Trammel. You can look at it and export it.
- **!Trammel reports a fault in the file.** The message gives the line. The rest of the diagram is opened if possible.
- **The text looks different on another computer.** The font is missing there. Export the SVG with the words as outlines, or use a PDF, which contains its fonts.

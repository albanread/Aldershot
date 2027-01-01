# !FloorPlan

!FloorPlan draws plans of a house, a flat or a small office, to scale: the walls, the doors and windows in them, the rooms with their names, areas and floors, the furniture, dimensions and labels. It is for anyone who wants to try a room's layout before moving the furniture, or to show a builder what is wanted, and it needs no knowledge of drawing. A plan is printed on a sheet with a title block and a scale bar, and exported as a Draw file, a PDF, DXF for CAD programs, SVG or a PNG picture.

## The first five minutes

1. Open `Apps.Media` and double-click !FloorPlan. A new plan opens: an A4 landscape sheet at 1:50, with a grid of 100 mm squares, a scale bar and a title block.
2. Choose Plan > Example plan. A sample flat is drawn: a living room, two bedrooms, a bathroom and a hall, with furniture, doors and windows, and dimensions round the outside.
3. Choose the selection tool and click a wall, a door or a piece of furniture. Drag it to move it.
4. Look at the properties pane, which shows that the plan has 5 rooms and 57.7 m² of floor.
5. Click Select on !FloorPlan's icon on the icon bar for a new, empty plan to draw your own.

![!FloorPlan's example plan](../pictures/floorplan-02.jpg)

## Common tasks

### Drawing the walls

1. Choose the walls tool (the second on the palette).
2. Click at the first corner, then at each corner after it. The walls follow the grid while Snap is ticked in the properties pane.
3. For a wall of an exact length, type it before clicking the next corner, as `4.2` (metres) or `4200` (millimetres), and press Return.
4. Double-click, or press Escape, to stop.

To move a corner afterwards, select the wall and drag its end.

### Doors and windows

Choose the doors tool and click on a wall to insert a door. The door opens towards the side of the wall you click. The windows tool inserts a window in a wall in the same way.

### Rooms

Choose the rooms tool and click inside a space enclosed by walls. The room is found, its area is calculated, and a box asks for its name. If the walls do not enclose the space, click round the room's corners instead. To change the name later, double-click the room, or type the name in the properties pane. Plan > Find rooms finds every room at once.

### Floors

Click a room, and the properties pane shows its floor:

- **Style** chooses a complete floor by name: oak or dark boards, parquet, white, slate or terracotta tiles, brick, paving, a blue or a beige carpet, grass, water and gravel.
- **Pattern** is the material laid: boards, tiles, bricks, grass and so on, drawn at their real size, so a floor of 300 mm tiles has as many tiles as the real one. Size makes them larger or smaller, and Angle turns them.
- **Floor** is the colour under the pattern: None, Flat (one colour), or a gradient. A Linear gradient runs across the room, a Radial one spreads out from its centre, a Conical one sweeps round like the hands of a clock, and a Diamond one spreads out in squares.

For a gradient, the pane shows a strip with its colours. Click a marker under the strip to choose that colour, drag it to move it, and double-click the strip to add one. Past the ends sets what happens beyond the last colour, and Ready made offers gradients to start from.

On the plan, a selected room's gradient has a line with a ring at each end. Drag a ring to turn the gradient, or to make it longer or shorter. With Shift held down it turns in steps of 15 degrees. A drag is one step for Undo.

Style > Floors by room name sets the floors of the whole plan at once. Each room with a plain floor is given one that suits its name, such as tiles in a bathroom, boards in a hall and grass in a garden.

### Your own floors

1. Set up a room's floor as you want it, and leave the room selected.
2. Choose Style > New style... and type a name.
3. Click another room and choose the name from Style > Apply style.

To change the style, change one of the rooms and choose Style > Change style and its name, and the other rooms that use it change too. A style is stored in the plan, and is also available to your other plans. Copy style and Paste style copy one room's floor to another without naming it. Keep the gradient... adds the gradient to the Ready made list of every application.

### Furniture

Choose the furniture tool, choose an item in the properties pane (beds, tables, chairs, sofas, a kitchen, a bath and the rest), and click on the plan to place it. Press R to rotate it.

A piece of furniture can also have a colour or a gradient. Click it, and choose a Kind under Fill. The gradient rotates with the furniture. A floor's style gives furniture its colours, without the pattern.

### Dimensions and labels

- With the dimensions tool, click at the two ends of the distance to be measured, then where the dimension line should go. Plan > Dimension outside walls dimensions the outside of the plan in one step.
- With the labels tool, click where a label should go, and type it.

### The sheet

The properties pane's Plan part sets the plan's Title (shown in the title block), its Scale, the Paper, and the Grid, and whether objects Snap to it. Plan > Centre on the sheet, or the pane's Centre, centres the plan on the sheet.

### Printing and sending it

File > Print prints the sheet. The File menu also has Export Draw file... for !Draw, Export PDF... for printing elsewhere, Export DXF... for an architect's or a builder's CAD program, and Export SVG... and PNG picture... for a web page or a document.

## The window

- **The palette**: the selection tool, then Walls, Doors, Windows, Rooms, Furniture, Dimensions and Labels. Each tool's hint is shown in the inspector: "Click each corner; type a length", "Click on a wall to put a door in".
- **The properties pane**: Plan (Title, Scale, Paper, Grid, Snap) and This plan (the floor area, how many rooms, how much the sheet shows), with Find rooms and Centre. When something is selected, the pane shows its settings.
- **The inspector**: where the pointer is on the plan, in metres, and the tool's hint.

## The menus

| Menu | Items |
| --- | --- |
| Plan | Find rooms, Dimension outside walls, Centre on the sheet; Example plan |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Fill, Pattern, Turn the pattern; Floors by room name |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| FloorPln (&A9A) | yes | saved: !FloorPlan's own type |
| DrawFile (&AFF) | | File > Export Draw file... |
| PDF (&ADF) | | File > Export PDF... |
| DXF (&DEA) | | File > Export DXF... |
| SVG (&AAD) | | File > Export SVG... |
| PNG (&B60) | | File > Export PNG picture... |

A plan made before floors had gradients opens unchanged. An older !FloorPlan can also open a new plan, showing one colour on each floor.

What each kind of file keeps of a floor:

- A PNG picture and a printed sheet show the floors as you see them.
- SVG keeps linear and radial gradients intact. Conical and diamond gradients are made of many pieces, each of one colour.
- PDF and Draw files represent every gradient by such pieces, which are too fine to see. A colour that is not solid is mixed with white.
- DXF has a plain linear or radial gradient of two colours as a DXF gradient, and the others in pieces.
- Patterns are drawn as lines in all of them.

## Tips

- `Documents.Samples.Plans` has two plans to open: Flat and Office.
- Draw the outside walls first, then the inside ones, then find the rooms.
- Measure the real rooms before drawing them, because a plan to scale is only as good as its measurements.
- Plan > Example plan replaces the plan in the window. If your own plan has changes that are not saved, it asks first whether to save them.

# !Trace

!Trace is for drawings such as illustrations, posters, logos, diagrams and anything else made of lines and shapes that stay sharp at any size. It draws with the pen and the pencil, shapes and text, in layers, and combines shapes into new ones. It also traces a picture, a photograph or a scanned sketch, into a drawing. Its documents are SVG files. It opens EPS, PostScript, DXF, Illustrator and ArtWorks files, and exports Draw files, ArtWorks, PDF, EPS, DXF and pictures.

## The first five minutes

1. Double-click `Apps.Media.!Trace`. Its sample, the poster "Dusk", opens.
2. Press M (or click the rectangle on the palette) and drag out a rectangle beside the poster. It is drawn and selected, and the properties pane shows its fill, its line, its position and its size.
3. Under Fill, click the Colour field, press Ctrl-U, type `#FF8800` and press Return. The rectangle becomes orange.
4. Under Fill, choose Linear from the menu beside Kind. The orange now fades into another colour. Click the marker at the right of the strip and choose its colour with `...` beside Stop colour.
5. Press V for the selection tool, and drag the rectangle by its middle to move it, or by a handle to resize it.
6. Click Select on !Trace's icon on the icon bar for a new, empty drawing.

![A rectangle drawn beside the sample poster](../pictures/trace-02.jpg)

## Common tasks

### Choosing a tool

Click the tool on the palette, or press its letter when no text is being typed:

| Key | Tool | What it does |
| --- | --- | --- |
| V | Selection | click an object to select it, Adjust-click to add to the selection, drag to move |
| A | Direct selection | select and drag a path's points and their handles |
| P | Pen | click for corners, drag for curves; Return ends the path, Escape leaves it |
| N | Pencil | draw freehand; the line is smoothed into a path |
| \ | Line | drag a straight line |
| M | Rectangle | drag a rectangle |
| | Rounded rectangle | drag a rectangle with round corners |
| L | Oval | drag an oval |
| | Polygon, Star | drag one |
| T | Text | click and type |
| | Gradient | drag a gradient's ends and stops on the page |
| I | Eyedropper | click an object to copy its colours |
| H | Hand | drag the page |
| Z | Magnifier | Select to zoom in, Adjust to zoom out |

### The properties of a shape

The properties pane shows everything about the selection, and each row can be changed. With nothing selected and a drawing tool chosen, it shows how the next object will look.

| Rows | What they set |
| --- | --- |
| Style | a named look (see Styles below) |
| Corner radius; Sides; Points, Inner radius | the corners of a rectangle; how many sides a polygon or points a star has |
| Fill | none, one colour, or a gradient |
| Line | the same kinds, its Width, whether it is On the edge, inside or outside it, its Ends and Corners, Dashes, arrows, and Taper, a line that gets thicker or thinner |
| Opacity, Blending | how solid the whole object is, and how its colours mix with what is under it |
| X, Y, Width, Height, Rotation, Scale by | its position and size in millimetres. Keep shape makes the height follow the width |
| Effects | its shadows, glows and so on |

A slider has its number beside it, which you can read or type in. With several objects selected the pane shows what they have in common, and a change applies to all of them.

### Gradients

![The Gradient tool on the sun, its line and stops on the page, with the Style menu open](../pictures/trace-03.jpg)

1. Select a shape. Under Fill, choose a Kind: **Linear** runs from one side to the other, **Radial** from the middle out, **Conical** round the middle like the hands of a clock, and **Diamond** from the middle out in straight lines.
2. The strip shows the colours from start to end, with a marker for each stop. Click a marker to choose the stop, and drag it to move it. Double-click the strip to add a stop, and drag a marker well away from the strip to remove it. There are always at least two stops.
3. Stop colour, Stop opacity and Stop place apply to the chosen stop. A stop that is not solid lets whatever is behind it show through.
4. Angle turns the gradient, Size makes it longer or shorter, Across and Down move its middle, and Shape flattens a radial one. Fit resets it to fit the shape. Reverse swaps start and end.
5. Past the ends sets what appears after the last colour: Once keeps that colour, Reflected runs back again, and Repeated starts again.

Ready made offers gradients to start from. To keep one of your own, choose Style > Keep the gradient... and give it a name. It is then available in every application that has gradients.

With the **Gradient** tool from the palette, the gradient's line and its stops are shown on the page. Drag an end to turn it or make it longer, and a stop to move it. Drag across a shape that has one colour to give it a gradient.

A line can have a gradient too, and so can text. Follows, under Line, sets whether the colours run across the shape, along the line, or from one side of the line to the other.

### Styles

A style is a named look: fill, line, opacity, blending and effects together. Choose one in the Style row or with Style > Apply style. These come with !Trace: Plain, Outline, Dashed frame, Soft blue, Leaf, Amber ball, Steel, Clear glass and Marker.

- **New style...** creates one from the selection. It is saved in the drawing, and in your Choices for other drawings.
- **Change style** makes a style match the selection. Everything in the drawing that has the style changes with it.
- **Copy style** remembers the look of the selection, and **Paste style** applies it to something else.
- **Clear style** makes things plain again. **Delete style** removes a style, but whatever had it stays unchanged.

Style also has shortcuts. Fill, Line and Arrows have the usual choices. Colour fills and Colour draws lines set what a colour from the colour picker applies to.

### Moving and arranging

- Drag a selection to move it. The arrow keys move it one point at a time, or ten points with Shift.
- The X, Y, Width and Height rows of the pane, or the inspector's fields, position it exactly, in millimetres. Rotation turns it.
- Arrange: To front, Forward, Backward, To back; Group (Ctrl-G) and Ungroup (Ctrl-Shift-G); Copy beside; Turn left, Turn right, Flip across, Flip down; Lock, Unlock all, Hide, Show all.
- Align lines up two or more objects by their edges or middles, centres one on the page, and spaces them out evenly.

### Combining shapes and editing paths

Select two or more shapes and use Combine: Add together, Cut away the front, Cut away the back, Overlap only, Not the overlap, Divide, Trim, Merge, Crop. For one path: Join the ends, Average the points, Reverse the direction, Cut at the points, Add points, Offset..., Outline the line, Simplify... and Clean up. Combine also has Swap fill and line, and four line widths: Hairline, Thin, Medium and Thick.

With the direct selection tool (A), press on a point and drag it to move it, or drag its handles to bend the curve through it. Delete cuts the path at the selected point.

### Text

Press T, click on the page and type. Escape ends the typing and leaves the text selected. The Font menu sets its font, and the inspector's Text size field sets its size. The fonts window, opened from the "..." beside the Font row of the properties pane, lists the available fonts with the RISC OS fonts first, each name in its own face. A font's styles are listed beside them, and a line of sample text shows the chosen one. Choose a family and a style and click OK, or double-click the family. A font's name can also be typed in the Font row, and Return sets it.

A selected text's properties include its Fill and its Line, which are the colour or gradient inside the letters and the line round them. Choose None as the Kind of Fill, or Effects > Hollow, for hollow letters. Width sets the line's width in points, and On places it on the letters' edges (Centre), inside them or outside them, which keeps their shapes.

### Effects

Effects change how an object looks, and remain editable. The object underneath is unchanged, and text remains text that you can edit.

1. Select something, and choose an effect from the Effects menu: Shadow..., Glow..., Inner glow..., Blur... or Soft edges...
2. The effect is drawn immediately, and its settings appear in the properties pane. For a shadow these are how far across and down, its blur, colour, strength and how it mixes with what is under it. Change them and press Return. The drawing follows as you type.
3. Click Done to keep it, or Cancel (or press Escape) to remove the effect. Everything done on the page is one step for Undo.

The properties of anything selected end with its Effects. There is a button for each one (a hidden one is marked as hidden), which shows its settings again, and Add effect.... On an effect's page, Show hides or shows it, Earlier and Later change the order effects are applied in, and Remove removes it.

- **Hollow** removes the fill and leaves a line in the fill's colour. Choose it again to fill it in.
- **Second line** draws a wider line under the first, as an outline round the letters. **Halo** adds a colour round the letters, under them. **Box behind** places a rectangle, a rounded rectangle or an oval under the words, which follows them as they change.
- **Bend** has fifteen shapes (Arc, Flag, Wave, Fish, Bulge...), and **Widen**, **Roughen** and **Zig zag** change the shape itself. **Extrude** makes a shape drawn as a path solid, in 3D, with bevels. It does not work on text, pictures or groups, and is greyed out for them.
- **Edit effects...** shows the selection's effects. **Show hidden effects**, **Remove effects** and **Expand effects** (which converts the effects into ordinary objects) act on the whole selection.

With several objects selected, an effect is added to each. To give several objects one shadow, group them first.

Saving keeps hollow text, shadows, glows, blurs and soft edges unchanged, so they are still effects when the drawing is opened again. Bend, Widen, Roughen, Zig zag, Halo, Box behind and Second line on a text convert it into shapes when it is saved. It looks the same, but the words cannot be changed afterwards. The effect's page warns of this. A hidden effect is not saved. Draw and ArtWorks files have no shadows or glows, so choose Effects > Expand effects before exporting to keep them, as a picture.

### Layers

The Layers menu lists the layers, with the current one ticked. Choose one to draw on it. The menu also has New layer, Rename layer... and Delete layer, Hide the layer and Show all, and Lock the layer and Unlock all.

### Tracing a picture

1. Drag a photograph or a scan (PNG, JPEG, TIFF, GIF, BMP, WebP, PDF) from a Filer window onto the page. It is placed in the drawing.
2. Select it, and choose a preset from the Image trace menu: Default, Auto Colour, High Fidelity Photo, Low Fidelity Photo, 3, 6 or 16 Colours, Shades of Grey, Black and White Logo, Sketched Art, Silhouettes, Line Art, Technical Drawing, Outline or Flat Logo.
3. The traced drawing is shown over the picture. Image trace > Result, Result with outlines, Outlines, Outlines with picture and Picture choose what is shown.
4. Image trace > Expand converts the trace into ordinary shapes that you can change. Release restores the picture.

### Zooming

Ctrl-+ and Ctrl-- zoom in and out, and Ctrl-0 fits the page in the window. The wheel scrolls.

## The window

- **The palette** has the tools in the table above.
- **The properties pane** shows the drawing (its artboard's size and how many layers) when nothing is selected, and all the properties of the selection when something is. An effect's settings are shown there too.
- **The inspector** shows the artboard, what is selected, its position and size, its colour and its line width.

## The menus

| Menu | Items |
| --- | --- |
| Arrange | To front, Forward, Backward, To back; Group, Ungroup; Copy beside; Turn left, Turn right, Flip across, Flip down; Lock, Unlock all, Hide, Show all |
| Align | Left edges, Centres across, Right edges, Tops, Middles, Bottoms; Centre on the page; Space across, Space down |
| Combine | Add together, Cut away the front, Cut away the back, Overlap only, Not the overlap, Divide, Trim, Merge, Crop; Join the ends, Average the points, Reverse the direction, Cut at the points, Add points, Offset...; Outline the line, Simplify..., Clean up; Swap fill and line; Hairline, Thin line, Medium line, Thick line |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Fill, Line, Arrows; Colour fills, Colour draws lines |
| Effects | Shadow..., Glow..., Inner glow..., Blur..., Soft edges...; Hollow, Second line..., Halo..., Box behind...; Bend (its fifteen shapes), Widen..., Roughen..., Zig zag..., Extrude...; Edit effects..., Show hidden effects, Remove effects, Expand effects |
| Font | the fonts !Trace has |
| Layers | the layers; New layer, Rename layer..., Delete layer; Hide the layer, Show all; Lock the layer, Unlock all |
| Image trace | the fifteen presets; Expand, Release; Result, Result with outlines, Outlines, Outlines with picture, Picture |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| SVG (&AAD) | yes | saved: !Trace's own type |
| PoScript (&FF5): EPS and PostScript | yes | File > Export EPS... |
| DXF (&DEA) | yes | File > Export DXF... |
| AdobeIll (&B2D) | yes | |
| ArtWorks (&D94) | yes | File > Export ArtWorks... |
| DrawFile (&AFF) | dropped: placed | File > Export Draw file... |
| PNG, JPEG, TIFF, GIF, BMP, WebP, PhotoShp, WinMeta, PDF | dropped: placed, to trace | PNG, JPEG, PDF: File > Export ... |

### What a file keeps of a gradient

SVG, !Trace's own type, keeps every gradient whole. Other programs that read the SVG see a conical or a diamond one as a picture of it. PDF and EPS keep linear and radial gradients, and the others are included as pictures. A Draw file has no gradients, so each is drawn in bands of one colour, and anything not solid is mixed with white. ArtWorks files keep linear and radial ones.

## Tips

- `Documents.Samples.Trace` has more drawings: City, Dusk, NeonDrive, Pathfinder, Ribbons, Effects (hollow text, a shadow and glows, all changeable), and City as an ArtWorks file.
- The mouse pointer can hide a small point, so move it away to see whether the point is selected.
- Export a Draw file for !Draw and other RISC OS programs, and PDF or EPS for printing elsewhere.

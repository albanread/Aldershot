# !Canvas

!Canvas is for painting, as with brushes on paper: a soft round brush, pencils, chalk, charcoal, pastel, wax crayon, watercolour and oil, an airbrush and a wet brush that pushes the paint already there. Each brush's size, opacity, flow and shape can be set. A painting is saved as a PNG picture.

## The first five minutes

1. Open `Apps.Media` and double-click !Canvas. A new white canvas of 1024 by 768 pixels opens, with the brush selected.
2. Drag on the canvas to paint. The inspector at the foot shows the brush and its size.
3. Press `]` a few times to make the brush larger, and `[` to make it smaller.
4. Choose Brushes > Charcoal, and paint again. The mark is different.
5. Choose Symmetry > Left and right, and paint on one side. The other side is painted as its mirror image.
6. Choose the Fill tool and click the white background, which is filled with the current colour. In the pane, choose Radial in Kind, and the fill becomes a gradient.
7. Press F3 and save the painting.

![!Canvas with a new canvas](../pictures/canvas-01.jpg)

## Common tasks

### Choosing a colour

Choose the eyedropper (the last tool) and click a colour on the canvas to paint with it. The inspector shows the current colour as `#RRGGBB`.

### Brushes

The Brushes menu has 36 brushes in four groups: round brushes (hard and soft, with pressure, and airbrushes, and a flat calligraphy brush); dry media (Hard Pencil, Soft Pencil, Chalk, Charcoal, Pastel, Wax Crayon, Dry Bristle, Rake); wet media (watercolours, Ink Pen, Oil Bristle, Gouache Flat, Ink Wash Sponge); and textures (Spatter, Stipple, Confetti, Foliage, Grass, Sparkle, Sponge, Canvas, Halftone Dots, Dual Grain).

The properties pane changes the current brush:

- **Brush**: its Size, Opacity, Flow, Hardness, Spacing, Angle and Roundness.
- **Shape** and **Paint**: the shape of its tip, and the wet brush's wetness, load and mix.
- The mark's Mode, and Hard edge, Wet edges, Build up and Grain.
- **Back to the preset** restores the brush to its settings in the Brushes menu.

The inspector's fields, with their - and + buttons, change the tool's main settings quickly: Size and Opacity for most tools, with Hardness for the brush, Flow for the airbrush, and Wetness and Mix for the wet brush.

### Filling with a colour or a gradient

1. Choose the **Fill** tool and click. The area clicked, and whatever is similar to it, is filled. How like and Touching only, at the foot of the pane's Fill part, control how far the fill extends.
2. Or choose the **Gradient** tool and drag across the picture, from where the gradient should start to where it should end. It fills the whole picture, but if the drag begins inside the area the Fill tool has just filled, it fills that area.
3. **Fill the picture** fills everything.

The gradient lies on what is filled. The pane shows its kind (Linear, Radial, Conical or Diamond), the Ready made gradients, the strip of its stops, Reverse, what is Past the ends, and its Angle, Size and position. Click a marker in the strip to choose a stop and give it a colour, drag a marker to move it, and double-click the strip to add a stop. [!Trace](trace.md)'s page describes each in more detail.

The last fill stays selected until you choose another tool, so a change to anything in the pane changes the picture too. The two round handles are the ends of the gradient, and either can be dragged. Ctrl-Z undoes one change at a time, and a drag counts as one change.

### Styles

The Style menu saves the current brush under a name, with all its settings.

| Item | What it does |
| --- | --- |
| Apply style | selects a brush you have saved |
| New style... | saves the current brush under a name |
| Change style | updates a saved brush to match the current one |
| Delete style | removes a brush from the list |
| Copy style, Paste style | copies one tool's brush to another, for example the Brush tool's to the eraser |
| Clear style | restores the brush to its settings in the Brushes menu |
| Keep the gradient... | saves the gradient under a name, in the Ready made list of every application |
| Fill with, Reverse the gradient, Fill the picture | as in the pane |

The saved brushes are available in !Palette too.

### The tools

| Tool | What it does |
| --- | --- |
| Brush | drag to paint with the brush chosen in the Brushes menu |
| Pencil | draws a fine hard line. It has its own brush |
| Airbrush | paint builds up while the pointer is held still |
| Wet brush | picks up the paint on the canvas and pushes it along |
| Eraser | restores the paper's colour |
| Fill | click to fill an area with a colour or a gradient |
| Gradient | drag to lay a gradient over the picture |
| Eyedropper | click the picture to pick up a colour to paint with |

### Symmetry

Symmetry > Left and right, Top and bottom, or Both ways paints a mirror image of every stroke, and Symmetry > None turns it off. Symmetry applies to strokes only, and a fill is not mirrored.

### A new canvas

Canvas > New 1024 x 768 or New 1600 x 1200 starts again with a canvas of that size, and Canvas > Clear it covers the canvas with the paper's colour, which is white unless you have changed it. Undo brings the painting back after Clear it, but not after New, which first asks whether to save a painting with changes that are not saved.

## The window

- **The palette**: Brush, Pencil, Airbrush, Wet brush, Eraser, Fill, Gradient, Eyedropper.
- **The properties pane**: the parts Brush, Shape, Paint and Fill, as above.
- **The inspector**: the canvas's size and the current colour, the brush and its size, and the fields for the tool's main settings.

## The menus

| Menu | Items |
| --- | --- |
| Brushes | 36 brushes, from Hard Round to Dual Grain |
| Canvas | New 1024 x 768, New 1600 x 1200; Clear it |
| Symmetry | None, Left and right, Top and bottom, Both ways |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Fill with, Reverse the gradient, Fill the picture |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| PNG (&B60) | dropped on its icon or window | saved: !Canvas's own type; File > Export PNG... |

## Tips

- `[` and `]` change the brush's size without leaving the canvas.
- For a photograph, or to select part of a picture, use !Palette, because !Canvas is for painting.
- A painting saved by !Canvas is an ordinary PNG, which !Palette, !Trace and !Publish open too.

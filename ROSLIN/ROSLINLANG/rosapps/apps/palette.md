# !Palette

!Palette edits pictures made of pixels. You can brighten, straighten, crop and retouch photographs, and paint pictures. It has selections (a box, a lasso, the magic wand and automatic selection of the picture's subject), brushes, fills and gradients, and menus of adjustments, effects and distortions. It opens PNG, JPEG, TIFF, GIF and BMP files and sprites, saves PNG, and exports sprites, JPEG, TIFF, GIF, BMP, WebP and Photoshop files.

## The first five minutes

1. Double-click a photograph in a Filer window (a JPEG or a PNG). !Palette starts and shows it. When started on its own (`Apps.Media.!Palette`), it opens a new, white picture of 1024 by 768 pixels.
2. Choose Picture > Auto colour. The colours and brightness are corrected automatically.
3. In the properties pane's Adjust part, type `20` in Brightness and press Return to brighten it further.
4. Choose the crop tool on the palette and drag a box round the part to keep. The picture is cropped to the box.
5. Press F3 and save it as a PNG. For a JPEG instead, choose File > Export JPEG....

![!Palette with a new picture](../pictures/palette-01.jpg)

## Common tasks

### Selecting part of the picture

- **The box** (the first tool): drag a rectangle. The pane's Shape makes it an ellipse instead.
- **The lasso**: drag round the part, freehand.
- **The magic wand**: click a colour, and the surrounding area of that colour is selected.
- Hold Shift to add to the selection, and Alt to remove from it.
- The Select menu has All, None and Inverse; Subject, which finds the main subject of a photograph and selects it; Grow, Shrink, Soften the edge and Edge only, which change the selection; and Crop to it and Fill in.

An adjustment, an effect or a brush then works only inside the selection.

### Adjusting a photograph

- The Picture menu: Brighter, Darker, More contrast, Less contrast, More colour, Less colour, Grey, and Auto colour.
- The properties pane's Adjust part has Brightness, Contrast, Saturation, Hue and Warmth to type amounts in, and Auto colour.
- The red-eye tool: click a red eye in a flash photograph.

### Turning, flipping and resizing

The Picture menu turns the picture (Rotate right, Rotate left, Turn over), flips it (Flip across, Flip down), and makes it Half size or Double size. The pane's Picture part sets its Width and Height in pixels. With Keep shape ticked, changing one changes the other to match.

### Painting

1. Choose the brush on the palette, and a brush from the Brushes menu: Plain round, Soft round, Pencil, Ink pen, Calligraphy, Chalk, Charcoal, Pastel, Crayon, Watercolour, Oil bristle, Gouache, Sponge, Spatter, Grass, Leaves and the rest.
2. Set the colour: click the inspector's Colour patch, or choose the eyedropper and click a colour in the picture.
3. Drag on the picture to paint. The inspector shows the brush's size and other settings while the tool is selected.

The spray builds up paint while the pointer is held still, the smudge pushes the existing paint, and the eraser removes it.

### Filling with a colour or a gradient

1. Choose the **Fill** tool and click. The place you click is filled, together with everything similar to it. How like and Touching only, at the foot of the pane's rows, control how far the fill extends.
2. Or choose the **Gradient** tool and drag from where the gradient should start to where it should end. It fills the selection, or the whole picture. If the drag begins inside the area the Fill tool has just filled, it fills that area.
3. **Fill the picture** (**Fill the selection**, when there is one) fills all of it.

The gradient lies over the filled area. The pane shows its kind (Linear, Radial, Conical or Diamond), the Ready made gradients, the strip of its stops, Reverse, what is Past the ends, and its Angle, Size and position. Click a marker in the strip to choose a stop and give it a colour, drag a marker to move it, and double-click the strip to add one. [!Trace](trace.md)'s page describes each in more detail.

The last fill stays editable until you choose another tool, so a change in the pane changes the picture too. The two round handles are the ends of the gradient, and either can be dragged. Ctrl-Z undoes one change at a time, and a drag is one change.

A stop can let the picture show through if you give it less than 100 in Stop opacity. A gradient becomes part of the picture, so it is saved in every kind of file, but it cannot be changed after another tool is chosen.

### Styles

The Style menu keeps the brush under a name, with its size, opacity, flow and hardness.

| Item | What it does |
| --- | --- |
| Apply style | selects a brush you have kept |
| New style... | keeps the current brush under a name |
| Change style | updates a kept brush to match the current brush |
| Delete style | removes a brush from the list |
| Copy style, Paste style | copies the brush to another !Palette or !Canvas window |
| Clear style | restores the plain round brush |
| Keep the gradient... | keeps the gradient under a name, in the Ready made list of every application |
| Fill with, Reverse the gradient, Fill the picture | as in the pane |

The brushes are kept for !Canvas too.

### Effects and distortions

- Effects: Blur, Blur more, Sharpen, Sharpen more; Reduce noise, Add noise; Pixelate, Emboss, Find edges, Invert, Posterize, Sepia; Oil paint, Cutout, Watercolour.
- Distort: Twirl, Pinch, Bulge, Ripple; Motion blur, Wind; Crystals, Dots, Mezzotint, Halftone; Diffuse, Solarise; Smooth, Dust and scratches.

Each works on the selection, or on the whole picture when nothing is selected. Ctrl-Z undoes it.

### Moving part of the picture

Select it, choose the move tool, and drag it.

## The window

- **The palette**: the box, the lasso and the magic wand; the brush, the spray, the smudge and the eraser; the fill and the gradient; the eyedropper and the red-eye tool; the crop and the move tools; the hand and the magnifier.
- **The properties pane** has the rows of the current tool, then Select (the selection's shape, and what Shift and Alt do), Adjust (Brightness, Contrast, Saturation, Hue, Warmth, Auto colour) and Picture (Width, Height, Keep shape).
- **The inspector** shows the picture's size in pixels, the selection with its position and size, and the current colour.

## The menus

| Menu | Items |
| --- | --- |
| Picture | Rotate right, Rotate left, Turn over, Flip across, Flip down; Half size, Double size; Brighter, Darker, More contrast, Less contrast, More colour, Less colour, Grey; Auto colour |
| Effects | Blur, Blur more, Sharpen, Sharpen more; Reduce noise, Add noise; Pixelate, Emboss, Find edges, Invert, Posterize, Sepia; Oil paint, Cutout, Watercolour |
| Select | All, None, Inverse; Subject; Grow, Shrink, Soften the edge, Edge only; Crop to it, Fill in |
| Distort | Twirl, Pinch, Bulge, Ripple; Motion blur, Wind; Crystals, Dots, Mezzotint, Halftone; Diffuse, Solarise; Smooth, Dust and scratches |
| Brushes | 27 brushes, from Plain round to Canvas |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Fill with, Reverse the gradient, Fill the picture |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| PNG (&B60) | yes | saved: !Palette's own type |
| JPEG (&C85) | yes | File > Export JPEG... |
| TIFF (&FF0) | yes | File > Export TIFF... |
| GIF (&695) | yes | File > Export GIF... |
| BMP (&69C) | yes | File > Export BMP... |
| Sprite (&FF9) | dropped: opened | File > Export Sprite..., Sprite (256 colours)... |
| WebP (&A66) | | File > Export WebP... |
| PhotoShp (&F98) | | File > Export Photoshop... |

## Tips

- Save a photograph under a new name before changing it, so that the original is unchanged.
- JPEG loses a little of the picture each time it is saved, so keep the work as PNG and export a JPEG at the end.
- Export Sprite (256 colours) for RISC OS programs that need a sprite with few colours. Export Sprite keeps every colour.

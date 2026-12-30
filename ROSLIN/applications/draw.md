# !Draw

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Draw**

RISC OS's own drawing program, for lines, curves, shapes and text that stay sharp at any size. It makes Draw files, which most programs on the desktop can use as pictures. It is good for a logo, a map, a sign or a figure for a letter.

![!Draw: a curve, three circles and a row of coloured bars, with the tools at the left](pictures/draw.jpg)

## How to start

1. Open !Draw from the Media tab of !Launch, and click its icon on the icon bar. An empty sheet opens, with its tools at the left.
2. Click the rectangle tool. Click on the sheet, move the pointer, and click again.
3. Click the arrow tool at the foot of the toolbox, then click the rectangle to select it.
4. Click MENU and choose `Style > Fill colour`. Choose a colour.
5. Press Ctrl-F7 for the text tool. Click on the sheet, type a few words and press Return. Escape would throw the line away.
6. Press F3 and drag the icon to a Filer window.

## Common tasks

| To do this | Do this |
| --- | --- |
| Draw lines | Click at each corner, and double-click to end |
| Reshape a line or curve | Select it and press Ctrl-E, then drag its points |
| Line things up | Press F1 for the grid and Shift-F1 to hold to it |
| Turn or stretch exactly | `Transform > Rotate`, `X scale`, `Y scale` |
| Keep parts together | Select them and press Ctrl-G |
| Put a photograph in | Drag a JPEG or a sprite file into the window |
| Reach an object that is under another | Double-click it |

## Keys

| Key | What it does |
| --- | --- |
| F8, F9 | undo, redo |
| F3, Shift-F3 | save the drawing, save only the selection |
| Ctrl-A, Ctrl-Z | select all, select nothing |
| Ctrl-C, Ctrl-X, Ctrl-V | copy, cut, paste |
| Ctrl-D, Ctrl-K | duplicate, delete |
| Ctrl-F, Ctrl-B | bring to the front, send to the back |
| Ctrl-W, Ctrl-Q | zoom in, zoom out |

## Files

It opens and saves Draw files. Sprites, JPEG pictures and text areas go into a drawing when you drop them on it. The `Save` menu also writes the selection, its sprites and PostScript.

## Advice

- **Remember that undo is F8.** Ctrl-Z only selects nothing, and Ctrl-S moves objects to the grid. Saving is F3.
- **Turn the grid on before you begin, not after.** What you draw then meets exactly. `Select > Snap to grid` helps with what is already there.
- **Group early.** A group moves as one object and keeps its parts in place. Ctrl-U opens it again.
- **Convert a title to paths before you send it to another machine.** `Select > Convert to path` makes the letters into shapes, so the font is not needed. Keep a copy with the text, as you cannot type in the shapes.
- **Interpolate for steps between two shapes.** Group two paths with the same number of points, and `Select > Interpolate` draws those between them.

## More

- `Documents.Samples.Drawings.Shapes`, in Home, is a drawing to take apart.
- [How a Draw file is made](../manuals/prm/vol3/03-draw-files.md), for programmers.
- [!Trace](trace.md) has gradients, shadows and layers, and reads and writes Draw files. [!Trammel](trammel.md) is for diagrams.
- [!Paint](paint.md) is for pictures made of dots.

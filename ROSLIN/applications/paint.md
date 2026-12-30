# !Paint

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Paint**

RISC OS's own editor for sprites, which are pictures made of dots. Icons, pointers, buttons and the pictures in many programs are sprites, and one file can hold a whole set. Use it for an icon, or for any work where each dot counts.

![!Paint: a sprite being painted, with the tools and the colour window](pictures/paint.jpg)

## How to start

1. Open !Paint from the Media tab of !Launch, and click its icon on the icon bar. A box asks about the new sprite.
2. Give it a name, a width and height of `34`, and 256 colours. Click **OK**.
3. The sprite opens in a window. Press Ctrl-W a few times to make it larger. At four times its size, a grid shows the dots.
4. Click a colour in the colours window, and a tool in the tools window. Drag on the sprite to draw. The first click may only make the window active, so click again.
5. Go to the window that shows the whole file, click MENU, and choose `Save`. Drag the icon to a Filer window.

## Common tasks

| To do this | Do this |
| --- | --- |
| Pick up a colour from the picture | Hold down Shift and click it |
| Add a sprite to the file | MENU in the file's window, then `New sprite...` |
| Turn it over | F2 top to bottom, Shift-F2 left to right |
| Make it larger or smaller | F4 for its width, Shift-F4 for its height |
| Make part of it clear | `Edit > Mask`, then set and clear dots of the mask |
| Take a picture of the screen | MENU on the icon bar icon, then `Snapshot...` |
| Give a picture to a web page | `Save > PNG` in the sprite's window |

SELECT draws in the foreground colour, and ADJUST in the background colour.

## Keys

| Key | What it does |
| --- | --- |
| F3 | save this sprite, or the file if it is the only one |
| Ctrl-W, Ctrl-Q | zoom in, zoom out |
| F1 | show the grid, or hide it |
| F5, F6 | insert columns, insert rows |
| Shift-F5, Shift-F6 | delete columns, delete rows |
| Ctrl-R | rotate |
| Ctrl-S | change the size of the sprite |

## Files

It opens sprite files, and JPEG pictures that you drop on it. It saves sprite files, and exports a sprite as PNG or JPEG.

## Advice

- **Copy the sprite before a large change.** There is no undo here. In the file's window, select it and use `Sprite > Copy as`, then work on the copy.
- **Save the file, not only the sprite.** When a file holds several sprites, F3 in a sprite's window saves only that one. `Save` in the file's window saves the whole set.
- **Look at it at its real size as you work.** Double-click it in the file's window for a second view, and keep one large and one at 1:1.
- **Choose the mask when you create an icon.** An Alpha mask gives soft edges. A Simple one makes each dot either clear or solid.
- **Do not press Ctrl-S to save.** It opens the box for the sprite's size. Escape closes it.
- **Bring a PNG in through another program.** [!Palette](palette.md) exports it as a sprite.

## More

- `Documents.Samples.Pictures.Sprites`, in Home, has some to look at.
- [Sprites, for programmers](../manuals/prm/vol3/02-sprites-fonts-and-the-look.md)
- [!Palette](palette.md) is for photographs, and [!Canvas](canvas.md) for painting with brushes.
- [!Draw](draw.md) is for lines and shapes that stay sharp at any size.

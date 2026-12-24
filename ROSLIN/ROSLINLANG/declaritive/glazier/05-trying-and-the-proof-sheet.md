# Trying a window, and the proof sheet

## Trying it

Click the green arrow, or press F5. The window now behaves as it will in the program: its controls work, tabs change, menus open, and links and models take effect. The window *Trying it* lists what you do, most recent first, and beside each action the handler that would be called in the program.

![Trying a window](../pictures/glazier-try.png)

Use it to answer three questions before there is any program:

- **Does Tab go through the fields in the right order**, and do Return and Escape press the right buttons?
- **Does each button and menu item call something?** One with nothing in the *Calls* column has no handler.
- **Do the links say what you meant?** Choose a row, then choose nothing, and check that Delete follows.

If you have made files for a language, the names in *Calls* are shown as that language writes them.

Click the arrow again, press F5, or click **Stop** to return to making the window. A change to the window in the editor also ends the trial. F3 still saves during the trial.

## The proof sheet

A window that looks right on your screen may have words that are cut in another font, or at another size. The proof sheet checks this for you. Click its picture on the toolbar, or choose **Proof sheet** from the menu.

![The proof sheet of the shopping list](../pictures/glazier-proof.png)

It shows six pictures of the window:

| Picture | What it finds |
|---|---|
| As it opens | Items cut at the size that you gave |
| As small as it goes | What the user loses by making the window small |
| Half as large again | What does not take spare room, and should |
| With longer words | Words with no room to grow. Each is given two fifths more letters, added as `x`, as it might have in another language |
| Large bold letters (High Contrast) | Fixed widths that are too small for a large font |
| The system font (Archimedes) | The same, with letters all of one width |

Under each picture is a list of what is cut, by control name, or *Nothing is cut*. *It scrolls* is not a fault. Click a picture to see it at its actual size.

Declaritive takes the pictures in a separate small desktop. The theme of your desktop does not change, and you can continue working until they arrive.

If something is cut, the cause is nearly always a **Width at least**, or a window that cannot be resized and has its own width. Remove the number and let Declaritive measure.

The proof sheet can also be produced from a command line:

```text
*Run <Glazier$Dir>.!RunImage --proof LAYOUT DIRECTORY
```

It saves the pictures in DIRECTORY.

## See also

- [Links and models](../guide/05-links-and-models.md)
- [A first window in !Glazier](02-a-first-window.md#trying-it)

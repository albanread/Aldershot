# Picture widgets

These nodes show something directly instead of naming it: a colour, a state, a share of the whole or a choice among pictures. `!Appearance` and the Task Manager are built with them. The Toolbox has none of them.

## What a picture is

Where a widget has a `picture`, it is one of these:

| `picture` | Shows |
|---|---|
| `"!edit"` or `{"sprite": "!edit"}` | a sprite from the Wimp's pool, at its own size |
| `{"file": NAME, "fit": "scale"}` | a file, a sprite or a PNG. `fit` is `scale`, `tile` or `centre` |
| `{"colour": "#3D5A80"}` | a colour. With `"strike": true` it has a white line across it, for "nothing" |
| `{"painter": NAME, "arg": TEXT}` | what the program draws, in C or C++, after `decl_register_painter`. `gear` is one that is always available |

## A choice of pictures

```json window wall
{ "type": "window", "id": "wall", "title": "Background", "resizable": false,
  "body": { "type": "stack", "children": [
    { "type": "picture-grid", "id": "ground", "event": "ground", "value": "blue", "columns": 3, "cardWidth": 200, "items": [
      { "value": "none", "title": "Nothing", "picture": { "colour": "#999999", "strike": true }, "help": "The theme's own background" },
      { "value": "blue", "title": "Harbour", "picture": { "colour": "#3D5A80" } },
      { "value": "green", "title": "Forest", "picture": { "colour": "#2F6B4F" } } ] },
    { "type": "swatches", "id": "colour", "value": "#3D5A80", "colours": ["#777777", "#3D5A80", "#2F6B4F", "#8A3B12", "#CC6600"] } ] } }
```

![A picture grid, and a strip of swatches](../pictures/wall.png)

**`picture-grid`** is a set of cards, each with a picture and a title, of which one is chosen. A click on another sends a **change**, with its value.

| Property | Default | Meaning |
|---|---|---|
| `items` | none | each with a `value`, a `title`, a `picture` and a `help` |
| `value` | none | the one chosen |
| `cardWidth` | 380 | the minimum width of a card. As many are placed in a row as fit |
| `columns` | none | alternatively, this many in a row at any width |
| `aspect` | `[8, 5]` | the shape of the pictures. `pictureHeight` sets their height |
| `visibleRows` | all | with more rows than this, it scrolls |
| `style` | `card` | `card` has the title under the picture in a box, `tile` has it centred under a plain frame, and `row` has it beside a small picture |

**`picture-card`** is one such card alone, with a `title`, a `picture`, and `checked` when it is chosen. **`picture`** is the picture alone. Both send a **click**.

**`swatches`** is a strip of colours. A click on one sends a **change** with its `#RRGGBB`. The last swatch shows four colours and opens the ColourPicker, unless `picker` is `false`. `size` is a swatch's side (60), and `columns` breaks the strip into rows.

## Pages at a window's side

```json window choices
{ "type": "window", "id": "choices", "title": "Choices", "fit": true, "width": 700,
  "body": { "type": "row", "children": [
    { "type": "sections", "id": "pages", "value": "look", "items": [
      { "value": "look", "text": "Look", "picture": "!paint", "shows": "look" },
      { "value": "disc", "text": "Disc", "picture": "harddisc", "shows": "disc" } ] },
    { "type": "stack", "id": "look", "grow": 1, "children": [
      { "type": "heading", "text": "How it looks" },
      { "type": "checkbox", "id": "big", "text": "Large type" },
      { "type": "fold", "id": "more", "text": "More about type", "content": { "type": "stack", "children": [
        { "type": "checkbox", "id": "smooth", "text": "Smooth edges", "checked": true } ] } } ] },
    { "type": "stack", "id": "disc", "grow": 1, "hidden": true, "children": [
      { "type": "heading", "text": "The disc" },
      { "type": "sprite-row", "id": "drive", "sprite": "harddisc", "text": "Home", "children": [ { "type": "lamp", "id": "state", "state": "on", "help": "It is in use" } ] },
      { "type": "parts-bar", "id": "space", "max": 100, "parts": [ { "value": 45, "colour": "#3366CC" }, { "value": 20, "colour": "#88AADD" } ] },
      { "type": "text", "text": "45 GB of files, 20 GB of copies, 35 GB free" } ] } ] } }
```

![Sections, with the first page shown](../pictures/choices.png)

**`sections`** is a list of pages, each an icon over a word. Each item's `shows` is the id of a node. The node of the chosen section is shown, and the others are hidden. The program does not need to do anything, but it receives a **change** with the section's value. Use it where there would be more `tabs` than fit.

## Fold

**`fold`** is a line with a small triangle that shows and hides its `content` in place. It sends a **change**, with `1` or `0`, and `open` sets it. Give the window `"fit": true`, and the window grows and shrinks with its contents.

## States and amounts

| Type | What it shows | Its properties |
|---|---|---|
| `lamp` | a state, by its shape and its colour: `on` a green disc, `off` a grey ring, `busy` an amber diamond, `fault` a red triangle | `state`, `size` (32). Put the word in `help` |
| `parts-bar` | several amounts in one bar, with the rest of it white | `parts`, each a `value` and a `colour`, and `max`, the total |

Set `state` and `parts` as the values change.

## Rows and buttons

**`sprite-row`** is a row that begins with a sprite and some text, with its `children` after them. The sprite is the node `ID/sprite`, and the text is `ID/text`.

**`icon-button`** is a button with any `picture` in it, which is 56 square unless it has a `size`. Use a `tool-button` for a sprite, because it can also stay pressed in.

A `card` may have a `"ground": "#FFFFFF"`, and is then filled with that colour. It needs an `id`.

## Where they may be

They may be placed anywhere in a window's `body` or its bars and panes, but not in the rows of a [properties pane](10-properties-panes.md). RISC OS 5's module does not provide them.

## See also

- [Tiles and cards](09-tiles-and-cards.md)
- [The simple controls](02-the-simple-controls.md), for `badge`, `progress` and `colour`

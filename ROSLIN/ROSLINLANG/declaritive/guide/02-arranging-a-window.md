# Arranging a window

Nothing in a Declaritive window is positioned by measurement. Each control is placed in a container, and the container determines how its children are arranged. Containers can be nested.

| Container | Its children are arranged |
|---|---|
| `stack` | one below another |
| `row` | side by side |
| `form` | one below another, with the labels in a separate column |
| `grid` | in columns and rows, in cells they may name |
| `card` | one below another in a box with a title |
| `tabs` | one page at a time |
| `split` | side by side, with a bar between them that the user can drag |

`split` is described in [Bars, panes and splits](03-bars-panes-and-splits.md), and `cards` and `tiles`, which flow to the window's width, are described in [Tiles and cards](../controls/09-tiles-and-cards.md).

## Stacks and rows

`gap` is the space between the children (8 by default), and `padding` is the margin round them.

A `grow` on a child is its share of the spare room along its container. A child without one keeps its own size. A `spacer` is a child that shows nothing and grows, so one at the start of a row pushes the buttons to the right:

```json part
{ "type": "row", "children": [
  { "type": "spacer" },
  { "type": "button", "id": "cancel", "text": "Cancel", "event": "cancel", "cancel": true },
  { "type": "button", "id": "ok", "text": "OK", "event": "ok", "default": true } ] }
```

`align` applies in the other direction, and is `start`, `centre`, `end` or `fill` across the container. A child's `width` and `height` are its minimum size, and `maxWidth` and `maxHeight` are its maximum. Room that a child at its maximum cannot use is shared among the other children that grow. Grids, forms and cards do not yet respect the maximum sizes.

## Forms

A `form` is for a dialogue. Each control has its own `label`, and the form places the labels in one column and the controls in another.

A row in a form may also have a `label`, which is how one label is given several controls:

```json window playback
{ "type": "window", "id": "playback", "title": "Playback", "resizable": false,
  "body": { "type": "form", "children": [
    { "type": "input", "id": "from", "label": "Folder", "chars": 24 },
    { "type": "select", "id": "order", "label": "Order", "value": "Name", "options": ["Name", "Date", "Any"] },
    { "type": "row", "label": "Volume", "children": [
      { "type": "slider", "id": "volume", "value": 40, "grow": 1 },
      { "type": "text", "id": "is", "text": "40%", "width": 80 } ] },
    { "type": "checkbox", "id": "loop", "text": "Start again at the end" } ] } }
```

![A form with a labelled row](../pictures/playback.png)

`"chars": 24` makes a field as wide as 24 characters of the desktop's font. Headings, dividers, containers and tables extend across both columns of a form. `"span": true` makes any other control do the same.

## Rows that line up

Rows in one container may share their columns if each has `"columns": "shared"`. The first cell of every such row is then as wide as the widest first cell, and likewise for each cell along the row. A grid also aligns its contents, but each of these is still a row, which can be hidden or named as a whole.

```json window levels
{ "type": "window", "id": "levels", "title": "Levels", "width": 620,
  "body": { "type": "stack", "children": [
    { "type": "row", "columns": "shared", "children": [
      { "type": "text", "text": "Bass" }, { "type": "slider", "id": "bass", "grow": 1, "value": 30 }, { "type": "text", "text": "30" } ] },
    { "type": "row", "columns": "shared", "children": [
      { "type": "text", "text": "Middle" }, { "type": "slider", "id": "middle", "grow": 1, "value": 55 }, { "type": "text", "text": "55" } ] },
    { "type": "row", "columns": "shared", "children": [
      { "type": "text", "text": "Treble" }, { "type": "slider", "id": "treble", "grow": 1, "value": 100 }, { "type": "text", "text": "100" } ] } ] } }
```

![Three rows with shared columns](../pictures/levels.png)

## Grids, cells and spans

A `grid` has `columns` columns (2 by default), each as wide as its widest cell. Its children fill it in order, along each row. A child may instead name its cell, counted from 1, and may cover more than one:

| Property of a grid's child | Meaning |
|---|---|
| `row`, `column` | its cell. With only a row it takes the first free cell in that row, and with only a column the first free row in that column |
| `rowSpan`, `columnSpan` | how many rows down and columns across it covers (1) |

Children that name a cell are placed first. The others take the free cells in order.

```json window pad
{ "type": "window", "id": "pad", "title": "Keypad", "resizable": false,
  "body": { "type": "grid", "columns": 4, "children": [
    { "type": "input", "id": "shows", "value": "0", "columnSpan": 4 },
    { "type": "button", "id": "k7", "text": "7" }, { "type": "button", "id": "k8", "text": "8" },
    { "type": "button", "id": "k9", "text": "9" }, { "type": "button", "id": "plus", "text": "+" },
    { "type": "button", "id": "k4", "text": "4" }, { "type": "button", "id": "k5", "text": "5" },
    { "type": "button", "id": "k6", "text": "6" }, { "type": "button", "id": "minus", "text": "-" },
    { "type": "button", "id": "k1", "text": "1" }, { "type": "button", "id": "k2", "text": "2" },
    { "type": "button", "id": "k3", "text": "3" },
    { "type": "button", "id": "equals", "text": "=", "row": 4, "column": 4, "rowSpan": 2, "default": true },
    { "type": "button", "id": "k0", "text": "0", "row": 5, "column": 1, "columnSpan": 2 },
    { "type": "button", "id": "point", "text": ".", "row": 5, "column": 3 } ] } }
```

![A keypad made with a grid](../pictures/pad.png)

A button keeps its standard height, so `=` is centred in the two rows it covers. A list, a table and a text area fill the cells they are given.

A grid has as many rows as its children need. In a grid a control's `label` is placed before it within the control's cell, so for labels that line up put a `text` in the preceding cell, or use a form.

Get `cell` of a grid's child returns its position, as `ROW COLUMN ROWSPAN COLUMNSPAN`.

## Tabs

`tabs` shows one page at a time. Each entry of its `tabs` has a `value` (its name), a `text` (its title) and a `content` (its page):

```json part
{ "type": "tabs", "id": "pages", "value": "general", "tabs": [
  { "value": "general", "text": "General", "content": { "type": "form", "children": [
    { "type": "input", "id": "home", "label": "Home page" } ] } },
  { "value": "privacy", "text": "Privacy", "content": { "type": "form", "children": [
    { "type": "checkbox", "id": "cookies", "text": "Keep cookies" } ] } } ] }
```

The window is as large as the largest page needs, so it does not change size as the user moves between pages. A change of page sends a `change` event with the page's name as its value, and Set `value` shows another page.

A window is at least as wide as its tabs, unless they have `"wrap": true`. The tabs that do not fit then wrap onto another row. If the tabs have `wrap` and none of them has a `content`, the result is a strip of tabs with no page below it. Such a strip suits a program that shows one thing in many ways. Its tabs can be changed while the program runs by setting `options`, one to a line.

## Text that wraps

`"wrap": true` on a `text` or `heading` makes it use as many lines as its words need at the width it is given. The controls below it move when the window is made wider or narrower. It requests a width of 300, or its `width`, and is never narrower than its longest word.

```json window notice
{ "type": "window", "id": "notice", "title": "Before you start", "width": 560,
  "body": { "type": "stack", "gap": 16, "children": [
    { "type": "heading", "text": "The disc will be checked first", "wrap": true },
    { "type": "text", "wrap": true, "text": "This takes a few minutes. You can go on using the computer, but files that you change while the disc is checked are left until the next time." },
    { "type": "row", "children": [ { "type": "spacer" }, { "type": "button", "id": "start", "text": "Start", "default": true } ] } ] } }
```

![Text that wraps to the window](../pictures/notice.png)

## The window's own size

A window opens at the size its contents require, or at its `width` and `height` if those are larger.

- A window that can be resized (which it can unless `"resizable"` is `false`) can be made shorter than its contents, and it then scrolls. It keeps its vertical scroll bar even when everything fits, because the size icon is at the bar's foot.
- `"resizable": false` is for a dialogue. The window is the size of its contents and has no bars.
- `"fit": true` is for a window whose contents change while it runs, such as one with a [fold](../controls/11-picture-widgets.md#fold). It has no size icon and is always as tall as its contents.
- `"scrollbar": false` is for a window whose contents scroll themselves, such as a single [tree](../controls/04-the-tree.md) that grows with it. The size icon is then on a horizontal bar at the foot.

## See also

- [Bars, panes and splits](03-bars-panes-and-splits.md)
- [Arranging, in !Glazier](../glazier/03-arranging.md), where a thing is dragged to its place

# The simple controls

Most windows are built from these controls. This chapter describes what each is for and what it reports to the program. Every property is listed in [Types and properties](../reference/02-types-and-properties.md).

## What every node has

| Property | Meaning |
|---|---|
| `id` | its name, for the program, the links and a script |
| `event` | the name of its events. Without one they are named after their kind |
| `help` | what `!Help` shows when the pointer is over it |
| `hidden` | it is not shown and occupies no space |
| `enabled` | `false` shades it, and it ignores clicks |
| `grow`, `align`, `width`, `height`, `maxWidth`, `maxHeight` | how it is [arranged](../guide/02-arranging-a-window.md) |
| `model` | the [model](../guide/05-links-and-models.md#a-model) that it shows |

Set and Get work on all of these while the program runs.

## All of them in one window

```json window simple
{ "type": "window", "id": "simple", "title": "A booking", "resizable": false,
  "body": { "type": "stack", "children": [
    { "type": "heading", "text": "Your visit" },
    { "type": "form", "children": [
      { "type": "input", "id": "who", "label": "Name", "value": "Ada", "chars": 20 },
      { "type": "number-input", "id": "people", "label": "People", "value": 2, "min": 1, "max": 8 },
      { "type": "select", "id": "day", "label": "Day", "value": "Monday", "options": ["Monday", "Tuesday", "Friday"] },
      { "type": "radio-group", "id": "seat", "label": "Seat", "value": "window", "orientation": "horizontal",
        "options": [ { "value": "window", "text": "Window" }, { "value": "aisle", "text": "Aisle" } ] },
      { "type": "slider", "id": "budget", "label": "Budget", "min": 10, "max": 100, "step": 5, "value": 40 },
      { "type": "colour", "id": "colour", "label": "Ribbon", "value": "#2F6B4F" },
      { "type": "checkbox", "id": "gift", "text": "It is a gift", "checked": true },
      { "type": "progress", "id": "full", "label": "Places taken", "value": 70 },
      { "type": "badge", "id": "price", "label": "Price", "text": "24.00" } ] },
    { "type": "divider" },
    { "type": "row", "children": [
      { "type": "link", "id": "terms", "text": "The rules", "href": "rules" }, { "type": "spacer" },
      { "type": "button", "id": "cancel", "text": "Cancel", "cancel": true },
      { "type": "button", "id": "book", "text": "Book", "default": true } ] } ] } }
```

![The simple controls in one window](../pictures/simple.png)

## Words

- `text` displays words, starting a new line at each `\n`. With `"wrap": true` it uses as many lines as it needs.
- `heading` is the same in the heading font.
- `badge` displays words in a box, for a value that the program shows and the user does not change.
- `link` is blue words that can be clicked. It sends a **click**, with its `href` as the value. The program decides what the link opens.

## Buttons and choices

- `button` sends **click**. Return presses the `default` button and Escape the `cancel` button.
- `checkbox` sends **change**, with `1` or `0`. Its property is `checked`.
- `radio-group` is a whole set of radio buttons, so its `value` is always one of its `options`. `orientation` may be `horizontal`.
- `select` is the choice shown in a box, with a menu button beside it. It is better than radio buttons when there are more than four or five options.

The `options` are strings, or objects with a `value` for the program and a `text` for the user. While the program runs they are set as text, one to a line, in the form `value=text`.

## Fields

- `input` is a writable field. Pressing Return in it sends a **submit**. With `"live": true` it also sends a **change** as each character is typed, which suits a field that filters a list. `chars` is its width in characters, `maxLength` is the most it will accept, and `password` shows dashes.
- `number-input` accepts only a number, and has arrows that raise and lower it by its `step`. A number typed beyond its `min` or `max` is brought back to that limit when the user leaves the field.

An `input` with `"more": true` has a `...` button at its right. A click on that button sends a **click** with the value `more`, and the program opens whatever is used to choose the field's value.

When the window has a default button, Return presses that button.

## Amounts and colours

- `slider` is dragged to a number from `min` to `max` (0 to 100). It sends **change** as it moves.
- `progress` is the same bar, set by the program. The user cannot change it.
- `colour` is a swatch with the colour's value. A click on it opens the ColourPicker, and the choice is sent as a **change** with the value as `#RRGGBB`.

## See also

- [Lists and tables](03-lists-and-tables.md)
- [Picture widgets](11-picture-widgets.md), for swatches, lamps and the rest

# Windows on ROSLIN

A Smalltalk program's windows are [AppSpec](../library/09-appspec.md) windows. In `!Smalltalk`, AppSpec's realizer is `DeclRealizer`, which converts each spec into a Declaritive window spec, sends it to the front end, and converts Declaritive's events back into the window's events. Declaritive lays out the controls, so they look and behave like those of other ROSLIN applications. This chapter describes what each AppSpec node becomes, how events arrive, and how to draw in a pane.

## A complete program

The `Tally` example in `!Smalltalk.Examples` is a window with a count and two buttons.

```smalltalk
"Tally -- a Wimp application.  Run in: Wimp"
Object subclass: Tally [
    Tally class >> start [
        | n tool |
        n := 0.
        tool := AppToolWindow register: #tally title: 'Tally' width: 320 height: 140
            render: [ AppSpec window: 'Tally ' , n printString id: #tally
                        body: (AppSpec stack: {
                            AppSpec heading: 'Count: ' , n printString id: #count.
                            AppSpec row: {
                                AppSpec button: 'Add one' event: #add id: #add.
                                AppSpec button: 'Start again' event: #clear id: #clear } id: #buttons } id: #body) ]
            handler: [ :ev :v |
                ev == #add ifTrue: [ n := n + 1. tool rerender ].
                ev == #clear ifTrue: [ n := 0. tool rerender ] ].
        tool open
    ]
]
```

Double-click it in a filer window of `!Smalltalk.Examples`. The task is named `Tally`. It has no icon on the icon bar, and it ends when its window is closed.

## What each node becomes

Sizes in AppSpec are in pixels, but Declaritive's are in OS units. On ROSLIN a pixel is 2 OS units, so `DeclRealizer` doubles every width and height.

| AppSpec node | Declaritive node | Properties sent |
|---|---|---|
| window | `window` | `id`, `title`, `width`, `height`, `padding` 8, `menu`, `body` |
| stack, row, grid, card, cards, tile | the same type | `children`; a grid's `columns` (2 by default); a card's `title`; a cards node's `tileWidth`; a tile's `title`, `text`, `sprite`, `checked` |
| text, heading, button, badge | the same type | `text`, `event` |
| divider | `divider` | none |
| input | `input` | `value`, `live` |
| textarea | `textarea` | `value`, `rows` (4 by default) |
| checkbox | `checkbox` | `text` (the label), `checked` |
| slider | `slider` | `value`, `min` (0), `max` (100) |
| select | `select` | `options`, `value` |
| listBox | `list-box` | `options`, `value`, `rows` (8 by default) |
| table | `table` | `columns` (keyed `c1`, `c2` and so on), `rows`, `visibleRows` |
| progress | `progress` | `value` (0), `max` (100) |
| textGrid, indexedPane, rgbaPane | `surface` | `width`, `height` (320 by 180 pixels by default), `grow`, and `bind`, which names the session and the slot |
| foreignView | none | none |

Every node also sends `id`, and `grow` from its `weight` or `grow` property, `enabled` when it is false, and `width` and `height` when they are set. An input, slider, select or list box with a label becomes a row containing a text node and the control, because Declaritive's controls have no labels.

When the render block answers a tree of the same shape, `DeclRealizer` sends `decl set` for each property that changed: `text`, `checked`, `title`, `value`, `rows`, `options` and `enabled`. When the shape changes, it rebuilds the window's body and menu in place.

## Events

The handler block receives an event symbol and a value. The event is the node's `event` property, or for a menu item its id.

| What the user does | Event | Value |
|---|---|---|
| Clicks a button | the button's event | `nil` |
| Changes a text field | its event | the text |
| Clicks a checkbox | its event | true or false |
| Moves a slider | its event | the number |
| Chooses from a select or list box | its event | the option's value |
| Double-clicks in a list box | its event with `Open` added, such as `#pickOpen` | the option's value |
| Chooses a row of a table | its event | the row's number, from 1 |
| Chooses a menu item | the item's id as a symbol | `nil` |
| Clicks the close icon | none: the window closes, or its `onClose:` block runs | |
| Acts in a pane | the pane's event, its id by default | an array, described below |

A menu item is `#('id' 'Text')`, `'-'` for a separator, `{ 'id'. 'Text'. subItems }` for a submenu, or `{ 'id'. 'Text'. #dialog. windowId }` to open a Save box as the item's submenu.

## Panes

A pane node (`rgbaPane:width:height:`, `indexedPane:width:height:` or `textGrid:columns:rows:`) becomes a Declaritive surface bound to one of the engine's 16 pixel slots. The program draws into the slot with the `Box` primitives, 32 bits to a pixel, and then tells the broker which rectangle changed. Coordinates are pixels from the pane's top left. Colours are `16rRRGGBB`.

The pane's events are passed to the handler with an array `{ kind. x. y. number. data }`:

| Kind | When | The other elements |
|---|---|---|
| `#page` | The slot is bound, or bound again at a new size | x and y are the new width and height |
| `#press`, `#release`, `#drag`, `#move`, `#double` | The pointer | x and y are the position; number is Declaritive's button value |
| `#wheel` | The scroll wheel | number is the amount |
| `#key` | A key is pressed with the pane focused | number is the key code |
| `#paste` | Text is pasted | data is the text |
| `#drop` | A file is dropped | data is its Linux path |

Draw when `#page` arrives, because only then is the slot bound and its size known, and draw again after any change. `tool paneHandle: #id` answers the pane's slot number.

```smalltalk
Object subclass: Dots [
    Dots class >> start [
        | tool slot w h |
        tool := AppToolWindow register: #dots title: 'Dots' width: 400 height: 300
            render: [ AppSpec window: 'Dots' id: #dots body: (AppSpec rgbaPane: #canvas width: 400 height: 300) ]
            handler: [ :ev :v |
                ev == #canvas ifTrue: [
                    slot := tool paneHandle: #canvas.
                    (v at: 1) == #page ifTrue: [
                        w := v at: 2. h := v at: 3.
                        Box slot: slot fillX: 0 y: 0 w: w h: h rgb: 16rFFFFFF.
                        Box pen: 16 rgb: 16r000000 back: -1.
                        Box slot: slot text: 'Click to draw' x: 8 y: 8.
                        Box slot: slot damageX0: 0 y0: 0 x1: w y1: h ].
                    (v at: 1) == #press ifTrue: [
                        Box slot: slot fillX: (v at: 2) - 3 y: (v at: 3) - 3 w: 7 h: 7 rgb: 16rCC0000.
                        Box slot: slot damageX0: (v at: 2) - 3 y0: (v at: 3) - 3 x1: (v at: 2) + 4 y1: (v at: 3) + 4 ] ] ].
        tool open
    ]
]
```

The drawing primitives are listed below, and [the Box class](01-engine-and-front-end.md#box) describes each one.

| Message | Draws |
|---|---|
| `Box slot: k fillX: x y: y w: w h: h rgb: c` | A filled rectangle |
| `Box pen: size rgb: c back: b` | Nothing: sets the font size in pixels, the colour, and the background (-1 for none) for text |
| `Box slot: k text: aString x: x y: y` | Text in the engine's monospaced font, with its line's top at y. Answers the advance |
| `Box slot: k scrollX: x y: y w: w h: h by: dy` | Moves a band of the slot up or down |
| `Box slot: k blitX: x y: y w: w h: h bytes: aByteArray` | A picture of 4 bytes to a pixel, blue, green, red and alpha, top row first |
| `Box slot: k damageX0: x0 y0: y0 x1: x1 y1: y1` | Nothing: reports that the rectangle changed, so that it is painted |
| `Box fontSize: size metric: n` | Nothing: answers the font's character width (0), line height (1) or ascent (2) |
| `Box widthOf: aString size: size` | Nothing: answers the text's width |

`AppPixels` and `AppRender` are not connected to slots in `!Smalltalk`, so use the `Box` messages instead.

## Save boxes

A menu item `{ 'save'. 'Save as'. #dialog. saveBox id }` opens a Declaritive Save box. `BoxSaveBox id: anId name: 'Leafname' for: anOwner` creates one. When the user saves, it writes `anOwner text` to the chosen file, of type &FFF, and informs the front end. The Workspace uses one.

## The realizer classes

### DeclRealizer

- Superclass: `Object`.
- Instance variables: `window`, `handle`, `open`, `panes`.
- Defined in: `00_shells.mst`, `02_realizer.mst`.

This is the realizer of every AppSpec window in `!Smalltalk`. `AppToolWindow realizerClass: DeclRealizer` is set when the IDE or a program starts.

Class side of `DeclRealizer`: `newFor:`.

Instance side of `DeclRealizer`: `apply:to:node:`, `applyNodeProps:to:`, `applyWindowProps:`, `clientWidth`, `columnsJson:`, `createFor:`, `declType:`, `destroyControls`, `find:in:`, `handle`, `handle:`, `hide`, `isOpen`, `layoutFinished:`, `menuJson:`, `metrics`, `nodeJson:`, `nodeWithId:`, `open`, `optionOf:named:`, `optionsJson:`, `paneEvent:value:`, `paneFor:`, `paneHandleFor:`, `realizeTree:`, `rebuildTree:`, `rowsJson:`, `rowsJsonOf:`, `set:prop:to:`, `setWindow:`, `takePanesIn:`, `teardown`, `tick`, `valueOf:from:`, `valueString:`, `window`, `windowJson:`.

### BoxPane

- Superclass: `Object`.
- Instance variables: `realizer`, `id`, `slot`, `width`, `height`.
- Defined in: `00_shells.mst`, `02_realizer.mst`.

One pane of a window, with its slot and size. It converts the surface's Declaritive events into the pane events above.

Instance side of `BoxPane`: `event:value:number:x:y:`, `height`, `id`, `page:height:`, `paste:`, `realizer`, `setRealizer:id:slot:`, `slot`, `width`.

### BoxSaveBox

- Superclass: `Object`.
- Instance variables: `handle`, `id`, `owner`.
- Defined in: `00_shells.mst`, `04_tools.mst`, `06_roslin.mst`.

A Declaritive Save box that writes its owner's text.

Class side of `BoxSaveBox`: `id:name:for:`.

Instance side of `BoxSaveBox`: `handle`, `handle:`, `id`, `setId:name:owner:`.

### BoxJson

- Superclass: `Object`.
- Defined in: `00_shells.mst`, `02_realizer.mst`.

Writes Smalltalk values as JSON for Declaritive: strings, numbers, Booleans, `nil`, arrays and `BoxJsonObject`s.

Class side of `BoxJson`: `asString:`, `string:on:`, `write:on:`.

### BoxJsonObject

- Superclass: `Object`.
- Instance variables: `keys`, `values`.
- Defined in: `00_shells.mst`, `02_realizer.mst`.

A JSON object whose keys keep the order they were set in.

Class side of `BoxJsonObject`: `new`.

Instance side of `BoxJsonObject`: `at:put:`, `setUp`, `writeOn:`.

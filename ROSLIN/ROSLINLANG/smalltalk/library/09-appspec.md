# AppSpec: windows as data

AppSpec is the world's way of describing a window. A program does not create controls and change them one by one. Instead it supplies a render block that answers a tree of nodes, the spec, for the window as it should look, and a handler block that changes the program's state when something happens. After each change, the program asks the window to render again. AppSpec then compares the new tree with the previous one and sends only the differences to the screen. The part that displays a spec on the screen is called a realizer. In `!Smalltalk` it is `DeclRealizer`, which turns the spec into a [Declaritive](../glossary.md#d) window (see [windows on ROSLIN](../riscos/02-windows.md)).

```mermaid
sequenceDiagram
    participant P as Program
    participant W as AppToolWindow
    participant R as DeclRealizer
    participant D as Declaritive
    P->>W: register with render and handler blocks
    P->>W: open
    W->>R: the whole spec
    R->>D: decl create JSON
    D->>R: decl-event, a click
    R->>W: dispatch event and value
    W->>P: handler block
    P->>W: rerender
    W->>R: only the changed properties
    R->>D: decl set
```

## A window in a program

```smalltalk
Object subclass: Greeter [
    Greeter class >> start [
        | name tool |
        name := ''.
        tool := AppToolWindow register: #greeter title: 'Greeter' width: 320 height: 140
            render: [ AppSpec window: 'Greeter' id: #greeter
                body: (AppSpec stack: {
                    AppSpec input: 'Name' value: name event: #name id: #name.
                    AppSpec heading: (name isEmpty ifTrue: [ 'Type a name' ] ifFalse: [ 'Hello, ' , name ]) id: #hello } id: #body) ]
            handler: [ :ev :v |
                ev == #name ifTrue: [ name := v. tool rerender ] ].
        tool open
    ]
]
```

The render block builds the tree from the program's variables. The handler receives the event symbol of the node that the user changed and its new value, which here is the text typed into the field. `tool rerender` runs the render block again, and only the heading's text is sent to the screen.

## Nodes

Every node has a type, an id and properties. The id names the node to the differ, so give each node an id that stays the same from one render to the next. A node without one is given an id derived from its position in the tree.

| Node | Made by | Event value |
|---|---|---|
| window | `window:id:body:` | the menu item's id, as the event, with `nil` |
| stack | `stack:id:` | none |
| row | `row:id:`, `row:weights:id:` | none |
| grid | `grid:columns:id:` | none |
| card | `card:children:id:` | none |
| cards | `cards:tileWidth:id:` | none |
| tile | `tile:text:sprite:event:children:id:` | the value Declaritive reports for the tile |
| divider | `divider:` | none |
| text | `text:id:` | none |
| heading | `heading:id:` | none |
| badge | `badge:id:` | none |
| button | `button:event:id:` | `nil` |
| input | `input:value:event:id:` | the text |
| textarea | `textarea:rows:id:` | none |
| checkbox | `checkbox:checked:event:id:` | true or false |
| slider | `slider:value:min:max:event:id:` | the number |
| select | `select:value:options:event:id:` | the chosen option's value |
| listBox | `listBox:value:options:event:id:` | the chosen option's value; a double-click sends the event with `Open` added |
| table | `table:rows:event:id:` | the chosen row's number, from 1 |
| progress | `progress:max:id:` | none |
| textGrid, indexedPane, rgbaPane | `textGrid:columns:rows:`, `indexedPane:width:height:`, `rgbaPane:width:height:` | an array describing the pointer, key, drop or new size (see [panes](../riscos/02-windows.md#panes)) |
| foreignView | `foreignView:width:height:` | none |

An option of a select or list box is a value, an `Association` of value and text, or a two-element array of value and text.

A window node can have a menu. To set one, send it `at: #menu put:` with an array of items. Each item is `'-'` for a separator, `#('id' 'Text')`, `{ 'id'. 'Text'. subItems }`, or `{ 'id'. 'Text'. #dialog. windowId }` for a Save box. Choosing an item dispatches its id as a symbol.

```smalltalk
(AppSpec window: 'Notes' id: #notes body: (AppSpec textarea: text rows: 10 id: #text))
    at: #menu put: #(#('clear' 'Clear') '-' #('quit' 'Quit'));
    yourself
```

## AppSpec

### AppSpec

- Superclass: `Object`.
- Defined in: `87_appspec.mst`, `02_realizer.mst`.

`AppSpec`'s class side builds nodes, checks a tree, and compares two trees. The world's file `87_appspec.mst` defines the core, and the BOX layer's `02_realizer.mst` adds the table, text area, progress bar, badge, cards and tile nodes that Declaritive provides.

#### window:id:body:

```smalltalk
AppSpec window: aTitle id: anId body: aNode
```

Answers the root of a spec: a window with a title and one child, usually a stack.

#### stack:id:

```smalltalk
AppSpec stack: { node. node. ... } id: anId
AppSpec row: { node. node. ... } id: anId
AppSpec grid: { node. ... } columns: n id: anId
```

Lay out children one under another, side by side, or in a grid of n columns filled row by row. Write the children as a brace array.

#### button:event:id:

```smalltalk
AppSpec button: aLabel event: aSymbol id: anId
```

Answers a button. A click calls the handler with the event symbol and `nil`.

#### input:value:event:id:

```smalltalk
AppSpec input: aLabel value: aString event: aSymbol id: anId
```

Answers a one-line text field with a label before it. When the user changes the text, the handler receives the event and the text.

#### select:value:options:event:id:

```smalltalk
AppSpec select: aLabel value: currentValue options: anArray event: aSymbol id: anId
AppSpec listBox: aLabel value: currentValue options: anArray event: aSymbol id: anId
```

Answer a pop-up menu, or a list, of options. The handler receives the chosen option's value.

```smalltalk
AppSpec select: 'Size' value: size options: { #s -> 'Small'. #m -> 'Medium'. #l -> 'Large' }
    event: #size id: #size
```

#### rgbaPane:width:height:

```smalltalk
AppSpec rgbaPane: anId width: w height: h
```

Answers a pane that the program draws in, w by h pixels. In `!Smalltalk` it is a Declaritive surface bound to a slot of the engine's pixel buffer, and [panes](../riscos/02-windows.md#panes) describes how to draw in it.

Class side of `AppSpec`:

| Message | What it does |
|---|---|
| `asJson: aNode` | Answers the spec tree as JSON text. |
| `badge: aString id: anId` | Answers a badge node: a short piece of text in a coloured box. |
| `button: aTitle event: anEvent id: anId` | Answers a button node. A click dispatches its event with the value `nil`. |
| `card: aTitle children: children id: anId` | Answers a card node: a titled panel that holds the children. |
| `cards: tiles tileWidth: w id: anId` | Answers a cards node: tiles that flow into as many columns of at least the given width as fit. |
| `checkbox: aLabel checked: aBool event: anEvent id: anId` | Answers a checkbox node. A click dispatches its event with true or false. |
| `choiceTypes` | Answers `#(#select #listBox)`, the node types that offer a choice of options. |
| `containerTypes` | Answers the node types that hold children: `#window #stack #row #grid #card #cards #tile`. |
| `diff: old against: new` | Answers the operations that turn the old tree into the new one: property patches where only properties changed, otherwise a rebuild. |
| `divider: anId` | Answers a divider node: a line between other nodes. |
| `eventFor: anId` | Answers the event a pane dispatches when it has none of its own, which is its id as a symbol. |
| `foreignView: anId width: w height: h` | Answers a foreign view node, a space that the platform fills. DeclRealizer leaves it empty. |
| `grid: children columns: n id: anId` | Answers a grid node with the given number of columns, which the children fill row by row. |
| `heading: aString id: anId` | Answers a heading node. |
| `indexedPane: anId width: w height: h` | Answers a pane of palette-indexed pixels. On ROSLIN it is a Declaritive surface bound to a slot. |
| `indexOfValue: aValue in: opts` | Answers the 0-based index of the value among the options, or -1. |
| `input: aLabel value: aValue event: anEvent id: anId` | Answers a one-line text field. Its event dispatches the text. |
| `isContainer: aType` | Answers true when the node type holds children. |
| `isScalar: v` | Answers true for `nil`, Booleans, numbers, characters, strings and symbols. |
| `knownTypes` | Answers every node type this realizer accepts. |
| `listBox: aLabel value: aValue options: opts event: anEvent id: anId` | Answers a list box node: a select that shows its options as a list. A double-click dispatches its event with `Open` added to the end of its name. |
| `node: aType id: anId` | Answers a new node of the type with the id. |
| `normalize: aNode` | Gives every node without an id one derived from its path in the tree, and answers the tree. |
| `optionText: opt` | Answers the text shown for an option: an association's value, a pair's second element, or the option itself. |
| `optionValue: opt` | Answers the value of an option: an association's key, a pair's first element, or the option itself. |
| `paneTypes` | Answers `#(#textGrid #indexedPane #rgbaPane)`, the node types drawn by the program. |
| `progress: v max: hi id: anId` | Answers a progress bar node with a value and a maximum. |
| `rgbaPane: anId width: w height: h` | Answers a pane of RGB pixels. On ROSLIN it is a Declaritive surface bound to a slot. |
| `row: children id: anId` | Answers a row node: its children side by side. |
| `row: children weights: someWeights id: anId` | Answers a row whose children take shares of the width in proportion to the weights. |
| `select: aLabel value: aValue options: opts event: anEvent id: anId` | Answers a pop-up menu of options. Its event dispatches the chosen option's value. |
| `slider: aLabel value: v min: lo max: hi event: anEvent id: anId` | Answers a slider node with a value, a minimum and a maximum. Its event dispatches the number. |
| `stack: children id: anId` | Answers a stack node: its children one under another. |
| `table: columns rows: rows event: anEvent id: anId` | Answers a table node. The columns are titles, or pairs of key and title, and the rows are arrays of cells. Its event dispatches the chosen row's number, from 1. |
| `text: aString id: anId` | Answers a text node. |
| `textarea: aString rows: n id: anId` | Answers a text area of the given number of rows, wrapped and scrolling. |
| `textGrid: anId columns: cols rows: rows` | Answers a pane of character cells with the given columns and rows. |
| `tile: aTitle text: aString sprite: aSprite event: anEvent children: children id: anId` | Answers a tile node: a title, text, a sprite name and children. Its event dispatches when it is clicked. |
| `validate: aNode` | Answers `nil` when the tree is a well-formed spec, otherwise a text describing what is wrong. |
| `value: a same: b` | Answers true when two property values are equal for the differ. |
| `window: aTitle id: anId body: aNode` | Answers the root node: a window with a title, an id and one body node. |

Internal methods, used by the class itself: `allNamed:`, `changedProps:against:`, `childOps:against:parent:`, `diffChildrenOf:against:into:`, `diffNode:against:into:`, `idsOf:`, `stamp:path:`, `structuredPatchable:key:`, `validateNode:path:`, `writeNode:on:`, `writeString:on:`, `writeValue:on:`.

### AppNode

- Superclass: `Object`.
- Instance variables: `type`, `id`, `props`, `children`.
- Defined in: `87_appspec.mst`.

This is one node of a spec. Properties are kept in the order in which they were set, and setting a property to `nil` removes it.

Class side of `AppNode`:

| Message | What it does |
|---|---|
| `isScalar: v` | Answers true for a value the differ can compare directly. |
| `sameValue: a as: b` | Answers true when two property values are the same for the differ. |
| `type: aType id: anId` | Answers a new node of the type with the id. |

Instance side of `AppNode`:

| Message | What it does |
|---|---|
| `add: aChild` | Adds a child node, unless it is `nil`, and answers the receiver. |
| `addAll: aCollection` | Adds each node of the collection. |
| `at: aKey` | Answers the property's value, or `nil`. |
| `at: aKey put: aValue` | Sets a property. A `nil` value removes it. |
| `body` | Answers a window's one child. |
| `children` | Answers the child nodes. |
| `id` | Answers the id, a string. |
| `id: anId` | Sets the id. |
| `idOrEmpty` | Answers the id, or an empty string. |
| `includesKey: aKey` | Answers true when the property is set. |
| `printOn: aStream` | Writes the node's type and id. |
| `props` | Answers the properties, as associations in the order they were set. |
| `type` | Answers the node type, a symbol. |

Internal methods, used by the class itself: `propsMatch:`, `sameNodeAs:`, `setType:id:`.

## Windows

### AppToolWindow

- Superclass: `Object`.
- Instance variables: `id`, `title`, `width`, `height`, `renderBlock`, `handlerBlock`, `paintBlock`, `realizer`, `lastSpec`, `damage`, `closeBlock`, `tickBlock`, `tickPeriod`, `tickDue`.
- Class variables: `Windows`, `Order`, `EventDepth`, `RerenderPending`, `Suppress`, `PatchCount`, `RebuildCount`, `RealizerClass`, `Reports`, `RegisterHook`.
- Defined in: `89_apptoolwin.mst`, `02_realizer.mst`, `04_tools.mst`.

An `AppToolWindow` is one window. It holds its id, title, size, render block, handler block and optional paint block, with the spec it last showed. The class side keeps every registered window by id.

#### register:title:width:height:render:handler:

```smalltalk
AppToolWindow register: anId title: aTitle width: w height: h
    render: [ ... a spec ... ]
    handler: [ :event :value | ... ]
```

Registers a window and answers it, not yet open. The size is in pixels. The render block answers the spec, and the handler block takes the event symbol and the value.

#### open

```smalltalk
aToolWindow open
```

Builds the window from the render block the first time, then shows it.

#### rerender

```smalltalk
aToolWindow rerender
```

Runs the render block again and sends only the changes to the screen. These are a property patch for each node whose properties differ, or a rebuild of the window body when the tree's shape changed. A rerender requested inside the handler is performed once, after the handler returns.

#### onTickEvery:do:

```smalltalk
aToolWindow onTick: aBlock
aToolWindow onTickEvery: milliseconds do: aBlock
```

Asks for the block to run regularly while the window is open, either every 250 milliseconds or every n. The engine runs ticks when it has no other line to handle, so a tick is never more frequent than about every 200 milliseconds in the IDE's loop.

```smalltalk
tool onTickEvery: 1000 do: [ seconds := seconds + 1. tool rerender ]
```

#### onClose:

```smalltalk
aToolWindow onClose: aBlock
```

Sets a block to run when the user clicks the close icon, instead of closing the window. Without one, the window closes. A program run by `*Smalltalk` ends when none of its windows is open.

Class side of `AppToolWindow`:

| Message | What it does |
|---|---|
| `clearReports` | Forgets the reported failures. |
| `closeAll` | Tears down every registered window. |
| `named: anId` | Answers the window registered with the id, or `nil`. |
| `open: anId` | Opens the window registered with the id. |
| `patchCount` | Answers how many property patches have been applied. |
| `realizerClass` | Answers the class that realizes windows: `DeclRealizer` in `!Smalltalk`. |
| `realizerClass: aClass` | Sets the class that realizes windows. |
| `rebuildCount` | Answers how many times a window has been rebuilt. |
| `register: anId title: aTitle width: w height: h render: renderBlock handler: handlerBlock` | Registers a window: an id, a title, a size in pixels, a block that answers the spec, and a two-argument block for events. Answers the window, not yet open. |
| `register: anId title: aTitle width: w height: h render: renderBlock handler: handlerBlock paint: paintBlock` | As above, with a block that paints the window's panes. |
| `report: aString` | Records a tool's failure and shows it in the Transcript as `Error: ` and the text. |
| `reports` | Answers the recorded failures. |
| `reset` | Forgets every registered window. |
| `tickAll` | Ticks every open window that asked for ticks. |
| `unregister: anId` | Tears down the window with the id and forgets it. |
| `windows` | Answers the dictionary of registered windows. |

Internal methods, used by the class itself: `countPatch`, `countRebuild`, `enterEvent`, `eventDepth`, `leaveEvent`, `onRegister:`, `order`, `rerenderPending`, `rerenderPending:`, `resetCounts`, `suppress:`, `suppressing`, `union:with:`.

Instance side of `AppToolWindow`:

| Message | What it does |
|---|---|
| `closeRequested` | Runs the close block if one is set; otherwise hides the window. |
| `currentSpec` | Answers the spec the render block answers now, normalised. |
| `dispatch: event value: aValue` | Calls the handler block with an event and a value, then rerenders once if the handler requested it. |
| `height` | Answers the height in pixels. |
| `id` | Answers the id. |
| `invalidateAllPanes` | Marks every pane as needing to be painted again. |
| `invalidatePane: anId` | Marks the whole pane as needing to be painted again. |
| `invalidatePane: anId rect: r` | Marks a rectangle `{x. y. w. h}` of the pane as needing to be painted again. |
| `isOpen` | Answers true when the window is open. |
| `lastSpec` | Answers the spec the window shows. |
| `onClose: aBlock` | Sets a block to run instead of hiding the window when the window's close icon is clicked. |
| `onTick: aBlock` | Asks for the block to run every 250 milliseconds while the window is open. |
| `onTickEvery: ms do: aBlock` | Asks for the block to run every n milliseconds while the window is open. |
| `open` | Opens the window, building it from the render block the first time. |
| `paintBlock` | Answers the paint block. |
| `paintDirty` | Calls the paint block for each pane with damage. |
| `paneHandle: anId` | Answers the handle of a pane by its id. In `!Smalltalk` it is the pane's slot, or -1. |
| `paneHwnd: anId` | Answers `paneHandle:`. |
| `realizer` | Answers the window's realizer, created on first use. |
| `rerender` | Asks the render block for the spec again and sends only what changed. |
| `teardown` | Destroys the window's controls and forgets its spec. |
| `tickPeriod` | Answers the tick period in milliseconds, which is 250 by default. |
| `title` | Answers the title. |
| `title: aString` | Sets the title. |
| `wantsTick` | Answers true when the window has a tick block. |
| `width` | Answers the width in pixels. |

Internal methods, used by the class itself: `apply:spec:`, `applyWindowProps:`, `damageFor:`, `panesIn:do:`, `realize`, `realizeSpec:`, `setId:title:width:height:render:handler:paint:`, `tick`.

## The other AppSpec classes

The world also contains the rest of AppSpec, which the Mac and Windows realizers use. `!Smalltalk` loads them, and they work, but `DeclRealizer` does not use the layout or the pixel planes.

### AppSpecLayout

- Superclass: `Object`.
- Defined in: `88_appspec_layout.mst`.

Lays out a spec in pixels, from a font's character width and line height. Declaritive performs its own layout, so on ROSLIN it is used only by a program that needs the numbers.

Class side of `AppSpecLayout`:

| Message | What it does |
|---|---|
| `layout: aNode width: maxW metrics: m` | Answers the placements of every node of a window laid out in the width. DeclRealizer does not use it. |
| `measure: aNode width: maxW metrics: m` | Answers the size of a node laid out in the width. |
| `metricsCharWidth: cw lineHeight: lh` | Answers the metrics array for a font of the given character width and line height. |

Internal methods, used by the class itself: `cardGap`, `cardPadding`, `cardTitleHeight`, `charWidthIn:`, `clamp:lo:hi:`, `defaultGap`, `dividerHeight`, `gapOf:default:`, `labelGap`, `labelHeightOf:in:`, `lineHeightIn:`, `measureContainer:width:metrics:`, `measureControl:width:metrics:`, `padOf:`, `place:x:y:width:metrics:into:`, `rootPadding`, `rowMinWidth`, `shrink:to:`, `textWidth:in:`, `walk:x:y:width:metrics:into:`, `walkCard:x:y:width:metrics:into:`, `walkGrid:x:y:width:metrics:into:`, `walkRow:x:y:width:metrics:into:`, `walkStack:x:y:width:metrics:into:`, `weightOf:`.

### AppSurface

- Superclass: `Object`.
- Instance variables: `handle`, `width`, `height`, `plane`, `presenter`.
- Defined in: `88a_apppixels.mst`.

A pixel plane for a pane, kept between paints. `DeclRealizer` does not create surfaces, because a pane on ROSLIN is drawn with the `Box` slot primitives instead.

Class side of `AppSurface`:

| Message | What it does |
|---|---|
| `handle: h width: w height: hh present: aBlock` | Answers a surface with a handle, a size and a block that shows it. |

Instance side of `AppSurface`:

| Message | What it does |
|---|---|
| `handle` | Answers the handle. |
| `height` | Answers the height in pixels. |
| `plane` | Answers the `ByteArray` of BGRA pixels. |
| `present` | Evaluates the present block with the surface. |
| `resizeTo: w height: hh` | Creates a new plane when the size changes. |
| `width` | Answers the width in pixels. |

Internal methods, used by the class itself: `setHandle:width:height:present:`.

### AppSurfaces

- Superclass: `Object`.
- Class variables: `Surfaces`, `NextHandle`.
- Defined in: `88a_apppixels.mst`.

The map from handles to surfaces.

Class side of `AppSurfaces`:

| Message | What it does |
|---|---|
| `all` | Answers the dictionary from handle to surface. |
| `at: handle` | Answers the surface with the handle, or `nil`. |
| `register: w height: h present: aBlock` | Creates and registers a surface and answers its handle. |
| `remove: handle` | Forgets the surface with the handle. |
| `reset` | Forgets every surface. |

Internal methods, used by the class itself: `nextHandle`.

### AppPixels

- Superclass: `Object`.
- Defined in: `88a_apppixels.mst`.

Reads and writes pixels of a surface's plane.

Class side of `AppPixels`:

| Message | What it does |
|---|---|
| `at: plane x: x y: y stride: stride` | Answers the 32-bit pixel at a point of a plane. |
| `at: plane x: x y: y stride: stride put: word` | Stores a 32-bit pixel at a point of a plane. A point outside it is ignored. |
| `bgraR: r g: g b: b` | Answers a pixel word from red, green and blue, with full alpha. |
| `planeFor: handle width: w height: h` | Answers the plane of the surface with the handle, at the requested size, or `nil`. |
| `strideFor: handle` | Answers the bytes in a row of the surface's plane. |

### AppRender

- Superclass: `Object`.
- Defined in: `88a_apppixels.mst`.

Shows a surface and answers its size.

Class side of `AppRender`:

| Message | What it does |
|---|---|
| `attach: handle points: pts dpi: dpi` | Answers true when a surface has the handle. |
| `cellWidthFor: handle` | Answers 8 for a known surface, else 0. |
| `heightFor: handle` | Answers the surface's height, or 0. |
| `present: handle` | Shows the surface with the handle. |
| `widthFor: handle` | Answers the surface's width, or 0. |

### AppNullRealizer

- Superclass: `Object`.
- Instance variables: `window`, `open`, `placements`, `patches`, `windowPatches`, `panes`.
- Defined in: `89_apptoolwin.mst`.

A realizer that draws nothing and records what it was asked to do. It is the default in a world with no display, and tests use it.

Class side of `AppNullRealizer`:

| Message | What it does |
|---|---|
| `newFor: aWindow` | Answers a realizer for the window that draws nothing and records what it was asked to do. |

Instance side of `AppNullRealizer`:

| Message | What it does |
|---|---|
| `patches` | Answers the property patches it was asked to apply. |
| `placedIds` | Answers the ids of the nodes it placed. |
| `placements` | Answers the placements it was given. |
| `windowPatches` | Answers the window property patches it was asked to apply. |

Internal methods, used by the class itself: `applyNodeProps:to:`, `applyWindowProps:`, `clientWidth`, `createFor:`, `destroyControls`, `hide`, `isOpen`, `layoutFinished:`, `metrics`, `open`, `paneHandleFor:`, `placementFor:kind:`, `setWindow:`, `teardown`, `tick`.

### AppHost

- Superclass: `Object`.
- Class variables: `Backend`, `Resolved`.
- Defined in: `90a_apphost.mst`.

The services a tool may need beyond drawing: keeping a class, reading a method's source, finding implementors. They are passed to a backend class found by name. `!Smalltalk` has none, so each answers `nil`.

Class side of `AppHost`:

| Message | What it does |
|---|---|
| `backend` | Answers the class that supplies the host services, or `nil`. `!Smalltalk` has none. |
| `backend: aClass` | Sets the backend class. |
| `hasBackend` | Answers true when there is a backend. |
| `implementorsOf: aSelector` | Answers the backend's list of implementors, or `nil`. |
| `methodSourceFor: aClassName side: aSide selector: aSelector` | Answers a method's source from the backend, or `nil`. |
| `persistClass: source` | Asks the backend to compile and keep a class's source, or answers `nil` without one. |
| `resetBackend` | Forgets the backend. |

### AppShell

- Superclass: `Object`.
- Class variables: `Dpi`.
- Defined in: `90a_apphost.mst`.

The shell services: the clipboard and starting a demo, through the same backend as `AppHost`.

Class side of `AppShell`:

| Message | What it does |
|---|---|
| `backend` | Answers `AppHost backend`. |
| `clipboardText: aString` | Copies the text to the clipboard through the backend. |
| `editorMetricsDpi` | Answers the editor's DPI, which is 96 unless set. |
| `editorMetricsDpi: n` | Sets the editor's DPI. |
| `launchDemo: aDoit named: aName` | Asks the backend to run the source as a demo. |

Internal methods, used by the class itself: `fieldsOf:`, `linesOf:`, `splitFindReply:`.

### WinSpec

`WinSpec` and the seven classes after it are in MACVM's world on macOS only. `!Smalltalk` leaves them out, so use `AppSpec`'s own names on ROSLIN.

- Superclass: `AppSpec`.
- Defined in: `90_appspec_compat.mst`.

`WinSpec`, `WinNode`, `WinSpecLayout`, `WinToolWindow`, `WinPixels`, `WinRender`, `WinHost` and `WinShell` are other names for `AppSpec`, `AppNode`, `AppSpecLayout`, `AppToolWindow`, `AppPixels`, `AppRender`, `AppHost` and `AppShell`. Each is an empty subclass, so that tools written for Windows load unchanged.

### WinNode

- Superclass: `AppNode`.
- Defined in: `90_appspec_compat.mst`.

Another name for [`AppNode`](#appnode).

### WinSpecLayout

- Superclass: `AppSpecLayout`.
- Defined in: `90_appspec_compat.mst`.

Another name for [`AppSpecLayout`](#appspeclayout).

### WinToolWindow

- Superclass: `AppToolWindow`.
- Defined in: `90_appspec_compat.mst`.

Another name for [`AppToolWindow`](#apptoolwindow).

### WinPixels

- Superclass: `AppPixels`.
- Defined in: `90_appspec_compat.mst`.

Another name for [`AppPixels`](#apppixels).

### WinRender

- Superclass: `AppRender`.
- Defined in: `90_appspec_compat.mst`.

Another name for [`AppRender`](#apprender).

### WinHost

- Superclass: `AppHost`.
- Defined in: `90a_apphost.mst`.

Another name for [`AppHost`](#apphost).

### WinShell

- Superclass: `AppShell`.
- Defined in: `90a_apphost.mst`.

Another name for [`AppShell`](#appshell).

# GamePane and GraphTask

A Smalltalk program can draw in a game pane, the window of ROSLIN's `!GamePane`, or in a GraphTask window, the window of `!GraphTask`. Both are 640 by 360 pixels with (0, 0) at the top left, and both accept the same drawing calls. In either place the program draws with the world's `GamePane` class, and what it sends to the `Transcript` becomes the window's text. ROSLIN's file `boxworld/06_roslin.mst` makes `GamePane` draw there.

## Choosing the place

A program runs in a pane when:

- its file has `Run in: GamePane` or `Run in: GraphTask` in its first 2000 characters, usually in its opening comment, and it is double-clicked or run with `*Smalltalk`;
- `*Smalltalk -in gamepane FILE` or `*Smalltalk -in graphtask FILE` is used, whatever the file says;
- it is run from a Workspace with Run in GamePane or Run in GraphTask; or
- its file is dragged to the icon of `!GamePane` or `!GraphTask`.

`!Smalltalk` finds the application through `GamePane$Dir` or `GraphTask$Dir`, or else beside `!Smalltalk` in the same directory. When it finds none, it reports `This program runs in !GamePane, and there is no !GamePane beside !Smalltalk.`

## How a program runs in a pane

```mermaid
sequenceDiagram
    participant G as !GamePane
    participant S as stpane
    participant E as Engine
    G->>S: starts it with the file
    S->>E: session, layer, pane gamepane, start run
    E->>S: gp Rect 0 0 640 360 34
    S->>G: ESC _ GPRect 0 0 640 360 34 ESC backslash
    G->>S: a key typed, as a byte
    S->>E: key 122
    E->>S: out Hits 3
    S->>G: the text Hits 3
```

1. The pane application starts `!Smalltalk.bin.stpane` with the file, as it starts every language's runner, and sets `ROSLIN_TARGET` to `gamepane` or `graphtask`.
2. `stpane` starts the engine with its lines on a pipe, and sends `session 0`, `layer DIR`, `pane gamepane` or `pane graphtask`, and `start run FILE CLASS ARGUMENTS`. Your changes are compiled over the world, as for any program.
3. Each drawing message becomes an engine line `gp NAME numbers`, which `stpane` writes out as the pane's call: `ESC _ GP` and the name and numbers, then `ESC \`.
4. Whatever the program sends to the `Transcript` arrives as `out TEXT`, which `stpane` prints.
5. Each byte typed in the pane is sent to the engine as `key CODE`.
6. When the program ends, a frame that was begun but not presented is presented, and `stpane` waits up to 1 second for the engine to exit.

A program in a pane has no windows. If it asks for one, it receives the error `a program in a pane has no windows`. A program not run in a pane can still use `GamePane`, but nothing is drawn, and the Transcript shows once `GamePane: this program is not in a pane, so nothing is drawn. Run it in GamePane or GraphTask.`

## Drawing

```smalltalk
"Rosette -- lines in a GraphTask window.  Run in: GraphTask"
Object subclass: Rosette [
    Rosette class >> start [
        | pane n cx cy r |
        pane := GamePane new.
        pane paletteAt: 32 r: 255 g: 0 b: 0.
        pane paletteAt: 33 r: 0 g: 255 b: 0.
        pane cls: 0.
        n := 36. cx := 320. cy := 180. r := 150.
        0 to: n - 1 do: [ :i | | a b |
            a := i * 6.283185 / n.
            b := (i + 13) * 6.283185 / n.
            pane line: cx + (a cos * r) y: cy + (a sin * r) to: cx + (b cos * r) y: cy + (b sin * r)
                color: (i even ifTrue: [ 32 ] ifFalse: [ 33 ]) ].
        pane text: 'Rosette' x: 250 y: 8 r: 255 g: 255 b: 255 scale: 2.
        pane present.
        Transcript showCr: n printString , ' lines drawn'
    ]
]
```

A colour is a palette index from 0 to 255. The palette is initially RISC OS's 256-colour palette. `GamePane new` sets slots 16 to 31 to the sixteen named colours (`GamePane red` is 24, and so on), and `paletteAt:r:g:b:` sets any slot. Numbers are rounded to integers. Nothing drawn is visible until `present`, because the pane shows a whole frame at a time.

| Message | Pane call |
|---|---|
| `cls: c` | `Clear c` |
| `point: x y: y color: c` | `Plot x y c` |
| `line: x0 y: y0 to: x1 y: y1 color: c` | `Line x0 y0 x1 y1 c` |
| `fill: x y: y width: w height: h color: c` | `Rect x y w h c` |
| `disc: x y: y radius: r color: c` | one `Rect` for each row of the disc |
| `text: s x: x y: y r: r g: g b: b scale: k` | `Text x y colour k s`, the colour as `16rBBGGRR` |
| `text: s x: x y: y rgb: c scale: k` | the same, from `16rRRGGBB` |
| `paletteAt: i r: r g: g b: b` | `Colour i colour -1` |
| `clearR: r g: g b: b` | sets colour 0, clears to it and presents |
| `present` | `Present` |

The first drawing call after a `present` sends `Begin`, and the very first sends `Attach`.

## A game

A game sets a step block with `onStep:` and sends `run`. `run` is the frame loop. Sixty times a second it reads the keys, evaluates the step block, and waits for the next frame. It returns when `stop` is sent. When the pane is closed, the run ends.

```smalltalk
"Bounce -- a ball and a bat.  Run in: GamePane"
Object subclass: Bounce [
    Bounce class >> start [
        | pane x y dx dy bat |
        pane := GamePane new.
        x := 320. y := 120. dx := 4. dy := 3. bat := 270.
        pane onStep: [
            (pane keyHeld: GamePane keyLeft) ifTrue: [ bat := (bat - 8) max: 0 ].
            (pane keyHeld: GamePane keyRight) ifTrue: [ bat := (bat + 8) min: 540 ].
            x := x + dx. y := y + dy.
            (x < 16 or: [ x > 624 ]) ifTrue: [ dx := dx negated ].
            (y < 16 or: [ y > 300 ]) ifTrue: [ dy := dy negated ].
            pane cls: GamePane midnight.
            pane fill: bat y: 316 width: 100 height: 14 color: GamePane white.
            pane disc: x y: y radius: 16 color: GamePane red.
            pane present ].
        pane run
    ]
]
```

### Keys

A pane reports characters typed, not keys held, so the runner treats a key as held for a quarter of a second after it was typed. A key held down repeats, which keeps it held. The game keys are:

| Game key | Bit | Keys |
|---|---|---|
| `GamePane keyLeft` | 0 | Z or `,` |
| `GamePane keyRight` | 1 | X or `.` |
| `GamePane keyUp` | 2 | `'` or `:` |
| `GamePane keyDown` | 3 | `/` |
| `GamePane keyA` | 4 | Space |
| `GamePane keyB` | 5 | Return |

Letters are accepted in either case. `pane key` answers the next character typed, as a `Character`, or `nil`. A program with its own loop uses `key` and `pane wait`, which waits until the next frame is due.

```smalltalk
[ (k := pane key) = $q ] whileFalse: [ ... draw a frame ... pane present. pane wait ]
```

### What a ROSLIN pane does not have

Sprites, the text plane, `blit:`, direct screen memory, scanline palettes, shaders, scrolling, `resizeTo:by:`, `frameRate:`, the pointer and sound belong to the macOS game pane. On ROSLIN those messages do nothing, or answer `nil`.

## GamePane

### GamePane

- Superclass: `Object`.
- Class variables: `StepBlock`, `NextId`, `ResetBlock`, `Frame`, `ReqFps`.
- Defined in: `43_gamepane.mst`, `06_roslin.mst`.

The game display. Its drawing methods are ROSLIN's, from `06_roslin.mst`, but its palettes, colours, frame and key methods are the world's.

#### onStep:

```smalltalk
aPane onStep: [ ... ]
aPane onStep: [ :frame | ... ]
```

Sets the block that `run` evaluates once a frame. A block that takes an argument receives the frame's [`GameFrame`](../library/13-game-classes.md#gameframe).

#### run

```smalltalk
aPane run
aPane stop
```

`run` loops, a frame every sixtieth of a second, until `stop`. It is the last thing a game's `start` does.

#### keyHeld:

```smalltalk
aPane keyHeld: GamePane keyLeft
GamePane keyHeld: GamePane keyLeft
```

Answers true when the game key is held this frame.

Class side of `GamePane`:

| Message | What it does |
|---|---|
| `black` | Answers 16, the slot of black in the default palette. |
| `blue` | Answers 28. |
| `brown` | Answers 20. |
| `c64Palette` | Answers the 16 colours of the Commodore 64. |
| `cgaPalette` | Answers the 16 colours of the IBM CGA and EGA. |
| `darkGrey` | Answers 21. |
| `defaultPalette` | Answers the 16 colours that `new` loads into slots 16 to 31. |
| `exitGeneration` | Answers how many stop requests the host has reported. In a ROSLIN pane it is 0. |
| `exitRequested` | Answers true when the host has asked the program to stop. In a ROSLIN pane, closing the pane ends the run instead. |
| `forest` | Answers 19. |
| `frame` | Answers this frame's `GameFrame`, with the keys held and the pointer. |
| `gameboyPalette` | Answers four greens, repeated to fill 16 slots. |
| `green` | Answers 27. |
| `keyA` | Answers 4, the bit of the A key. On ROSLIN it is Space. |
| `keyB` | Answers 5, the bit of the B key. On ROSLIN it is Return. |
| `keyDown` | Answers 3, the bit of the down key. On ROSLIN it is `/`. |
| `keyHeld: keyCode` | Answers true when the game key with that bit is held this frame. |
| `keyLeft` | Answers 0, the bit of the left key. On ROSLIN it is Z or `,`. |
| `keyRight` | Answers 1, the bit of the right key. On ROSLIN it is X or `.`. |
| `keyUp` | Answers 2, the bit of the up key. On ROSLIN it is `'` or `:`. |
| `lavender` | Answers 29. |
| `lightGrey` | Answers 22. |
| `midnight` | Answers 17. |
| `monoPalette` | Answers sixteen greys from black to white. |
| `mouseButtons` | Answers this frame's button bits: 1 left, 2 right. A ROSLIN pane reports none. |
| `mouseDown` | Answers true when the left button is held this frame. |
| `mouseInPane` | Answers true once the pointer has been over the pane. |
| `mouseRightDown` | Answers true when the right button is held this frame. |
| `mouseX` | Answers the pointer's x in pane pixels, or -1. |
| `mouseY` | Answers the pointer's y in pane pixels, or -1. |
| `msxPalette` | Answers the 16 colours of the MSX. |
| `new` | Answers a pane with the default palette loaded into slots 16 to 31. |
| `orange` | Answers 25. |
| `paletteNamed: aSymbol` | Answers the palette named `#default`, `#cga`, `#c64`, `#spectrum`, `#msx`, `#gameboy` or `#mono`. |
| `paletteNames` | Answers `#(#default #cga #c64 #spectrum #msx #gameboy #mono)`. |
| `peach` | Answers 31. |
| `pink` | Answers 30. |
| `plum` | Answers 18. |
| `red` | Answers 24. |
| `requestedFrameRate` | Answers the frame rate the program asked for, or `nil`. |
| `reset` | Runs the cleanup block given to `onReset:` and forgets the step block. |
| `rgb: r g: g b: b` | Answers an array of the three components. |
| `runStep` | Evaluates the step block, with this frame as its argument if it takes one. |
| `spectrumPalette` | Answers the 16 colours of the ZX Spectrum. |
| `stepWithKeys: mask` | Runs one frame with the given key bits. |
| `stepWithKeys: mask mouseX: mx y: my buttons: mb` | Runs one frame with the given key bits and pointer. |
| `white` | Answers 23. |
| `yellow` | Answers 26. |

Internal methods, used by the class itself: `inputState`, `nextId`, `stepFromInput`.

Instance side of `GamePane`:

| Message | What it does |
|---|---|
| `blit: aByteArray` | Copies a `ByteArray` of palette indices over the whole pane. A ROSLIN pane does not have it. |
| `clearR: r g: g b: b` | Sets colour 0 to the RGB colour, clears the pane to it and presents. |
| `cls: index` | Clears the pane to a palette colour. |
| `defineSprite: hexRows` | Defines a sprite from hex rows separated by `/` and answers a `Sprite`. A ROSLIN pane does not have sprites. |
| `disc: cx y: cy radius: r color: c` | Draws a filled circle, as one-pixel-high rectangles. |
| `fill: x y: y width: w height: h color: c` | Draws a filled rectangle. |
| `frameRate: fps` | Asks for a frame rate, 1 to 120 frames a second. A ROSLIN pane runs at 60. |
| `installPalette: aSymbol` | Loads a named palette into slots 16 to 31 and answers the receiver. |
| `key` | Answers the next character typed in the pane, or `nil`. |
| `keyHeld: keyCode` | Answers true when the game key with that bit is held this frame. |
| `line: x0 y: y0 to: x1 y: y1 color: c` | Draws a line between two points. |
| `lineMemoryAt: line index: i put: rgb` | Writes a per-scanline palette entry. A ROSLIN pane does not have it. |
| `linePaletteAt: line index: i r: r g: g b: b` | Sets a colour for one scanline. A ROSLIN pane does not have it. |
| `linePaletteAt: line index: i rgb: rgb` | Sets a colour for one scanline. A ROSLIN pane does not have it. |
| `mouseDown` | Answers `GamePane mouseDown`. |
| `mouseInPane` | Answers `GamePane mouseInPane`. |
| `mouseRightDown` | Answers `GamePane mouseRightDown`. |
| `mouseX` | Answers `GamePane mouseX`. |
| `mouseY` | Answers `GamePane mouseY`. |
| `onReset: aBlock` | Sets a block to run once when the session ends. |
| `onStep: aBlock` | Sets the block that `run` evaluates once a frame. |
| `openDirect: w height: h` | Creates a direct frame buffer. A ROSLIN pane does not have it. |
| `overscan: margin` | Makes the world larger than the view by the margin. A ROSLIN pane does not have it. |
| `palette: aSymbol` | Loads a named palette, as `installPalette:` does. |
| `paletteAt: index r: r g: g b: b` | Sets a palette colour from red, green and blue, 0 to 255. |
| `paletteGlobalBase` | Answers where the global colours begin in palette memory, or `nil` on ROSLIN. |
| `paletteMemory` | Answers the palette memory, or `nil` on ROSLIN. |
| `paletteMemoryAt: entry put: rgb` | Writes a palette entry directly. A ROSLIN pane does not have it. |
| `point: x y: y color: c` | Plots one pixel. |
| `present` | Shows everything drawn since the last `present`. |
| `resizeTo: w by: h` | Resizes the pane. A ROSLIN pane is always 640 by 360. |
| `run` | Runs the frame loop, which reads the keys, evaluates the step block and waits, 60 times a second. It returns after `stop`, or signals an error when the pane is closed. |
| `screenMemory` | Answers the direct frame buffer, or `nil` on ROSLIN. |
| `screenStride` | Answers the direct frame buffer's row length, or `nil` on ROSLIN. |
| `scrollTo: x y: y` | Moves the view in the world. A ROSLIN pane does not have it. |
| `shader: mslSource` | Sets a background shader. A ROSLIN pane does not have it. |
| `shaderParam: index value: aNumber` | Sets a shader value. A ROSLIN pane does not have it. |
| `stop` | Makes `run` return after the current frame. |
| `text: aString x: x y: y r: r g: g b: b` | Draws text at scale 1 in an RGB colour. |
| `text: aString x: x y: y r: r g: g b: b scale: k` | Draws text at a whole-number scale in an RGB colour. |
| `text: aString x: x y: y rgb: rgb scale: k` | Draws text in a colour given as 16rRRGGBB. |
| `textAt: col row: row put: aCharacter color: fg back: bg flags: fl` | Writes one cell of the text plane. A ROSLIN pane does not have it. |
| `textBlast: aByteArray` | Shows a whole page of the text plane. A ROSLIN pane does not have it. |
| `textClear` | Does nothing on ROSLIN. |
| `textClearPlane` | Clears the text plane. A ROSLIN pane does not have it. |
| `textCols` | Answers the text plane's width in cells, or `nil` on ROSLIN. |
| `textMemory` | Answers the text plane's memory, or `nil` on ROSLIN. |
| `textPut: aString at: col row: row color: fg` | Writes a string into the text plane. A ROSLIN pane does not have it. |
| `textPut: aString at: col row: row color: fg back: bg flags: fl` | Writes a string into the text plane. A ROSLIN pane does not have it. |
| `textRows` | Answers the text plane's height in cells, or `nil` on ROSLIN. |
| `wait` | Waits until the next frame is due, a sixtieth of a second after the last. |

Internal methods, used by the class itself: `primAddFrame:rows:`, `primDefineSprite:rows:`, `primFrameRate:`, `primHide:`, `primMoveSprite:x:y:`, `primPlace:x:y:frame:`, `primSpriteColor:index:r:g:b:`.

## RoslinPane

### RoslinPane

- Superclass: `Object`.
- Class variables: `Where`, `Attached`, `Told`, `Keys`, `Held`, `Due`, `Running`, `InFrame`.
- Defined in: `06_roslin.mst`.

The link between `GamePane` and the pane runner. It determines where the program runs from the `pane` line, sends the drawing calls, keeps the frame's timing at 16667 microseconds, and collects keys.

Class side of `RoslinPane`:

| Message | What it does |
|---|---|
| `active` | Answers true when the program runs in a pane. |
| `bgrR: r g: g b: b` | Answers a colour as 16rBBGGRR, the pane's order. |
| `call: aName with: numbers` | Sends one of the pane's calls, with its numbers rounded to integers. |
| `held: code` | Answers true when the key with that code was typed in the last quarter of a second. |
| `isRunning` | Answers true while `GamePane>>run` loops. |
| `mask` | Answers the game key bits from the keys held. |
| `nextKey` | Answers the code of the next key typed in the pane, or `nil`. |
| `notInPane` | Reports once in the Transcript that the program is not in a pane. |
| `poll: ms` | Reads one line from the pane runner, waiting up to n milliseconds, and answers true when one arrived. |
| `text: aString x: x y: y rgb: rgb scale: k` | Sends the pane's `Text` call. |
| `wait` | Waits until the next frame is due. |
| `where` | Answers `gamepane`, `graphtask` or `none`. |

Internal methods, used by the class itself: `attach`, `beginFrame`, `heldAt`, `keys`, `running:`, `take:`.

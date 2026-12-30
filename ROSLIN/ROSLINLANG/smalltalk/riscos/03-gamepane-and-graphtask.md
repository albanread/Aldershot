# GamePane and GraphTask

A Smalltalk program can draw in a game pane, the window of ROSLIN's `!GamePane`, or in a GraphTask window, the window of `!GraphTask`. Both are 640 by 360 pixels with (0, 0) at the top left, and both accept the same drawing calls. A game pane also has sprites, a text plane, screen memory, the pointer and a size that the program can choose (see [what a game pane adds](#what-a-game-pane-adds)). In either place the program draws with the world's `GamePane` class, and what it sends to the `Transcript` becomes the window's text. ROSLIN's file `boxworld/06_roslin.mst` makes `GamePane` draw there.

## Choosing the place

A program runs in a pane when:

- its file has `Run in: GamePane` or `Run in: GraphTask` in its first 2000 characters, usually in its opening comment, and it is double-clicked or run with `*Smalltalk`;
- `*Smalltalk -in gamepane FILE` or `*Smalltalk -in graphtask FILE` is used, whatever the file says;
- it is run from a Workspace or an App editor with Run in GamePane or Run in GraphTask; or
- its file is dragged to the icon of `!GamePane` or `!GraphTask`.

`!Smalltalk` finds the application through `GamePane$Dir` or `GraphTask$Dir`, or else beside `!Smalltalk` in the same directory. When it finds none, it reports `This program runs in !GamePane, and there is no !GamePane beside !Smalltalk.`

## How a program runs in a pane

```mermaid
sequenceDiagram
    participant G as !GraphTask
    participant S as stpane
    participant E as Engine
    G->>S: starts it with the file
    S->>E: session, layer, pane graphtask, start run
    E->>S: gp Rect 0 0 640 360 34
    S->>G: ESC _ GPRect 0 0 640 360 34 ESC backslash
    G->>S: a key typed, as a byte
    S->>E: key 122
    E->>S: out Hits 3
    S->>G: the text Hits 3
```

1. The pane application starts `!Smalltalk.bin.stpane` with the file, as it starts every language's runner, and sets `ROSLIN_TARGET` to `gamepane` or `graphtask`.
2. `stpane` starts the engine with its lines on a pipe, and sends `session 0`, `layer DIR`, `pane gamepane canvas` or `pane graphtask`, and `start run FILE CLASS ARGUMENTS`. The word `canvas` says that `stpane` draws in `!GamePane`'s shared screen itself. Your changes are compiled over the world, as for any program.
3. Each drawing message becomes an engine line `gp NAME numbers`. For `!GraphTask`, `stpane` writes it out as the pane's call: `ESC _ GP` and the name and numbers, then `ESC \`. For `!GamePane`, `stpane` draws it, and puts the finished frame in the shared screen at `present`.
4. Whatever the program sends to the `Transcript` arrives as `out TEXT`, which `stpane` prints.
5. Each byte typed in the pane is sent to the engine as `key CODE`. In `!GamePane`, the keys held and the pointer are also sent, as `input MASK X Y BUTTONS`, whenever they change.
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

In `!GamePane`, text stays on the pane from frame to frame, in front of everything else, until `textClear` is sent. A program that writes a changing number, such as a score, sends `textClear` before it writes the number again.

## A game

A game sets a step block with `onStep:` and sends `run`. `run` is the frame loop. Sixty times a second it reads the keys, evaluates the step block, and waits for the next frame. It returns when `stop` is sent or Escape is pressed. When the pane is closed, the run ends.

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

`!GamePane` reports which keys are held. `!GraphTask` reports only the characters typed, so a key counts as held for a quarter of a second after it was typed, and a key held down repeats, which keeps it held. The game keys are:

| Game key | Bit | Keys in `!GamePane` | Characters in `!GraphTask` |
|---|---|---|---|
| `GamePane keyLeft` | 0 | Left or Z | Z or `,` |
| `GamePane keyRight` | 1 | Right or X | X or `.` |
| `GamePane keyUp` | 2 | Up or `'` | `'` or `:` |
| `GamePane keyDown` | 3 | Down or `/` | `/` |
| `GamePane keyA` | 4 | Space | Space |
| `GamePane keyB` | 5 | Return | Return |

Letters are accepted in either case. `pane key` answers the next character typed, as a `Character`, or `nil`. A program with its own loop uses `key` and `pane wait`, which waits until the next frame is due.

```smalltalk
[ (k := pane key) = $q ] whileFalse: [ ... draw a frame ... pane present. pane wait ]
```

### What a game pane adds

These work in `!GamePane`. In `!GraphTask` they draw nothing, and those that answer memory answer `nil`.

| Part | Messages | Notes |
|---|---|---|
| Size | `resizeTo:by:` | From 8 by 8 to 640 by 480 pixels. Send it before you draw, because the pane becomes empty |
| Whole frames | `blit:` | One byte for each pixel, a palette index |
| Screen memory | `openDirect:height:`, `screenMemory`, `screenStride` | A `ByteArray` that is shown at each `present` |
| Sprites | `defineSprite:` and [`Sprite`](../library/13-game-classes.md#sprite) | At most 256 sprites, each with 15 colours of its own and a transparent one |
| Text plane | `textPut:at:row:color:`, `textBlast:`, `textMemory` | Cells of 8 by 8 pixels, 4 bytes to a cell |
| Colours by line | `linePaletteAt:index:rgb:`, `paletteMemory` | Colours 1 to 15 can differ from one line to the next |
| Scrolling | `overscan:`, `scrollTo:y:` | Moves the view in a larger world |
| Pointer | `mouseX`, `mouseY`, `mouseDown`, `mouseRightDown` | SELECT is the left button and ADJUST the right |

The pane shows at most 256 colours at once, so a sprite's colour, a text colour and a line's own colour are each shown in the nearest colour of the palette. The layers are drawn in this order: the screen, the sprites, the text plane, and the text of `text:x:y:r:g:b:scale:` in front.

`frameRate:` works in both places. The `shader:` messages and the sound classes are for the macOS game pane, and do nothing on ROSLIN.

## GamePane

### GamePane

- Superclass: `Object`.
- Class variables: `StepBlock`, `NextId`, `ResetBlock`, `Frame`, `ReqFps`.
- Defined in: `43_gamepane.mst`, `06_roslin.mst`.

The game display. Its drawing methods are ROSLIN's, from `06_roslin.mst`, but its named palettes, colours and frame methods are the world's. Where the tables name `!GamePane`, the message has no effect in `!GraphTask`.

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

`run` loops, a frame every sixtieth of a second or as `frameRate:` says, until `stop` or Escape. It is the last thing a game's `start` does.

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
| `exitGeneration` | Answers how many times Escape has been pressed in the pane. |
| `exitRequested` | Answers true once Escape has been pressed in the pane. |
| `forest` | Answers 19. |
| `frame` | Answers this frame's `GameFrame`, with the keys held and the pointer. |
| `gameboyPalette` | Answers four greens, repeated to fill 16 slots. |
| `green` | Answers 27. |
| `keyA` | Answers 4, the bit of the A key. On ROSLIN it is Space. |
| `keyB` | Answers 5, the bit of the B key. On ROSLIN it is Return. |
| `keyDown` | Answers 3, the bit of the down key: Down or `/`. |
| `keyHeld: keyCode` | Answers true when the game key with that bit is held this frame. |
| `keyLeft` | Answers 0, the bit of the left key: Left or Z. |
| `keyRight` | Answers 1, the bit of the right key: Right or X. |
| `keyUp` | Answers 2, the bit of the up key: Up or `'`. |
| `lavender` | Answers 29. |
| `lightGrey` | Answers 22. |
| `midnight` | Answers 17. |
| `monoPalette` | Answers sixteen greys from black to white. |
| `mouseButtons` | Answers this frame's button bits: 1 SELECT, 2 ADJUST. In `!GraphTask` there are none. |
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
| `blit: aByteArray` | Copies a `ByteArray` of palette indices over the pane, a row at a time from the top. `!GamePane` only. |
| `clearR: r g: g b: b` | Sets colour 0 to the RGB colour, clears the pane to it and presents. |
| `cls: index` | Clears the pane to a palette colour. |
| `defineSprite: hexRows` | Defines a sprite from hex rows separated by `/` and answers a `Sprite`. The sprites show in `!GamePane` only. |
| `disc: cx y: cy radius: r color: c` | Draws a filled circle, as one-pixel-high rectangles. |
| `fill: x y: y width: w height: h color: c` | Draws a filled rectangle. |
| `frameRate: fps` | Sets the frame rate, 1 to 120 frames a second. It is 60 when a program does not set it. |
| `installPalette: aSymbol` | Loads a named palette into slots 16 to 31 and answers the receiver. |
| `key` | Answers the next character typed in the pane, or `nil`. |
| `keyHeld: keyCode` | Answers true when the game key with that bit is held this frame. |
| `line: x0 y: y0 to: x1 y: y1 color: c` | Draws a line between two points. |
| `lineMemoryAt: line index: i put: rgb` | Sets a colour, 1 to 15, for one line, from 16rRRGGBB. `!GamePane` only. |
| `linePaletteAt: line index: i r: r g: g b: b` | Sets a colour, 1 to 15, for one line. `!GamePane` only. |
| `linePaletteAt: line index: i rgb: rgb` | Sets a colour, 1 to 15, for one line. `!GamePane` only. |
| `mouseDown` | Answers `GamePane mouseDown`. |
| `mouseInPane` | Answers `GamePane mouseInPane`. |
| `mouseRightDown` | Answers `GamePane mouseRightDown`. |
| `mouseX` | Answers `GamePane mouseX`. |
| `mouseY` | Answers `GamePane mouseY`. |
| `onReset: aBlock` | Sets a block to run once when the session ends. |
| `onStep: aBlock` | Sets the block that `run` evaluates once a frame. |
| `openDirect: w height: h` | Creates the screen memory, and sets the pane's size to match. `!GamePane` only. |
| `overscan: margin` | Makes the world larger than the view by the margin on each side, with the view in the middle. `!GamePane` only. |
| `palette: aSymbol` | Loads a named palette, as `installPalette:` does. |
| `paletteAt: index r: r g: g b: b` | Sets a palette colour from red, green and blue, 0 to 255. |
| `paletteGlobalBase` | Answers the entry where colour 16 is in palette memory, which is 16 times the pane's height. |
| `paletteMemory` | Answers the palette as a `ByteArray` of red, green, blue and alpha, or `nil` in `!GraphTask`. |
| `paletteMemoryAt: entry put: rgb` | Writes an entry of the palette memory, from 16rRRGGBB. `!GamePane` only. |
| `point: x y: y color: c` | Plots one pixel. |
| `present` | Shows everything drawn since the last `present`. |
| `resizeTo: w by: h` | Sets the pane's size, at most 640 by 480, and empties it. `!GamePane` only: a GraphTask window is always 640 by 360. |
| `run` | Runs the frame loop, which reads the keys, evaluates the step block and waits, 60 times a second or as `frameRate:` says. It returns after `stop` or Escape, or signals an error when the pane is closed. |
| `screenMemory` | Answers the screen memory, a `ByteArray` with a byte for each pixel, or `nil` when there is none. |
| `screenStride` | Answers the number of bytes in a row of the screen memory, or `nil` when there is none. |
| `scrollTo: x y: y` | Moves the view in the world. `!GamePane` only. |
| `shader: mslSource` | Sets a background shader. It does nothing on ROSLIN. |
| `shaderParam: index value: aNumber` | Sets a shader value. It does nothing on ROSLIN. |
| `stop` | Makes `run` return after the current frame. |
| `text: aString x: x y: y r: r g: g b: b` | Draws text at scale 1 in an RGB colour. |
| `text: aString x: x y: y r: r g: g b: b scale: k` | Draws text at a whole-number scale in an RGB colour. |
| `text: aString x: x y: y rgb: rgb scale: k` | Draws text in a colour given as 16rRRGGBB. |
| `textAt: col row: row put: aCharacter color: fg back: bg flags: fl` | Writes one cell of the text plane. A background of 0 is transparent. `!GamePane` only. |
| `textBlast: aByteArray` | Shows a whole page of the text plane, such as a `TextScreen`'s `bytes`. A page of the wrong size is ignored. `!GamePane` only. |
| `textClear` | Removes all that `text:x:y:r:g:b:scale:` has written in `!GamePane`. |
| `textClearPlane` | Clears the text plane. `!GamePane` only. |
| `textCols` | Answers the text plane's width in cells, or `nil` in `!GraphTask`. |
| `textMemory` | Answers the text plane's memory, a `ByteArray`, or `nil` in `!GraphTask`. |
| `textPut: aString at: col row: row color: fg` | Writes a string into the text plane. `!GamePane` only. |
| `textPut: aString at: col row: row color: fg back: bg flags: fl` | Writes a string into the text plane. `!GamePane` only. |
| `textRows` | Answers the text plane's height in cells, or `nil` in `!GraphTask`. |
| `wait` | Waits until the next frame is due, a sixtieth of a second after the last or as `frameRate:` says. |

Internal methods, used by the class itself: `primAddFrame:rows:`, `primDefineSprite:rows:`, `primFrameRate:`, `primHide:`, `primMoveSprite:x:y:`, `primPlace:x:y:frame:`, `primSpriteColor:index:r:g:b:`.

## RoslinPane

### RoslinPane

- Superclass: `Object`.
- Class variables: `Where`, `Attached`, `Told`, `Keys`, `Held`, `Due`, `Running`, `InFrame`, `Canvas`, `Input`, `FrameUs`, `W`, `H`, `Screen`, `TextMem`, `PalMem`, `Pal`, `Exits`, `Origin`.
- Defined in: `06_roslin.mst`.

The link between `GamePane` and the pane runner. It determines where the program runs from the `pane` line, sends the drawing calls, keeps the frame's timing (16667 microseconds unless `frameRate:` changes it), collects the keys and the pointer, and holds the screen, text and palette memory.

Class side of `RoslinPane`:

| Message | What it does |
|---|---|
| `active` | Answers true when the program runs in a pane. |
| `bgrR: r g: g b: b` | Answers a colour as 16rBBGGRR, the pane's order. |
| `call: aName with: numbers` | Sends one of the pane's calls, with its numbers rounded to integers. |
| `canvas` | Answers true when the program draws in `!GamePane`'s shared screen, which has all the parts of a game pane. |
| `exits` | Answers how many times Escape has been pressed. |
| `fps: n` | Sets the frame rate, 1 to 120. |
| `height` | Answers the pane's height in pixels. |
| `held: code` | Answers true when the key with that code was typed in the last quarter of a second. |
| `input` | Answers an `Array` of the game key bits, the pointer's x and y, and its button bits. |
| `isRunning` | Answers true while `GamePane>>run` loops. |
| `mask` | Answers the game key bits from the keys held, or from those typed in the last quarter of a second. |
| `nextKey` | Answers the code of the next key typed in the pane, or `nil`. |
| `notInPane` | Reports once in the Transcript that the program is not in a pane. |
| `poll: ms` | Reads one line from the pane runner, waiting up to n milliseconds, and answers true when one arrived. |
| `present` | Sends the screen, text and palette memory that the program uses, then `Present`. |
| `text: aString x: x y: y rgb: rgb scale: k` | Sends the pane's `Text` call. |
| `wait` | Waits until the next frame is due. |
| `where` | Answers `gamepane`, `graphtask` or `none`. |
| `width` | Answers the pane's width in pixels. |
| `width: w height: h` | Sets the pane's size and empties it. |

Internal methods, used by the class itself: `attach`, `beginFrame`, `colour:rgb:`, `frameUs`, `heldAt`, `keys`, `openScreen:height:`, `origin:`, `pal`, `palMem`, `running:`, `screen`, `send:a:`, `send:a:b:`, `send:a:b:c:`, `send:a:b:c:d:`, `send:a:b:c:d:e:`, `take:`, `textMem`.

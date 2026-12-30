# Game classes

The world's game classes describe a low-resolution game display with a palette, sprites, a text plane, sound and a frame loop. `GamePane` itself is described in [GamePane and GraphTask](../riscos/03-gamepane-and-graphtask.md), because on ROSLIN it draws through `!GamePane` and `!GraphTask`. This chapter describes the classes around it. Sprites and the text plane show in `!GamePane`, but not in `!GraphTask`. The sound classes are silent on ROSLIN. The documents `SpriteDoc` and `SoundDoc` are plain Smalltalk and work everywhere.

## Frames

### GameFrame

- Superclass: `Object`.
- Instance variables: `keys`, `mouseX`, `mouseY`, `mouseButtons`.
- Defined in: `43_gamepane.mst`.

A `GameFrame` holds one frame's input, which is the game keys held, as bits, and the pointer's position and buttons. `GamePane frame` answers the current one, and it is passed to a step block that takes an argument.

```smalltalk
pane onStep: [ :frame |
    (frame keyHeld: GamePane keyLeft) ifTrue: [ x := x - 4 ].
    (frame keyHeld: GamePane keyRight) ifTrue: [ x := x + 4 ] ]
```

Class side of `GameFrame`:

| Message | What it does |
|---|---|
| `new` | Answers a frame with no keys held and the pointer nowhere. |

Instance side of `GameFrame`:

| Message | What it does |
|---|---|
| `keyHeld: keyCode` | Answers true when the game key with that bit is held. |
| `keys: k` | Records the held-key bits. |
| `keys: k mouseX: mx y: my buttons: mb` | Records the held-key bits and the pointer. |
| `mouseButtons` | Answers the button bits, where 1 is left and 2 is right. |
| `mouseDown` | Answers true when the left button is held. |
| `mouseInPane` | Answers true once the pointer has been over the pane. |
| `mouseRightDown` | Answers true when the right button is held. |
| `mouseX` | Answers the pointer's x, or -1. |
| `mouseY` | Answers the pointer's y, or -1. |

Internal methods, used by the class itself: `initFrame`.

## Sprites and text

### Sprite

- Superclass: `Object`.
- Instance variables: `pane`, `id`.
- Defined in: `43_gamepane.mst`.

A handle to a sprite placed on a pane, answered by `GamePane>>defineSprite:`. Sprites show in `!GamePane`, where a program can have at most 256, each of at most 256 by 256 pixels and 1024 frames. A sprite appears when it is first moved.

Class side of `Sprite`:

| Message | What it does |
|---|---|
| `pane: aPane id: anId` | Answers a handle to a sprite on a pane. |

Instance side of `Sprite`:

| Message | What it does |
|---|---|
| `addFrame: hexRows` | Adds another frame of hex-row art to the sprite. Rows are separated by `/`, each hex digit is a pixel, and `.` or `0` is a hole. |
| `colorAt: index r: r g: g b: b` | Sets one of the sprite's 16 colours. |
| `hide` | Stops drawing the sprite until it moves. |
| `moveTo: x y: y` | Moves the sprite. |
| `moveTo: x y: y frame: f` | Moves the sprite and shows one of its frames. |

Internal methods, used by the class itself: `setPane:id:`.

### TextScreen

- Superclass: `Object`.
- Instance variables: `cols`, `rows`, `bytes`.
- Defined in: `43a_textscreen.mst`.

A page of text cells built in memory, 4 bytes to a cell, for `GamePane>>textBlast:`. Its size must be the pane's `textCols` by `textRows`. `!GraphTask` has no text plane, so use `GamePane>>text:x:y:r:g:b:scale:` there.

Class side of `TextScreen`:

| Message | What it does |
|---|---|
| `cols: c rows: r` | Answers a blank page of the given size, every cell transparent. |

Instance side of `TextScreen`:

| Message | What it does |
|---|---|
| `at: col row: row put: aCharacter color: fg back: bg flags: fl` | Writes one cell. A cell off the page is ignored. |
| `box: fg` | Draws a border round the page in a colour. |
| `bytes` | Answers the page's bytes, ready for `GamePane>>textBlast:`. |
| `centre: aString row: row color: fg` | Writes a string centred on a row. |
| `characterAt: col row: row` | Answers the character in a cell, or `nil`. |
| `clear` | Makes every cell transparent. |
| `cols` | Answers the width in cells. |
| `fillRow: row color: bg` | Fills a row with a background colour. |
| `lineAt: row` | Answers a row as a string. |
| `put: aString at: col row: row color: fg` | Writes a string over what is behind it. |
| `put: aString at: col row: row color: fg back: bg flags: fl` | Writes a string with a background and flags. |
| `rows` | Answers the height in cells. |

Internal methods, used by the class itself: `setCols:rows:`.

### SpriteDoc

- Superclass: `Object`.
- Instance variables: `name`, `w`, `h`, `frames`, `pal`.
- Defined in: `44a_spritedoc.mst`.

The document of a sprite editor. It contains frames of 4-bit pixels, where 0 is transparent, and one palette of 16 colours. It can write itself as hex rows or as the source of a class.

Class side of `SpriteDoc`:

| Message | What it does |
|---|---|
| `defaultPalette16` | Answers the 16 colours a new document has. |
| `hexDigits` | Answers the hex digits used in rows. |
| `new` | Answers a 16 by 16 document named `Sprite` with one empty frame. |
| `parseRows: aString` | Answers the pixel rows of hex-row art. |
| `validName: aString` | Answers true when the string can be a class name. |

Instance side of `SpriteDoc`:

| Message | What it does |
|---|---|
| `addFrame` | Adds an empty frame. |
| `clearFrame: f` | Clears a frame. |
| `codeSnippet` | Answers source that defines and places the sprite. |
| `delFrame: f` | Deletes a frame. |
| `dupFrame: f` | Duplicates a frame. |
| `floodFill: f x: x y: y color: c` | Fills the region of one colour that contains the point. |
| `frameCount` | Answers the number of frames. |
| `getPx: f x: x y: y` | Answers a pixel of a frame. |
| `height` | Answers the height in pixels. |
| `loadFrames: rowsCollection` | Replaces the frames from hex-row art. |
| `loadFrames: rowStrings palette: triples` | Replaces the frames and the palette. |
| `name` | Answers the sprite's name. |
| `name: aString` | Sets the sprite's name. |
| `paletteAt: i` | Answers a palette entry. |
| `resizeTo: nw by: nh` | Changes the size, keeping what fits. |
| `rowsOf: f` | Answers a frame as hex-row art. |
| `setPal: i r: r g: g b: b` | Sets a palette entry. |
| `setPx: f x: x y: y color: c` | Sets a pixel of a frame. |
| `sheetSource` | Answers the source of a class that holds the sprite sheet. |
| `shift: f dx: dx dy: dy` | Moves a frame's pixels, wrapping round. |
| `width` | Answers the width in pixels. |

Internal methods, used by the class itself: `initSpriteDoc`.

## Sound

### Sound

- Superclass: `Object`.
- Instance variables: `preset`.
- Defined in: `43_gamepane.mst`.

A sound effect, one of the presets or a full synthesiser recipe. `!Smalltalk` has no game audio, so `play` is silent.

Class side of `Sound`:

| Message | What it does |
|---|---|
| `bang` | Answers preset 8. |
| `blip` | Answers preset 9. |
| `bossHum` | Answers preset 11. |
| `click` | Answers preset 7. |
| `coin` | Answers preset 0. |
| `explode` | Answers preset 4. |
| `hurt` | Answers preset 6. |
| `jump` | Answers preset 1. |
| `playEffect: paramsArray` | Plays a sound described by an array of synthesiser parameters. |
| `powerup` | Answers preset 5. |
| `preset: n` | Answers the sound with the preset number. |
| `saucer` | Answers preset 10. |
| `shoot` | Answers preset 3. |
| `zap` | Answers preset 2. |

Instance side of `Sound`:

| Message | What it does |
|---|---|
| `play` | Plays the sound. `!Smalltalk` has no game audio, so it is silent. |

Internal methods, used by the class itself: `primPlay:`, `setPreset:`.

### Tune

- Superclass: `Object`.
- Instance variables: `abc`.
- Defined in: `43_gamepane.mst`.

A tune in ABC notation, played in the background. It is silent in `!Smalltalk`.

Class side of `Tune`:

| Message | What it does |
|---|---|
| `fromAbc: aString` | Answers a tune written in ABC notation. |

Instance side of `Tune`:

| Message | What it does |
|---|---|
| `playOnce` | Plays the tune once in the background. `!Smalltalk` has no game audio, so it is silent. |

Internal methods, used by the class itself: `primPlayTune:`, `setAbc:`.

### SoundDoc

- Superclass: `Object`.
- Instance variables: `name`, `duration`, `attack`, `decay`, `sustain`, `release`, `sweepStart`, `sweepEnd`, `noiseMix`, `distortion`, `echoCount`, `echoDelay`, `echoDecay`, `seed`, `oscs`.
- Defined in: `44b_sounddoc.mst`.

The document of a sound editor. It contains a synthesiser recipe with a duration, up to 4 oscillators, an envelope, a frequency sweep, noise, distortion, echo and a random seed. `paramsList` answers the array that `Sound playEffect:` takes.

Class side of `SoundDoc`:

| Message | What it does |
|---|---|
| `new` | Answers a document with the default recipe. |
| `presetNames` | Answers the names of the preset recipes. |
| `waveNames` | Answers the names of the oscillator wave shapes. |

Instance side of `SoundDoc`:

| Message | What it does |
|---|---|
| `addOsc` | Adds an oscillator, up to 4. |
| `attack` | Answers the attack time. |
| `attack: v` | Sets the attack time. |
| `codeSnippet` | Answers source that plays the sound. |
| `decay` | Answers the decay time. |
| `decay: v` | Sets the decay time. |
| `distortion` | Answers the distortion. |
| `distortion: v` | Sets the distortion. |
| `duration` | Answers the duration. |
| `duration: v` | Sets the duration. |
| `echoCount` | Answers the number of echoes. |
| `echoCount: v` | Sets the number of echoes. |
| `echoDecay` | Answers the echo decay. |
| `echoDecay: v` | Sets the echo decay. |
| `echoDelay` | Answers the echo delay. |
| `echoDelay: v` | Sets the echo delay. |
| `fromParams: arr` | Loads the recipe from a parameter array. |
| `loadPreset: i` | Loads a named preset recipe. |
| `mutate: aRandom` | Changes the recipe slightly, at random from the seed. |
| `name` | Answers the name. |
| `name: aString` | Sets the name. |
| `noiseMix` | Answers the noise mix. |
| `noiseMix: v` | Sets the noise mix. |
| `osc: i amp: v` | Sets an oscillator's amplitude. |
| `osc: i freq: v` | Sets an oscillator's frequency. |
| `osc: i phase: v` | Sets an oscillator's phase. |
| `osc: i pw: v` | Sets an oscillator's pulse width. |
| `osc: i wave: w` | Sets an oscillator's wave shape. |
| `oscAt: i` | Answers an oscillator's parameters. |
| `oscCount` | Answers the number of oscillators. |
| `oscWaveNameAt: i` | Answers an oscillator's wave name. |
| `paramsList` | Answers the recipe as the parameter array `Sound playEffect:` takes. |
| `randomize: aRandom` | Creates a new random recipe from the seed. |
| `release` | Answers the release time. |
| `release: v` | Sets the release time. |
| `removeOsc` | Removes the last oscillator. |
| `seed` | Answers the random seed. |
| `seed: v` | Sets the random seed. |
| `sheetSource` | Answers the source of a class that holds the recipe. |
| `sustain` | Answers the sustain level. |
| `sustain: v` | Sets the sustain level. |
| `sweepEnd` | Answers the frequency sweep's end. |
| `sweepEnd: v` | Sets the frequency sweep's end. |
| `sweepStart` | Answers the frequency sweep's start. |
| `sweepStart: v` | Sets the frequency sweep's start. |

Internal methods, used by the class itself: `clamp:lo:hi:`, `initSoundDoc`, `preset:a:d:s:r:sw:sw2:n:dist:oscs:`, `rand:upTo:`, `silentOsc`.

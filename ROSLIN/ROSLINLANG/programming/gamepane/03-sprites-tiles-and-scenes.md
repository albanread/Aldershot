# Sprites, tiles and scenes

Sprites, tile layers, scenes and line colours are the parts of the game pane that only `!GamePane` draws. They are reached through the GamePane SWIs or the typed C calls, so they are available to C, C++, BCPL and the other languages that call SWIs, but not to the escape-stream languages. In `!GraphTask` the sprite and tile calls fail with the error &C0285, and scenes and line colours are ignored.

## Sprites

A sprite is a picture, up to 512 pixels in each direction, drawn over the tile layers at any position, flipped, scaled and blended. A program first defines its sprites' frames in the pane's sprite **atlas**, a sheet of 512 by 512 pixels, and then adds sprites to each frame's list.

| C call | SWI | Purpose |
|---|---|---|
| `gamepane_define_sprite(w, h, pixels, stride, scheme)` | `GamePane_DefineSprite` | Defines a frame from `w` by `h` pixels, one byte each of colours 0 to 15. Returns the frame's number |
| None: the SWI only | `GamePane_LoadSprites` | Loads a RISC OS sprite file, &FF9, as frames. Returns the first frame and the count |
| `gamepane_sprite_colour(scheme, c, bbggrr)` | `GamePane_SpriteColour` | Sets colour `c` of colour scheme `scheme` |
| `gamepane_sprite(x, y, frame, flags, alpha)` | `GamePane_Sprite` | Adds a sprite to this frame |

A frame's pixels are colours 0 to 15 of a **colour scheme**, one of 32 palettes of 16 colours. Colour 0 is transparent. One frame can therefore be drawn in several colourings, such as the same ship for each player.

The flags of `gamepane_sprite()` are these:

| Bits | Meaning |
|---|---|
| 0 to 4 | A scheme |
| 5 | Use that scheme instead of the frame's own |
| 6 | Flip left to right |
| 7 | Flip top to bottom |
| 8 and 9 | The scale, minus 1: 1 to 4 times |

Alpha ranges from 1 to 255, and 0 means opaque. A sprite file loaded with `GamePane_LoadSprites` must have 4 or 8 bits per pixel, and all its sprites together may use at most 15 colours. The pane holds up to 1024 frames, provided that the atlas has room.

## Tile layers

The pane has four tile layers, 0 to 3. A layer is a map of up to 128 by 64 cells, each containing one of 512 tiles of 8 by 8 pixels. A layer scrolls as a whole, and wraps at its map's size, so a scrolling background is drawn once and moved with one call per frame. Layer 3 is drawn first and layer 0 last, over it.

| C call | `GamePane_Tiles` reason | Purpose |
|---|---|---|
| `gamepane_define_tile(pixels)` | 0 | Defines a tile from 64 pixels. Returns its number |
| `gamepane_map(layer, w, h)` | 1 | Sets a layer's map size in cells, clears it and turns the layer on |
| `gamepane_cells(layer, x, y, w, h, tile)` | 2, 3 | Sets one cell, or fills a rectangle of cells. Tile -1 is none |
| `gamepane_row(layer, row, tiles, n)` | 6 | Sets a row of cells from a list |
| `gamepane_scroll(layer, x, y)` | 4 | Scrolls a layer, in pixels |
| `gamepane_layer(layer, on)` | 5 | Turns a layer on or off |

A tile's pixels use the colours of the pane, and colours 0 to 15 take the line colours of their line.

## Scenes

`gamepane_scene(n, over)`, the SWI `GamePane_Scene`, draws one of BOX's twelve backdrop scenes, 0 to 11, behind the picture, or none for -1. With `over` set, colour 0 of the index plane is a hole through which the scene shows. `!GamePane` draws the scene itself, and the program draws nothing for it.

## Line colours

`gamepane_colour_lines(i, bbggrr, line, last)` sets colour `i`, from 0 to 15, on the lines from `line` to `last`. A colour that changes down the pane makes a sky or a sea with one rectangle.

## Which languages have them

| Language | Sprites | Tiles | Scenes | Line colours |
|---|---|---|---|---|
| C, C++ | Yes | Yes | Yes | Yes |
| Lua | Yes | Yes | Yes | Yes |
| BCPL | Yes | By the SWIs | Yes | Yes |
| Dylan | Yes | Yes | By the SWIs | Yes |
| Common Lisp | By the SWIs | Yes | By the SWIs | Yes |
| Mojo | By the SWIs | By the SWIs | Yes | Yes |
| Python, Tcl, Scheme, Smalltalk | No | No | No | No |

"By the SWIs" means that the language's own module has no call for it, and a program calls the SWI instead.

The other languages' manuals state which they offer, and [Targets by language](../languages/01-targets-by-language.md#game-pane-programs) lists them.

## See also

- [Drawing a frame](02-drawing-a-frame.md)
- [The calls and their errors](05-the-calls-and-their-errors.md)

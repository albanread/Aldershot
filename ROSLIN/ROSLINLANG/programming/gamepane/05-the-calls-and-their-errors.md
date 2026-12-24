# The calls and their errors

This chapter lists the GamePane SWIs, the typed C calls, the escape stream and the errors, for reference. Each language's manual describes its own binding over them.

## The SWIs

The drawing SWIs take the pane's handle in R0, and accept any value, because a program has only one pane. The sound SWIs take no handle. Colours given as red, green and blue are &BBGGRR.

| Number | Name | Registers |
|---|---|---|
| &C0281 | `GamePane_Present` | R0 handle |
| &C0282 | `GamePane_Close` | R0 handle |
| &C0284 | `GamePane_Begin` | Out: R0 the block's address |
| &C0285 | `GamePane_Attach` | Out: R0 1, R1 the block's address or 0 |
| &C0286 | `GamePane_Clear` | R1 colour |
| &C0287 | `GamePane_Plot` | R1 x, R2 y, R3 colour |
| &C0288 | `GamePane_Rect` | R1 x, R2 y, R3 w, R4 h, R5 colour |
| &C0289 | `GamePane_Line` | R1 x0, R2 y0, R3 x1, R4 y1, R5 colour |
| &C028A | `GamePane_Colour` | R1 colour, R2 &BBGGRR, R3 line or -1, R4 last line |
| &C028B | `GamePane_Scene` | R1 scene, R2 bit 0 the canvas over it |
| &C028C | `GamePane_DefineSprite` | R1 width, R2 height, R3 the pixels, R4 scheme. Out: R0 frame |
| &C028D | `GamePane_LoadSprites` | R1 file name, R2 scheme. Out: R0 first frame, R1 count |
| &C028E | `GamePane_SpriteColour` | R1 scheme, R2 colour, R3 &BBGGRR |
| &C028F | `GamePane_Sprite` | R1 x, R2 y, R3 frame, R4 flags, R5 alpha |
| &C0290 | `GamePane_Text` | R1 x, R2 y, R3 string, R4 &BBGGRR, R5 scale. Out: R0 the x after the text |
| &C0291 | `GamePane_Input` | R1 INKEY number, or 1 for the next key. Out: R0 x, R1 y, R2 buttons, R3 held, R4 focus, R5 key |
| &C0292 | `GamePane_Tune` | R0 ABC text. Out: R0 tune |
| &C0293 | `GamePane_Music` | R0 tune, R1 bit 0 to loop. R0 -2 mutes the chips with R1 1, or unmutes them with R1 0. Any other negative R0 stops the music |
| &C0294 | `GamePane_Effect` | R0 effect, R1 parameter |
| &C0295 | `GamePane_Tiles` | R1 reason 0 to 6, as [Sprites, tiles and scenes](03-sprites-tiles-and-scenes.md#tile-layers) lists. R2 the layer for reasons 1 to 6 |
| &C0296 | `GamePane_Wait` | R0 handle |

`GamePane_Open`, &C0280, and `GamePane_Drawn`, &C0283, are named but have no handler.

## The typed C calls

`riscos_gamepane.h`, in the SDK, declares the calls. A program is linked with ROSLIN's library, `-lroslin`.

| Call | Purpose |
|---|---|
| `gamepane_attach()`, `gamepane_where()` | Attach, and report where the program runs: `GAMEPANE_CANVAS` in `!GamePane`, `GAMEPANE_GRAPHTASK` or `GAMEPANE_NONE` |
| `gamepane_begin()`, `gamepane_present()`, `gamepane_wait()` | The frame |
| `gamepane_clear()`, `gamepane_plot()`, `gamepane_rect()`, `gamepane_line()` | Drawing in colour numbers |
| `gamepane_colour()`, `gamepane_colour_lines()` | Palette entries |
| `gamepane_text()` | Text, at scale 1 to 8 |
| `gamepane_scene()` | A backdrop scene |
| `gamepane_define_sprite()`, `gamepane_sprite_colour()`, `gamepane_sprite()` | Sprites |
| `gamepane_define_tile()`, `gamepane_map()`, `gamepane_cells()`, `gamepane_row()`, `gamepane_scroll()`, `gamepane_layer()` | Tile layers |
| `gamepane_input()` | The pointer, the buttons, a held key and the next key |
| `gamepane_tune()`, `gamepane_music()`, `gamepane_effect()`, `gamepane_sound_off()` | Sound |
| `gamepane_close()` | Closes the pane, so that its window closes when the program ends |

When a program is not attached, the drawing calls do nothing, and `gamepane_input()` returns the pointer as -1, -1.

## The escape stream

A language that calls no SWIs writes each call as text on standard output: ESC `_`, `GP` and the call's name, its numbers separated by spaces, and ESC `\`. Numbers may be written in decimal, or in hexadecimal as `0xFF`.

| Name | Arguments |
|---|---|
| `Attach` | none |
| `Begin` | none |
| `Present` | none |
| `Clear` | colour |
| `Plot` | x y colour |
| `Rect` | x y w h colour |
| `Line` | x0 y0 x1 y1 colour |
| `Colour` | i bbggrr, then optionally the line and the last line. A line of -1 sets the whole pane |
| `Text` | x y bbggrr scale string |

A call longer than 2047 bytes is truncated. Text outside the calls is not drawn. Instead, `!GamePane` shows its last line in the window's status strip. A language that writes the stream reads its keys from standard input, where each key typed arrives as one byte.

## Errors

The error numbers lie in the SWI range.

| Number | Message or cause |
|---|---|
| &C0284 | `this program is not in a game pane: drag it onto !GamePane or !GraphTask` |
| &C0285 | `GamePane's sprites and tiles are !GamePane's: drag the program onto it`, in `!GraphTask`. Also a sprite or tile with no pixels or no size |
| &C0286 | `no room in the game pane's sprite atlas` |
| &C0287 | A sprite file that does not exist, cannot be read, is damaged, has the wrong depth or too many colours, or for which there is no room |
| &C0288 | `there is no sprite frame of that number` |
| &C0289 | The sound chips failed |
| &C028A | `the game pane has room for 64 tunes`, or a tune that is not ABC |
| &C028B | `there is no tune of that number` |
| &C028C | `there is no sound effect of that number` |
| &C028D | `a game pane has tile layers 0 to 3` |
| &C028E | `a game pane has room for 512 tiles` |
| &C028F | `GamePane_Tiles has no reason N` |

`!GamePane` itself reports `NAME is not a program GamePane can run.` for a file with no runner, and `NAME could not be started.` when the program cannot be started.

## Limits

| Item | Limit |
|---|---|
| Pane | 640 by 360 pixels |
| Sprites in a frame | 8192 |
| Characters of text in a frame | 4096 |
| Sprite frames | 1024 |
| Colour schemes | 32 of 16 colours |
| Tiles | 512 of 8 by 8 pixels |
| Tile layers | 4, each with a map of up to 128 by 64 cells |
| Scenes | 12 |
| Tunes | 64 |
| ABC text of a tune | 65,536 characters |
| Text in one call | 1024 characters, scale 1 to 8 |
| Keys queued | 64 |
| Frame rate | 60 a second |

## See also

- [What the game pane is](01-what-the-game-pane-is.md)
- [Drawing a frame](02-drawing-a-frame.md)

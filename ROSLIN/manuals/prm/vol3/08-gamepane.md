# The game pane

## Introduction and Overview

The *game pane* is a fixed screen of 640 by 360 pixels for games and small graphical programs. A program draws a frame into the pane, presents it, and waits for the next sixtieth of a second. It reads the keys and the pointer, and plays ABC tunes and sound effects on its own two sound chips. The pane has an indexed plane of colour numbers with a palette for each scan line (the *copper*), sprites from an atlas, four scrolling tile layers, text, and twelve backdrop scenes.

The game pane comes from BOX. ROSLIN provides it to programs as:

- typed calls, declared in `libriscos/riscos_gamepane.h` and defined in `libriscos/gamepane.c`, for C programs;
- the `GamePane_*` SWIs, a veneer over the typed calls, so that languages such as BBC BASIC, BCPL, Modula-2 and Lua use the same code;
- an *escape stream*, a text form of the drawing calls written on standard output, for the game pane modules of Python, Tcl, Scheme and Smalltalk.

A program runs in one of two places, its *run target*, chosen by `ROSLIN_TARGET`:

| Target | Where | What the calls do |
|---|---|---|
| `gamepane` | !GamePane | Draw on the canvas that !GamePane shows: 640 by 360, a colour number a pixel |
| `graphtask` | !GraphTask | Write VDU codes on standard output: MODE 28, with the pane in the screen's middle 360 rows and its colours set by VDU 19. Only the canvas calls work |
| anything else | none | `gamepane_attach()` fails |

!GamePane (`apps/gamepane/`) is a ROSAPPS application. Opened with no program, it waits for one, and its window reports this. BOX's game Galaxigans, played by the same engine, is the application !Galaxigans (`apps/galaxigans/`). A program dropped on !GamePane runs as a child process of its *child engine*, which shows the program's pane in the window. Where the machine has a GPU that it can use, the pane is drawn with it, and shown as a GPU layer where the display can show one (chapter *The presenter and the display*).

## Technical details

### How a program reaches the pane

```mermaid
flowchart TD
    Shell[Shell: the window]
    Child[Child engine]
    Canvas[(Canvas in shared memory)]
    Prog[The program]
    Soundd[soundd]
    Shell -->|open PATH| Child
    Child -->|page and damage| Shell
    Child -->|starts| Prog
    Prog -->|draws a frame| Canvas
    Canvas -->|rendered| Child
    Prog -->|sound ring| Soundd
```

*A program in !GamePane*

1. The shell sends the engine `open PATH`. The engine becomes the child engine.
2. The child engine creates the *canvas*, a shared-memory file `/tmp/gamepane-PID` (`struct gp_canvas`, `apps/gamepane/gpcanvas.h`), which holds the pane's whole state (the *block*), a key ring, the pointer and a pause word.
3. It starts the program with `ROSLIN_TARGET=gamepane` and `ROSLIN_GAMEPANE` set to the canvas's path. The program's standard input is a pipe from the child engine, and its standard output and standard error share another pipe to it. An executable file runs directly; a source runs under its language's runner, found as GraphTask finds it (chapter *GraphTask*).
4. The program calls `gamepane_attach()`, which maps the canvas and checks its magic.
5. Each frame, the program calls `gamepane_begin()`, draws, and calls `gamepane_present()`. The child engine sees the frame count change, renders the block, scales it into the window's page keeping its shape, and asks the shell to show it.
6. When the program's output ends, the last picture remains displayed. If the program closed its pane with `gamepane_close()`, the window closes too.

The child engine passes keys and the pointer to the program through the canvas, and also writes key codes 1 to 255 to the program's standard input.

### A frame

A program draws each frame in four steps:

1. `gamepane_begin()` starts the frame. The block's sequence word is made odd, and the sprite and glyph lists are emptied.
2. The drawing calls write the index plane, the palettes, the sprite and glyph lists and the tile maps.
3. `gamepane_present()` makes the sequence word even and tells the engine.
4. `gamepane_wait()` keeps the program to 60 frames a second. It sleeps until the next deadline, 16,666,667 ns after the last, and a program more than 6 frames behind has its deadline reset to the present.

While the pane's window is closed but the application has not quit, the canvas's `paused` word is set and the program stops in `gamepane_wait()`, using no processor time, until the window opens again. If the engine has ended, `gamepane_wait()` prints `The game pane has gone` on standard error and the program exits with status 1.

### Colours

Colours are numbers 0 to 255. They start as RISC OS's 256 colours (0 black, 255 white). A colour value is &BBGGRR. Colours 0 to 15 may differ on each line of the pane: `gamepane_colour()` with a line, and `gamepane_colour_lines()` over a range of lines, set them in the copper. With a scene and `over` set, colour 0 is a hole through which the scene shows.

### Rendering

The block is drawn in this order:

1. Black over the whole pane.
2. The scene, if one is chosen (0 to 11).
3. The index plane, colours 0 to 15 taken from the copper row of their line.
4. The tile layers, from layer 3 down to layer 0. A layer is drawn when it is on and its map is within 128 by 64 cells; scrolling wraps at the map size.
5. The sprites, in list order. Alpha below 1 blends; 1 or more is opaque.
6. The glyphs of text, each in its own colour.

A pixel is covered by a shape when its centre lies inside it. The GPU renderer agrees with the processor's to within 1/255 in each channel.

### Sprites and tiles

A sprite *frame* is a rectangle of colour numbers 0 to 15 in a 512 by 512 *atlas*, drawn with one of 32 *schemes* of 16 colours. Colour 0 is transparent. Frames are defined by `gamepane_define_sprite()`, or loaded from a RISC OS sprite file through GamePane_LoadSprites. The file has 4 or 8 bits a pixel and at most 15 distinct colours, which become colours 1 to 15 of the scheme, and where the mask is 0 the pixel is 0.

A *tile* is 8 by 8 colour numbers. There are 512 tiles and four layers, each with a map of up to 128 by 64 cells.

### Sound

A program's two sound chips run in its own process. One plays ABC tunes and the other the five effects, so that an effect never interrupts the tune. They stream to soundd through a shared ring, at 48 kHz, in chunks of 480 frames. After one second of silence the ring is released, and it is claimed again at the next sound call. While the pane's window is closed nothing is heard. The sound fades, and the chips stop so that a tune resumes where it stopped. If soundd cannot be reached, the chips run unheard. The sound calls work without a pane.

### Input

| Field | Meaning |
|---|---|
| `x`, `y` | The pointer on the pane, -1 when it is off it |
| `buttons` | 4 Select, 2 Menu, 1 Adjust |
| `held` | Whether the key of a negative INKEY number is held |
| `focus` | The pane has the input focus; always 1 |
| `key` | With *inkey* 1, the next key typed in the pane, or 0 |

The keys A to Z are converted to lower case, and up to 64 keys are queued. For an INKEY number from -1 to -128, `held` comes from the held keys that the shell reports when it can. Where the pane cannot tell, a key typed in the last quarter second counts as held, for the arrows, Space, Return, Escape and the letters. Under GraphTask the pointer is always -1, -1 and the buttons 0. `gamepane_focus()` says whether the pane really has the input focus.

### The GraphTask target

With `ROSLIN_TARGET=graphtask`, `gamepane_attach()` sends VDU 22,28 and the calls write VDU codes on standard output. The pane occupies screen rows 60 to 419. A colour call takes effect only for a negative line number. Sprites, tiles and scenes are not available. Their SWIs return error &C0285, and a scene call is ignored.

### The escape stream

A language without SWIs sends the drawing calls as text on its standard output. Each call is ESC `_`, `GP` and the call's name, then numbers separated by spaces, then ESC `\`. The numbers are read as C reads them (`strtol()` in base 0), so `0xFF` is accepted.

| Name | Arguments |
|---|---|
| `Attach` | none |
| `Begin` | none |
| `Present` | none |
| `Clear` | colour |
| `Plot` | x y colour |
| `Rect` | x y w h colour |
| `Line` | x0 y0 x1 y1 colour |
| `Colour` | i bbggrr, then optionally line and last |
| `Text` | x y bbggrr scale string |

A call longer than 2047 bytes is truncated. An ESC not followed by `_` is discarded, and the following character passes through as text. A sequence whose name does not start with `GP`, or names no known call, has no effect. Both the child engine and GraphTask apply the stream to a program's output.

### Limits

| Item | Limit |
|---|---|
| Pane | 640 by 360 pixels, fixed |
| Sprites in a frame | 8192 |
| Glyphs in a frame | 4096 |
| Sprite frames in a program | 1024 |
| Schemes | 32 of 16 colours |
| Tiles | 512 of 8 by 8 |
| Tile layers | 4, each map at most 128 by 64 cells |
| Scenes | 12 |
| Tunes in a program | 64 |
| ABC text | 65,536 characters |
| Text | 1024 characters, ended by any control character, scale 1 to 8 |
| Key queue | 64 keys |
| Frame rate | 60 a second |

## The calls

These are declared in `libriscos/riscos_gamepane.h`. A program has one pane, whose SWI handle is 1. When a program is not attached, every drawing call does nothing.

### `gamepane_attach()`

**Prototype**

```
enum { GAMEPANE_NONE, GAMEPANE_CANVAS, GAMEPANE_GRAPHTASK };
int gamepane_attach(void);
int gamepane_where(void);
```

**On exit**

Returns `GAMEPANE_CANVAS` in !GamePane, `GAMEPANE_GRAPHTASK` in !GraphTask, or `GAMEPANE_NONE` if the program is not in a pane. `gamepane_where()` returns the same value without attaching.

**Use**

Attaches to the pane the program was run in, resets it to 640 by 360 with the default palette and no scene, and presents an empty frame.

**Related calls**

`gamepane_close()`

### `gamepane_begin()`

**Prototype**

```
void gamepane_begin(void);
void gamepane_present(void);
void gamepane_wait(void);
```

**Use**

A frame is begun, drawn, then presented. `gamepane_wait()` keeps the program to 60 frames a second, and stops it while the pane's window is closed. Under GraphTask it flushes standard output first.

**Example**

```
if (gamepane_attach() == GAMEPANE_NONE) return 1;
for (int t = 0; ; t++) {
    gamepane_begin();
    gamepane_clear(0);
    gamepane_rect(t % 600, 160, 40, 40, 255);
    gamepane_present();
    gamepane_wait();
}
```

### `gamepane_clear()`

**Prototype**

```
void gamepane_clear(int colour);
void gamepane_plot(int x, int y, int colour);
void gamepane_rect(int x, int y, int w, int h, int colour);
void gamepane_line(int x0, int y0, int x1, int y1, int colour);
```

**Use**

Draw in the index plane with colour numbers. Coordinates are pane pixels, with (0, 0) at the top left. A line has at most 4096 steps.

### `gamepane_colour()`

**Prototype**

```
void gamepane_colour(int i, uint32_t bbggrr, int line);
void gamepane_colour_lines(int i, uint32_t bbggrr, int line, int last);
```

**Use**

Sets colour number *i* to &BBGGRR. *line* -1 sets it for the whole pane; a line of the pane sets colours 0 to 15 on that line only (!GamePane only; ignored in !GraphTask). `gamepane_colour_lines()` sets colours 0 to 15 on lines *line* to *last*, in !GamePane only.

### `gamepane_text()`

**Prototype**

```
int gamepane_text(int x, int y, const char *s, uint32_t bbggrr, int scale);
```

**On exit**

Returns the x coordinate after the text.

**Use**

Draws a string with its top left at *x*, *y*, in colour &BBGGRR, at scale 1 to 8. The string ends at any control character.

### `gamepane_scene()`

**Prototype**

```
void gamepane_scene(int scene, int over);
```

**Use**

Chooses the backdrop scene, 0 to 11, or -1 for none. With *over* set the canvas is drawn over it, colour 0 being a hole. !GamePane only.

### `gamepane_define_sprite()`

**Prototype**

```
int gamepane_define_sprite(int w, int h, const uint8_t *pixels, int stride, int scheme);
void gamepane_sprite_colour(int scheme, int c, uint32_t bbggrr);
int gamepane_sprite(int x, int y, int frame, unsigned flags, int alpha);
```

**On exit**

`gamepane_define_sprite()` returns the frame's number, or -1 outside !GamePane, for an empty sprite, after 1024 frames, or when the atlas has no room.

**Use**

`gamepane_define_sprite()` defines a frame of *w* by *h* pixels of colours 0 to 15 in the atlas, with scheme *scheme*. `gamepane_sprite_colour()` sets colour *c* of a scheme. `gamepane_sprite()` adds a frame to this frame's sprite list at *x*, *y*, with flags and an alpha from 1 to 255, or 0 for opaque. In the flags, bits 0 to 4 are a colour scheme, used if bit 5 is set, bit 6 flips the sprite in x, bit 7 flips it in y, and bits 8 and 9 are the scale less one. GamePane_Sprite's R4 and R5 are the same. It returns 0, or -1 if there is no such frame. !GamePane only.

### `gamepane_define_tile()`

**Prototype**

```
int gamepane_define_tile(const uint8_t *pixels);
void gamepane_map(int layer, int w, int h);
void gamepane_cells(int layer, int x, int y, int w, int h, int tile);
void gamepane_row(int layer, int row, const int32_t *tiles, int n);
void gamepane_scroll(int layer, int x, int y);
void gamepane_layer(int layer, int on);
```

**Use**

These calls define a tile from 64 pixels and return its number, set the size of a layer's map in cells, set a rectangle of cells or a row from *n* tile numbers, scroll a layer, and turn a layer on or off. Layers are 0 to 3. A tile number that has not been defined clears the cell. !GamePane only.

### `gamepane_close()`

**Prototype**

```
void gamepane_close(void);
```

**Use**

Closes the pane. The sound fades out, and the window closes when the program ends.

### `gamepane_tune()`

**Prototype**

```
int gamepane_tune(const char *abc);
int gamepane_music(int tune, int looping);
```

**On exit**

`gamepane_tune()` returns the tune's number (the same text gets the same number), -1 if the player cannot read it, or -2 if there are 64 tunes already. `gamepane_music()` returns 0, or -1 if there is no such tune.

**Use**

These calls give the chips a tune in ABC, and play it. A negative tune stops the music.

### `gamepane_effect()`

**Prototype**

```
int gamepane_effect(int effect, int param);
void gamepane_sound_off(int off);
```

**Use**

`gamepane_effect()` plays an effect: 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up, 4 the player's end. `gamepane_sound_off()` mutes the chips, which continue to run unheard.

### `gamepane_input()`

**Prototype**

```
struct gamepane_input {
    int x, y, buttons, held, focus, key;
};
void gamepane_input(int inkey, struct gamepane_input *in);
int gamepane_focus(void);
```

**On entry**

*inkey* is a negative INKEY number to test, or 1 to read the next key typed.

**Use**

`gamepane_input()` fills *in* as *Input* above describes. `gamepane_focus()` returns 1 if the pane has the input focus, 0 if it has not, and -1 if the program is in no pane or the pane has not said.

### The SWIs

### `GamePane_Attach` (&C0285)

**On exit**

R0 is 1. R1 is the block's address, or 0.

**ROSLIN**

The `GamePane_*` SWIs are a veneer over the typed calls. The drawing SWIs take the pane's handle in R0 and accept any value; the sound SWIs take no handle. A drawing SWI called when the program is not attached returns error &C0284 `this program is not in a game pane: drag it onto !GamePane or !GraphTask`, except GamePane_Close.

| Number | Name | Registers |
|---|---|---|
| &C0281 | GamePane_Present | R0 handle |
| &C0282 | GamePane_Close | R0 handle |
| &C0284 | GamePane_Begin | Out: R0 the block's address |
| &C0285 | GamePane_Attach | Out: R0 1, R1 the block's address or 0 |
| &C0286 | GamePane_Clear | R1 colour |
| &C0287 | GamePane_Plot | R1 x, R2 y, R3 colour |
| &C0288 | GamePane_Rect | R1 x, R2 y, R3 w, R4 h, R5 colour |
| &C0289 | GamePane_Line | R1 x0, R2 y0, R3 x1, R4 y1, R5 colour |
| &C028A | GamePane_Colour | R1 colour, R2 &BBGGRR, R3 line, R4 last line |
| &C028B | GamePane_Scene | R1 scene, R2 bit 0 canvas over |
| &C028C | GamePane_DefineSprite | R1 width, R2 height, R3 pixels, R4 scheme. Out: R0 frame |
| &C028D | GamePane_LoadSprites | R1 file name, R2 scheme. Out: R0 first frame, R1 count |
| &C028E | GamePane_SpriteColour | R1 scheme, R2 colour, R3 &BBGGRR |
| &C028F | GamePane_Sprite | R1 x, R2 y, R3 frame, R4 flags, R5 alpha |
| &C0290 | GamePane_Text | R1 x, R2 y, R3 string, R4 &BBGGRR, R5 scale. Out: R0 the x after |
| &C0291 | GamePane_Input | R1 INKEY number. Out: R0 x, R1 y, R2 buttons, R3 held, R4 focus, R5 key |
| &C0292 | GamePane_Tune | R0 ABC text. Out: R0 tune |
| &C0293 | GamePane_Music | R0 tune, R1 bit 0 loop. R0 -2 mutes (R1 1) or unmutes (R1 0); any other negative R0 stops |
| &C0294 | GamePane_Effect | R0 effect, R1 parameter |
| &C0295 | GamePane_Tiles | R1 reason 0 to 6, R2 the layer |
| &C0296 | GamePane_Wait | R0 handle |

GamePane_Tiles' reasons are: 0 define a tile from the 64 pixels at R2 (out R0 the tile); 1 set a layer's map size (R3, R4 cells); 2 set the cell at R3, R4 to tile R5 (-1 for none); 3 fill the rectangle R3, R4, R5 wide, R6 high with tile R7; 4 scroll a layer to R3, R4; 5 turn a layer on (R3 not 0) or off; 6 set row R3 from R5 tile numbers at R4, at most 128.

The errors are these:

| Number | Cause |
|---|---|
| &C0284 | The program is not in a game pane |
| &C0285 | Sprites and tiles under GraphTask; or a sprite or tile without pixels or size |
| &C0286 | No room in the sprite atlas |
| &C0287 | A sprite file that cannot be read, is damaged, has the wrong depth or too many colours, or does not fit |
| &C0288 | No sprite frame of that number |
| &C0289 | The sound chips failed |
| &C028A | 64 tunes already, or a tune that is not ABC |
| &C028B | No tune of that number |
| &C028C | No sound effect of that number |
| &C028D | A layer that is not 0 to 3 |
| &C028E | No room for another tile |
| &C028F | An unknown GamePane_Tiles reason |

## Variables

### `ROSLIN_GAMEPANE`

**Value**

An environment variable: the canvas's path, `/tmp/gamepane-PID`.

**Use**

Set by !GamePane's child engine for the program it runs, with `ROSLIN_TARGET=gamepane`.

### `ROSLIN_GP_CPU`

**Value**

An environment variable, set to anything.

**Use**

Keeps !GamePane's engine on the processor, without the GPU.

## Application notes

### One program, two targets

A program written with these calls runs in !GamePane with the whole of the pane, and in !GraphTask with the canvas calls only. A program that uses sprites or tiles tests the value `gamepane_attach()` returns and draws only with the canvas calls under GraphTask.

### Languages

C, C++, BBC BASIC, BCPL, Dylan, Forth, Lisp, Lua, Modula-2 and Mojo use the typed calls or the SWIs, whereas Python, Tcl, Scheme and Smalltalk write the escape stream. Volume 5 describes the language runtimes and their bindings.

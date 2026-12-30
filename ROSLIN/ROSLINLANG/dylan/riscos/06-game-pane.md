# The game pane

`!GamePane` runs a program in its own window, of 640 by 360 pixels, which is drawn 60 times a second. A Dylan program draws there with the library `gamepane`. Its calls are the same ones that a C program makes, through libriscos, so a game in Dylan runs as fast and looks the same.

The game Spindrift, in `!Spindrift`, is written in Dylan with this library. Its source is in the application, and it is worth reading.

## Running a program in the pane

Drop the program's source on `!GamePane`'s icon or window. `!GamePane` passes it to `!Dylan`, which compiles it and runs it there. An application runs its source the same way from its `!Run` file:

```
Run <GamePane$Dir>.!RunImage <Obey$Dir>/Game,a88
```

When it is run in any other way, for example by `*Dylan`, the program is not in a pane. `gp-attach` then returns `#f`, and the other calls must not be made.

## A game

```
Module: dots

define library dots
  use dylan;
  use gamepane;
end library;

define function main () => ()
  if (gp-attach() = #"canvas")
    let x = 320;
    until (gp-held?(-113))                    // Escape
      if (gp-held?(-26)) x := x - 2 end;      // Left
      if (gp-held?(-122)) x := x + 2 end;     // Right
      gp-begin();
      gp-clear(0);
      gp-rect(x - 8, 170, 16, 16, 255);
      gp-text(8, 8, "LEFT AND RIGHT MOVE IT", #xFFFFFF);
      gp-present();
      gp-wait();
    end until;
    gp-close();
  else
    format-out("Drop me on !GamePane.\n");
  end if;
end function main;
```

A frame is begun, drawn, presented, and then the program waits for the next one.

## The calls

### The pane

| Function | |
|---|---|
| `gp-attach()` | `#"canvas"` in `!GamePane`, `#"graphtask"` in `!GraphTask` (where only the drawing calls work), or `#f` |
| `gp-begin()`, `gp-present()`, `gp-wait()` | begin a frame, show it, wait for the next of 60 a second |
| `gp-close()` | close the pane |

### Drawing

A colour is a number from 0 to 255. These are initially RISC OS's 256 colours, in which 0 is black and 255 white. Text is given its colour as `#xBBGGRR`.

| Function | |
|---|---|
| `gp-clear(C)` | the whole pane in colour C |
| `gp-plot(X, Y, C)`, `gp-rect(X, Y, W, H, C)`, `gp-line(X0, Y0, X1, Y1, C)` | a pixel, a rectangle, a line. 0, 0 is the top left |
| `gp-colour(I, BBGGRR, line: L, last: M)` | sets colour I. Without `line:` it applies to the whole pane, and with it only to lines L to M (colours 0 to 15) |
| `gp-text(X, Y, TEXT, BBGGRR, scale: S)` | text with its top left at X, Y, at scale 1 to 8. It returns the x after the text |

### Sprites and tiles

A sprite is a frame of pixels in colours 0 to 15 of a scheme, in which 0 is transparent. There are 32 schemes, each of 16 colours.

| Function | |
|---|---|
| `gp-define-sprite(W, H, PIXELS, scheme: S)` | creates a frame from a sequence of W × H colour numbers, row by row. It returns the frame's number, or `#f` |
| `gp-sprite-colour(S, C, BBGGRR)` | sets colour C of scheme S |
| `gp-sprite(X, Y, FRAME, scheme: S, flip-x: B, flip-y: B, scale: N, alpha: A)` | draws a frame in this frame with its top left at X, Y. `scheme:` gives it another scheme's colours |
| `gp-define-tile(PIXELS)` | creates an 8 × 8 tile from 64 colour numbers |
| `gp-map(L, W, H)`, `gp-cells(L, X, Y, W, H, TILE)`, `gp-scroll(L, X, Y)`, `gp-layer(L, ON?)` | a tile layer's size, its cells, how far it is scrolled, whether it is shown |

Spindrift draws one bubble as a sprite and gives each colour of bubble its own scheme.

### Input

| Function | |
|---|---|
| `gp-held?(N)` | whether the key of INKEY number N is held: -26 Left, -122 Right, -58 Up, -42 Down, -99 Space, -113 Escape, -1 Shift |
| `gp-next-key()` | the next key typed in the pane, or `#f` |
| `gp-pointer()` | the pointer's x and y on the pane (-1 when it is off it) and its buttons: 4 Select, 2 Menu, 1 Adjust |

### Sound

The pane has two sound chips. One plays tunes and the other plays five effects, so an effect never interrupts the tune. Nothing is heard while the window is closed.

| Function | |
|---|---|
| `gp-tune(ABC)` | a tune written in ABC notation. It returns its number, or a negative number if it cannot be read |
| `gp-music(TUNE, loop?: B)` | plays a tune, and `gp-music(#f)` stops the music |
| `gp-effect(N, 0)` | an effect: 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up, 4 the player's end |
| `gp-sound-off(B)` | mutes the chips, or restores their sound |

## Game controllers

The library `gamepad` reads Xbox, PlayStation, Nintendo and other controllers. Any program may read the controllers, including one that is not in a pane. [Game controllers](../../programming/gamepane/06-game-controllers.md) describes the controllers, the buttons and when a controller types keys instead.

| Call | Returns |
|---|---|
| `gamepad-count()` | how many are connected |
| `gamepad-event()` | what has been connected or disconnected since the program last asked, one event a call: `#"came"` or `#"gone"`, and the slot, or `#f` when there is nothing more |
| `gamepad-read(slot: 0)` | a reading of slot 0 to 3, or without a slot a reading of every controller as one, or `#f` when none is connected |
| `gamepad-held?(pad, $pad-south)`, `gamepad-pressed?(pad, $pad-south)` | whether a button is held, and whether it was pressed since the program's last read |
| `pad.pad-lx`, `pad-ly`, `pad-rx`, `pad-ry` | the sticks, -1.0 to 1.0, where right and up are positive |
| `pad.pad-lt`, `pad-rt` | the triggers, 0.0 to 1.0 |
| `gamepad-rumble(STRONG, WEAK, MS)`, `gamepad-release()` | shakes it; the program has finished with them for now |

## The game kit

`use gamekit;` provides what every ROSLIN game shares, so a game in Dylan behaves as one in C or C++ does:

| Function | |
|---|---|
| `kit-arguments(GAME)` | the program's arguments, or, when it has none (as in the pane), the words of the system variable GAME$Args |
| `kit-seed(ARGS)` | the seed: `-seed N`, otherwise the system variable `SampleSeed`, otherwise the time. `kit-rand(N)` is then a number from 0 to N - 1, the same in every language |
| `make(<kit-input>)`, `kit-next-step`, `kit-from-pane(IN, KEYS)`, `kit-held?`, `kit-pressed?` | the keys of a step, by their internal numbers (`$key-space`, `$key-left` ...): held, or pressed in this step |
| `kit-from-pad(IN, across?: B)` | adds a game controller to those keys: the D-pad and the left stick are the arrows, the south button and the right trigger Space, east, west and the left trigger X, a shoulder button Shift, Start P and Return, and Back Escape. With `across?:` the stick is Left and Right only |
| `kit-letter-wheel(IN, LETTER)` | a letter chosen with the arrows, for a name in the score table. It returns the letter, where A is 0, and `#"take"`, `#"back"` or `#f` |
| `kit-read-replay(FILE)`, `kit-replay-apply(R, IN, STEP)` | a replay: the keys of each step, read from a file |
| `make(<kit-recorder>)`, `kit-record-step`, `kit-write-replay` | a game's keys, written as a replay |
| `$fnv-start`, `kit-fnv-byte(H, B)`, `kit-fnv-int32(H, N)`, `kit-hex8(H)` | the hash a headless run prints |
| `kit-read-scores(GAME, FIRSTS)`, `kit-place`, `kit-add-score`, `kit-write-scores(GAME, TABLE)` | the table of ten scores in `Choices:Games.GAME.Scores` |
| `kit-sound-on?()` | false when the system variable `Games$Sound` is `off`, in which case call `gp-sound-off(#t)` |
| `kit-music-on?()`, `kit-keep-music(ON?)` | the player's choice of music, one for every game, in `Choices:Games.Music`. A game with a tune that goes round turns it off and on with M (`$key-m`), and still makes its effects |

A game is written as steps. A step changes the game from the keys of that step alone, and drawing only reads it. The same keys therefore give the same game, in the pane or with no pane at all, and a test can play a replay as fast as the machine allows. Spindrift is written in this way.

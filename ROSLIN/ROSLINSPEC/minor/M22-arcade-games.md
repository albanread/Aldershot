# M22 Arcade games: Reefhawk, Hivebane, Galaxigans, Lamplighter, Puttlewick and Daredown

ROSLIN carries three arcade games that play inside [the game pane](M07-gamepane.md), and three that are applications of their own: pinball on three tables, !Lamplighter ([section 3.8](#38-lamplighter)), crazy golf, !Puttlewick ([section 3.9](#39-puttlewick)), and stunt cars, !Daredown ([section 3.10](#310-daredown)). !Reefhawk is a vertically scrolling air combat game set over the Pacific in the 1940s. !Hivebane is a side-scrolling shooter set in a dead star system. Both are ROSLIN's own games, written in C for the game pane. !Galaxigans is BOX's space shooter, played by the game pane's own engine. !Blightward, a hover game, is ROSLIN's own too, but runs on [ROSAPPS](../key/K14-rosapps.md) and not in the pane; its requirements are in [section 4.1](#41-blightward). [Tidewind](M15-games-scenes.md#31-tidewind-started-from-the-filer), BOX's platform game, is built the same way as Reefhawk and Hivebane and is specified with the scene presenters.

## 1. Purpose

This document specifies how Reefhawk and Hivebane are built, started and tested, what they offer the user, and what they keep in the user's Home. It names !Galaxigans and says where it is specified. The game pane itself, its SWIs, its canvas, its input and its sound chips, is specified in [the game pane](M07-gamepane.md) and is not repeated here.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `apps/reefhawk/DESIGN.md` | 253 | Reefhawk's game design: the screen, controls, weapons, enemies, stages, scoring |
| `apps/reefhawk/src/` | about 11,600 | The game in C11: `main.c`, `game.c`, `actors.c`, `ships.c`, `boss.c`, `world.c`, `hud.c`, `draw.c`, `input.c`, `sound.c`, `scores.c`, `maths.c`, `rh_roslin.c`; the generated `rh_art.h` and `rh_stages.h` |
| `apps/reefhawk/tools/` | | `mkart.py` (1043), `rhships.py` (660), `shipsheet.py` (75), `mkstages.py` (661), `rhtiles.py` (380), `rhraster.py` (305), `rhpng.py` (22): the art and stage generators |
| `apps/reefhawk/tests/sim.c`, `simpane.c` | 219, 183 | The game on the build machine with a stand-in for the pane; frame pictures |
| `apps/reefhawk/reefhawk.mk` | 44 | The build rules |
| `apps/reefhawk/app/` | | `!Boot,feb`, `!Run,feb`, `!Help,fff` |
| `apps/reefhawk/CREDITS.md` | 32 | Where every part came from |
| `apps/hivebane/DESIGN.md` | 216 | Hivebane's game design |
| `apps/hivebane/src/` | about 9,800 | The game in C11: `main.c`, `game.c`, `player.c`, `shots.c`, `enemies.c`, `boss.c` and its four bosses `boss_shellmaw.c`, `boss_wyrm.c`, `boss_warden.c`, `boss_heart.c`, `world.c`, `hud.c`, `draw.c`, `input.c`, `sound.c`, `scores.c`, `maths.c`, `hb_roslin.c`; the generated `hb_art.h` and `hb_stages.h` |
| `apps/hivebane/tools/` | | `mkart.py` (814), `hbsculpt.py` (297), `hbboss.py` (529), `mkstages.py` (614), `hbtiles.py` (282) |
| `apps/hivebane/tests/sim.c`, `simpane.c` | 464, 179 | As Reefhawk's |
| `apps/hivebane/hivebane.mk` | 44 | The build rules |
| `apps/hivebane/app/` | | `!Boot,feb`, `!Run,feb`, `!Help,fff` |
| `apps/hivebane/CREDITS.md` | 23 | Where every part came from |
| `apps/lamplighter/` | | Lamplighter, three pinball tables on ROSAPPS in C++20: `DESIGN.md`, `src/` (`game.cpp` the physics and rules, `pilot.cpp`, `art.cpp`, `parts.h`, `sea.cpp`, `rail.cpp` and `font.cpp` the painted pictures, `draw.cpp` a frame, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `tests/`, `app/`, `lamplighter.mk` |
| `apps/puttlewick/` | | Puttlewick, crazy golf on ROSAPPS in C++20: `src/` (`hole.cpp` a hole's file and its ground, `ball.cpp` the physics, `round.cpp` the rules, `scene.cpp` a hole's picture, `draw.cpp` a frame, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `holes/`, `tests/` (with the simulator, `solve.cpp`), `app/`, `puttlewick.mk` |
| `apps/daredown/` | | Daredown, stunt cars on ROSAPPS in C++20: `src/` (`course.cpp` a stunt's file and its ground, `run.cpp` the car and the rules, `scene.cpp` the models and surfaces, `render.cpp` the processor's painter, `show.cpp` a frame, `block.cpp` a frame for the graphics processor, `game.cpp` the front end, `sfx.cpp` and `sfxout.cpp` the sound, `pilot.cpp` hands for the simulator, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `stunts/` a file for each, `tests/`, `app/`, `daredown.mk` |
| `apps/galaxigans/` | | `AppConfig`, `Boot,feb`, `Run,feb`: !Galaxigans as a ROSAPPS application |

The following terms are used throughout.

- The **pane** is the game pane's 640 x 360 indexed-colour picture, which `!GamePane` shows in a window. See [game pane](../glossary.md#g).
- A **stage** is one level of a game: a scrolling map, its waves of enemies and a boss at its end.
- A **round** is one pass through a game's four stages. After the fourth stage the game goes round again, harder.
- The **autopilot** is the game playing itself. It flies the title screen's demonstration and the host simulations.

## 2. Context

Reefhawk and Hivebane are built as [Tidewind](M15-games-scenes.md#31-tidewind-started-from-the-filer) is: static 32-bit-clean Linux programs, linked with `libriscos/lowmem.c` (see [the SWI layer](../key/K05-swi-layer.md)), that draw through the `GamePane_*` SWIs that `libriscos/gamepane.c` provides over the canvas `!GamePane` gives them. Their tunes and effects play on the pane's two emulated sound chips through soundd.

```mermaid
flowchart LR
    Filer["Filer"] -- "!Run" --> L["Reefhawk,fe6 or Hivebane,fe6"]
    L -- "posix_spawn, args in an environment variable" --> GP["!GamePane"]
    GP -- "ROSLIN_TARGET=gamepane" --> G["the same program: the game"]
    G -- "GamePane_* SWIs" --> Canvas["the pane's canvas"]
    G -- "GamePane_Music, GamePane_Effect" --> Soundd["soundd"]
    G -- "OS_File" --> Scores["Choices: the high scores"]
```

!Galaxigans is different. It is a [ROSAPPS](../key/K14-rosapps.md) application whose engine is the game pane's own engine, `Engine-<cpu>`, which plays BOX's Galaxigans compiled unchanged. Its `AppConfig` names it, gives it a plain window and no file types, and its `!Run` asks for a 4000K slot. Its start-up and its frames are specified in [the game pane](M07-gamepane.md#31-starting-gamepane-bare).

## 3. Behaviour

### 3.1 Starting from the filer

The two games start in the same way. The steps for Reefhawk are these; Hivebane's are the same with its own names.

1. The user double-clicks `!Reefhawk`. Its `!Run,feb` sets `Reefhawk$Dir`, runs `IconSprites` on its sprites and runs `<Reefhawk$Dir>.Reefhawk %*0`.
2. `lowmem.c`'s `main()` runs `ro_main()` on a stack below 2 GB.
3. When `ROSLIN_TARGET` is not `gamepane`, `ro_main()` looks for `!GamePane`: first `<GamePane$Dir>/!RunImage`, read with `OS_ReadVarVal` and converted with `ro_host_path()`, then `!GamePane` beside the game's own application directory. With neither, it prints "Reefhawk is played in !GamePane, and there is no !GamePane to be found" and returns 1.
4. It unsets `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW`. It joins its arguments with spaces into `REEFHAWK_ARGS` (`HIVEBANE_ARGS` for Hivebane), in at most 512 bytes, or unsets the variable when there are none.
5. It starts `!GamePane` with `posix_spawn()` and the arguments {`!GamePane`'s `!RunImage`, its own path}, and returns 0. If the spawn fails, it prints "!GamePane could not be started" and returns 1.
6. `!GamePane` runs the program again with `ROSLIN_TARGET=gamepane`. If it has no arguments and the variable is set, `ro_main()` splits the variable at spaces into at most 30 words, unsets it and calls `rh_main()` (`hb_main()`) with them. Otherwise it calls the game's main with its own arguments.

### 3.2 The game loop

The game's main opens the pane, runs at 60 frames a second, paced by `GamePane_Wait`, and closes the pane with `GamePane_Close` when it ends. Positions are kept in integers, and sines come from a table, so that a game played by the autopilot runs the same on both processors.

The keys are read by their negative INKEY numbers, and a game controller by `apps/gamekit/gk_pad.h`, through the `Gamepad_` SWIs ([M34](M34-game-controllers.md)). Its stick flies the craft by as much as it is pushed, and it shakes when the craft is lost. The title names the buttons of the controller connected. A game does not open `/dev/input` itself.

| Key | Controller | Reefhawk | Hivebane |
|---|---|---|---|
| Cursor keys, W A S D | Left stick, D-pad | Fly | Fly |
| Z or Space | South (A, Cross), right trigger | Fire; hold to keep firing | Fire; hold to fill the burst gauge |
| X or Ctrl | The other three, shoulders, left trigger | Loop, to evade | Change the wisps' formation |
| P or Return | Start | Pause | Pause |
| Escape | Back | Leave the game, after asking | Leave the game, after asking |

The title shows a menu of Start, High scores, How to play, Credits and Quit. Left alone for 30 seconds it shows the high scores and then a demonstration flown by the autopilot. Each stage starts with a card that names it, and nothing attacks while the card is up and for a short time after.

### 3.3 Reefhawk

Reefhawk's playfield is the middle 384 pixels of the pane, with a cockpit panel on each side for the score, the lives, the loops, the weapons, the stage's objective and a boss's damage bar. The sea, the land and the details on the land are the pane's tile layers, with sprites above them. The four stages are Reef Patrol, Jungle Strip, Fleet Screen and Iron Lagoon, each with an objective and a ship or aircraft as its boss. Ships cross the screen from left to right along lanes of clear sea. `tools/mkstages.py` refuses to write a stage where a ship would touch land. The turrets of a destroyer, a cruiser and the ship bosses aim, fire and are put out one by one, and a ship that has lost enough of them sinks. `apps/reefhawk/DESIGN.md` gives the weapons, the enemies, the stages and the scoring in full.

### 3.4 Hivebane

Hivebane's playfield is the whole width of the pane and its top 336 lines, with a strip of 24 lines below for the score, the lives, the gun, the wisps, the burst gauge and the high score. Its four tile layers are far stars, a backdrop, the solid walls and the walls' details in front. The stage scrolls one pixel a frame. A layer's map is 128 cells wide and repeats, and the stage is streamed into it a column at a time. Whether a wall pixel is solid comes from its tile's own 64-bit mask. The four stages are Cinder Belt, Hollow Moon, Drowned Ark and The Choir. 

Each stage ends with a boss: Shellmaw, the Burrow Wyrm, the Warden and The Heart. Each has three phases, marked on its strength bar, and a weak place that is open only at times. A place about to be struck is marked for 60 frames or more first, and a safe place is always in reach. One opening takes only so much damage, so a strong gun shortens a fight and never skips a phase. `apps/hivebane/DESIGN.md` gives the rest.

### 3.5 High scores

Each game keeps its ten best scores as text in the user's Home: `Choices:Reefhawk.Scores` and `Choices:Hivebane.Scores`, a line each with the score, the stage reached, a word of flags and three letters. It reads the file with `OS_File` 17 and 16. It writes it by making `<Choices$Write>.Reefhawk` (or `.Hivebane`) with `OS_File` 8 and saving the text with `OS_File` 10 as type &FFF. A file that is not of the expected form is ignored, and the table starts again from its first scores.

### 3.6 Art, stages and tunes

All art is made by the games' own tools. The tools are not run by the build. Their output, `rh_art.h` and `rh_stages.h`, and `hb_art.h` and `hb_stages.h`, is kept in git.

- Reefhawk's `mkart.py` draws every tile and sprite. Its aircraft are low-polygon models rendered from above by its small software renderer, `rhraster.py`, so that banking and the loop are real rotations. Its ships are models too, drawn from the side by `rhships.py` with their own shadows, whole and going down. Hivebane's `mkart.py` uses the same renderer for models seen from the side; its bosses are modelled in `hbboss.py` and lit and drawn by `hbsculpt.py`, and pictures larger than 32 lines are cut into bands to fit the pane's sheet.
- Each game's `mkstages.py` writes its four stages' maps, waves and targets.
- The tunes are written in ABC in each game's `sound.c`. Music plays on one chip and effects on the other, so that an effect never cuts the tune.

Both games are under Apache-2.0, and their `CREDITS.md` says that nothing in them was taken from elsewhere.

### 3.7 The build

`reefhawk.mk` and `hivebane.mk` compile each source with `zig cc` for the musl target, with `-fno-PIE`, `-funsigned-char` and `-ffp-contract=off`, against RISC_OSLib's headers and BOX's `gamepane.h`. They link the objects with `lowmem.o` and libriscos statically, without PIE. They copy `!Boot`, `!Run` and `!Help` into the application directory, copy `CREDITS.md` as `Credits,fff`, and add the vector icon with `tools/appicons.py`. The games are built for Linux only. For the host, each makefile also builds a simulator, `reefhawksim` or `hivebanesim`, from the same sources without the ROSLIN launcher, with `tests/sim.c` standing in for the pane.

### 3.8 Lamplighter

!Lamplighter is a pinball table: a Victorian street at dusk, whose eight gas lamps the ball lights, and then a night with three balls and doubled scores. It is not played in the game pane. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine, so that it is drawn at the window's own size. `apps/lamplighter/DESIGN.md` gives the table, the rules and the scores in full.

It has three tables. Lightkeeper is a lighthouse in a storm, with a whirlpool that catches the ball and a beam in which a shot pays double. Signalman is a railway: a train crosses the table by itself, and its van takes a ball in and carries it to the other station; a wagon is knocked up a siding by the ball. The title names the three in a row. A click on a name turns to that table; an arrow key, ADJUST or a controller's shoulder button turns to the one beside it. A table is a `Layout` (`src/game.h`): where its things stand. The physics, the frame and the synthesiser are the same for all.

- **The step.** The engine steps the game 60 times a second by the clock, at most four steps at once. The physics runs in twelve parts of a step, in IEEE doubles compiled with `-ffp-contract=off`, and calls only `sqrt` from the maths library, so a recorded game plays the same on both processors.
- **The picture.** The table and its back glass are painted once for each size of page, from distances and numbers; there are no picture files. For each frame the engine adds up the light of 55 lamps on a grid, multiplies the picture by it, and draws the balls, flippers and targets. It draws only the squares of 32 pixels that changed, and says the box round them as `damage`. It does not write the page again until the shell says `shown`. The processor draws everything.
- **The input.** The keys come as `held` lines, the mouse's buttons as `press` and `release`: Select is the left flipper and the plunger, Adjust the right flipper. A controller is read through [the controllers' library](M34-game-controllers.md) while the window has the input. The engine says `focus`, and pauses when the window loses the input or is hidden.
- **The sound.** A synthesiser in the engine makes every sound from its modes and filtered noise. A thread streams it to soundd through a ring in a shared buffer, 30 ms ahead, and takes the ring away after a second of silence. It does not start when `Games$Sound` is `off`.
- **The scores** are the game kit's ten lines in `Choices:Games.Lamplighter.Scores`, `Choices:Games.Lightkeeper.Scores` and `Choices:Games.Signalman.Scores` (`docs/GAMEKIT.md` 5).
- **Headless.** `Engine-<cpu> -headless` plays the autopilot or a replay without a window and prints one line with the score and a hash. `Lamplighter$Args` takes `-seed`, `-table`, `-demo`, `-score` and `-state`.

### 3.9 Puttlewick

!Puttlewick is crazy golf seen from overhead, on two courses of nine holes, The Sea Front and The Pleasure Gardens, for one to four players. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine, as Lamplighter is, and its stepping, its use of the page, its controller and its sound are done in the same way. `docs/PUTTLEWICK.md` gives the design, the rules and the form of a hole's file.

- **A hole** is a text file. The application's `Holes` has a directory for each course, up to four, with a file for each hole: outlines, ground, rises, walls, what moves, and the simulator's proof that it can be made in its par. The physics and the painter read the same lines. The engine finds the directory beside its own program.
- **The ball.** The physics runs in eight parts of a step, in IEEE doubles compiled with `-ffp-contract=off`, with only `sqrt` and `floor` from the maths library.
- **The picture.** Each hole is a map of heights and colours, lit by one low sun with its shadows, and painted once for each size of page. The next hole is painted on another thread while one is played. A frame draws only the squares of 32 pixels that changed.
- **The input.** A stroke is one drag: `press`, `drag` and `release`. The keys and a controller aim too.
- **The best rounds** are the game kit's ten lines in `Choices:Games.Puttlewick.Scores`, the fewest strokes first. Each further course has its own, in a directory there with the course's name.
- **Headless.** `Engine-<cpu> -headless` plays a replay, the holes' proofs or careless hands, and prints one line with the card and a hash. `Puttlewick$Args` takes `-state`, `-course`, `-hole`, `-demo` and `-record`.

### 3.10 Daredown

!Daredown is fifteen stunts for one car, each harder than the last, seen in 3D from behind. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine, as Lamplighter is, and its stepping, its controller and its sound are done in the same way. `docs/DAREDOWN.md` gives the design, the rules and the form of a stunt's file.

- **A stunt** is a text file in the application's `Stunts`: the track, what stands on it and what moves, what must be done, and a recorded run that does it with three stars. The physics and both painters read the same lines.
- **The car.** One stiff body on four springs, in eight parts of a step, in IEEE doubles compiled with `-ffp-contract=off`, with only `sqrt` and `floor` from the maths library.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Daredown-gl`. The helper makes the stunt's scene from its text with the engine's own source; a frame is a block in the shared buffer with what moves, the smoke and the changed cards. The helper checks every count and length in it.
- **The picture by the processor** is drawn where there is no graphics processor, or when a frame has not been shown for a second and a half. It uses up to six threads, and fewer dots when it is too slow.
- **What is kept** is each stunt's best time, stars, score and quickest run, in `Choices:Games.Daredown.Best`.
- **Headless.** `Engine-<cpu> -headless` plays a stunt's recorded run, a replay or careless hands, and prints one line with the result and a hash. `Daredown$Args` takes `-state`, `-stunt`, `-demo`, `-cpu` and `-record`.

## 4. Requirements

- **M22-R01** `Reefhawk,fe6` and `Hivebane,fe6` shall run the game when `ROSLIN_TARGET` is `gamepane`, and shall otherwise start `!GamePane` with their own path as the program and exit. (HLD-R01)
- **M22-R02** A game shall pass its command-line arguments to the copy that `!GamePane` runs through `REEFHAWK_ARGS` or `HIVEBANE_ARGS`.
- **M22-R03** A game shall unset `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW` before it starts `!GamePane`.
- **M22-R04** A game shall return 1 with a message on standard error when no `!GamePane` can be found or started.
- **M22-R05** A game shall be built as a static 32-bit-clean program for `aarch64` and `x86_64`. (HLD-R15, HLD-R27)
- **M22-R06** A game shall draw only through the game pane's SWIs, in its own process. (HLD-R08)
- **M22-R07** A game shall read input only through the keys the Wimp gives it, and shall not open an input device.
- **M22-R08** A game shall keep its high scores in the user's Choices, and shall ignore a scores file that is not of the expected form.
- **M22-R09** A game's play shall use integer arithmetic only, so that a recorded game plays the same on both processors.
- **M22-R10** A game's art, stages and tunes shall be made by its own tools or written for it, and the build shall not need the tools.
- **M22-R11** Lamplighter shall give the same score and hash for the same seed and keys on `aarch64` and `x86_64`. (HLD-R27)
- **M22-R12** Lamplighter shall draw only what changed, and shall not write the page between `damage` and `shown`.
- **M22-R13** Lamplighter shall make no sound when `Games$Sound` is `off`.
- **M22-R24** Puttlewick shall give the same card and hash for the same replay on `aarch64` and `x86_64`. (HLD-R27)
- **M22-R25** Each hole that Puttlewick is given with shall carry a proof that it can be made in its par, which the suites play.
- **M22-R26** In Puttlewick no stroke shall take the ball off the green or leave it moving for more than 30 seconds.
- **M22-R27** Puttlewick shall draw only what changed, shall not write the page between `damage` and `shown`, and shall make no sound when `Games$Sound` is `off`.
- **M22-R28** Lamplighter shall keep a table of scores for each of its pinball tables.
- **M22-R29** Lamplighter's title shall name every table it has, and a click on a name shall turn to that table without starting a game.
- **M22-R30** Daredown shall give the same result and hash for the same run on `aarch64` and `x86_64`. (HLD-R27)
- **M22-R31** Each stunt that Daredown is given with shall carry a recorded run that does it with three stars, which the suites play.
- **M22-R32** Each act of Daredown shall be harder than the one before it for the simulator's unsteady hands.
- **M22-R33** No driving in Daredown shall take the car out of the world, or leave a run without an end.
- **M22-R34** When a run is lost, Daredown shall say why.
- **M22-R35** Daredown shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R36** Daredown shall not write the page between `damage` and `shown`, and shall make no sound when `Games$Sound` is `off`.

### 4.1 Blightward

!Blightward (`apps/blightward/`) is specified by its own design, `apps/blightward/DESIGN.md`. These requirements state what its learner level and its flight assist shall do. M22-R01 to M22-R13 are not about it.

- **M22-R14** Blightward's title shall offer the learner level and the ordinary game, and shall let the user choose and start either by the pointer or by the keys.
- **M22-R15** While a lesson of the learner level is not yet done, Blightward shall show the lesson's hint, and shall bring on no enemy before the lessons of flying, firing, landing and refuelling are done.
- **M22-R16** When a Skiff is lost in the learner level, Blightward shall give the player another, whatever number have been lost.
- **M22-R17** Blightward shall not put a learner level's score in the table of scores.
- **M22-R18** While the flight assist is on and there is fuel, Blightward shall change the player's tilt and thrust where they would crash the Skiff into the ground or the sea, and shall leave the player's heading and gun alone.
- **M22-R19** When the user presses A, or chooses the flight assist at the title, Blightward shall turn the assist on or off, and shall show on the page whether it is on.
- **M22-R20** When the flight assist is turned on or off for the ordinary game, Blightward shall keep that in the user's Choices and use it the next time it starts.
- **M22-R21** When a stage of the ordinary game is cleared in which the flight assist flew, Blightward shall pay half the stage's bonus.
- **M22-R22** Blightward shall handle more gently in stages 1 to 3 than in stage 4, each stage being harder than the one before it.
- **M22-R23** A run of Blightward without a window, given the same arguments, shall print the same line on both processors.

## 5. Interfaces

### 5.1 Provided

| Program | Purpose |
|---|---|
| `!Reefhawk.Reefhawk,fe6`, `!Hivebane.Hivebane,fe6` | The games. Outside a pane they start `!GamePane`. |
| `reefhawksim`, `hivebanesim` | The games on the build machine, with a stand-in for the pane |
| `!Galaxigans` | BOX's Galaxigans, on the game pane's engine |

The games take these options, from the command line or the environment variable: `-stage N`, `-boss`, `-demo`, `-auto`, `-lives N`, `-quiet`, `-safe`, `-time S`, `-frames N`, `-trace` and `-over N`. Reefhawk also takes `-nofire`, which makes the autopilot hold its fire, and `-seed N`, another flight of the same stage. They exist for the tests and for pictures.

### 5.2 Used

| Component | What is used |
|---|---|
| [The game pane](M07-gamepane.md) | `!GamePane`, its canvas and its `GamePane_*` SWIs, among them `GamePane_Sprite`, `GamePane_Wait`, `GamePane_Music`, `GamePane_Effect` and `GamePane_Close` |
| [The SWI layer](../key/K05-swi-layer.md) | `lowmem.c`, `OS_ReadVarVal`, `OS_File`, `OS_ReadMonotonicTime` |
| [wimpd](../key/K01-wimpd.md) | Keys, and the game controllers (M34) |
| [Sound](../key/K16-sound.md) | The game pane's chips, played by soundd |
| [Build and test](../key/K20-build-test.md) | zig, `tools/appicons.py`, the suites |

## 6. Configuration and files

| Item | Meaning |
|---|---|
| `Reefhawk$Dir`, `Hivebane$Dir`, `Galaxigans$Dir` | The application's directory, set by `!Run` and `!Boot` |
| `GamePane$Dir` | Where the games look first for `!GamePane` |
| `ROSLIN_TARGET` | `gamepane` inside the pane |
| `REEFHAWK_ARGS`, `HIVEBANE_ARGS` | The arguments carried into the pane |
| `Choices:Reefhawk.Scores`, `Choices:Hivebane.Scores` | The high-score tables |
| `Choices:Games.Lamplighter.Scores`, `Choices:Games.Lightkeeper.Scores`, `Choices:Games.Signalman.Scores` | The high-score tables of Lamplighter's three pinball tables |
| `Lamplighter$Dir`, `Lamplighter$Args` | Lamplighter's directory, and its arguments for the suites |
| `Choices:Games.Puttlewick.Scores` | Puttlewick's best rounds on its first course |
| `Choices:Games.Puttlewick.ThePleasureGardens.Scores` | Those on its second |
| `Puttlewick$Dir`, `Puttlewick$Args` | Puttlewick's directory, and its arguments for the suites |
| `Choices:Games.Daredown.Best` | Daredown's best times, stars, scores and quickest runs |
| `Daredown$Dir`, `Daredown$Args` | Daredown's directory, and its arguments for the suites |
| `Games$Sound` | `off`: no sound from Lamplighter, Puttlewick or Daredown |

## 7. Errors and limits

| Condition | Result |
|---|---|
| No `!GamePane` | A message on standard error; exit status 1 |
| `!GamePane` cannot be started | A message on standard error; exit status 1 |
| A scores file of the wrong form | Ignored; the table starts from its first scores |

The carried arguments are held in 512 bytes and 30 words. An argument that does not fit is left out.

## 8. Verification

The suites are rows of `tests/suites.tab`. See [a row of the suites table](../key/K20-build-test.md#71-a-row-of-testssuitestab).

| Suite | Where | What it checks |
|---|---|---|
| `ports-reefhawk` | box | Reefhawk from the filer: the title at 60 frames a second, the stage card, flying and firing, the score rising, the paused frame's pixels against the game pane's processor renderer to 1/255, leaving, a ship crossing from left to right, stage 1's boss losing its turrets one by one and sunk to its tally, a game over's letters kept in the scores file and read back, quitting, and the window exactly the game's size in two screen modes |
| `reefhawk-sim` | host | The autopilot, unhittable, beats the four bosses and reaches round 2; every gun of every ship and boss can be put out; no ship's hull on land in any frame; every ship crosses, only from left to right, and holds its fire in its lulls; each stage's objective can be met; each stage costs the autopilot more planes than the one before; a plain sweep from side to side sinks stage 1's boss; a game it can lose ends at the game over; the sprites in a frame stay within the pane's limits |
| `ports-hivebane` | box | The same checks as `ports-reefhawk` for Hivebane, with stage 1's boss, Shellmaw, whose shell must break before it dies |
| `hivebane-sim` | host | The autopilot flies the four stages and kills the four bosses to reach round 2; a game it can lose ends at the game over; the sprites in a frame stay within the pane's limits. Each boss is fought 240 times over both rounds with a new Wren's gun and four better: all must be won, inside set times and costs, each boss costing more than the one before. In every fight each strike is marked 60 frames before, a safe place is in reach, no boss hides or can be waited out, and the hit boxes lie on the drawn pixels |
| `ports-blightward` | box | Blightward played by the pointer and the keys: the title, play, a game over and its letters, the learner level's start and first lesson (M22-R14, R15), the assist's landings, its key and its Choices file (M22-R18 to R20), and five expected runs on each processor (M22-R23) |
| `blightward-mac` | host | Blightward's expected runs (M22-R23), its rules, the learner level (M22-R14 to R17), the flight assist (M22-R18, R19, R21) and how hard each stage is (M22-R22) |
| `ports-lamplighter` | box | Every run of `apps/lamplighter/tests/expected` by the packaged engine; then the game in its window: the title, a click, the plunger, each flipper, the pause, the demonstration, a place in the table with its letters kept, the second table chosen by ADJUST and by an arrow and played, the third by a click on its name (M22-R29) and played, and closing |
| `lamplighter-mac` | host | The expected runs, the physics with 24 games by random hands on each table, the rules of each table, the pictures (a frame drawn over the last is the frame drawn whole), and the sound, rendered and measured |
| `ports-puttlewick` | box | Every run of `apps/puttlewick/tests/expected` by the packaged engine (M22-R24); then the game in its window: the title, a stroke by a drag and by the keys, the pause, the second course and its turning floor, the holes' proofs of each course played through to the card, three letters kept, and closing |
| `puttlewick-mac` | host | The expected runs, each hole's proof (M22-R25), careless strokes on every hole (M22-R26), balls left where something moves, the cup, water, jump, loop, spin, stream, turntable, slide, train, hand and rail, the rules, the pictures (M22-R27), and the sound, rendered and measured |
| `ports-daredown` | box | Every run of `apps/daredown/tests/expected` by the packaged engine (M22-R30); then the game in its window: the title, the list, a stunt driven, paused, begun again and lost (M22-R34), the finale by its recorded run, a stunt done by the keys and kept, the graphics processor's painter on software GL against the processor's (M22-R35), and closing |
| `daredown-mac` | host | The expected runs, each stunt's recorded run (M22-R31), unsteady hands (M22-R32), careless drives (M22-R33), the car, the front end, the pictures by both painters, and the sound, rendered and measured |

The box suites are in `tests/rosappstest_reefhawk.inc`, `tests/rosappstest_hivebane.inc` and `tests/rosappstest_blightward.inc`. !Galaxigans is checked by the game pane's suites, listed in [the game pane](M07-gamepane.md).

## 9. Known limitations

- The games run only on Linux. The Mac host runs only their simulators.
- The generated art and stage headers are kept in git. A change to a tool shows only when its output is made again by hand and committed.
- `rh_roslin.c` and `hb_roslin.c` repeat Tidewind's launcher with only the names changed.

## 10. Related documents

- [High-level design](../01-high-level-design.md), especially [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [Glossary](../glossary.md)
- [The game pane](M07-gamepane.md)
- [Games and scene presenters](M15-games-scenes.md)
- [Board games](M21-board-games.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md)
- [Sound](../key/K16-sound.md)
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- `apps/reefhawk/DESIGN.md`, `apps/hivebane/DESIGN.md`, `apps/blightward/DESIGN.md`, `apps/lamplighter/DESIGN.md`, `docs/PUTTLEWICK.md` and `docs/DAREDOWN.md`, the games' own designs

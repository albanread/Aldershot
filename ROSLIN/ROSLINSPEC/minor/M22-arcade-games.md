# M22 Arcade games: Reefhawk, Hivebane, Galaxigans, Lamplighter, Puttlewick, Daredown, Puttlewick 3D, Lamplighter 3D, Reefhawk 3D, Hivebane 3D, Winter Games, Kerbtide, Surftide, Driftwing, Sandspoke, Rimemere, Combfell, Sixpaw, Drone Defender, Leewhistle, Shoalglass, Tugwhistle, Winterflight, Galaxigans 3D, Tidewind 3D, Slipwake and Volleytide

ROSLIN carries three arcade games that play inside [the game pane](M07-gamepane.md), and twenty-four that are applications of their own: pinball on three tables, !Lamplighter ([section 3.8](#38-lamplighter)), crazy golf, !Puttlewick ([section 3.9](#39-puttlewick)), stunt cars, !Daredown ([section 3.10](#310-daredown)), that crazy golf in three dimensions, !Puttlewick3D ([section 3.11](#311-puttlewick-3d)), that pinball in three dimensions, !Lamplighter3D ([section 3.12](#312-lamplighter-3d)), !Reefhawk in three dimensions, !Reefhawk3D ([section 3.13](#313-reefhawk-3d)), !Hivebane in three dimensions, !Hivebane3D ([section 3.14](#314-hivebane-3d)), snowboarding, !WinterGames ([section 3.15](#315-winter-games)), skateboarding, !Kerbtide ([section 3.16](#316-kerbtide)), surfing, !Surftide ([section 3.17](#317-surftide)), a quiet flight, !Driftwing ([section 3.18](#318-driftwing)), BMX, !Sandspoke ([section 3.19](#319-sandspoke)), skating on a frozen lake, !Rimemere ([section 3.20](#320-rimemere)), a snow groomer at night, !Combfell ([section 3.21](#321-combfell)), a team of six huskies, !Sixpaw ([section 3.22](#322-sixpaw)), the defence of London against drones, !DroneDefender ([section 3.23](#323-drone-defender)), sailing a dinghy, !Leewhistle ([section 3.24](#324-leewhistle)), diving on a coral reef, !Shoalglass ([section 3.25](#325-shoalglass)), a harbour pilot, !Tugwhistle ([section 3.28](#328-tugwhistle)), a wingsuit flight, !Winterflight ([section 3.29](#329-winterflight)), !Galaxigans in three dimensions, !Galaxigans3D ([section 3.26](#326-galaxigans-3d)), !Tidewind in three dimensions, !Tidewind3D ([section 3.27](#327-tidewind-3d)), a lifeboat, !Slipwake ([section 3.30](#330-slipwake)), and beach volleyball, !Volleytide ([section 3.31](#331-volleytide)). !Reefhawk is a vertically scrolling air combat game set over the Pacific in the 1940s. !Hivebane is a side-scrolling shooter set in a dead star system. Both are ROSLIN's own games, written in C for the game pane. !Galaxigans is BOX's space shooter, played by the game pane's own engine. !Blightward, a hover game, is ROSLIN's own too, but runs on [ROSAPPS](../key/K14-rosapps.md) and not in the pane; its requirements are in [section 4.1](#41-blightward). [Tidewind](M15-games-scenes.md#31-tidewind-started-from-the-filer), BOX's platform game, is built the same way as Reefhawk and Hivebane and is specified with the scene presenters.

## 1. Purpose

This document specifies how Reefhawk and Hivebane are built, started and tested, what they offer the user, and what they keep in the user's Home. It names !Galaxigans and says where it is specified. The game pane itself, its SWIs, its canvas, its input and its sound chips, is specified in [the game pane](M07-gamepane.md) and is not repeated here.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `apps/reefhawk/DESIGN.md` | 254 | Reefhawk's game design: the screen, controls, weapons, enemies, stages, scoring |
| `apps/reefhawk/src/` | about 12,700 | The game in C11: `main.c`, `game.c`, `actors.c`, `ships.c`, `boss.c`, `world.c`, `hud.c`, `draw.c`, `input.c`, `sound.c`, `scores.c`, `maths.c`, `rh_roslin.c`; the generated `rh_art.h` and `rh_stages.h` |
| `apps/reefhawk/tools/` | | `mkart.py` (1043), `rhships.py` (660), `shipsheet.py` (75), `mkstages.py` (661), `rhtiles.py` (380), `rhraster.py` (305), `rhpng.py` (22): the art and stage generators |
| `apps/reefhawk/tests/sim.c`, `simpane.c` | 267, 183 | The game on the build machine with a stand-in for the pane; frame pictures |
| `apps/reefhawk/reefhawk.mk` | 44 | The build rules |
| `apps/reefhawk/app/` | | `!Boot,feb`, `!Run,feb`, `!Help,fff` |
| `apps/reefhawk/CREDITS.md` | 32 | Where every part came from |
| `apps/hivebane/DESIGN.md` | 218 | Hivebane's game design |
| `apps/hivebane/src/` | about 10,100 | The game in C11: `main.c`, `game.c`, `player.c`, `shots.c`, `enemies.c`, `boss.c` and its four bosses `boss_shellmaw.c`, `boss_wyrm.c`, `boss_warden.c`, `boss_heart.c`, `world.c`, `hud.c`, `draw.c`, `input.c`, `sound.c`, `scores.c`, `maths.c`, `hb_roslin.c`; the generated `hb_art.h` and `hb_stages.h` |
| `apps/hivebane/tools/` | | `mkart.py` (814), `hbsculpt.py` (297), `hbboss.py` (529), `mkstages.py` (614), `hbtiles.py` (282) |
| `apps/hivebane/tests/sim.c`, `simpane.c` | 511, 180 | As Reefhawk's |
| `apps/hivebane/hivebane.mk` | 44 | The build rules |
| `apps/hivebane/app/` | | `!Boot,feb`, `!Run,feb`, `!Help,fff` |
| `apps/hivebane/CREDITS.md` | 24 | Where every part came from |
| `apps/lamplighter/` | | Lamplighter, three pinball tables on ROSAPPS in C++20: `DESIGN.md`, `src/` (`game.cpp` the physics and rules, `pilot.cpp`, `lights.cpp` which lamps are lit and what the display says, `art.cpp`, `parts.h`, `sea.cpp`, `rail.cpp` and `font.cpp` the painted pictures, `draw.cpp` a frame, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `tests/`, `app/`, `lamplighter.mk` |
| `apps/puttlewick/` | | Puttlewick, crazy golf on ROSAPPS in C++20: `src/` (`hole.cpp` a hole's file and its ground, `ball.cpp` the physics, `round.cpp` the rules, `scene.cpp` a hole's picture, `draw.cpp` a frame, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `holes/`, `tests/` (with the simulator, `solve.cpp`), `app/`, `puttlewick.mk` |
| `apps/daredown/` | | Daredown, stunt cars on ROSAPPS in C++20: `src/` (`course.cpp` a stunt's file and its ground, `run.cpp` the car and the rules, `scene.cpp` the models and surfaces, `render.cpp` the processor's painter, `show.cpp` a frame, `block.cpp` a frame for the graphics processor, `game.cpp` the front end, `sfx.cpp` and `sfxout.cpp` the sound, `pilot.cpp` hands for the simulator, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `stunts/` a file for each, `tests/`, `app/`, `daredown.mk` |
| `apps/puttlewick3d/` | | Puttlewick 3D on ROSAPPS in C++20: `src/` (`look.cpp` the surfaces and small models, `world.cpp` a hole's scene, `view.cpp` the camera and the marks to aim by, `boards.cpp` the words, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's part, `tests/`, `app/`, `puttlewick3d.mk`. The rules and holes are `apps/puttlewick/`'s, the painters `apps/daredown/`'s |
| `apps/lamplighter3d/` | | Lamplighter 3D on ROSAPPS in C++20: `src/` (`look.cpp` the surfaces and small models, `world.cpp` a table's scene and its light, `view.cpp` the cameras and what moves, `boards.cpp` the words, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's part, `tests/`, `app/`, `lamplighter3d.mk`. The rules, tables, pictures and sounds are `apps/lamplighter/`'s, the painters `apps/daredown/`'s |
| `apps/reefhawk3d/` | | Reefhawk 3D on ROSAPPS in C++20: `src/` (`pane.cpp` what the rules find in place of the game pane, `look.cpp` the surfaces, `ships3.cpp`, `planes.cpp`, `things.cpp` the models, `world.cpp` a stage's ground, `view.cpp` what is where, `boards.cpp` the words, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tools/mkground.py`, `tests/`, `app/`, `reefhawk3d.mk`. The rules, stages and sounds are `apps/reefhawk/`'s, the processor's painter `apps/daredown/`'s |
| `apps/hivebane3d/` | | Hivebane 3D on ROSAPPS in C++20: `src/` (`pane.cpp` what the rules find in place of the game pane, `look.cpp` the surfaces, `creatures.cpp`, `bosses.cpp`, `props.cpp` the models, `world.cpp` a stage's caves, `view.cpp` what is where and what shines, `marks.h` the lights and marks of a frame, `boards.cpp` the words, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/`, `hivebane3d.mk`. The rules, stages and sounds are `apps/hivebane/`'s, the processor's painter `apps/daredown/`'s |
| `apps/wintergames/` | | Winter Games on ROSAPPS in C++20: `src/` (`course.cpp` the mountain and a course's file, `ride.cpp` the board, `sledge.cpp` the sledge for two, `leap.cpp` the ski jump, `pair.cpp` how those two are drawn, `run.cpp` the contests' rules, `pilot.cpp` the robot rider, `look.cpp` the surfaces and small models, `scene.cpp` the mountain with a course on it, `show.cpp` the cameras and what moves, `boards.cpp` the words, `game.cpp` the front end and what is kept, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `courses/`, `gl/` the graphics processor's painter, `tests/`, `app/`, `wintergames.mk`. The processor's painter is `apps/daredown/`'s |
| `apps/kerbtide/` | | Kerbtide on ROSAPPS in C++20: `src/` (`park.cpp` the ground, the edges and the rounds, `skate.cpp` the board, `run.cpp` the events' rules, `pilot.cpp` the robot skater, `look.cpp` the surfaces and small models, `sky.cpp` the skies, `scene.cpp` the town, `show.cpp` the cameras and what moves, `boards.cpp` the words, `game.cpp` the front end and what is kept, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/`, `kerbtide.mk`. The processor's painter is `apps/daredown/`'s |
| `apps/surftide/` | | Surftide on ROSAPPS in C++20: `src/` (`wave.cpp` the wave and its net, `surf.cpp` the board on it, `run.cpp` the events, the judges and the rivals, `pilot.cpp` the robot surfer, `kit.cpp` the surfers and boards, `show.cpp` the cameras and what moves, `boards.cpp` the words, `game.cpp` the front end and what is kept, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/`, `surftide.mk`. The bay, its skies and the painter's shaders are `apps/kerbtide/`'s, and the processor's painter `apps/daredown/`'s |
| `apps/driftwing/` | | Driftwing on ROSAPPS in C++20: `src/` (`bay.cpp` the land and what stands on it, `bayscene.cpp` its picture, `fly.cpp` the feet, the wing, the battery and the air, `outing.cpp` an outing, the robot pilot and the companion, `craft.cpp` and `fleet.cpp` the boats and where they go, `channel.h` the ships' channel, `breeze.h` the wind, `beasts.cpp` the animals and what there is to find, `zoo.cpp` their bodies, `wild.cpp` noticing and photographing them, `book.cpp`, `leaves.cpp` and `sketch.cpp` the scrapbook, its pages and its pencil drawings, `kit.cpp` the flyers and their wings, `show.cpp` the cameras and what moves, `boards.cpp` the words, `game.cpp` the front end and what is kept, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/`, `driftwing.mk`. The park, the skies and the painter's shaders are `apps/kerbtide/`'s, and the processor's painter `apps/daredown/`'s |
| `apps/sandspoke/` | | Sandspoke on ROSAPPS in C++20: `src/` (`ground.cpp` the Diggings and what is solid, `ride.cpp` the bike and its tricks, `events.cpp` the events and their marks, `run.cpp` their rules, `pilot.cpp` the robot rider, `kit.cpp` the bikes, `bay.cpp` the scene, `figure.cpp` the rider, `show.cpp` the cameras and what moves, `boards.cpp` the words, `game.cpp` the front end and what is kept, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. Kerbtide's park, bay and painter, and Daredown's painter, are compiled in, not copied. `docs/SANDSPOKE.md` |
| `apps/rimemere/` | | Rimemere on ROSAPPS in C++20: `src/` (`skate.cpp` one skater, `curl.cpp` the stones, `trail.cpp` and `ski.cpp` the ski track and the skier, `run.cpp` the events, their rules and the robot skater, `game.cpp` the front end and what is kept, `place.cpp` the lake and its shore, `show.cpp` the cameras and what moves, `boards.cpp` the words, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. The winter's models (`apps/winterkit`, `docs/WINTERKIT.md`), Winter Games' valley and painter, and Daredown's painter, are compiled in, not copied. `docs/RIMEMERE.md` |
| `apps/combfell/` | | Combfell on ROSAPPS in C++20: `src/` (`snow.cpp` the snow, `groomer.cpp` the machine, `job.cpp` the six jobs, what they are worth, the riders of the morning and the robot driver, `game.cpp` the front end and what is kept, `place.cpp` the mountain about a job, `sheet.cpp` the worked snow as a surface, `show.cpp` the cameras and what moves, `boards.cpp` the words, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. The winter's models, Winter Games' valley and painter, and Daredown's painter, are compiled in, not copied. `docs/COMBFELL.md` |
| `apps/sixpaw/` | | Sixpaw on ROSAPPS in C++20: `src/` (`ways.cpp` the net of trails with its crossings, huts, signs and sights, `team.cpp` the dogs, the line, the sledge and its driver, `trip.cpp` the deliveries, the timed trails, free travel and the robot driver, `game.cpp` the front end and what is kept, `place.cpp` the valley with its trails, `show.cpp` the cameras and what moves, `boards.cpp` the words and the map, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. The winter's models, Winter Games' valley and painter, and Daredown's painter, are compiled in, not copied. `docs/SIXPAW.md` |
| `apps/dronedefender/` | | Drone Defender on ROSAPPS in C++20: `src/` (`sector.cpp` the coast, the land and what stands at sea, `flight.cpp` the Shrike, `game.cpp` a watch, its raiders, shells, missiles and crew, `watches.cpp` who comes and when, `pilot.cpp` the robot pilot, `art.cpp` the models, `sky.cpp`, `world.cpp`, `show.cpp` the camera and what moves, `boards.cpp` the instruments, the map and the words, `voice.cpp` the controller's voice, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`, `badge.h` the badge), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. Daredown's painter and `apps/speech` are compiled in, not copied. `docs/DRONEDEFENDER.md` |
| `apps/leewhistle/` | | Leewhistle on ROSAPPS in C++20: `src/` (`wind.h` and `wind.cpp` the wind, the gusts and the waves, `boat.cpp` the dinghy and the kayak, `places.cpp` the chart's places, jetties and posts, `kit.cpp` the boats and the buoy, `decor.cpp` what lies on jetties and shores, `wild.cpp` the animals, `afloat.h` how the bay's boats bob, `show.cpp` the cameras and what moves, `boards.cpp` the words, the dial and the chart, `game.cpp` the front end, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. Driftwing's bay, Kerbtide's skies and painter, Daredown's painter and `apps/speech` are compiled in, not copied. `docs/LEEWHISTLE.md` |
| `apps/shoalglass/` | | Shoalglass on ROSAPPS in C++20: `src/` (`region.cpp` the seas, `reef.cpp` the bed and what grows on it, `coral.cpp`, `fish.cpp`, `beast.cpp`, `life.cpp` and `form.cpp` the models, `motion.h` how they move, `shoal.cpp` what the animals do, `known.cpp` their names and notes, `dive.cpp` the diver, `album.cpp` the pictures, `kit.cpp` the boat and the diver's things, `plain.cpp` the reef for the processor's painter, `show.cpp` the eye and what moves, `boards.cpp` the words, the camera's finder and the album's pages, `game.cpp` the front end, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. Driftwing's bay, Kerbtide's skies and painter, and Daredown's painter, are compiled in, not copied. `docs/SHOALGLASS.md` |
| `apps/tugwhistle/` | | Tugwhistle on ROSAPPS in C++20: `src/` (`ship.cpp` how a large ship moves, `tug.cpp` the tugs, `waters.cpp` the depths, the tide, the buoys and the berths, `traffic.cpp` the other ships and boats, `jobs.cpp` the jobs and the day of one's own, `passage.cpp` a job from its beginning to its marks, `pilot.cpp` the robot pilot, `port.cpp`, `bigships.cpp` and `kit.cpp` the models, `show.cpp` the cameras and what moves, `boards.cpp` the instruments, the chart, the radar and the pages, `words.cpp` the advice and the radio, `game.cpp` the front end and what is kept, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/`, `tugwhistle.mk` and `CREDITS.md`. Driftwing's bay, Leewhistle's waves and wind, the painters and `apps/speech` are compiled in, not copied. `docs/TUGWHISTLE.md` |
| `apps/slipwake/` | | Slipwake on ROSAPPS in C++20: `src/` (`boat.cpp` the two boats and the sea, `shout.cpp` the shouts and the robot, `kit.cpp` the models, `show.cpp` the cameras and what moves, `boards.cpp` the words, the dial and the chart, `game.cpp` the front end, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/`, `slipwake.mk` and `CREDITS.md`. Driftwing's bay, Leewhistle's waves, the painters and `apps/speech` are compiled in, not copied. `docs/SLIPWAKE.md` |
| `apps/winterflight/` | | Winterflight on ROSAPPS in C++20: `src/` (`feel.h` the numbers that set how it feels, `run.cpp` the ground, the lines and the rocks, `flight.cpp` the suit, the canopy, the points and the robot flyer, `game.cpp` the front end and what is kept, `place.cpp` the scene, `show.cpp` the cameras and what moves, `boards.cpp` the words, `sfx.cpp` and `sfxout.cpp` the sound, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `tests/`, `app/` and `CREDITS.md`. The winter's models, Winter Games' mountain and painter, and Daredown's painter, are compiled in, not copied. `docs/WINTERFLIGHT.md` |
| `apps/volleytide/` | | Volleytide on ROSAPPS in C++20: `src/` (`feel.h` the numbers that set how it feels, `ball.cpp` the ball and its path, `match.cpp` the strokes, the rules and the points, `brain.cpp` the other players, `cast.cpp` the people and the season, `game.cpp` the front end and what is kept, `kit.cpp` and `bay.cpp` the scene, `figure.cpp` how a body moves, `show.cpp` the cameras, `boards.cpp` the words, `sfx.cpp` and `sfxout.cpp` the sounds, `music.h` the tunes), `gl/` the graphics processor's painter, `tests/` |
| `apps/galaxigans3d/` | | Galaxigans 3D on ROSAPPS in C++20: `src/` (`rules.c` the flat game's rules with a pane that draws nothing, `look.cpp` the surfaces, `creatures.cpp`, `machines.cpp`, `faces.cpp` the models, `skies.inc` the twelve skies for both painters, `view.cpp` what is where and what shines, `marks.h` the lights and marks of a frame, `boards.cpp` the words, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `app/`, `tests/` |
| `apps/tidewind3d/` | | Tidewind 3D on ROSAPPS in C++20: `src/` (`flat.c` the flat game's rules with nothing to draw on, `land.c` the levels' shapes, `play.cpp` the title, the hall of fame and the order of the levels, `world.cpp` the land and the water of a level, `scenery.cpp` what grows and stands on it, `mo.cpp`, `creatures.cpp`, `machines.cpp`, `solids.cpp` the models, `look.cpp` the surfaces, `skies.inc` the skies for both painters, `view.cpp` what is where and what shines, `marks.h` the lights and marks of a frame, `boards.cpp` the words, `engine.cpp`, `headless.cpp`), `gl/` the graphics processor's painter, `app/`, `tests/`. The rules and levels are compiled in from `rosgd/ports/tidewind`, not copied |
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

Most of the games in three dimensions draw a steady 30 frames a second on a Raspberry Pi, with the detail kept. `docs/GPU-LAYER.md` says how, under "A steady 30 frames a second".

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

### 3.11 Puttlewick 3D

!Puttlewick3D is !Puttlewick's two courses seen from behind the ball. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine, built from Puttlewick's rules, holes and sounds and from Daredown's painters, all from the same source and none copied. `docs/PUTTLEWICK3D.md` gives the design.

- **The same game.** Every expected run of `apps/puttlewick/tests/expected` prints the same card and hash here.
- **The scene** is made from the hole's file, on another thread while the hole before it is played. The ground is at the height the ball rolls on, with Puttlewick's painting of it; walls, obstacles and what only stands there are models worked out by the program.
- **The camera** has three views, and may be turned by hand. It rises over what is between it and the ball. Where that is not enough the ball is drawn through what covers it.
- **The input** is Puttlewick's one drag, taken as the page is seen: down the page is towards the player. What the drag means is settled when the pointer is pressed, though the camera turns afterwards.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Puttlewick3D-gl` and sends it the hole's text, as the helper's cell sees no files. The helper makes the first hole before it says that it is ready, while the processor draws. A hole's first frame may take twelve seconds; otherwise as Daredown's.
- **The best rounds** are in `Choices:Games.Puttlewick3D.Scores`, and in a directory there for each further course.
- **Headless.** `Engine-<cpu> -headless` and `Puttlewick3D$Args` take what Puttlewick's do, and `-cpu`.

### 3.12 Lamplighter 3D

!Lamplighter3D is !Lamplighter's three tables as solid things, each in its cabinet with its back board. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine, built from Lamplighter's rules, painted pictures and sounds and from Daredown's painters, all from the same source and none copied. `docs/LAMPLIGHTER3D.md` gives the design.

- **The same game.** Every expected run of `apps/lamplighter/tests/expected`, a player's recorded game among them, gives the same score and hash here. The step is Lamplighter's, 60 in a second, whatever the rate of the pictures.
- **The scene** is made from the table's own data: walls, posts, bumpers, targets, flippers and the ramp's rails stand where the ball meets them. The rails rise over what they cross.
- **The light.** The table's lamps are gathered in a small picture of light over the playfield, made again for each frame, which both painters add to what is on the table. The table grows dark at night. The ball and the steel mirror the table and its lamps.
- **The views** are the player's, one behind the ball, and one from above. What stands high is drawn thin while the ball is behind it.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Lamplighter3D-gl` and names the table; the helper makes the same scene by itself.
- **The best scores** are in `Choices:Games.Lamplighter3D`, `Lightkeeper3D` and `Signalman3D`.
- **Headless.** `Engine-<cpu> -headless` and `Lamplighter3D$Args` take what Lamplighter's do, and `-view` and `-cpu`.

### 3.13 Reefhawk 3D

!Reefhawk3D is !Reefhawk with its picture made as a scene in three dimensions: solid ships whose turrets turn, aircraft that bank, islands, and a sea with light on it. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/REEFHAWK3D.md` gives the design.

- **The same game.** Reefhawk's rules are compiled into the engine from the same source, with `_swix` named `rh3_swix`, which stands in for the game pane: it answers the keys, passes on the sounds, and draws nothing. `rh_seen.h` gives the rules' things at each step for the scene to be made from.
- **Seen is hit.** The rules have a flat screen. What flies is placed on the line from the eye to its place on the sea, and is made smaller by as much as it is nearer, so that it covers its own place at any height. A ship is placed so that its guns are seen where the rules have them.
- **The picture by the graphics processor** is by a painter of its own, with a small shader for each kind of surface and repeated models drawn as instances. The density comes down first where there is not the time, and then the quality.
- **The picture by the processor** has the same models and a plainer sea.
- **The best scores** are in `Choices:Games.Reefhawk3D.Scores`; the window's size, which F1 changes, is beside them.
- **Headless.** `Engine-<cpu> -headless` and `Reefhawk3D$Args` take what Reefhawk's do, and `-cpu`.

### 3.14 Hivebane 3D

!Hivebane3D is !Hivebane with its picture made as a scene in three dimensions, seen from the side: caves of solid rock, the swarm and its four bosses as models, and many small lights that move with what happens. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/HIVEBANE3D.md` gives the design.

- **The same game.** Hivebane's rules are compiled into the engine from the same source, with `_swix` named `hb3_swix`, which stands in for the game pane. `hb_seen.h` gives the rules' things at each step for the scene to be made from. The rules' own drawing is called at every step, though nothing is shown of it, because some of the bosses' dice are thrown there.
- **Seen is hit.** Play is in one plane, square to the eye. A stage's walls are made from the rules' own, so that where that plane cuts them is what can be hit, and a bright line follows that edge.
- **Marks.** Bullets, warnings and beams are drawn after the light, the mist and the glow, so that none of these can change or hide them.
- **The lights.** At most 160 in a frame. The picture is cut into tiles, and each tile has a list of the lights that can reach it, sixteen at the most, the strongest first.
- **The picture by the graphics processor** is by a painter of its own. Where there is not the time, lights and effects are given up first, then the density.
- **The picture by the processor** has the same models, with the light worked out at their corners, and no shadows.
- **Flashes** are soft; F2 makes them as few as can be.
- **All the weapons** is a cheat, on G or by `-armed`, in the 3D engine only. It gives the Wren what a player could have picked up, so the shared rules are not touched.
- **The best scores** are in `Choices:Games.Hivebane3D.Scores`; the window's size and the flashes are beside them.
- **Headless.** `Engine-<cpu> -headless` and `Hivebane3D$Args` take what Hivebane's do, and `-cpu`, `-nolights` and `-armed`.

### 3.15 Winter Games

!WinterGames is eight contests on one mountain, Larkrigg Horn. Six are on a snowboard: slalom, big air, half-pipe, slopestyle, boardercross and free ride. The others are a sledge run for two and a ski jump. Each has four pistes. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/WINTERGAMES.md` gives the design, the points and the form of a course's file.

- **The board** is a point with a weight and a frame, stepped sixty times a second in eight parts, in doubles with no fused multiply and add, so that a run is the same on both processors. The snow holds a board across its length and lets it go along it: a carve and a slide both come of that.
- **The mountain** is one height for every place, from ridges and noise worked out by rule. A course is a line on it, with a slope, a width and what is built there, and blends into the mountain at its sides. The scene is made from the same heights.
- **The robot rider** gives the same input as a player. It rides against the player in the boardercross and at the title, and proves each course.
- **The picture by the graphics processor.** The engine asks for its helper with `film want WinterGames-gl` and sends it the course's text, from which the helper makes the same scene on a thread of its own. Repeated models are instances, and what lies together in the buffer is one drawing. It counts late frames, and gives up detail and then density for them.
- **The picture by the processor** is by Daredown's painter, from the same scene.
- **The best results** are in `Choices:Games.WinterGames.Best`, with the medal and the input of the best run. Two windows add to one file: the better of each course is kept.
- **Headless.** `Engine-<cpu> -headless` rides a course and prints its line; `WinterGames$Args` is for the suites.

### 3.16 Kerbtide

!Kerbtide is skateboarding in one town beside a warm bay, Sandspur Bay: the big ramp, a street run, the bowl, best trick, a causeway slalom and a game of letters, each in three rounds, and free skating under four skies. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/KERBTIDE.md` gives the design, the tricks and the points.

- **The board** is a point with a weight and a frame, stepped sixty times a second, in doubles with no fused multiply and add, so that a run is the same on both processors. It is on the ground, in the air, on an edge, or down.
- **The place** is a height, a slope and a surface for every point, and a list of edges, all worked out by rule. The scene is made from the same rule.
- **The robot skater** gives the same input as a player. It skates against the player in the game of letters and at the title, and proves each round.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Kerbtide-gl` and sends it the sky and the event, from which the helper makes the same scene on a thread of its own. It counts late frames, and gives up detail and then density for them.
- **The picture by the processor** is by Daredown's painter, from the same scene.
- **The best results** are in `Choices:Games.Kerbtide.Best`, with the medal, the input of the best run, and what has been done in free skating. Two windows add to one file: the better of each round is kept.
- **Headless.** `Engine-<cpu> -headless` skates a round and prints its line; `Kerbtide$Args` is for the suites.

### 3.17 Surftide

!Surftide is a surfing contest in the bay of !Kerbtide, seen from out on the water: the contest against three others, nose riding, tube time and an air show, each in three rounds, and free surfing under four skies. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/SURFTIDE.md` gives the design, the moves and how the judges mark.

- **The wave** is worked out by rule from eight numbers: its place, its direction, its height, how hollow it is, how fast it peels, its age and how long it lasts. The board's sums and the picture's net both ask that rule.
- **The board** is a point on the face with a speed along the wave and one up it, stepped sixty times a second, in doubles with no fused multiply and add, so that a run is the same on both processors.
- **The judges** give five marks from what was done, less for a move repeated and more for one that follows closely on another. The highest and the lowest are left out.
- **The robot surfer** gives the same input as a player. It surfs the three rivals' waves in the contest, and at the title, and proves each round.
- **The place** is !Kerbtide's scene made for the open water: the town, the bridge, the pier, the islands and the skies, without what is only seen from the land.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Surftide-gl`. A frame's block holds the wave's eight numbers and the board's track, from which the helper makes the net itself.
- **The picture by the processor** is by Daredown's painter, from the same scene and net.
- **The best results** are in `Choices:Games.Surftide.Best`, with the medals. Two windows add to one file: the better of each round is kept.
- **Headless.** `Engine-<cpu> -headless` surfs a round and prints its line; `Surftide$Args` is for the suites.

### 3.18 Driftwing

!Driftwing is a slow flight with a cloth wing and an electric motor over the bay of !Kerbtide and !Surftide, under four skies. Nothing is scored. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/DRIFTWING.md` gives the design, and what is to come.

- **The wind** blows in from the sea and carries the flyer, with gusts that show as patches on the water. The picture and the wing ask one rule, `src/breeze.h`.
- **The boats.** Small craft go about the bay, and ships pass in a channel beyond the islands, for which the long bridge stands open. The coastguard hails a flyer who comes near, by voice (`apps/speech`) and in writing, and turns them about at the line.
- **The bay** is worked out by rule: how high the ground is, what grows there, and what stands on it, at any place within four kilometres. What is seen, what is landed on and what warms the air all ask that rule. The park, the pier and the front are !Kerbtide's.
- **The flyer** is a place, a direction and a speed, stepped sixty times a second, in doubles with no fused multiply and add, so that an outing is the same on both processors. The wing keeps itself level. Touching what stands in the way, with the body or the wing, crumples it.
- **The battery** is spent by the motor's power times its square root, so that climbing costs more than its share. It fills on sand.
- **The robot pilot** gives the same input as a player. It flies the companion and the title, and proves the round trip.
- **What is drawn** depends on how far away it is: single houses and trees near by, one plain mesh for each square of 320 metres farther off, and a plainer one beyond that.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Driftwing-gl`. The helper makes the bay itself from the sky's name.
- **The picture by the processor** is by Daredown's painter, from the same scene.
- **Animals and the scrapbook.** Thirty things can be found, each under its skies. Where an animal is depends on the outing's clock alone. C takes a picture, which the processor draws beside the flight, and the scrapbook has sixty places for them. The companion now and then leads the player to something not yet found.
- **What is kept** is in `Choices:Games.Driftwing.Flown`: the places seen, how far and how often, the sky, and whether there is a battery. `Choices:Games.Driftwing.Scrapbook` is a folder with an index and a PNG for each picture.
- **Headless.** `Engine-<cpu> -headless` flies an outing and prints its line; `Driftwing$Args` is for the suites.

### 3.19 Sandspoke

!Sandspoke is BMX behind !Kerbtide's skatepark: dirt jumps, a pump track, a gate race for four, a plaza run, the big ramp and follow the leader, each in three rounds, and a free ride with ten things to try. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/SANDSPOKE.md` gives the design, the tricks and the marks.

- **The ground** is one rule for how high the earth is at any place. What is seen and what is ridden both ask it. The skatepark is !Kerbtide's.
- **The bike** is stepped sixty times a second, in doubles with no fused multiply and add, so that a ride is the same on both processors.
- **The robot rider** gives the same input as a player. It is the others in the race, the leader, and the title's rider, and proves that every round can be won.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Sandspoke-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **What is kept** is in `Choices:Games.Sandspoke.Best`: the best chain, the ten things, each round's result and medal, and the input of the best pump rides. Two windows add to one file: the better of each is kept.
- **Headless.** `Engine-<cpu> -headless` rides a round and prints its line; `Sandspoke$Args` is for the suites.

### 3.20 Rimemere

!Rimemere is skating on the lake below !WinterGames' village: Long blades against the clock, a waltz among lanterns, curling against the village or a friend, a hat in the wind, and skis and snowballs round the far shore, each in three rounds, and free skating with six things to find. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/RIMEMERE.md` gives the design, and `docs/WINTERRULES.md` the rules and the medals.

- **The skater** is a point with a way it faces and a lean, stepped sixty times a second in doubles with no fused multiply and add, and with a sine and cosine of our own, so that a go is the same on both processors.
- **The stones** are discs that slow down, turn aside and knock. The village throws them by the same rules as the player.
- **The skier** follows a track of two grooves by itself. The strides, the breath and the throw are the player's, and three others by the same rules are in the last round.
- **The robot skater** presses the keys that a player has. It skates at the title, and proves the medals.
- **The waltz** is played by the step of the dance and not by a clock of its own.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Rimemere-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **What is kept** is in `Choices:Games.Rimemere.Best`: what has been found, and each round's result with the keys of that go. The medal is worked out from the result when the file is read. Two windows add to one file: the better of each is kept.
- **Headless.** `Engine-<cpu> -headless` skates a go and prints its line; `Rimemere$Args` is for the suites.

### 3.21 Combfell

!Combfell is a night at the wheel of a snow groomer, on the pistes above !WinterGames' village. There are six jobs: the nursery slope, a long piste with drifts, the baker's road, moguls, a kicker and a half-pipe. In the morning the riders come down what was made. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/COMBFELL.md` gives the design, and `docs/WINTERRULES.md` the rules and the medals.

- **The snow** is a field of points half a metre apart. Each has a depth in whole numbers, how well it is combed, and which way. What one point loses, another gains, or the blade.
- **The machine** is stepped sixty times a second in doubles, with no fused multiply and add and with a sine and cosine of our own, so that a night is the same on both processors. It can neither tip nor be stuck.
- **The robot driver** presses the keys that a player has. It drives at the title, and proves the medals.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Combfell-gl`. With each frame go the squares of the snow that changed. The picture by the processor is by Daredown's painter, from the same scene and the same snow.
- **What is kept** is in `Choices:Games.Combfell.Best`: each job's result, and how steadily the riders came down. The medal is worked out from the result when the file is read. Two windows add to one file: the better of each is kept.
- **Headless.** `Engine-<cpu> -headless` works a night and prints its line; `Combfell$Args` is for the suites.

### 3.22 Sixpaw

!Sixpaw is a sledge and six huskies on the packed trails of !WinterGames' valley. There are six deliveries, three timed trails, and free travel with seven sights and a map. The dogs run; the driver calls, brakes, leans and pushes. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/SIXPAW.md` gives the design, and `docs/WINTERRULES.md` the rules and the medals.

- **The trails** are a net of smooth lines over the valley's floor, 6 km of them, with eight crossings. The ground that is drawn and the ground that is run on are one.
- **The team** is stepped sixty times a second in doubles, with no fused multiply and add and with a sine and cosine of our own, so that a trip is the same on both processors. Each dog has its own strength, breath and mood.
- **The robot driver** calls as a player does. It drives at the title, and proves the medals.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Sixpaw-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **The sounds** follow the dogs' own strides and breath. The tune rests for two and a half minutes each time it has been played.
- **What is kept** is in `Choices:Games.Sixpaw.Best`: which sights have been seen, and each task's result, with the keys of the best run of a timed trail. The medal is worked out from the result when the file is read. Two windows add to one file: the better of each is kept.
- **Headless.** `Engine-<cpu> -headless` drives a trip and prints its line; `Sixpaw$Args` is for the suites.

### 3.23 Drone Defender

!DroneDefender is the defence of the North Sea approach to London in 2035. The user flies an uncrewed interceptor from a station on the Suffolk coast, off a ramp on rockets, against waves of drones, and brings it home to a parachute landing and a crew that refuels it. There are ten watches. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/DRONEDEFENDER.md` gives the design.

- **The flight** is worked out from the wing, the weight and the engine, sixty times a second in doubles, with no fused multiply and add and with a sine and cosine of our own, so that a watch is the same on both processors.
- **The raiders** are of seven kinds. Some raids have an escort that fires a cannon, and some escorts have missiles. A missile steers by the line to its target, late, and turns less quickly than it would need to against a hard roll; chaff can lead it astray.
- **Launchers at sea** are boats without crews, and a cargo ship with four launchers in containers. Two masts on the coast take the bearing of each launch, and the second launch gives the place. The crew then fits a missile for ships, if the Shrike is on its ramp; otherwise the cannon serves. The missile is heavy and slows the Shrike until it is fired, so its target goes before all others; after it, the raiders in the air. A frigate stops the ship 400 seconds after it is found. Only the containers are targets: a hit on the bridge costs points.
- **The controller's words** are made on the machine by `apps/speech`, on a thread of their own, and are shown as well.
- **The robot pilot** gives the input that a player gives. It flies the demonstration, and proves the watches.
- **Helped flying** keeps the nose on the aiming ring when the pilot lets go near a contact, and flies the Shrike down when the pilot lets go on the path home.
- **The picture by the graphics processor.** The engine asks for its helper with `film want DroneDefender-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **The name and the roundel** are in one file, `src/badge.h`. The roundel is our own: teal, amber and violet, with a white star in the middle.
- **What is kept** is in `Choices:Games.DroneDefender`: the stars and best points of each watch, and the settings.
- **Headless.** `Engine-<cpu> -headless` flies a watch and prints its line; `DroneDefender$Args` is for the suites.

### 3.24 Leewhistle

!Leewhistle is a sailing dinghy and a kayak in the bay of !Driftwing. The user goes round a buoy, or to nine places along the coast: under the pier, to the islands, into the harbour to tie up. Nothing is scored. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/LEEWHISTLE.md` gives the design.

- **The wind** is one rule, `WIND_RULE` in `src/wind.h`. The engine compiles it as C++ for the sail, and the graphics processor compiles the same text for the water, so that a dark patch on the water is a gust in the sail. The waves are one rule in the same way.
- **The boat** is stepped sixty times a second in doubles, with no fused multiply and add, so that a sail is the same on both processors. The game sets the sail. The user may take it for a moment with Up and Down, or for good with T.
- **Nothing is lost.** A boat that tips over is righted by Space. On sand the boat lands, and Space turns it round and launches it again. At the pier the mast comes down by itself.
- **The chart**, on C, shows the nine places and which have been reached. The dial points to the one chosen, and everything waits while the chart is open.
- **The ships' channel.** The coastguard hails a boat that comes near it, by voice (`apps/speech`) and in writing, and turns it about at the line.
- **The robot sailor** gives the input that a player gives. It sails the title, and proves the ways round the buoy.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Leewhistle-gl`. The picture by the processor is by Daredown's painter, from the same scene, with a flat sea that has the gusts and the wake as shapes.
- **What is kept** is the window's size and the light or full picture, in `Choices:Games.Leewhistle`.
- **Headless.** `Engine-<cpu> -headless` sails and prints its line; `Leewhistle$Args` is for the suites.

### 3.25 Shoalglass

!Shoalglass is snorkelling and diving on a coral reef in the same bay, with a camera and an album. Nothing is scored and nothing harms the diver. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/SHOALGLASS.md` gives the design, the animals and the decisions.

- **A region** is a line in a table (`src/region.cpp`): its name, its animals, what grows in it, and whether it is finished. Only a finished one is offered. Two are offered: the Caribbean and the western Pacific.
- **The reef** is worked out by rule: its bed, and some ten thousand corals, sponges and tufts of grass in each sea. The engine and the graphics processor's helper make the same one.
- **The animals** are about 1,850 in the Caribbean and 2,300 in the Pacific. Each does what its kind does, and keeps away from a diver who rushes at it.
- **The diver** is on the boat, at the surface with a snorkel, or below with a tank. The game is stepped sixty times a second, with sines and angles of its own (`src/form.h`), so that a dive is the same on both processors. When the air is used up the diver rises slowly, and the tank fills again at the surface.
- **The camera** names what is in its middle, once it is near enough to be known. The graphics processor draws the picture once more at 960 x 600 without the words, or the engine's painter does where there is none.
- **The album** holds at most 240 pictures, and has a page for each kind with a name, a Latin name and a note. It is a folder, `Choices:Games.Shoalglass.Album`, with an `Index` and a PNG for each picture.
- **The robot diver** swims the title and gives the suites their dives.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Shoalglass-gl`. The picture by the processor is by Daredown's painter, with the same places and animals in fewer triangles.
- **Headless.** `Engine-<cpu> -headless` dives and prints its line; `Shoalglass$Args` is for the suites.

### 3.26 Galaxigans 3D

!Galaxigans3D is !Galaxigans with its picture made as a lit scene in three dimensions, over twelve skies. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/GALAXIGANS3D.md` gives the design.

- **The same game.** `src/rules.c` includes the flat game's source whole and gives it a pane that draws nothing. The rules take 30 steps a second. The picture is made 60 times a second, and shows a place half way between two steps in every other frame.
- **Seen is hit.** Play is in one plane, square to the eye, and the camera stands still while the ship can be hit. A creature's model has the size of the box the rules hit.
- **Marks.** Shots, bombs, the rings round mines and the beam are drawn after the light and the glow, over everything but the words.
- **The skies** are drawn by rule (`src/skies.inc`), one for each of the flat game's scenes: by the graphics processor at every frame, and by the processor once for each sky. They are darkened behind the field while a game is played.
- **Finn or Skye** flies the ship. The title offers both.
- **Flashes** are soft; F2 makes them as few as can be.
- **The hall of fame** is in `Choices:Games.Galaxigans3D.Hall`, in the flat game's form; the window's size and the flashes are beside it.
- **Headless.** `Engine-<cpu> -headless` plays and prints its line; `Galaxigans3D$Args` takes `-state FILE`, `-cpu`, `-auto`, `-wave N` and `-seed N` for the suites.

### 3.27 Tidewind 3D

!Tidewind3D is !Tidewind with its picture made as a lit scene in three dimensions. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/TIDEWIND3D.md` gives the design.

- **The same game.** The engine compiles the flat game's own rules and levels. `src/flat.c` gives them nothing to draw on, and tells the scene what they would have drawn. There are 60 steps and 60 pictures a second.
- **Seen is touched.** Play is in one plane, square to the eye. The camera follows as the flat game's does, and does not turn.
- **The land** is a solid made from the shapes of each level's tiles. In the plane of play its edge is the flat game's, and behind it is rough. A level is made in a thread while the one before it is played.
- **Water** has a surface that goes back to a far wall, and a tint in front of what is in it.
- **The skies** are drawn by rule (`src/skies.inc`), one for each part of the coast.
- **The music** is Tidewind's eleven tunes, arranged for the band (`apps/tidewind/music.h`). !Tidewind plays the same arrangements through `apps/tidewind/tw_band.cpp`.
- **Flashes** are soft; F2 makes them as few as can be.
- **The hall of fame** is in `Choices:Games.Tidewind3D.Hall`, in the flat game's form; the window's size and the flashes are beside it.
- **Headless.** `Engine-<cpu> -headless` plays and prints its line; `Tidewind3D$Args` takes `-state FILE`, `-cpu`, `-auto`, `-level N` and `-score N` for the suites.

### 3.28 Tugwhistle

!Tugwhistle is a harbour pilot's work in the bay of !Kerbtide and !Driftwing. The user goes out in a tug, climbs the ladder of a large ship and brings her to her berth, or takes her from the quay out to sea. There are ten jobs, and Merrowgate Day, which the user puts together. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/TUGWHISTLE.md` gives the design.

- **The ship** moves by the published method known as MMG: the water's push on the hull, the propeller and the rudder are worked out apart and added up. Shallow water, squat, the channel's banks, wind and stream are added to that. The passage is stepped sixty times a second in doubles, with no fused multiply and add and with a sine and cosine of our own, so that it is the same on both processors.
- **Two places.** The user is in the tug or on the ship's bridge, and Tab goes from one to the other near the berth. The ship keeps her last orders, and a tug its last order.
- **The chart and the water are one.** The depths that the chart shows are those that the ship floats in, and the tide is added to both.
- **The clock** runs once, twice or four times as fast. It returns to once at a turn, near a quay and when the user is wanted.
- **The advice** at the foot of the picture says what a careful pilot would do next, and which key does it.
- **The traffic** keeps out of the way or passes by the rules. Each job says how much of it there is, from nobody to a busy day with a large ship to be met in the channel. The long bridge rises for the ships that go under it, and its state is part of the passage.
- **The lock** is the way into the Old Dock. Its gates and its water are part of the passage.
- **The tide's page** shows the hours at which a deep ship has water enough, and lets no other be begun. The day's page offers only what is possible together.
- **Fog.** The radar takes the place of the small chart. It turns once in two and a half seconds.
- **The robot pilot** gives the input that a player gives. It sails the ship behind the title, and proves the jobs.
- **The radio's words** are made on the machine by `apps/speech`, and are shown as well.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Tugwhistle-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **What is kept** is in `Choices:Games.Tugwhistle.Best`: how many jobs are open, the stars and the best time of each, and the day with its own.
- **Headless.** `Engine-<cpu> -headless` does a job or a day and prints its line; `Tugwhistle$Args` is for the suites.

### 3.29 Winterflight

!Winterflight is a flight in a wingsuit from the top of !WinterGames' mountain to !Rimemere's lake. There are four flights, and the first, over the valley only, is for practice. A flight is a fast run close to the snow, a cliff called the Doorstep, a quiet glide, a parachute, and a landing on a ring on the ice, where the other twin comes with a dog sledge and hugs the user. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/WINTERFLIGHT.md` gives the design.

- **One place.** The mountain, the village and the lake have one set of coordinates, so the flight is unbroken.
- **What is seen is what is solid.** The rocks are one list. The scene is built from it, and the flight is tested against it. The trees and the village's houses are solid in the same way.
- **The Prow** is where the three flights from the mountain begin: a narrow rock over a sheer wall. The user walks out, leans over the end to look straight down, may step back, and jumps when they choose.
- **The end at a rock.** The game looks ahead along the way the user is going. It warns with a note, an amber edge and an arrow. If the user flies on, the flight ends in white powder a tenth of a second before the rock. No accident is shown.
- **Trying again** starts from the last third of the run that was reached. Such a flight has no medal, but it opens the next flight.
- **The parachute** follows !Driftwing's rules, from one header that both games are built with (`apps/daredown/src/softwing.h`). A mark on the snow shows where the user will land, and a dial shows the wind. A landing in a turn is a roll in the snow.
- **The two moods.** Field of view, camera, trembling, blown snow, wind and music all change in about three seconds at the Doorstep.
- **The calm picture** (K) has no trembling, a fixed field of view and a level horizon.
- **The helping hand** (H) leans the user to the line, away from rock and to the ring. With it on, silver is the best medal of the two harder flights.
- **The robot flyer** gives the input that a player gives. It flies behind the title, and proves the medals.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Winterflight-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **What is kept** is in `Choices:Games.Winterflight.Best`: the best result of each flight, and if the helping hand was on.
- **Headless.** `Engine-<cpu> -headless` flies a flight and prints its line; `Winterflight$Args` is for the suites.

### 3.30 Slipwake

!Slipwake is a lifeboat in the bay of !Kerbtide and !Driftwing. The coastguard calls on the radio, and the user goes down the slip, looks for those who are stuck, tired or lost, takes them aboard or tows them, and brings them home. There are ten shouts and a free patrol. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/SLIPWAKE.md` gives the design.

- **Two boats** handle differently: *Glimmer* is quick and is thrown about, and *Lodestar* is slower and goes through the sea. The lever has notches and stays where it is put.
- **The sea moves the boat** in the game's own sums, by !Leewhistle's rule for the waves, and what is drawn is that same sea.
- **The search.** A call gives a rough place. How far off somebody can be seen depends on the light, the fog, the searchlight and the flares.
- **Alongside.** A ring fills while the boat lies close and steady, faster in the lee, and each full ring brings one person aboard. A tow rope stretches, and parts when it is pulled too hard.
- **Nobody is hurt.** After too long a time the coastguard picks them up.
- **The robot** gives the input that a player gives, and proves the shouts.
- **The radio's words** are made on the machine by `apps/speech`, and are shown as well.
- **The picture by the graphics processor.** The helper is `Slipwake-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **What is kept** is in `Choices:Games.Slipwake`: the window's size, the detail, and the logbook with the stars and the best time of each shout.
- **Headless.** `Engine-<cpu> -headless` does a shout and prints its line; `Slipwake$Args` is for the suites.

### 3.31 Volleytide

!Volleytide is beach volleyball at the net in !Kerbtide's bay. The user is one of the twins, the other is their partner, and other people come to play them. It is a [ROSAPPS](../key/K14-rosapps.md) application with an engine. `docs/VOLLEYTIDE.md` gives the design.

- **The path.** When the ball is struck, its whole path to the sand is worked out, by the same steps that then move it. The mark on the sand, the ring on the ball and the other players all read that path.
- **One key.** What it does depends on the ball and the player: a pass, a set, a jump, a hit, a block or a dive. A card names it before it is pressed. The moment of the key decides how well the stroke goes.
- **The other players** give the input that a user gives, with errors of their own. Each has numbers for speed, jump, hands, power and sense, and habits that the user can learn.
- **The season** is nine matches. A match that is won opens the next one. There are also friendly games, seven lessons, and games for two users at one machine.
- **Three levels** change the speed of everything, the help with running, and how well the others play. A robot with a person's faults measures how many matches are won at each.
- **The cameras** hold the ball and the user's own player in the picture, and the arrows go the way they point in each.
- **The replay** shows a fine point again from the last seconds of the match, which waits.
- **The picture by the graphics processor.** The engine asks for its helper with `film want Volleytide-gl`. The picture by the processor is by Daredown's painter, from the same scene.
- **What is kept** is in `Choices:Games.Volleytide.Best`: the season, the stars of the lessons, the records, the hall of fame and the choices.
- **Headless.** `Engine-<cpu> -headless` plays a match and prints its line; `Volleytide$Args` is for the suites.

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
- **M22-R37** Puttlewick 3D shall give the same card and hash as Puttlewick for the same run, on `aarch64` and `x86_64`. (HLD-R27)
- **M22-R38** The ground that Puttlewick 3D shows shall be within 1.5 units of the height at which the ball rolls.
- **M22-R39** In each of its views Puttlewick 3D shall keep the ball in the picture and seen, but in a pipe or under water.
- **M22-R40** In each of its views a stroke in Puttlewick 3D shall go the other way from the drag, as the page is seen.
- **M22-R41** Puttlewick 3D shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R42** Puttlewick 3D shall keep its best rounds apart from Puttlewick's, and shall make no sound when `Games$Sound` is `off`.
- **M22-R43** Lamplighter 3D shall give the same score and hash as Lamplighter for the same run, on `aarch64` and `x86_64`. (HLD-R27)
- **M22-R44** In each of its views Lamplighter 3D shall keep the ball that is followed in the picture and seen, but for half a second at most.
- **M22-R45** In Lamplighter 3D a lit lamp shall light what is round it, by either painter.
- **M22-R46** Lamplighter 3D shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R47** Lamplighter 3D shall keep its best scores apart from Lamplighter's, and shall make no sound when `Games$Sound` is `off`.
- **M22-R48** For the same keys and seed, everything in Reefhawk 3D's rules shall be at each frame what it is in Reefhawk's. (HLD-R27)
- **M22-R49** Reefhawk 3D shall show each gun of a ship on the screen within its hit box, and each aircraft, bullet, shot and pickup where the rules have it, and shall draw nothing over a bullet.
- **M22-R50** Reefhawk 3D shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R51** Reefhawk 3D shall pause when its window loses the input or is hidden, keep its best scores apart from Reefhawk's, and make no sound when `Games$Sound` is `off`.
- **M22-R52** For the same keys and seed, everything in Hivebane 3D's rules shall be at each frame what it is in Hivebane's. (HLD-R27)
- **M22-R53** Hivebane 3D shall show each wall's edge where the rules have it, and each creature, shot and pickup where the rules have it.
- **M22-R54** Hivebane 3D shall give each bullet, and each place that a boss is about to strike or is striking, a mark that nothing in the scene covers and no light changes.
- **M22-R55** Hivebane 3D shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R56** When the user presses F2, Hivebane 3D shall turn few flashes on or off, and keep that in the user's Choices.
- **M22-R57** Hivebane 3D shall pause when its window loses the input or is hidden, keep its best scores apart from Hivebane's, and make no sound when `Games$Sound` is `off`.
- **M22-R58** When the user presses G in a game, Hivebane 3D shall give the Wren every gun at full power, four wisps and full speed, or stop doing so; it shall say so in the window, and it shall not keep that game's score in the table.
- **M22-R59** For the same input, a run in Winter Games shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R60** Each course of Winter Games shall be one that its robot rider finishes with the gold medal, by the input that a player has.
- **M22-R61** Winter Games shall show the snow of a piste where the board rides on it.
- **M22-R62** When a player wins a medal on a piste, Winter Games shall open the next piste of that contest, and keep the medal, the result and the run in the user's Choices.
- **M22-R63** Winter Games shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R64** Winter Games shall pause a run when its window loses the input, and make no sound when `Games$Sound` is `off`.
- **M22-R65** When the user presses M, other than while a name is typed, a game that has background music shall turn it off or on, shall still make its effects, and shall keep the choice in `Choices:Games.Music`. The games are Hivebane, Hivebane 3D, Galaxigans 3D, Tidewind, Tidewind 3D, Reefhawk, Reefhawk 3D, Lamplighter, Lamplighter 3D, Winter Games, Kerbtide, Surftide, Driftwing, Sandspoke, Volleytide, Rimemere, Combfell, Sixpaw, Drone Defender, Leewhistle, Shoalglass, Tugwhistle, Slipwake, Winterflight, and, at their titles, Spindrift and Gemsmith.
- **M22-R66** A game that has background music shall start with it off when `Choices:Games.Music` says `off`, whichever game wrote that.
- **M22-R67** For the same input, a run in Kerbtide shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R68** Each graded round of Kerbtide shall be one that its robot skater finishes with the gold medal, by the input that a player has.
- **M22-R69** Kerbtide shall show the ground of the park, the promenade and the ramp where the board rolls on it.
- **M22-R70** Kerbtide shall name each trick that ends on the wheels, and shall give no points for a chain that ends in a fall.
- **M22-R71** When a player wins a medal in a round, Kerbtide shall open the next round of that event, and keep the medal, the result and the run in the user's Choices.
- **M22-R72** Kerbtide shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R73** Kerbtide shall pause a run when its window loses the input, and make no sound when `Games$Sound` is `off`.
- **M22-R74** For the same input, a run in Surftide shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R75** Each round of Surftide's four events shall be one that its robot surfer finishes with the gold medal, by the input that a player has.
- **M22-R76** Surftide shall name each move that is finished, and shall show the five judges' marks from which a wave's score is made.
- **M22-R77** When a player wins a medal in a round, Surftide shall open the next round of that event, and keep the medal and the result in the user's Choices.
- **M22-R78** Surftide shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R79** Surftide shall pause a run when its window loses the input, and make no sound when `Games$Sound` is `off`.
- **M22-R80** For the same input, an outing in Driftwing shall end at the same place, with the same charge and hash, on both processors. (HLD-R27)
- **M22-R81** From a beach, a sandbar, the end of the pier or a flat roof, Driftwing shall let a player take off by holding one key.
- **M22-R82** When the flyer or the wing touches a building, a tree, a mast, a lamp or a bridge in the air, Driftwing shall crumple the wing and bring the flyer down unhurt, and shall begin again at the front with a whole wing at a new press of the key; after a tumble, or a landing in the water, the player shall stand again on dry ground, able to take off.
- **M22-R83** While the battery is on, Driftwing shall spend it by the motor's power, shall give one soft sound at a quarter left, and shall fill it on a beach.
- **M22-R84** Driftwing shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R85** Driftwing shall pause an outing when its window loses the input, and make no sound when `Games$Sound` is `off`.
- **M22-R86** When the player presses C in the air or on the ground, Driftwing shall take a picture without holding up the flight, and shall put it in the scrapbook at the place of what it shows, or on a loose page.
- **M22-R87** Driftwing's scrapbook shall hold at most sixty pictures, shall refuse one more without losing any, shall take one out only when the key is pressed twice, and shall open when its index or a picture is damaged.
- **M22-R88** For the same input, a ride in Sandspoke shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R89** Each round of Sandspoke's six events shall be one that its robot rider finishes with the gold medal, by the input that a player has, and to finish a first round shall earn a medal.
- **M22-R90** Sandspoke shall show the ground of the Diggings and the park where the wheels roll on it, and shall let no rider through what stands there.
- **M22-R91** Sandspoke shall name each trick that ends on the wheels, and shall give no points for a chain that ends in a fall.
- **M22-R92** When a player wins a medal in a round, Sandspoke shall open the next round of that event, and keep the medal and the result in the user's Choices.
- **M22-R93** Sandspoke shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R94** Sandspoke shall pause a ride when its window loses the input, and make no sound when `Games$Sound` is `off`.
- **M22-R95** For the same input and the same seed, a go in Rimemere shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R96** The gold medal of each round of Rimemere's five events shall be one that its robot skater can win, by the input that a player has. One who does nothing shall win no medal.
- **M22-R97** Whatever keys are pressed, Rimemere shall keep every skater on the lake and every skier on the track, and shall never end or hold up a go because of a fall.
- **M22-R98** Rimemere shall play the waltz by the steps of the dance, so that each lantern's time is one bar of the tune, also after a pause and after the music has been turned off and on.
- **M22-R99** When a player wins a medal in a round, Rimemere shall open the next round of that event, and keep the medal and the result in the user's Choices.
- **M22-R100** Rimemere shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R101** Rimemere shall pause a go when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R102** For the same input and the same seed, a night in Combfell and its morning shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R103** Combfell shall neither make nor lose snow: the sum of all points and of what the blade carries shall stay the same from the first step of a night to the last.
- **M22-R104** The gold medal of each of Combfell's six jobs shall be one that its robot driver can win, by the input that a player has. One who does nothing shall win no medal.
- **M22-R105** Whatever keys are pressed, Combfell's machine shall stay on the snow of its job, upright, and able to drive back to its garage.
- **M22-R106** When a player wins a medal in a job, Combfell shall open the next, and keep the medal and the result in the user's Choices.
- **M22-R107** Combfell shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R108** Combfell shall pause a night when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R109** For the same input and the same seed, a trip in Sixpaw shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R110** The gold medal of each of Sixpaw's six deliveries and three timed trails shall be one that its robot driver can win, by the input that a player has. One who does nothing shall win no medal.
- **M22-R111** Whatever keys are pressed, Sixpaw's team shall stay on the snow of the valley, out of the village and out of the huts, and able to go on.
- **M22-R112** When a player wins a medal in Sixpaw's first delivery, Sixpaw shall open the other deliveries and the first timed trail; a medal in a timed trail shall open the next. It shall keep the medals and the results in the user's Choices.
- **M22-R113** Sixpaw shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R114** Sixpaw shall pause a trip when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R115** For the same input and the same seed, a watch in Drone Defender shall give the same result, points and hash on both processors. (HLD-R27)
- **M22-R116** Each of Drone Defender's ten watches shall be one that its robot pilot can hold, by the input that a player has.
- **M22-R117** A missile in Drone Defender shall not be fired until the user has been warned for two seconds, there shall be at most one in the air, and a hard roll one to two seconds before it strikes shall defeat most of them.
- **M22-R118** What the controller says in Drone Defender shall also be shown in writing.
- **M22-R119** Drone Defender shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R120** Drone Defender shall pause a watch when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R121** For the same input, a sail in Leewhistle shall end at the same place, with the same hash, on both processors. (HLD-R27)
- **M22-R122** Leewhistle shall show each gust on the water where the sail feels it, by either painter.
- **M22-R123** When the boat tips over, runs on to sand or lies against a jetty in Leewhistle, the user shall be able to sail on by the keys that the game names.
- **M22-R124** Leewhistle's robot shall go round the buoy each way in each wind, and to each of the chart's nine places and back in each boat, by the input that a player has.
- **M22-R125** Leewhistle shall hail each boat that comes near the ships' channel, and shall let none go farther than 25 metres over its line.
- **M22-R126** Leewhistle shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R127** Leewhistle shall pause a sail when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R128** For the same input, a dive in Shoalglass shall end at the same place, with the same air and hash, on both processors. (HLD-R27)
- **M22-R129** Shoalglass shall show in a region only the kinds that belong to it, and at least one of each of them.
- **M22-R130** Whatever keys are pressed, Shoalglass's diver shall stay above the reef's bed and inside its water, and shall rise to the surface when the air is used up.
- **M22-R131** When the user takes a picture, Shoalglass shall put it in the album as a PNG file with the names of what is in it, where it was taken and how deep.
- **M22-R132** Shoalglass's album shall hold at most 240 pictures, shall take one out only when X is pressed twice, and shall open when its index is damaged.
- **M22-R133** Shoalglass shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R134** Shoalglass shall pause a dive when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R135** At its title, a game that shows a person shall let the user play as a boy or as a girl, with the same rules for both, and shall keep the choice in `Choices:Games.Player` for all of these games. The games are Winter Games, Kerbtide, Surftide, Driftwing, Sandspoke, Volleytide, Rimemere, Combfell, Sixpaw, Drone Defender, Leewhistle, Shoalglass, Tugwhistle, Slipwake, Winterflight and Galaxigans 3D.
- **M22-R136** For the same keys and seed, everything in Galaxigans 3D's rules shall be at each step what it is in Galaxigans'. (HLD-R27)
- **M22-R137** Galaxigans 3D shall show each creature, the ship, the saucer, the boss and each mine where the rules have it, and shall keep its camera still while the ship can be hit.
- **M22-R138** Galaxigans 3D shall give each shot, bomb and mine, and the boss's beam, a mark that nothing in the scene covers and no light changes.
- **M22-R139** Galaxigans 3D shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R140** Galaxigans 3D shall pause when its window loses the input or is hidden, shall draw no new frame while it is paused, shall keep its hall of fame apart from Galaxigans', and shall make no sound when `Games$Sound` is `off`.
- **M22-R141** When the user presses F2, Galaxigans 3D shall turn few flashes on or off, and keep that in the user's Choices.
- **M22-R142** For the same keys, everything in Tidewind 3D's rules shall be at each step what it is in Tidewind's. (HLD-R27)
- **M22-R143** Tidewind 3D shall show land in the plane of play where the rules have it and nowhere else, with no holes in it, and shall show Mo and each thing that the flat game would draw at its place.
- **M22-R144** Tidewind 3D shall keep its camera square to the plane of play.
- **M22-R145** Tidewind 3D shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R146** Tidewind 3D shall pause when its window loses the input or is hidden, shall draw no new frame while it is paused, shall keep its hall of fame apart from Tidewind's, and shall make no sound when `Games$Sound` is `off`.
- **M22-R147** When the user presses F2, Tidewind 3D shall turn few flashes on or off, and keep that in the user's Choices.
- **M22-R150** For the same input, a passage in Tugwhistle shall give the same place, orders, stars and hash on both processors. (HLD-R27)
- **M22-R151** Each of Tugwhistle's ten jobs shall be one that its robot pilot can do with three stars, by the input that a player has.
- **M22-R152** Whatever keys are pressed, no ship or tug in Tugwhistle shall be lost and nobody shall be hurt. A ship that touches the ground or meets a quay too hard shall be held by the tugs or come off again, and the user shall be able to go on from the last place that was kept.
- **M22-R153** While its hints are shown, Tugwhistle shall say what is to be done next and with which key, so that somebody who knows only what is on the screen can finish each job.
- **M22-R154** Tugwhistle shall not begin a job whose hour the user chooses at an hour that leaves the ship less than one metre of water at the shallowest place of her way.
- **M22-R155** What is said on Tugwhistle's radio shall also be shown in writing.
- **M22-R156** When a user finishes a job, Tugwhistle shall open the next, and keep the stars and the time in the user's Choices.
- **M22-R157** Tugwhistle shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R158** Tugwhistle shall pause a passage when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R170** For the same input, a flight in Winterflight shall give the same result, medal and hash on both processors. (HLD-R27)
- **M22-R171** The gold medal of each of Winterflight's four flights shall be one that its robot flyer can win, by the input that a player has.
- **M22-R172** Winterflight shall warn by sound and by picture before a rock is reached, and shall end the flight before the rock is touched. It shall show no injury.
- **M22-R173** Whatever keys are pressed, no flight in Winterflight shall end at a rock after the Doorstep, and the canopy shall open by itself when the user does not open it.
- **M22-R174** After a flight that ended at a rock or in the snow, Space shall begin again from the last part of the run that was reached.
- **M22-R175** When a user has flown a flight to its end, Winterflight shall open the next, and keep the medal and the result in the user's Choices.
- **M22-R176** Winterflight shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R177** Winterflight shall pause a flight when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R178** A tree that the user flies into shall end a flight in Winterflight, in the suit and under the parachute, without injury shown.
- **M22-R179** On the Prow, Winterflight shall wait for the user without limit, and shall let them step back until they jump.
- **M22-R180** For the same input, a shout in Slipwake shall give the same time, stars and hash on both processors. (HLD-R27)
- **M22-R181** Each of Slipwake's ten shouts shall be one that its robot can bring home with three stars, by the input that a player has.
- **M22-R182** Nobody in Slipwake shall come to harm. If the user takes too long, the coastguard shall pick up those who are left, and the user shall be able to try the shout again.
- **M22-R183** What the coastguard says in Slipwake shall also be shown in writing, and R shall say the last call again.
- **M22-R184** When a user finishes a shout, Slipwake shall open the next, and keep the stars and the best time in the user's Choices.
- **M22-R185** Slipwake shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R186** Slipwake shall pause a shout when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.
- **M22-R190** For the same input, a match in Volleytide shall give the same points and hash on both processors. (HLD-R27)
- **M22-R191** Volleytide shall name the stroke that the key will make, and show where the ball will come down and when to press, before the key is pressed.
- **M22-R192** A rally in Volleytide shall go to the side that wins it by the rules of `docs/VOLLEYTIDE.md`, section 2, with three touches a side at most, and a game shall be won by two clear points.
- **M22-R193** Each match of Volleytide's season shall be one that its robot can win at every level below Keen, by the input that a player has.
- **M22-R194** While the ball is in play, Volleytide shall keep the ball and the user's own player in the picture in every view.
- **M22-R195** When a user wins a match of the season, Volleytide shall open the next, and keep the result in the user's Choices.
- **M22-R196** Volleytide shall draw with the graphics processor where the shell has one, and with the processor where it has none or its helper stops.
- **M22-R197** Volleytide shall pause a match when its window loses the input, shall draw no new frame while it is paused, and shall make no sound when `Games$Sound` is `off`.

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
| `Choices:Games.Puttlewick3D.Scores` | Puttlewick 3D's best rounds on its first course |
| `Choices:Games.Puttlewick3D.ThePleasureGardens.Scores` | Those on its second |
| `Puttlewick3D$Dir`, `Puttlewick3D$Args` | Puttlewick 3D's directory, and its arguments for the suites |
| `Choices:Games.Lamplighter3D.Scores`, `Lightkeeper3D.Scores`, `Signalman3D.Scores` | Lamplighter 3D's best scores on each table |
| `Lamplighter3D$Dir`, `Lamplighter3D$Args` | Lamplighter 3D's directory, and its arguments for the suites |
| `Choices:Games.Reefhawk3D.Scores`, `Choices:Games.Reefhawk3D.Size` | Reefhawk 3D's best scores, and its window's width |
| `Choices:Games.WinterGames.Best`, `Choices:Games.WinterGames.Size`, `Choices:Games.WinterGames.Detail` | Winter Games' results and best runs, its window's width, and its light or full picture |
| `Choices:Games.Kerbtide.Best`, `Choices:Games.Kerbtide.Size`, `Choices:Games.Kerbtide.Detail` | Kerbtide's results and best runs, its window's width, and its light or full picture |
| `Choices:Games.Surftide.Best`, `Choices:Games.Surftide.Size`, `Choices:Games.Surftide.Detail` | Surftide's results and medals, its window's width, and its light or full picture |
| `Choices:Games.Sandspoke.Best`, `Choices:Games.Sandspoke.Size`, `Choices:Games.Sandspoke.Detail` | Sandspoke's results, medals and best pump rides, its window's width, and its light or full picture |
| `Choices:Games.Rimemere.Best`, `Choices:Games.Rimemere.Size`, `Choices:Games.Rimemere.Detail` | Rimemere's results, medals, best runs and what has been found in free skating, its window's width, and its light or full picture |
| `Choices:Games.Combfell.Best`, `Choices:Games.Combfell.Size`, `Choices:Games.Combfell.Detail` | Combfell's results and medals, its window's width, and its light or full picture |
| `Choices:Games.Sixpaw.Best`, `Choices:Games.Sixpaw.Size`, `Choices:Games.Sixpaw.Detail` | Sixpaw's results, medals, best runs of the timed trails and the sights seen, its window's width, and its light or full picture |
| `Choices:Games.DroneDefender` | A folder: Drone Defender's stars, best points, and settings |
| `Choices:Games.Tugwhistle.Best`, `Choices:Games.Tugwhistle.Size`, `Choices:Games.Tugwhistle.Detail` | Tugwhistle's open jobs, stars, best times and day, its window's width, and its light or full picture |
| `Choices:Games.Winterflight.Best`, `Choices:Games.Winterflight.Size`, `Choices:Games.Winterflight.Detail` | Winterflight's best results, its window's width, and its light or full picture |
| `Choices:Games.Volleytide.Best`, `Choices:Games.Volleytide.Size`, `Choices:Games.Volleytide.Detail` | Volleytide's season, stars, records and choices, its window's width, and its light or full picture |
| `Choices:Games.Driftwing.Flown`, `Choices:Games.Driftwing.Size`, `Choices:Games.Driftwing.Detail` | What Driftwing keeps of the outings, its window's width, and its light or full picture |
| `Choices:Games.Driftwing.Scrapbook` | A folder: Driftwing's scrapbook, `Index` and at most sixty PNG pictures |
| `Choices:Games.Leewhistle.Size`, `Choices:Games.Leewhistle.Detail` | Leewhistle's window's width, and its light or full picture |
| `Choices:Games.Shoalglass.Album` | A folder: Shoalglass's album, `Index` and at most 240 PNG pictures |
| `Choices:Games.Shoalglass.Region`, `Choices:Games.Shoalglass.Size`, `Choices:Games.Shoalglass.Detail` | The sea that was dived in last, Shoalglass's window's width, and its light or full picture |
| `Reefhawk3D$Dir`, `Reefhawk3D$Args` | Reefhawk 3D's directory, and its arguments for the suites |
| `Choices:Games.Hivebane3D.Scores`, `Choices:Games.Hivebane3D.Size`, `Choices:Games.Hivebane3D.Flashes` | Hivebane 3D's best scores, its window's width, and `few` or `soft` |
| `Hivebane3D$Dir`, `Hivebane3D$Args` | Hivebane 3D's directory, and its arguments for the suites |
| `Choices:Games.Galaxigans3D.Hall`, `Choices:Games.Galaxigans3D.Size`, `Choices:Games.Galaxigans3D.Flashes` | Galaxigans 3D's best scores, its window's width, and `few` or `soft` |
| `Galaxigans3D$Dir`, `Galaxigans3D$Args` | Galaxigans 3D's directory, and its arguments for the suites |
| `Choices:Games.Tidewind3D.Hall`, `Choices:Games.Tidewind3D.Size`, `Choices:Games.Tidewind3D.Flashes` | Tidewind 3D's best scores, its window's width, and `few` or `soft` |
| `Tidewind3D$Dir`, `Tidewind3D$Args` | Tidewind 3D's directory, and its arguments for the suites |
| `WinterGames$Dir`, `WinterGames$Args` | Winter Games' directory, and its arguments for the suites |
| `Kerbtide$Dir`, `Kerbtide$Args` | Kerbtide's directory, and its arguments for the suites |
| `Surftide$Dir`, `Surftide$Args` | Surftide's directory, and its arguments for the suites |
| `Sandspoke$Dir`, `Sandspoke$Args` | Sandspoke's directory, and its arguments for the suites |
| `Rimemere$Dir`, `Rimemere$Args` | Rimemere's directory, and its arguments for the suites |
| `Combfell$Dir`, `Combfell$Args` | Combfell's directory, and its arguments for the suites |
| `Sixpaw$Dir`, `Sixpaw$Args` | Sixpaw's directory, and its arguments for the suites |
| `DroneDefender$Dir`, `DroneDefender$Args` | Drone Defender's directory, and its arguments for the suites |
| `Tugwhistle$Dir`, `Tugwhistle$Args` | Tugwhistle's directory, and its arguments for the suites |
| `Winterflight$Dir`, `Winterflight$Args` | Winterflight's directory, and its arguments for the suites |
| `Volleytide$Dir`, `Volleytide$Args` | Volleytide's directory, and its arguments for the suites |
| `Driftwing$Dir`, `Driftwing$Args` | Driftwing's directory, and its arguments for the suites |
| `Leewhistle$Dir`, `Leewhistle$Args` | Leewhistle's directory, and its arguments for the suites |
| `Shoalglass$Dir`, `Shoalglass$Args` | Shoalglass's directory, and its arguments for the suites |
| `Choices:Games.Player` | `girl` or `boy`: whom the user plays in each game that shows a person (M22-R135) |
| `Choices:Games.Music` | `off`: no background music in any game; the effects stay. Written by M (M22-R65) |
| `Games$Sound` | `off`: no sound from Lamplighter, Lamplighter 3D, Puttlewick, Puttlewick 3D, Reefhawk 3D, Hivebane 3D, Galaxigans 3D, Tidewind 3D, Winter Games, Kerbtide, Surftide, Driftwing, Sandspoke, Rimemere, Combfell, Sixpaw, Drone Defender, Leewhistle, Shoalglass, Tugwhistle, Slipwake, Winterflight, Volleytide or Daredown |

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
| `ports-puttlewick3d` | box | Puttlewick's expected runs by this packaged engine (M22-R37); then the game in its window: the title, a stroke by a drag (M22-R40) and by the keys, looking round, the three views, the pause, a hole of each course, the first course's proofs played through to the card, three letters kept in its own table (M22-R42), the graphics processor's painter on software GL against the processor's (M22-R41), and closing |
| `puttlewick3d-mac` | host | The expected runs (M22-R37), each hole's proof and its ground (M22-R38), careless strokes on every hole in every view (M22-R39), the drag (M22-R40), the camera, the title's buttons, the tables (M22-R42), and the pictures by both painters |
| `ports-lamplighter3d` | box | Lamplighter's expected runs by this packaged engine (M22-R43); then the game in its window: the title, a click, the plunger, each flipper, the three views, the pause, the demonstration, three letters kept in its own table (M22-R47), the tables by arrow, by ADJUST and by name, the graphics processor's painter on software GL against the processor's (M22-R46), and closing |
| `lamplighter3d-mac` | host | The expected runs (M22-R43), the scene's models and the bridges' height, whole games on each table in each view (M22-R44), the title's names, the scores (M22-R47), the lamps' light and the night (M22-R45), and the pictures by both painters |
| `ports-reefhawk3d` | box | The expected runs by this packaged engine; then the game in its window: the title, the card, play by the keys, the pause (M22-R51), leaving, F1, each stage, a boss, three letters kept in its own table (M22-R51), the graphics processor's painter on software GL against the processor's (M22-R50), and closing |
| `reefhawk3d-mac` | host | Nineteen games against Reefhawk's own program (M22-R48), what is seen against the hit boxes over every stage (M22-R49), the models, the scores (M22-R51), and the pictures by both painters at each quality |
| `ports-hivebane3d` | box | The expected runs by this packaged engine; then the game in its window: the title, the card, play by the keys, the pause (M22-R57), F2 (M22-R56), G (M22-R58), F1, leaving, each stage, a boss and its report, three letters kept in its own table (M22-R57), the graphics processor's painter on software GL against the processor's (M22-R55), and closing |
| `hivebane3d-mac` | host | Nineteen games against Hivebane's own program (M22-R52), every pixel of the walls and what is seen over every stage (M22-R53), the marks (M22-R54), the models, the scores (M22-R57), and the pictures by both painters at each quality |
| `ports-galaxigans3d` | box | The expected runs by this packaged engine (M22-R136); then the game in its window: the title and its two pilots (M22-R135), play by the keys, the pause (M22-R140), F2 (M22-R141), F1, leaving, the boss's wave, a wave cleared, three letters kept in its own hall of fame (M22-R140), the graphics processor's painter on software GL against the processor's (M22-R139), and closing |
| `galaxigans3d-mac` | host | Ten games against Galaxigans' own program (M22-R136), what is seen and marked against the rules over twenty-four waves (M22-R137, M22-R138), the models, the hall of fame, the pause (M22-R140), and every kind of screen by both painters |
| `ports-tidewind3d` | box | The expected runs by this packaged engine (M22-R142); then the game in its window: the title and its menu, play by the keys, the pause (M22-R146), F2 (M22-R147), F1, leaving, each part of the coast, a name kept in its own hall of fame (M22-R146), the graphics processor's painter on software GL against the processor's (M22-R145), and closing |
| `tidewind3d-mac` | host | The whole game by its recorded runs against Tidewind's own end (M22-R142), the land of every level against the rules and what is seen (M22-R143, M22-R144), the models, the processor's painter at every size, the hall of fame, the pause (M22-R146), and every part of the coast by both painters |
| `ports-game-music` | box | M in each of the twenty-six games with background music, and the choice read again by the next start (M22-R65, M22-R66) |
| `ports-wintergames` | box | The expected runs by the packaged engine (M22-R59); then the game in its window: the title, the mountain, a run by the keys, the pause (M22-R64), each contest by the robot, a medal kept (M22-R62), the graphics processor's painter on software GL against the processor's (M22-R63), and closing |
| `wintergames-mac` | host | The expected runs (M22-R59), each course won by the robot (M22-R60), the ground seen against the ground ridden (M22-R61), the levels, careless hands, the keys alone, the points, what is kept (M22-R62), the sounds, and the pictures by both painters (M22-R63) |
| `ports-kerbtide` | box | The expected runs by the packaged engine (M22-R67); then the game in its window: the title, the town, a run by the keys, the pause (M22-R73), each event by the robot, a medal kept (M22-R71), the graphics processor's painter on software GL against the processor's (M22-R72), and closing |
| `ports-surftide` | box | The expected runs by the packaged engine (M22-R74); then the game in its window: the title, the beach, a wave caught and ridden by the keys, the pause (M22-R79), each event by the robot, a medal kept (M22-R77), the graphics processor's painter on software GL against the processor's (M22-R78), and closing |
| `ports-sandspoke` | box | The expected rides by the packaged engine (M22-R88); then the game in its window: the title, the events, the plaza run by the keys, the pause (M22-R94), the race's gate, the free ride and its ten things, each event by the robot, the graphics processor's painter on software GL against the processor's (M22-R93), and closing |
| `ports-rimemere` | box | The expected goes by the packaged engine (M22-R95); then the game in its window: the title, the events, Long blades by the keys, the pause (M22-R101), a stone thrown at curling, free skating, each event by the robot, the graphics processor's painter on software GL against the processor's (M22-R100), and closing |
| `ports-combfell` | box | The expected nights by the packaged engine (M22-R102); then the game in its window: the title, the jobs, the nursery slope by the keys, the pause (M22-R108), three jobs by the robot, the graphics processor's painter on software GL against the processor's (M22-R107), and closing |
| `ports-sixpaw` | box | The expected trips by the packaged engine (M22-R109); then the game in its window: the title, the tasks, the first delivery by the keys, the pause (M22-R114), the map, free travel, three tasks by the robot, the graphics processor's painter on software GL against the processor's (M22-R113), and closing |
| `ports-dronedefender` | box | The expected watches by the packaged engine (M22-R115); then the game in its window: the title, a launch by the keys, the map, the pause (M22-R120), a watch by the robot, the graphics processor's painter on software GL against the processor's (M22-R119), and closing |
| `ports-tugwhistle` | box | The expected passages by the packaged engine (M22-R150); then the game in its window: the title, the ships, the tug by the keys, the pause (M22-R158), the chart, the page of the tide with an hour that is refused (M22-R154), a day put together and kept (M22-R156), the first job by the robot from the tug to the bridge, the outward job, the one by night, the way to the lock and the one in fog with its radar, a bridge by the keys, the graphics processor's painter on software GL against the processor's (M22-R157), and closing |
| `ports-slipwake` | box | The expected shouts by the packaged engine (M22-R180); then the game in its window: the title, a shout by the keys, the pause (M22-R186), shouts by the robot, the graphics processor's painter on software GL against the processor's (M22-R185), and closing |
| `ports-winterflight` | box | The expected flights by the packaged engine (M22-R170); then the game in its window: the title, the flights, the quiet flight by the keys to the dogs with a pause in it (M22-R177), a run that ends and is begun again (M22-R174), the four flights by the robot, the graphics processor's painter on software GL against the processor's (M22-R176), and closing |
| `ports-volleytide` | box | The expected matches by the packaged engine (M22-R190); then the game in its window: the title, the season and its shut match (M22-R195), a serve and a run by the keys, a pause (M22-R197), a lesson and two matches played by the computer, and the graphics processor's painter on software GL against the processor's (M22-R196) |
| `ports-driftwing` | box | The expected outings by the packaged engine (M22-R80); then the game in its window: the title, the time of day, a take-off (M22-R81), a turn, a glide and a height kept by the keys, the pause (M22-R85), a picture taken, seen in the scrapbook and taken out (M22-R86, M22-R87), each sky by the robot, the graphics processor's painter on software GL against the processor's (M22-R84), and closing |
| `ports-leewhistle` | box | The expected sails by the packaged engine (M22-R121); then the game in its window: the title, the boat and the wind chosen, pushed off the beach, sailing and turned by the keys, the pause (M22-R127), the chart, the views, the sizes, each wind by the robot, the graphics processor's painter on software GL against the processor's (M22-R126), and closing |
| `ports-shoalglass` | box | The expected dives by the packaged engine (M22-R128); then the game in its window: the title, off the boat, the snorkel, down with the tank, a turn, the pause (M22-R134), a picture taken and found as a PNG file in the album (M22-R131), the guide, the mask, the graphics processor's painter on software GL against the processor's and its photograph (M22-R133), and closing |
| `kerbtide-mac` | host | The expected runs (M22-R67), each round won by the robot (M22-R68), the ground seen against the ground skated (M22-R69), the rounds' order, careless hands, the keys alone and each trick by its keys, the points (M22-R70), what is kept (M22-R71), the sounds, and the pictures by both painters (M22-R72) |
| `surftide-mac` | host | The expected runs (M22-R74), each round won by the robot (M22-R75), the rounds' order, careless hands, the keys alone and each move by its keys, the wave's net, the judges' marks (M22-R76), what is kept (M22-R77), the sounds, and the pictures by both painters (M22-R78) |
| `sandspoke-mac` | host | The expected rides (M22-R88), each round won by the robot and a first round's bronze for finishing (M22-R89), the ground seen against the ground ridden and what is solid (M22-R90), careless hands, the points (M22-R91), what is kept (M22-R92), the sounds, and the pictures by both painters (M22-R93) |
| `rimemere-mac` | host | The expected goes (M22-R95), each round won by the robot and nothing for standing still (M22-R96), careless hands (M22-R97), the waltz found bar by bar and beat by beat in the sound (M22-R98), what is kept (M22-R99), the pause (M22-R101), the sounds, and the pictures by both painters (M22-R100) |
| `combfell-mac` | host | The expected nights (M22-R102), every grain of the snow counted (M22-R103), each job won by the robot and nothing for standing still (M22-R104), careless hands (M22-R105), what is kept (M22-R106), the pause (M22-R108), the sounds, and the pictures by both painters (M22-R107) |
| `sixpaw-mac` | host | The expected trips (M22-R109), each task won by the robot and nothing for standing still (M22-R110), careless hands (M22-R111), what is kept and what opens (M22-R112), the pause (M22-R114), the sounds with the paws, the howl and the tune found in them, and the pictures by both painters (M22-R113) |
| `dronedefender-mac` | host | The Shrike's figures in flight, a launch and a landing, each raider, a hundred missiles against each way of answering them (M22-R117), the controller's words (M22-R118), each watch held by the robot and flown again to the bit (M22-R115, M22-R116), careless hands, the sounds, the pictures by both painters (M22-R119), and the pause (M22-R120) |
| `tugwhistle-mac` | host | The expected passages, each of the ten jobs by the robot with three stars among them (M22-R150, M22-R151), each job and a day by the robot through the front end and its keys played again to the bit, careless hands (M22-R152), a made-up beginner who knows only what is on the screen (M22-R153), the page of the tide (M22-R154), the radio's lines (M22-R155), what is kept and what opens (M22-R156), the traffic, the lock, the sounds, the pictures by the graphics processor (M22-R157), and the pause (M22-R158) |
| `slipwake-mac` | host | The expected shouts (M22-R180), each of the ten by the robot with three stars (M22-R181), the boats, the tow, careless hands, the front by the keys, the mouse and a controller, the logbook (M22-R184), the sound, the radio (M22-R183), the pause (M22-R186) and both painters |
| `winterflight-mac` | host | The expected flights (M22-R170), gold by the robot in each (M22-R171), careless hands and every key held over the valley (M22-R172, M22-R173), the Prow by its keys (M22-R179), trees (M22-R178, also in `winterflightrun`), the clothes of both twins, the camera beside the towers, a newcomer who only taps, what is kept and what opens (M22-R175), the pause (M22-R177), the sounds and tunes measured, and the pictures by both painters (M22-R176) |
| `winterflight-runs` | host | The ground as drawn and as flown over, the glide, and 1,112 landings from several heights and winds: by the robot, by a person of ordinary skill with the arrow keys, and with the keys let go |
| `volleytide-mac` | host | The expected matches (M22-R190), the mark and the ball (M22-R191), the points, touches and ends of 24 matches (M22-R192), the season won by the keys and the matches won at each level (M22-R193), the ball and the player in the picture (M22-R194), what is kept and what opens (M22-R195), the seven lessons, ten people, careless hands, two users, the replay, the pause (M22-R197), the sounds, and the pictures of both painters (M22-R196) |
| `driftwing-mac` | host | The expected outings (M22-R80), a take-off from every beach, the pier's end and the roofs (M22-R81), the flight's numbers, the battery (M22-R83), landings, tumbles, the boat and flying into things (M22-R82), the robot's round of the bay under each sky, careless hands, the bay's land and what it costs to draw, what is kept, the animals and the companion's leading, the photographs (M22-R86), the scrapbook (M22-R87), the sounds, and the pictures by both painters (M22-R84) |
| `leewhistle-mac` | host | The expected sails (M22-R121), the gusts seen against the gusts felt, dot by dot, by both painters (M22-R122), the boat's speeds, tipping over, landing and launching, tying up and casting off (M22-R123), the robot round the buoy and to the nine places in both boats (M22-R124), the ships' channel (M22-R125), the bay's boats on the waves, careless hands, the keys and the mouse, the sounds and the coastguard's words, the pause (M22-R127), and the pictures by both painters (M22-R126) |
| `shoalglass-mac` | host | The expected dives (M22-R128), the reef, a minute of its animals' lives and which kinds are there (M22-R129), who flees and who does not, the names and notes, the diver by the keys, careless hands, the reef's edges and the end of the air (M22-R130), the camera (M22-R131), the album on the disc and a damaged index (M22-R132), the sounds, the pause (M22-R134), and the pictures by both painters (M22-R133) |

Each box suite is a file of its own, `tests/rosappstest_<name>.inc`, where `<name>` is what follows `ports-`; `ports-game-music` is `tests/rosappstest_gamemusic.inc`. !Galaxigans is checked by the game pane's suites, listed in [the game pane](M07-gamepane.md).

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
- `apps/reefhawk/DESIGN.md`, `apps/hivebane/DESIGN.md`, `apps/blightward/DESIGN.md`, `apps/lamplighter/DESIGN.md`, `docs/PUTTLEWICK.md` and `docs/DAREDOWN.md`, the games' own designs. The other games name theirs in section 3

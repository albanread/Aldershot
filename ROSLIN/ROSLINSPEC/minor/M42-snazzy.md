# M42 !Snazzy, textures and text effects

!Snazzy makes pictures by procedure: textures, words with effects, and filters, among them the user's own in Lua. This chapter specifies the program, its recipe file and how a script is shut in. The design, with the reasons for it, is `docs/SNAZZY.md`.

## 1. Purpose

A user makes a texture or a decorated word for another program, by clicks alone. One who wants more writes a filter.

| Path | Content |
|---|---|
| `apps/snazzy/engine.cpp`, `kinds.cpp` | The steps and their settings |
| `apps/snazzy/maths.hpp` | The sums that both processors do alike |
| `apps/snazzy/words.cpp` | Words as a shape |
| `apps/snazzy/recipe.cpp` | The recipe file |
| `apps/snazzy/script.cpp` | Lua, and the process that it runs in |
| `apps/snazzy/snazzy.cpp`, `worker.hpp` | The window, and the thread that makes pictures |
| `apps/snazzy/Recipes/`, `Filters/` | The ready-made pictures and the sample filters |

- A **step** is one texture, filter, set of words or script, with its settings.
- A **recipe** is a size, a seed and a list of steps. It is a text file of type &A90.
- The **seed** is the number that every pattern of chance comes from.

## 2. Context

```mermaid
flowchart LR
    U[the user] --> W["the window"]
    F["a recipe or a script, from anyone"] --> W
    W --> T["the thread: steps in turn"]
    T <-->|"a script, a picture, over a socket"| S["a process shut in, with Lua"]
    W -->|"PNG, sprite, recipe"| O["a file, a program or the clipboard"]
```

The window is made with [Declaritive](../key/K13-declaritive.md).

## 3. Behaviour

1. At each change the thread makes a small preview and then a finer one. A newer change stops the work on an older one.
2. A picture is saved, or put on the clipboard, by making the recipe again at the size asked for.
3. Distances in settings are parts of the picture's width, so that size does not change the look.
4. A script runs in a process of its own, `!RunImage -filter`, started for it and ended after it. The process closes everything but its socket, limits its memory, time and files, and gives up all system calls but those for reading and writing that socket, for memory that cannot be run, for the clock and for ending. Only then does it read the script.
5. A script that fails, or is stopped, leaves the picture as it was before that step. The fault is shown in plain words, with its line.
6. A recipe is read line by line. What is unknown or out of range is left out or put into range, and the user is told.
7. While a recipe has changes that are not saved, a copy of it is written to `Choices/Snazzy.Recovery` once nothing has changed for five seconds, and at least each minute. If the application is stopped by a fault, its next start offers the copy, to open, to leave for later or to delete. A save, Discard and a quit that has asked remove it. The user's own file is written only by a save (`docs/UNSAVED.md`).

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M42-R01 | The window shall answer the pointer and the keys while a picture is made. | |
| M42-R02 | A recipe shall give the same bytes on arm64 and x86-64, with the same fonts. | |
| M42-R03 | A preview and the saved picture shall look the same at their different sizes. | |
| M42-R04 | A picture that is said to repeat shall have no visible join. | |
| M42-R05 | A script shall not open a file, start a program, use the network, send a signal or make code that can be run. | HLD-R23 |
| M42-R06 | A script that does not end, or asks for too much memory, shall be stopped, and the application shall go on. | |
| M42-R07 | If a script's process cannot be shut in, the script shall not be run. | |
| M42-R08 | No recipe, however damaged, shall end the application or make it ask for more than 4 million pixels. | |
| M42-R09 | A script's fault shall be told in plain words, with its line. | |
| M42-R10 | While !Snazzy has a recipe that is not saved, it shall keep a copy of it in Choices, and shall offer the copy after it has stopped without a proper end. | |

## 5. Tests

| Suite | What |
|---|---|
| `snazzy` | R02 to R08, with no window |
| `snazzy-window` | R01, R08 and R09, and each task of a user, by mouse and keyboard |
| `recover-snazzy` | R10: killed with unsaved work, and started again |

## 6. Limits

- 32 steps in a recipe, 500 letters of words, 64 K of script in each step, and 10 settings in a script.
- 4096 pixels along a side.
- A script has 64 MB, and 3 seconds with 12 more for each million pixels.
- On the Mac, where ROSLIN is only tested, the process of a script keeps its system calls. R05 then rests on Lua's having no function for any of them.

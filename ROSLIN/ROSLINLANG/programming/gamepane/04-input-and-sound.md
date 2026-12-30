# Input and sound

This chapter describes how a game pane program reads the keyboard and the pointer, and how it plays music and sound effects.

## Keys

Each key typed in the pane's window, with a code from 1 to 255, reaches the program. The input calls convert the capital letters A to Z to lower case, so that a key reads the same with or without Shift, and queue up to 64 keys. A program can ask about keys in two ways:

| Question | C call | Returns |
|---|---|---|
| The next key typed | `gamepane_input(1, &in)`, then `in.key` | The key's code, or 0 when none is waiting |
| Is a key held? | `gamepane_input(inkey, &in)`, then `in.held` | Non-zero while the key whose INKEY number is `inkey` is held |

An INKEY number is the negative number that BBC BASIC's `INKEY` uses to ask about one key. The most useful ones are these:

| Key | INKEY number | Key | INKEY number |
|---|---|---|---|
| Escape | -113 | Space | -99 |
| Return | -74 | Q | -17 |
| Z | -98 | X | -67 |
| A | -66 | S | -82 |
| Left arrow | -26 | Right arrow | -122 |
| Down arrow | -42 | Up arrow | -58 |

In `!GamePane`, a program that calls the SWIs is told which keys are held, from the keyboard itself. Elsewhere, and in the escape-stream languages, a key counts as held when it was typed in the last quarter of a second, and the keyboard's repeat keeps it held. The cursor keys have codes above 255 and reach only the programs to which `!GamePane` reports held keys. Games for every language should use letters for movement.

Python's and Tcl's `getkey` and `key`, and Lua's `pane:getkey()` and `pane:key()`, correspond to these two questions.

## The pointer

`gamepane_input()` also returns the pointer position, in pane pixels, and the mouse buttons: 4 for Select and 1 for Adjust. Off the pane, x and y are -1. In `!GraphTask`, and in the escape-stream languages, the pointer is always -1, -1 with no buttons.

## Game controllers

A game controller types keys for a program that reads only keys. A program that needs the sticks and buttons themselves reads them with the calls described in [Game controllers](06-game-controllers.md).

## Sound

The pane has two sound chips, emulated in the program's own process. One plays music and the other plays effects, so an effect never interrupts the tune. The sound reaches the speakers through ROSLIN's sound server, and is silent while the pane's window is closed.

| C call | SWI | Purpose |
|---|---|---|
| `gamepane_tune(abc)` | `GamePane_Tune` | Gives the music chip a tune written in ABC, a text notation in which each note is a letter. Returns the tune's number. The same text always gets the same number. A program has room for 64 tunes |
| `gamepane_music(tune, looping)` | `GamePane_Music` | Plays a tune, once or repeatedly. A negative tune stops the music |
| `gamepane_effect(effect, param)` | `GamePane_Effect` | Plays an effect: 0 a shot, 1 an explosion, 2 a dive, 3 a pick-up, 4 the player's end |
| `gamepane_sound_off(off)` | `GamePane_Music` with R0 -2 | Mutes both chips, or unmutes them |

The sound calls need no pane, so a program can play music before it attaches.

```c
int tune = gamepane_tune("X:1\nT:Scale\nM:4/4\nL:1/8\nK:C\nCDEF GABc|");
gamepane_music(tune, 1);
```

Lua has the same calls as `gp.tune`, `gp.music` and `gp.effect`. The escape-stream languages have no sound in the pane.

## See also

- [Game sound synthesis](../../game-sound/README.md), a book on how ROSLIN's games make their sounds
- [Drawing a frame](02-drawing-a-frame.md)
- [The calls and their errors](05-the-calls-and-their-errors.md)

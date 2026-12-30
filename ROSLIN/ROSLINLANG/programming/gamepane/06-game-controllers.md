# Game controllers

This chapter describes how a program reads a game controller, which may be an Xbox, PlayStation or Nintendo Switch Pro controller, or one from another maker, connected by USB or by Bluetooth. Any program may read one, in the [game pane](01-what-the-game-pane-is.md), in `!GraphTask`, in a task window or on the desktop.

`!Controllers`, in `Apps.Settings`, shows the controllers that are connected and what each button does. It is also used to pair a controller by Bluetooth, and to set up one whose buttons are wrong.

## A program that does nothing

A program that reads only keys works with a controller unchanged. While no program reads the controllers, wimpd converts their input to keys: the left stick and the D-pad are the cursor keys, and the lowest of the four buttons is Space. A game therefore works with a controller without any change. Read the controller itself when the game needs to know how far a stick is pushed, or when two people play.

Once a program has read a controller, the controllers stop typing keys. They start again three seconds after the program's last read, or when it reports that it has finished.

## Reading a controller

There are four slots, 0 to 3. The first controller connected has slot 0. Controllers may be connected and removed at any time, so a game asks again at each frame. A game for one player reads slot -1, which combines every controller into one.

A reading contains:

| Part | Values |
|---|---|
| The buttons held | A bit for each, now |
| The buttons pressed | A bit for each pressed since this program last read the slot, however short the press was |
| The left stick and the right stick | x and y, -32767 to 32767. Right and up are positive. A stick at rest gives 0, 0 |
| The two triggers | 0 to 32767 |

Use *pressed* for an action that happens once at each press, such as a jump, and *held* for one that continues, such as firing. With no controller, every value is 0.

In `!GamePane` and `!GraphTask`, a program whose window does not have the input focus reads nothing as held.

## The buttons

The four buttons under the right thumb are named by position, because the makers' letters differ.

| Bit | Name | Xbox | PlayStation | Nintendo |
|---|---|---|---|---|
| &1 | south | A | Cross | B |
| &2 | east | B | Circle | A |
| &4 | west | X | Square | Y |
| &8 | north | Y | Triangle | X |
| &10, &20 | l1, r1 | LB, RB | L1, R1 | L, R |
| &40, &80 | l2, r2 | LT, RT | L2, R2 | ZL, ZR |
| &100 | back | View | Create or Share | Minus |
| &200 | start | Menu | Options | Plus |
| &400 | guide | Xbox | PS | Home |
| &800, &1000 | l3, r3 | A stick pressed in | L3, R3 | A stick pressed in |
| &2000, &4000, &8000, &10000 | up, down, left, right | D-pad | D-pad | D-pad |
| &20000 | share | Share | Mute | Capture |
| &40000 | touchpad | | Touchpad | |

A trigger counts as a button when it is pulled more than halfway.

## The calls

The SWIs are available in every program that can call one. The C calls are in `riscos_gamepad.h`.

| SWI | C call | What it does |
|---|---|---|
| `Gamepad_Count` | `gamepad_count()` | R0 how many are connected, R1 a bit for each slot in use |
| `Gamepad_Event` | `gamepad_event()` | Which controllers have been connected or removed since the program last asked, one change per call: R0 is 1 when one was connected, 2 when one was removed and 0 when there is nothing more. R1 is its slot |
| `Gamepad_Read` | `gamepad_read()` | R0 the slot, or -1. Returns R0 held, R1 pressed, R2 and R3 the left stick, R4 and R5 the right stick, R6 and R7 the triggers |
| `Gamepad_Info` | `gamepad_info()` | R0 the slot, R1 a buffer for its name or 0, R2 the buffer's size. Returns R0 1 if one is connected, R2 its kind (1 Xbox, 2 PlayStation, 3 Nintendo, 0 another), R3 flags (1 Bluetooth, 2 it can rumble, 4 charging), R4 its battery per cent or -1, R5 its maker and product |
| `Gamepad_Rumble` | `gamepad_rumble()` | R0 the slot or -1, R1 the strong motor and R2 the weak one, 0 to 100, R3 centiseconds, at most 500 |
| `Gamepad_Release` | `gamepad_release()` | The program has finished with the controllers for now |

RISC OS's own `Joystick_Read`, and `ADVAL` 0 to 4, also work, so that an old program written for a joystick finds one. This applies to a 26-bit or 32-bit ARM program as well.

## Controllers that come and go

A game does not need to check which controllers are connected at each frame. `Gamepad_Event` reports each change once, one per call, and also the controllers that were already connected when the program first asks. A controller that is removed and replaced by another is reported as two changes, the removal first. In BBC BASIC:

```basic
REPEAT
  SYS "Gamepad_Event" TO what%,slot%
  IF what% = 1 THEN PRINT "Player ";slot%+1;" is here"
  IF what% = 2 THEN PRINT "Player ";slot%+1;" has gone: the game waits"
  WAIT
UNTIL INKEY(-113)
```

And in C:

```c
int slot;
for (int what; (what = gamepad_event(&slot)) != GAMEPAD_NOTHING;)
    if (what == GAMEPAD_GONE) pause_game(slot);
```

## One program in each language

Each of these moves a value with the left stick and jumps when the lowest button is pressed. Each language's module provides names for the parts.

| Language | How | More |
|---|---|---|
| BBC BASIC | `SYS "Gamepad_Read",-1 TO held%,pressed%,x%,y%` | [Game controllers](../../bbcbasic/library/12-system.md#game-controllers) |
| FasterBASIC | `JOYAXIS(-1, 0)`, `JOYBUTTON(-1, 0)` | [JOYAXIS](../../fasterbasic/riscos/03-graphics.md#joyaxis) |
| C and C++ | `gamepad_read(GAMEPAD_ANY, &g)` | [Game controllers](../../c/riscos/10-graphtask-and-the-game-pane.md#game-controllers) |
| Lua | `require "gamepad"` | [Game controllers](../../luajit/riscos/05-gamepane.md#game-controllers) |
| Python | `import gamepad` | [Game controllers](../../python3/riscos/04-gamepane.md#game-controllers) |
| Tcl | `package require gamepad` | [Game controllers](../../tcl/riscos/09-gamepane.md#game-controllers) |
| BCPL | `GET "gamepad"` | [Game controllers](../../bcpl/riscos/05-gamepane.md#game-controllers) |
| Modula-2 | `IMPORT GamePad;` | [Game controllers](../../modula2/riscos/04-gamepane.md#game-controllers) |
| Forth | `include <Forth$Dir>.Library.GamePad` | [Game controllers](../../forth/riscos/05-graphics-and-the-game-pane.md#game-controllers) |
| Mojo | `from riscos.gamepad import read_pad` | [Game controllers](../../mojo/riscos/14-gamepane.md#game-controllers) |
| Lisp | `(gamepad:read-pad)` | [Game controllers](../../lisp/guide/06-the-game-pane.md#game-controllers) |
| Dylan | `use gamepad;` | [Game controllers](../../dylan/riscos/06-game-pane.md#game-controllers) |

Beef, Logo, Oberon, Pascal, Scheme and Smalltalk have no module for controllers yet. Their programs receive the keys that a controller types.

```c
#include "riscos_gamepad.h"

struct gamepad g;
if (gamepad_read(GAMEPAD_ANY, &g)) {
    x += g.lx * 4 / 32767;
    if (g.pressed & GAMEPAD_SOUTH) jump();
}
```

## See also

- [Input and sound](04-input-and-sound.md)
- [The calls and their errors](05-the-calls-and-their-errors.md)

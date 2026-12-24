# Game controllers

## Introduction and Overview

Up to four game controllers may be connected, by USB or by Bluetooth. They may be those of the Xbox, the PlayStation and the Nintendo Switch, or those of other makers. wimpd reads them, and is the only program that opens their devices. A program reads their state through typed calls, declared in `libriscos/riscos_gamepad.h` and defined in `libriscos/gamepad.c`, or through the `Gamepad_*` SWIs, which are a veneer over the calls.

A program that does not read the controllers receives key presses from them instead, so that a game that reads only keys can still be played. !Controllers shows the controllers, sets up one whose buttons are wrong, and pairs one by Bluetooth (volume 4, *Networking*).

## Technical details

### Slots

There are four slots, 0 to 3. A controller takes the first free slot when it is connected and keeps it until it is disconnected. When a controller is disconnected, everything it held is released. Slot -1 (`GAMEPAD_ANY`) treats every controller as one. It has the buttons of all of them, and for each stick and trigger the value of the one that is pushed furthest.

### Who has the controllers

A program *has* the controllers from its first read until three seconds after its last one. While any program has them, they generate no key presses. `gamepad_release()` ends this immediately.

When no program has them, the left stick and the D-pad act as the cursor keys, and the buttons act as other keys. For example, the south button is Space.

In !GamePane and !GraphTask, a program whose window does not have the input focus reads nothing as held. While the screen is locked, no program reads anything.

### The buttons

The buttons are bits, named by position, because the makers' letters differ.

| Bit | Name | Xbox | PlayStation | Nintendo |
|---|---|---|---|---|
| 0 | `GAMEPAD_SOUTH` | A | Cross | B |
| 1 | `GAMEPAD_EAST` | B | Circle | A |
| 2 | `GAMEPAD_WEST` | X | Square | Y |
| 3 | `GAMEPAD_NORTH` | Y | Triangle | X |
| 4, 5 | `GAMEPAD_L1`, `GAMEPAD_R1` | LB, RB | L1, R1 | L, R |
| 6, 7 | `GAMEPAD_L2`, `GAMEPAD_R2` | LT, RT | L2, R2 | ZL, ZR |
| 8 | `GAMEPAD_BACK` | View | Create or Share | Minus |
| 9 | `GAMEPAD_START` | Menu | Options | Plus |
| 10 | `GAMEPAD_GUIDE` | Xbox | PS | Home |
| 11, 12 | `GAMEPAD_L3`, `GAMEPAD_R3` | A stick pressed in | L3, R3 | A stick pressed in |
| 13 to 16 | `GAMEPAD_UP`, `_DOWN`, `_LEFT`, `_RIGHT` | D-pad | D-pad | D-pad |
| 17 | `GAMEPAD_SHARE` | Share | Mute | Capture |
| 18 | `GAMEPAD_TOUCHPAD` | | Touchpad | |

A trigger also counts as a button when it is pulled more than half way.

### A set-up of the user's own

The kernel's drivers identify the buttons of the well-known controllers. For a controller from another maker, the meaning is guessed, and the user may set it up in !Controllers. A set-up is a line in `<Choices$Write>.Controllers` for the controller's maker and product:

```
0079:0006 south=k290 lx=-a0 up=a17- l2=a5+
```

`kN` is the kernel's button N and `aN` its axis N, with `-` before it for an axis that is reversed, and `-` or `+` after it to use one half of its range as a button.

## The calls

### `gamepad_read()`

**Prototype**

```
int gamepad_read(int slot, struct gamepad *g);
```

**On exit**

Returns 1 if a controller is connected in the slot, or for `GAMEPAD_ANY` in any slot. Otherwise returns 0, with everything in *g* set to 0.

**Use**

Reads slot 0 to 3, or `GAMEPAD_ANY`. `held` contains the buttons held now. `pressed` contains those pressed since this program last read the slot, however short the press was. `lx`, `ly`, `rx` and `ry` are the sticks, -32767 to 32767, where right and up are positive and a stick at rest is 0. `lt` and `rt` are the triggers, 0 to 32767. Call it once a frame. Without wimpd there are no controllers, which is not an error.

**Errors**

None. A slot that does not exist has no controller.

**Example**

```
struct gamepad g;
if (gamepad_read(GAMEPAD_ANY, &g)) {
    x += g.lx * 4 / 32767;
    if (g.pressed & GAMEPAD_SOUTH) jump();
}
```

**Related calls**

`gamepad_count()`, `gamepad_release()`

### `gamepad_count()`

**Prototype**

```
int gamepad_count(unsigned *slots);
```

**On exit**

Returns the number of controllers connected. *slots*, if it is not NULL, receives a bit for each slot in use.

**Use**

Reports whether a controller is connected, so that a game can tell its player.

**Errors**

None. A slot that does not exist has no controller.

### `gamepad_info()`

**Prototype**

```
int gamepad_info(int slot, struct gamepad_info *i);
```

**On exit**

Returns 1 if a controller is connected in the slot, and otherwise 0.

**Use**

Returns a controller's `name`, its `kind` (`GAMEPAD_KIND_GENERIC`, `_XBOX`, `_PLAYSTATION` or `_NINTENDO`), its `battery` per cent (-1 if the controller does not report it), its maker's and product's numbers in `vendor` and `product`, and `arrival`, a number that changes each time a controller is connected in the slot. `flags` has `GAMEPAD_BLUETOOTH` (1), `GAMEPAD_CAN_RUMBLE` (2), `GAMEPAD_CHARGING` (4), `GAMEPAD_SET_UP` (8, the user has set it up) and `GAMEPAD_GUESSED` (16, the meaning of its buttons is a guess).

**Errors**

None. A slot that does not exist has no controller.

### `gamepad_event()`

**Prototype**

```
int gamepad_event(int *slot);
```

**On exit**

Returns `GAMEPAD_CAME` (1) or `GAMEPAD_GONE` (2) with the controller's slot in *slot*, or `GAMEPAD_NOTHING` (0).

**Use**

Reports one controller that has been connected or disconnected since this program last asked. Call it until it returns 0. The first calls report the controllers that are already connected. When a slot has a different controller from before, the disconnection is reported and then the connection. *slot* may be NULL. This call does not cause the program to have the controllers.

**Errors**

None.

### `gamepad_rumble()`

**Prototype**

```
void gamepad_rumble(int slot, int strong, int weak, int ms);
```

**Use**

Runs a controller's two motors, each 0 to 100 per cent, for *ms* milliseconds, at most 5000. 0, 0 stops them. `GAMEPAD_ANY` runs those of every controller. A controller that cannot rumble is unaffected. The motors stop when the program ends.

**Errors**

None. A slot that does not exist has no controller.

### `gamepad_release()`

**Prototype**

```
void gamepad_release(void);
```

**Use**

Declares that this program has finished with the controllers for now, so that they generate key presses again immediately.

**Errors**

None. A slot that does not exist has no controller.

### `gamepad_button_name()`

**Prototype**

```
const char *gamepad_button_name(int kind, unsigned button);
```

**On exit**

Returns the label printed on a button of a given kind of controller, such as `A` or `Cross`. It is never NULL.

**Use**

*button* is one `GAMEPAD_` bit. A game uses it to tell the player which button to press.

**Errors**

None. A slot that does not exist has no controller.

### `gamepad_raw()`

**Prototype**

```
unsigned gamepad_raw(int slot, int *type, unsigned *code);
```

**On exit**

Returns a count that increases each time a button or an axis moves. *type* is 1 for a button, 2 for an axis pushed towards the top of its range and 3 for one pushed towards the bottom. *code* is the kernel's number.

**Use**

For a program that sets a controller up, as !Controllers does.

**Errors**

None. A slot that does not exist has no controller.

### `Gamepad_Count` (&C04C0)

**On entry**

No registers are read.

**On exit**

R0 is the number of controllers connected. R1 has a bit for each slot in use.

**Use**

Reports whether a controller is connected, so that a game can tell its player.

**Errors**

None.

**ROSLIN**

As `gamepad_count()`.

### `Gamepad_Read` (&C04C1)

**On entry**

R0 is the slot, 0 to 3, or -1 for every controller as one.

**On exit**

| Register | Contents |
|---|---|
| R0 | The buttons held |
| R1 | The buttons pressed since this program last read the slot |
| R2, R3 | The left stick, x and y |
| R4, R5 | The right stick, x and y |
| R6, R7 | The left trigger and the right one |

**Use**

Reads a controller, once a frame. The buttons' bits are listed above.

**Errors**

&C04C0 if the slot is not -1 to 3.

**ROSLIN**

As `gamepad_read()`. With no controller every register is 0. `Gamepad_Count` reports whether one is connected.

### `Gamepad_Info` (&C04C2)

**On entry**

| Register | Contents |
|---|---|
| R0 | The slot, 0 to 3 |
| R1 | A buffer for the name, or 0 |
| R2 | The buffer's size |

**On exit**

| Register | Contents |
|---|---|
| R0 | 1 if a controller is connected, otherwise 0 |
| R2 | Its kind: 0 another maker's, 1 Xbox, 2 PlayStation, 3 Nintendo |
| R3 | Its flags, as `gamepad_info()` returns them |
| R4 | Its battery per cent, or -1 |
| R5 | Its maker's number in the top half, and its product's in the bottom half |

**Use**

Describes the controller in a slot: its name, its kind, how it is connected and its battery.

**Errors**

&C04C0 if the slot is not 0 to 3.

**ROSLIN**

As `gamepad_info()`.

### `Gamepad_Rumble` (&C04C3)

**On entry**

| Register | Contents |
|---|---|
| R0 | The slot, 0 to 3, or -1 for every controller |
| R1 | The strong motor, 0 to 100 |
| R2 | The weak motor, 0 to 100 |
| R3 | The time in centiseconds, at most 500 |

**Use**

Runs a controller's motors for a time. 0, 0 stops them.

**Errors**

&C04C0 if the slot is not -1 to 3.

**ROSLIN**

As `gamepad_rumble()`.

### `Gamepad_Release` (&C04C4)

**On entry**

No registers are read.

**Use**

Declares that this program has finished with the controllers for now, so that they generate key presses again.

**Errors**

None.

**ROSLIN**

As `gamepad_release()`.

### `Gamepad_Event` (&C04C5)

**On entry**

No registers are read.

**On exit**

R0 is 1 if a controller has been connected, 2 if one has been disconnected, or 0 if there is nothing more to report. R1 is its slot.

**Use**

Reports one controller that has been connected or disconnected since this program last asked.

**Errors**

None.

**ROSLIN**

As `gamepad_event()`.

### `Joystick_Read` (&43F40)

**On entry**

R0 has the joystick, 0 to 3, in bits 0 to 7, and the format, 0 or 1, in bits 8 to 15.

**On exit**

In format 0, R0 has y in bits 0 to 7 and x in bits 8 to 15, each -127 to 127, and the switches in bits 16 to 23. In format 1, R0 has y in the bottom half and x in the top half, each 0 to 65535, and R1 the switches.

**Use**

Reads a joystick as RISC OS programs do.

**Errors**

&43F40 if the format is not 0 or 1, or between the two calibrating SWIs.

**ROSLIN**

This is RISC OS's call, for programs that use it. The joystick number is the slot. The position is the left stick, or the D-pad pushed all the way. The switches are, from bit 0: south, east, west, north, L1, R1, back and start. Programs of 26-bit and 32-bit ARM code receive the same results.

### `Joystick_CalibrateTopRight` (&43F41)

**On entry**

No registers are read.

**Use**

Records the joysticks' top right position, for a program that calibrates them. `Joystick_CalibrateBottomLeft` is the other half, and the two may be called in either order.

**Errors**

None. Until the other half is done, `Joystick_Read` and ADVAL return the error &43F40.

**ROSLIN**

The controllers calibrate themselves, so the position is not kept. The two SWIs are answered as RISC OS answers them, so that a program's own calibration completes.

**Related SWIs**

`Joystick_Read`, `Joystick_CalibrateBottomLeft`

### `Joystick_CalibrateBottomLeft` (&43F42)

**On entry**

No registers are read.

**Use**

Records the joysticks' bottom left position, as `Joystick_CalibrateTopRight` does the top right.

**Errors**

None.

**ROSLIN**

As `Joystick_CalibrateTopRight`.

**Related SWIs**

`Joystick_Read`, `Joystick_CalibrateTopRight`

## Variables

### `ROSLIN_PADS`

**Value**

An environment variable: the path of wimpd's socket for the controllers.

**Use**

Set by wimpd for the programs of the desktop. The calls read it. Without it the socket is `$ROSLIN_WIMPD` with `-pads` appended.

## Application notes

### Playing with keys and controllers

A game should read both. A game that always reads the keys, and uses a controller whenever one is connected, needs no choice from the player. Use *pressed* for actions that happen once, and draw the name of a button with `gamepad_button_name()`, so that a player with a PlayStation controller is told to press Cross.

### Languages

BBC BASIC and FasterBASIC call the SWIs with `SYS`. FasterBASIC also has `JOYCOUNT`, `JOYAXIS` and `JOYBUTTON`. Lua, Python, Tcl, BCPL, Modula-2, Forth, Mojo, Lisp and Dylan each have a module, which *Programming for ROSLIN* lists.

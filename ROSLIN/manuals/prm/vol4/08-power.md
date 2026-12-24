# Power

## Introduction and Overview

This chapter describes how ROSLIN saves power and shows the machine's supply: the screen blanker, the lid, the battery gadget, and the parts of hibernation that are written.

| Part | What it does |
|---|---|
| `wimpd` | Decides when the screen goes dark: it sees every key and every move of the pointer, counts the idle time, and wakes on input |
| The presenter, or `wimpd`'s own display | Turns the panel off and on |
| roslin-init | Gives `wimpd` the machine's delay, tells it when the lid shuts and opens, and removes the mark from a hibernation image that was not resumed |
| !Appearance | The chosen delay, in its Screen section |
| !Battery | The battery's charge and the time left on the icon bar, and the sound level |
| !Lights | The screen's and the keyboard's lights, from the icon bar, through roslin-init's socket |
| `ros` | `ros blank`, `ros unblank`, `ros blank status`, `ros hibernate` in the control shell |

The kernel does not suspend. The machine continues to run with the lid shut.

## Technical details

### The blanker's rule

The rule is RISC OS's (*Configure ScreenBlanker), and it is all in `wimpd/blanker.h`, which has no clock of its own, so `wimpd` passes it each input and the time.

The screen goes dark when there has been no input for the delay (unless the delay is 0), or when asked: `ros blank`, SIGUSR1, or the lid shut. It is lit again by any input, or when asked: `ros unblank`, SIGUSR2, or the lid opened.

The input that wakes the screen does nothing else, as on RISC OS:

- A press of a mouse button is not passed on, nor any button event until all are up again.
- A key is not typed, nor its repeats, until it is released, but the fact that it is held is still recorded. A key with no internal key number is held back for half a second, and any key for ten seconds at most.
- A turn of the wheel does not scroll.
- A move of the pointer is passed on.

A task moving the pointer itself does not count as input.

### The delay

The delay is in minutes, 0 to 600; 0 means never.

| Whose | Where |
|---|---|
| The chosen | The line `blank MINUTES` in `$ROSLIN_HOME/Choices/Appearance`, read when `wimpd` starts. !Appearance's slider sends a change immediately with `wimp_set_blank()`, counted from that moment, and writes the file |
| The machine's | `$ROSLIN_BLANK` from roslin-init: `roslin.blank=MINUTES` on the kernel command line, else 10 on a real machine and 0 in a virtual one |
| A `wimpd` started by hand | `--blank MINUTES`; with neither, it never goes dark by itself |

There is one delay, on mains and on battery alike.

### Moving pictures

While something draws moving pictures, the idle time is not counted, so the screen does not go dark during a film. Once a second `wimpd` looks for a window that has finished ten or more redraws in the second, each of 10,000 pixels or more, or an open window's GPU layer that has had ten or more new frames. Drawing does not light a screen that was asked to be dark. There is no call by which a task says "do not blank".

### Darkening the panel

```mermaid
flowchart TD
    I[Input or signal]
    W[wimpd blanker]
    P[Presenter]
    D[wimpd DRM display]
    S[(Panel and backlight)]
    I --> W
    W -->|blank word| P
    W -->|DPMS| D
    P --> S
    D --> S
```

*Who darkens the panel*

With a presenter, `wimpd` stores a non-zero `blank` in the layer table (`proto/wimpd_layers.h`) and wakes the presenter. The presenter sets the connector's DPMS property off, writes 4 to `bl_power` of each backlight except the Touch Bar's, stores 1 in `blanked`, and draws no frame until `blank` is 0 again. It still accepts and acknowledges every list, so that `wimpd` never waits. It lights the panel when it ends and when `wimpd` exits.

Without a presenter, `wimpd`'s DRM display sets the DPMS property itself, and does not touch a backlight. A display with no DPMS, or none at all, cannot be darkened, but `wimpd` still keeps the state and records this in its log.

### The state file

`wimpd` writes the blanker's state to `$ROSLIN_BLANK_STATE` (`--blank-state`), on a machine `/run/roslin/blank`, whenever one of its lines changes:

| Line | Values |
|---|---|
| `state` | `dark` or `lit` |
| `why` | `start`, `idle`, `asked` or `input` |
| `delay` | The delay in minutes |
| `by` | `presenter`, `display` or `nothing` |
| `busy` | 1 while something is drawing moving pictures |

### The lid

When the lid shuts, roslin-init turns off the panel's and the keyboard's lights and sends `wimpd` SIGUSR1. When it opens, roslin-init restores them and sends SIGUSR2. Where a hardware key is enrolled, the lid also locks the screen (see the chapter *The hardware key*). An external mouse moved while the lid is shut lights the panel again.

### The battery

!Battery (`apps/battery`, task name `Battery`) is started with the desktop when the machine has a battery, that is, an entry under `/sys/class/power_supply` whose `type` starts with `Battery` and whose `scope` does not start with `Device` (which a mouse or keyboard has).

It reads the battery record, `/run/rosgd-battery` (`$ROSLIN_BATTERY`), to which the machine's heat guard appends a line every 30 seconds:

| Field | Meaning |
|---|---|
| TIME | The time of the reading, in seconds |
| PERCENT | The charge |
| STATE | C charging, D discharging, F full, M on the mains and not charging |
| MW, MA, MV, DC | Further figures, read and not used |

The time left comes from the battery's own charge and current, when the current is above 10 mA, or else from how fast the charge has changed over at least 10 minutes of readings in the last half hour. The icon shows the charge in tenths, on the mains or on the battery, and marked when the charge is 10% or less on the battery. The window shows the charge, a lamp, the state, the time left, and the sound: a level slider, Mute, and the output. Its menu has Battery..., Louder, Quieter, Mute and Quit, and ADJUST on the icon toggles the mute. It sends soundd `get`, `level N`, `louder`, `quieter`, `mute toggle` and `mute 0` or `1` (see the chapter *Sound*).

| Variable | Meaning |
|---|---|
| `ROSLIN_BATTERY` | The battery record |
| `ROSLIN_POWER_SUPPLY` | The power supply directory; `/sys/class/power_supply` by default |
| `ROSLIN_BATTERY_EVERY` | The tick in centiseconds; 500 by default |
| `ROSLIN_SOUNDD` | soundd's socket |

### The lights

The panel's backlight and the keyboard's light are root's files in `/sys`, and roslin-init owns them. It steps them from the brightness keys and turns them off with the lid. A program sets them through roslin-init's socket, `/run/roslin/lights.sock`, which answers root and the desktop's user alone, up to 16 lines a connection:

| Request | Answer |
|---|---|
| `get` | `light ID LEVEL MAX LEAST NOW NAME` for each light (`panel`, `keyboard`), then `end` |
| `set panel N` | The panel set to N, never below one step (LEAST): `ok LEVEL` |
| `set keyboard N [quiet]` | N is the level a key lights the keyboard to; it is lit to N now unless `quiet`: `ok LEVEL` |

Levels are in the device's own units. !Lights (`apps/lights`, task name `Lights`) is its front end on the icon bar. It has a slider for each light the machine has, which a brightness key moves while the window is open, and it keeps the levels in `Choices/Lights` and restores them when it starts. `ROSLIN_LIGHTS` names another socket, and `ROSLIN_LIGHTS_EVERY` the tick while its window is open (25 centiseconds). The brightness of an external monitor cannot be set.

### Hibernation

Hibernation itself is not written, so `ros hibernate` makes its checks and reports why the machine cannot hibernate. What is written is the rule that keeps a machine safe: an image that was not resumed is never resumed later.

A kernel that hibernates marks its swap area's header with `S1SUSPEND`. Whenever roslin-init starts afresh, any such image was not resumed and is stale, because the filing systems are about to be changed and resuming it later would destroy them. Therefore:

1. roslin-init, at every start, before anything is mounted, removes the mark from any image it finds: on the partitions of the system's disc, at the place `resume=` and `resume_offset=` name, and at the place recorded in `/home/.roslin/hibernate`. It writes only the ten bytes where it read the mark, as the kernel does when it resumes.
2. `roslin-update` does the same before it changes the system, and refuses an update if a mark cannot be removed.
3. `ros hibernate forget` does it by hand.

`ros hibernate` refuses, with each reason on a line, unless the kernel can hibernate (`/sys/power/state` has `disk`), `resume=` is given and found, a swap area is in use (with `resume_offset=` for a swap file), the system does not share its partition with another, and every initrd on the EFI partition contains a roslin-init that forgets a stale image. `ros hibernate check` prints only the reasons.

## The calls

### `wimp_set_blank()`

**Prototype**

```
int wimp_set_blank(int minutes);
```

**Use**

*Configure ScreenBlanker: the screen goes dark after this many minutes with no input; 0 means never. The delay is counted from now. It is not kept. !Appearance writes it to the choices file.

### `WD_SET_BLANK` (65)

**Request**

`struct wd_handle`: the delay in minutes, 0 for never.

**Reply**

Empty.

**Use**

The request sent by `wimp_set_blank()`. `wimpd` clamps the delay to 0 to 600 and writes the state file.

## Application notes

### The control shell

```
ros blank          the screen dark now
ros unblank        the screen lit
ros blank status   the state, and the presenter's last word about it
ros hibernate      hibernate, if this machine can; otherwise why not
ros hibernate check    only the reasons
ros hibernate forget   take the mark off an image that was not resumed
```

`ros blank` and `ros unblank` send `wimpd` SIGUSR1 and SIGUSR2. Before sending one, `ros` and roslin-init check that `wimpd` handles the signal, since a `wimpd` without the blanker would be ended by it.

### Limits

- There is no dimming before the screen goes dark, and no separate delay on battery.
- The keyboard's light is not turned off when the screen blanks (it is when the lid shuts).
- Without a presenter, a backlight that does not follow DPMS stays on.
- The presenter drives one connector.

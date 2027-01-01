# K01 wimpd, the window server

wimpd is ROSLIN's window server. It is one Linux process, written in C++, that plays the part of the RISC OS Wimp (see the [glossary](../glossary.md#w)). It has evolved from RISC OS 5.30's Wimp into a compositing window manager. It keeps the window stack, the pointer, the caret, menus, the icon bar, drags, the keyboard buffer, messages and the system variables. It composes the screen on a second thread and sends each frame to a display back end. Tasks reach it over a Unix stream socket and through shared memory, and wimpd never waits for any of them.

## 1. Purpose

This document specifies wimpd: what it does, the interfaces it offers and uses, the state it keeps, how it behaves, and the limits it enforces. It refines the window-server requirements of [the high-level design](../01-high-level-design.md#32-the-window-server).

The wire format, the event ring, the mirror and the surface layout are specified in [the Wimp protocol](K02-wimp-protocol.md). The compose thread's display back ends and the GPU presenter are specified in [the presenter and the displays](K11-presenter-display.md). This document describes wimpd's use of both.

## 2. Scope and context

wimpd is the program `wimpd/wimpd`. Its sources are these:

| File | Role |
|---|---|
| `wimpd/wimpd.cpp` | The server: limits, tasks, windows, events, messages, input, drags, keys, menus, the icon bar, themes, modes, the scene, AutoScroll, the Hourglass, the request dispatcher, the main loop and `main()` |
| `wimpd/compose.h`, `wimpd/compose.cpp` | The surfaces, the scene, the composer and the compose thread (`wcomp::Screen`) |
| `wimpd/display.h`, `wimpd/display.cpp` | The display interface, the `mem` and picture back ends, and mode lists |
| `wimpd/display_drm.cpp` | The DRM back end (Linux only) |
| `wimpd/display_layers.cpp` | The layer-list back end for a presenter |
| `wimpd/display_evdev.cpp` | Keyboard, mouse and touchpad input from evdev (Linux only) |
| `wimpd/display_pad.h`, `wimpd/pad_input.h` | The touchpad rules and the evdev constants they need off Linux |
| `wimpd/screen_layers.h` | Programs' pictures on the display's own layers (a Raspberry Pi) |
| `wimpd/keyboard.h` | What a key types in each keyboard layout |
| `wimpd/porter.h` | The devices that roslin-init opens for a wimpd that is not root |
| `wimpd/pads.h`, `wimpd/pads.cpp`, `wimpd/pad_map.h`, `wimpd/pad_models.h`, `wimpd/pad_battery.h`, `wimpd/display_gamepad.h` | Game controllers, specified in [M34](../minor/M34-game-controllers.md) |
| `wimpd/hourglass.h` | The Hourglass shape, its six frames and the percentage digits |
| `wimpd/blanker.h` | The screen blanker's rule |
| `wimpd/locker.h` | The screen lock's rule |
| `wimpd/capture.h` | The rules of pictures of the screen |
| `wimpd/boost.h` | The processor kept quick while there is input |
| `wimpd/mains.h` | Whether the machine runs on its battery |
| `wimpd/hostchan.h`, `wimpd/hostchan.cpp` | The channel to our QEMU on a Mac, for the pages the Mac draws |

The display sources and `wimpd/compose.cpp` are also part of `lib.a`, so tests can use them.

This document uses these RISC OS terms. Each is explained in the glossary:

- A [task](../glossary.md#t) is a program connected to the Wimp. A window belongs to one task, and its [work area](../glossary.md#w) is the part the task draws.
- The [furniture](../glossary.md#f) is the frame around a work area: the title bar, the scroll bars and the buttons on them.
- The [icon bar](../glossary.md#i) is the strip along the bottom of the screen that holds one icon for each running application.
- The [caret](../glossary.md#c) is the text cursor, and the window that holds it has the input focus.
- A [message](../glossary.md#m) is a block that one task sends to another through the Wimp. A [recorded message](../glossary.md#r) expects an answer.
- A [sprite](../glossary.md#s) is a RISC OS bitmap image. The [pool](../glossary.md#p) is the set of sprites that wimpd keeps for every task.
- A [theme](../glossary.md#t) is a set of sprites and settings that gives the desktop its look.
- The [Hourglass](../glossary.md#h) is the busy pointer.

A RISC OS mouse has three buttons. SELECT is the left button, MENU the middle button and ADJUST the right button. A name such as Wimp_Initialise or Wimp_StartTask is a RISC OS system call (a [SWI](../glossary.md#s)) of the Wimp. In ROSLIN, libriscos turns each of these calls into a request to wimpd. A name such as Open_Window_Request, Pointer_Entering or Pointer_Leaving is a Wimp event, which a task receives when it polls.

roslin-init starts wimpd, restarts it when it dies and acts on its exit status (see [roslin-init](K12-init.md)). Every desktop program connects to it through libriscos (see [the Wimp client](K03-libriscos-wimp.md)). On a machine with a GPU, the presenter reads wimpd's layer list and shows it (see [the presenter and the displays](K11-presenter-display.md)).

```mermaid
flowchart LR
    I["roslin-init"]
    T["Tasks (libriscos)"]
    W["wimpd Wimp thread"]
    C["wimpd compose thread"]
    D["Display back end"]
    P["Presenter"]
    E["evdev devices"]
    F["Choices and res files"]
    I -- "starts, signals" --> W
    T -- "requests on the socket" --> W
    W -- "rings and mirror" --> T
    T -- "draw surfaces" --> C
    W -- "scene" --> C
    C -- "frame" --> D
    D -- "layer list" --> P
    E -- "input" --> W
    F -- "theme, choices" --> W
```

The following are outside wimpd:

- Icons, their text and their sprites inside windows. A task draws them in its own process (HLD-R08).
- Null events and Wimp filters. libriscos makes null events and runs each task's filters inside the task.
- The look library that measures and draws the furniture (see [the look](K10-gfx-look.md)).

## 3. Responsibilities

wimpd has these responsibilities:

1. It accepts task connections, gives each a task handle and runs Wimp_Initialise and Wimp_CloseDown.
2. It creates, opens, closes and deletes windows, and gives each window a two-buffer surface.
3. It keeps the window stack and the tree of nested child windows.
4. It orders events as the Wimp does and tracks the invalid region of each window.
5. It delivers messages, bounces unanswered recorded messages and holds RAMFetch grants.
6. It turns pointer, button, wheel and key input into Wimp events, and runs window-part drags.
7. It runs Wimp_DragBox and DragASprite.
8. It keeps the caret, the input focus and the keyboard buffer, and runs the hot key pass and the default key actions.
9. It runs menus and dialogue boxes, including writable menu items.
10. It keeps the icon bar and its animations.
11. It chooses the pointer shape, runs Wimp_AutoScroll, the Hourglass and the screen blanker.
12. It keeps the system variables for every task.
13. It runs Wimp_StartTask without holding the parent.
14. It loads themes, the user's look overrides, the backdrop and the sprite pool.
15. It lists and changes screen modes.
16. It builds scenes, composes frames on its compose thread and drives a display back end.
17. It obeys control requests when started with `--control`, and answers the presenter.
18. It enforces a limit on every resource a task can use, and closes a task that breaks one.
19. It exits with a status that tells roslin-init what to do next.

## 4. Requirements

Each requirement traces to a requirement of [the high-level design](../01-high-level-design.md#3-design-requirements) where one applies.

| Id | Requirement | Traces to |
|---|---|---|
| K01-R01 | wimpd shall set every task socket non-blocking and shall queue any reply that does not fit, rather than wait. | HLD-R05 |
| K01-R02 | wimpd shall write each event into the receiving task's ring, or hold it in that task's overflow queue when the ring is full. | HLD-R05, HLD-R06 |
| K01-R03 | wimpd shall close a task that has more than 4096 overflow events, more than 1 MB of unread replies, or 8 queued descriptors and another to queue. | HLD-R07 |
| K01-R04 | wimpd shall close a connection that sends no request within 10 s of connecting. | HLD-R07 |
| K01-R05 | wimpd shall close a task that sends a packet of impossible length, and a task whose request handler throws, without affecting other tasks. | HLD-R04, HLD-R07 |
| K01-R06 | wimpd shall refuse a request that would take a task past a limit in [the limits table](#13-limits-and-performance), with an error code or, for Wimp_StartTask, with a reply of 0. | HLD-R07 |
| K01-R07 | wimpd shall answer `WD_POLL` with the first invalid window of the task in stack order, front first, as one redraw event that carries up to 2048 rectangles. | HLD-R09 |
| K01-R08 | wimpd shall deliver each key only after the task that took the previous key has read it from its ring and polled again, or after 1 s. | HLD-R06, HLD-R09 |
| K01-R09 | wimpd shall pass a recorded message on to its next recipient, or bounce it to its sender, when the task holding it has left it unread for 3 s. | HLD-R06 |
| K01-R10 | wimpd shall answer a parent's Wimp_StartTask at the child's first poll, at the child's exit, or at a timeout, so that no parent waits for a child without limit. | HLD-R06 |
| K01-R11 | wimpd's compose thread shall draw only from a `Scene` that the Wimp thread does not change after it hands it over. | HLD-R10 |
| K01-R12 | wimpd's Wimp thread shall never wait for a frame, and the compose thread shall wait at most 2 ms for a scene. | HLD-R10 |
| K01-R13 | wimpd shall treat a presenter that has not acknowledged a frame within 250 ms as gone. | HLD-R11 |
| K01-R14 | wimpd shall refuse every `WD_CTL_*` request with `WE_NO_CONTROL` unless it was started with `--control`, except `WD_CTL_LAYERS` on the presenter socket. | HLD-R12 |
| K01-R15 | wimpd shall keep one set of system variables, with names compared without regard to case, and shall answer every task from it. | HLD-R13 |
| K01-R16 | wimpd shall keep every backdrop window (flag bit 11) behind every other window in the stack. | |
| K01-R17 | wimpd shall refuse a nesting of windows that makes a loop or is deeper than 32, with `WE_BAD_PARENT`. | |
| K01-R18 | wimpd shall show a window's surface buffer only once its task has marked it pending, and shall never exchange buffers while one is being read. | HLD-R03, HLD-R08 |
| K01-R19 | wimpd shall give a task a read-only mirror, sealed against writers where Linux allows it. | HLD-R02 |
| K01-R20 | wimpd shall keep its own copies of each ring's head and error count and shall not trust values that a task can write. | HLD-R02 |
| K01-R21 | wimpd shall accept on the presenter socket only a peer with its own user id or root's, and shall obey only `WD_CTL_LAYERS` there. | |
| K01-R22 | wimpd shall accept `WD_SHUTDOWN` only from a task named "Task Manager", and a mode change only from a task named "Display Manager" unless it was started with `--control`. | |
| K01-R23 | wimpd shall broadcast Message_TaskInitialise when a task initialises and Message_TaskCloseDown when a live task goes. | |
| K01-R24 | wimpd shall broadcast Message_ModeChange after a mode change and shall move each top-level window that may not go off screen onto the new screen. | |
| K01-R25 | wimpd shall compose at most one frame every 16 ms. | HLD-R10 |
| K01-R26 | wimpd shall end with the exit status that names the shutdown the Task Manager asked for. | HLD-R21 |
| K01-R27 | While the screen is locked, wimpd shall compose only the backdrop and the lock box, publish no task's surface, and give no input to any task. | HLD-R30 |
| K01-R28 | wimpd shall unlock the screen only on the lock helper's `OK` after it has sent a PIN, and shall stay locked when the helper ends. | HLD-R30 |
| K01-R29 | With `--unlock`, wimpd shall refuse `Wimp_StartTask` and shall end when its one task has gone. | HLD-R29 |
| K01-R30 | wimpd shall give pixels of the screen only on the socket it made for the recorder it started itself, apart from control requests and the presenter's. | HLD-R33 |
| K01-R31 | wimpd shall refuse a picture, and hold back a recording's frames, while the screen is locked and while any private window is open. | HLD-R33 |
| K01-R32 | While a recording is made, wimpd shall draw a sign above every window, which no task can move or cover. | HLD-R33 |
| K01-R33 | When a dialogue box that is a submenu closes with the caret in it, wimpd shall give the caret back to where it was before the box opened, if that window is still open. | |
| K01-R35 | wimpd shall enlarge a part of the screen for one task at a time, shall give that task no pixels but the colour of one that the user pressed, and shall show nothing enlarged while the screen is locked. | HLD-R33 |
| K01-R34 | Ctrl-Alt-A shall be wimpd's, and send `MSG_LAUNCH` to the task Launch, or to the Filer if there is none, whichever task has the caret. | |

## 5. Interfaces provided

### 5.1 The task socket

The task socket is a Unix stream socket. Its path is `$ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) when the variable is unset (`wire::socket_path()`). wimpd unlinks any old file at the path, binds it and listens with a backlog of 64. The socket has mode 0600, and wimpd accepts only a peer with its own user id or root's. The listening socket is close-on-exec. Each accepted connection is made non-blocking and close-on-exec, and is set not to raise SIGPIPE. wimpd unlinks the path on exit. A path too long for a Unix socket address ends wimpd with status 1.

Each packet starts with the header `wd_hdr` and is at most `WD_MAX_PACKET` (64 KB). [The Wimp protocol](K02-wimp-protocol.md#5-interfaces-provided) specifies the header, the request structures and the reply rules.

### 5.2 Task requests

`Server::request()` dispatches each packet by its type. Until a connection has sent `WD_INITIALISE`, wimpd accepts only `WD_READ_VAR`, `WD_SET_VAR`, `WD_ENUM_VARS`, `WD_ICONSPRITES`, `WD_ENUM_TASKS`, `WD_STATS`, `WD_CAPTURE_START`, `WD_KEYBOARD` and `WD_MODE`, and answers anything else with `WE_NO_TASK`. An unknown type gets `WE_BAD_REQUEST`.

| Group | Requests |
|---|---|
| Task life | `WD_INITIALISE`, `WD_CLOSEDOWN`, `WD_OPEN_RING`, `WD_POLL`, `WD_POLLED`, `WD_SYNC`, `WD_ENUM_TASKS`, `WD_STATS`, `WD_SHUTDOWN` |
| Windows | `WD_CREATE_WINDOW`, `WD_DELETE_WINDOW`, `WD_OPEN_WINDOW`, `WD_OPEN_NESTED`, `WD_CLOSE_WINDOW`, `WD_SET_EXTENT`, `WD_SET_TITLE`, `WD_FORCE_REDRAW`, `WD_REDRAW_DONE` |
| Messages and data | `WD_SEND_MESSAGE`, `WD_TRANSFER_BLOCK`, `WD_TRANSFER_TAKE` |
| Input and focus | `WD_SET_CARET`, `WD_PROCESS_KEY`, `WD_DRAG_BOX`, `WD_DRAG_SPRITE`, `WD_AUTOSCROLL`, `WD_MOVE_POINTER`, `WD_SET_POINTER`, `WD_POINTER_ZONES`, `WD_TRACK`, `WD_KEYBOARD` |
| Menus | `WD_CREATE_MENU`, `WD_CREATE_SUB_MENU`, `WD_MENU_WINDOW`, `WD_MENU_ADD` |
| Icon bar | `WD_ICONBAR_CREATE`, `WD_ICONBAR_DELETE`, `WD_ICONBAR_SET`, `WD_ICONBAR_ANIMATE` |
| Look and sprites | `WD_SET_THEME`, `WD_SET_LOOK`, `WD_SET_BACKDROP`, `WD_SET_MOVING`, `WD_ICONSPRITES`, `WD_ICONSPRITE_FILES`, `WD_AREA_SPRITES` |
| Programs and variables | `WD_START_TASK`, `WD_SET_VAR`, `WD_READ_VAR`, `WD_ENUM_VARS` |
| Screen | `WD_MODE`, `WD_HOURGLASS`, `WD_SET_BLANK`, `WD_GPU_LAYER`, `WD_GPU_WAKE`, `WD_LENS`, `WD_LENS_PICK` |
| Pictures of the screen | `WD_CAPTURE_START`, `WD_PRIVATE`; and on the recorder's socket alone, `WD_CAP_PICK`, `WD_CAP_STILL`, `WD_CAP_RECORD`, `WD_CAP_CONTROL`, `WD_CAP_SOUND` |

`WD_SYNC` has no effect of its own. Requests are handled in order, so its reply means that every earlier request is done.

Some requests differ from the rest in their replies. `WD_POLLED` gets no reply. The reply to `WD_START_TASK` is held back until the child polls, ends or times out (see [Wimp_StartTask](#814-wimp_starttask)). A request whose header carries `WD_NOREPLY` gets no reply, and a failure is written to the ring as a late error (see [error codes](#101-error-codes)).

### 5.3 Control requests

Control requests have types from 100 upwards. They need no `WD_INITIALISE`. wimpd obeys them only when started with `--control` (K01-R14). Tests and the `wimpctl` tool use them.

| Request | Effect |
|---|---|
| `WD_CTL_POINTER` | Moves the pointer and sets the buttons, as display input does |
| `WD_CTL_KEY` | Types a key, as display input does |
| `WD_CTL_MODIFIERS` | Sets the modifier state |
| `WD_CTL_SCROLL` | Turns the wheel |
| `WD_CTL_HOLD` | Reports a key held or released |
| `WD_CTL_SHOT` | Writes a PNG picture of the screen to a path, and replies when it is written |
| `WD_CTL_THEME` | Sets the theme |
| `WD_CTL_STATS` | Replies with one text line of counters |
| `WD_CTL_MENU` | Replies with a text dump of the open menus |
| `WD_CTL_TITLES` | Replies with the window titles |
| `WD_CTL_WINDOWS` | Replies with one text line per window: handle, task, box, scroll, flags, parent, caret, name and title |
| `WD_CTL_WINDOW` | Sends the window's owner an Open_Window_Request to the front (op 1) or a Close_Window_Request with SELECT (op 2); op 3 replies `frames N at US forced US fetched US`: how many of the window's buffers wimpd has shown (each `WD_REDRAW_DONE` of its owner) and when the last was, then when a redraw of it was last asked for and handed out, in `wire::now_us` microseconds, for a test that times how soon a change reaches the screen |
| `WD_CTL_ICONBAR` | Replies with one text line per icon bar icon, left to right: handle, task, box and name |
| `WD_CTL_RAWKEY` | Presses, lets go or repeats a key by Linux's key code, as a keyboard does |
| `WD_CTL_LAYERS` | Replies with one descriptor a presenter asks for: the layer table, the composed layer, the wake pipe, a window's surface, or a GPU layer's block, wake pipe or buffer |
| `WD_CTL_QUIT` | Ends wimpd with exit status 0 |
| `WD_CTL_LOCK` | Code 1 locks the screen, code 0 only asks. The reply is the lock's state. With a descriptor, it gives wimpd a test's stand-in for the lock helper, which wimpd refuses when roslin-init gave it one or with `--unlock` |

While the screen is locked, `WD_CTL_MENU`, `WD_CTL_TITLES`, `WD_CTL_WINDOWS`, `WD_CTL_ICONBAR`, `WD_CTL_WINDOW` and `WD_CTL_THEME` are refused with `WE_NO_CONTROL`.

The `WD_CTL_STATS` line gives these counters, in order: tasks, windows, open, polls, events, messages, composes, compose_us_mean, frames, display, theme, transfers, transfer_bytes, surface_kb, swaps, late_errors, grants, pending, starts, drag, menus, stalled, overflow, closed, passed_by, coalesced, refused, connections, frame_us, frame_us_max, frame_px, cpu_us, event_cpu_us, compose_cpu_us, scenes, checked, check_fail, keys and grant_bytes. Reading the line resets frame_us_max.

### 5.4 The presenter socket

With `--presenter PATH`, wimpd makes a second Unix stream socket. roslin-init passes `/run/roslin/wimp/present.sock`. wimpd creates it under umask 0177, sets its mode to 0600 and listens with a backlog of 4. It accepts a peer only when the peer's user id is wimpd's effective user id or root's. The limit of 16 connections for a process does not apply here. On this socket wimpd obeys only `WD_CTL_LAYERS`, and answers anything else with `WE_NO_CONTROL`. Four of the 256 connections are kept for this socket (`PRESENTER_PLACES`). A presenter connection never becomes a task.

### 5.5 Shared memory

wimpd provides four kinds of shared memory. [The Wimp protocol](K02-wimp-protocol.md#7-data-structures) gives their layouts.

| Structure | Made by | Passed with | wimpd's use |
|---|---|---|---|
| The mirror (`wd_mirror`) | wimpd at startup | the `WD_INITIALISE` reply, read-only | Publishes the desktop's state under a sequence count |
| A task's event ring (`wd_ring`, 256 KB) | `WD_OPEN_RING` | its reply | Writes events, raises `redraw_seq`, writes late errors |
| A window's surface (`wd_surface`) | `WD_CREATE_WINDOW` | its reply | Shows the front buffer, exchanges buffers |
| The layer list (`wd_layers`) | the `layers` back end | `WD_CTL_LAYERS` | Publishes the frame for the presenter |

The mirror holds the screen size, the window table (up to 256 windows, each with handle, task, visible area, scroll offsets, extent, flags, stack index, parent and outline), the focus and caret, the menu caret, the pointer and buttons, the modifiers, the held keys, the theme and look lines, the backdrop, the menu levels, the icon bar boxes (up to 64), the item under the pointer, the pointer shape and the Hourglass. In the window flags, bit 16 means open and bit 18 means full size.

`WD_GPU_LAYER` returns a 4096-byte `wl_gpu_block` for a GPU layer. It needs a `layers` display, or a Raspberry Pi's display, whose own layers show the picture (`docs/SCREEN-LAYERS.md`), and is refused with `WE_NO_GPU` otherwise. A request with no buffers removes the window's GPU layer. `WD_GPU_WAKE` returns the write end of the layer's wake pipe, and is refused with `WE_BAD_HANDLE` when the window has no GPU layer.

### 5.6 Packets wimpd sends without a request

wimpd sends `WD_KICK` to a task only when that task's ring `sleeping` word is set. It clears the word with an atomic exchange first, so one sleep gets one kick.

### 5.7 Messages wimpd originates

wimpd sends these Wimp messages with a reference below `1 << 20`. Message_TaskInitialise and Message_TaskCloseDown carry the handle of the task that starts or ends as their sender, and go to every other live task. The others carry sender 0.

| Message | Number | When | Data |
|---|---|---|---|
| Message_MenuWarning | `0x400C0` | The pointer reaches the arrow of an item whose submenu asks for a warning | Submenu, x, y, selections ended by -1 |
| Message_ModeChange | `0x400C1` | After a mode change | Screen width and height in OS units |
| Message_TaskInitialise | `0x400C2` | A task initialises | The current active object 0, the memory size 0, the task name |
| Message_TaskCloseDown | `0x400C3` | A live task goes | none |
| Message_MenusDeleted | `0x400C9` | The menus close without a choice: a click outside, Escape, SELECT on a shaded item, a mode change, or another task's menu | One word, 0 |
| Message_WimpThemeChanged | `0x53D00` | The theme changes | The theme name, 64 bytes |
| `MSG_TASKMANAGER_OPEN` | `0x53D41` | Ctrl-Alt-Escape | none |
| `MSG_KEYBOARD_CHANGED` | `0x53D42` | The keyboard's layout or the choices about it change | none |
| `MSG_NIGHT_LIGHT` | `0x53D46` | The night light's strength changes | The strength, 0 for off |
| `MSG_LAUNCH` | `0x53D60` | Ctrl-Alt-A | none |
| `MSG_CLOSEUP` | `0x53D61` | The magnifier's keys, the wheel, an area dragged out or a pixel clicked | See [the protocol](K02-wimp-protocol.md#58-message-numbers-and-handles) |
| `MSG_CLIPBOARD_SHOW` | `0x53D73` | Ctrl-Shift-V that no task takes | none |

The screen size in Message_ModeChange is a ROSLIN extension. RISC OS sends no data with it.

### 5.8 The command line

```
wimpd [--theme NAME] [--res DIR] [--size WxH] [--panel WxH]
      [--display drm[:DEVICE]|mem|layers|layers:evdev] [--choices FILE]
      [--control] [--presenter SOCKET] [--blank MINUTES]
      [--blank-state FILE] [--lock-state FILE] [--unlock] [--capture PROGRAM] [--check-frames]
```

Any other argument prints the usage and ends wimpd with status 2. [Configuration](#11-configuration) explains each option.

### 5.9 Exit status

| Status | Name | Cause |
|---|---|---|
| 0 | `WD_EXIT_QUIT` | `WD_CTL_QUIT` |
| 1 | | A startup failure: the theme, the display, a socket or shared memory |
| 2 | | A bad option |
| 10 | `WD_EXIT_SHUTDOWN` | `WD_SHUTDOWN` with none of the bits below |
| 11 | `WD_EXIT_EXIT` | `WD_SHUTDOWN` with flags bit 0 |
| 12 | `WD_EXIT_RESTART` | `WD_SHUTDOWN` with flags bit 5 (`0x20`) |
| 13 | `WD_EXIT_POWEROFF` | `WD_SHUTDOWN` with flags bit 6 (`0x40`) |

The shutdown bits are tested in the order bit 0, bit 5, bit 6, and the first one set decides the status. `WD_SHUTDOWN` from a task with another name is refused with `WE_NOT_OWNER`. roslin-init maps each status to its next action (see [roslin-init](K12-init.md)).

### 5.10 Signals and the blank state file

SIGUSR1 darkens the screen at the next turn of the main loop. SIGUSR2 lights it in the same way. roslin-init sends them for `ros blank`, `ros unblank` and the lid. SIGURG locks the screen, when a key is enrolled; roslin-init sends it for `ros lock` and the lid shut. wimpd ignores SIGPIPE.

wimpd writes the lock's state to the file named by `--lock-state`, or by `$ROSLIN_LOCK_STATE`, as the lines `state`, `why`, `keys`, `helper`, `onblank`, `onkey`, `taken`, `busy` and `say` ([the lock screen](../minor/M17-hardkey.md#35-the-lock-screen)).

wimpd writes the blanker's state to the file named by `--blank-state`, or by `$ROSLIN_BLANK_STATE`. It opens the file with `O_NOFOLLOW` and mode 0644. The file has these lines:

| Line | Values |
|---|---|
| `state` | `dark` or `lit` |
| `why` | `start`, `idle`, `asked` or `input` |
| `delay` | The delay in minutes |
| `by` | `nothing`, `presenter` or `display` |
| `busy` | `0` or `1` |

## 6. Interfaces required

| From | What wimpd uses |
|---|---|
| [The Wimp protocol](K02-wimp-protocol.md) | `proto/wimpd_proto.h`: the header, requests, events, errors, message numbers, and the ring, mirror and surface layouts, with `WD_VERSION` 8. `proto/wimpd_layers.h`: the layer list. `proto/wire.cpp`: the packet reader with descriptor passing, `send_some()`, `shm_make()`, `shm_map()`, `shm_no_more_writers()`, `shm_is()`, `socket_path()`, `pin_desktop_cpu()` and small helpers |
| [The look](K10-gfx-look.md) | `rolook::Look` from `gfx/look_skia.h`: loading a theme, window outlines and hit-testing, the icon bar layout, menus, drawing windows and the caret, the sprite pool. `rosprite` from `gfx/sprite_skia.h`: reading and drawing sprites, laying the backdrop, the Wimp palette |
| [The presenter and the displays](K11-presenter-display.md) | The presenter process, which attaches to the layer list, acknowledges frames and owns the panel on a real machine |
| [roslin-init](K12-init.md) | Starting wimpd with its arguments and environment, restarting it, and the blank signals |
| [The Wimp client](K03-libriscos-wimp.md) | The task side: reading the ring and mirror, `WD_POLLED`, mapping click codes to button types, pointer zones and filters |
| [Task Manager](../minor/M01-desktop-tasks.md) | The task named "Task Manager" |
| [Appearance and Display](../minor/M02-appearance-display.md) | The choices file, the look requests, and the task named "Display Manager" |
| Skia | `SkRegion`, `SkBitmap`, `SkCanvas`, `SkSurface`, `SkImage`, `SkPngEncoder`, `SkColorFilters` |
| Linux | Unix sockets with `SO_PEERCRED`, memfd and seals, `mmap`, `mincore`, `posix_spawnp`, `waitpid`, `/proc/PID/syscall`, the DRM and evdev ioctls, inotify, timerfd, `sched_setaffinity` and `RLIMIT_NOFILE` |
| macOS | For the test host only: `LOCAL_PEERPID` and `getpeereid` |
| [Build and test](K20-build-test.md) | The Makefile rules and the test runners |

On macOS there is no DRM back end, no evdev input and no sealing of shared memory.

## 7. Data structures

All server state belongs to the Wimp thread. The compose thread sees only scenes and surfaces.

### 7.1 Task

`Task` (`wimpd/wimpd.cpp`) is one connection.

| Field | Meaning |
|---|---|
| `id` | The task handle |
| socket, `Reader` | The connection and its partly read packet |
| `name` | The name given at `WD_INITIALISE` |
| `live`, `ctl_only`, `presenter` | Whether it has initialised, whether it sends only control requests, whether it is the presenter |
| ring descriptor and pointer | The task's event ring |
| `head`, `nerrors` | wimpd's own copies of the ring head and the late error count |
| overflow | Events waiting for room in the ring |
| `pending` | Recorded messages it holds, by reference |
| `polled`, `start_token`, `pid` | First poll seen, the start token it gave, its process |
| `hg`, `hg_percent`, `hg_since`, `hg_delay_us` | Hourglass nesting, percentage, start time and delay (330000 µs by default) |
| `unread_since`, `tail_seen`, `tail_at`, `stalled` | Stall detection |
| out queue, `out_bytes`, `out_fds` | Replies and descriptors not yet sent |
| `since`, `spoke` | When it connected and whether it has sent anything |
| `doomed`, `why` | Marked to be closed, and the reason |

A **task handle** is a number whose low 12 bits are non-zero and differ from those of every live task. A task's message references have the form `(task & 0xFFF) << 20 | n`, so the low 12 bits identify the sender. References below `1 << 20` are wimpd's own.

### 7.2 Win

`Win` is one window.

| Field | Meaning |
|---|---|
| `handle`, `owner` | The window handle (from `0x100` upwards) and the owning task |
| `def` | The window definition: visible area, scroll offsets, extent, flags, colours[8], title, title flags, minimum size |
| `open`, `opened` | Whether it is open, and when it was opened |
| `toggled`, `before_toggle`, `before_behind` | At full size, and the place to go back to |
| surface | A shared pointer to its `wcomp::Surface` |
| `invalid` | The invalid region, an `SkRegion` in surface pixels |
| `parent`, `links`, `off[4]`, `soff[2]` | Nesting: the parent, the link bits, and the stored edges and scroll origin |
| zones | Pointer zones |
| GPU layer | A shared pointer to its GPU layer, if any |
| `shaded`, `shade_w`, `shade_h`, `shade_bits`, `shade_asked` | Shading state |

### 7.3 Server

`Server` holds everything else: the screen size `sw` by `sh` in OS units, the modes, the tasks and windows by handle, the stack (open top-level windows, front first), the starts, the pointer and buttons, the focus and caret, the drags, the modifiers and held keys, the variables, the menu tree and its levels, the icon bar, the blanker, the look and theme, the mirror, the display and the compose thread, the AutoScroll state, the backdrop, the sprite pool, the grants and the keyboard buffer.

An **OS unit** is RISC OS's screen coordinate. A desktop pixel is 2 OS units and y counts upwards. A pixel `(x, y)` from the top left of the display is the point `(x * 2, sh - 2 - y * 2)`.

### 7.4 Smaller structures

| Structure | Meaning |
|---|---|
| `Event` | A `wd_event`, its redraw rectangles and, for a recorded message, its reference |
| `Pending` | A recorded message held by a task: reference, sender, message, the rest of a broadcast's list, when it was given, and where it ends in the ring |
| `Drag` | A window-part drag: kind (0 none, 1 move, 2 size, 3 vertical thumb, 4 horizontal thumb), window, start point, start box and scroll |
| `UserDrag` | A Wimp_DragBox or DragASprite: type, owner, box, parent box, start, sprite |
| `Clicked` | The last click: window, button, place, time and whether it is held |
| `Start` | A Wimp_StartTask in progress: token, parent, pid, times, child and command |
| `Grant` | A RAMFetch grant: target task, length, data and last use |
| `MenuTree`, `MenuLevel`, `MenuCaret` | The menu tree, an open level (node or dialogue, place, highlight, warned), and the caret in a writable item |
| `BarIcon` | An icon bar icon: handle, owner, side (-2 left, -1 right), sprite, text, animation frames and times |

### 7.5 The compose side

| Structure | Meaning |
|---|---|
| `wcomp::Surface` | A mapped `wd_surface` with `take()`, `begin_read()` and `end_read()`, a mutex and a count of readers |
| `wcomp::Scene` | An immutable frame description: screen size, theme, look lines, sprite files, pool areas, backdrop, the layers back to front, the drag, the caret and the animations |
| `wcomp::Layer` | One layer: an id (a window handle, -2 for the icon bar, or `WD_MENU_HANDLE + n` for a menu level), its window as drawn by the look, its surface and its GPU layer |
| `wcomp::Cursor` | The pointer position, Hourglass frame and percentage, shape name and hot spot |
| `wcomp::Stats` | Atomic counters for the compose thread |
| `DisplayMode` | A mode: width, height, scale and whether it is native. The desktop is width / scale by height / scale |

## 8. Behaviour

### 8.1 Startup

1. `main()` installs the fault reporter and reads the options.
2. It finds the resources: `--res`, else `$ROSLIN_RES`, else the compiled-in `ROSLIN_DEFAULT_RES`. The themes, Wimp sprites and fonts are `Themes`, `Wimp` and `Fonts` under it. A build without `ROSLIN_DEFAULT_RES` falls back to fixed paths in the BOX checkout beside ROSLIN (`../A7232ToolChain/rosgd/...`).
3. It loads the theme. If the theme does not load, wimpd exits with status 1.
4. If `--display` is given, it opens the display, takes the screen size from it and installs the input handlers. Each handler passes input through the blanker first.
5. It makes the mode list: the display's own, or a list made up from the screen size.
6. It applies the first `mode W H SCALE` line of `$ROSLIN_HOME/Choices/Display`, or else of the `--choices` file. From the same place it takes the first `colours` line, the colour depth (docs/DEPTH.md), and the first `night` line, as `night on 50` (docs/NIGHT.md).
7. It sets the default variables (see [Configuration](#11-configuration)).
8. It starts the compose thread and pins wimpd to `$ROSLIN_DESKTOP_CPU` if that is set.
9. `Server::run()` ignores SIGPIPE, installs the SIGUSR1 and SIGUSR2 handlers and raises `RLIMIT_NOFILE` to 4096 if it is lower.
10. It binds both sockets, makes the mirror, seals it and publishes its first state. On Linux, a mirror that cannot be sealed is reported with a warning.
11. It reads the choices file, logs the socket path, starts the blanker's clock and writes the blank state file.

### 8.2 The main loop

`Server::run()` repeats these steps until a quit is asked for:

1. It checks the timers: it closes connections that sent nothing within 10 s, marks stalled tasks, passes on recorded messages unread for 3 s and drops grants idle for 60 s. It closes doomed tasks.
2. It builds the poll list: the task socket, each task (with `POLLOUT` when output is queued), the compose thread's notify pipe, the display's input descriptors and the presenter socket. Both listening sockets are left out for 100 ms after an accept fails with any error but `EINTR`, `EAGAIN` or `ECONNABORTED`, such as a want of descriptors.
3. It picks a timeout of at most 100 ms, shortened for pending work: 1 ms when a task has overflow (50 ms if that task is stalled), 2 ms while keys wait, 10 ms during an autoscroll, 20 ms while the double-click pointer shows, 50 ms while the Hourglass is pending, and the times of the next repeat or drag hold.
4. It calls `poll()`.
5. It accepts new connections, first on the presenter socket and then on the task socket. It refuses a task connection when 252 or more connections are open, or when the process already has 16 (a process that cannot be told has no such limit). It refuses a presenter connection when 256 are open, or when the peer is neither wimpd's own user nor root.
6. It reads input from the display.
7. For each readable task it sends queued output, reads, and passes each whole packet to `request()` inside a `try` block. It closes stray descriptors that arrived with no request to use them.
8. It closes doomed tasks, delivers keys, and moves overflow events into rings that have room.
9. It runs the blanker's tick.
10. It answers the compose thread: a failed mode, finished pictures, and a request for a scene, which it answers with a new scene only if the desktop changed.
11. If there is a display, the desktop changed and the compose thread has not been told, it tells it.
12. It reaps child processes and checks Wimp_StartTask timeouts.

On quit it unlinks the sockets and returns the exit status. A `poll()` error other than `EINTR` also ends the loop.

### 8.3 A task's life

```mermaid
stateDiagram-v2
    [*] --> Connected : accept
    Connected --> Spoke : first request
    Connected --> Doomed : 10 s silent
    Spoke --> Live : WD_INITIALISE
    Live --> Polled : first WD_POLLED
    Live --> Doomed : limit broken or EOF
    Polled --> Doomed : limit broken or EOF
    Spoke --> Doomed : bad packet or EOF
    Doomed --> [*] : reap_doomed and drop
```

`WD_INITIALISE` is refused with `WE_BAD_REQUEST` when the task is already live or when the version is not `WD_VERSION`. Otherwise wimpd marks it live, records its name, and replies with the task handle, the screen size, the mirror size, the surface size, the theme and the read-only mirror descriptor. It records the start token and pid, and links the task to a waiting Wimp_StartTask with the same token. It publishes the mirror and broadcasts Message_TaskInitialise to the other tasks. The task then asks for its ring with `WD_OPEN_RING`. Its first `WD_POLLED` answers its parent's Wimp_StartTask.

`Server::drop()` removes a task in these steps:

1. If the task is live, wimpd broadcasts Message_TaskCloseDown.
2. It deletes the task's windows, closes its menus and cancels its drag.
3. It erases the grants it owns or that name it, its icon bar icons, its pointer shape, its pool areas and its autoscroll.
4. It passes on each recorded message the task held. If the task never polled, its own start is answered with 0. Starts it is waiting for are removed.
5. It closes queued descriptors, the ring and the socket, erases the task and publishes the mirror.

A **doomed** task is one marked to be closed. wimpd closes it at the next safe point in the main loop, never inside a request.

### 8.4 Opening a window

`open_window()` handles a top-level open in these steps:

1. A child window opened without the nested form is passed to `open_nested()` with its existing parent and links.
2. A zero-height open within 3 s of a shade request rolls the window up to its title bar. An open with a height unshades it.
3. The visible area is clamped to the extent and to the screen, rounded to even OS units, and kept at least the minimum size with its top left fixed. A toggled window is fitted to the screen, even with flag bit 6.
4. The window is kept on screen if it is newly opened, toggled, has flag bit 13, or the caller asked for it, unless flag bit 6 allows it off screen.
5. The scroll offsets are made even and clamped to the extent.
6. The window takes its place in the stack, as the "behind" value says. The table below gives the rules. Backdrop windows are then moved to the back, keeping their order (K01-R16).
7. wimpd marks the window open, invalidates it if it was resized or scrolled, re-places its children, publishes the mirror and works out the pointer again.

| Behind | Place |
|---|---|
| -1 | The front |
| -2 | The back |
| -3 | The window keeps its place, or goes to the front if it was not in the stack |
| The window's own handle | The window keeps its place |
| Another handle | Just behind that window, or the front if that window is not in the stack |

`WD_OPEN_NESTED` opens a child window inside a parent. A parent of 0 or -1 makes the window a top-level window again. A parent that is missing, is the window itself, or makes a loop or a nesting deeper than 32 is refused with `WE_BAD_PARENT` before anything changes. Link bit 0 tells wimpd to take the window flags from the request, keeping the status bits 16 to 21. A window of another task is refused with `WE_NOT_OWNER`. The link bits say how each edge and the scroll origin follow the parent: the edges are at bits `16 + 2e` (e = x0, y0, x1, y1) and the scroll origin at `24 + 2a`. Each two-bit value is 0 for the parent's work-area origin, 1 for its left or bottom, and 2 for its right or top. When the parent moves, `place_children()` places the children again. A child with flag bit 23 (`WF_INBORDER`) may lie over the parent's furniture, and is clipped to the parent's outline.

### 8.5 Redraw

```mermaid
sequenceDiagram
    participant T as Task
    participant W as Wimp thread
    participant C as Compose thread
    W->>W: add rectangles to Win.invalid
    W->>T: raise redraw_seq, kick if sleeping
    T->>W: WD_POLL
    W-->>T: WR_REDRAW with rectangles, or WR_NONE
    T->>T: draw back buffer, set pending
    T->>W: WD_REDRAW_DONE
    W->>W: Surface take(), new scene
    W->>C: changed
    C->>C: compose the damage
```

1. `invalidate_all()` and `WD_FORCE_REDRAW` add rectangles, in surface pixels, to the window's invalid region. `WD_FORCE_REDRAW` with handle -1 invalidates every open window. Otherwise the box is converted to pixels and rounded outwards. `redraw_due()` raises the ring's `redraw_seq` and kicks the task if it sleeps.
2. At `WD_POLL`, `next_redraw()` walks the stack front first, each window followed by its children in the order they were opened. It takes the first shown window of the task that has an invalid area.
3. It sends one `WR_REDRAW` with the visible area, the scroll offsets and the rectangles in screen OS units. More than 2048 rectangles become their bounding box. The invalid region is cleared. With no window to redraw, the reply is `WR_NONE`.
4. At `WD_REDRAW_DONE`, `Surface::take()` makes the pending buffer the front buffer, unless a reader holds it. The compose thread is told the window was presented.

Queued events are read from the ring before the task sends `WD_POLL`, so a task sees its queued events first, then its redraws, then a null event that libriscos makes (HLD-R09).

### 8.6 Pointer and buttons

`Server::pointer()` handles each pointer report. Buttons are 4 for SELECT, 2 for MENU and 1 for ADJUST.

1. It clamps the pointer to the screen, works out which buttons were pressed and released, and publishes the pointer before any event.
2. During a window-part drag it posts an Open_Window_Request with the new visible area or scroll offsets. The drag ends when the buttons are released.
3. During a user drag it moves the drag box. When the buttons are up it ends the drag and sends `WR_USER_DRAG`.
4. Otherwise, with menus open, the menus handle the pointer first (see [Menus](#811-menus)).
5. It sends Pointer_Leaving and Pointer_Entering when the work area under the pointer changes, except during a window drag or an autoscroll.
6. A press on the icon bar sends `WR_MOUSE_CLICK` with window -2 and the icon's handle to the icon's owner.
7. A press on a window is handled by the part under it, as the next tables say. MENU on the title bar, the adjust size icon or the frame also brings the window to the front.

The work area's click codes are these:

| Action | Code sent |
|---|---|
| First SELECT or ADJUST click | `button << 8` |
| Second click within 1 s and 32 OS units, same window and button | `button` |
| Held and moved more than 16 OS units, or held for 0.8 s | `button << 4`, at the press point |
| Release | `buttons \| 0x10000` (`WD_CLICK_RELEASE`) |
| Auto-repeat, after 320 ms and then every 80 ms | `buttons \| 0x20000` (`WD_CLICK_REPEAT`) |
| MENU | `2` |

libriscos turns these codes into the click events that each icon's button type asks for.

The window parts come from the look's hit test.

| Part | Action |
|---|---|
| -1 work area | A click, as above |
| -2 back | SELECT sends it to the back, ADJUST to the front |
| -3 close | `WR_CLOSE` with the buttons |
| -4 title | A double press shades or unshades when shading is on. Otherwise SELECT brings it to the front, and either button starts a move |
| -5 toggle size | Toggles full size. ADJUST keeps the stack place |
| -6, -8, -10, -12 arrows | Scroll by a line |
| -7, -11 wells and thumbs | A thumb starts a thumb drag. A well scrolls by a page |
| -9 adjust size | SELECT brings it to the front. Either button starts a size drag |
| -13 frame | Starts a move, when the theme allows frame moves |

A held arrow or well repeats every 80 ms after 320 ms while the pointer stays on the same part. A repeat is skipped while the owner has unread events. A window with flag bit 9 and not bit 8 gets no repeat. With flag bits 8 or 9 set, a scroll is sent as `WR_SCROLL`. Otherwise wimpd sends an Open_Window_Request scrolled by 32 OS units for a line or by the visible size for a page. ADJUST reverses the direction.

### 8.7 The wheel

`wheel()` ignores the wheel while menus are open or a drag is in progress. Otherwise it works in two passes.

1. It walks outwards from the window under the pointer, looking for an extended scroll request (colours[7] bit 1). It adds the movement in units of 96 OS units, or 32 when colours[7] bit `0x80` is set, and sends `WR_SCROLL` with the count of units times 4.
2. Failing that, it finds the first window outwards with a scroll bar (flag bit 28 vertical, bit 30 horizontal) and an extent larger than its view. Outwards means the parent, or for a pane (flag bit 5) the same task's next window in the stack. A window with flag bits 8 or 9 gets one `WR_SCROLL` per 32 OS units. Any other gets an Open_Window_Request with new scroll offsets.

Evdev reports one wheel notch as 96 OS units. A touchpad's two-finger scroll is reported in the same units.

### 8.8 Wimp_DragBox and DragASprite

`WD_DRAG_BOX` with type 0, or a type outside 5 to 7, cancels the task's drag. Otherwise wimpd ends any other task's drag (that task gets its `WR_USER_DRAG`), starts from the press point if the button is still held, and sends Pointer_Leaving to the window under the pointer. If no button is held the drag ends at once.

| Type | Behaviour |
|---|---|
| 5 | A fixed box that moves with the pointer |
| 6 | A rubber box: the corner x1, y1 follows the pointer |
| 7 | A fixed box. The end reports the pointer point |

The box is clamped to the parent box when that is not empty. For types 5 and 6, wimpd's composer draws the box as a black line 2 OS units wide with a white line of the same width inside it. Type 7 draws no box.

`WD_DRAG_SPRITE` takes its sprite from the sprite area the task attached, or from the pool. A sprite that is not found is refused with `WE_BAD_HANDLE`, and the task then drags a plain box. The bound is the screen, a box (`DS_BOUND_BOX`) or the window under the pointer, and `DS_BOUND_POINTER` widens it. A sprite larger than the screen is refused with `WE_NO_ROOM`. wimpd makes a raster copy of the sprite. `DS_SHADOW` adds a 3-pixel shadow of 50% black. Without `DS_SOLID` every other pixel is left out. `DS_HCENTRE`, `DS_RIGHT`, `DS_VCENTRE` and `DS_TOP` set the alignment. The composer draws the sprite in place of the box.

### 8.9 Keys

```mermaid
flowchart TD
    K["Key from input"]
    E{"Ctrl-Alt-Escape?"}
    TM["Open the Task Manager"]
    Q["Keyboard buffer"]
    W{"Previous key taken?"}
    M{"Menu caret?"}
    MK["Edit the menu item"]
    F{"Focus window?"}
    FK["WR_KEY to the focus owner"]
    H["Hot key pass"]
    D["Default action"]
    K --> E
    E -- yes --> TM
    E -- no --> Q --> W
    W -- "yes, or 1 s" --> M
    M -- yes --> MK
    M -- no --> F
    F -- yes --> FK
    F -- no --> H --> D
```

1. Ctrl-Alt-Escape sends `MSG_TASKMANAGER_OPEN` to the Task Manager at once, before the keyboard buffer sees it. In the same way Ctrl-Alt-A sends `MSG_LAUNCH` to the task Launch, or to the Filer if there is none.
2. Every other key goes into the keyboard buffer, which holds 4096 keys. More are dropped.
3. `pump_keys()` delivers one key at a time. While a key is outstanding it waits until the task's ring `entry_tail` has passed the key, and then one more turn of the main loop, so that the task has polled. It gives up after 1 s (K01-R08).
4. `deliver_key()` closes the menus on Escape when menus are open. With a menu caret, the key edits the menu item. With no focus window, the key goes to the hot key pass. Otherwise wimpd sends `WR_KEY` to the focus owner with the caret fields and the start of the hot key chain.
5. A task that does not use a key calls Wimp_ProcessKey (`WD_PROCESS_KEY`). Chain 0 types the key again, -1 asks for the default action, and any other value continues the hot key pass from that window.

The **hot key pass** offers a key to each shown window of a live task that has flag bit 12 (`WD_WF_HOTKEYS`), front to back. The walk visits a window's children, newest first, then its siblings, then the next window in the stack. Each window gets `WR_KEY` with the next place in the chain. When no window is left, the default action runs.

| Key | Code | Default action |
|---|---|---|
| Shift-F12 | `0x1DC` | Brings the icon bar to the front, or sends it back |
| Ctrl-Shift-V | `0x16` with Ctrl and Shift (not Alt) | Sends `MSG_CLIPBOARD_SHOW` (`0x53D73`) to the task named Clipboard, which opens its history (`docs/CLIPBOARD.md` 5). With no such task, nothing. A default action, not a hot key, so that !Terminal's paste keeps the key |
| Print, F1 to F9 | `0x180` to `0x189` | Types `Key$0` to `Key$9` into the writable icon or menu item with the caret |
| F10 to F12 | `0x1CA` to `0x1CC` | Types `Key$10` to `Key$12` in the same way |

A writable menu item is edited inside wimpd. Return chooses the item. Backspace (`0x08`) and Delete (`0x7F`) delete, Left (`0x18C`) and Right (`0x18D`) move, Home (`0x1E`) and Ctrl-Left (`0x1AC`) go to the start, Copy (`0x18B`) and Ctrl-Right (`0x1AD`) go to the end, and Ctrl-U (`0x15`) clears. Down, Up and Tab are swallowed. A printable character is checked against the item's validation `A` command and its maximum length. A refused character goes to the menu owner as `WR_KEY` with window `WD_MENU_HANDLE + level` and icon `3 * item + 1`. A change of text sends `WR_MENU_TEXT` to the owner. Other keys go to the hot key pass.

### 8.10 Focus and caret

`WD_SET_CARET` names -1 or an existing window of any task, as on RISC OS. It leaves the menu caret and calls `set_focus()`. When the focus window changes, the old owner gets `WR_LOSE_CARET` with the old caret and the new owner gets `WR_GAIN_CARET`. Entering a writable menu item sends Lose_Caret to the focus owner, and leaving it sends Gain_Caret. `open_dialogue()` keeps the caret as it was, and `dialogue_close()` puts it back if the dialogue box has it when its level of the tree closes.

When the caret's icon is -1 and there is no menu caret, the composer draws the Wimp's own caret, inverted and clipped to the work area. Caret flag bit 25 makes it invisible, and the low 16 bits of the flags give its height.

### 8.11 Menus

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open : WD_CREATE_MENU or WD_MENU_WINDOW
    Open --> Open : highlight, submenu, dialogue
    Open --> Open : ADJUST or MENU choice
    Open --> Closed : SELECT choice
    Open --> Closed : click outside, Escape
    Open --> Closed : another task's menu, mode change, owner drop
```

1. `WD_CREATE_MENU` with no nodes closes the task's menus without Message_MenusDeleted. A tree may have up to 64 nodes and 1024 items, and a larger one is refused with `WE_BAD_REQUEST`. wimpd checks each node's item range and each item's submenu, and clamps node widths, heights and gaps. A tree that fails these checks is refused with `WE_BAD_REQUEST`, and the open menus stay.
2. Another task's open menus are closed first, and that task gets Message_MenusDeleted. When the same task remakes its menu after an ADJUST choice, the levels that still fit are kept. Otherwise the root opens at the given point, fitted on the screen.
3. As the pointer moves over the menus, the highlight follows the item and deeper levels close. A writable item takes the menu caret.
4. On the arrow of an unshaded item with a submenu at the last level, wimpd sends Message_MenuWarning if the item asks for it (flag 8), once each time the item is highlighted. Otherwise it opens the submenu, or opens the menu owner's window as a dialogue box.
5. SELECT on an item sends `WR_MENU` with the selections and closes the tree. SELECT on a shaded item closes the tree. ADJUST or MENU sends `WR_MENU` with `kept` set and leaves the tree open.
6. A click outside every level closes the menus, sends Message_MenusDeleted and is used up.

`WD_CREATE_SUB_MENU` opens a submenu or dialogue after the level that warned. `WD_MENU_ADD` appends nodes for Toolbox submenus. It needs the menu to be open and the task's own, its generation to match, and its first node to follow the last. The first three are refused with `WE_NOT_OWNER`, and the last with `WE_BAD_REQUEST`. The totals may reach 128 nodes and 2048 items. `WD_MENU_WINDOW` opens a window as the whole menu. wimpd opens a dialogue box at the front, fitted on the screen. Deleting it cuts the tree back to its level.

A menu level has the handle `WD_MENU_HANDLE + level` (`0x7E000000` and up). There are at most 8 levels. A message sent to a menu handle goes to the menu's owner.

### 8.12 Messages

`send_message()` handles `WD_SEND_MESSAGE`:

1. A size outside 20 to 256 bytes becomes 256. The sender field becomes the sender's handle.
2. A reference of 0 is given a new one. A non-zero reference must carry the sender's low 12 bits in bits 20 and up, or the request is refused with `WE_BAD_REQUEST`.
3. A non-zero `your_ref` clears the sender's matching pending entry, because the message answers it.
4. Reasons other than 17, 18 and 19 are refused. Reason 19 (acknowledge) is not delivered.
5. The destination 0 means every live task. A menu handle means the menu's owner. A window means its owner, or `WE_BAD_HANDLE` if it has none. A task that never existed gives `WE_BAD_TASK`. For a task that has gone, a plain message is lost and a recorded one bounces at once.
6. A RAMFetch to one task makes a grant (see [RAMFetch transfers](#813-ramfetch-transfers)).

```mermaid
stateDiagram-v2
    [*] --> Given : delivered
    Given --> InRing : written to the ring
    InRing --> Read : tail passes it
    Read --> Answered : your_ref
    Read --> PassedOn : WD_POLLED without an answer
    InRing --> PassedOn : 3 s unread
    PassedOn --> Given : next recipient
    PassedOn --> Bounced : no recipient left
    Answered --> [*]
    Bounced --> [*] : reason 19 to the sender
```

A recorded message (reason 18) is held by its recipient as a `Pending` entry. A task with 1024 pending messages, or a task that has gone, is skipped. When the task polls again without answering, `poll_answered()` passes the message to the next task in a broadcast, or bounces it to the sender as reason 19. A bounced RAMFetch also drops its grant.

### 8.13 RAMFetch transfers

A RAMFetch sent to one task, with a length from 0 to 16 MB, grants that task permission to write into the sender's named buffer. A sender may hold 16 grants at once.

1. `WD_TRANSFER_BLOCK` names the owner, the buffer and an offset, followed by the bytes. It needs a grant to this task, and the data must end within the buffer's length, or the request is refused with `WE_TRANSFER_RANGE`. The data held may reach 16 MB per owner and 64 MB in all, or the request is refused with `WE_NO_ROOM`.
2. `WD_TRANSFER_TAKE` lets the owner read its buffer, at most `WD_MAX_PACKET - 1024` bytes at a time, with the total. Reading to the end erases the grant.
3. A grant neither written nor taken for 60 s is dropped.

### 8.14 Wimp_StartTask

1. wimpd splits the command into words. A word in double quotes may hold spaces, and in it `""` is one double quote, as libriscos's `words()` reads it (K04-R39). A task may have 16 starts outstanding. A seventeenth is answered with 0 at once.
2. The child's environment is wimpd's, without any `ROSLIN_START_TOKEN`, `ROSLIN_WIMPD` or `ROSLIN_OBEY_DIR`, plus a new `ROSLIN_START_TOKEN` and `ROSLIN_WIMPD` set to the socket path. If the request has a directory after the command, `ROSLIN_OBEY_DIR` is that directory: the program's `Obey$Dir`. wimpd runs the command with `posix_spawnp`. A failure is answered with 0.
3. The child's first `WD_POLLED` answers the parent with the child's handle.
4. If the child process exits first, the parent gets the child's handle only if that task lives on in another process, and otherwise 0.
5. The parent is answered with 0 if the child is not a task and has been seen twice waiting to read its input after 300 ms (Linux only). It is answered with 0 if the child is not a task after 8 s. If the child has not polled 30 s after Wimp_Initialise, it is answered with the child's handle, or with 0 if the child is no longer a live task.

```mermaid
stateDiagram-v2
    [*] --> Spawned
    Spawned --> Answered : spawn failed, reply 0
    Spawned --> Child : Wimp_Initialise with the token
    Spawned --> Answered : waits for input, or 8 s, reply 0
    Spawned --> Answered : process exits
    Child --> Answered : first poll, reply handle
    Child --> Answered : 30 s unpolled, reply handle
    Child --> Answered : process exits
    Answered --> [*]
```

### 8.15 The icon bar

`WD_ICONBAR_CREATE` with side -2 makes an icon on the left. Any other side makes one on the right. There may be 64 icons in all and 16 per process. Handles count up from 1.

Left icons lie in the order they were made. Right icons lie in five groups from the left: ordinary icons, then the Clipboard's, the Clock's, the Display Manager's and the Task Manager's. Each group is in reverse order of making, so the Task Manager's icon is rightmost.

`WD_ICONBAR_SET` changes an icon's text, and its sprite unless the name is empty. A new sprite name also stops any animation. `WD_ICONBAR_ANIMATE` takes 1 to 16 frames, each a sprite name of 1 to 31 printing characters, and a duration of 1 to 5000 ms. Icon 0 means the task's first icon. The sprite becomes the last frame at once. The compose thread plays the frames, showing frame `elapsed * n / duration`.

The icon bar is drawn behind all windows. For hit-testing it lies in front of backdrop windows (flag bit 11). After Shift-F12 it is drawn and hit-tested in front of every window. A click on the icon bar is reported as window -2.

### 8.16 The pointer shape

wimpd chooses the pointer shape in this order:

1. During an autoscroll whose routine value is below `0x8000` with bit 0 set, one of the autoscroll pointers.
2. A task's own shape (`WD_SET_POINTER`), until the pointer leaves the window it was set over or the task ends. The shape must be a pool sprite of at most 64 by 64 pixels.
3. A pointer zone's shape over a work area. Zones are searched from the last.
4. The double-click pointer `ptr_double`, while a double click is awaited: for 0.5 s and within 32 OS units of the first click.
5. `ptr_default`.

The composer looks for the shape first in the Wimp's `Sprites,ff9`, then in the pool.

### 8.17 Wimp_AutoScroll

1. `WD_AUTOSCROLL` with flags `0x80` reads the state. Flags bit 3 returns the state unchanged. Flags bits 0 and 1 need the task's own window, or the request is refused with `WE_BAD_HANDLE` or `WE_NOT_OWNER`. A task cannot turn off another task's autoscroll.
2. Setting ends any current autoscroll and stores the window, the owner, the pause zones, the pause (-1 means 50 centiseconds, written cs) and the routine value.
3. Every 10 ms or less, `autoscroll_tick()` works out whether the pointer is outside, in a pause zone or inside. While it is still in a pause zone it waits for the pause. Then it scrolls every 8 cs: with `ASF_SCROLLRQ` it sends `WR_SCROLL` of ±3, and otherwise it sends an Open_Window_Request with the scroll offset moved by `(distance * dt) >> 5`.
4. During an autoscroll the pointer counts as over no window.

The autoscroll ends when its owner turns it off, when the window is deleted, or when the owner goes.

### 8.18 The Hourglass

| Request | Effect |
|---|---|
| `WH_ON` | Raises the task's nesting, and starts the timer if it was 0 |
| `WH_START` | The same, with a delay in centiseconds |
| `WH_OFF` | Lowers the nesting. At 0 it clears the percentage and resets the delay to 330 ms |
| `WH_SMASH` | Sets the nesting to 0, clears the percentage and resets the delay to 330 ms |
| `WH_PERCENT` | Sets the percentage, 0 to 99, or -1 to hide it |

`hourglass_tick()` shows the Hourglass if any task has been nested for its delay, or if the task that owns the window under the pointer has left events unread for 500 ms or more. Frame 0 shows first, and the frames cycle through 6 every 150 ms. The mirror holds -1 when the Hourglass is hidden. The composer draws the 24 by 20 shape with its hot spot at (12, 10), and the percentage 21 rows below the top.

### 8.19 The screen blanker

The blanker (`wimpd/blanker.h`) is a rule with no clock of its own. wimpd gives it the time.

```mermaid
stateDiagram-v2
    [*] --> Lit
    Lit --> Dark : idle for the delay
    Lit --> Dark : SIGUSR1
    Dark --> Lit : input
    Dark --> Lit : SIGUSR2
```

1. The delay is set by `--blank`, or else `$ROSLIN_BLANK`. The choices file's `blank` line and `WD_SET_BLANK` replace it. It is clamped to 0 to 600 minutes, and 0 means never.
2. Every input passes through the blanker first. Motion wakes the screen and is passed on. A waking button press is swallowed with everything until all buttons are up. A waking key is swallowed until it is released (10 s at most), or for 0.5 s for a key with no internal number. A waking wheel turn is swallowed.
3. Once a second wimpd checks whether something draws moving pictures: a window with 10 or more redraws done, each of 10,000 pixels or more (`SMALL_REDRAW_PX`), or a GPU layer that advanced 10 or more frames. While one does, the idle time is not counted, so the screen does not go dark. This does not light a screen that is already dark.
4. When the state changes, wimpd calls the display's `blank()`. It returns 0 when the display cannot blank, 1 for a DPMS blank and 2 when the presenter was told. wimpd logs the result and writes the state file.

### 8.19.1 The lock screen

The lock (`wimpd/locker.h`) is a rule with no clock of its own, as the blanker is. It is live only when roslin-init has given wimpd the lock helper's descriptor as `ROSLIN_LOCK_FD`, which wimpd removes from its environment, and the helper has said `READY N` with N of 1 or more. Otherwise the screen blanks and wakes as section 8.19 says.

1. The screen locks 30 s after it went dark for want of input, if it is still dark and `lock blank` is on; on SIGURG, `WD_CTL_LOCK` or Ctrl-Alt-L; and when the helper says `REMOVED` and `lock key` is on. Input within the 30 s wakes it without the lock.
2. When it locks, wimpd lets go of the keys held in the mirror, tells the helper `locked`, and draws the backdrop and one box titled "Locked" with a PIN field. No window, icon bar, menu or task's pointer is composed, and in the `layers` display no task's surface is published.
3. Every key, click, wheel turn and pointer move goes to the box. A task's `WD_MOVE_POINTER` is answered with success and does nothing. Return sends `unlock PIN` to the helper and wipes wimpd's copy.
4. On `OK`, wimpd unlocks and gives the tasks the pointer and the buttons as they are now. On `NO`, the box takes a PIN again. `SAY` lines go on the box's last line.
5. If the helper's descriptor closes while the screen is locked, it stays locked, with "The key's helper has stopped. Restart the machine with its button."

`lock blank on|off` and `lock key on|off` are lines of the choices file. Both are on by default.

### 8.19.2 The start-up prompt

With `--unlock`, wimpd is the start-up prompt of a protected Home. It starts no task: `Wimp_StartTask` is refused with `WE_NOT_OWNER`. When its one task, `!Unlock`, has initialised and the last connection has then closed, wimpd ends. [The hardware key](../minor/M17-hardkey.md#32-the-start-up-prompt) specifies the prompt.

### 8.19.3 Pictures of the screen

wimpd starts the recorder for `WD_CAPTURE_START`, which any connection may send, and for a hot key. It makes a socket pair and gives the recorder one end as descriptor 3, with an environment it writes out itself. The `WD_CAP_` requests are obeyed on that socket and on no other, and that socket has no other requests.

1. **The hot keys** are Ctrl-Alt-C, Ctrl-Alt-R and Ctrl-Alt-P. They are taken before any task. One is not taken again until Ctrl or Alt has been let go. `Wimp_ProcessKey` cannot make one.
2. **Choosing.** For `WD_CAP_PICK` wimpd outlines the window under the pointer, or the box dragged. No task is told of the pointer, the buttons or the keys until the choice is made, or given up by MENU or Escape.
3. **A picture** is made by the compose thread, or by the presenter where there is one. A window is drawn on its own, whole though others lie over it, unless the GPU draws a part of it.
4. **A recording** has shared memory with four pictures in it. Only what changed is written, after a frame, if the shortest interval has passed. With no picture free, the change is kept for a later frame.
5. **A private window** is one with an icon whose validation string has the `D` command, or one that its task marked by `WD_PRIVATE`.
6. **The sign** says "Recording", "Paused" or "Waiting". It is a layer of wimpd's own, above the windows and the menus, in a corner clear of what is recorded if there is one.
7. **The sound.** For `WD_CAP_SOUND`, while it records, wimpd asks roslin-init's porter for `soundd-monitor`, a connection to soundd made for this. It makes the memory, gives it to soundd on that connection, and gives it to the recorder. It closes the connection when the recording ends, and soundd then writes no more. It waits for no answer from soundd.

[!Capture](../minor/M30-capture.md) specifies the recorder.

### 8.19.4 The enlarged part of the screen

`WD_LENS` gives wimpd the **lens**: a window of the task's, a way, an enlargement and flags. [!CloseUp](../minor/M39-closeup.md) is the program that sends it, and any task may.

1. One task has the lens. Another's `WD_LENS` is then refused with `WE_NO_ROOM`. It ends when its window closes or its task does.
2. The main thread works out the place shown, one pixel of the desktop, from the pointer, the caret or the request. It is passed with the pointer, so that a move of the pointer makes no new list. In a window the place is kept from the screen's edges, unless the marker is on.
3. With a presenter, the lens is the last layer of the list ([K11](K11-presenter-display.md#51-the-layer-list)), and wimpd draws nothing. Otherwise the compose thread keeps a copy of the part that is enlarged, without the lens and the pointer, repairs it where the screen changed, and scales it.
4. The lock's scene has no lens.
5. The keys Ctrl-Alt-Z and, while there is a lens, Ctrl-Alt-F and Ctrl-Alt with the wheel are wimpd's. It sends `MSG_CLOSEUP` to the task CloseUp, or to the Filer if there is none.
6. A press of SELECT on the enlarged picture sends the pixel's place and colour, once, to the task that has the lens. The colour is refused where a picture of the screen would be ([8.19.3](#8193-pictures-of-the-screen)).

### 8.20 Themes, look and backdrop

`set_theme()` loads a probe of the new look first. If that fails nothing changes. Otherwise wimpd loads the look, replays the `*IconSprites` files and the pool areas, publishes the mirror, broadcasts Message_WimpThemeChanged and invalidates every open window.

| Request | Rule |
|---|---|
| `WD_SET_THEME`, `WD_CTL_THEME` | The name is a leaf of 1 to 63 characters with no `/` and no leading `.`, or `WE_BAD_PATH` |
| `WD_SET_LOOK` | Takes the look override lines and the `shade on` line, then reloads the theme. A failure restores the old lines |
| `WD_SET_BACKDROP` | The tile must be a plain regular file of at most 64 MB. The layout is tiled, centred or scaled |
| `WD_ICONSPRITES` | The file is read once, at most 8 MB, without following a link, and its bytes are kept. Up to 2048 files, 64 MB and 32M pixels in the pool |
| `WD_AREA_SPRITES` | One descriptor per slot, slots 0 to 7, 12 bytes to 16 MB, which must be anonymous shared memory. On Linux wimpd reads it with `pread` and does not map it. On macOS it maps it once to copy it. Its sprites count against the pool's 32M pixels |

The choices file has the lines `theme NAME`, `controls NAME`, `backdrop &BBGGRR00 [TILE]`, `wallpaper tiled|centred|scaled`, `moving snow|leaves|petals|seeds|fireflies|none` and `blank MINUTES`. Any other line is a look override. The theme and the controls are joined into one theme name. If that fails to load, wimpd falls back to the theme alone.

### 8.21 Screen mode change

`WD_MODE` lists the modes and changes the mode. Only the task named "Display Manager", or any task when wimpd was started with `--control`, may change it. Another task is refused with `WE_NOT_OWNER`.

1. The new mode must be in the list and must fit the surfaces, or the request is refused with `WE_BAD_REQUEST`.
2. wimpd closes the menus, ends any window drag, sets the screen size, clamps the pointer to it, and tells the display's input and the compose thread. The compose thread applies the mode between frames.
3. It broadcasts Message_ModeChange.
4. It opens each top-level open window without flag bit 6 again in its place, which keeps it on screen. It then posts an Open_Window_Request with behind -3 to the owner of every top-level open window.
5. It publishes the mirror and the pointer.
6. If the display refuses the mode, the compose thread reports it, and wimpd goes back to the mode the display kept.

### 8.22 The scene

`snapshot()` builds a new `Scene` from the Wimp thread's state. It copies the screen size, the theme, the look lines, the sprite files, the pool areas and the backdrop. The layers are, back to front:

1. The icon bar (id -2), unless it is in front.
2. Each window in the stack from the back, each followed by its children. Dialogue boxes that belong to the menu tree are left out.
3. The icon bar, if it is in front.
4. The menu levels, as `WD_MENU_HANDLE + i`, or their dialogue windows.

The scene also carries the Wimp's caret, the drag and its sprite, and whether the display draws a pointer.

### 8.23 The compose thread

```mermaid
sequenceDiagram
    participant W as Wimp thread
    participant S as Compose thread
    participant D as Display
    W->>S: changed()
    S->>S: wait 16 ms since the last frame
    S->>D: ready()?
    D-->>S: ready, or 250 ms give-up
    S->>W: scene wanted (pipe)
    W-->>S: give(scene), within 2 ms or not at all
    S->>S: damage, paint
    S->>D: show(frame)
```

1. The thread waits for a picture request, a change or a presented window. Pictures go first: it draws the whole scene to a raster and writes the PNG.
2. It keeps frames at least 16 ms apart, and waits until the display is ready. A move of the pointer alone on a presenter's display is passed on at once and is no frame, so it does not hold back the frame that follows it. While the presenter is busy flipping, the next frame is made just before the presenter's next take is due, so the list carries what was drawn up to then. The presenter says when that is (`take_at`); one that does not say is learnt from its takes, and the frame is made 4 ms before. While input comes, wimpd keeps each processor's energy preference at "performance" (boost.h), and puts back what it found 250 ms after the last input: a processor that idles slowly (the Mac mini's at 800 MHz) otherwise did a move's few milliseconds of drawing at its idle speed, and a stroke's move took 26 ms to the panel there, not 10. A processor with no such preference (the M4 Macs', the 2013 Mac Pro's) has its least speed raised to two thirds of its greatest instead. The heat guard's ceiling is not touched, and while it holds the processor down nothing is raised. Nor is it where the preference is "power". On a Raspberry Pi the least speed is also raised, to the greatest, while a game's frames come at 27 or more a second, until they fall below 22.
3. It applies a pending mode change.
4. It asks the Wimp thread for a scene and waits up to 2 ms. With no answer it draws from the last scene and asks again later.
5. It skips a scene whose size is not the display's.
6. `Composer::frame()` plays the animations, brings the look up to date, holds each surface's front buffer and works out the damage. Damage comes from layers that changed (matched by id), new frames from tasks, the drag, the caret and the pointer.
7. On a direct display, `direct_regions()` works out the parts of each opaque window that show only its own pixels. These holes are not composed, and a 1-pixel rim inside each is copied from the window.
8. It paints the damage: the backdrop colour, the wallpaper, the layers back to front, the drag and, except on a direct display, the pointer.
9. More than 64 changed rectangles become one bounding box. It shows the frame and releases the front buffers.
10. While an icon animation runs, it keeps making frames.

With `--check-frames`, every frame is also composed whole and compared. On the first difference wimpd logs it, writes `frame-composed.png` and `frame-whole.png` to `$ROSLIN_CHECK_DIR`, and corrects the frame.

The back ends are specified in [the presenter and the displays](K11-presenter-display.md#5-interfaces-provided). In brief:

| Back end | Spec | Behaviour |
|---|---|---|
| DRM | `drm` or `drm:/dev/dri/cardN` (default `/dev/dri/card0`) | Takes control of the display device (DRM master), uses the first connected connector and its preferred mode, draws into a plain memory buffer (a DRM dumb buffer), flushes with `DIRTYFB` (at most 64 clips), scales by whole numbers and blanks with DPMS, the display power-saving signal. Where pixels would only be doubled and the display has a quicker mode of the desktop's own size, it uses that. On a Raspberry Pi it shows programs' pictures on the display's own layers |
| Memory | `mem` | Composes into memory only, for timing tests |
| Layers | `layers`, `layers:evdev` | Publishes the layer list for a presenter. `layers:evdev` also reads evdev input |
| Picture | no `--display` | Composes only for `WD_CTL_SHOT` |

### 8.24 Input from evdev

`display_evdev.cpp` classifies each device as a keyboard, an absolute pointer, a relative pointer or a touchpad. It watches `/dev/input` with inotify and rescans 100 ms after a change. A device that is still there stays open, and one that has gone lets go of the keys and buttons it held. A key goes to `wimpd/keyboard.h`, which makes it into what the layout in use types; with no choice that is the UK's. Special keys get RISC OS's codes: F1 to F9 `0x181` to `0x189`, F10 to F12 `0x1CA` to `0x1CC`, Copy `0x18B`, Tab `0x18A`, Left `0x18C`, Right `0x18D`, Down `0x18E`, Up `0x18F`, Page Down `0x19E`, Page Up `0x19F` and Insert `0x1CD`. Shift adds `0x10` and Ctrl adds `0x20`. The modifier bits are 1 Shift, 2 Ctrl and 4 Alt.

The touchpad rules (`wimpd/display_pad.h`) turn finger counts into buttons, recognise a tap, a tap-and-a-half drag and a double tap, give a two-finger natural scroll and accelerate the pointer.

A game controller is given to the hub in `wimpd/pads.cpp`, which programs read through shared memory. While no program reads the controllers, wimpd makes keys of them for the window that has the input. [Game controllers](../minor/M34-game-controllers.md) specifies both.

### 8.25 Events and the overflow queue

`post()` gives an event to a task in these steps:

1. If the task's overflow queue is empty and its ring has room, wimpd writes the event into the ring.
2. Otherwise, if the event only replaces the last event in the queue, it takes that event's place, and wimpd counts it as `coalesced`. An Open_Window_Request replaces one for the same window with the same "behind" value. A `WR_MENU_TEXT` replaces one for the same menu generation, node and item.
3. Otherwise the event joins the end of the queue. When the queue holds more than 4096 events, the task is doomed.

`ring_write()` works out the free space from wimpd's own copy of the head and from the tail in the ring. A tail that makes the used space larger than the ring reads as a full ring (K01-R20). No event is ever dropped from the middle of what a task is told.

### 8.26 Other requests

| Request | Behaviour |
|---|---|
| `WD_CREATE_WINDOW` | Makes a window with the next handle, from `0x100` upwards. The surface is sized for the largest mode, so it is never made again. Over 256 windows in all, or 128 for the task's process, or a surface that cannot be made, gives `WE_NO_ROOM` |
| `WD_CLOSE_WINDOW` | Takes the window out of the stack, clears its invalid region, moves the focus away from it and ends its window-part drag |
| `WD_DELETE_WINDOW` | Ends its autoscroll, closes its children and makes them top-level, cuts the menu tree back if it is a dialogue box there, closes it and erases it. Its surface stays mapped until no scene names it |
| `WD_SET_EXTENT` | Sets the extent, rounded down to even OS units, and opens the window again in its place if it is open |
| `WD_SET_TITLE` | Sets the title text. wimpd draws the furniture, so the next frame shows it |
| `WD_CLOSEDOWN` | Replies, then drops the task |
| `WD_ENUM_TASKS` | Replies with the handle, process id, name and "not reading" state of each live task, as many as fit in one packet |
| `WD_SET_VAR`, `WD_READ_VAR` | Set or read one system variable. A set with no value deletes the variable. A name over 255 characters, or a total over 1 MB, gives `WE_NO_ROOM`. A missing variable gives `WE_BAD_PATH` |
| `WD_ENUM_VARS` | Replies with the variables whose names match a pattern, from after a given name, as many as fit in one packet. `*` matches any run of characters and `#` any one character, without regard to case |
| `WD_ICONSPRITE_FILES` | Replies with the paths of the `*IconSprites` files in the pool, a packet's worth, so that a task can load them into its own look. With a path in the request it begins after that one |
| `WD_MOVE_POINTER` | Moves the pointer as input does, with the buttons left as they are |
| `WD_POINTER_ZONES` | Sets up to 64 pointer zones on the task's own window. Each zone has a box, a sprite name of printing characters and a hot spot below 64 in each direction |
| `WD_ICONBAR_DELETE` | Removes the task's own icon, or gives `WE_BAD_HANDLE` |
| `WD_SET_BLANK` | Sets the blanker's delay in minutes and writes the blank state file |

## 9. Concurrency and resources

wimpd has two threads.

- The **Wimp thread** runs `main()` and `Server::run()`. It owns all server state and is the only writer of the mirror and the rings. It never blocks on a task (K01-R01): sockets are non-blocking, replies that do not fit are queued, and events that do not fit go to the overflow queue.
- The **compose thread** runs `wcomp::Screen::run()`. It draws from `shared_ptr<const Scene>` objects that never change once made (K01-R11).

The two threads share one mutex in `Screen`, held only for a few assignments. A condition variable wakes the compose thread. A pipe wakes the Wimp thread with "scene wanted", "picture done" and "mode failed". The Wimp thread never waits for a frame, and the compose thread waits at most 2 ms for a scene (K01-R12).

Each `Surface` has its own mutex and a count of readers. The task side changes the surface's state word with an atomic compare-and-swap. Either wimpd thread may exchange the buffers: the Wimp thread at `WD_REDRAW_DONE`, the compose thread at `begin_read()` and `end_read()`. Neither does so while a read is in progress. Surfaces and GPU layers are held by shared pointers, so their memory stays mapped while any scene or layer list names them, even after the window is deleted.

Each display method runs on one thread. `set_mode()`, `show()`, `pointer()`, `ready()` and `frame_memory()` run on the compose thread. `input_fds()`, `read_input()`, `rescan()`, `layers_fd()`, `blank()` and `input_size()` run on the Wimp thread. The DRM back end reads its current buffer atomically in `blank()`, because `blank()` can run alongside `show()`.

Statistics are atomics. The signal handlers only store into the atomic `g_blank_ask`.

Tasks share memory with wimpd only through the ring, the mirror and the surfaces, each with its own guard (see [the shared state](../01-high-level-design.md#8-the-shared-state)). `$ROSLIN_DESKTOP_CPU` pins wimpd to one processor.

## 10. Errors and failure

### 10.1 Error codes

A reply carries an error code in the header's `err` field.

| Code | Name | Typical cause |
|---|---|---|
| 1 | `WE_BAD_REQUEST` | A short block, a bad operation or value, an unknown type |
| 2 | `WE_NO_TASK` | A request before Wimp_Initialise |
| 3 | `WE_BAD_HANDLE` | No such window or icon, or a DragASprite sprite not found |
| 4 | `WE_NO_ROOM` | A limit reached, shared memory not made, too many pictures queued |
| 5 | `WE_NOT_OWNER` | The window or icon belongs to another task, or the task may not shut down |
| 6 | `WE_BAD_PATH` | A bad theme or tile, a missing variable, a sprite not found, a picture not written |
| 7 | `WE_BAD_PARENT` | A nesting loop, or nesting deeper than 32 |
| 8 | `WE_BAD_TASK` | A message to a task that never existed |
| 9 | `WE_NO_CONTROL` | A control request without `--control` |
| 10 | `WE_NO_GPU` | A GPU layer with nothing to show it |
| 11 | `WE_NO_CAPTURE` | A picture of the screen asked for by a program that is not the recorder |
| 12 | `WE_LOCKED` | The screen is locked |
| 13 | `WE_PRIVATE` | A private window is open |
| 14 | `WE_CANCELLED` | The user gave up choosing |
| 15 | `WE_NOT_DRAWN` | The presenter did not draw the picture |
| 16 | `WE_NO_SOUND` | soundd cannot be asked for what it plays |
| 20 | `WE_TRANSFER_RANGE` | A RAMFetch write without a grant or past the buffer |

`proto/wimpd_proto.h` also defines `WE_AMBIGUOUS` (21) for TaskManager_Shutdown. wimpd never returns it.

A request sent with `WD_NOREPLY` that fails is reported in the task's ring as a **late error**. wimpd writes a `wd_late_error` (sequence, type, error and handle) at `error[n % 16]`, counts it and kicks the task.

### 10.2 Closing a task

wimpd closes a task for any of these:

- A packet whose length is impossible.
- A write error on its socket.
- More than 1 MB of unread replies, or a ninth descriptor to queue.
- No descriptor free to keep with a queued reply.
- More than 4096 overflow events.
- No request within 10 s of connecting.
- An exception, such as `bad_alloc`, while handling its request.

Each closure with a reason is logged as `wimpd: task N (name, pid P) closed: reason` and counted as `closed`. An end of file closes the task without a log line. Every other task carries on (HLD-R07).

### 10.3 Failure of wimpd itself

A failure to load the theme, open the display, make a socket or make shared memory at startup prints a message and ends wimpd with status 1. A bad option ends it with status 2. If a mode change is refused by the display, the compose thread logs it, and the Wimp thread goes back to the mode the display kept. When wimpd ends, every task's socket closes, and libriscos ends the task (HLD-R16). roslin-init restarts wimpd (HLD-R21).

## 11. Configuration

### 11.1 Options

| Option | Default | Meaning |
|---|---|---|
| `--theme NAME` | `Classic` | The theme to load |
| `--res DIR` | `$ROSLIN_RES`, else the compiled-in path | The resource directory |
| `--size WxH` | 1280x800 | The desktop size in pixels, 64 to 16384 each way |
| `--panel WxH` | The desktop times `$ROSLIN_DRM_SCALE` | The panel size for the `layers` back end |
| `--display SPEC` | none (pictures only) | `drm[:DEVICE]`, `mem`, `layers` or `layers:evdev` |
| `--choices FILE` | none | !Appearance's choices file |
| `--control` | off | Obey control requests |
| `--presenter SOCKET` | none | Make the presenter socket |
| `--blank MINUTES` | `$ROSLIN_BLANK` | The blanker's delay |
| `--blank-state FILE` | `$ROSLIN_BLANK_STATE` | The blank state file |
| `--lock-state FILE` | `$ROSLIN_LOCK_STATE` | The lock's state file |
| `--unlock` | off | Be the start-up prompt of a protected Home |
| `--capture PROGRAM` | `$ROSLIN_CAPTURE_BIN` | The recorder, the one program that may take pictures of the screen |
| `--check-frames` | off | Compare every frame with a whole composition |

roslin-init passes `--theme`, `--display` and `--choices $ROSLIN_HOME/Choices/Appearance`. On a disc boot with a presenter it also passes `--size`, `--panel` and `--presenter /run/roslin/wimp/present.sock`. It passes `--control` when `roslin.control` is on the kernel command line or developer mode is on.

### 11.2 Environment

| Variable | Use |
|---|---|
| `ROSLIN_WIMPD` | The task socket path. wimpd also sets it for started tasks |
| `ROSLIN_RES` | The resource directory |
| `ROSLIN_BLANK`, `ROSLIN_BLANK_STATE` | The blank delay and the state file |
| `ROSLIN_LOCK_FD`, `ROSLIN_LOCK_STATE` | The lock helper's descriptor, and the lock's state file |
| `ROSLIN_HOME`, `HOME` | Where `Choices` lies |
| `ROSLIN_DRM_SCALE` | 1 to 4: DRM's first scale, and the `layers` panel scale |
| `ROSLIN_DESKTOP_CPU` | The processor wimpd is pinned to |
| `ROSLIN_KEY_TRACE` | Logs each key's delivery and each evdev key |
| `ROSLIN_CHECK_DIR` | Where `--check-frames` writes its pictures |
| `ROSLIN_START_TOKEN` | Set by wimpd for each started child |
| `ROSLIN_CAPTURE_BIN` | The recorder, when there is no `--capture` |
| `ROSLIN_DEVELOPER` | 1 in developer mode |
| `ROSLIN_KEYBOARD` | The keyboard's choices, used until Home has some |
| `ROSLIN_PORTER_FD` | The socket on which roslin-init opens devices for wimpd |
| `ROSLIN_FOLLOW_PANEL` | The desktop takes the size of our QEMU's window as it changes |
| `ROSLIN_HOSTCHAN` | `on` or `off`: whether to use the channel to our QEMU |
| `ROSLIN_DRM_PLANES` | 1 or 0: whether the DRM back end shows programs' pictures on the display's own layers. Unset, only on a Raspberry Pi |
| `ROSLIN_BOOST_BASELINE` | Where the processor's settings are kept while they are raised |
| `ROSLIN_POWER_SUPPLY` | A test's folder of power supplies, in place of `/sys/class/power_supply` |

If the file `/tmp/roslin-pad-trace` exists, wimpd logs touchpad button changes.

### 11.3 Files and variables

wimpd reads the choices file, `$ROSLIN_HOME/Choices/Display`, `$ROSLIN_HOME/Choices/Keyboard`, and the `Themes`, `Wimp` and `Fonts` directories of the resources. It takes its pointer shapes from `Wimp/Sprites,ff9`.

wimpd sets these system variables at startup:

| Variable | Value |
|---|---|
| `Wimp$SolidDrags` | `1` |
| `Boot$OSVersion` | `530` |
| `Font$Path` | The real path of the fonts directory, with a trailing `/` |
| `Choices$Write` | `$ROSLIN_HOME/Choices`, else `$HOME/.roslin/Choices`, else `/tmp/.roslin/Choices`, made if missing |
| `Choices$Path` | The literal text `<Choices$Write>.` |

`Wimp$ScrapDir` is not set by wimpd.

## 12. Security

wimpd treats every task as untrusted.

- Every coordinate is held within ±2^28, and every box is put in order.
- Counts and offsets in a packet are checked against the packet's length. A short block is refused.
- A window cannot be nested in itself at any depth, or deeper than 32 (K01-R17).
- A file a task names (a tile or an `*IconSprites` file) must be a regular file within its size limit. Sprite files are read once, without following links, and the bytes are kept.
- A theme name must be a leaf name.
- A task's sprite areas must be anonymous shared memory, and are read with `pread` rather than mapped.
- GPU buffer descriptors are checked with `fstat`: not a directory, socket, FIFO or device, and large enough for the buffer.
- The mirror is sealed against writers on Linux, and given to tasks read-only (K01-R19).
- wimpd keeps its own ring head and error count. A tail that makes no sense reads as a full ring (K01-R20).
- Surface header fields are read once and checked, and the task's damage box is cut to the buffer.
- The layer table's counts are never read back from the table, which the presenter can write.
- Every descriptor is close-on-exec, so started programs inherit none.
- Pixels of the screen go to the recorder alone (K01-R30). As an ordinary user wimpd starts it only if its file cannot be read by that user, so that no other program of the user's can trace it.
- Control requests need `--control` (K01-R14). The presenter socket is mode 0600, checks the peer's user id and obeys only `WD_CTL_LAYERS` (K01-R21).
- A message reference cannot claim another task's low 12 bits. A RAMFetch write needs a grant.
- Shutdown and mode changes are allowed by task name (K01-R22). A name is not proof of identity.

These are open to any task, as on RISC OS: running any command with Wimp_StartTask, setting the theme, backdrop, look, blank delay or variables, sending any message, setting the caret in any window, moving the pointer with `WD_MOVE_POINTER`, and using another task's start token.

## 13. Limits and performance

| Resource | Limit |
|---|---|
| Connections | 256, of which 4 are kept for the presenter. 16 per process |
| Silence before the first request | 10 s |
| Windows | 256 in all, 128 per process |
| Nesting depth | 32 |
| Icon bar icons | 64 in all, 16 per process |
| Event ring | 256 KB per task |
| Overflow events | 4096 per task |
| Unread replies | 1 MB and 8 descriptors per task |
| Pending recorded messages | 1024 per task |
| Recorded message unread | 3 s |
| Stall | 0.5 s unread with the tail unmoved |
| RAMFetch buffer | 16 MB each, 16 per task, 16 MB of data per owner, 64 MB in all, 60 s idle |
| Keyboard buffer | 4096 keys |
| Key hold-back | 1 s |
| Starts outstanding | 16 per task |
| Start timeouts | 8 s with no task, 30 s with no poll |
| System variables | 1 MB in all, names up to 255 characters |
| Redraw rectangles | 2048 per event |
| `*IconSprites` | 2048 files, 8 MB each, 64 MB in all, 32M pixels in the pool |
| Backdrop tile | 64 MB of file, 32M pixels |
| Sprite areas | 8 slots per task, 16 MB each |
| Pointer zones | 64 per window |
| Pointer sprite | 64 by 64 pixels |
| Menu tree | 64 nodes and 1024 items, 128 and 2048 with `WD_MENU_ADD`, 8 levels |
| Icon animation | 16 frames, 5000 ms |
| GPU layer | 4 buffers, 8192 pixels each way |
| Pictures queued | 16 |
| Layer list | 256 layers, 4096 rectangles, 16 per layer, 256 damage rectangles |
| Frame rectangles | More than 64 are merged. DRM clips are capped at 64 |
| Frame rate | At most one frame every 16 ms |
| Scene wait | 2 ms |
| Presenter acknowledgement | 250 ms |
| Main loop timeout | 100 ms at most |
| Modes | 48 (`WD_MAX_MODES`) |
| Desktop size | 64 to 16384 pixels each way |
| Blank delay | 0 to 600 minutes |
| Descriptors | `RLIMIT_NOFILE` raised to 4096 |
| Packet | 64 KB (`WD_MAX_PACKET`) |

The timings of the Wimp thread are these: a double click within 1 s and 32 OS units, a drag after 16 OS units or 0.8 s, button and bar repeat after 320 ms and then every 80 ms, a shade request valid for 3 s, autoscroll steps of 8 cs, an Hourglass delay of 330 ms and frames every 150 ms, and a 100 ms back-off after a failed accept.

A null poll costs no system call, because libriscos makes it inside the task. The cost of composing at several screen sizes is measured by `tests/composebench.cpp`.

## 14. Verification

The suites are named in `tests/suites.tab` (see [build and test](K20-build-test.md)).

| Test | What it checks | Requirements |
|---|---|---|
| `tests/wimptest.cpp` (suites `wimptest`, `wimptest-pinned`) | Two tasks: StartTask returns at the first poll, windows are drawn, a title click gives an Open_Window_Request, recorded messages are answered or bounce, broadcasts bounce, keys arrive | K01-R07, K01-R09, K01-R10, K01-R23 |
| `tests/menutest.cpp` | Left and right icon bar icons, clicks on -2, menus, submenus by arrow, SELECT and ADJUST choices, MenuWarning, dialogue boxes and the caret they give back | K01-R33 |
| `tests/keytest.cpp` | The keyboard buffer, writable icons and menu items, hot key windows, Wimp_ProcessKey chaining | K01-R08 |
| `tests/dragtest.cpp` | DragASprite, RAMFetch and RAMTransmit, `Wimp$Scrap`, the clipboard between processes | K01-R15 |
| `tests/surftest.cpp` | No half-drawn redraw is shown, partial redraws, late errors | K01-R18 |
| `tests/displaytest.cpp` | Mode lists and changes, Message_ModeChange, windows moved, the Display Manager rule | K01-R22, K01-R24 |
| `tests/robusttest.cpp` | Tasks killed, stopped or cut off in many states, and the StartTask timeouts | K01-R01 to K01-R06, K01-R10 |
| `tests/wirefuzz.cpp` (200000 packets in the gate) | Malformed packets on raw connections while a canary task keeps working | K01-R05, K01-R06 |
| `tests/layertest.cpp` | Reading the layer list as a presenter does, and a pixel comparison with `WD_CTL_SHOT` | K01-R11, K01-R13 |
| `tests/composebench.cpp` | Compose cost, and proof that composing delays no task | K01-R12, K01-R25 |
| `tests/blanktest.cpp` | The blanker rule with made-up times | |
| `tests/padrules.cpp` | The touchpad rules with made-up events | |
| `tests/evdevtest.cpp` | The evdev reader with made-up devices that come, go, are unplugged with keys held and lose events | |
| `tests/gamepadrules.cpp`, `padstest.cpp`, `gamepadstest.cpp` | Game controllers ([M34](../minor/M34-game-controllers.md), section 8) | |
| `tests/wimpcmp/` | The same scripted scenes on RISC OS 5.30 and on wimpd, with the logs compared | K01-R07, K01-R16 |
| `make tsan`, `tests/run-tsan.sh` | The thread sanitizer on wimpd and its suites | K01-R11, K01-R12 |
| `make check-wimpd`, `tests/run-fuzz.sh` | wimpd under the address and undefined-behaviour sanitizers with the fuzzer | K01-R05 |

`displaytest` is outside the quick [gate](../glossary.md#g). The `compose-1080`, `compose-1440`, `compose-4k` and `compose-proof` suites are run by hand.

## 15. Known limitations

- Wimp filters are not in wimpd. Each task's libriscos runs its own filters, so there are no system-wide filters.
- Wimp_AutoScroll flags bit 3, which scrolls an icon's text, is not supported. The state comes back unchanged.
- Wimp_DragBox types other than 5, 6 and 7 cancel the drag.
- Input is handled when it arrives, not at the next poll. A redraw is one event with all its rectangles. Both differ from RISC OS.
- A key is held back for at most 1 s for a task that does not poll.
- Icon bar pixels come only from sprites and animations. A task cannot draw an icon bar icon itself.
- The pointer does not change to `ptr_menu` when a menu opens, nor to `ptr_hand` or `ptr_drop` during drags.
- Function key expansion covers only the unshifted keys.
- Message_MenusDeleted carries 0, not a menu address.
- The rights of the Task Manager and the Display Manager rest on task names, which any task can choose.
- Without a `layers` display or a Raspberry Pi's, `WD_GPU_LAYER` is refused. Without any display, no pointer is drawn into pictures.
- The DRM back end uses only the first connected connector, modes no larger than the preferred one, and whole-number scales.
- There is no input method, and writable icons hold Latin-1 only.
- On macOS there is no DRM, no evdev and no sealing of shared memory.
- The double-click pointer shows for 0.5 s, but a double click is accepted for 1 s.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), especially [the window server requirements](../01-high-level-design.md#32-the-window-server) and [the shared state](../01-high-level-design.md#8-the-shared-state)
- [The glossary](../glossary.md)
- [The hardware key, the protected Home and the lock screen](../minor/M17-hardkey.md)
- [The Wimp protocol, the mirror and event rings](K02-wimp-protocol.md)
- [libriscos: the Wimp client library](K03-libriscos-wimp.md)
- [libriscos: the OS layer](K04-libriscos-os.md), for system variables and `*` commands
- [Graphics: the look](K10-gfx-look.md)
- [The presenter and the displays](K11-presenter-display.md)
- [roslin-init and the machine](K12-init.md)
- [Declaritive: declared windows](K13-declaritive.md)
- [Build, packaging and test system](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md)
- [Appearance and Display](../minor/M02-appearance-display.md)
- [The game pane](../minor/M07-gamepane.md)
- [Desktop gadgets](../minor/M13-gadgets.md)
